#!/usr/bin/env python3
"""应用包自检：打完包后在纯净环境里跑一遍，确认包是完整的。desktop/build_macos.sh、desktop/build_windows.ps1 的最后一步都是它。

用法：OneDraft desktop/selfcheck.py "<标准库模块，空格分隔>" "<第三方模块，空格分隔>"
  macOS：OneDraft.app/Contents/MacOS/OneDraft desktop/selfcheck.py …
  Windows：OneDraft.exe <selfcheck.py 的绝对路径> …
要在一个什么都没装的干净环境里跑（macOS：env -i PATH=/usr/bin:/bin HOME=<临时目录>；Windows 由打包脚本清空环境变量、把
USERPROFILE / LOCALAPPDATA 指到临时目录），这样才能发现「在打包这台机器上能跑、换台机器就不行」的问题。任何一项不过就非零退出，打包脚本随之失败。

检查的：OneDraft 自己的代码 import 的标准库和第三方模块能逐个 import；engine/ workbench/ 的每个模块都能 import、
而且拿到的是程序目录里自己的那份（别被包里同名的第三方库抢了）；标准库兜底目录在；包内的 ffmpeg 带
subtitles / drawtext 滤镜；包内的 Chromium 起得来、能截图；转写模型能加载；根证书指向包里那份；数据目录跟着临时 HOME 走，
刷新出来的目录、自定义版式 / 包装预设、回收站都不写进只读的程序目录。
Windows 另查三项：版本文件在；进程的代码页是 UTF-8（可执行文件清单里的 activeCodePage，读子进程的输出靠它）；包内的 ffmpeg
烧得出中文字幕（找不着字体时 ffmpeg 不报错、只是烧出来一个字都没有，只能看画面）。
"""
import glob
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile


def _utf8_output():
    """打印的结果里有中文和对勾：固定按 UTF-8 输出，Windows 上代码页不是 UTF-8 时也不抛异常（读的一方按 UTF-8 解）。"""
    for s in (sys.stdout, sys.stderr):
        if s is not None and hasattr(s, "reconfigure"):
            try: s.reconfigure(encoding="utf-8", errors="replace")
            except Exception: pass


IS_WIN = os.name == "nt"
# 程序目录里属于 OneDraft 自己的顶层条目。Windows 版 PyInstaller 的依赖和这些文件一起放在 _internal 里，靠这份名单区分
OWN_TOP = {"workbench", "engine", "motion", "covers", "examples", "wbpipe", "tools", "bin", "chromium", "models", "ssl", "stdlib", "licenses",
           "launcher.py", "onedraft.py", "AGENTS.md", "README.md", "THIRD_PARTY.md", "LICENSE", "version.txt"}


def own_modules(res):
    """子进程里跑：按服务启动时一样的 sys.path，把 engine/ workbench/ 下的模块逐个 import，报告每个解析到了哪。"""
    _utf8_output()
    for d in (os.path.join(res, "workbench"), os.path.join(res, "engine"), os.path.join(res, "motion", "tools")):
        if d not in sys.path: sys.path.insert(0, d)
    real = os.path.realpath(res)
    ok, bad, outside = [], [], []
    for d in ("engine", "workbench"):
        for f in sorted(os.listdir(os.path.join(res, d))):
            if not f.endswith(".py") or f.startswith("_"): continue
            name = f[:-3]
            try:
                mod = importlib.import_module(name)
                where = os.path.realpath(getattr(mod, "__file__", "") or "")
                (ok if where.startswith(real + os.sep) else outside).append(name if where.startswith(real) else f"{name} → {where}")
            except Exception as e:
                bad.append(f"{d}/{name}：{type(e).__name__}: {str(e)[:160]}")
    sys.stdout.flush()
    print("OWN_MODULES " + json.dumps({"ok": ok, "bad": bad, "outside": outside}, ensure_ascii=False), flush=True)
    os._exit(0)   # 有的模块 import 时会起后台线程，别让它们拖住进程


