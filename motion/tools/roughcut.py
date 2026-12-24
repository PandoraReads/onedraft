#!/usr/bin/env python3
"""口播粗剪：从逐字时间戳找出 重录（NG 重说）、长停顿，生成剪辑点。
用法: roughcut.py <transcript.json> <out.json> [--keep last|longest] [--max-pause 0.6]
输出 out.json：
  cuts        [{src_start, src_end}]  原素材上要保留的区间（直接喂给 timeline.json 的 aroll.cuts）
  transcript  剪辑后时间轴上的转写（字幕、自动音效、BGM 闪避都用它）
  removed     [{start, end, text, reason}] 被剪掉的部分，给人看
  takes       重录组：每组所有版本 + 当前选中的版本，方便换一条
规则：
  1. 重录：后面 20 秒内有一句和它开头相同（≥4 字），这一组算同一句话的几次尝试；
     说了半截的（是组里另一句的开头）一律剪掉；完整的有多条时按 --keep 选（默认 last：最后一次）。
  2. 停顿：句内字与字间隔 > --max-pause 秒的地方剪掉，两边各留 0.12 秒。
  3. 句间：句与句之间只留 0.12 秒头 + 0.25 秒尾，长静音全部剪掉。
--mode screencast（录屏即口播）：不说话的时候画面上往往在操作，所以静音段不剪：
  - 句内停顿、句间 ≤ --gap-keep 秒的空隙原样保留；
  - 更长的空隙加速播放（最多 --max-speed 倍，压到原长的 1/4 左右，至少留 --gap-keep 秒）；
    带 --motion-gaps 时空隙按画面切成「操作 / 干等 / 操作」几段，干等狠加速、有操作的段保守加速；
  - 开头、结尾的静音各留 1 秒；重录仍按规则 1 剪掉。
  cuts 里加速的段带 "speed"。
--keep-pause-at 秒 --pause 秒（12-17 剪辑设计的重点句前留拍）：起点落在这个时间附近的保留段，从这个时间往前留 --pause 秒静音。
  这个时间写重点句实际出声的时刻（转写的字时间常比真开口晚，工作台用音频量过再传进来）；--speech-end 写上一句实际收声的时刻，
  上一段尾巴上本来就会留下的静音算进 --pause 里，所以实际留的静音就是 --pause 秒（自然停顿不够长就有多少留多少）。
  实际留了多少写进 report.key_pause。重点句紧跟在上一句后面、中间没有剪点时（转写常把几句并在一段里）不另外加静音：
  这一段原样保留，它前面的自然停顿有多长留多长，report.key_pause 里带 "natural": 1。
  录屏即口播模式空隙本来就保留，不用管。
"""
import argparse, json, re

ap = argparse.ArgumentParser()
ap.add_argument("transcript"); ap.add_argument("out")
ap.add_argument("--keep", default="last", choices=["last", "longest"])
ap.add_argument("--max-pause", type=float, default=0.6)
ap.add_argument("--mode", default="talking", choices=["talking", "screencast"])
ap.add_argument("--gap-keep", type=float, default=1.5)
ap.add_argument("--max-speed", type=float, default=4.0)
ap.add_argument("--src-dur", type=float, default=0, help="素材总时长（录屏即口播：结尾留 1 秒用）")
ap.add_argument("--take", default="{}", help='手动指定重录组用哪条：{"组号": 版本序号}')
ap.add_argument("--keep-pause-at", type=float, default=None, help="重点句实际出声在源素材里的秒数：从这往前留 --pause 秒静音")
ap.add_argument("--pause", type=float, default=0.45, help="重点句前留多少秒静音（默认 0.45）")
ap.add_argument("--tail", type=float, default=0.0, help="最后一句说完以后结尾再多留多少秒（片尾卡：没有口播、只放版式的收尾画面）；默认不留，给了 --src-dur 就不超过素材长度")
ap.add_argument("--speech-end", type=float, default=None, help="上一句实际收声的秒数（和 --keep-pause-at 一起用）：上一段尾巴上留着的静音算进 --pause")
ap.add_argument("--motion-gaps", default="", help="JSON [[st,en,max_speed],...]：空隙里每一段画面的建议上限倍速（工作台抽帧算的；首尾相接的几段落在同一个空隙里，空隙就按它们切开、各按各的速度）")
a = ap.parse_args()
PRE, POST, TOK = 0.12, 0.25, 0.3

MOTION = []
if a.motion_gaps:
    try: MOTION = json.load(open(a.motion_gaps, encoding="utf-8"))
    except Exception: MOTION = []

tr = json.load(open(a.transcript, encoding="utf-8"))
segs = [s for s in tr["segments"] if s.get("tokens")]
norm = lambda s: re.sub(r"[\s，。？！；、,.?!;]", "", s)
texts = [norm("".join(t["t"] for t in s["tokens"])) for s in segs]

