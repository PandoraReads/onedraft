#!/usr/bin/env python3
"""把 conda 环境（micromamba 装的 ffmpeg 和它依赖的库）里每个包的许可全文收进应用包的 licenses/ 目录。

conda-forge 的 ffmpeg 是 GPL 许可的构建，发布时必须随包带上许可全文。全文在包自己的 info\\licenses 里（老包是 info\\LICENSE*）。
micromamba 装完以后它留在包缓存里，但缓存的位置随版本变过（早期是 pkgs\\<包名>\\info，2.10 起按下载地址归档，
在 pkgs\\https\\…\\<包名>\\info），所以不按目录结构猜：从环境的 conda-meta 记录里读每个包解到了哪里；那个目录已经不在了
（比如缓存被清掉）就按记录里的文件名去缓存里找包档案（$MAMBA_ROOT_PREFIX\\pkgs），连档案也没有就按记录里的网址重新下载
（先核对 sha256），用 micromamba 解到临时目录里再取。

用法：python3 desktop/collect_conda_licenses.py <conda 环境目录> <输出目录> [--micromamba <micromamba 可执行文件>]
      没有 --micromamba 时只用已经解开的包目录。
      输出：<输出目录>/<包名>-<版本>-<构建号>/…（info 目录下的相对路径原样保留）、<输出目录>/packages.txt（每个包的许可类型和来源）
      环境里没有 ffmpeg 包、一份许可全文都没找到、或者 ffmpeg 自己的许可全文没找到时非零退出。
"""
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request

PREFIXES = ("LICENSE", "LICENCE", "COPYING", "NOTICE")


def license_files(info):
    """info 目录下的许可全文：licenses\\ 里的全部，加上 info\\ 下叫 LICENSE* / COPYING* / NOTICE* 的文件。路径相对 info。"""
    got = []
    for dp, dn, fn in os.walk(os.path.join(info, "licenses")):
        got += [os.path.relpath(os.path.join(dp, f), info) for f in sorted(fn)]
    try:
        names = sorted(os.listdir(info))
    except OSError:
        return []
    return got + [f for f in names if os.path.isfile(os.path.join(info, f)) and f.upper().startswith(PREFIXES)]


def find_archive(rec, cache_dirs):
    """包档案在不在缓存里。老缓存是 pkgs\\<文件名>，新缓存按下载地址分了子目录，所以直接找不到就搜文件名。"""
    for c in [rec.get("package_tarball_full_path")] + [os.path.join(d, rec["fn"]) for d in cache_dirs]:
        if c and os.path.isfile(c):
            return c
    for d in cache_dirs:
        for dp, dn, fn in os.walk(d):
            if rec["fn"] in fn:
                return os.path.join(dp, rec["fn"])
    return None