def burn_cjk_captions(ff, tmp, font):
    """用包里的 ffmpeg 烧一行中英混排的字幕，抽出灰度帧数亮像素。路径故意带中文和空格，写法和工作台烧字幕用的是同一个函数。
    字体配置不对时 ffmpeg 照样成功退出、画面全黑，所以看的是画面，外加 stderr 里有没有 fontconfig / 字形的报错。"""
    ass = os.path.join(tmp, "字幕 测试", "captions.ass")
    os.makedirs(os.path.dirname(ass), exist_ok=True)
    with open(ass, "w", encoding="utf-8") as fh:
        fh.write("[Script Info]\nPlayResX: 320\nPlayResY: 120\n\n[V4+ Styles]\n"
                 "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment\n"
                 f"Style: S,{font},36,&H00FFFFFF,&H00000000,&H00000000,1,1,1,0,5\n\n[Events]\n"
                 "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
                 "Dialogue: 0,0:00:00.00,0:00:05.00,S,,0,0,0,,{\\pos(160,60)}中文字幕 ABC 123\n")
    import od_paths as OP
    filt = "subtitles='" + OP.ffmpeg_filter_path(ass) + "'"
    r = subprocess.run([ff, "-hide_banner", "-y", "-v", "info", "-f", "lavfi", "-i", "color=c=black:s=320x120:d=1", "-vf", filt,
                        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, timeout=180)
    bright = sum(1 for b in r.stdout if b > 128)
    return bright, r.returncode, (r.stderr or b"").decode("utf-8", "replace")


def font_backends(res):
    """包里的 ffmpeg 用什么找字体（Windows）。fontconfig 可能是单独的 dll，也可能编在 avfilter 里（BtbN 的构建，同时带 DirectWrite）。"""
    bdir = os.path.join(res, "bin")
    found = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(bdir, "fontconfig*.dll")))]
    for p in sorted(glob.glob(os.path.join(bdir, "avfilter*.dll"))):
        with open(p, "rb") as fh: blob = fh.read()
        if b"FONTCONFIG_FILE" in blob: found.append("fontconfig（编在 avfilter 里，读 FONTCONFIG_FILE）")
        if b"DWriteCreateFactory" in blob: found.append("DirectWrite（系统字体）")
    return found or ["没认出来"]


CJK_FONTS = ("msyh.ttc", "msyhbd.ttc", "simsun.ttc", "simhei.ttf")


def font_files():
    """Windows 自己的字体目录里有哪些常见的中文字体（烧不出中文字幕时先看这个）：返回一行文字，和找没找到。"""
    d = os.path.join(os.environ.get("SystemRoot") or r"C:\Windows", "Fonts")
    have = [f for f in CJK_FONTS if os.path.isfile(os.path.join(d, f))]
    return "  ".join(f"{f} {'✓' if os.path.isfile(os.path.join(d, f)) else '没有'}" for f in CJK_FONTS), bool(have)


