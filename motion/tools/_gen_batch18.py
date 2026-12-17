#!/usr/bin/env python3
"""第十八批版式（12-04 晚）：速写板书 8 个。
12-04：速写板书靠「边讲边写」的过程成立，是版式。原风格包已下架，这里按各自的书写 / 画图过程原创实现。
方向参考：Lemo-Opuscar 的风格名和一句话简介（MIT 数据）；代码全部 OneDraft 自写。
运行：python3 motion/tools/_gen_batch18.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")
HAND = "'LXGW WenKai', 'Kaiti SC', 'STKaiti', sans-serif"


def _l(d, k):
    v = d.get(k)
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: return []
    return v if isinstance(v, list) else []


WRITE_JS = """
    const write = (el, text, t, cps) => { const ch = [...text], o = { n: 0 }; el.textContent = ''; tl.to(o, { n: ch.length, duration: Math.max(.2, ch.length / (cps || 14)), ease: 'none', onUpdate: () => el.textContent = ch.slice(0, Math.round(o.n)).join('') }, t); return t + Math.max(.2, ch.length / (cps || 14)); };"""

# ---------------------------------------------------------------- 1 粉笔板书
L["chalk-board"] = dict(
    label="粉笔板书", ref="黑板粉笔：粉笔一行行写字，圈出重点，最后板擦擦过一角",
    vars=V(("title", "板书标题", "提示词三要素"),
           ("lines", "板书内容 JSON：[\"…\"] 2–5 行", ["① 你是谁（角色）", "② 要做什么（任务）", "③ 做成什么样（格式）"]),
           ("circle", "要圈出来的那一行（从 1 数，可空）", "3"),
           ("note", "右下角小字（可空）", "考试要考 ✓"),
           BG),
    css="""  .cb-t { position: absolute; font-weight: 700; color: #F4F1E6; font-family: """ + HAND + """; white-space: nowrap; text-shadow: 0 0 2px rgba(255,255,255,.4); }""",
    js=WRITE_JS + """
    const ls = (K.parse(K.V.lines) || []).slice(0, 5), ci = parseInt(K.V.circle) || 0;
    const m = W * .04, bw = W - 2 * m, bh = H - 2 * m;
    K.path(K.shape(m - 14 * S, m - 14 * S, bw + 28 * S, bh + 28 * S, 8 * S), null, 0, '#7A5230');
    const board = K.path(K.shape(m, m, bw, bh, 4 * S), null, 0, '#24382E');
    for (let k = 0; k < 6; k++) { const s = K.path(K.roughEllipse(m + bw * K.rnd(), m + bh * K.rnd(), bw * .2, bh * .06, 0), null, 0, '#F4F1E6'); s.setAttribute('opacity', .03); }
    const chalk = '#F4F1E6', fs = (portrait ? 56 : 50) * S, x0 = m + bw * .08;
    const tt = K.el('cb-t', '', { left: x0 + 'px', top: m + bh * .08 + 'px', fontSize: fs * 1.3 + 'px' }); let t = write(tt, K.V.title || '', .4, 10);
    const ul = K.drawable(K.path(K.roughLine(x0, m + bh * .08 + fs * 1.6, x0 + Math.min(bw * .7, fs * 1.3 * [...(K.V.title || '')].length), m + bh * .08 + fs * 1.6, 3 * S), chalk, 4 * S)); tl.to(ul, { strokeDashoffset: 0, duration: .3 }, t); t += .3;
    const els = ls.map((l, i) => { const e = K.el('cb-t', '', { left: x0 + 'px', top: m + bh * .28 + i * fs * 1.7 + 'px', fontSize: fs + 'px' }); t = write(e, l, t + .15, 14); return { e, l, i }; });
    if (ci > 0 && ci <= ls.length) { const q = els[ci - 1], w = fs * [...q.l].length * .98, cx = x0 + w / 2, cy = m + bh * .28 + (ci - 1) * fs * 1.7 + fs * .6;
      const c = K.drawable(K.path(K.roughEllipse(cx, cy, w * .58, fs * .95, 6 * S), '#F2D36B', 5 * S)); c.setAttribute('fill', 'none'); tl.to(c, { strokeDashoffset: 0, duration: .5 }, t + .2); t += .7; }
    if (K.V.note) { const n = K.el('cb-t', '', { fontSize: fs * .8 + 'px', color: '#F2D36B' }); n.style.right = m + bw * .06 + 'px'; n.style.top = m + bh * .82 + 'px'; t = write(n, K.V.note, t + .1, 12); }
    // 板擦擦过左下角一点
    const er = K.el(null, null, { position: 'absolute', width: 160 * S + 'px', height: 60 * S + 'px', background: 'linear-gradient(180deg, #8B5A2B 40%, #DDD 40%)', borderRadius: 8 * S + 'px', left: 0, top: 0 });
    tl.set(er, { opacity: 0, x: m + 20 * S, y: m + bh * .9 }, 0); tl.to(er, { opacity: 1, duration: .1 }, t + .3); tl.to(er, { x: m + bw * .3, duration: .6, ease: 'sine.inOut' }, t + .3); tl.to(er, { opacity: 0, duration: .2 }, t + 1.0);
""",
    dur=lambda d: round(.7 + len(d.get("title") or "") / 10 + sum(len(x) / 14 + .15 for x in _l(d, "lines")[:5]) + .7 + len(d.get("note") or "") / 12 + 2.2, 2),
    examples={"prompt": {"title": "提示词三要素", "lines": ["① 你是谁（角色）", "② 要做什么（任务）", "③ 做成什么样（格式）"], "circle": "3", "note": "考试要考 ✓"}},
)

