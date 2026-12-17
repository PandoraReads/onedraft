#!/usr/bin/env python3
"""竖版"放大跟随"镜头规划：让操作区始终在画面中心。
输入: screen-annotate 数据（canvas、annotations 的目标框 + 标签 + in/out）
输出: keyframes [{t, scale, tx, ty}]，tx/ty 为剪映单位（半个画布宽/高，上移为正），
      同一组关键帧同时用于录屏层和圈注层。
用法: camera.py <annotations.json> <out.json> [--canvas 1080x1920] [--max-zoom 2.2] [--min-zoom 1.25]
"""
import argparse, json

ap = argparse.ArgumentParser()
ap.add_argument("annotations"); ap.add_argument("out")
ap.add_argument("--canvas", default="1080x1920")
ap.add_argument("--max-zoom", type=float, default=2.2)
ap.add_argument("--min-zoom", type=float, default=1.25)
ap.add_argument("--fill", type=float, default=0.86, help="焦点区域占画面宽度的比例")
ap.add_argument("--move", type=float, default=0.6, help="推近/拉远用时（秒）")
ap.add_argument("--merge-gap", type=float, default=1.2, help="两个焦点间隔小于它就直接平移，不拉回全景")
ap.add_argument("--clamp-x", action="store_true", help="水平方向不露出录屏外的空白（会让靠边的焦点偏离中心）；默认不限制，露出部分由剪映背景模糊填充")
a = ap.parse_args()

CW, CH = map(int, a.canvas.split("x"))
data = json.load(open(a.annotations, encoding="utf-8"))
RW, RH = data["canvas"]                                  # 标注坐标空间（= 录屏比例）
fit = min(CW / RW, CH / RH)                              # 录屏"适应画布"时：标注坐标 → 画布像素
DW, DH = RW * fit, RH * fit                              # 录屏在 scale=1 时的显示尺寸

def boxes(ann):
    t = [ann["x"], ann["y"], ann["x"] + ann["w"], ann["y"] + ann["h"]]
    full = list(t)
    if ann.get("label"):
        size = ann.get("size", 46); lw = len(ann["label"]) * size * 1.02 + 24; lh = size * 1.35
        full = [min(t[0], ann["lx"]), min(t[1], ann["ly"]), max(t[2], ann["lx"] + lw), max(t[3], ann["ly"] + lh)]
    return t, full
union = lambda a_, b_: [min(a_[0], b_[0]), min(a_[1], b_[1]), max(a_[2], b_[2]), max(a_[3], b_[3])]

# 1) 合并时间重叠的标注 → 焦点段
items = sorted(data["annotations"], key=lambda z: z["in"])
groups = []
for ann in items:
    t, full = boxes(ann)
    if groups and ann["in"] < groups[-1]["out"]:
        g = groups[-1]; g["out"] = max(g["out"], ann["out"]); g["t"] = union(g["t"], t); g["r"] = union(g["r"], full)
    else:
        groups.append({"in": ann["in"], "out": ann["out"], "t": t, "r": full})

def state(g):
    """焦点 = 目标框中心（操作区居中优先）；放大倍数 = 以该中心能同时容纳目标和标签的最大值。"""
    t, r = g["t"], g["r"]
    cx, cy = (t[0] + t[2]) / 2, (t[1] + t[3]) / 2
    need_w = 2 * max(cx - r[0], r[2] - cx) * fit                 # 以目标为中心，左右对称地装下标签
    need_h = 2 * max(cy - r[1], r[3] - cy) * fit
    s = min(a.max_zoom, a.fill * CW / max(need_w, 1), 0.8 * CH / max(need_h, 1))
    s = max(1.0, min(s, a.max_zoom)); s = max(s, min(a.min_zoom, a.max_zoom)) if need_w * a.min_zoom <= CW * 1.02 else s
    u, v = cx / RW, cy / RH
    dx, dy = (u - .5) * DW * s, (v - .5) * DH * s
    if a.clamp_x:
        lim = max(0, (DW * s - CW) / 2); dx = max(-lim, min(lim, dx))
    return {"scale": round(s, 4), "tx": round(-dx / (CW / 2), 4), "ty": round(dy / (CH / 2), 4)}

OVER = {"scale": 1.0, "tx": 0.0, "ty": 0.0}
kfs = [dict(t=0.0, **OVER)]
for i, g in enumerate(groups):
    st = state(g); t_in = max(0.0, g["in"] - a.move - 0.1); t_arr = max(t_in + .2, g["in"] - 0.1)
    prev_out = groups[i - 1]["out"] if i else None
    if prev_out is None or g["in"] - prev_out >= a.merge_gap:
        kfs.append(dict(t=round(t_in, 3), **OVER))          # 从全景出发
    kfs.append(dict(t=round(t_arr, 3), **st))
    kfs.append(dict(t=round(g["out"], 3), **st))
    nxt_in = groups[i + 1]["in"] if i + 1 < len(groups) else None
    if nxt_in is None or nxt_in - g["out"] >= a.merge_gap:
        kfs.append(dict(t=round(g["out"] + a.move, 3), **OVER))
# 去掉时间倒序/重复
clean = []
for k in sorted(kfs, key=lambda z: z["t"]):
    if clean and k["t"] - clean[-1]["t"] < 0.05:
        clean[-1] = k
    else:
        clean.append(k)
json.dump({"canvas": [CW, CH], "fit": fit, "groups": groups, "keyframes": clean}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k in clean:
    print(k)
