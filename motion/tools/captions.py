#!/usr/bin/env python3
"""从转写结果生成字幕条：标点断句 → 超长再按词边界拆 → 逐字时间戳定时。
用法: captions.py <transcript.json> <out.json> [--max 14] [--fix '{"错":"对"}']
输出: {"captions":[{"start","end","text"}]}
规则：
  - 先按 。？！，；、 断开；单条超过 --max 字时按 jieba 词边界再拆（不切断词）
  - 显示时去掉句末的 ，。；、（保留 ？！）
  - 每条最短 0.6 秒；下一条开始前结束
  - --fix 是识别错字修正表（同长度替换最安全；不同长度时时间按比例就近取）
"""
import argparse, json, re
import jieba

ap = argparse.ArgumentParser()
ap.add_argument("transcript"); ap.add_argument("out")
ap.add_argument("--max", type=int, default=14)
ap.add_argument("--fix", default="{}")
ap.add_argument("--vocab", default="", help="专用词表 JSON（engine/presets/vocab.json）：fixes 误识别→正确写法")
a = ap.parse_args()
FIX = {}
if a.vocab:
    FIX.update(json.load(open(a.vocab, encoding="utf-8")).get("fixes", {}))
FIX.update(json.loads(a.fix))          # 本条视频的临时修正优先
PUNCT = "，。？！；、,.?!;"

caps = []
tr = json.load(open(a.transcript, encoding="utf-8"))
for seg in tr["segments"]:
    toks = seg["tokens"]
    if not toks:
        continue
    raw = "".join(t["t"] for t in toks)
    times = [t["start"] for t in toks for _ in t["t"]]          # 每个原始字符的时间
    # 标点（模型恢复）挂在它前面那个原始字符上
    punct_after, ri = {}, 0
    for ch in (seg.get("text_punct") or raw):
        if ch in PUNCT:
            if ri > 0: punct_after[ri - 1] = ch
        elif ri < len(raw) and ch == raw[ri]:
            ri += 1
    # 通用规则：被空格拆开的单个大写字母合并（A I → AI，A P I → API）
    seg_fix = dict(FIX)
    for m in re.finditer(r"(?<![A-Za-z])[A-Z](?: [A-Z])+(?![A-Za-z])", raw):
        seg_fix.setdefault(m.group(0), m.group(0).replace(" ", ""))
    keys = sorted(seg_fix, key=len, reverse=True)                # 长的先匹配
    # 逐字应用修正表，记录每个输出字符对应的原始下标；修正值里的标点变成断点
    chars, i = [], 0                                            # [(字, 原始下标, 其后标点)]
    while i < len(raw):
        hit = next((k for k in keys if raw.startswith(k, i)), None)
        if hit:
            for ch in seg_fix[hit]:
                if ch in PUNCT and chars: chars[-1] = (chars[-1][0], chars[-1][1], ch)
                elif ch not in PUNCT: chars.append((ch, min(i + len(chars) - len(chars), i + len(hit) - 1), ""))
            if chars and punct_after.get(i + len(hit) - 1): chars[-1] = (chars[-1][0], chars[-1][1], punct_after[i + len(hit) - 1])
            i += len(hit)
        else:
            chars.append((raw[i], i, punct_after.get(i, ""))); i += 1
    # 1) 按标点切子句
    clauses, cur = [], []
    for c in chars:
        cur.append(c)
        if c[2]: clauses.append(cur); cur = []
    if cur: clauses.append(cur)
    # 2) 超长子句按词边界均分
    for cl in clauses:
        text = "".join(c[0] for c in cl); p = cl[-1][2]
        tail = p if p in "？！?!" else ""
        if len(text) <= a.max:
            caps.append((times[cl[0][1]], times[cl[-1][1]] + 0.3, text + tail)); continue
        n_parts = -(-len(text) // a.max); target = len(text) / n_parts
        buf, b0, pos = "", 0, 0
        for w in jieba.cut(text):
            if buf and len(buf) + len(w) > target + 2 and len(buf) >= target * 0.6:
                caps.append((times[cl[b0][1]], times[cl[pos - 1][1]] + 0.3, buf)); buf, b0 = "", pos
            buf += w; pos += len(w)
        if buf:
            caps.append((times[cl[b0][1]], times[cl[-1][1]] + 0.3, buf + tail))

out = []
for i, (st, en, tx) in enumerate(caps):
    nxt = caps[i + 1][0] if i + 1 < len(caps) else None
    en = max(en, st + 0.6)
    if nxt is not None and nxt - en < 0.5:
        en = nxt                                                    # 连续说话时字幕无缝衔接
    if nxt is not None:
        en = min(en, nxt)
    out.append({"start": round(st, 2), "end": round(en, 2), "text": tx})
# 清理：去掉空条；≤3 字的短条并入下一条（合并后 ≤ max+2 字）
clean = []
for x in out:
    x["text"] = x["text"].strip()
    if not x["text"]: continue
    if clean and len(clean[-1]["text"]) <= 3 and len(clean[-1]["text"] + x["text"]) <= a.max + 2:
        clean[-1]["text"] += " " + x["text"]; clean[-1]["end"] = x["end"]; continue
    clean.append(x)
out = clean
json.dump({"captions": out}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for c in out:
    print(f'{c["start"]:6.2f}–{c["end"]:6.2f}  {c["text"]}')