# ---------------------------------------------------------------- 2 平板速写
L["tablet-sketch"] = dict(
    label="平板速写", ref="平板速写讲解：平板屏幕上，一支笔边画边讲，画出框、箭头和字",
    vars=V(("title", "画布顶上的标题（可空）", "Bot 是怎么接活的"),
           ("nodes", "依次画出的框 JSON：[\"…\"] 2–5 个，自动用箭头连起来", ["你发一句话", "Bot 拆任务", "调用 Skill", "交付结果"]),
           BG),
    css="""  .ts-dev { position: absolute; background: #1C1C1E; border-radius: 3.2%; box-shadow: 0 1.5em 3em rgba(0,0,0,.25); }
  .ts-n { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 700; color: #222; font-family: """ + HAND + """; line-height: 1.2; }
  .ts-t { position: absolute; font-weight: 700; color: #222; font-family: """ + HAND + """; white-space: nowrap; }
  .ts-tool { position: absolute; display: flex; gap: .6em; padding: .4em .8em; background: #fff; border-radius: 2em; box-shadow: 0 .2em .6em rgba(0,0,0,.15); font-size: 1em; }""",
    js=WRITE_JS + """
    const ns = (K.parse(K.V.nodes) || []).slice(0, 5), n = ns.length;
    const dw = W * (portrait ? .94 : .86), dh = Math.min(H * .9, dw * (portrait ? 1.35 : .68)), dx = (W - dw) / 2, dy = (H - dh) / 2, bz = 26 * S;
    const rr = (x, y, w, h, r, f) => { const e = SV('rect'); e.setAttribute('x', x); e.setAttribute('y', y); e.setAttribute('width', w); e.setAttribute('height', h); e.setAttribute('rx', r); e.setAttribute('fill', f); document.getElementById('ink').appendChild(e); return e; };
    rr(dx, dy, dw, dh, 40 * S, '#1C1C1E'); rr(dx + bz, dy + bz, dw - 2 * bz, dh - 2 * bz, 18 * S, '#FBFAF7');   // 平板外壳用规整圆角矩形，不跟风格抖动
    for (let k = 1; k < 20; k++) { const g = K.path(`M ${dx + bz} ${dy + bz + (dh - 2 * bz) * k / 20} L ${dx + dw - bz} ${dy + bz + (dh - 2 * bz) * k / 20}`, '#D9E4F2', 1 * S); }
    const tool = K.el('ts-tool', '✏️ 🖍 ⌫ 🎨', { fontSize: 30 * S + 'px' }); tool.style.left = dx + dw / 2 - tool.offsetWidth / 2 + 'px'; tool.style.top = dy + bz + 14 * S + 'px';
    tl.fromTo([tool], { opacity: 0 }, { opacity: 1, duration: .3 }, .2);
    // 笔：画到哪跟到哪
    const pen = K.el(null, '✒️', { position: 'absolute', left: 0, top: 0, fontSize: 70 * S + 'px', transformOrigin: '0% 100%' }); tl.set(pen, { opacity: 0 }, 0);
    const penAt = (x, y, t, d) => tl.to(pen, { x: x, y: y - 70 * S, opacity: 1, duration: d || .25, ease: 'power1.inOut' }, t);
    let t = .5; const fs = (portrait ? 44 : 40) * S, ix = dx + bz + 50 * S, iw = dw - 2 * bz - 100 * S, top = dy + bz + 110 * S;
    if (K.V.title) { const tt = K.el('ts-t', '', { left: ix + 'px', top: top + 'px', fontSize: fs * 1.15 + 'px' }); penAt(ix, top + fs, t); t = write(tt, K.V.title, t + .25, 12); }
    const ah = dy + dh - bz - 50 * S - (top + fs * 2.2), bw = portrait ? iw * .7 : iw / n * .72, bh = portrait ? Math.min(ah / n * .62, 150 * S) : Math.min(ah * .5, 170 * S);
    const pos = ns.map((_, i) => portrait ? [ix + (iw - bw) / 2, top + fs * 2.2 + i * (ah / n)] : [ix + i * (iw / n) + (iw / n - bw) / 2, top + fs * 2.2 + (ah - bh) / 2]);
    ns.forEach((s, i) => {
      const [x, y] = pos[i], box = K.drawable(K.path(K.roughRect ? K.shape(x, y, bw, bh, 14 * S) : '', '#222', 4 * S)); box.setAttribute('fill', 'none');
      penAt(x, y, t); tl.to(box, { strokeDashoffset: 0, duration: .5, ease: 'none' }, t + .25);
      const e = K.el('ts-n', '', { left: x + 'px', top: y + 'px', width: bw + 'px', height: bh + 'px', fontSize: Math.min(bh * .3, bw / Math.max(3, [...s].length) * 1.1) + 'px' }); t = write(e, s, t + .8, 14);
      if (i < n - 1) { const [x2, y2] = pos[i + 1], a = portrait ? `M ${x + bw / 2} ${y + bh + 8 * S} L ${x2 + bw / 2} ${y2 - 8 * S} M ${x2 + bw / 2 - 14 * S} ${y2 - 24 * S} L ${x2 + bw / 2} ${y2 - 8 * S} L ${x2 + bw / 2 + 14 * S} ${y2 - 24 * S}` : `M ${x + bw + 8 * S} ${y + bh / 2} L ${x2 - 8 * S} ${y2 + bh / 2} M ${x2 - 24 * S} ${y2 + bh / 2 - 14 * S} L ${x2 - 8 * S} ${y2 + bh / 2} L ${x2 - 24 * S} ${y2 + bh / 2 + 14 * S}`;
        const ar = K.drawable(K.path(a, '#E5372B', 4 * S)); ar.setAttribute('fill', 'none'); penAt(portrait ? x + bw / 2 : x + bw, portrait ? y + bh : y + bh / 2, t); tl.to(ar, { strokeDashoffset: 0, duration: .35 }, t + .25); t += .6; }
    });
    tl.to(pen, { opacity: 0, y: '+=40', duration: .4 }, t + .3);
""",
    dur=lambda d: round(.5 + len(d.get("title") or "") / 12 + .3 + sum(.8 + len(x) / 14 + .6 for x in _l(d, "nodes")[:5]) + 2.0, 2),
    examples={"bot": {"title": "Bot 是怎么接活的", "nodes": ["你发一句话", "Bot 拆任务", "调用 Skill", "交付结果"]}},
)

