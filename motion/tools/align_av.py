#!/usr/bin/env python3
"""声画对齐：录屏和讲解是两个素材时，按讲解重排录屏节奏，让"画面出现"对上"说到它"。

输入：
  annotations.json  —— screen-annotate 的数据；每条可加
        say: "讲解里的关键词"    → 锚点：画面时刻 in  对齐到  讲解里说到 say 的时刻
        anchor: false            → 不作锚点，只跟随换算
  transcript.json   —— tools/transcribe.py 的输出（逐字时间戳）
  --video-dur       —— 录屏视频流时长（秒）
  --audio-dur       —— 讲解音频时长（秒）
输出（JSON）：
  segments: 录屏分段 [{src_start, src_end, speed, dst_start, dst_end}]，用于剪映里分段变速
  annotations: 换算到新时间轴的标注（直接喂给 screen-annotate 渲染）
  report: 每个锚点的 画面时刻 → 讲解时刻、实际落点、误差
规则：变速限制在 [min_speed, max_speed]；超出时就近满足，误差顺延到下一段。
"""
import argparse, json

ap = argparse.ArgumentParser()
ap.add_argument("annotations"); ap.add_argument("transcript"); ap.add_argument("out")
ap.add_argument("--video-dur", type=float, required=True)
ap.add_argument("--audio-dur", type=float, required=True)
ap.add_argument("--min-speed", type=float, default=0.5)
ap.add_argument("--max-speed", type=float, default=5.0)
ap.add_argument("--lead", type=float, default=0.15, help="画面比讲解提前多少秒出现（默认 0.15，看到再听到更自然）")
a = ap.parse_args()

data = json.load(open(a.annotations, encoding="utf-8"))
tr = json.load(open(a.transcript, encoding="utf-8"))
toks = [t for s in tr["segments"] for t in s["tokens"]]
text = "".join(t["t"] for t in toks)

def say_time(kw):
    i = text.find(kw)
    if i < 0:
        raise SystemExit(f"讲解里找不到关键词：{kw}")
    c = 0
    for t in toks:
        if c + len(t["t"]) > i:
            return t["start"]
        c += len(t["t"])

# 1) 锚点：(画面时刻, 目标时刻)
anchors = [(0.0, 0.0)]
for ann in data["annotations"]:
    if ann.get("say") and ann.get("anchor", True):
        anchors.append((ann["in"], max(0.0, say_time(ann["say"]) - a.lead)))
anchors.append((a.video_dur, a.audio_dur))
anchors.sort()

# 2) 逐段变速（带限幅，误差顺延）
segs, report, dst = [], [], 0.0
for (v0, _), (v1, t1) in zip(anchors, anchors[1:]):
    src = v1 - v0
    if src <= 0.01:
        continue
    want = max(0.05, t1 - dst)
    speed = min(a.max_speed, max(a.min_speed, src / want))
    out = src / speed
    segs.append({"src_start": round(v0, 3), "src_end": round(v1, 3), "speed": round(speed, 4),
                 "dst_start": round(dst, 3), "dst_end": round(dst + out, 3)})
    dst += out
    report.append({"画面": round(v1, 2), "讲解": round(t1, 2), "落点": round(dst, 2), "误差": round(dst - t1, 2), "倍速": round(speed, 2)})

def remap(t):
    for s in segs:
        if s["src_start"] <= t <= s["src_end"]:
            return s["dst_start"] + (t - s["src_start"]) / s["speed"]
    return segs[-1]["dst_end"]

new = dict(data)
new["annotations"] = []
for ann in data["annotations"]:
    n = dict(ann); n["in"] = round(remap(ann["in"]), 3); n["out"] = round(remap(ann["out"]), 3)
    if n["out"] - n["in"] < 1.2:            # 变速后太短的标注至少留 1.2 秒
        n["out"] = round(n["in"] + 1.2, 3)
    new["annotations"].append(n)
new["duration"] = round(dst, 3)
json.dump({"segments": segs, "annotations": new, "report": report}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in report:
    print(r)
print("总时长", round(dst, 2), "讲解", a.audio_dur)
