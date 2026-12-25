#!/usr/bin/env python3
"""取一份带字幕滤镜的 ffmpeg（Windows 版）放进指定目录：BtbN/FFmpeg-Builds 的 win64 构建（GPL）。和 macOS 的 desktop/fetch_ffmpeg.sh 对应。

预览成片烧字幕要用 subtitles / ass 滤镜（libass）。conda-forge 给 Windows 编的 ffmpeg 没有这两个滤镜（它的配方只在 Linux / macOS 上带 libass），
BtbN 的构建有 subtitles / drawtext，字体走系统的 DirectWrite 和 fontconfig 两套。
下载地址固定在一个按日期发布的标签上：标签里的文件不会再变，下载后核对 sha256，和预期的不是同一份就不用。
压缩包里只取 bin\\ 下的 ffmpeg.exe、ffprobe.exe 和 av*.dll 等几个 dll（它们依赖的库都编在里面了，只依赖 Windows 自己的 dll），和 GPL 许可全文；
ffplay.exe、头文件、导入库、文档不带。

用法：python desktop/fetch_ffmpeg_windows.py <目录> [--zip <已经下载好的 zip：不再下载，照样核对 sha256>]
      产物：<目录>\\bin\\ffmpeg.exe、bin\\ffprobe.exe、bin\\*.dll、<目录>\\COPYING.GPLv3、<目录>\\BUILD.txt（这份构建从哪来）
      <目录> 会被整个替换；里面已经有别的东西、又不是这个脚本放进去的（没有 BUILD.txt）时不动它。
      <目录>\\BUILD.txt 记的 sha256 和现在要的是同一份、bin\\ffmpeg.exe 也在时，什么都不做。
"""
import hashlib
import os
import shutil
import sys
import time
import urllib.request
import zipfile

# 要哪一份：换版本时三个值一起换（标签、标签里的文件名、压缩包的 sha256），sha256 用 gh release view <标签> -R BtbN/FFmpeg-Builds --json assets 查
TAG = "autobuild-2026-12-24-14-01"                           # BtbN/FFmpeg-Builds 的标签（每天出一个，出了就不改）
NAME = "ffmpeg-n9.1-58-gdc3fa0e87b-win64-gpl-shared-9.1"    # 标签里的文件名（去掉 .zip），也是压缩包里的顶层目录名
SHA256 = "590a5ed3a7ce224f96afeb0732ceff800e0e2f5beb889d912efb1756d44fe94f"
URL = f"https://github.com/BtbN/FFmpeg-Builds/releases/download/{TAG}/{NAME}.zip"

BUILD_TXT = f"""这份 ffmpeg 从哪来（desktop/fetch_ffmpeg_windows.py 生成）
==========================================
来源：BtbN/FFmpeg-Builds（https://github.com/BtbN/FFmpeg-Builds）给 Windows x64 编的 GPL 构建
      （shared 版：ffmpeg.exe 和 FFmpeg 自己的几个库是分开的文件；它链接的各个第三方库都编在这几个文件里了）
下载地址：{URL}
压缩包的 sha256：{SHA256}
FFmpeg 源码：https://github.com/FFmpeg/FFmpeg ，release/9.1 分支上的提交 dc3fa0e87b48（n9.1-58-gdc3fa0e87b，2026-12-24 编的）。
      它链接的各个第三方库（x264、libass、freetype 等）和各自的版本由 BtbN 的构建脚本固定，具体开了哪些见下面 configuration 里的 --enable-lib…；
      各库的许可见 OneDraft 的 THIRD_PARTY.md。
许可：GPL-3.0-or-later（编译时开了 --enable-gpl --enable-version3，带 libx264、libx265 这些 GPL 库），全文在同目录的 COPYING.GPLv3。
包里带了什么：bin\\ffmpeg.exe、bin\\ffprobe.exe，和 avcodec / avdevice / avfilter / avformat / avutil / swresample / swscale 的 dll
      （压缩包里的 ffplay.exe、头文件、导入库、文档没带）。
下面是这两个程序自己报的版本和编译配置（-version 的输出，打包脚本追加的）。
"""


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(dest):
    """下载到 dest。GitHub 的下载地址会跳转到对象存储，urllib 自己跟；网络抖一下就重试两次。"""
    last = None
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "OneDraft-build"})
            with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
                shutil.copyfileobj(r, f, 1 << 20)
            return
        except Exception as e:   # 连接、读超时、读到一半断了……都重来
            last = e
            try: os.remove(dest)
            except OSError: pass
            if attempt < 3:
                print(f"   下载失败（{e}），{5 * attempt} 秒后再试", flush=True)
                time.sleep(5 * attempt)
    sys.exit(f"✗ ffmpeg 下载不了：{URL}\n   {last}")


