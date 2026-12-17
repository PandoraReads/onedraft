#!/usr/bin/env python3
"""剪辑自检（数据级，12-17）：时间线拼好以后照剪辑设计核对一遍，一行一条，明细写 work/edit_report.json。
用法: edit_report.py <项目目录>
读项目目录下的 project.json、导演稿，和 work/ 里的 timeline.json、align.json、captions.json。
查的是数据对不对得上：重点句有没有留拍、留素句和重点句上有没有多余的东西、多久没出新画面、转场 / 音效 / 字幕的数。
成片级的东西（口型、响度、抽帧、听感）这里查不了，导出后另行验。
"""
import json, sys, time
from pathlib import Path

FIRST_MAX, GAP_MAX = 3.0, 8.0       # 首个画面事件最晚几秒出现；最长多少秒没出新画面要提醒（可改）
TR_MAX, CAP_MAX, CAP_MIN = 6, 14, 0.6   # 转场最多几个；字幕超过几个字算长、短于几秒算挤

D = Path(sys.argv[1]); Wd = D / "work"
j = lambda f: json.load(open(f, encoding="utf-8")) if Path(f).exists() else {}
p = j(D / "project.json"); sc = j(D / p.get("script", "script.json")) if p.get("script") else {}
tl = j(Wd / "timeline.json"); al = {a["id"]: a for a in j(Wd / "align.json")}
caps = j(Wd / "captions.json").get("captions") or []
total = float(tl.get("duration") or 0)
out, rows = [], []
def say(text, warn=False):
    out.append(("△ " if warn else "") + text); rows.append({"level": "warn" if warn else "info", "text": text})

# ---- 剪辑设计：重点句留拍、留素句 / 重点句上的东西 ----
ed = tl.get("edit") or {}
if not ed:
    if sc.get("lines"): say("导演稿里没有剪辑设计（edit_design）：没定重点句，粗剪不留拍，留素句也不管", warn=True)
else:
    k = ed["key_line"]; q = ed.get("quiet"); ps = ed.get("pause") or 0.0   # quiet：有背景音乐时音乐先收的区间；pause：粗剪实际留的拍
    txt = next((l.get("text", "") for l in sc.get("lines", []) if l.get("id") == k), "")
    say(f"重点句 {k}「{txt[:18]}」落在 {ed['key_at']:.1f} 秒，" + (f"前留拍 {q[1] - q[0]:.2f} 秒" if q else (f"前留拍 {ps:.2f} 秒（这条没有背景音乐，不用收）" if ps else "前没留拍（从「粗剪」起重跑才有）")), warn=not (q or ps))
    ids = [i for i in al if al[i].get("start") is not None]
    def where(t):   # t 落在哪一句里：算到下一句开头为止（不含），正好在开头上的算后一句的
        for n_, i in enumerate(ids):
            hi = al[ids[n_ + 1]]["start"] if n_ + 1 < len(ids) else al[i]["span_end"]
            if al[i]["start"] <= t < hi or (n_ == len(ids) - 1 and t <= hi): return i
        return None
    plain = {x for _, _, x in ed.get("plain", []) if x != k}
    on_plain, on_key = [], []
    def look(kind, items, tf):
        for x in items:
            w = where(tf(x))
            if w in plain: on_plain.append(f"{kind}「{x.get('name') or x.get('sound')}」（{x.get('why') or '包装'}·{w}）")
            elif w == k: on_key.append(f"{kind}「{x.get('name') or x.get('sound')}」（{x.get('why') or '包装'}）")
    look("贴纸", tl.get("stickers", []), lambda x: x["at"]); look("人物特效", tl.get("effects", []), lambda x: x["start"])
    look("音效", tl.get("sfx", []), lambda x: x["at"]); look("转场", tl.get("transitions", []), lambda x: x["at"])
    if on_plain or len(on_key) > 1:
        say("留素句上不该有、重点句上强调只留一种：" + "、".join(on_plain + on_key), warn=True)

# ---- 节奏：画面事件（版式 / 录屏 / 素材 / 标题 / 贴纸 / 特效 / 转场 开始的那一刻）----
ev = sorted({round(x["start"], 2) for x in tl.get("overlays", []) if x.get("track") in ("版式", "录屏", "B-roll", "叠加版式")}
            | {round(x["start"], 2) for x in tl.get("titles", [])} | {round(x["start"], 2) for x in tl.get("effects", [])}
            | {round(x["at"], 2) for x in tl.get("stickers", [])} | {round(x["at"], 2) for x in tl.get("transitions", [])})
pts = [0.0] + ev + [total]
g, ga, gb = max(((b - a, a, b) for a, b in zip(pts, pts[1:])), default=(0, 0, 0))
first = ev[0] if ev else total
say(f"首个画面事件 {first:.1f} 秒，最长 {g:.1f} 秒没出新画面（{ga:.1f}–{gb:.1f} 秒）", warn=first > FIRST_MAX or g > GAP_MAX)

# ---- 数量：转场、音效、字幕 ----
trs = tl.get("transitions", []); names = list(dict.fromkeys(x["name"] for x in trs))
say(f"转场 {len(trs)} 个" + (f"：{'、'.join(names[:6])}{'…' if len(names) > 6 else ''}" if trs else ""), warn=len(trs) > TR_MAX)
sf = tl.get("sfx", []); n_auto = sum(1 for x in sf if not str(x.get("why", "")).startswith("文案"))
say(f"音效 {len(sf)} 处（导演稿 {len(sf) - n_auto}、包装自动 {n_auto}）")
if caps:
    durs = [c["end"] - c["start"] for c in caps]; lng = [c for c in caps if len("".join(c["text"].split())) > CAP_MAX]
    say(f"字幕 {len(caps)} 条，最短 {min(durs):.2f} 秒，超 {CAP_MAX} 字 {len(lng)} 条" + (f"（如「{lng[0]['text'][:16]}」）" if lng else ""),
        warn=min(durs) < CAP_MIN or bool(lng))
say("以上只查了数据；口型、响度、抽帧、听感要在导出的成片上看")

(Wd / "edit_report.json").write_text(json.dumps(
    {"at": time.strftime("%Y-%m-%d %H:%M"), "duration": total, "rows": rows, "design": ed,
     "pace": {"first": first, "max_gap": round(g, 2), "gap_at": [round(ga, 2), round(gb, 2)]},
     "transitions": len(trs), "sfx": len(sf), "captions": len(caps)}, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(out))
