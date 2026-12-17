#!/usr/bin/env python3
"""把横版圈注改排成竖版：标签移到目标正上方（放不下就放正下方），水平居中于目标，箭头竖直指向目标。
竖版画面窄，标签放侧边会逼迫镜头缩小；上下排列后镜头能放大到 1.6–2 倍。
用法: relayout_vertical.py <annotations.json> <out.json> [--gap 26]"""
import argparse, json, copy
ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--gap", type=float, default=26, help="标签与目标的间距")
ap.add_argument("--size", type=float, default=0, help="竖版标签字号（0 = 沿用原字号）")
a = ap.parse_args()
d = json.load(open(a.src, encoding="utf-8")); RW, RH = d["canvas"]
out = copy.deepcopy(d)
def overlaps(r, other):
    return not (r[2] < other["x"] or r[0] > other["x"] + other["w"] or r[3] < other["y"] or r[1] > other["y"] + other["h"])
for idx, ann in enumerate(out["annotations"]):
    orig = copy.deepcopy(ann)
    if not ann.get("label"):
        continue
    if a.size: ann["size"] = a.size
    size = ann.get("size", 46); lw = len(ann["label"]) * size * 1.02 + 24; lh = size * 1.35
    cx = ann["x"] + ann["w"] / 2
    lx = min(max(10, cx - lw / 2), RW - 10 - lw)
    above_y = ann["y"] - a.gap - lh - 40              # 40 = 留给箭头
    if above_y >= 8:
        ann["ly"] = round(above_y); ann["arrow"] = {"from": [cx, above_y + lh + 4], "to": [cx, ann["y"] - 6], "bend": 0.12}
    else:
        below_y = ann["y"] + ann["h"] + a.gap + 40
        if below_y + lh > RH - 8:                     # 目标太高（如整列菜单），上下都放不下：保留原侧边位置
            continue
        ann["ly"] = round(below_y); ann["arrow"] = {"from": [cx, ann["ly"] - 4], "to": [cx, ann["y"] + ann["h"] + 6], "bend": 0.12}
    ann["lx"] = round(lx)
    # 新位置若压到同时出现的其他标注目标，退回原侧边位置
    lr = [ann["lx"], ann["ly"], ann["lx"] + lw, ann["ly"] + lh]
    if any(overlaps(lr, o) for j, o in enumerate(d["annotations"]) if j != idx and o["in"] < ann["out"] and ann["in"] < o["out"]):
        ann.update({k: orig[k] for k in ("lx", "ly", "arrow") if k in orig})
json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for z in out["annotations"]:
    print(z.get("label"), z.get("lx"), z.get("ly"))
