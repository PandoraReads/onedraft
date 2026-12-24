#!/usr/bin/env python3
"""应用包自检：打完包后在纯净环境里跑一遍，确认包是完整的。desktop/build_macos.sh 的最后一步就是它。

用法：OneDraft.app/Contents/MacOS/OneDraft desktop/selfcheck.py "<标准库模块，空格分隔>" "<第三方模块，空格分隔>"
要在一个什么都没装的干净环境里跑（env -i PATH=/usr/bin:/bin HOME=<临时目录>），这样才能发现
「在打包这台机器上能跑、换台机器就不行」的问题。任何一项不过就非零退出，打包脚本随之失败。

检查的：OneDraft 自己的代码 import 的标准库和第三方模块能逐个 import；engine/ workbench/ 的每个模块都能 import、
而且拿到的是程序目录里自己的那份（别被包里同名的第三方库抢了）；标准库兜底目录在；包内的 ffmpeg 带
subtitles / drawtext 滤镜；包内的 Chromium 起得来、能截图；转写模型能加载；根证书指向包里那份；数据目录跟着临时 HOME 走，
刷新出来的目录、自定义版式 / 包装预设、回收站都不写进只读的程序目录。
"""
import importlib
import json
import os
import shutil
import subprocess
import sys


def own_modules(res):
    """子进程里跑：按服务启动时一样的 sys.path，把 engine/ workbench/ 下的模块逐个 import，报告每个解析到了哪。"""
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


def main():
    if not getattr(sys, "frozen", False):
        sys.exit("这段要在打好的应用包里跑：OneDraft.app/Contents/MacOS/OneDraft desktop/selfcheck.py …")
    import od_paths as OP   # desktop/launcher.py 已经把程序目录里的 workbench/ 加进 sys.path
    res = str(OP.CODE_ROOT)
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
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--own-modules", res], capture_output=True, text=True, timeout=180)
        line = next((x for x in reversed(r.stdout.splitlines()) if x.startswith("OWN_MODULES ")), None)
        own = json.loads(line[len("OWN_MODULES "):]) if line else {"ok": [], "bad": [f"子进程没有给出结果（退出码 {r.returncode}）：{r.stderr[-300:]}"], "outside": []}
    except subprocess.TimeoutExpired:
        own = {"ok": [], "bad": ["import 自有模块的子进程超时"], "outside": []}
    check(not own["bad"] and not own["outside"], f"engine/ workbench/ 的 {len(own['ok'])} 个模块都能 import，拿到的都是程序目录里自己的")
    bad += own["bad"] + own["outside"]

    check(os.path.isfile(os.path.join(res, "stdlib", "wave.py")), "标准库兜底目录 stdlib/")

    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    check(bool(ff and fp and ff.startswith(res)), f"包内 ffmpeg：{ff}")
    home = os.path.realpath(os.path.expanduser("~"))   # 路径模块里的目录都 resolve 过，HOME 在 /tmp、/var 这类软链下面时两边才对得上
    try:   # 服务启动第一步就会调它（把自己带的 ffmpeg 排到 PATH 最前）：应用版这一支只能在冻结环境里跑到，自检里走一遍
        OP.setup_path()
        check(shutil.which("ffmpeg") == ff, f"OP.setup_path() 能跑，ffmpeg 仍解析到包里的（{shutil.which('ffmpeg')}）")
        check(OP.catalog_write_path("jianying_assets.json") == OP.CONF_DIR / "catalog" / "jianying_assets.json", f"刷新出来的剪映素材目录写到配置目录：{OP.catalog_write_path('jianying_assets.json')}")
        # 程序目录在应用包里是只读的：用户上传的自定义版式 / 包装预设和它们的回收站都得落在程序目录外面，不然上传一点就失败
        outside = [OP.custom_templates_dir(), OP.custom_packaging_dir(), OP.CUSTOM_TRASH, OP.WORK]
        check(all(str(p).startswith(home) and not str(p).startswith(res + os.sep) for p in outside),
              f"自定义版式 / 包装预设 / 回收站不写进程序目录：{OP.custom_templates_dir()}、{OP.custom_packaging_dir()}、{OP.CUSTOM_TRASH}")
    except Exception as e:
        bad.append(f"OP.setup_path() / catalog_write_path 出错：{type(e).__name__}: {e}")
    if ff:
        filters = subprocess.run([ff, "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        for name in ("subtitles", "drawtext", "ass"):
            check(f" {name} " in filters, f"ffmpeg 滤镜 {name}")

    # yt-dlp（B 站下载）：不作为模块打进包里，而是 bin/yt-dlp.py 跑在包内 Python 上——真跑一次 --version 验证
    ytz = os.path.join(res, "bin", "yt-dlp.py")
    if os.path.isfile(ytz):
        try:
            r = subprocess.run([sys.executable, ytz, "--version"], capture_output=True, text=True, timeout=60)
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
    check(n_ca > 0 and ca.startswith(res), f"根证书：{ca}（{n_ca} 张）")

    check(str(OP.DATA_ROOT).startswith(home) and str(OP.CONF_DIR).startswith(home), f"数据目录跟着 HOME 走：{OP.DATA_ROOT}")

    # 没有 LANG 的进程里（双击启动的图形应用就是这样）libmediainfo 打不开带中文的文件名：示例口播就叫「口播.mp4」
    try:
        import pymediainfo
        loc = OP.ensure_utf8_locale()
        raw = os.path.join(res, "examples", "projects", "demo-first-video", "raw")
        cjk = next((os.path.join(raw, f) for f in sorted(os.listdir(raw)) if not f.isascii()), None)
        info = pymediainfo.MediaInfo.parse(cjk, mediainfo_options={"File_TestContinuousFileNames": "0"}) if cjk else None
        check(bool(loc.upper().endswith("UTF-8")) and bool(info and info.tracks), f"UTF-8 locale（{loc or '未知'}），带中文名的素材能读出时长：{os.path.basename(cjk) if cjk else '没有可测的'}")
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
