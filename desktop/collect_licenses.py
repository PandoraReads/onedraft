#!/usr/bin/env python3
"""把构建环境里每个第三方包自带的许可文件收进应用包的 licenses/ 目录（发布时随应用包一起分发）。

用法：python3 desktop/collect_licenses.py <venv 目录> <输出目录>      Windows 的 venv 里 site-packages 在 Lib\\ 下，也认
"""
import glob
import os
import shutil
import sys


def main():
    venv, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    n = 0
    infos = glob.glob(os.path.join(venv, "lib", "python*", "site-packages", "*.dist-info")) + glob.glob(os.path.join(venv, "Lib", "site-packages", "*.dist-info"))
    if not infos: sys.exit(f"没在 {venv} 里找到任何包（lib/python*/site-packages 或 Lib/site-packages）")
    for info in sorted(infos):
        name = os.path.basename(info)[:-len(".dist-info")]
        got = []
        for f in sorted(glob.glob(os.path.join(info, "licenses", "**", "*"), recursive=True)):
            if os.path.isfile(f): got.append(f)
        for f in sorted(glob.glob(os.path.join(info, "*"))):
            if os.path.isfile(f) and os.path.basename(f).upper().startswith(("LICENSE", "LICENCE", "COPYING", "NOTICE")):
                got.append(f)
        if not got:   # 元数据里只有许可名字的，写一份说明
            try:
                with open(os.path.join(info, "METADATA"), encoding="utf-8", errors="replace") as fh:
                    lines = [ln.strip() for ln in fh if ln.startswith(("Name:", "Version:", "License:", "License-Expression:", "License-File:"))]
            except OSError:
                lines = []
            dst = os.path.join(out, f"{name}.txt")
            with open(dst, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n\n（这个包的发行文件里没有附许可全文，许可类型见上面的 License 字段；全文请到包的主页查看。）\n")
            n += 1
            continue
        d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
        for f in got:
            dst = os.path.join(d, os.path.relpath(f, info))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(f, dst)
        n += 1
    print(f"许可文件：{n} 个包 → {out}")


if __name__ == "__main__":
    main()