# ---------------------------------------------------------------- 3 马克笔白纸
L["marker-words"] = dict(
    label="马克笔大字", ref="马克笔白纸速写：粗马克笔写下几个大词，荧光笔划重点，箭头串起来",
    vars=V(("words", "大词 JSON：[\"…\"] 2–4 个，按顺序用箭头连", ["输入", "思考", "输出"]),
           ("hl", "要划荧光的词（从 1 数，可空）", "2"),
           ("note", "底下一句（可空）", "中间那步，才是你的价值"),
           BG),
    css="""  .mw-w { position: absolute; font-weight: 900; color: #111; font-family: """ + HAND + """; white-space: nowrap; }
  .mw-n { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 700; color: #333; font-family: """ + HAND + """; }""",
    js=WRITE_JS + """
    const ws = (K.parse(K.V.words) || []).slice(0, 4), n = ws.length, hl = parseInt(K.V.hl) || 0;
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#FFFFFF');
    const fs = Math.min((portrait ? 150 : 130) * S, (portrait ? H * .6 / n : W * .8 / n) * .55);
    const pos = ws.map((_, i) => portrait ? [W / 2, H * (.16 + .62 * i / Math.max(1, n - 1))] : [W * (.14 + .72 * i / Math.max(1, n - 1)), H * .44]);
    const wid = ws.map((w) => { const m = K.el('mw-w', w, { fontSize: fs + 'px', visibility: 'hidden' }); const v = m.offsetWidth; m.remove(); return v; });
    let t = .3;
    ws.forEach((w, i) => {
      const [x, y] = pos[i], e = K.el('mw-w', w, { fontSize: fs + 'px' }), ew = e.offsetWidth; e.style.left = x - ew / 2 + 'px'; e.style.top = y - fs * .6 + 'px';
      if (i + 1 === hl) { const hlp = K.path(`M ${x - ew * .55} ${y + fs * .1} L ${x + ew * .55} ${y + fs * .05}`, '#FFE600', fs * .55); hlp.setAttribute('opacity', .85); hlp.setAttribute('stroke-linecap', 'square'); document.getElementById('ink').insertBefore(hlp, document.getElementById('ink').firstChild.nextSibling);
        const len = ew * 1.1; hlp.style.strokeDasharray = len; tl.fromTo(hlp, { strokeDashoffset: len }, { strokeDashoffset: 0, duration: .35 }, t + .7); }
      e.textContent = ''; t = write(e, w, t, 6);
      if (i < n - 1) { const [x2, y2] = pos[i + 1], gap = portrait ? fs * .8 : 0, a = portrait ? `M ${x} ${y + fs * .6} Q ${x + W * .15} ${(y + y2) / 2} ${x2} ${y2 - fs * .75}` : `M ${x + ew / 2 + 20 * S} ${y} Q ${(x + ew / 2 + x2 - wid[i + 1] / 2) / 2} ${y - fs * .9} ${x2 - wid[i + 1] / 2 - 20 * S} ${y2}`;
        const ar = K.drawable(K.path(a, '#E5372B', 8 * S)); ar.setAttribute('fill', 'none'); ar.setAttribute('stroke-linecap', 'round'); tl.to(ar, { strokeDashoffset: 0, duration: .4 }, t + .1); t += .5; }
    });
    if (K.V.note) { const nt = K.el('mw-n', '', { top: H * (portrait ? .9 : .78) + 'px', fontSize: (portrait ? 48 : 44) * S + 'px' }); write(nt, K.V.note, t + .4, 14); }
""",
    dur=lambda d: round(.3 + sum(len(w) / 6 + .5 for w in _l(d, "words")[:4]) + .4 + len(d.get("note") or "") / 14 + 1.8, 2),
    examples={"value": {"words": ["输入", "思考", "输出"], "hl": "2", "note": "中间那步，才是你的价值"}},
)