def unpack(zip_path, dest):
    """只解出要带的那几样：LICENSE.txt（就是 FFmpeg 自己的 COPYING.GPLv3）和 bin\\ 下除 ffplay.exe 以外的文件。"""
    root = os.path.realpath(dest)
    n = 0
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            name = info.filename
            if info.is_dir() or not name.startswith(NAME + "/"): continue
            rel = name[len(NAME) + 1:]
            if rel == "LICENSE.txt":
                rel = "COPYING.GPLv3"
            elif not rel.startswith("bin/") or rel == "bin/ffplay.exe":
                continue
            target = os.path.realpath(os.path.join(dest, *rel.split("/")))
            if not target.startswith(root + os.sep): sys.exit(f"✗ 压缩包里有指到目录外面去的条目：{name}")
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(info) as src, open(target, "wb") as out:
                shutil.copyfileobj(src, out, 1 << 20)
            n += 1
    return n


def main():
    for s in (sys.stdout, sys.stderr):   # 打印的结果里有中文：固定按 UTF-8 输出（Windows 上默认的代码页写不了中文）
        if hasattr(s, "reconfigure"): s.reconfigure(encoding="utf-8", errors="replace")
    argv = sys.argv[1:]
    zip_given = None
    if "--zip" in argv:
        i = argv.index("--zip")
        if i + 1 >= len(argv): sys.exit(__doc__)
        zip_given, argv = os.path.abspath(argv[i + 1]), argv[:i] + argv[i + 2:]
    if len(argv) != 1: sys.exit(__doc__)
    dest = os.path.abspath(argv[0])
    tmp, stamp = dest + ".tmp", os.path.join(dest, "BUILD.txt")
    try:
        done = os.path.isfile(os.path.join(dest, "bin", "ffmpeg.exe")) and SHA256 in open(stamp, encoding="utf-8").read()
    except OSError:
        done = False
    if done:
        print(f"ffmpeg 已经在 {dest}")
        return
    if os.path.isdir(dest) and os.listdir(dest) and not os.path.isfile(stamp):
        sys.exit(f"✗ {dest} 里有别的东西、又不是这个脚本放进去的（没有 BUILD.txt）：换个空目录，或者先把里面的东西清走")

    if zip_given:
        arc = zip_given
    else:
        arc = dest + ".zip"
        os.makedirs(os.path.dirname(arc), exist_ok=True)
        print(f"→ 下载 ffmpeg：{URL}", flush=True)
        download(arc)
    try:
        got = sha256_of(arc)
        if got != SHA256:
            sys.exit(f"✗ 这份 ffmpeg 和预期的不是同一份（sha256 {got}，应为 {SHA256}）：{arc}")
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(os.path.dirname(tmp), exist_ok=True)   # 核对过了才动目录
        n = unpack(arc, tmp)
        for f in ("bin/ffmpeg.exe", "bin/ffprobe.exe", "COPYING.GPLv3"):
            if not os.path.isfile(os.path.join(tmp, *f.split("/"))): sys.exit(f"✗ 压缩包里没有 {f}：{arc}")
        with open(os.path.join(tmp, "BUILD.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write(BUILD_TXT)
        shutil.rmtree(dest, ignore_errors=True)
        os.replace(tmp, dest)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        if not zip_given:
            try: os.remove(arc)
            except OSError: pass
    size = sum(os.path.getsize(os.path.join(dp, f)) for dp, dn, fn in os.walk(dest) for f in fn)
    print(f"✓ ffmpeg {NAME}（sha256 核对过）：{n} 个文件，{size / 1e6:.0f} MB → {dest}")


if __name__ == "__main__":
    main()
