#!/usr/bin/env python3
"""打包用的小工具（desktop/build_macos.sh 调用）。用法：

  python3 desktop/build_tools.py chromium-revision            当前装的 playwright 要哪个版本的 Chromium（打包时按这个目录名找）
  python3 desktop/build_tools.py stdlib-imports <仓库目录>    OneDraft 自己的代码用到了哪些标准库模块（PyInstaller 分析不到它们，要显式带上）
  python3 desktop/build_tools.py thirdparty-imports <仓库目录>  同上，第三方包的清单（打包后逐个 import 一遍自检，见 desktop/selfcheck.py）
  python3 desktop/build_tools.py min-macos <.app>            包里的二进制要求的最低 macOS 版本（写进 Info.plist）
"""
import glob
import json
import os
import re
import subprocess
import sys


def chromium_revision():
    import playwright
    browsers = os.path.join(os.path.dirname(playwright.__file__), "driver", "package", "browsers.json")
    with open(browsers, encoding="utf-8") as f:
        print(next(x["revision"] for x in json.load(f)["browsers"] if x["name"] == "chromium"))


def _own_imports(root):
    """OneDraft 自己的代码 import 了哪些顶层模块（用 ast 解析整条 import 语句：`import a, b, c` 三个都算）。"""
    import ast
    files = []
    for d in ("workbench", "engine", "motion/tools", "motion/catalog", "wbpipe", "covers", "desktop", "tools"):
        files += glob.glob(os.path.join(root, d, "**", "*.py"), recursive=True)
    files += glob.glob(os.path.join(root, "*.py"))
    mods, unparsed = set(), []
    for f in files:
        if os.sep + ".build" + os.sep in f:
            continue
        try:
            with open(f, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
        except SyntaxError:
            unparsed.append(os.path.relpath(f, root))
            continue
        except OSError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                mods.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                mods.add(node.module.split(".")[0])
    if unparsed:
        print("⚠ 这些文件解析不了，里面 import 的模块没算进去：" + "、".join(unparsed), file=sys.stderr)
    return mods


def stdlib_imports(root):
    mods = sorted(m for m in _own_imports(root) if m in sys.stdlib_module_names)
    print(" ".join(mods))


def thirdparty_imports(root):
    """第三方包（顶层模块名）：打包后拿它们逐个 import 一遍自检。仓库自己的模块不算。"""
    import importlib.util
    root = os.path.realpath(root)
    build = os.path.join(root, "desktop", ".build")   # 构建用的 venv 就在仓库里，别把它当成「仓库自己的模块」
    own = set()   # 仓库自己的顶层模块名：engine/pip.py 是画中画，不是 pip 包
    for d in ("", "engine", "workbench", "motion/tools", "motion/catalog", "wbpipe", "covers", "tools", "desktop"):
        p = os.path.join(root, d)
        if not os.path.isdir(p): continue
        for f in os.listdir(p):
            if f.endswith(".py"): own.add(f[:-3])
            elif os.path.isfile(os.path.join(p, f, "__init__.py")): own.add(f)
    out = set()
    for m in sorted(_own_imports(root)):
        if m in sys.stdlib_module_names or m in own or m in ("pip", "setuptools", "wheel"):
            continue
        try:
            spec = importlib.util.find_spec(m)
        except (ImportError, ValueError):
            spec = None
        if spec is None or spec.origin in (None, "built-in"):
            continue   # 没装的、运行时才把目录加进 sys.path 的
        where = os.path.realpath(spec.origin)
        if where.startswith(root + os.sep) and not where.startswith(build + os.sep):
            continue
        out.add(m)
    print(" ".join(sorted(out)))


def _minos(path):
    out = subprocess.run(["otool", "-l", path], capture_output=True, text=True).stdout
    found = [tuple(map(int, m)) for m in re.findall(r"cmd LC_BUILD_VERSION\n\s+cmdsize \d+\n\s+platform \d+\n\s+minos (\d+)\.(\d+)", out)]
    found += [tuple(map(int, m)) for m in re.findall(r"cmd LC_VERSION_MIN_MACOSX\n\s+cmdsize \d+\n\s+version (\d+)\.(\d+)", out)]
    return max(found) if found else (0, 0)   # 通用二进制有多个架构，取最高的那个


MACHO = (b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca")   # 64 位 / 32 位 / 通用二进制的文件头


def min_macos(app):
    """包里每个二进制（Python 运行时、第三方库的扩展、Chromium、ffmpeg、动态库）要求的最低版本里最高的那个。
    逐个文件看文件头，不靠目录猜：numpy 这类库的 .so 散在很深的目录里，漏一个，旧系统上就是启动即闪退。"""
    best, seen = (0, 0), 0
    for dp, dn, fn in os.walk(app):
        for f in fn:
            p = os.path.join(dp, f)
            if os.path.islink(p):
                continue
            try:
                if os.path.getsize(p) < 4096:
                    continue
                with open(p, "rb") as fh:
                    head = fh.read(4)
            except OSError:
                continue
            if head not in MACHO:
                continue
            seen += 1
            best = max(best, _minos(p))
    print(f"{best[0]}.{best[1]}")
    print(f"   看了 {seen} 个二进制", file=sys.stderr)


if __name__ == "__main__":
    # 用法：python3 desktop/build_tools.py <chromium-revision | stdlib-imports <目录> | thirdparty-imports <目录> | min-macos <.app>>
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "chromium-revision": chromium_revision()
    elif cmd == "stdlib-imports": stdlib_imports(sys.argv[2])
    elif cmd == "thirdparty-imports": thirdparty_imports(sys.argv[2])
    elif cmd == "min-macos": min_macos(sys.argv[2])
    else: sys.exit(__doc__)