# ---------------------------------------------------------------- 4 数学推导
L["math-derive"] = dict(
    label="公式推导", ref="数学讲义：一行行推导出来，等号对齐，关键一步高亮，最后框出结论",
    vars=V(("title", "标题（可空）", "为什么日更也没涨粉"),
           ("steps", "推导 JSON：[[左边, 右边], …] 2–5 行，左边可空", [["涨粉", "曝光 × 转化"], ["", "（发得多）×（没人想关注）"], ["", "很多 × 接近 0"], ["", "几乎为 0"]]),
           ("hl", "要高亮的那一行（从 1 数，可空）", "2"),
           ("result", "结论框（可空）", "先解决「为什么关注你」"),
           BG),
    css="""  .md-l { position: absolute; font-family: 'Times New Roman', """ + HAND + """; font-style: italic; color: #1C2B4A; white-space: nowrap; font-weight: 700; }
  .md-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #1C2B4A; }
  .md-r { position: absolute; font-weight: 900; color: #B3261E; white-space: nowrap; border: 4px solid #B3261E; padding: .2em .6em; }""",
    js="""
    const st = (K.parse(K.V.steps) || []).slice(0, 5), hl = parseInt(K.V.hl) || 0;
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#FBFAF4');
    for (let k = 0; k < 30; k++) { const y = H * k / 30; K.path(`M 0 ${y} L ${W} ${y}`, '#D7E3F0', 1 * S); }
    K.path(`M ${W * .08} 0 L ${W * .08} ${H}`, '#F0B7B7', 2 * S);
    if (K.V.title) { const t = K.el('md-t', K.V.title, { top: H * .07 + 'px', fontSize: (portrait ? 56 : 50) * S + 'px' }); tl.fromTo(t, { opacity: 0 }, { opacity: 1, duration: .4 }, .1); }
    const fs = Math.min((portrait ? 54 : 52) * S, W * .8 / 16), eqx = portrait ? W * .32 : W * .38, top = H * (portrait ? .22 : .24), lh = fs * 1.9;
    let t = .5;
    st.forEach(([l, r], i) => {
      const y = top + i * lh;
      if (i + 1 === hl) { const b = K.path(K.shape(W * .1, y - fs * .25, W * .82, fs * 1.5, 6 * S), null, 0, '#FFF2A8'); tl.fromTo(b, { scaleX: 0, svgOrigin: `${W * .1} ${y}` }, { scaleX: 1, duration: .35 }, t); }
      if (l) { const le = K.el('md-l', l, { top: y + 'px', fontSize: fs + 'px' }); le.style.left = eqx - le.offsetWidth - fs * .5 + 'px'; tl.fromTo(le, { opacity: 0 }, { opacity: 1, duration: .3 }, t); }
      const eq = K.el('md-l', '=', { left: eqx - fs * .3 + 'px', top: y + 'px', fontSize: fs + 'px', fontStyle: 'normal' }); tl.fromTo(eq, { opacity: 0 }, { opacity: 1, duration: .2 }, t + .1);
      const re = K.el('md-l', r, { left: eqx + fs * .5 + 'px', top: y + 'px', fontSize: fs + 'px' }); tl.fromTo(re, { opacity: 0, clipPath: 'inset(0 100% 0 0)' }, { opacity: 1, clipPath: 'inset(0 0% 0 0)', duration: Math.max(.4, [...r].length * .05), ease: 'none' }, t + .2);
      t += .4 + Math.max(.4, [...r].length * .05) + .2;
    });
    if (K.V.result) { const rr = K.el('md-r', '∴ ' + K.V.result, { fontSize: fs * 1.05 + 'px' }); rr.style.left = Math.max(W * .1, eqx - rr.offsetWidth * .3) + 'px'; rr.style.top = top + st.length * lh + fs * .4 + 'px';
      tl.fromTo(rr, { opacity: 0, scale: .8 }, { opacity: 1, scale: 1, duration: .4, ease: 'back.out(2)' }, t + .2); }
""",
    dur=lambda d: round(.5 + sum(.6 + max(.4, len(str((x or ["", ""])[1])) * .05) for x in _l(d, "steps")[:5]) + .8 + 1.8, 2),
    examples={"fans": {"title": "为什么日更也没涨粉", "steps": [["涨粉", "曝光 × 转化"], ["", "（发得多）×（没人想关注）"], ["", "很多 × 接近 0"], ["", "几乎为 0"]], "hl": "2", "result": "先解决「为什么关注你」"}},
)

