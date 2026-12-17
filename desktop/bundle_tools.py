#!/usr/bin/env python3
"""把 ffmpeg / ffprobe 连同它们依赖的动态库收进一个目录，引用全部改成包内相对路径（@rpath）。

应用版不要求用户装 Homebrew 或 conda：ffmpeg 放在 Contents/Resources/bin/，依赖库放在旁边的 lib/，
所有动态库的 install name 都改成 @rpath/xxx.dylib；ffmpeg 用 @loader_path/lib 找库，库之间用 @loader_path 互相找。

用法：python3 desktop/bundle_tools.py <输出目录> <ffmpeg> [<ffprobe> …] [--search <额外找库的目录> …]
依赖写成绝对路径的（Homebrew）直接按路径找；写成 @rpath/… 的（conda-forge）按这个程序自己的 rpath 和 --search 目录找。
"""
import os
import re
import shutil
import subprocess
import sys


def otool(*args):
    return subprocess.run(["otool", *args], capture_output=True, text=True, check=True).stdout


def linked_libs(path):
    """otool -L：用到的非系统库。"""
    out = []
    for ln in otool("-L", path).splitlines()[1:]:
        m = re.match(r"\s+(\S+) \(", ln)
        if m and not m.group(1).startswith(("/usr/lib/", "/System/")):
            out.append(m.group(1))
    return out


def rpaths(path):
    return re.findall(r"cmd LC_RPATH\n\s+cmdsize \d+\n\s+path (\S+)", otool("-l", path))


def locate(dep, binary, root_dir, search):
    """依赖库里写的路径 → 磁盘上的真实文件。"""
    if not dep.startswith("@rpath/"):
        return os.path.realpath(dep)
    name = dep[len("@rpath/"):]
    dirs = []
    for rp in rpaths(binary):
        if rp.startswith("@loader_path/"): dirs.append(os.path.join(os.path.dirname(binary), rp[len("@loader_path/"):]))
        elif rp.startswith("@executable_path/"): dirs.append(os.path.join(root_dir, rp[len("@executable_path/"):]))
    dirs += [os.path.dirname(binary), os.path.join(os.path.dirname(binary), "lib"), os.path.normpath(os.path.join(os.path.dirname(binary), "..", "lib"))] + list(search)
    for d in dirs:
        p = os.path.join(d, name)
        if os.path.exists(p): return os.path.realpath(p)
    raise FileNotFoundError(f"找不到 {dep}（{binary} 用到的）：用 --search 指出库所在的目录")


def main():
    args = sys.argv[1:]
    search = args[args.index("--search") + 1:] if "--search" in args else []
    args = args[:args.index("--search")] if "--search" in args else args
    out_dir, bins = args[0], args[1:]
    lib = os.path.join(out_dir, "lib"); os.makedirs(lib, exist_ok=True)
    top = []
    for b in bins:   # 主程序放输出目录
        dst = os.path.join(out_dir, os.path.basename(b)); shutil.copy2(os.path.realpath(b), dst); os.chmod(dst, 0o755); top.append(dst)
    seen, queue = {}, [(t, out_dir) for t in top]
    while queue:     # 依赖库放 lib/，递归收齐
        p, root = queue.pop()
        for d in linked_libs(p):
            if d in seen: continue
            src = locate(d, p, root, search)
            tgt = os.path.join(lib, os.path.basename(src))
            if not os.path.exists(tgt): shutil.copy2(src, tgt); os.chmod(tgt, 0o755)
            seen[d] = tgt; queue.append((tgt, root))
    rename = {orig: "@rpath/" + os.path.basename(tgt) for orig, tgt in seen.items()}   # 原写法 → 包内写法
    files = top + list(seen.values())
    for p in files:
        if p.endswith(".dylib"): rename[otool("-D", p).splitlines()[1].strip()] = "@rpath/" + os.path.basename(p)   # 库自己的名字也改
    for p in files:
        cmds = ["install_name_tool"]
        for orig, new in rename.items():
            if orig != new: cmds += ["-change", orig, new]
        if p.endswith(".dylib"): cmds += ["-id", "@rpath/" + os.path.basename(p)]
        subprocess.run(cmds + [p], check=True, capture_output=True)
        want = "@loader_path/lib" if os.path.dirname(p) == out_dir else "@loader_path"   # 主程序去 lib/ 里找，库在自己旁边找
        if want not in rpaths(p):
            subprocess.run(["install_name_tool", "-add_rpath", want, p], check=True, capture_output=True)
        if shutil.which("codesign"):   # 改过的二进制签名失效，Apple Silicon 会直接拒绝运行：先临时签一个（整个 .app 打包时还会再统一签）
            subprocess.run(["codesign", "--force", "--sign", "-", "--timestamp=none", p], capture_output=True)
    print(f"收了 {len(top)} 个程序、{len(seen)} 个动态库 → {out_dir}")


if __name__ == "__main__":
    main()
