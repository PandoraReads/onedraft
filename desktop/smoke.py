#!/usr/bin/env python3
"""应用包冒烟测试：在纯净环境里把示例项目整条流水线跑一遍、再推送一份剪映草稿。desktop/build_macos.sh、desktop/build_windows.ps1 在自检之后跑它。

用法：OneDraft desktop/smoke.py（Windows：OneDraft.exe <smoke.py 的绝对路径>）
环境和自检一样要清空（env -i HOME=<临时目录> PATH=/usr/bin:/bin OC_DRAFTS=<临时草稿目录>；Windows 由打包脚本清空环境变量）。跑完打包脚本会再验一次签名：
运行中只要有代码往应用包里写过文件（缓存、刷新出来的目录……），签名就会坏，这一步就能发现。任何阶段出错都非零退出。
"""
import os
import sys
import time
import traceback

if not getattr(sys, "frozen", False):   # 应用包里 desktop/launcher.py 已经把程序目录里的 workbench/ 加进 sys.path；直接用 python 跑时用仓库里的源码
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workbench"))
for _s in (sys.stdout, sys.stderr):   # 结果里有中文：固定按 UTF-8 输出，Windows 上代码页不是 UTF-8 时也不抛异常
    if _s is not None and hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
import od_paths as OP   # noqa: E402
import examples as EX   # noqa: E402
import pipeline as P    # noqa: E402

PID = "demo-04-lesson"


def wait(pid):
    last = None
    while True:
        st = P.status(pid)
        if not (st.get("running") or st.get("queued")): return st
        latest = st["log"][-1:] or ["starting"]
        if latest != last:
            print(latest[0][:280], flush=True)
            last = latest
        time.sleep(2)


def main():
    print("Loading examples", flush=True)
    made = EX.auto_first_run()   # 和第一次打开窗口时一样：数据目录是空的就载入示例
    if PID not in (made.get("projects") or []) and not (OP.PROJECTS / PID).exists():
        sys.exit("示例项目没有载入")
    import assembly
    intern = "demo-01-intern"
    settings = P.load(intern)
    timeline = P.jload(P.W(intern)/"timeline.json")
    print("Checking demo 01", flush=True)
    P.TE.require_current(P, intern, settings, timeline)
    P.delivery.check_preview(P, intern, timeline)
    if not settings.get("voice_audio") or not (P.pdir(intern)/"raw"/settings["voice_audio"]).is_file():
        sys.exit("01 示例缺少本地旁白")
    for pid in ("demo-02-vlog", "demo-03-mix"):
        print("Checking", pid, flush=True)
        view = assembly.handle(P, pid, {"act": "view"})
        if not view["ready"] or view["plan_issue"] or not view["timeline"]["clips"]:
            sys.exit(f"{pid} 示例预览或素材索引异常")
    print("Running demo 04", flush=True)
    if not P.run(PID, [s for s, _ in P.STAGES if s != "push"]): sys.exit("示例项目已经在运行")
    st = wait(PID)
    ran = [s for s, _ in P.STAGES if s != "push"]
    bad = [f"{st['stages'][s]['name']}：{(st['stages'][s].get('msg') or '')[:200]}" for s in ran if st["stages"][s]["state"] == "error"]   # 只看这次跑的阶段
    if bad: sys.exit("示例项目跑出错：\n   " + "\n   ".join(bad))
    print("示例项目：" + "；".join(f"{st['stages'][s]['name']} {st['stages'][s]['state']}" for s in st["order"]))
    import json
    prev = W(PID) / "preview.mp4"
    if not prev.exists() or prev.stat().st_size < 100_000: sys.exit("预览成片没有生成")
    caps = json.loads((W(PID) / "captions.json").read_text(encoding="utf-8")).get("captions") if (W(PID) / "captions.json").exists() else []
    if not caps: sys.exit("字幕没有生成")
    if st.get("preview_warning"): sys.exit(st["preview_warning"])
    os.makedirs(OP.jianying_drafts_dir(), exist_ok=True)   # 草稿目录得先在（用户那边是剪映建的；这里指向测试目录）
    if not P.run(PID, ["push"]): sys.exit("推送阶段已经在运行")
    st = wait(PID)
    if any(st["stages"][s]["state"] == "error" for s in ("push",)):
        sys.exit("推送剪映草稿出错：" + (st["stages"]["push"].get("msg") or "")[:200])
    d = OP.jianying_drafts_dir()
    n = len([x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x))]) if os.path.isdir(d) else 0
    if n < 1: sys.exit(f"草稿目录里没有新草稿：{d}")
    print(f"剪映草稿：{n} 份（{d}）")


W = P.W

def diagnose_wait():
    import threading
    for thread in threading.enumerate():
        print("Waiting thread", thread.name, file=sys.stderr, flush=True)
        if thread.ident in sys._current_frames():
            traceback.print_stack(sys._current_frames()[thread.ident], file=sys.stderr)
    sys.stderr.flush()
    os._exit(1)


if __name__ == "__main__":
    import threading
    watchdog = threading.Timer(300, diagnose_wait)
    watchdog.daemon = True
    watchdog.start()
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
    finally:
        watchdog.cancel()