# ---------------------------------------------------------------- 5 视觉笔记
L["sketchnote-map"] = dict(
    label="视觉笔记", ref="视觉笔记：中间一个大标题框，四周手绘小图标和短句一个个长出来，用线连起来",
    vars=V(("center", "中心主题", "一人公司"),
           ("branches", "分支 JSON：[{icon, text}] 3–6 个", [{"icon": "💡", "text": "一个好产品"}, {"icon": "📣", "text": "一个内容号"}, {"icon": "🤖", "text": "一堆 Bot"}, {"icon": "💰", "text": "一个付费点"}, {"icon": "⏰", "text": "守住时间"}]),
           BG),
    css="""  .sn-c { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: #222; font-family: """ + HAND + """; text-align: center; }
  .sn-b { position: absolute; display: flex; flex-direction: column; align-items: center; gap: .1em; font-weight: 700; color: #222; font-family: """ + HAND + """; white-space: nowrap; }
  .sn-b i { font-style: normal; font-size: 1.6em; line-height: 1; }""",
    js="""
    const bs = (K.parse(K.V.branches) || []).slice(0, 6), n = bs.length;
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#FFFDF7');
    const cx = W / 2, cy = H * .5, cw = Math.min(W * .5, 520 * S), ch = cw * .42;
    const cl = K.drawable(K.path(`M ${cx - cw / 2} ${cy - ch / 2 + 10 * S} Q ${cx} ${cy - ch / 2 - 18 * S} ${cx + cw / 2} ${cy - ch / 2 + 6 * S} L ${cx + cw / 2 - 8 * S} ${cy + ch / 2} Q ${cx} ${cy + ch / 2 + 14 * S} ${cx - cw / 2 + 6 * S} ${cy + ch / 2 - 4 * S} Z`, '#222', 5 * S, '#FFE58A'));
    tl.to(cl, { strokeDashoffset: 0, duration: .6 }, .2);
    const c = K.el('sn-c', K.V.center || '', { left: cx - cw / 2 + 'px', top: cy - ch / 2 + 'px', width: cw + 'px', height: ch + 'px', fontSize: Math.min(ch * .42, cw / Math.max(3, [...(K.V.center || '')].length) * .9) + 'px' });
    tl.fromTo(c, { opacity: 0, scale: .7 }, { opacity: 1, scale: 1, duration: .4, ease: 'back.out(2)' }, .6);
    const rx = portrait ? W * .34 : W * .36, ry = portrait ? H * .32 : H * .34, fs = (portrait ? 40 : 36) * S, cols = ['#E5372B', '#2F6FE0', '#2BA84A', '#F28C28', '#8E44AD', '#16A085'];
    bs.forEach((b, i) => {
      const a = -Math.PI / 2 + (i + .5) / n * Math.PI * 2, bx = cx + Math.cos(a) * rx, by = cy + Math.sin(a) * ry, t = 1.1 + i * .45;
      const sx = cx + Math.cos(a) * cw * .5, sy = cy + Math.sin(a) * ch * .55;
      const ln = K.drawable(K.path(`M ${sx} ${sy} Q ${(sx + bx) / 2 + (K.rnd() - .5) * 60 * S} ${(sy + by) / 2 + (K.rnd() - .5) * 60 * S} ${bx} ${by}`, cols[i % 6], 4 * S)); ln.setAttribute('fill', 'none'); ln.setAttribute('stroke-dasharray', ln.style.strokeDasharray);
      tl.to(ln, { strokeDashoffset: 0, duration: .35 }, t);
      const e = K.el('sn-b', null, { fontSize: fs + 'px', color: cols[i % 6] }); e.innerHTML = `<i>${b.icon || '•'}</i><span></span>`; e.querySelector('span').textContent = b.text || '';
      e.style.left = bx - e.offsetWidth / 2 + 'px'; e.style.top = by - e.offsetHeight / 2 + 'px';
      tl.fromTo(e, { opacity: 0, scale: .4, rotation: (K.rnd() - .5) * 20 }, { opacity: 1, scale: 1, rotation: (K.rnd() - .5) * 6, duration: .4, ease: 'back.out(2.5)' }, t + .25);
    });
""",
    dur=lambda d: round(1.1 + len(_l(d, "branches")[:6]) * .45 + 2.2, 2),
    examples={"opc": {"center": "一人公司", "branches": [{"icon": "💡", "text": "一个好产品"}, {"icon": "📣", "text": "一个内容号"}, {"icon": "🤖", "text": "一堆 Bot"}, {"icon": "💰", "text": "一个付费点"}, {"icon": "⏰", "text": "守住时间"}]}},
)

