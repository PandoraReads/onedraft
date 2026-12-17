#!/usr/bin/env python3
"""用关键帧模拟剪映效果，出竖版预览（静帧或整段视频）。背景 = 同一画面放大铺满 + 高斯模糊（近似剪映"背景模糊"）。
用法: preview_camera.py <合成好的横版录屏.mp4> <camera.json> <out> [--times 5,12] [--audio 源] """
import argparse, json, subprocess, numpy as np
from PIL import Image, ImageFilter
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("cam"); ap.add_argument("out")
ap.add_argument("--times", default=""); ap.add_argument("--audio", default=""); ap.add_argument("--fps", type=int, default=30)
a = ap.parse_args()
cam = json.load(open(a.cam, encoding="utf-8")); CW, CH = cam["canvas"]; K = cam["keyframes"]
def at(t):
    if t <= K[0]["t"]: return K[0]
    for k0, k1 in zip(K, K[1:]):
        if k0["t"] <= t <= k1["t"]:
            u = (t - k0["t"]) / max(1e-6, k1["t"] - k0["t"]); return {p: k0[p] + (k1[p] - k0[p]) * u for p in ("scale", "tx", "ty")}
    return K[-1]
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", a.src], capture_output=True, text=True).stdout.strip().split(",")
SW, SH = int(probe[0]), int(probe[1]); fit = min(CW / SW, CH / SH)
def compose(img, t):
    st = at(t); s = st["scale"]
    bgs = max(CW / SW, CH / SH); bg = img.resize((int(SW * bgs) + 1, int(SH * bgs) + 1)).filter(ImageFilter.GaussianBlur(28))
    canvas = bg.crop(((bg.width - CW) // 2, (bg.height - CH) // 2, (bg.width - CW) // 2 + CW, (bg.height - CH) // 2 + CH))
    fw, fh = int(SW * fit * s), int(SH * fit * s); fg = img.resize((fw, fh), Image.LANCZOS)
    cx, cy = CW / 2 + st["tx"] * CW / 2, CH / 2 - st["ty"] * CH / 2
    canvas.paste(fg, (int(cx - fw / 2), int(cy - fh / 2))); return canvas
def frames(ss=None):
    cmd = ["ffmpeg", "-loglevel", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", a.src] + (["-frames:v", "1"] if ss is not None else ["-r", str(a.fps)]) + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE); n = SW * SH * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield Image.frombytes("RGB", (SW, SH), b)
if a.times:
    for t in map(float, a.times.split(",")):
        compose(next(frames(t)), t).save(f"{a.out}_{t}.png")
else:
    enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{CW}x{CH}", "-r", str(a.fps), "-i", "-"]
        + (["-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"] if a.audio else []) + ["-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
    for i, f in enumerate(frames()):
        enc.stdin.write(compose(f, i / a.fps).tobytes())
    enc.stdin.close(); enc.wait()