def download(rec, tmp):
    """缓存里没有档案了：按记录里的网址重新下载，核对 sha256。"""
    arc = os.path.join(tmp, rec["fn"])
    with urllib.request.urlopen(rec["url"], timeout=120) as r, open(arc, "wb") as f:
        shutil.copyfileobj(r, f)
    h = hashlib.sha256()
    with open(arc, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    if rec.get("sha256") and h.hexdigest() != rec["sha256"].lower():
        raise ValueError(f"重新下载的包和记录里的 sha256 对不上（{rec['url']}）")
    return arc


def extract(mm, archive, dest):
    """micromamba package extract <档案> <目录>：整包解出来（Python 的 tarfile 读不了 .conda 里的 zstd，解包交给 micromamba）"""
    shutil.rmtree(dest, ignore_errors=True)
    subprocess.run([mm, "package", "--no-rc", "extract", archive, dest], check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def main():
    argv = sys.argv[1:]
    mm = None
    if "--micromamba" in argv:
        i = argv.index("--micromamba")
        if i + 1 >= len(argv): sys.exit(__doc__)
        mm = argv[i + 1]
        del argv[i:i + 2]
    if len(argv) != 2: sys.exit(__doc__)
    env, out = argv
    recs = []
    for f in sorted(glob.glob(os.path.join(env, "conda-meta", "*.json"))):
        try:
            with open(f, encoding="utf-8") as fh:
                r = json.load(fh)
        except (OSError, ValueError):
            continue
        if isinstance(r, dict) and r.get("name") and r.get("fn"): recs.append(r)
    if not recs: sys.exit(f"没在 {env} 的 conda-meta 里找到任何包的记录（这不是 micromamba / conda 装出来的环境？）")
    if not any(r["name"] == "ffmpeg" for r in recs): sys.exit(f"✗ {env} 里没有 ffmpeg 包（传错环境目录了？）")

    root = os.environ.get("MAMBA_ROOT_PREFIX")
    cache = [os.path.join(root, "pkgs")] if root else []
    os.makedirs(out, exist_ok=True)
    tmp, ff_ok = None, False
    rows, nfiles, nwith = [], 0, 0
    try:
        for r in recs:
            got, info, how = [], "", ""
            # 记录里写的包目录：字段名随 micromamba 的版本变过，都试一遍
            link = r.get("link")
            dirs = [link.get("source") if isinstance(link, dict) else None, r.get("extracted_package_dir")]
            for d in dirs:
                got = license_files(os.path.join(d, "info")) if d else []
                if got:
                    info, how = os.path.join(d, "info"), "包缓存里解开的目录"
                    break
            if not got and mm:
                tmp = tmp or tempfile.mkdtemp(prefix="od-conda-lic-")
                try:
                    arc = find_archive(r, cache)
                    if arc:
                        how = "包缓存里的档案"
                    else:
                        arc, how = download(r, tmp), "按记录里的网址重新下载的包"
                    info = os.path.join(tmp, "x", "info")
                    extract(mm, arc, os.path.join(tmp, "x"))
                    got = license_files(info)
                except (OSError, ValueError, subprocess.CalledProcessError) as e:
                    print(f"   ⚠ {r['name']}：没取到许可全文（{e}）")
                    got = []
            lic = r.get("license") or "（记录里没写）"
            if not got:
                rows.append(f"{r['name']} {r['version']} {r['build']}  许可：{lic}  许可全文：没找到")
                continue
            d = os.path.join(out, f"{r['name']}-{r['version']}-{r['build']}")
            for rel in got:
                os.makedirs(os.path.dirname(os.path.join(d, rel)), exist_ok=True)
                shutil.copy2(os.path.join(info, rel), os.path.join(d, rel))
            if r["name"] == "ffmpeg": ff_ok = True
            rows.append(f"{r['name']} {r['version']} {r['build']}  许可：{lic}  许可全文：{len(got)} 个文件（{how}）")
            nfiles += len(got)
            nwith += 1
    finally:
        if tmp: shutil.rmtree(tmp, ignore_errors=True)

    with open(os.path.join(out, "packages.txt"), "w", encoding="utf-8") as f:
        f.write(f"# conda-forge 的 ffmpeg 和它依赖的库（{len(recs)} 个包）。每个目录是一个包，里面是它自带的许可全文。\n"
                "# 「许可全文：没找到」的包：发行文件里没附全文，许可类型见这一行的「许可」。\n" + "\n".join(rows) + "\n")
    missing = [x for x in rows if "许可全文：没找到" in x]
    for x in missing[:10]: print(f"   · {x}")
    if len(missing) > 10: print(f"   · ……共 {len(missing)} 个包没找到许可全文")
    if nfiles == 0: sys.exit("✗ 一份许可全文都没找到（记录指向的包目录不在了，缓存里也没有包档案）：ffmpeg 是 GPL 许可，发布时必须随包带上")
    if not ff_ok: sys.exit("✗ ffmpeg 包自己的许可全文没找到：它是 GPL 许可，发布时必须随包带上")
    print(f"conda-forge 的许可全文：{nwith} / {len(recs)} 个包，{nfiles} 个文件 → {out}")


if __name__ == "__main__":
    main()