# ---------------------------------------------------------------- 6 火柴人讲解
L["stick-teacher"] = dict(
    label="火柴人讲解", ref="火柴人讲解：一个火柴人拿教鞭，一条条指着白板上的要点讲",
    vars=V(("title", "白板标题（可空）", "开头三秒要做到"),
           ("items", "要点 JSON：[\"…\"] 2–5 条", ["让人停下来", "让人看懂", "让人想看完"]),
           BG),
    css="""  .st-i { position: absolute; font-weight: 700; color: #222; font-family: """ + HAND + """; white-space: nowrap; }""",
    js=WRITE_JS + """
    const it = (K.parse(K.V.items) || []).slice(0, 5), n = it.length;
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#FAFAF7');
    const bx = portrait ? W * .06 : W * .32, by = H * (portrait ? .08 : .1), bw = portrait ? W * .88 : W * .62, bh = H * (portrait ? .5 : .74);
    K.path(K.shape(bx, by, bw, bh, 6 * S), '#555', 6 * S, '#FFFFFF');
    const fs = Math.min((portrait ? 52 : 48) * S, bh / (n + 2) * .55);
    let t = .4;
    if (K.V.title) { const tt = K.el('st-i', '', { left: bx + bw * .08 + 'px', top: by + bh * .07 + 'px', fontSize: fs * 1.2 + 'px', fontWeight: 900 }); t = write(tt, K.V.title, t, 12); }
    // 火柴人（竖版在白板下，横版在左边）
    const gx = portrait ? W * .3 : W * .16, gy = portrait ? H * .9 : H * .82, u = Math.min(W, H) * .06, ink = '#222';
    const head = K.path(K.roughEllipse(gx, gy - u * 4.3, u * .7, u * .7, 2 * S), ink, 5 * S, '#fff');
    K.path(`M ${gx} ${gy - u * 3.6} L ${gx} ${gy - u * 1.4} M ${gx} ${gy - u * 1.4} L ${gx - u * .8} ${gy} M ${gx} ${gy - u * 1.4} L ${gx + u * .8} ${gy} M ${gx} ${gy - u * 3} L ${gx - u * .9} ${gy - u * 2}`, ink, 6 * S).setAttribute('fill', 'none');
    const arm = SV('g'); document.getElementById('ink').appendChild(arm);
    K.path(`M ${gx} ${gy - u * 3} L ${gx + u * 1.1} ${gy - u * 3.4}`, ink, 6 * S, null, arm); K.path(`M ${gx + u * 1.1} ${gy - u * 3.4} L ${gx + u * 4.2} ${gy - u * 4.6}`, '#8B5A2B', 5 * S, null, arm);
    tl.fromTo([head], { y: 0 }, { y: -6 * S, duration: .3, yoyo: true, repeat: 12 }, .4);
    it.forEach((s, i) => {
      const y = by + bh * .07 + fs * (2.2 + i * 1.6), x = bx + bw * .1;
      const dot = K.path(K.roughEllipse(x - fs * .5, y + fs * .6, fs * .16, fs * .16, 0), null, 0, '#E5372B'); tl.fromTo(dot, { opacity: 0 }, { opacity: 1, duration: .1 }, t);
      // 教鞭转过去指着这一行
      const tx = x - fs * .5, ty = y + fs * .6, ang = Math.atan2(ty - (gy - u * 3), tx - gx) - Math.atan2(-u * 1.6, u * 4.2);
      tl.to(arm, { rotation: ang * 180 / Math.PI, svgOrigin: `${gx} ${gy - u * 3}`, duration: .35, ease: 'back.out(2)' }, t);
      const e = K.el('st-i', '', { left: x + 'px', top: y + 'px', fontSize: fs + 'px' }); t = write(e, s, t + .3, 12) + .4;
    });
""",
    dur=lambda d: round(.4 + len(d.get("title") or "") / 12 + sum(.3 + len(x) / 12 + .4 for x in _l(d, "items")[:5]) + 1.8, 2),
    examples={"hook": {"title": "开头三秒要做到", "items": ["让人停下来", "让人看懂", "让人想看完"]}},
)

