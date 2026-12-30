#!/usr/bin/env python3
"""剪辑自检（数据级，12-17）：时间线拼好以后照剪辑设计核对一遍，一行一条，明细写 work/edit_report.json。
用法: edit_report.py <项目目录>
读项目目录下的 project.json、导演稿，和 work/ 里的 timeline.json、align.json、captions.json。
查的是数据对不对得上：重点句有没有留拍、留素句和重点句上有没有多余的东西、多久没出新画面、转场 / 音效 / 字幕的数。
成片级的东西（口型、响度、抽帧、听感）这里查不了，导出后另行验。
"""
import json, subprocess, sys, time
from pathlib import Path

FIRST_BASE, GAP_BASE = 3.0, 8.0       # 基础阈值；实际用时按时长缩放（短片标准更紧），见下
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"engine"))
from caption_flow import width, budget
CAP_MIN = .6

D = Path(sys.argv[1]); Wd = D / "work"
j = lambda f: json.load(open(f, encoding="utf-8")) if Path(f).exists() else {}
p = j(D / "project.json"); sc = j(D / p.get("script", "script.json")) if p.get("script") else {}
tl = j(Wd / "timeline.json"); al = {a["id"]: a for a in j(Wd / "align.json")}
caps = j(Wd / "captions.json").get("captions") or []
total = float(tl.get("duration") or 0)
# 12-24 阈值按时长缩放：60 秒和 5 分钟的片子不该用同一把尺（1 分钟片最长 8 秒没画面嫌久，5 分钟片很自然）
GAP_MAX = min(15.0, max(6.0, round(total * 0.15, 1)))
FIRST_MAX = min(5.0, max(2.0, round(total * 0.05, 1)))
TR_MAX = max(6, int(total / 25))   # 转场上限：约每 25 秒一个转场的密度
out, rows = [], []
def say(text, warn=False):
    out.append(("△ " if warn else "") + text); rows.append({"level": "warn" if warn else "info", "text": text})

# ---- 剪辑设计：重点句留拍、留素句 / 重点句上的东西 ----
ed = tl.get("edit") or {}
if not ed:
    if sc.get("lines"): say("导演稿里没有剪辑设计（edit_design）：没定重点句，粗剪不留拍，留素句也不管", warn=True)
else:
    k = ed["key_line"]; q = ed.get("quiet"); ps = float(ed.get("pause") or 0.0)   # quiet：有背景音乐时音乐先收的区间；pause：粗剪实际留的拍
    txt = next((l.get("text", "") for l in sc.get("lines", []) if l.get("id") == k), "")
    how = "自然停顿" if ed.get("natural") else "留拍"   # 12-24 重点句紧跟上一句时没有剪点，留的是它前面的自然停顿
    if ps:
        short = bool(ed.get("natural")) and ps < 0.2   # 停得太短算提醒：想多停半拍只能录的时候在它前面顿一下
        say(f"重点句 {k}「{txt[:18]}」落在 {ed['key_at']:.1f} 秒，前{how} {ps:.2f} 秒"
            + ("" if q else ("（这条没有背景音乐，不用收）" if not tl.get("bgm") else "（音乐没收）"))
            + ("：重点句紧跟上一句、停得很短，想多停半拍就在录的时候它前面顿一下" if short else ""),
            warn=short or (not q and bool(tl.get("bgm"))))
    else:
        say(f"重点句 {k}「{txt[:18]}」落在 {ed['key_at']:.1f} 秒，前没留拍（从「粗剪」起重跑才有）", warn=True)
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
ev = sorted({round(x["start"], 2) for x in tl.get("overlays", []) if x.get("clip_id") or x.get("track") in ("版式", "录屏", "B-roll", "叠加版式")}
            | {round(e["time"],2) for x in tl.get("overlays",[]) for e in x.get("events",[]) if "time" in e}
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
if caps and "captions" in tl:
    limit = budget((1920,1080) if p.get("aspect")=="16x9" else (1080,1920),tl["captions"])
    durs = [c["end"] - c["start"] for c in caps]
    lng = [c for c in caps if width(c["text"])>limit+.01]
    crossed = sum(a["end"]>b["start"]+.001 for a,b in zip(caps,caps[1:]))
    say(f"字幕 {len(caps)} 条，最短 {min(durs):.2f} 秒，超过建议宽度 {len(lng)} 条，时间重叠 {crossed} 处",
        warn=min(durs)<CAP_MIN-.001 or bool(lng) or bool(crossed))
main = tl.get("aroll") or {}
if isinstance(main,dict):
    spans = main.get("pip_spans") or []
    say(f"出镜运镜 {len(main.get('camera_spans') or [])} 段，口播小窗 {len(spans)} 段，共 {sum(s[1]-s[0] for s in spans):.1f} 秒")
# ---- 响度（12-24）：loudnorm 实测口播素材，不再只靠「导出后另行验」 ----
try:
    import re as _re
    _tgt = Wd / "aroll16k.wav"
    if _tgt.exists():
        _r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(_tgt), "-af",
                             "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                            capture_output=True, text=True, timeout=180)
        _m = None
        for _mm in _re.finditer(r"\{[^{}]*\}", _r.stderr):   # loudnorm 在 stderr 打 JSON，取最后一个完整对象
            try: _m = json.loads(_mm.group(0))
            except Exception: pass
        if _m and _m.get("input_i") not in (None, "-inf"):
            _ii, _tp = float(_m["input_i"]), float(_m.get("input_tp", -9) or -9)
            _warn = _ii < -20 or _ii > -10 or _tp > -1.0
            say(f"口播响度 {_ii:.1f} LUFS / 峰值 {_tp:.1f} dBTP（出片目标约 -16 LUFS、峰值不超 -1.5；"
                + ("偏轻，说话离麦远或素材本身轻" if _ii < -20 else "偏响" if _ii > -10 else "正常")
                + ("；峰值顶格，有削波风险" if _tp > -1.0 else "") + "）", warn=_warn)
except Exception as _ex:
    say(f"响度没量成（不影响其他检查）：{str(_ex)[:80]}")

say("以上只查了数据和响度；口型、抽帧、听感要在导出的成片上看")

(Wd / "edit_report.json").write_text(json.dumps(
    {"at": time.strftime("%Y-%m-%d %H:%M"), "duration": total, "rows": rows, "design": ed,
     "pace": {"first": first, "max_gap": round(g, 2), "gap_at": [round(ga, 2), round(gb, 2)]},
     "transitions": len(trs), "sfx": len(sf), "captions": len(caps)}, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(out))
