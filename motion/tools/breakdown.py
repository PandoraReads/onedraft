#!/usr/bin/env python3
"""对标拆解 · 素材准备：把一条对标视频变成"可分析的材料包"，交给 Agent（多模态）做结构判断。
用法: breakdown.py <视频> <输出目录> [--title 标题] [--cover 封面图] [--creator 博主] [--platform 平台] [--url 链接] [--likes 数据]
产出（输出目录里）：
  meta.json        画幅、时长、帧率 + 标题 / 博主 / 平台 / 链接 / 数据（爆款三要素之一：标题，原文严格记录）
  cover.*          封面图（爆款三要素之一）：有 --cover 用原封面；没有则取第一帧并标注"待补原封面"
  opening_sheet.png 开头 5 秒每 0.5 秒一帧（爆款三要素之一：开头），opening.json 记录开头原话逐字
  clips/shot_XXX.mp4 每个镜头的低清小片段，用来分析动效 / motion 风格（只做内部参考，不复用）
  transcript.json  本地转写（逐字时间戳 + 标点）
  shots.json       镜头切分：[{i, start, end, dur, frame}]
  sheet_XX.png     关键帧联系表（每格标镜头号和时间），供 Agent 看画面
  stats.json       节奏统计：镜头数、平均镜头时长、语速（字/秒）、前 3 秒文案（钩子）、字幕密度
之后由 Agent 按数据目录 breakdown/SCHEMA.md（源码仓库里是 examples/breakdown/SCHEMA.md）写 breakdown.json（结构、镜头类型、包装元素、入库候选）。
只拆结构、不搬运：材料包只在本地用于分析，不复用原片画面和文案。
"""
import argparse, json, os, re, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--scene", type=float, default=0.3)
ap.add_argument("--cols", type=int, default=4)
ap.add_argument("--min-shot", type=float, default=0.4)
for k in ("title", "cover", "creator", "platform", "url", "likes"): ap.add_argument("--" + k, default="")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
run = lambda cmd, **k: subprocess.run(cmd, check=True, capture_output=True, text=True, **k)

# ---- meta ----
pr = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "json", a.video]).stdout)
v = next(s for s in pr["streams"] if s["codec_type"] == "video")
dur = float(pr["format"]["duration"]); W, H = v["width"], v["height"]
n_, d_ = map(int, v["r_frame_rate"].split("/")); fps = n_ / d_
meta = {"duration": round(dur, 2), "width": W, "height": H, "fps": round(fps, 2), "aspect": "9x16" if H > W else "16x9" if W / H > 1.5 else "other"}
meta.update({k: getattr(a, k) for k in ("title", "creator", "platform", "url", "likes")})
import shutil
if a.cover:
    ext = os.path.splitext(a.cover)[1] or ".jpg"; shutil.copy(a.cover, f"{a.out}/cover{ext}"); meta["cover"] = f"cover{ext}"; meta["cover_source"] = "原封面"
else:
    run(["ffmpeg", "-v", "error", "-y", "-ss", "0", "-i", a.video, "-frames:v", "1", f"{a.out}/cover_firstframe.jpg"])
    meta["cover"] = "cover_firstframe.jpg"; meta["cover_source"] = "第一帧（待补原封面截图）"
if not a.title: meta["title_note"] = "待补：平台上的原标题"
json.dump(meta, open(f"{a.out}/meta.json", "w"), ensure_ascii=False, indent=1)

# ---- 转写 ----
wav = f"{a.out}/audio16k.wav"
run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-ac", "1", "-ar", "16000", wav])
run([sys.executable, f"{HERE}/transcribe.py", wav, f"{a.out}/transcript.json"])
tr = json.load(open(f"{a.out}/transcript.json", encoding="utf-8"))

# ---- 镜头切分 ----
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", a.video, "-vf", f"select='gt(scene,{a.scene})',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True)
cuts = [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]
bounds = [0.0]
for c in cuts:
    if c - bounds[-1] >= a.min_shot: bounds.append(c)