# ---- 1. 重录分组 ----
group = [None] * len(segs); groups = []
for i in range(len(segs)):
    if group[i] is not None: continue
    g = [i]
    for j in range(i + 1, len(segs)):
        if segs[j]["start"] - segs[g[-1]]["end"] > 20: break
        k = min(4, len(texts[i]), len(texts[j]))
        if k >= 4 and texts[j][:k] == texts[i][:k]:
            g.append(j)
    if len(g) > 1:
        for x in g: group[x] = len(groups)
        groups.append(g)

choice = json.loads(a.take)
drop = {}
takes = []
for gi, g in enumerate(groups):
    partial = [x for x in g if any(y != x and texts[y].startswith(texts[x]) and len(texts[y]) > len(texts[x]) for y in g)]
    full = [x for x in g if x not in partial]
    pick = full[-1] if a.keep == "last" else max(full, key=lambda x: len(texts[x]))
    if str(gi) in choice: pick = g[choice[str(gi)]]
    for x in g:
        if x != pick: drop[x] = "说了半截（重录）" if x in partial else "重录的另一版"
    takes.append({"group": gi, "picked": g.index(pick),
                  "versions": [{"start": segs[x]["start"], "end": segs[x]["end"], "text": texts[x],
                                "complete": x not in partial} for x in g]})

# ---- 2/3. 切段 ----
cuts, removed, new_segs, key_pause = [], [], [], {}
for i, s in enumerate(segs):
    if i in drop:
        removed.append({"start": s["start"], "end": s["end"], "text": texts[i], "reason": drop[i]}); continue
    tk = s["tokens"]; run = [tk[0]]
    pieces = []
    for prev, t in zip(tk, tk[1:]):
        if t["start"] - prev["start"] > a.max_pause + TOK:
            pieces.append(run); run = [t]
            removed.append({"start": prev["start"] + TOK, "end": t["start"], "text": "", "reason": "句内长停顿"})
        else:
            run.append(t)
    pieces.append(run)
    for p in pieces:
        kp = a.mode == "talking" and a.keep_pause_at is not None and -0.5 <= a.keep_pause_at - p[0]["start"] <= 0.8
        tail = 0.0
        if kp:   # 重点句：从实际出声往前留 --pause 秒静音；上一段尾巴上本来就留着的静音（--speech-end 到上一段末尾）算在里面
            tail = max(0.0, cuts[-1]["src_end"] - a.speech_end) if cuts and a.speech_end is not None else 0.0
            st = max(0.0, a.keep_pause_at - max(PRE, a.pause - tail))
        else:
            st = max(0, p[0]["start"] - PRE)
        en = p[-1]["start"] + TOK + POST
        if cuts and st <= cuts[-1]["src_end"]:
            if kp: key_pause = {"src": round(p[0]["start"], 3), "at": round(a.keep_pause_at, 3),
                                "kept": round(max(0.0, a.keep_pause_at - (a.speech_end if a.speech_end is not None else cuts[-1]["src_end"])), 3)}
            cuts[-1]["src_end"] = max(cuts[-1]["src_end"], en)
        else:
            cuts.append({"src_start": round(st, 3), "src_end": round(en, 3)})
            if kp: key_pause = {"src": round(p[0]["start"], 3), "at": round(a.keep_pause_at, 3), "kept": round(a.keep_pause_at - st + tail, 3)}
        new_segs.append((p, s.get("text_punct") if len(pieces) == 1 else None))  # 整句保留时沿用带标点的原文
        if (not kp and not key_pause and a.mode == "talking" and a.keep_pause_at is not None
                and p[0]["start"] + 0.8 < a.keep_pause_at <= p[-1]["start"] + TOK):
            # 12-24 重点句紧跟在上一句后面、中间没有剪点（转写常把几句并在一段里）：这一段原样保留，它前面的自然停顿有多少留多少
            j = next(i for i, t in enumerate(p) if t["start"] >= a.keep_pause_at - 0.3)
            sil0 = a.speech_end if a.speech_end is not None else p[j - 1]["start"] + TOK
            key_pause = {"src": round(p[j]["start"], 3), "at": round(a.keep_pause_at, 3),
                         "kept": round(max(0.0, a.keep_pause_at - max(sil0, cuts[-1]["src_start"])), 3), "natural": 1}
if a.tail > 0 and cuts:   # 片尾卡：口播结束以后多留 --tail 秒放收尾画面
    end = cuts[-1]["src_end"] + a.tail
    if a.src_dur > 0: end = min(end, a.src_dur)
    cuts[-1]["src_end"] = round(max(end, cuts[-1]["src_end"]), 3)