# ---------------------------------------------------------------- 7 钢笔淡彩
L["pen-wash"] = dict(
    label="钢笔淡彩", ref="钢笔淡彩：钢笔先勾出一排街景的线稿，再一块块晕上淡淡的水彩",
    vars=V(("place", "画面上的地名 / 主题", "我的工作室"),
           ("caption", "底下一句（可空）", "在这里，每天做一条视频"),
           BG),
    css="""  .pw-c { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 700; color: #3A3530; font-family: """ + HAND + """; }
  .pw-p { position: absolute; font-weight: 700; color: #3A3530; font-family: """ + HAND + """; white-space: nowrap; letter-spacing: .1em; }""",
    js="""
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#FBF8F1');
    const gy = H * (portrait ? .64 : .72), ink = '#2E2A26', washes = ['#9CC3D5', '#E9B9A0', '#C9D9A6', '#F0D58C', '#B7A6D6', '#E6A6A6'];
    const n = portrait ? 4 : 6, bw = W * .9 / n, x0 = W * .05; let t = .3; const lines = [], fills = [];
    for (let i = 0; i < n; i++) {
      const x = x0 + i * bw, h = H * (portrait ? .22 + .14 * K.rnd() : .3 + .2 * K.rnd()), y = gy - h, roof = K.rnd() > .5;
      const shape = roof ? `M ${x} ${gy} L ${x} ${y} L ${x + bw / 2} ${y - bw * .35} L ${x + bw} ${y} L ${x + bw} ${gy}` : `M ${x} ${gy} L ${x} ${y} L ${x + bw} ${y} L ${x + bw} ${gy}`;
      const f = K.path(shape + ' Z', null, 0, washes[i % washes.length]); f.setAttribute('opacity', 0); f.style.filter = `blur(${2 * S}px)`; fills.push(f);
      const l = K.drawable(K.path(shape, ink, 2.5 * S)); l.setAttribute('fill', 'none'); lines.push(l);
      for (let r = 0; r < 3; r++) for (let c = 0; c < 2; c++) { const wx = x + bw * (.18 + c * .4), wy = y + h * (.15 + r * .26); const w = K.drawable(K.path(K.shape(wx, wy, bw * .22, h * .14, 0), ink, 1.8 * S)); w.setAttribute('fill', 'none'); lines.push(w); }
    }
    const ground = K.drawable(K.path(`M 0 ${gy} L ${W} ${gy + 4 * S}`, ink, 3 * S)); lines.unshift(ground);
    lines.forEach((l, i) => tl.to(l, { strokeDashoffset: 0, duration: .25, ease: 'none' }, .3 + i * .03));
    const t2 = .3 + lines.length * .03 + .3;
    fills.forEach((f, i) => tl.to(f, { opacity: .75, duration: .6 }, t2 + i * .2));
    const sky = K.path(K.roughEllipse(W * .5, H * .2, W * .45, H * .12, 20 * S), null, 0, '#BCD7E8'); sky.setAttribute('opacity', 0); sky.style.filter = `blur(${20 * S}px)`; document.getElementById('ink').insertBefore(sky, document.getElementById('ink').children[1]);
    tl.to(sky, { opacity: .7, duration: .8 }, t2);
    const fs = (portrait ? 44 : 38) * S, p = K.el('pw-p', K.V.place || '', { fontSize: fs + 'px' }); p.style.left = W * .05 + 'px'; p.style.top = H * .06 + 'px'; tl.fromTo(p, { opacity: 0 }, { opacity: 1, duration: .5 }, .3);
    if (K.V.caption) { const c = K.el('pw-c', K.V.caption, { top: gy + 60 * S + 'px', fontSize: fs + 'px' }); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .5 }, t2 + n * .2); }
""",
    dur=lambda d: 6.0,
    examples={"studio": {"place": "我的工作室", "caption": "在这里，每天做一条视频"}},
)

