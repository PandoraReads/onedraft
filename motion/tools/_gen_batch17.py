#!/usr/bin/env python3
"""第十七批版式（12-04 晚）：传统工艺 6 + 绘画插画 3。
12-04：这两类风格靠手工过程和画法成立，是版式。原风格包已下架，这里按各自的「做出来的过程」原创实现。
方向参考：Lemo-Opuscar 的风格名和一句话简介（MIT 数据）；代码全部 OneDraft 自写。
运行：python3 motion/tools/_gen_batch17.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")


def _l(d, k):
    v = d.get(k)
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: return []
    return v if isinstance(v, list) else []


SERIF = "'Songti SC', 'Noto Serif CJK SC', 'STSong', serif"

# ---------------------------------------------------------------- 1 金箔首字
L["gilded-initial"] = dict(
    label="金箔首字", ref="金箔彩绘：手抄本的大号首字母先描金、再上色，正文一行行写出来",
    vars=V(("title", "标题（可空）", "关于专注"),
           ("letter", "大首字（一个字）", "专"),
           ("text", "正文（会自动换行）", "注不是不分心，而是分心之后，还能一次次回来。工具越多，越要守住这一件事。"),
           BG),
    css="""  .gi-pg { position: absolute; background: #F3E6C8; border: 3px solid #8A6A2E; box-shadow: inset 0 0 3em rgba(138,106,46,.35); }
  .gi-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #7A1F1F; letter-spacing: .3em; font-family: """ + SERIF + """; }
  .gi-L { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: #F6E7B0; font-family: """ + SERIF + """; text-shadow: 0 0 .06em #8A5A00, .03em .03em 0 #6A3A00; }
  .gi-x { position: absolute; color: #2A1E10; font-family: """ + SERIF + """; font-weight: 700; line-height: 1.7; text-align: justify; }""",
    js="""
    const gold = '#C9A13B', red = '#7A1F1F', blue = '#1F3A7A';
    const pw = W * (portrait ? .88 : .62), ph = H * (portrait ? .78 : .86), px = (W - pw) / 2, py = (H - ph) / 2;
    const pg = K.path(K.shape(px, py, pw, ph, 0), '#8A6A2E', 3 * S, '#F3E6C8'); tl.fromTo(pg, { opacity: 0 }, { opacity: 1, duration: .4 }, 0);   // 纸面画在 SVG 里，首字框才能叠在上面
    if (K.V.title) { const t = K.el('gi-t', K.V.title, { top: py + ph * .05 + 'px', fontSize: (portrait ? 52 : 46) * S + 'px' }); tl.fromTo(t, { opacity: 0 }, { opacity: 1, duration: .5 }, .3); }
    // 首字方框：先描金边，再填蓝底红藤纹，最后金字
    const bs = Math.min(pw * .32, ph * .3), bx = px + pw * .08, by = py + ph * (K.V.title ? .16 : .08);
    const frame = K.drawable(K.path(K.shape(bx, by, bs, bs, 4 * S), gold, 8 * S)); tl.to(frame, { strokeDashoffset: 0, duration: .8, ease: 'power1.inOut' }, .5);
    const fill = K.path(K.shape(bx + 6 * S, by + 6 * S, bs - 12 * S, bs - 12 * S, 2 * S), null, 0, blue); tl.fromTo(fill, { opacity: 0 }, { opacity: 1, duration: .4 }, 1.2);
    for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2, cx = bx + bs / 2, cy = by + bs / 2, r = bs * .36; const v = K.drawable(K.path(`M ${cx + Math.cos(a) * r * .2} ${cy + Math.sin(a) * r * .2} Q ${cx + Math.cos(a + .8) * r} ${cy + Math.sin(a + .8) * r} ${cx + Math.cos(a + .3) * r * 1.1} ${cy + Math.sin(a + .3) * r * 1.1}`, red, 4 * S)); v.setAttribute('fill', 'none'); tl.to(v, { strokeDashoffset: 0, duration: .5 }, 1.4 + k * .1); }
    const Lt = K.el('gi-L', (K.V.letter || '·').slice(0, 1), { left: bx + 'px', top: by + 'px', width: bs + 'px', height: bs + 'px', fontSize: bs * .7 + 'px' }); tl.fromTo(Lt, { opacity: 0, scale: .7 }, { opacity: 1, scale: 1, duration: .5, ease: 'back.out(2)' }, 1.9);
    // 正文：绕开首字排版，逐字写出
    const fs = (portrait ? 48 : 44) * S, tx = K.el('gi-x', '', { left: px + pw * .08 + 'px', top: by + 'px', width: pw * .84 + 'px', fontSize: fs + 'px' });
    const flt = document.createElement('div'); Object.assign(flt.style, { float: 'left', width: bs + 16 * S + 'px', height: bs + 'px' }); tx.appendChild(flt);
    const sp = document.createElement('span'); tx.appendChild(sp); const txt = [...(K.V.text || '')], o = { n: 0 };
    tl.to(o, { n: txt.length, duration: Math.min(4, txt.length * .06), ease: 'none', onUpdate: () => sp.textContent = txt.slice(0, Math.round(o.n)).join('') }, 2.4);
""",
    dur=lambda d: round(2.4 + min(4, len(d.get("text") or "") * .06) + 1.8, 2),
    examples={"focus": {"title": "关于专注", "letter": "专", "text": "注不是不分心，而是分心之后，还能一次次回来。工具越多，越要守住这一件事。"}},
)

# ---------------------------------------------------------------- 2 水墨晕开
L["ink-bloom"] = dict(
    label="水墨晕开", ref="国风水墨：墨点滴下晕开，竖排毛笔字逐字写出，最后盖一枚红印",
    vars=V(("text", "竖排的字（一句，8–16 字最佳）", "慢慢来，比较快"),
           ("sub", "落款小字（可空）", "作者 · 冬"),
           ("seal", "印章字（1–2 字）", "随笔"),
           BG),
    css="""  .ib-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: #F4EFE3; }
  .ib-c { position: absolute; font-family: 'Kaiti SC', 'STKaiti', 'LXGW WenKai', """ + SERIF + """; font-weight: 700; color: #1C1A18; writing-mode: vertical-rl; letter-spacing: .12em; }
  .ib-s { position: absolute; font-family: 'Kaiti SC', 'STKaiti', 'LXGW WenKai', serif; color: #5A534A; writing-mode: vertical-rl; letter-spacing: .2em; }
  .ib-seal { position: absolute; display: flex; align-items: center; justify-content: center; color: #F4EFE3; background: #B3261E; font-family: """ + SERIF + """; font-weight: 900; border-radius: .12em; line-height: 1; writing-mode: vertical-rl; }""",
    js="""
    const bg = K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#F4EFE3');
    // 墨点：几团晕开的墨（模糊圆，越来越大、越来越淡）
    for (let k = 0; k < 5; k++) { const x = W * (portrait ? .2 + .6 * K.rnd() : .15 + .3 * K.rnd()), y = H * (.2 + .6 * K.rnd()), r = Math.min(W, H) * (.08 + .12 * K.rnd());
      const d = K.path(K.roughEllipse(x, y, r, r * (.8 + .3 * K.rnd()), r * .2), null, 0, '#1C1A18'); d.style.filter = `blur(${r * .25}px)`;
      tl.fromTo(d, { scale: .05, opacity: .9, svgOrigin: `${x} ${y}` }, { scale: 1, opacity: .12 + .12 * K.rnd(), duration: 2.2, ease: 'power2.out' }, .1 + k * .25); }
    // 远山
    const m = K.path(`M 0 ${H * .82} Q ${W * .2} ${H * .62} ${W * .38} ${H * .78} T ${W * .72} ${H * .7} T ${W} ${H * .76} L ${W} ${H} L 0 ${H} Z`, null, 0, '#1C1A18'); m.setAttribute('opacity', .12); m.style.filter = `blur(${6 * S}px)`;
    tl.fromTo(m, { opacity: 0 }, { opacity: .12, duration: 1.2 }, .4);
    const ch = [...(K.V.text || '')], n = ch.length, cols = n > 9 ? 2 : 1, per = Math.ceil(n / cols), fs = Math.min(H * .72 / per, (portrait ? 120 : 110) * S);
    const cx0 = portrait ? W * .62 : W * .66;
    for (let c = 0; c < cols; c++) { const seg = ch.slice(c * per, (c + 1) * per), e = K.el('ib-c', null, { left: cx0 - c * fs * 1.5 + 'px', top: H * .12 + 'px', fontSize: fs + 'px' });
      seg.forEach((g, i) => { const s = document.createElement('span'); s.textContent = g; e.appendChild(s); tl.fromTo(s, { opacity: 0, filter: 'blur(6px)' }, { opacity: 1, filter: 'blur(0px)', duration: .35 }, 1.0 + (c * per + i) * .22); }); }
    const tEnd = 1.0 + n * .22;
    if (K.V.sub) { const s = K.el('ib-s', K.V.sub, { left: cx0 - cols * fs * 1.5 - 10 * S + 'px', top: H * .3 + 'px', fontSize: fs * .32 + 'px' }); tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: .6 }, tEnd + .1); }
    if (K.V.seal) { const sz = fs * .8, se = K.el('ib-seal', (K.V.seal || '').slice(0, 2), { left: cx0 - cols * fs * 1.5 - 10 * S + 'px', top: H * .3 + fs * .32 * ([...(K.V.sub || '')].length * 1.25 + 1) + 'px', width: sz + 'px', height: sz + 'px', fontSize: sz * .42 + 'px' });
      tl.fromTo(se, { opacity: 0, scale: 1.8, rotation: -8 }, { opacity: .95, scale: 1, rotation: -3, duration: .25, ease: 'power4.in' }, tEnd + .6); }
""",
    dur=lambda d: round(1.0 + len(d.get("text") or "") * .22 + 2.4, 2),
    examples={"slow": {"text": "慢慢来，比较快", "sub": "作者 · 冬", "seal": "随笔"}},
)

# ---------------------------------------------------------------- 3 折纸
L["origami-fold"] = dict(
    label="折纸成形", ref="折纸：一张方纸按折痕一步步翻折，折好后展开成一张写着结论的卡片",
    vars=V(("steps", "每一折的说明 JSON：[\"…\"] 2–4 步", ["对折：先定目标", "再折：拆成步骤", "压平：每步可执行"]),
           ("result", "折好后的卡片字", "一份能落地的计划"),
           BG),
    css="""  .of-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--ink); }
  .of-r { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: #3A2A10; line-height: 1.3; }""",
    js="""
    const st = (K.parse(K.V.steps) || []).slice(0, 4), n = st.length, cx = W / 2, cy = H * .45, s = Math.min(W, H) * .4;
    const paper = ['#F2C14E', '#E0A92E'];
    // 方纸由 4 个三角形组成（中心为顶点），每一步把一个三角翻过去（scaleY 翻转），模拟折叠
    const P = [[cx - s / 2, cy - s / 2], [cx + s / 2, cy - s / 2], [cx + s / 2, cy + s / 2], [cx - s / 2, cy + s / 2]];
    const tris = [0, 1, 2, 3].map((k) => { const a = P[k], b = P[(k + 1) % 4]; return K.path(`M ${cx} ${cy} L ${a[0]} ${a[1]} L ${b[0]} ${b[1]} Z`, '#8A6A20', 2 * S, paper[k % 2]); });
    const crease = K.path(`M ${P[0][0]} ${P[0][1]} L ${P[2][0]} ${P[2][1]} M ${P[1][0]} ${P[1][1]} L ${P[3][0]} ${P[3][1]}`, '#8A6A20', 1.5 * S); crease.setAttribute('stroke-dasharray', `${8 * S} ${6 * S}`);
    tl.fromTo(tris.concat([crease]), { opacity: 0, scale: .8, svgOrigin: `${cx} ${cy}` }, { opacity: 1, scale: 1, duration: .4 }, .2);
    const fs = (portrait ? 46 : 40) * S;
    let t = .8;
    st.forEach((x, i) => {
      const k = i % 4, tri = tris[k], a = P[k], b = P[(k + 1) % 4], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
      // 沿三角形底边的中垂线方向翻向中心（缩到 0 再翻成负的 = 折过去）
      const ang = Math.atan2(cy - my, cx - mx) * 180 / Math.PI;
      tl.to(tri, { scale: -.95, svgOrigin: `${cx} ${cy}`, duration: .6, ease: 'power2.inOut' }, t);
      tl.to(tri, { attr: { fill: '#C98F1E' }, duration: .1 }, t + .3);
      const e = K.el('of-s', `${i + 1}. ${x}`, { top: cy + s * .75 + 'px', fontSize: fs + 'px' });
      tl.fromTo(e, { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .3 }, t + .1); tl.to(e, { opacity: 0, duration: .2 }, t + 1.1);
      t += 1.3;
    });
    // 折好 → 展开成卡片
    tl.to(tris.concat([crease]), { opacity: 0, scale: .2, svgOrigin: `${cx} ${cy}`, duration: .3 }, t);
    const cw = W * (portrait ? .8 : .5), chh = cw * .5;
    const card = K.path(K.shape(cx - cw / 2, cy - chh / 2, cw, chh, 10 * S), '#8A6A20', 3 * S, '#F7DC8E');
    const r = K.el('of-r', K.V.result || '', { left: cx - cw / 2 + 'px', top: cy - chh / 2 + 'px', width: cw + 'px', height: chh + 'px', fontSize: Math.min(chh * .3, cw / Math.max(4, [...(K.V.result || '')].length) * 1.1) + 'px' });
    tl.fromTo([card, r], { opacity: 0, scaleX: .1, svgOrigin: `${cx} ${cy}`, transformOrigin: '50% 50%' }, { opacity: 1, scaleX: 1, duration: .5, ease: 'back.out(1.8)' }, t + .3);
""",
    dur=lambda d: round(.8 + len(_l(d, "steps")[:4]) * 1.3 + .8 + 1.8, 2),
    examples={"plan": {"steps": ["对折：先定目标", "再折：拆成步骤", "压平：每步可执行"], "result": "一份能落地的计划"}},
)

# ---------------------------------------------------------------- 4 皮影戏
L["shadow-play"] = dict(
    label="皮影戏幕", ref="皮影戏：暖光幕布后面，剪影小人举着杆子上场，一幕一句台词",
    vars=V(("scenes", "每一幕的台词 JSON：[\"…\"] 2–4 幕", ["从前，有个博主天天熬夜剪片", "后来，他做了一个工作台", "现在，他每天十点就睡了"]),
           ("title", "幕布上方的戏名（可空）", "《剪片记》"),
           BG),
    css="""  .sp-cap { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #FBE3B0; font-family: """ + SERIF + """; text-shadow: 0 2px 8px #000; }
  .sp-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #F6C77B; font-family: """ + SERIF + """; letter-spacing: .3em; }""",
    js="""
    const sc = (K.parse(K.V.scenes) || []).slice(0, 4), n = sc.length;
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#2A0E08');
    const sx = W * .06, sy = H * (portrait ? .16 : .14), sw = W * .88, sh = H * (portrait ? .56 : .62);
    // 幕布：中心亮、四周暗的暖光
    const defs = SV('defs'), rg = SV('radialGradient'); rg.setAttribute('id', 'spg'); [['0%', '#FFD98A'], ['60%', '#E9932F'], ['100%', '#7A2A0C']].forEach(([o, c]) => { const s = SV('stop'); s.setAttribute('offset', o); s.setAttribute('stop-color', c); rg.appendChild(s); }); defs.appendChild(rg); document.getElementById('ink').appendChild(defs);
    const screen = K.path(K.shape(sx, sy, sw, sh, 6 * S), '#5A1E0A', 10 * S, 'url(#spg)'); tl.fromTo(screen, { opacity: 0 }, { opacity: 1, duration: .6 }, .1);
    if (K.V.title) { const t = K.el('sp-t', K.V.title, { top: sy - (portrait ? 80 : 70) * S + 'px', fontSize: (portrait ? 48 : 42) * S + 'px' }); tl.fromTo(t, { opacity: 0 }, { opacity: 1, duration: .5 }, .3); }
    // 剪影小人：头 + 身体 + 镂空花纹 + 操纵杆
    const puppet = (x, y, h, flip) => { const g = SV('g'); document.getElementById('ink').appendChild(g); const f = flip ? -1 : 1, c = '#1A0A05';
      K.path(K.roughEllipse(x, y - h * .82, h * .09, h * .1, 0), null, 0, c, g);
      K.path(`M ${x - h * .12} ${y - h * .7} L ${x + h * .12} ${y - h * .7} L ${x + h * .2} ${y - h * .2} L ${x - h * .2} ${y - h * .2} Z`, null, 0, c, g);
      K.path(`M ${x - h * .08} ${y - h * .2} L ${x - h * .12} ${y} M ${x + h * .08} ${y - h * .2} L ${x + h * .12} ${y}`, c, h * .05, null, g);
      K.path(`M ${x + f * h * .12} ${y - h * .65} L ${x + f * h * .32} ${y - h * .45}`, c, h * .04, null, g);
      K.path(K.roughEllipse(x, y - h * .45, h * .04, h * .06, 0), null, 0, '#E9932F', g);
      K.path(`M ${x} ${y - h * .45} L ${x + f * h * .05} ${y + h * .5} M ${x + f * h * .32} ${y - h * .45} L ${x + f * h * .4} ${y + h * .5}`, '#3A1608', 2 * S, null, g);
      return g; };
    const ph = sh * .62, fs = (portrait ? 44 : 38) * S;
    let t = .8;
    sc.forEach((s, i) => {
      const a = puppet(sx + sw * .32, sy + sh * .88, ph, false), b = puppet(sx + sw * .68, sy + sh * .88, ph * (.85 + .1 * (i % 2)), true);
      tl.set([a, b], { opacity: 0 }, 0); tl.set([a, b], { opacity: 1 }, t);
      tl.fromTo(a, { x: -sw * .5 }, { x: 0, duration: .7, ease: 'power2.out' }, t); tl.fromTo(b, { x: sw * .5 }, { x: 0, duration: .7, ease: 'power2.out' }, t + .1);
      tl.to([a, b], { rotation: (k) => k ? 4 : -4, svgOrigin: `${W / 2} ${sy + sh}`, duration: .35, yoyo: true, repeat: 3, ease: 'sine.inOut' }, t + .8);
      const cp = K.el('sp-cap', s, { top: sy + sh + 40 * S + 'px', fontSize: fs + 'px' }); tl.fromTo(cp, { opacity: 0 }, { opacity: 1, duration: .4 }, t + .5);
      if (i < n - 1) { tl.to([a, b], { opacity: 0, duration: .3 }, t + 2.3); tl.to(cp, { opacity: 0, duration: .3 }, t + 2.3); }
      t += 2.6;
    });
""",
    dur=lambda d: round(.8 + len(_l(d, "scenes")[:4]) * 2.6 + .4, 2),
    examples={"story": {"scenes": ["从前，有个博主天天熬夜剪片", "后来，他做了一个工作台", "现在，他每天十点就睡了"], "title": "《剪片记》"}},
)

# ---------------------------------------------------------------- 5 彩色玻璃窗
L["stained-window"] = dict(
    label="彩窗点亮", ref="彩色玻璃窗：拱形窗分成几块彩色玻璃，阳光一块块透进来点亮，每块写一个词",
    vars=V(("title", "标题（可空）", "一个好作品的五块拼图"),
           ("panes", "玻璃块 JSON：[\"…\"] 3–6 块", ["真实", "具体", "有用", "好看", "能复用"]),
           ("center", "最顶上的圆窗（可空）", "作品"),
           BG),
    css="""  .sw-l { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: #fff; text-shadow: 0 0 8px rgba(0,0,0,.6); }
  .sw-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #F2E6C4; }""",
    js="""
    const ps = (K.parse(K.V.panes) || []).slice(0, 6), n = ps.length, cols = ['#C0392B', '#2E6DB4', '#D4A017', '#2E8B57', '#7D3C98', '#D35400'];
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#1B1712');
    if (K.V.title) { const t = K.el('sw-t', K.V.title, { top: H * .05 + 'px', fontSize: (portrait ? 56 : 48) * S + 'px' }); tl.fromTo(t, { opacity: 0 }, { opacity: 1, duration: .4 }, .1); }
    const ww = Math.min(W * (portrait ? .82 : .44), H * .55), wh = ww * 1.45, wx = (W - ww) / 2, wy = H * (portrait ? .16 : .14) + (portrait ? 0 : 20 * S), r = ww / 2;
    // 窗框：下面矩形 + 上面半圆拱
    const lead = '#0E0B08', fr = K.path(`M ${wx} ${wy + r} A ${r} ${r} 0 0 1 ${wx + ww} ${wy + r} L ${wx + ww} ${wy + wh} L ${wx} ${wy + wh} Z`, lead, 14 * S, '#2A241C');
    // 玻璃块：竖向等分成 n 条（下半部），每条一个颜色
    const bw = ww / n, panes = ps.map((p, i) => { const x = wx + i * bw, y0 = wy + r, path = K.path(K.shape(x + 4 * S, y0 + 4 * S, bw - 8 * S, wh - r - 8 * S, 0), lead, 6 * S, cols[i % cols.length]); path.setAttribute('fill-opacity', .25);
      const l = K.el('sw-l', p, { left: x + 'px', top: y0 + 'px', width: bw + 'px', height: wh - r + 'px', fontSize: Math.min(bw * .3, (portrait ? 46 : 40) * S) + 'px', writingMode: bw < 160 * S ? 'vertical-rl' : 'horizontal-tb' }); return { path, l }; });
    const rose = K.path(K.roughEllipse(wx + r, wy + r * .9, r * .45, r * .45, 0), lead, 8 * S, '#E8C547'); rose.setAttribute('fill-opacity', .25);
    for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; K.path(`M ${wx + r} ${wy + r * .9} L ${wx + r + Math.cos(a) * r * .45} ${wy + r * .9 + Math.sin(a) * r * .45}`, lead, 5 * S); }
    tl.fromTo(fr, { opacity: 0 }, { opacity: 1, duration: .5 }, .2);
    panes.forEach((p, i) => { const t = .8 + i * .45; tl.set(p.l, { opacity: 0 }, 0); tl.to(p.path, { attr: { 'fill-opacity': 1 }, duration: .4 }, t); tl.fromTo(p.path, { filter: 'brightness(1)' }, { filter: 'brightness(1.5)', duration: .2, yoyo: true, repeat: 1 }, t); tl.to(p.l, { opacity: 1, duration: .3 }, t + .15); });
    const tr = .8 + n * .45 + .2; tl.to(rose, { attr: { 'fill-opacity': 1 }, duration: .5 }, tr);
    if (K.V.center) { const c = K.el('sw-l', K.V.center, { left: wx + r * .55 + 'px', top: wy + r * .45 + 'px', width: r * .9 + 'px', height: r * .9 + 'px', fontSize: r * .28 + 'px', color: '#3A2A00', textShadow: 'none' }); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .4 }, tr + .2); }
    // 地上的彩色光斑
    panes.forEach((p, i) => { const g = K.path(K.shape(wx + i * bw - 20 * S, wy + wh + 30 * S, bw + 40 * S, H - (wy + wh) - 30 * S, 0), null, 0, cols[i % cols.length]); g.setAttribute('opacity', 0); g.style.filter = `blur(${18 * S}px)`; tl.to(g, { opacity: .35, duration: .6 }, .8 + i * .45 + .2); });
""",
    dur=lambda d: round(.8 + len(_l(d, "panes")[:6]) * .45 + 2.6, 2),
    examples={"work": {"title": "一个好作品的五块拼图", "panes": ["真实", "具体", "有用", "好看", "能复用"], "center": "作品"}},
)

# ---------------------------------------------------------------- 6 浮世绘卷轴
L["ukiyo-scroll"] = dict(
    label="卷轴展开", ref="浮世绘：一幅卷轴从中间向两边展开，青海波纹样铺底，竖排题签和一行行说明",
    vars=V(("label", "竖排题签（4–8 字）", "做号三年记"),
           ("lines", "说明 JSON：[\"…\"] 2–4 行", ["第一年：什么都试", "第二年：只做一件事", "第三年：把它做成产品"]),
           BG),
    css="""  .us-tag { position: absolute; display: flex; align-items: center; justify-content: center; writing-mode: vertical-rl; font-family: """ + SERIF + """; font-weight: 900; color: #1E2A44; background: #F3E9D2; border: 3px solid #1E2A44; letter-spacing: .2em; }
  .us-l { position: absolute; font-family: """ + SERIF + """; font-weight: 800; color: #1E2A44; white-space: nowrap; background: rgba(243,233,210,.88); padding: .1em .5em; }""",
    js="""
    const ls = (K.parse(K.V.lines) || []).slice(0, 4);
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#2B2118');
    const sw = W * (portrait ? .9 : .86), sh = H * (portrait ? .7 : .74), sx = (W - sw) / 2, sy = (H - sh) / 2, cx = W / 2;
    const defs = SV('defs'), cp = SV('clipPath'); cp.setAttribute('id', 'usc'); const cr = SV('rect'); cr.setAttribute('y', sy); cr.setAttribute('height', sh); cp.appendChild(cr); defs.appendChild(cp); document.getElementById('ink').appendChild(defs);
    const g = SV('g'); g.setAttribute('clip-path', 'url(#usc)'); document.getElementById('ink').appendChild(g);
    K.path(K.shape(sx, sy, sw, sh, 0), null, 0, '#EFE3C6', g);
    // 青海波：一排排同心半圆
    const R = Math.min(sw, sh) * .07; for (let row = 0; row * R * .5 < sh * .45; row++) for (let col = -1; col * R * 2 < sw + R * 2; col++) { const x = sx + col * R * 2 + (row % 2 ? R : 0), y = sy + sh - row * R * .5;
      for (let k = 3; k >= 1; k--) { const p = K.path(`M ${x - R * k / 3} ${y} A ${R * k / 3} ${R * k / 3} 0 0 1 ${x + R * k / 3} ${y} Z`, '#1E2A44', 1.5 * S, k % 2 ? '#3F6E9E' : '#EFE3C6', g); } }
    // 远处的一轮红日 + 两道浪线
    K.path(K.roughEllipse(sx + sw * .78, sy + sh * .25, sh * .1, sh * .1, 0), null, 0, '#C2402B', g);
    const o = { w: 0 }; const upd = () => { cr.setAttribute('x', cx - o.w / 2); cr.setAttribute('width', o.w); };
    upd(); tl.to(o, { w: sw, duration: 1.4, ease: 'power2.inOut', onUpdate: upd }, .3);
    // 两根卷轴棍跟着往两边走
    const rods = [-1, 1].map((s) => K.path(K.shape(-12 * S, sy - 20 * S, 24 * S, sh + 40 * S, 6 * S), '#1A120C', 2 * S, '#6B3E1F'));
    rods.forEach((r, k) => { tl.fromTo(r, { x: cx }, { x: cx + (k ? 1 : -1) * sw / 2, duration: 1.4, ease: 'power2.inOut' }, .3); });
    const lb = [...(K.V.label || '')], tw = Math.min(sw * .1, 90 * S), th = tw * (lb.length * 1.25 + .8);
    const tag = K.el('us-tag', K.V.label || '', { left: sx + sw * .06 + 'px', top: sy + sh * .08 + 'px', width: tw + 'px', height: th + 'px', fontSize: tw * .62 + 'px' }); tl.fromTo(tag, { opacity: 0 }, { opacity: 1, duration: .4 }, 1.6);
    const fs = (portrait ? 40 : 36) * S; ls.forEach((l, i) => { const e = K.el('us-l', l, { left: sx + sw * .06 + tw + 30 * S + 'px', top: sy + sh * .1 + i * fs * 1.7 + 'px', fontSize: fs + 'px' }); tl.fromTo(e, { opacity: 0, x: -14 * S }, { opacity: 1, x: 0, duration: .4 }, 1.9 + i * .45); });
""",
    dur=lambda d: round(1.9 + len(_l(d, "lines")[:4]) * .45 + 2.0, 2),
    examples={"years": {"label": "做号三年记", "lines": ["第一年：什么都试", "第二年：只做一件事", "第三年：把它做成产品"]}},
)

# ---------------------------------------------------------------- 7 彩铅排线上色
L["pencil-hatch"] = dict(
    label="彩铅排线", ref="彩铅科普插画：先勾轮廓，再用斜排线一块块涂上颜色，最后标注",
    vars=V(("title", "标题（可空）", "一条视频的时间都花在哪"),
           ("parts", "色块 JSON：[{label, value: 占比 0–1}] 2–5 块", [{"label": "写稿", "value": .35}, {"label": "录制", "value": .15}, {"label": "剪辑", "value": .4}, {"label": "发布", "value": .1}]),
           BG),
    css="""  .ph-l { position: absolute; font-weight: 800; color: #3A3530; white-space: nowrap; font-family: 'LXGW WenKai', 'Kaiti SC', sans-serif; }
  .ph-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #3A3530; font-family: 'LXGW WenKai', 'Kaiti SC', sans-serif; }""",
    js="""
    const ps = (K.parse(K.V.parts) || []).slice(0, 5), cols = ['#E0604F', '#4F8FD6', '#E8B33C', '#5BAF6A', '#9B6FCF'];
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#F7F3EA');
    if (K.V.title) { const t = K.el('ph-t', K.V.title, { top: H * .06 + 'px', fontSize: (portrait ? 64 : 56) * S + 'px' }); tl.fromTo(t, { opacity: 0 }, { opacity: 1, duration: .4 }, .1); }
    // 一个大长条：按占比切成几段，先描边，再排线填色
    const bx = W * .07, bw = W * .86, by = H * (portrait ? .36 : .34), bh = H * (portrait ? .2 : .26), tot = ps.reduce((a, p) => a + (+p.value || 0), 0) || 1;
    let x = bx, t = .5; const fs = (portrait ? 40 : 36) * S;
    ps.forEach((p, i) => {
      const w = bw * (+p.value || 0) / tot, col = cols[i % cols.length];
      const out = K.drawable(K.path(K.roughRect ? K.shape(x, by, w, bh, 2 * S) : '', '#3A3530', 3 * S)); out.setAttribute('fill', 'none'); tl.to(out, { strokeDashoffset: 0, duration: .4 }, t);
      // 排线：一组斜线，裁在色块里，逐条出现
      const id = 'phc' + i, cp = SV('clipPath'); cp.setAttribute('id', id); const r = SV('rect'); r.setAttribute('x', x); r.setAttribute('y', by); r.setAttribute('width', w); r.setAttribute('height', bh); cp.appendChild(r);
      const defs = SV('defs'); defs.appendChild(cp); document.getElementById('ink').appendChild(defs);
      const g = SV('g'); g.setAttribute('clip-path', `url(#${id})`); document.getElementById('ink').appendChild(g);
      const lines = []; for (let k = -bh; k < w + bh; k += 9 * S) { const l = K.path(`M ${x + k} ${by + bh + 4} L ${x + k + bh * .9 + (K.rnd() - .5) * 8 * S} ${by - 4}`, col, (3 + 2 * K.rnd()) * S, null, g); l.setAttribute('opacity', .7 + .3 * K.rnd()); lines.push(l); }
      tl.fromTo(lines, { opacity: 0 }, { opacity: (k) => .75, duration: .05, stagger: { amount: .8 } }, t + .3);
      const lb = K.el('ph-l', `${p.label}  ${Math.round((+p.value || 0) / tot * 100)}%`, { fontSize: fs + 'px', color: col }); lb.style.left = x + w / 2 - lb.offsetWidth / 2 + 'px'; lb.style.top = (i % 2 ? by + bh + 30 * S : by - lb.offsetHeight - 30 * S) + 'px';
      const ld = K.path(`M ${x + w / 2} ${i % 2 ? by + bh : by} L ${x + w / 2} ${i % 2 ? by + bh + 26 * S : by - 26 * S}`, '#3A3530', 2 * S);
      tl.fromTo([lb, ld], { opacity: 0 }, { opacity: 1, duration: .3 }, t + 1.0);
      x += w; t += 1.2;
    });
""",
    dur=lambda d: round(.5 + len(_l(d, "parts")[:5]) * 1.2 + 1.8, 2),
    examples={"time": {"title": "一条视频的时间都花在哪", "parts": [{"label": "写稿", "value": .35}, {"label": "录制", "value": .15}, {"label": "剪辑", "value": .4}, {"label": "发布", "value": .1}]}},
)

# ---------------------------------------------------------------- 8 蜡笔绘本页
L["crayon-page"] = dict(
    label="蜡笔绘本页", ref="蜡笔绘本：蜡笔一笔笔画出太阳、小房子和小人，下面一行行故事字",
    vars=V(("lines", "故事 JSON：[\"…\"] 1–3 行", ["小花每天都想做一条视频，", "可是每次都剪到半夜。", "有一天，她找到了一个好帮手。"]),
           BG),
    css="""  .cp-l { position: absolute; left: 6%; width: 88%; text-align: center; font-weight: 700; color: #3A2E22; font-family: 'LXGW WenKai', 'Kaiti SC', sans-serif; line-height: 1.5; }""",
    js="""
    const ls = (K.parse(K.V.lines) || []).slice(0, 3);
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#FFF9EC');
    // 蜡笔质感：用粗线 + 粗糙虚线叠两遍
    const cray = (d, c, w, t, dur) => { const a = K.drawable(K.path(d, c, w)), b = K.drawable(K.path(d, c, w * .6)); [a, b].forEach((p) => { p.setAttribute('fill', 'none'); p.setAttribute('stroke-linecap', 'round'); p.style.filter = 'url(#crn)'; }); b.setAttribute('opacity', .6);
      tl.to([a, b], { strokeDashoffset: 0, duration: dur || .6, ease: 'power1.inOut' }, t); };
    const defs = SV('defs'), f = SV('filter'); f.setAttribute('id', 'crn'); const tb = SV('feTurbulence'); tb.setAttribute('baseFrequency', '0.9'); tb.setAttribute('numOctaves', '2'); tb.setAttribute('result', 'n');
    const dm = SV('feDisplacementMap'); dm.setAttribute('in', 'SourceGraphic'); dm.setAttribute('in2', 'n'); dm.setAttribute('scale', 6 * S); f.appendChild(tb); f.appendChild(dm); defs.appendChild(f); document.getElementById('ink').appendChild(defs);
    const gy = H * (portrait ? .55 : .6), u = Math.min(W, H) / 10;
    cray(`M 0 ${gy} Q ${W * .3} ${gy - u * .4} ${W * .6} ${gy} T ${W} ${gy - u * .2}`, '#6BB04A', 14 * S, .2, .8);
    let sd = ''; for (let k = 0; k < 10; k++) { const a = k / 10 * Math.PI * 2; sd += `M ${W * .8 + Math.cos(a) * u * 1.1} ${H * .16 + Math.sin(a) * u * 1.1} L ${W * .8 + Math.cos(a) * u * 1.6} ${H * .16 + Math.sin(a) * u * 1.6} `; }
    cray(K.roughEllipse(W * .8, H * .16, u * .8, u * .8, 4 * S), '#F2A93B', 16 * S, .6, .6); cray(sd, '#F2A93B', 8 * S, 1.0, .5);
    const hx = W * .25, hy = gy; cray(`M ${hx} ${hy} L ${hx} ${hy - u * 2} L ${hx + u * 2.4} ${hy - u * 2} L ${hx + u * 2.4} ${hy}`, '#D9534F', 12 * S, 1.3, .6);
    cray(`M ${hx - u * .3} ${hy - u * 2} L ${hx + u * 1.2} ${hy - u * 3.2} L ${hx + u * 2.7} ${hy - u * 2}`, '#8B5A2B', 12 * S, 1.8, .5);
    cray(K.shape(hx + u * .9, hy - u * 1.1, u * .6, u * 1.1, 0), '#4F8FD6', 9 * S, 2.2, .4);
    const px = W * (portrait ? .7 : .6); cray(K.roughEllipse(px, gy - u * 1.9, u * .35, u * .35, 2 * S), '#3A2E22', 8 * S, 2.5, .3);
    cray(`M ${px} ${gy - u * 1.55} L ${px} ${gy - u * .7} M ${px} ${gy - u * .7} L ${px - u * .35} ${gy} M ${px} ${gy - u * .7} L ${px + u * .35} ${gy} M ${px - u * .5} ${gy - u * 1.3} L ${px + u * .5} ${gy - u * 1.3}`, '#3A2E22', 8 * S, 2.8, .5);
    const fs = (portrait ? 46 : 42) * S;
    ls.forEach((l, i) => { const e = K.el('cp-l', l, { top: H * (portrait ? .66 : .72) + i * fs * 1.6 + 'px', fontSize: fs + 'px' }); const ch = [...l]; e.textContent = ''; const o = { n: 0 };
      tl.to(o, { n: ch.length, duration: ch.length * .07, ease: 'none', onUpdate: () => e.textContent = ch.slice(0, Math.round(o.n)).join('') }, 3.3 + i * 1.3); });
""",
    dur=lambda d: round(3.3 + len(_l(d, "lines")[:3]) * 1.3 + 1.8, 2),
    examples={"helper": {"lines": ["小花每天都想做一条视频，", "可是每次都剪到半夜。", "有一天，她找到了一个好帮手。"]}},
)

# ---------------------------------------------------------------- 9 油画厚涂
L["impasto-strokes"] = dict(
    label="厚涂笔触", ref="油画厚涂：几道粗笔触刷满画面，颜料堆出肌理，标题像被刷上去一样出现",
    vars=V(("title", "标题", "慢一点，做深一点"),
           ("sub", "副标题（可空）", "2026 的内容计划"),
           BG),
    css="""  .im-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #FFF6E6; font-family: """ + SERIF + """; text-shadow: .04em .05em 0 rgba(0,0,0,.35); }
  .im-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 700; color: #FBE7C6; font-family: """ + SERIF + """; letter-spacing: .3em; }""",
    js="""
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#2A1C14');
    const defs = SV('defs'), f = SV('filter'); f.setAttribute('id', 'imp'); const tb = SV('feTurbulence'); tb.setAttribute('type', 'fractalNoise'); tb.setAttribute('baseFrequency', '0.02 0.3'); tb.setAttribute('numOctaves', '3'); tb.setAttribute('result', 'n');
    const dm = SV('feDisplacementMap'); dm.setAttribute('in', 'SourceGraphic'); dm.setAttribute('in2', 'n'); dm.setAttribute('scale', 30 * S); f.appendChild(tb); f.appendChild(dm);
    const lt = SV('feDiffuseLighting'); defs.appendChild(f); document.getElementById('ink').appendChild(defs);
    const cols = ['#1F4E79', '#C8553D', '#F2A541', '#2D6A4F', '#7B2D26', '#E9C46A'];
    for (let k = 0; k < 9; k++) { const y = H * (k / 8) + (K.rnd() - .5) * H * .08, w = H * (.16 + .1 * K.rnd()), dir = k % 2 ? 1 : -1;
      const p = K.drawable(K.path(`M ${dir > 0 ? -W * .1 : W * 1.1} ${y} C ${W * .3} ${y - w * .5 * dir}, ${W * .7} ${y + w * .5 * dir}, ${dir > 0 ? W * 1.1 : -W * .1} ${y + (K.rnd() - .5) * w}`, cols[k % cols.length], w));
      p.setAttribute('fill', 'none'); p.setAttribute('stroke-linecap', 'round'); p.style.filter = 'url(#imp)';
      tl.to(p, { strokeDashoffset: 0, duration: .5, ease: 'power2.out' }, .1 + k * .18); }
    // 标题：从左往右「刷」出来
    const tt = K.V.title || '', fs = Math.min(W * .86 / Math.max(3, [...tt].length), (portrait ? 140 : 150) * S), te = K.el('im-t', tt, { top: H * .42 - fs * .6 + 'px', fontSize: fs + 'px' });
    tl.fromTo(te, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: .9, ease: 'power2.inOut' }, 1.9);
    if (K.V.sub) { const s = K.el('im-s', K.V.sub, { top: H * .42 + fs * .75 + 'px', fontSize: (portrait ? 44 : 38) * S + 'px' }); tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: .5 }, 2.8); }
""",
    dur=lambda d: 5.0,
    examples={"plan": {"title": "慢一点，做深一点", "sub": "2026 的内容计划"}},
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