if len(bounds) > 1 and dur - bounds[-1] < a.min_shot: bounds[-1] = dur   # 片尾最后一刀离结尾太近：并进上一个镜头，不然抽不出帧
else: bounds.append(dur)
shots = []
for i in range(len(bounds) - 1):
    s, e = bounds[i], bounds[i + 1]; mid = s + (e - s) / 2
    f = f"{a.out}/frames/shot_{i:03d}.jpg"; os.makedirs(os.path.dirname(f), exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{mid:.3f}", "-i", a.video, "-frames:v", "1", "-vf", "scale=-2:480", f])
    shots.append({"i": i, "start": round(s, 2), "end": round(e, 2), "dur": round(e - s, 2), "frame": os.path.relpath(f, a.out)})
json.dump(shots, open(f"{a.out}/shots.json", "w"), ensure_ascii=False, indent=1)

# ---- 联系表 ----
try:
    import glob
    # 联系表上要写中文：用系统自带的中文字体（各版本 macOS、Windows 的位置不一样，清单在 workbench/od_paths.py），Linux 去 /usr/share/fonts 里找
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "workbench"))
    try: import od_paths as _OP; cjk = [_OP.cjk_font_file()]
    except Exception: cjk = []
    ttf = [p for p in cjk if p and os.path.exists(p)] or [p for p in ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf",) if os.path.exists(p)] or \
        (glob.glob("/usr/share/fonts/**/*CJK*.*", recursive=True) + glob.glob("/usr/share/fonts/**/*.ttf", recursive=True))
    font = ImageFont.truetype(ttf[0], 22) if ttf else ImageFont.load_default()
except Exception:
    font = ImageFont.load_default()
per = a.cols * 4
for k in range(0, len(shots), per):
    group = shots[k:k + per]
    ims = [Image.open(f"{a.out}/{s['frame']}") for s in group]
    tw = max(i.width for i in ims); th = max(i.height for i in ims) + 30
    rows = (len(ims) + a.cols - 1) // a.cols
    sheet = Image.new("RGB", (tw * a.cols, th * rows), "white"); dr = ImageDraw.Draw(sheet)
    for j, (im, s) in enumerate(zip(ims, group)):
        x, y = (j % a.cols) * tw, (j // a.cols) * th
        sheet.paste(im, (x, y + 30)); dr.text((x + 6, y + 4), f"#{s['i']}  {s['start']:.1f}-{s['end']:.1f}s", fill="black", font=font)
    sheet.save(f"{a.out}/sheet_{k // per:02d}.png")

# ---- 开头 5 秒：逐帧 + 逐字 ----
os.makedirs(f"{a.out}/opening", exist_ok=True); ofs = []
t = 0.0
while t < min(5.0, dur - 0.05):
    f = f"{a.out}/opening/{t:04.1f}.jpg"; run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", a.video, "-frames:v", "1", "-vf", "scale=-2:400", f]); ofs.append((t, f)); t += 0.5
if ofs:
    ims = [Image.open(f) for _, f in ofs]; tw, th = ims[0].width, ims[0].height + 30; cols = 5
    sh = Image.new("RGB", (tw * cols, th * ((len(ims) + cols - 1) // cols)), "white"); dr = ImageDraw.Draw(sh)
    for j, (im, (tt, _)) in enumerate(zip(ims, ofs)):
        x, y = (j % cols) * tw, (j // cols) * th; sh.paste(im, (x, y + 30)); dr.text((x + 6, y + 4), f"{tt:.1f}s", fill="black", font=font)
    sh.save(f"{a.out}/opening_sheet.png")
op_tokens = [t for g in tr["segments"] for t in g.get("tokens", []) if t["start"] < 8.0]
first_seg = tr["segments"][0] if tr["segments"] else {}
json.dump({"first_3s": "".join(t["t"] for t in op_tokens if t["start"] < 3), "first_5s": "".join(t["t"] for t in op_tokens if t["start"] < 5),
           "first_8s": "".join(t["t"] for t in op_tokens), "first_sentence_punct": first_seg.get("text_punct") or first_seg.get("text", "")},
          open(f"{a.out}/opening.json", "w"), ensure_ascii=False, indent=1)

# ---- 每个镜头的小片段（分析动效用） ----
os.makedirs(f"{a.out}/clips", exist_ok=True)
for s in shots:
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(s["start"]), "-t", str(max(s["dur"], 0.3)), "-i", a.video, "-an", "-vf", "scale=-2:360", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", f"{a.out}/clips/shot_{s['i']:03d}.mp4"])

# ---- 节奏统计 ----
text = "".join(g.get("text_punct") or g["text"] for g in tr["segments"])
chars = len(re.sub(r"[\s，。？！；、,.?!;：:]", "", text))
speech = sum(g["end"] - g["start"] for g in tr["segments"])
hook = "".join(t["t"] for g in tr["segments"] for t in g.get("tokens", []) if t["start"] < 3.0)
lens = [s["dur"] for s in shots]
stats = {"shots": len(shots), "avg_shot": round(sum(lens) / len(lens), 2), "max_shot": max(lens), "min_shot": min(lens),
         "shots_per_10s": round(len(shots) / dur * 10, 2), "chars": chars, "chars_per_sec": round(chars / max(speech, 1e-6), 2),
         "speech_ratio": round(speech / dur, 2), "hook_first_3s": hook, "full_text": text}
json.dump(stats, open(f"{a.out}/stats.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in stats.items() if k != "full_text"}, ensure_ascii=False))
print(f"联系表：{(len(shots) + per - 1) // per} 张")