# ---------------------------------------------------------------- 8 白板流程
L["whiteboard-flow"] = dict(
    label="白板讲流程", ref="白板讲解：一只手拿马克笔，在白板上边讲边画出几步流程",
    vars=V(("title", "标题（可空）", "从灵感到发布"),
           ("steps", "步骤 JSON：[\"…\"] 2–5 步", ["记下灵感", "写成文案", "录口播", "一键出草稿"]),
           BG),
    css="""  .wf-s { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 700; color: #1A1A1A; font-family: """ + HAND + """; line-height: 1.2; }
  .wf-t { position: absolute; font-weight: 900; color: #1A1A1A; font-family: """ + HAND + """; white-space: nowrap; }
  .wf-h { position: absolute; transform-origin: 20% 90%; }""",
    js=WRITE_JS + """
    const st = (K.parse(K.V.steps) || []).slice(0, 5), n = st.length, cols = ['#E5372B', '#2F6FE0', '#2BA84A', '#8E44AD', '#F28C28'];
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#F7F8F9');
    K.path(K.shape(W * .03, H * .04, W * .94, H * .92, 6 * S), '#B8BEC6', 8 * S, '#FFFFFF');
    const hand = K.el('wf-h', '✍️', { fontSize: 120 * S + 'px', left: 0, top: 0 }); tl.set(hand, { opacity: 0 }, 0);
    const go = (x, y, t) => tl.to(hand, { x: x - 30 * S, y: y - 110 * S, opacity: 1, duration: .3, ease: 'power1.inOut' }, t);
    let t = .4; const fs = (portrait ? 46 : 42) * S;
    if (K.V.title) { const tt = K.el('wf-t', '', { left: W * .08 + 'px', top: H * .08 + 'px', fontSize: fs * 1.3 + 'px' }); go(W * .1, H * .08 + fs * 1.3, t); t = write(tt, K.V.title, t + .3, 10); }
    const top = H * (K.V.title ? .26 : .12), bot = H * .9, cw = portrait ? W * .62 : W * .84 / n * .74, chh = portrait ? Math.min((bot - top) / n * .62, 160 * S) : Math.min((bot - top) * .4, 200 * S);
    const pos = st.map((_, i) => portrait ? [W / 2 - cw / 2, top + i * (bot - top) / n] : [W * .08 + i * W * .84 / n + (W * .84 / n - cw) / 2, (top + bot) / 2 - chh / 2]);
    st.forEach((s, i) => {
      const [x, y] = pos[i], col = cols[i % cols.length];
      const c = K.drawable(K.path(K.roughEllipse(x + cw / 2, y + chh / 2, cw * .52, chh * .55, 6 * S), col, 5 * S)); c.setAttribute('fill', 'none');
      go(x + cw, y + chh / 2, t); tl.to(c, { strokeDashoffset: 0, duration: .5 }, t + .3);
      const e = K.el('wf-s', '', { left: x + 'px', top: y + 'px', width: cw + 'px', height: chh + 'px', fontSize: Math.min(chh * .3, cw / Math.max(3, [...s].length) * 1.05) + 'px' }); go(x + cw * .2, y + chh * .6, t + .8); t = write(e, s, t + 1.0, 12);
      if (i < n - 1) { const [x2, y2] = pos[i + 1], a = portrait ? `M ${x + cw / 2} ${y + chh + 10 * S} L ${x2 + cw / 2} ${y2 - 10 * S} L ${x2 + cw / 2 - 16 * S} ${y2 - 28 * S} M ${x2 + cw / 2} ${y2 - 10 * S} L ${x2 + cw / 2 + 16 * S} ${y2 - 28 * S}` : `M ${x + cw + 10 * S} ${y + chh / 2} L ${x2 - 10 * S} ${y2 + chh / 2} L ${x2 - 28 * S} ${y2 + chh / 2 - 16 * S} M ${x2 - 10 * S} ${y2 + chh / 2} L ${x2 - 28 * S} ${y2 + chh / 2 + 16 * S}`;
        const ar = K.drawable(K.path(a, '#1A1A1A', 5 * S)); ar.setAttribute('fill', 'none'); go(portrait ? x + cw / 2 : x + cw, portrait ? y + chh : y + chh / 2, t); tl.to(ar, { strokeDashoffset: 0, duration: .35 }, t + .3); t += .7; }
    });
    tl.to(hand, { opacity: 0, x: '+=80', duration: .4 }, t + .2);
""",
    dur=lambda d: round(.4 + len(d.get("title") or "") / 10 + .3 + sum(1.0 + len(x) / 12 + .7 for x in _l(d, "steps")[:5]) + 1.8, 2),
    examples={"flow": {"title": "从灵感到发布", "steps": ["记下灵感", "写成文案", "录口播", "一键出草稿"]}},
)


def main():
    for name, d in L.items():
        p = T / name; (p / "examples").mkdir(parents=True, exist_ok=True)
        html = HEAD.replace("__VARS__", d["vars"]).replace("__CSS__", d["css"]).replace("__JS__", "\n    const SV = (t) => document.createElementNS('http://www.w3.org/2000/svg', t);" + d["js"])
        (p / "template.html").write_text(html, encoding="utf-8")
        for ex, data in d["examples"].items():
            (p / "examples" / f"{ex}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("写好", len(L), "个版式：", "、".join(f"{k}（{v['label']}）" for k, v in L.items()))


if __name__ == "__main__":
    main()