if a.mode == "screencast":
    # 以「保留的句子」为单位：句子之间的空隙保留或加速，重录段整段剪掉
    removed = [r for r in removed if r["reason"] != "句内长停顿"]
    kept = [s for i, s in enumerate(segs) if i not in drop]
    new_segs = [(s["tokens"], s.get("text_punct")) for s in kept]
    src_end_all = a.src_dur or tr.get("duration") or (segs[-1]["end"] + 1.0 if segs else 0)
    blocks = []   # 讲话块：[start, end]
    for s in kept:
        st = max(0, s["tokens"][0]["start"] - PRE); en = s["tokens"][-1]["start"] + TOK + POST
        if blocks and st - blocks[-1][1] <= 0.05: blocks[-1][1] = max(blocks[-1][1], en)
        else: blocks.append([st, en])
    cuts = []
    def add(st, en, sp=1.0):
        if en - st < 0.02: return
        if cuts and abs(cuts[-1]["src_end"] - st) < 1e-3 and cuts[-1].get("speed", 1.0) == sp: cuts[-1]["src_end"] = round(en, 3); return
        c = {"src_start": round(st, 3), "src_end": round(en, 3)}
        if sp != 1.0: c["speed"] = round(sp, 3)
        cuts.append(c)
    def gap_runs(st, en):
        """这个空隙里的运动分段 [(起, 止, 上限倍速)]，首尾相接盖住 [st, en]。--motion-gaps 的分段只量了空隙中间
        （两头各 0.3 秒没量）并进首尾段；完全没量的空隙是一整段 --max-speed（老行为）。"""
        rs = sorted((max(st, ms), min(en, me), min(sp, a.max_speed)) for ms, me, sp in MOTION if ms < en and me > st)
        runs = []
        for s0, s1, sp in rs:
            if runs and s0 <= runs[-1][1] + 0.01:   # 首尾相接的并起来；重叠的部分以先到的为准
                if sp == runs[-1][2]: runs[-1] = (runs[-1][0], max(runs[-1][1], s1), sp); continue
                s0 = runs[-1][1]
            if s1 - s0 > 0.01: runs.append((s0, s1, sp))
        if not runs: return [(st, en, a.max_speed)]
        runs[0] = (st, runs[0][1], runs[0][2]); runs[-1] = (runs[-1][0], en, runs[-1][2])
        return runs
    def gap(st, en):
        g = en - st
        if g <= a.gap_keep: add(st, en); return
        # 12-24 运动感知：干等狠加速、有操作的段保守加速，一个空隙可以切成几段（「等 5 秒 → 切窗口 → 开口」）
        runs = gap_runs(st, en)
        if sum((b - a_) / sp for a_, b, sp in runs) < a.gap_keep:   # 各段加完不够 gap_keep 秒：整段一个速度（最保守那档），至少留 gap_keep 秒
            ms = min(sp for _, _, sp in runs)
            target = max(a.gap_keep, g / ms, min(g, g / 4))
            add(st, en, min(ms, g / target)); return
        for s0, s1, sp in runs: add(s0, s1, sp)
    if blocks:
        add(max(0, blocks[0][0] - 1.0), blocks[0][0])
        dropped = [(segs[i]["start"], segs[i]["end"]) for i in drop]
        for k, (st, en) in enumerate(blocks):
            add(st, en)
            if k + 1 < len(blocks):
                nst = blocks[k + 1][0]
                # 两句之间如果夹着剪掉的重录，空隙按两段处理（重录本身剪掉）
                inner = sorted(d_ for d_ in dropped if d_[0] >= en - 0.05 and d_[1] <= nst + 0.05)
                if inner:
                    gap(en, max(en, inner[0][0] - PRE)); gap(min(nst, inner[-1][1] + POST), nst)
                else:
                    gap(en, nst)
        add(blocks[-1][1], min(src_end_all, blocks[-1][1] + 1.0))

# ---- 新时间轴上的转写 ----
def remap(t):
    acc = 0
    for c in cuts:
        sp = c.get("speed", 1.0)
        if c["src_start"] <= t <= c["src_end"]: return round(acc + (t - c["src_start"]) / sp, 3)
        acc += (c["src_end"] - c["src_start"]) / sp
    return None
out_tr = {"segments": []}
for p, txt in new_segs:
    toks = [dict(t, start=remap(t["start"])) for t in p]
    out_tr["segments"].append({"start": toks[0]["start"], "end": toks[-1]["start"] + TOK,
                               "text": "".join(t["t"] for t in p), "tokens": toks,
                               **({"text_punct": txt} if txt else {})})
src_len = segs[-1]["end"] if segs else 0
new_len = sum((c["src_end"] - c["src_start"]) / c.get("speed", 1.0) for c in cuts)
json.dump({"cuts": cuts, "transcript": out_tr, "removed": removed, "takes": takes,
           "report": {"src_speech_end": src_len, "new_duration": round(new_len, 2), **({"key_pause": key_pause} if key_pause and a.mode == "talking" else {})}},
          open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
fast = [c for c in cuts if c.get("speed")]
print(f"保留 {len(cuts)} 段，成片 {new_len:.1f} 秒" + (f"（{len(fast)} 段操作空隙加速）" if fast else ""))
if key_pause and a.mode == "talking":
    print(f"  重点句前{'自然停顿' if key_pause.get('natural') else '留拍'} {key_pause['kept']:.2f} 秒"
          + ("（紧跟上一句、没有剪点）" if key_pause.get("natural") else "") + f"（实际出声 {key_pause['at']:.2f} 秒处）")
for r in removed: print(f"  剪掉 {r['start']:.2f}–{r['end']:.2f} {r['reason']} {r['text']}")
for t in takes:
    print(f"  重录组 {t['group']}：选第 {t['picked']+1} 条 / 共 {len(t['versions'])} 条")
