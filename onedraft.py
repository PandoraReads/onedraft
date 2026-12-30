#!/usr/bin/env python3
"""OneDraft 命令行：启动工作台、体检，以及给外部 agent（Codex / Claude 等）的剪辑网关。

用法：python3 onedraft.py <命令> […]   （用装了依赖的 Python：源码运行是仓库里的 .venv，.app 版是包内自带的）
启动：serve（打开工作台）   doctor（检查环境）
读：projects / show / script / transcript / align / timeline / status / preview
写：script-set / line-set（写前自动备份到项目文件夹）
执行：run / screen-plan / motion-fill / rework / push（阻塞到跑完，逐阶段回显）
人看直接跑；给程序或 agent 用加 --json。
作者：潘多拉（微信 PandoraReads · B 站「潘多拉的数字花园」 · X @Rae_Pam1984），MIT 许可。
原则：先 show 读上下文 → script-set / line-set 改契约 → run 跑流水线 → preview 拿成片。
剪辑本身没有模型：它是确定性引擎；模型只负责写「导演稿」这份契约。
"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "workbench"))
import pipeline as P   # noqa: E402
import od_paths as OP   # noqa: E402


def _emit(o, as_json):
    print(json.dumps(o, ensure_ascii=False, indent=1, default=str) if as_json else o)


def _p(pid):
    try: return P.load(pid)
    except Exception: sys.exit(f"找不到项目「{pid}」：先跑 projects 看列表")


def _script(pid, p=None):
    p = p or _p(pid)
    return P.jload(P.pdir(pid) / p["script"]) if p.get("script") else None


def _footage(pid,p):
    if p.get("mode")=="footage":
        import assembly
        return assembly.handle(P,pid,{"act":"view"})


def _preview(pid,footage):
    if footage is not None:
        return P.W(pid)/"footage"/"preview.mp4" if footage["ready"] else None
    return P.W(pid)/"preview.mp4"


def _missing(p, sc):
    if p.get("mode")=="footage":
        return []
    miss = []
    if not p.get("aroll") and p.get("mode") != "tts": miss.append("讲解录屏" if p.get("mode") == "screencast" else "口播/原片视频")
    for k in (P.screen_needs(sc) if sc else []):
        if not P.screen_slots((p.get("screens") or {}).get(k)): miss.append("录屏位：" + k)
    return miss


def _wait(pid, poll=3):
    """pipeline.run 是线程异步的：这里轮询到跑完，逐阶段回显。"""
    last = None
    while True:
        st = P.status(pid)
        if not (st.get("running") or st.get("queued")): return st
        cur = next((s for s in st["order"] if st["stages"][s]["state"] == "running"), "")
        if cur:
            msg = ((st["stages"][cur].get("msg") or "").splitlines() or [""])[0][:80]   # 正在跑的阶段还没有 msg
            sig = (cur, msg)
            if sig != last: print(f"  … {st['stages'][cur]['name']}：{msg or '进行中'}", flush=True); last = sig
        time.sleep(poll)


def _report(st, as_json):
    rows = [{"stage": s, "name": st["stages"][s]["name"], "state": st["stages"][s]["state"], "msg": st["stages"][s].get("msg", "")} for s in st["order"]]
    bad = [r for r in rows if r["state"] == "error"]
    if as_json:
        _emit(rows, True)
        if bad: sys.exit(1)
    else:
        for r in rows: print(f"  {r['state']:<8} {r['name']}  {str(r['msg'])[:60]}")
        if bad: sys.exit(f"✗ 「{bad[0]['name']}」出错：{str(bad[0]['msg'])[:300]}")
        print("✓ 全部阶段完成")


def doctor():
    """逐项检查运行环境，有问题给出怎么办。返回退出码：0 = 都好，1 = 有必须处理的。"""
    import od_paths as OP
    bad = 0

    def row(ok, name, ok_msg, fix):
        nonlocal bad
        print(f"{'✓' if ok else '✗'} {name}：{ok_msg if ok else fix}")
        if not ok: bad = 1

    def warn(ok, name, msg):
        print(f"{'✓' if ok else '△'} {name}：{msg}")

    ff, fp = shutil.which("ffmpeg"), shutil.which("ffprobe")
    setup = "powershell -ExecutionPolicy Bypass -File workbench\\setup.ps1" if os.name == "nt" else "bash desktop/fetch_ffmpeg.sh .tools/ffmpeg"
    row(ff is not None and fp is not None, "ffmpeg / ffprobe", ff or "", f"没找到：{'winget install Gyan.FFmpeg（装完重开终端），或 ' if os.name == 'nt' else 'brew install ffmpeg，或 '}{setup}")
    flt = ""
    if ff:
        try: flt = subprocess.run([ff, "-hide_banner", "-filters"], capture_output=True, text=True, timeout=20).stdout
        except Exception: pass
    has_sub, has_draw = " subtitles " in flt, " drawtext " in flt
    warn(has_sub and has_draw, "ffmpeg 字幕滤镜", "subtitles / drawtext 都有" if (has_sub and has_draw) else
         f"这份 ffmpeg 没带 {'subtitles' if not has_sub else ''}{' / ' if not (has_sub or has_draw) else ''}{'drawtext' if not has_draw else ''} 滤镜（编译时没加 libass / freetype）："
         "预览成片里烧不进字幕。"
         + ("源码运行：powershell -ExecutionPolicy Bypass -File workbench\\setup.ps1（装的是带字幕滤镜的完整版）；应用版自带的不受影响" if os.name == "nt"
            else "源码运行：bash desktop/fetch_ffmpeg.sh .tools/ffmpeg（之后启动会自动用它）；应用版自带的不受影响"))
    miss = []
    for m in ("pyJianYingDraft", "sherpa_onnx", "numpy", "jieba", "PIL", "playwright", "pymediainfo"):
        try: __import__(m)
        except Exception: miss.append(m)
    row(not miss, "Python 依赖", "都在", f"缺 {', '.join(miss)}：pip install -r requirements.txt")
    try:
        import ssl
        n_ca = ssl.create_default_context().cert_store_stats().get("x509_ca", 0)
    except Exception:
        n_ca = 0
    warn(n_ca > 0, "HTTPS 根证书", f"{n_ca} 张" if n_ca else "这个 Python 没有根证书，调模型 API 会报 CERTIFICATE_VERIFY_FAILED："
          + ("pip install certifi，再把环境变量 SSL_CERT_FILE 指到 python -c \"import certifi; print(certifi.where())\" 给出的文件" if os.name == "nt"
             else "python.org 的 Python 运行「Applications/Python 3.1x/Install Certificates.command」，或设环境变量 SSL_CERT_FILE=/etc/ssl/cert.pem"))
    m = OP.MODELS_DIR / "asr"
    ok = all((m / x).exists() for x in ("sherpa-onnx-sense-voice-zh-en-ja-ko-yue-int8-2025-09-09/model.int8.onnx", "silero_vad.onnx"))
    row(ok, "转写模型", str(m), f"没下全（{m}）：{'python tools/fetch_models.py \"%USERPROFILE%\\\\.onedraft\\\\models\"' if os.name == 'nt' else 'bash tools/fetch_models.sh'}")
    exe = OP.chrome_exe()
    if exe: print(f"✓ 渲染浏览器：{exe}")
    else:
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw: path = Path(pw.chromium.executable_path)
            warn(path.exists(), "渲染浏览器", str(path) if path.exists() else "Playwright 的 Chromium 还没下载：python -m playwright install chromium（或装 Google Chrome）")
        except Exception as e: print(f"△ 渲染浏览器：没检查成（{e}）")
    warn(bool(OP.jianying_drafts_dir()), "剪映草稿目录", str(OP.jianying_drafts_dir()) + "（「推送剪映」写到这里；没装剪映也能剪辑和预览）")
    print(f"· 数据目录：{OP.DATA_ROOT}\n· 配置目录：{OP.CONF_DIR}")
    return bad


def main():
    OP.ensure_utf8_locale()   # 读素材时长要经过 libmediainfo：进程不是 UTF-8 locale 时它打不开带中文的文件名
    OP.setup_path()   # 自带的 ffmpeg 排在系统前面（应用版在包里；源码运行是 .tools/ffmpeg，没装过就用系统的）
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="机器可读输出（放子命令前后都行）")
    ap = argparse.ArgumentParser(description="OneDraft 剪辑 CLI", parents=[common],
                                 epilog="作者：潘多拉 · 微信 PandoraReads · B 站「潘多拉的数字花园」 · X @Rae_Pam1984")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, help_):
        return sub.add_parser(name, help=help_, parents=[common])

    sp = add("serve", "启动工作台（本地服务 + 打开浏览器）")
    sp.add_argument("--port", type=int, default=None); sp.add_argument("--no-browser", action="store_true", help="只起服务，不自动打开浏览器")
    add("doctor", "检查运行环境：依赖、ffmpeg、转写模型、浏览器、剪映")
    import motion_cli
    motion_cli.add_commands(add)
    add("projects", "项目列表（含缺的素材）")
    sp = add("show", "项目全貌：project.json + 脚本行 + 素材 + 缺口 + 方案")
    sp.add_argument("pid")
    sp = add("script", "打印项目的导演稿 script.json")
    sp.add_argument("pid")
    sp = add("script-set", "写导演稿（缺文件名或传 - 从 stdin 读；写前自动备份）")
    sp.add_argument("pid"); sp.add_argument("file", nargs="?", default="-")
    sp = add("line-set", "只改一句的画面：line-set <pid> <句id> '<visual JSON>'")
    sp.add_argument("pid"); sp.add_argument("lid"); sp.add_argument("visual")
    for name, help_ in (("transcript", "转写"), ("align", "对齐结果"), ("timeline", "时间线")):
        s_ = add(name, help_)
        s_.add_argument("pid")
    sp = add("status", "阶段状态"); sp.add_argument("pid")
    sp = add("run", "跑阶段（默认到预览为止），阻塞到完成")
    sp.add_argument("pid"); sp.add_argument("stages", nargs="*")
    sp = add("screen-plan", "AI 按每个录屏位要的画面，在录屏转写里定起点")
    sp.add_argument("pid"); sp.add_argument("keys", nargs="*")
    sp = add("motion-fill", "AI 给没文件的录屏位配版式动效（改项目脚本）")
    sp.add_argument("pid"); sp.add_argument("keys", nargs="*")
    sp = add("rework", "成片重剪：rework <pid> [要求…]（无要求就精简剪）")
    sp.add_argument("pid"); sp.add_argument("note", nargs="*")
    sp = add("push", "推送剪映草稿，回显草稿名"); sp.add_argument("pid")
    sp = add("preview", "回显预览文件路径"); sp.add_argument("pid")
    a = ap.parse_args()
    J = a.json

    if a.cmd in motion_cli.COMMANDS:
        try:
            return _emit(motion_cli.call(a), True)
        except (ValueError, OSError) as error:
            ap.error(str(error))


    if a.cmd == "projects":
        rows = []
        for c in P.list_projects():
            if c.get("archived"): continue
            p = P.load(c["id"]); sc = _script(c["id"], p)
            rows.append({"id": c["id"], "title": c["title"], "mode": c.get("mode"), "phase": c.get("phase", ""),
                         "stages_done": c.get("done", 0), "stages_total": c.get("total", 0), "missing": _missing(p, sc)})
        if J: _emit(rows, True)
        else:
            for r in rows: print(f"{r['id']}\t[{r['mode']}] {r['title']}  ({r['stages_done']}/{r['stages_total']} {r['phase']})" + (f"  缺：{'、'.join(r['missing'])}" if r['missing'] else ""))
        return

    if a.cmd == "serve":
        if a.port: os.environ["OC_PORT"] = str(a.port)   # 要在 import server 之前：server 模块导入时就把端口读成了常量
        if a.no_browser: os.environ["OC_NO_BROWSER"] = "1"
        import server
        server.main(); return
    if a.cmd == "doctor":
        sys.exit(doctor())
    pid = getattr(a, "pid", None)
    if a.cmd == "show":
        p = _p(pid); sc = _script(pid, p); st = P.status(pid); plan = P.jload(P.W(pid) / "plan.json")
        footage = _footage(pid,p)
        if footage is not None:
            plan = footage["plan"]
        preview = _preview(pid,footage)
        out = {"id": pid, "project": {k: p.get(k) for k in ("title", "mode", "aspect", "style", "aroll", "camera", "screens", "script", "bgm", "packaging", "rework_note", "script_src")},
               "stages": ({"preview":"done" if footage["ready"] else "todo",
                            "push":"done" if footage["draft"] else "todo"} if footage is not None else
                          {s: st["stages"][s]["state"] for s in st["order"]}),
               "raw_files": P.raw_files(pid), "missing": _missing(p, sc),
               "tracks": footage if footage is not None else P.TE.view(P,pid),
               "lines": [{"id": l.get("id"), "role": l.get("role"), "text": l.get("text"), "chapter": l.get("chapter"),
                          "visual": l.get("visual"), "keywords": l.get("keywords")} for l in (sc or {}).get("lines", [])] if sc else None,
               "plan": plan, "preview": str(preview) if preview and preview.is_file() else ""}
        _emit(out, True) if J else print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    if a.cmd == "script":
        sc = _script(pid)
        if not sc: sys.exit("这个项目没有 script.json")
        print(json.dumps(sc, ensure_ascii=False, indent=1)); return
    if a.cmd == "script-set":
        p = _p(pid)
        if not p.get("script"): p["script"] = "script.json"
        raw = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
        try: sc = json.loads(raw)
        except Exception as e: sys.exit(f"不是合法 JSON：{e}")
        if not isinstance(sc.get("lines"), list): sys.exit("script.json 要有 lines 数组")
        if P.TP.active(sc):
            try:
                P.TP.check_director(sc,P.TE.catalog(P))
            except (ValueError,TypeError,KeyError) as exc:
                sys.exit(str(exc))
        dst = P.pdir(pid) / p["script"]
        if dst.exists():
            bak = dst.with_name(f"script.{time.strftime('%m%d-%H%M%S')}.json"); P.shutil.copy2(dst, bak); print(f"已备份旧稿 → {bak.name}")
        P.jsave(dst, sc); P.save(pid, p)
        if P.TP.active(sc): P.TE.mark_changed(P,pid)
        print(f"✓ 已写入 {p['script']}（{len(sc['lines'])} 句）。改完跑：onedraft.py run {pid}"); return
    if a.cmd == "line-set":
        p = _p(pid)
        if not p.get("script"): sys.exit("这个项目没有 script.json")
        try: visual = json.loads(a.visual)
        except Exception as e: sys.exit(f"visual 不是合法 JSON：{e}")
        f = P.pdir(pid) / p["script"]; sc = P.jload(f)
        l = next((x for x in sc.get("lines", []) if x.get("id") == a.lid), None)
        if not l: sys.exit(f"找不到句子 {a.lid}")
        old = l.get("visual")
        if visual in (None, {}, ""): l.pop("visual", None)
        else: l["visual"] = visual
        if P.TP.active(sc):
            try:
                changed=P.TP.replace_range(sc,{a.lid},{"lines":[l]})
                P.TE.store_script(P,pid,f,changed)
            except (ValueError,KeyError,TypeError) as exc:
                sys.exit(str(exc))
            print("已更新项目画面，重新运行 layouts broll timeline preview")
            return
        P.jsave(f, sc)
        print(f"✓ {a.lid} 画面已改：{json.dumps(old, ensure_ascii=False)[:60]} → {json.dumps(visual, ensure_ascii=False)[:80]}")
        print("  生效：onedraft.py run " + pid + " layouts timeline preview"); return
    if a.cmd in ("transcript", "align", "timeline"):
        fn = {"transcript": "transcript.json", "align": "align.json", "timeline": "timeline.json"}[a.cmd]
        footage = _footage(pid,_p(pid)) if a.cmd=="timeline" else None
        if footage is not None and not footage["ready"]:
            sys.exit("请先生成最新素材预览")
        o = P.jload((P.W(pid)/"footage" if footage is not None else P.W(pid)) / fn)
        if o is None: sys.exit(f"还没有 {fn}：先 run")
        print(json.dumps(o, ensure_ascii=False, indent=1)); return
    if a.cmd == "status":
        st = P.status(pid); _report(st, J); return
    if a.cmd == "run":
        stages = a.stages or [s for s, _ in P.STAGES if s != "push"]
        unknown = [s for s in stages if s not in {x for x, _ in P.STAGES}]
        if unknown: sys.exit(f"不认识的阶段：{'、'.join(unknown)}（可选：{' '.join(x for x, _ in P.STAGES)}）")
        if not P.run(pid, stages): sys.exit("这个项目正在运行，等它跑完再提交")
        print(f"开始跑 {pid}: {' → '.join(stages)}", flush=True)
        _report(_wait(pid), J); return
    if a.cmd == "screen-plan":
        r = P.screen_plan(pid, a.keys or None)
        _emit(r, J) if J else print("✓ 已写进各录屏位：" + json.dumps(r["starts"], ensure_ascii=False, indent=1) + "\n  生效：onedraft.py run " + pid + " timeline preview")
        return
    if a.cmd == "motion-fill":
        r = P.motion_fill(pid, a.keys or None)
        if r.get("errors"): print("部分没补上：", "；".join(r["errors"]), file=sys.stderr)
        _emit(r, J) if J else print(f"✓ 补了 {len(r['filled'])} 句：{'、'.join(r['filled'])}。生效：onedraft.py run {pid} layouts timeline preview")
        return
    if a.cmd == "rework":
        p = _p(pid)
        if p.get("mode") != "rework": sys.exit("这个项目不是成片重剪模式（建项目时选「成片重剪」）")
        if not p.get("aroll"): sys.exit("先把原片放进 raw/ 并在 project.json 里指定 aroll")
        note = " ".join(a.note).strip()
        if note: p["rework_note"] = note[:2000]; P.save(pid, p)
        if not P.run(pid, ["transcribe", "plan", "captions", "align", "layouts", "broll", "timeline", "preview"]): sys.exit("这个项目正在运行")
        print("AI 重剪中：转写 → 定保留区间 → 出预览…", flush=True)
        st = _wait(pid); _report(st, J)
        plan = P.jload(P.W(pid) / "plan.json")
        if plan: print(f"方案：保留 {plan.get('kept')} 秒 / 删掉 {plan.get('dropped')} 秒；预览：{P.W(pid) / 'preview.mp4'}")
        return
    if a.cmd == "push":
        _p(pid)
        if not P.run(pid, ["push"]): sys.exit("这个项目正在运行")
        st = _wait(pid); _report(st, J)
        if st["stages"]["push"]["state"]!="done" or not st.get("draft"):
            sys.exit("未确认剪映草稿，请查看推送阶段记录")
        if not J: print("已推送剪映草稿：" + st["draft"])
        return
    if a.cmd == "preview":
        f = _preview(pid,_footage(pid,_p(pid)))
        if not f or not f.exists(): sys.exit("还没有预览：先 run")
        print(str(f) if not J else json.dumps({"preview": str(f)}, ensure_ascii=False)); return


if __name__ == "__main__":
    main()
