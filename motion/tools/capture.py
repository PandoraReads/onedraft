#!/usr/bin/env python3
"""逐帧渲染器（Python 版，不再依赖 node / hyperframes）。
打开版式页面 → 逐帧 seek GSAP 时间线 → 截图 → 管道给 ffmpeg。也能只截几张静帧。
浏览器：应用版用包内置的 Chromium；源码运行先用系统里的 Google Chrome（Mac / Linux），找不到再用 Playwright 自带的。
用法:
  capture.py <index.html> <out.mp4> [--fps 30] [--crf 14]
  capture.py <index.html> <out_dir> --snapshot 1.5,30
"""
import argparse, json, math, os, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "workbench"))   # 找浏览器的方式在 workbench/od_paths.py
import od_paths as OP


def find_chrome():
    return OP.chrome_exe()


def _pos_num(*cands):
    for cand in cands:
        if cand is None:
            continue
        try:
            f = float(cand)
            if math.isfinite(f) and f > 0:
                return f
        except (TypeError, ValueError):
            pass
    return None


def open_page(pw, html, fallback_w=0, fallback_h=0, fallback_d=0.0):
    browser = OP.launch_chromium(pw)
    page = browser.new_page()
    errs = []   # 页面脚本的报错：版式初始化失败时带在提示里
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(("file:","data:","blob:")) else route.abort())
    page.goto(Path(html).resolve().as_uri(), wait_until="load")
    raw_meta = page.evaluate("""() => {
      const r = document.getElementById('root') || document.querySelector('[data-width]') || document.body;
      const ds = (r && r.dataset) ? r.dataset : {};
      const num = (v) => { const n = parseFloat(v); return Number.isFinite(n) && n > 0 ? n : null; };
      const rc = (r && r.getBoundingClientRect) ? r.getBoundingClientRect() : null;
      return {
        w: num(ds.width),
        h: num(ds.height),
        d: num(ds.duration),
        rw: rc && rc.width >= 64 ? rc.width : null,
        rh: rc && rc.height >= 64 ? rc.height : null,
      };
    }""")
    w = max(64, int(round(_pos_num(raw_meta.get("w"), fallback_w, raw_meta.get("rw"), 1920))))
    h = max(64, int(round(_pos_num(raw_meta.get("h"), fallback_h, raw_meta.get("rh"), 1080))))
    d = max(0.5, _pos_num(raw_meta.get("d"), fallback_d, 5.0))
    page.set_viewport_size({"width": w, "height": h})
    page.evaluate("() => document.fonts.ready")
    chart_error = page.evaluate("""() => document.querySelector(
        '#viz-host[data-error], #effects-host[data-error], #remocn-host[data-error]')?.dataset.error""")
    if chart_error:
        browser.close()
        sys.exit(f"版式数据无效：{chart_error}")
    has_tl = page.evaluate("() => !!(window.__timelines && window.__timelines.root)")
    if not has_tl:
        browser.close()
        detail = "；".join(errs[:3]) if errs else "页面脚本未注册 window.__timelines.root（可能是版式参数格式不合法）"
        sys.exit(f"版式页面初始化失败：{detail}")
    if raw_meta.get("d") is None and not (fallback_d and fallback_d > 0):
        try:
            tl_d = _pos_num(page.evaluate("() => window.__timelines.root.duration()"))
            if tl_d and 0.5 <= tl_d <= 60.0:
                d = round(tl_d, 2)
        except Exception:
            pass
    return browser, page, {"w": w, "h": h, "d": d}


def seek(page, t):
    page.evaluate("""async t=>{
      window.__timelines.root.seek(t,false);
      if(typeof window.ODSeek==='function')await window.ODSeek(t);
      for(const a of document.getAnimations()){a.pause();a.currentTime=t*1000}
      await document.fonts.ready;
      await Promise.all([...document.images].filter(i=>i.src&&!i.complete).map(i=>i.decode()));
    }""",t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html"); ap.add_argument("out")
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--crf", type=int, default=14)
    ap.add_argument("--samples",type=int,choices=[1,2,4],default=1)
    ap.add_argument("--snapshot", default="")
    ap.add_argument("--transparent", action="store_true", help="输出带 Alpha 透明通道（截图为透明 PNG，视频为 ProRes 4444 .mov）")
    ap.add_argument("--width", type=int, default=0); ap.add_argument("--height", type=int, default=0)
    ap.add_argument("--duration", type=float, default=0.0)
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser, page, meta = open_page(pw, a.html, fallback_w=a.width, fallback_h=a.height, fallback_d=a.duration)
        clip = {"x": 0, "y": 0, "width": meta["w"], "height": meta["h"]}
        if a.snapshot:
            out = Path(a.out); out.mkdir(parents=True, exist_ok=True); files = []
            for k, t in enumerate(float(x) for x in a.snapshot.split(",")):
                t = min(t, meta["d"]); seek(page, t)
                f = out / f"frame-{k:02d}-at-{t:g}s.png"; page.screenshot(path=str(f), clip=clip, omit_background=bool(a.transparent)); files.append(str(f))
            browser.close(); print(json.dumps({"snapshots": files})); return
        total = round(meta["d"] * a.fps)
        if a.transparent:
            ff_cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(a.fps), "-c:v", "png", "-i", "-",
                      "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-vendor", "apl0", a.out]
        else:
            ff_cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", str(a.fps), "-c:v", "png", "-i", "-",
                      "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", str(a.crf), "-preset", "medium", "-movflags", "+faststart", a.out]
        n=a.samples
        if n>1:
            ff_cmd[ff_cmd.index("-framerate")+1]=str(a.fps*n)
            at=ff_cmd.index("-i")+2
            ff_cmd=ff_cmd[:at]+["-vf",f"tmix=frames={n},select='eq(mod(n\\,{n})\\,{n-1})',setpts=N/({a.fps}*TB)","-r",str(a.fps)]+ff_cmd[at:]
        ff = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
        for i in range(total):
            for j in range(n):
                seek(page, max(0,(i+((j+.5)/n-.5)*.5)/a.fps))
                ff.stdin.write(page.screenshot(type="png", clip=clip, omit_background=bool(a.transparent)))
            if i % 30 == 0:
                print(json.dumps({"progress": round(i / total, 3)}), flush=True)
        ff.stdin.close(); ff.wait(); browser.close()
        if ff.returncode != 0:
            sys.exit("ffmpeg 失败")
        print(json.dumps({"out": a.out, "frames": total, "size": [meta["w"], meta["h"]], "duration": meta["d"], "transparent": bool(a.transparent)}))


if __name__ == "__main__":
    main()