def main():
    if not getattr(sys, "frozen", False):
        sys.exit("这段要在打好的应用包里跑：OneDraft.app/Contents/MacOS/OneDraft desktop/selfcheck.py …（Windows：OneDraft.exe desktop/selfcheck.py 的绝对路径 …）")
    _utf8_output()
    import od_paths as OP   # desktop/launcher.py 已经把程序目录里的 workbench/ 加进 sys.path
    res = str(OP.CODE_ROOT)

    def inside(p, root=None):
        """p 在 root（默认程序目录）里面。Windows 的路径不分大小写，比较前统一。"""
        r = os.path.normcase(os.path.realpath(str(root if root is not None else res)))
        q = os.path.normcase(os.path.realpath(str(p)))
        return q == r or q.startswith(r + os.sep)

    bad, notes = [], []
    mods = sys.argv[1].split() + sys.argv[2].split()
    preloaded = {k: m for k, m in sys.modules.items()}   # 启动钩子 / 第三方库已经装进来的模块

    def check(ok, msg):
        notes.append(("✓ " if ok else "✗ ") + msg)
        if not ok: bad.append(msg)

    # 自己的顶层模块名不能和标准库、打进包里的第三方包重名：冻结后 import 先命中包里的那个
    # （engine/packaging.py 就曾经输给第三方的 packaging，启动钩子在 import 之前就把它装好了，改查找顺序都压不住）
    own = {}
    for d in ("engine", "workbench", "motion/tools", "motion/catalog", "wbpipe", "covers", "tools"):
        p = os.path.join(res, d)
        if os.path.isdir(p):
            for f in sorted(os.listdir(p)):
                if f.endswith(".py") and f != "__init__.py": own.setdefault(f[:-3], f"{d}/{f}")
    if IS_WIN:
        # Windows 版：PyInstaller 的依赖和 OneDraft 自己的文件都在 _internal 里，按名字分——不在自己那份名单里的顶层条目就是第三方包
        bundled = {f.split(".")[0] for f in os.listdir(res) if f not in OWN_TOP and not f.endswith((".dist-info", ".dll", ".py", ".md", ".txt", ".zip"))}
        outside = set()
    else:
        fw = os.path.join(os.path.dirname(res), "Frameworks")   # PyInstaller 把依赖放在这里
        # 指回 Resources 的软链接是 OneDraft 自己的数据目录（covers/ examples/ …），不算第三方包
        bundled = {f.split(".")[0] for f in os.listdir(fw) if not os.path.realpath(os.path.join(fw, f)).startswith(res + os.sep)} if os.path.isdir(fw) else set()
        outside = {n for n, m in preloaded.items() if not str(getattr(m, "__file__", "") or "").startswith(res + os.sep)}
    clash = [f"{n}（自己的 {own[n]}）" for n in sorted(own) if n in sys.stdlib_module_names or n in bundled or n in outside]
    check(not clash, "自己的模块名没有和标准库 / 包里的第三方包重名" if not clash else "模块重名：" + "、".join(clash[:6]))

    for m in mods:
        try:
            importlib.import_module(m)
        except Exception as e:
            bad.append(f"import {m}：{type(e).__name__}: {e}")

    # engine/ workbench/ 的每个模块：在子进程里 import（可能起后台线程，所以放子进程并限时）
    try:
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--own-modules", res], capture_output=True, encoding="utf-8", errors="replace", timeout=180)
        line = next((x for x in reversed(r.stdout.splitlines()) if x.startswith("OWN_MODULES ")), None)
        own = json.loads(line[len("OWN_MODULES "):]) if line else {"ok": [], "bad": [f"子进程没有给出结果（退出码 {r.returncode}）：{r.stderr[-300:]}"], "outside": []}
    except subprocess.TimeoutExpired:
        own = {"ok": [], "bad": ["import 自有模块的子进程超时"], "outside": []}
    check(not own["bad"] and not own["outside"], f"engine/ workbench/ 的 {len(own['ok'])} 个模块都能 import，拿到的都是程序目录里自己的")
    bad += own["bad"] + own["outside"]

    check(os.path.isfile(os.path.join(res, "stdlib", "wave.py")), "标准库兜底目录 stdlib/")

    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    check(bool(ff and fp and inside(ff)), f"包内 ffmpeg：{ff}")
    home = os.path.realpath(os.path.expanduser("~"))   # 路径模块里的目录都 resolve 过，HOME 在 /tmp、/var 这类软链下面时两边才对得上
    try:   # 服务启动第一步就会调它（把自己带的 ffmpeg 排到 PATH 最前）：应用版这一支只能在冻结环境里跑到，自检里走一遍
        OP.setup_path()
        check(shutil.which("ffmpeg") == ff, f"OP.setup_path() 能跑，ffmpeg 仍解析到包里的（{shutil.which('ffmpeg')}）")
        check(OP.catalog_write_path("jianying_assets.json") == OP.CONF_DIR / "catalog" / "jianying_assets.json", f"刷新出来的剪映素材目录写到配置目录：{OP.catalog_write_path('jianying_assets.json')}")
        # 程序目录是只读的（macOS 带签名，Windows 升级时会整个替换）：用户上传的自定义版式 / 包装预设和它们的回收站都得落在程序目录外面，不然上传一点就失败
        outside = [OP.custom_templates_dir(), OP.custom_packaging_dir(), OP.CUSTOM_TRASH, OP.WORK]
        if IS_WIN:
            ok_out = all(not inside(p) for p in outside) and all(inside(p, OP.CONF_DIR) or inside(p, OP.DATA_ROOT) for p in outside)
        else:
            ok_out = all(str(p).startswith(home) and not str(p).startswith(res + os.sep) for p in outside)
        check(ok_out, f"自定义版式 / 包装预设 / 回收站不写进程序目录：{OP.custom_templates_dir()}、{OP.custom_packaging_dir()}、{OP.CUSTOM_TRASH}")
    except Exception as e:
        bad.append(f"OP.setup_path() / catalog_write_path 出错：{type(e).__name__}: {e}")
    if ff:
        filters = subprocess.run([ff, "-hide_banner", "-filters"], capture_output=True, encoding="utf-8", errors="replace").stdout
        for name in ("subtitles", "drawtext", "ass"):
            check(f" {name} " in filters, f"ffmpeg 滤镜 {name}")
        if IS_WIN:
            # 中文字幕：包里的 ffmpeg（BtbN 的构建）找字体有两套——系统的 DirectWrite，和 fontconfig（配置文件是 launcher 启动时按这台机器的
            # 路径生成的，FONTCONFIG_FILE）。两种字体名各烧一次：Windows 上默认的字幕字体，和剪映 / 苹果的字体名（launcher 写的配置把它换成了最接近的 Windows 字体）
            notes.append("  ffmpeg 的字体后端：" + "、".join(font_backends(res)))
            txt, have = font_files()
            notes.append("  系统字体目录里的中文字体：" + txt)
            if not have:
                # 构建机上可能一个中文字体都没有：那是这台机器的事，不是包的问题（应用跑在装了中文字体的 Windows 上），别让它挡住打包
                notes.append("  ⚠ 这台机器上一个常见的中文字体都没有，烧中文字幕这一项没法验证")
            else:
                tmp = tempfile.mkdtemp(prefix="od-selfcheck-")
                for font, what in (("Microsoft YaHei", "Windows 上默认的字幕字体"), ("PingFang SC", "剪映 / 苹果的字体名")):
                    try:
                        bright, rc, err = burn_cjk_captions(ff, tmp, font)
                    except Exception as e:
                        bad.append(f"烧中文字幕出错（{font}）：{type(e).__name__}: {str(e)[:200]}"); continue
                    lines = [ln.strip() for ln in err.splitlines() if ln.strip()]
                    errs = [ln for ln in lines if "Fontconfig error" in ln or ("fontselect" in ln and "failed" in ln)]
                    glyph = [ln for ln in lines if "Glyph" in ln and "not found" in ln]
                    ok = rc == 0 and bright >= 40 and not errs
                    msg = f"ffmpeg 烧得出中文字幕（{what}）：{bright} 个亮像素，退出码 {rc}"
                    if errs: msg += f"；stderr：{errs[0][:160]}"
                    elif glyph: msg += f"；有 {len(glyph)} 条字形缺失的警告"
                    elif not ok: msg += "；stderr 末尾：" + " ｜ ".join(ln[:140] for ln in lines[-3:])
                    check(ok, msg)
                shutil.rmtree(tmp, ignore_errors=True)

    # yt-dlp（B 站下载）：不作为模块打进包里，而是 bin/yt-dlp.py 跑在包内 Python 上——真跑一次 --version 验证
    ytz = os.path.join(res, "bin", "yt-dlp.py")
    if os.path.isfile(ytz):
        try:
            r = subprocess.run([sys.executable, ytz, "--version"], capture_output=True, encoding="utf-8", errors="replace", timeout=60)
            check(r.returncode == 0 and bool(r.stdout.strip()), f"内置 yt-dlp 能在包内 Python 上跑：{(r.stdout or r.stderr).strip()[:40]}")
        except Exception as e:
            bad.append(f"内置 yt-dlp 跑不起来：{e}")
    else:
        bad.append("包里没有 bin/yt-dlp.py（B 站下载会不可用）")

    exe = OP.bundled_chromium()
    check(bool(exe and os.path.isfile(exe)), f"包内 Chromium：{exe}")
    if exe:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                b = OP.launch_chromium(pw)
                pg = b.new_page(viewport={"width": 320, "height": 180})
                pg.set_content("<h1 style='font-family:sans-serif'>OneDraft</h1>")
                size = len(pg.screenshot())
                b.close()
            check(size > 1000, f"Chromium 起得来，截了一张 {size // 1024} KB 的图")
        except Exception as e:
            bad.append(f"Chromium 起不来：{type(e).__name__}: {str(e)[:300]}")

    try:
        import sherpa_onnx
        d = os.path.join(str(OP.MODELS_DIR), "asr", "sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09")
        sherpa_onnx.OfflineRecognizer.from_sense_voice(model=os.path.join(d, "model.int8.onnx"), tokens=os.path.join(d, "tokens.txt"),
                                                       language="zh", use_itn=True, num_threads=2)
        notes.append("✓ 转写模型能加载")
    except Exception as e:
        bad.append(f"转写模型加载失败：{type(e).__name__}: {str(e)[:300]}")

    import ssl
    ca = os.environ.get("SSL_CERT_FILE", "")
    n_ca = ssl.create_default_context().cert_store_stats().get("x509_ca", 0)
    check(n_ca > 0 and inside(ca), f"根证书：{ca}（{n_ca} 张）")

    check(inside(OP.DATA_ROOT, home) and inside(OP.CONF_DIR, home), f"数据目录跟着 HOME 走：{OP.DATA_ROOT}")

    if IS_WIN:
        # 版本号：设置页「关于」读的是这个文件（没有就只剩提交号）；进程的代码页：读 ffmpeg 等子进程的输出、写日志都按它解码
        import locale
        try:
            ver = (OP.CODE_ROOT / "version.txt").read_text(encoding="utf-8").strip()
        except Exception as e:
            ver = ""
        check(bool(ver), f"版本文件：{ver or '没有 version.txt'}")
        enc = locale.getpreferredencoding(False)
        check(enc.lower().replace("-", "") in ("utf8", "cp65001"), f"进程的代码页是 UTF-8（{enc}）")

    # 没有 LANG 的进程里（双击启动的图形应用就是这样）libmediainfo 打不开带中文的文件名：示例口播就叫「口播.mp4」
    try:
        import pymediainfo
        loc = OP.ensure_utf8_locale()
        raw = os.path.join(res, "examples", "projects", "demo-first-video", "raw")
        cjk = next((os.path.join(raw, f) for f in sorted(os.listdir(raw)) if not f.isascii()), None)
        info = pymediainfo.MediaInfo.parse(cjk, mediainfo_options={"File_TestContinuousFileNames": "0"}) if cjk else None
        read_ok = bool(info and info.tracks)
        check(read_ok and (IS_WIN or loc.upper().endswith("UTF-8")), f"{'（代码页 ' + loc + '）' if IS_WIN else 'UTF-8 locale（' + (loc or '未知') + '）'},带中文名的素材能读出时长：{os.path.basename(cjk) if cjk else '没有可测的'}")
    except Exception as e:
        bad.append(f"读带中文名的素材失败：{type(e).__name__}: {str(e)[:200]}")

    for line in notes: print(line)
    if bad:
        print("\n✗ 应用包自检没过：")
        for b in bad: print("   · " + b)
        sys.exit(1)
    print(f"\n✓ 应用包自检通过：{len(mods)} 个依赖模块 + {len(own['ok'])} 个自有模块都能 import，ffmpeg / Chromium / 转写模型 / 根证书都在包里")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--own-modules":
        own_modules(sys.argv[2])
    else:
        main()
