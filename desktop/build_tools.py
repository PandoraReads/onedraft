#!/usr/bin/env python3
"""打包用的小工具（desktop/build_macos.sh、desktop/build_windows.ps1 调用）。用法：

  python3 desktop/build_tools.py chromium-revision            当前装的 playwright 要哪个版本的 Chromium（打包时按这个目录名找）
  python3 desktop/build_tools.py stdlib-imports <仓库目录>    OneDraft 自己的代码用到了哪些标准库模块（PyInstaller 分析不到它们，要显式带上）
  python3 desktop/build_tools.py thirdparty-imports <仓库目录>  同上，第三方包的清单（打包后逐个 import 一遍自检，见 desktop/selfcheck.py）
  python3 desktop/build_tools.py min-macos <.app>            包里的二进制要求的最低 macOS 版本（写进 Info.plist）
  python3 desktop/build_tools.py win-manifest <输出文件>       Windows 版可执行文件的清单（要用装了 PyInstaller 的构建环境的 python 跑）
  python3 desktop/build_tools.py win-version-info <版本> <输出文件>   Windows 版可执行文件属性里的版本信息（给 PyInstaller 的 --version-file）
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
    # 只要这台机器的 Python 里真有的。sys.stdlib_module_names 在 3.12 里是一张全平台共用的表：Windows 上也列着 fcntl、termios 这些
    # 只在类 Unix 系统上有的模块，带进 PyInstaller 的 hidden-import 没用，自检里逐个 import 还会失败（代码里这些地方都有平台分支）
    mods = sorted(m for m in _own_imports(root) if m in sys.stdlib_module_names and _findable(m))
    print(" ".join(mods))


def _findable(name):
    """这个顶层模块在这台机器的 Python 里找不找得到（只定位，不 import）。"""
    import importlib.util
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False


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


def win_manifest(out):
    """Windows 版可执行文件的清单：PyInstaller 自带的那份（不要求管理员权限、长路径感知），加一行 activeCodePage=UTF-8。
    没有这一行时进程的代码页跟着系统语言走（简体中文是 936）：读 ffmpeg 这类子进程的输出、写日志、open() 没写 encoding 的地方
    都按那个代码页来，中文会乱码或者直接抛异常。PyInstaller 的 --manifest 是整份替换，所以从它自己的默认清单改，别的内容原样保留。"""
    import PyInstaller.utils.win32.winmanifest as wm
    x = wm._DEFAULT_MANIFEST_XML.decode("utf-8")
    line = '<activeCodePage xmlns="http://schemas.microsoft.com/SMI/2019/WindowsSettings">UTF-8</activeCodePage>'
    if "activeCodePage" not in x:
        i = x.rindex("</windowsSettings>")   # 模板以后要是改了结构，宁可在这里报错，也别静默打出一个代码页不对的包
        x = x[:i] + "      " + line + "\n      " + x[i:]
    with open(out, "w", encoding="utf-8") as f: f.write(x)
    print(f"清单：{out}（PyInstaller 的默认清单 + activeCodePage=UTF-8）")


def _ver_tuple(v):
    """'v0.3.0' / '0.3.0-rc1' → (0, 3, 0, 0)：Windows 的版本号固定四段数字。"""
    nums = re.match(r"v?(\d+(?:\.\d+){0,3})", v.strip())
    if not nums: sys.exit(f"版本号里没有数字，写不成 Windows 的版本信息：{v}")
    return tuple(int(x) for x in nums.group(1).split(".")) + (0,) * (4 - len(nums.group(1).split(".")))


def win_version_info(version, out):
    """OneDraft.exe 属性里「详细信息」那一页（文件管理器、任务管理器里显示的名称和版本）。文件内容是一个表达式，
    PyInstaller 读它的时候自己带着 VSVersionInfo 这些名字来求值，所以这里不能写 import。"""
    t = _ver_tuple(version)
    strings = [("CompanyName", "Rae Pam（潘多拉）"), ("FileDescription", "OneDraft"), ("FileVersion", version.lstrip("v")), ("InternalName", "OneDraft"),
               ("LegalCopyright", f"Copyright © 2026 Rae Pam（潘多拉）· MIT License"), ("OriginalFilename", "OneDraft.exe"), ("ProductName", "OneDraft"),
               ("ProductVersion", version.lstrip("v"))]
    text = ("# UTF-8\n# 由 desktop/build_tools.py win-version-info 生成，别手改\nVSVersionInfo(\n  ffi=FixedFileInfo(filevers=%r, prodvers=%r),\n  kids=[\n"
            "    StringFileInfo(\n      [\n      StringTable(\n        '040904B0',\n        [%s])]),\n    VarFileInfo([VarStruct('Translation', [1033, 1200])])\n  ])\n"
            % (t, t, "\n".join(f"        StringStruct({k!r}, {v!r})," for k, v in strings)))
    with open(out, "w", encoding="utf-8") as f: f.write(text)
    print(f"版本信息：{out}（{version.lstrip('v')}）")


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
    # 用法：python3 desktop/build_tools.py <chromium-revision | stdlib-imports <目录> | thirdparty-imports <目录> | min-macos <.app>
    #                                          | win-manifest <输出文件> | win-version-info <版本> <输出文件>>
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "chromium-revision": chromium_revision()
    elif cmd == "stdlib-imports": stdlib_imports(sys.argv[2])
    elif cmd == "thirdparty-imports": thirdparty_imports(sys.argv[2])
    elif cmd == "min-macos": min_macos(sys.argv[2])
    elif cmd == "win-manifest": win_manifest(sys.argv[2])
    elif cmd == "win-version-info": win_version_info(sys.argv[2], sys.argv[3])
    else: sys.exit(__doc__)
