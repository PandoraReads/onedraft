#!/usr/bin/env python3
"""第十三批版式（12-04 晚）：数据 / 地图类 10 个。
方向来自 Lemo-Opuscar 里「本质是动效」的风格（style.json 的名字和一句话简介，MIT 数据），动画全部由 OneDraft 原创实现。
运行：python3 motion/tools/_gen_batch13.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")
NOTE = ("note", "底部一句（可空）", "")


def _l(d, k):
    v = d.get(k)
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: return []
    return v if isinstance(v, list) else []


TXT = """  .c-lab { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; }
  .c-sub { position: absolute; font-weight: 700; color: var(--ink-soft); white-space: nowrap; }
  .c-big { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; font-variant-numeric: tabular-nums; line-height: 1; }
  .c-note { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--ink-soft); }"""
NOTE_JS = """
    if (K.V.note) { const nt = K.el('c-note', K.V.note, { top: H * .92 + 'px', fontSize: (portrait ? 42 : 36) * S + 'px' }); tl.fromTo(nt, { opacity: 0, y: 16 * S }, { opacity: 1, y: 0, duration: .4 }, END); }
"""
COUNT_JS = """
    const countTo = (el, val, t, d) => { const s = String(val), tgt = parseFloat(s.replace(/[^\\d.]/g, '')) || 0, dec = (s.split('.')[1] || '').replace(/\\D/g, '').length, pre = s.match(/^[^\\d]*/)[0], suf = s.replace(/^[^\\d]*[\\d,.]*/, ''), o = { v: 0 };
      tl.to(o, { v: tgt, duration: d || .8, ease: 'power2.out', onUpdate: () => { el.textContent = pre + o.v.toLocaleString(undefined, { minimumFractionDigits: dec, maximumFractionDigits: dec }) + suf; } }, t); tl.call(() => { el.textContent = s; }, null, t + (d || .8) + .01); };"""

# ---------------------------------------------------------------- 1 线路图生长
L["transit-map"] = dict(
    label="线路图生长", ref="Lemo 地铁线路图：线路一条条长出来，站点亮起，年份和总长跟着涨",
    vars=V(("title", "标题（可空）", "我的知识网络，三年长成这样"),
           ("lines", "线路 JSON：[{name, stations: [\"…\"]}] 1–5 条", [
               {"name": "AI 工具", "stations": ["ChatGPT", "Claude", "Cursor", "Agent"]},
               {"name": "剪辑", "stations": ["剪映", "字幕", "版式", "自动化"]},
               {"name": "写作", "stations": ["笔记", "选题", "文案", "Skill"]}]),
           ("years", "年份范围 JSON：[开始, 结束]（可空）", [2023, 2026]),
           ("total", "右下角总数（可空，如 21 条线）", "12 站"),
           BG),
    css=TXT + """
  .tm-st { position: absolute; font-weight: 800; color: var(--ink); white-space: nowrap; }
  .tm-ln { position: absolute; font-weight: 900; color: #fff; padding: .1em .5em; border-radius: .4em; white-space: nowrap; }""",
    js=COUNT_JS + """
    const ls = (K.parse(K.V.lines) || []).slice(0, 5), yr = K.parse(K.V.years) || [];
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 70 * S, bot = H * .84;
    const cols = ['--pen-red', '--pen-blue', '--marker', '--accent-fill', '--ink'].map(C).filter(Boolean);
    // 预设线路走向（归一化坐标），横平竖直 + 45° 拐角，互相交叉
    const R = portrait ? [[[.08, .18], [.5, .18], [.72, .4], [.72, .95]], [[.3, .02], [.3, .5], [.6, .8], [.95, .8]], [[.05, .62], [.45, .62], [.9, .17]], [[.95, .45], [.55, .45], [.15, .95]], [[.5, .98], [.5, .3], [.8, .02]]]
                       : [[[.04, .3], [.4, .3], [.62, .7], [.96, .7]], [[.3, .02], [.3, .45], [.55, .95]], [[.1, .9], [.45, .9], [.75, .3], [.97, .3]], [[.65, .02], [.65, .5], [.9, .98]], [[.02, .6], [.98, .6]]];
    const fs = (portrait ? 30 : 26) * S;
    let t = .6; const per = 2.2;
    ls.forEach((ln, i) => {
      const col = cols[i % cols.length], st = ln.stations || [], n = Math.max(2, st.length);
      const pts = R[i % R.length].map(([u, v]) => [W * .05 + W * .9 * u, top + (bot - top) * v]);
      const p = K.drawable(K.path('M ' + pts.map((q) => q.join(' ')).join(' L '), col, 16 * S)); p.setAttribute('stroke-linecap', 'round'); p.setAttribute('fill', 'none');
      const len = p.getTotalLength();
      tl.to(p, { strokeDashoffset: 0, duration: per, ease: 'none' }, t);
      st.forEach((s, k) => {
        const f = (k + .5) / n, q = p.getPointAtLength(len * f), q2 = p.getPointAtLength(Math.min(len, len * f + 2)), ang = Math.atan2(q2.y - q.y, q2.x - q.x), r = 15 * S;
        const dot = K.path(K.roughEllipse(q.x, q.y, r, r, 0), C('--ink'), 5 * S, C('--paper') || '#fff');
        tl.fromTo(dot, { scale: 0, svgOrigin: `${q.x} ${q.y}` }, { scale: 1, duration: .25, ease: 'back.out(3)' }, t + per * f);
        const e = K.el('tm-st', s, { fontSize: fs + 'px' }), nx = -Math.sin(ang), ny = Math.cos(ang), off = 30 * S;
        e.style.left = q.x + nx * off - (nx < -.3 ? e.offsetWidth : nx > .3 ? 0 : e.offsetWidth / 2) + 'px'; e.style.top = q.y + ny * off - (ny < -.3 ? e.offsetHeight : ny > .3 ? 0 : e.offsetHeight / 2) + 'px';
        tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .2 }, t + per * f + .1);
      });
      const nm = K.el('tm-ln', ln.name || '', { fontSize: fs * 1.1 + 'px', background: col }); nm.style.left = Math.max(4 * S, Math.min(W - nm.offsetWidth - 4 * S, pts[0][0] - nm.offsetWidth / 2)) + 'px'; nm.style.top = Math.max(top - 20 * S, pts[0][1] - nm.offsetHeight - 24 * S) + 'px';
      tl.fromTo(nm, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .3 }, t);
      t += per * .7;
    });
    const END = t + per * .3;
    if (yr.length === 2) { const y = K.el('c-big', String(yr[0]), { fontSize: (portrait ? 70 : 64) * S + 'px', color: C('--ink-soft') }); y.style.left = W * .05 + 'px'; y.style.top = H * .88 + 'px';
      const o = { v: +yr[0] }; tl.to(o, { v: +yr[1], duration: END - .6, ease: 'none', onUpdate: () => y.textContent = Math.round(o.v) }, .6); }
    if (K.V.total) { const tt = K.el('c-big', K.V.total, { fontSize: (portrait ? 70 : 64) * S + 'px', color: C('--pen-red') }); tt.style.left = W * .95 - tt.offsetWidth + 'px'; tt.style.top = H * .88 + 'px'; tl.fromTo(tt, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, END); }
""",
    dur=lambda d: round(.6 + max(1, len(_l(d, "lines"))) * 2.2 * .7 + 2.2 * .3 + 2.2, 2),
    examples={"net": {"title": "我的知识网络，三年长成这样", "lines": [
        {"name": "AI 工具", "stations": ["ChatGPT", "Claude", "Cursor", "Agent"]},
        {"name": "剪辑", "stations": ["剪映", "字幕", "版式", "自动化"]},
        {"name": "写作", "stations": ["笔记", "选题", "文案", "Skill"]}], "years": [2023, 2026], "total": "12 站"}},
)

# ---------------------------------------------------------------- 2 层层放大

# ---------------------------------------------------------------- 3 卫星前后对比

# ---------------------------------------------------------------- 4 点云扫描
L["lidar-survey"] = dict(
    label="点云扫描", ref="Lemo 点云测绘：一道扫描线扫过一片杂乱的点，露出底下藏着的结构",
    vars=V(("title", "标题（可空）", "一堆杂乱的笔记里，藏着什么"),
           ("layers", "被扫出来的结构 JSON：[\"…\"] 2–5 层，从上到下", ["灵感", "选题", "文案", "视频"]),
           ("measure", "最后量出来的数字（可空）", "4 层工作流"),
           BG),
    css=TXT + """
  .ld-l { position: absolute; font-weight: 900; color: var(--on-accent, var(--ink)); background: var(--accent-fill, var(--marker)); padding: .05em .5em; border-radius: .3em; white-space: nowrap; }
  .ld-m { position: absolute; font-weight: 900; color: var(--pen-red); white-space: nowrap; }""",
    js="""
    const ly = (K.parse(K.V.layers) || []).slice(0, 5), n = ly.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 40 * S, bot = H * .9, x0 = W * .06, x1 = W * .94;
    const soft = C('--ink-soft'), acc = C('--accent-fill') || C('--marker');
    // 杂乱点云
    const dots = [];
    for (let i = 0; i < 520; i++) { const x = x0 + (x1 - x0) * K.rnd(), y = top + (bot - top) * K.rnd(), r = (2 + 3 * K.rnd()) * S; const d = K.path(K.roughEllipse(x, y, r, r, 0), null, 0, soft); d.setAttribute('opacity', .55); dots.push([d, y]); }
    tl.fromTo(dots.map((d) => d[0]), { opacity: 0 }, { opacity: .55, duration: .6, stagger: { amount: .6 } }, .3);
    // 结构：几条阶梯平台，扫描线经过时显形，杂点变淡
    const lh = (bot - top) / n;
    const plats = ly.map((l, i) => { const y = top + lh * (i + .6), w = (x1 - x0) * (.5 + .1 * i), x = x0 + (x1 - x0 - w) / 2;
      const p = K.drawable(K.path(`M ${x} ${y} L ${x + w} ${y} M ${x} ${y} L ${x} ${y - lh * .35} M ${x + w} ${y} L ${x + w} ${y - lh * .35}`, acc, 6 * S)); return { p, y, x, w }; });
    const scanY = (f) => top + (bot - top) * f, line = K.path(`M ${x0} 0 L ${x1} 0`, C('--pen-red'), 3 * S);
    const glow = K.path(K.shape(x0, -20 * S, x1 - x0, 40 * S, 0), null, 0, C('--pen-red')); glow.setAttribute('opacity', .12);
    const o = { f: 0 }, t0 = 1.5, dur = 3.2;
    tl.to(o, { f: 1, duration: dur, ease: 'none', onUpdate: () => { const y = scanY(o.f); line.setAttribute('transform', `translate(0,${y})`); glow.setAttribute('transform', `translate(0,${y})`); } }, t0);
    tl.set([line, glow], { opacity: 0 }, 0); tl.set([line, glow], { opacity: 1 }, t0); tl.to([line, glow], { opacity: 0, duration: .3 }, t0 + dur);
    dots.forEach(([d, y]) => tl.to(d, { opacity: .12, duration: .3 }, t0 + dur * (y - top) / (bot - top)));
    const fs = (portrait ? 40 : 34) * S;
    plats.forEach((q, i) => { const t = t0 + dur * (q.y - top) / (bot - top);
      tl.to(q.p, { strokeDashoffset: 0, duration: .5 }, t);
      const e = K.el('ld-l', ly[i], { fontSize: fs + 'px' }); e.style.left = q.x + q.w / 2 - e.offsetWidth / 2 + 'px'; e.style.top = q.y - lh * .35 - e.offsetHeight / 2 + 'px';
      tl.fromTo(e, { opacity: 0, scale: .7 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2)' }, t + .2); });
    if (K.V.measure) { const m = K.el('ld-m', K.V.measure, { fontSize: (portrait ? 64 : 56) * S + 'px' }); m.style.left = x1 - m.offsetWidth + 'px'; m.style.top = bot + 10 * S + 'px'; tl.fromTo(m, { opacity: 0 }, { opacity: 1, duration: .4 }, t0 + dur + .2); }
""",
    dur=lambda d: round(1.5 + 3.2 + 2.4, 2),
    examples={"notes": {"title": "一堆杂乱的笔记里，藏着什么", "layers": ["灵感", "选题", "文案", "视频"], "measure": "4 层工作流"}},
)

# ---------------------------------------------------------------- 5 条纹数据（数据叙事）

# ---------------------------------------------------------------- 6 数据实物化（方块堆叠）

# ---------------------------------------------------------------- 7 表格动画
L["spreadsheet"] = dict(
    label="表格动画", ref="Lemo 表格动画：一张表逐行填好，打开藏起来的一列，结论翻转",
    vars=V(("title", "标题（可空）", "只看总数，你会选错"),
           ("columns", "表头 JSON：[\"…\"] 2–6 列", ["方案", "总转化", "新粉转化", "老粉转化"]),
           ("rows", "行 JSON：[[…], …] 2–6 行", [["A", "8%", "12%", "6%"], ["B", "10%", "9%", "5%"]]),
           ("hidden", "先藏起来、后面才打开的列（从 0 数，可空）", "2"),
           ("highlight", "要高亮的格子 JSON：[[行, 列], …]（从 0 数，可空）", [[0, 2], [0, 3]]),
           ("note", "底部一句（可空）", "拆开一看，A 每一组都更好"),
           BG),
    css=TXT + """
  .sp-c { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 800; color: var(--ink); font-variant-numeric: tabular-nums; white-space: nowrap; overflow: hidden; }
  .sp-c.h { font-weight: 900; color: var(--ink); background: var(--card); }""",
    js="""
    const cs = K.parse(K.V.columns) || [], rs = K.parse(K.V.rows) || [], hid = K.V.hidden === '' ? -1 : parseInt(K.V.hidden), hl = K.parse(K.V.highlight) || [];
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const nc = cs.length, nr = rs.length + 1, top = (K.V.title ? T.bottom : H * .08) + 50 * S, tw = W * (portrait ? .94 : .8), x0 = (W - tw) / 2;
    const rh = Math.min((H * .78 - top) / nr, (portrait ? 110 : 100) * S), cw = tw / nc, fs = Math.min(rh * .4, cw / 5);
    const grid = K.path(K.shape(x0, top, tw, rh * nr, 4 * S), C('--ink'), K.SW * .6, C('--card')); tl.fromTo(grid, { opacity: 0 }, { opacity: 1, duration: .3 }, .3);
    const hdr = K.path(K.shape(x0, top, tw, rh, 4 * S), null, 0, C('--ink')); tl.fromTo(hdr, { opacity: 0 }, { opacity: 1, duration: .3 }, .4);
    for (let r = 1; r < nr; r++) { const l = K.path(`M ${x0} ${top + r * rh} L ${x0 + tw} ${top + r * rh}`, C('--ink-soft'), K.SW * .3); tl.fromTo(l, { opacity: 0 }, { opacity: 1, duration: .2 }, .4); }
    const colEls = cs.map(() => []);
    const hasH = hid >= 0 && hid < nc;
    cs.forEach((c, j) => { const e = K.el('sp-c', c, { left: x0 + j * cw + 'px', top: top + 'px', width: cw + 'px', height: rh + 'px', fontSize: fs + 'px', color: C('--paper') || '#fff', fontWeight: 900 }); colEls[j].push(e); if (!(hasH && j === hid)) tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .2 }, .5); });
    rs.forEach((row, i) => row.forEach((v, j) => { const e = K.el('sp-c', String(v), { left: x0 + j * cw + 'px', top: top + (i + 1) * rh + 'px', width: cw + 'px', height: rh + 'px', fontSize: fs * 1.1 + 'px' }); colEls[j].push(e);
      if (!(hasH && j === hid)) tl.fromTo(e, { opacity: 0, y: 8 * S }, { opacity: 1, y: 0, duration: .15 }, .8 + i * .35 + j * .06); }));
    // 隐藏列：先不出现，后面的列往左挤；之后撑开
    const t1 = .8 + rs.length * .35 + .6;
    if (hasH) {
      colEls[hid].forEach((e) => tl.set(e, { opacity: 0 }, 0));
      for (let j = hid + 1; j < nc; j++) colEls[j].forEach((e) => { tl.set(e, { x: -cw }, 0); tl.to(e, { x: 0, duration: .5, ease: 'power3.inOut' }, t1); });
      colEls[hid].forEach((e) => tl.fromTo(e, { opacity: 0, scaleX: 0 }, { opacity: 1, scaleX: 1, duration: .5, ease: 'power3.out', immediateRender: false }, t1 + .1));
      const mark = K.path(K.shape(x0 + hid * cw, top, cw, rh * nr, 0), C('--pen-red'), K.SW * 1.2); mark.setAttribute('fill', 'none'); tl.fromTo(mark, { opacity: 0 }, { opacity: 1, duration: .3 }, t1 + .6);
    }
    const t2 = t1 + 1.1;
    hl.forEach(([r, j], k) => { const e = colEls[j] && colEls[j][r + 1]; if (!e) return; const p = K.path(K.shape(x0 + j * cw + 4 * S, top + (r + 1) * rh + 4 * S, cw - 8 * S, rh - 8 * S, 4 * S), null, 0, C('--accent-fill') || C('--marker'));
      e.parentNode.appendChild(e); tl.fromTo(p, { opacity: 0, scale: .6, svgOrigin: `${x0 + (j + .5) * cw} ${top + (r + 1.5) * rh}` }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2)' }, t2 + k * .25); });
    const END = t2 + hl.length * .25 + .3;
    if (K.V.note) { const nt = K.el('c-note', K.V.note, { top: H * .86 + 'px', fontSize: (portrait ? 44 : 38) * S + 'px', color: C('--ink') }); tl.fromTo(nt, { opacity: 0, y: 16 * S }, { opacity: 1, y: 0, duration: .4 }, END); }
""",
    dur=lambda d: round(.8 + len(_l(d, "rows")) * .35 + .6 + 1.1 + len(_l(d, "highlight")) * .25 + .3 + 2.2, 2),
    examples={"simpson": {"title": "只看总数，你会选错", "columns": ["方案", "总转化", "新粉转化", "老粉转化"],
                          "rows": [["A", "8%", "12%", "6%"], ["B", "10%", "9%", "5%"]], "hidden": "2", "highlight": [[0, 2], [0, 3]],
                          "note": "拆开一看，A 每一组都更好"}},
)

# ---------------------------------------------------------------- 8 符号阵列计数
L["pictogram-count"] = dict(
    label="符号阵列计数", ref="Lemo 象形运动图形：同一个符号卡着节拍铺满一片，计数跟着跳，最后点亮其中一个",
    vars=V(("title", "标题（可空）", "每 100 个看完视频的人里"),
           ("icon", "符号（emoji 或一个字）", "🧍"),
           ("count", "一共几个（10–200）", "100"),
           ("hl", "点亮几个", "3"),
           ("caption", "点亮的那几个是什么", "只有 3 个会点关注"),
           BG),
    css=TXT + """
  .pg-i { position: absolute; display: flex; align-items: center; justify-content: center; line-height: 1; }
  .pg-c { position: absolute; font-weight: 900; color: var(--pen-red); white-space: nowrap; font-variant-numeric: tabular-nums; }""",
    js="""
    const N = Math.max(10, Math.min(200, parseInt(K.V.count) || 100)), hn = Math.max(0, Math.min(N, parseInt(K.V.hl) || 0));
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 30 * S, bot = H * (K.V.caption ? .8 : .9), aw = W * .9, ah = bot - top;
    let cols = Math.ceil(Math.sqrt(N * aw / ah)), rows = Math.ceil(N / cols); const cs = Math.min(aw / cols, ah / rows), x0 = (W - cols * cs) / 2;
    const ics = [], beat = Math.min(.04, 2.2 / N);
    for (let i = 0; i < N; i++) { const e = K.el('pg-i', K.V.icon || '●', { left: x0 + (i % cols) * cs + 'px', top: top + Math.floor(i / cols) * cs + 'px', width: cs + 'px', height: cs + 'px', fontSize: cs * .72 + 'px', filter: 'grayscale(1)', opacity: .5 }); ics.push(e); }
    tl.fromTo(ics, { scale: 0 }, { scale: 1, duration: .2, ease: 'back.out(3)', stagger: beat }, .4);
    const cnt = K.el('pg-c', '0', { fontSize: (portrait ? 70 : 60) * S + 'px' }); cnt.style.right = W * .05 + 'px'; cnt.style.top = H * .9 + 'px';
    const o = { v: 0 }; tl.to(o, { v: N, duration: N * beat, ease: 'none', onUpdate: () => cnt.textContent = Math.round(o.v) }, .4);
    const pick = []; while (pick.length < hn) { const k = Math.floor(K.rnd() * N); if (!pick.includes(k)) pick.push(k); }
    const t2 = .4 + N * beat + .5;
    tl.to(ics.filter((_, i) => !pick.includes(i)), { opacity: .18, duration: .4 }, t2);
    pick.forEach((k, j) => { tl.to(ics[k], { filter: 'grayscale(0)', opacity: 1, scale: 1.6, duration: .3, ease: 'back.out(3)' }, t2 + .3 + j * .2);
      const r = K.path(K.roughEllipse(x0 + (k % cols + .5) * cs, top + (Math.floor(k / cols) + .5) * cs, cs * .9, cs * .9, 2 * S), C('--pen-red'), K.SW); r.setAttribute('fill', 'none');
      tl.fromTo(r, { opacity: 0 }, { opacity: 1, duration: .2 }, t2 + .4 + j * .2); });
    tl.call(() => { cnt.textContent = hn + ' / ' + N; }, null, t2 + .3);
    if (K.V.caption) { const c = K.el('c-note', K.V.caption, { top: bot + 20 * S + 'px', fontSize: (portrait ? 52 : 46) * S + 'px', color: C('--ink') }); tl.fromTo(c, { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .4 }, t2 + .5 + hn * .2); }
""",
    dur=lambda d: round(.4 + max(10, min(200, int(d.get("count") or 100))) * min(.04, 2.2 / max(10, min(200, int(d.get("count") or 100)))) + 1.0 + max(0, int(d.get("hl") or 0)) * .2 + 2.2, 2),
    examples={"follow": {"title": "每 100 个看完视频的人里", "icon": "🧍", "count": "100", "hl": "3", "caption": "只有 3 个会点关注"}},
)

# ---------------------------------------------------------------- 9 流线汇聚
L["flow-field"] = dict(
    label="流线汇聚", ref="Lemo 流场风线：成百上千条细线顺着流向走，最后收成一条",
    vars=V(("title", "标题（可空）", "流量都流去哪了"),
           ("from", "起点说明", "所有刷到的人"),
           ("to", "终点说明", "你的主页"),
           ("caption", "收成一条之后的一句（可空）", "只有顺着这条路，才会留下"),
           BG),
    css=TXT + """
  .ff-t { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; background: var(--card); padding: .1em .5em; border-radius: .3em; border: 2px solid var(--ink); }""",
    js="""
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 30 * S, bot = H * .86;
    const sx = portrait ? W * .5 : W * .08, sy = portrait ? top + 40 * S : (top + bot) / 2, ex = portrait ? W * .5 : W * .9, ey = portrait ? bot - 40 * S : (top + bot) / 2;
    const ink = C('--ink'), acc = C('--pen-red');
    // 流场：从起点一侧散开的大片细线，沿着一个绕弯的场走向终点
    const lines = [], N = 90;
    for (let i = 0; i < N; i++) {
      const f = i / (N - 1); let x = portrait ? W * (.06 + .88 * f) : sx + (K.rnd() - .5) * W * .1, y = portrait ? top + (K.rnd()) * 60 * S : top + (bot - top) * f;
      let d = `M ${x} ${y}`; const steps = 40;
      for (let k = 1; k <= steps; k++) { const g = k / steps, tx = sx + (ex - sx) * g, ty = sy + (ey - sy) * g, curl = Math.sin(g * Math.PI * 2 + f * 3) * (portrait ? W : H) * .08 * (1 - g);
        x += ((portrait ? ex + curl : tx) - x) * (portrait ? .12 : .16) + (portrait ? 0 : (ex - sx) / steps * .2); y += ((portrait ? ty : ey + curl) - y) * (portrait ? .16 : .12) + (portrait ? (ey - sy) / steps * .2 : 0); d += ` L ${x} ${y}`; }
      const p = K.drawable(K.path(d, ink, (1 + K.rnd()) * S)); p.setAttribute('opacity', .35 + .3 * K.rnd()); lines.push(p);
    }
    lines.forEach((p, i) => tl.to(p, { strokeDashoffset: 0, duration: 2.2, ease: 'power1.inOut' }, .5 + (i % 15) * .04));
    // 收成一条粗线
    const main = K.drawable(K.path(`M ${sx} ${sy} C ${portrait ? W * .9 : (sx + ex) / 2} ${portrait ? (sy + ey) / 2 - H * .1 : sy - H * .25}, ${portrait ? W * .1 : (sx + ex) / 2} ${portrait ? (sy + ey) / 2 + H * .1 : ey + H * .25}, ${ex} ${ey}`, acc, 10 * S));
    tl.to(lines, { opacity: .08, duration: .5 }, 3.0); tl.to(main, { strokeDashoffset: 0, duration: 1.0, ease: 'power2.inOut' }, 3.1);
    const fs = (portrait ? 40 : 34) * S;
    const a = K.el('ff-t', K.V.from || '', { fontSize: fs + 'px' }); a.style.left = Math.max(10 * S, sx - (portrait ? a.offsetWidth / 2 : 0)) + 'px'; a.style.top = (portrait ? sy - a.offsetHeight - 10 * S : sy - a.offsetHeight / 2) + 'px';
    const b = K.el('ff-t', K.V.to || '', { fontSize: fs * 1.15 + 'px', background: acc, color: '#fff', borderColor: acc }); b.style.left = Math.min(W - b.offsetWidth - 10 * S, ex - (portrait ? b.offsetWidth / 2 : b.offsetWidth)) + 'px'; b.style.top = (portrait ? ey + 10 * S : ey - b.offsetHeight / 2) + 'px';
    tl.fromTo(a, { opacity: 0 }, { opacity: 1, duration: .3 }, .4); tl.fromTo(b, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .35, ease: 'back.out(2)' }, 4.0);
    if (K.V.caption) { const c = K.el('c-note', K.V.caption, { top: H * .9 + 'px', fontSize: (portrait ? 44 : 38) * S + 'px', color: C('--ink') }); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .4 }, 4.4); }
""",
    dur=lambda d: 6.6,
    examples={"traffic": {"title": "流量都流去哪了", "from": "所有刷到的人", "to": "你的主页", "caption": "只有顺着这条路，才会留下"}},
)

# ---------------------------------------------------------------- 10 小人模拟
L["agent-sim"] = dict(
    label="小人模拟", ref="Lemo 小人模拟实验：一群小人乱跑，一代代过去，一种颜色慢慢占满",
    vars=V(("title", "标题（可空）", "坚持日更的人，一年后还剩多少"),
           ("a", "A 组 JSON：{name, start: 0–1}（开始时占比）", {"name": "还在更", "start": .9}),
           ("b", "B 组名字", "停更了"),
           ("end", "结束时 A 组占比（0–1）", "0.15"),
           ("steps", "几代 / 几个阶段（3–12）", "12"),
           ("unit", "代的单位", "个月"),
           BG),
    css=TXT + """
  .as-bar { position: absolute; height: 1.2em; border: 2px solid var(--ink); border-radius: .3em; overflow: hidden; }
  .as-k { position: absolute; font-weight: 900; white-space: nowrap; display: flex; align-items: center; gap: .4em; }
  .as-k i { width: .8em; height: .8em; border-radius: 50%; display: inline-block; }""",
    js="""
    const A = K.parse(K.V.a) || {}, st = Math.max(3, Math.min(12, parseInt(K.V.steps) || 12)), p0 = +A.start || .5, p1 = Math.max(0, Math.min(1, parseFloat(K.V.end) || .1));
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + (portrait ? 160 : 120) * S, bot = H * .9, x0 = W * .06, x1 = W * .94, N = portrait ? 120 : 140;
    const ca = C('--pen-blue'), cb = C('--ink-soft'), fs = (portrait ? 34 : 30) * S;
    const ag = [];
    for (let i = 0; i < N; i++) { const x = x0 + (x1 - x0) * K.rnd(), y = top + (bot - top) * K.rnd(), r = 9 * S; const g = SV('g'); document.getElementById('ink').appendChild(g);
      const body = K.path(K.roughEllipse(0, 0, r, r, 0), null, 0, ca, g); K.path(K.roughEllipse(0, -r * 1.5, r * .6, r * .6, 0), null, 0, ca, g);
      g.setAttribute('transform', `translate(${x},${y})`); ag.push({ g, x, y, cut: K.rnd() }); }
    // 每个小人有一个「变色时刻」：按 A 组占比从 p0 降到 p1 排好
    const dur = st * .45, t0 = .8;
    ag.forEach((a, i) => {
      const pts = []; let x = a.x, y = a.y; for (let k = 0; k < 6; k++) { x = Math.max(x0, Math.min(x1, x + (K.rnd() - .5) * 140 * S)); y = Math.max(top, Math.min(bot, y + (K.rnd() - .5) * 140 * S)); pts.push([x, y]); }
      pts.forEach(([px, py], k) => tl.to(a.g, { attr: { transform: `translate(${px},${py})` }, duration: dur / 6, ease: 'sine.inOut' }, t0 + k * dur / 6));
      const startA = a.cut < p0, endA = a.cut < p1;
      tl.set(a.g.querySelectorAll('path'), { attr: { fill: startA ? ca : cb } }, 0);
      if (startA && !endA) { const when = t0 + dur * (p0 - a.cut) / ((p0 - p1) || 1); tl.to(a.g.querySelectorAll('path'), { attr: { fill: cb }, duration: .2 }, when); }
    });
    // 顶部：代数 + 占比条
    const gen = K.el('c-big', '0', { fontSize: (portrait ? 46 : 40) * S + 'px' }); gen.style.left = x0 + 'px'; gen.style.top = top - (portrait ? 140 : 100) * S + 'px';
    const o = { v: 0 }; tl.to(o, { v: st, duration: dur, ease: 'none', onUpdate: () => gen.textContent = `第 ${Math.round(o.v)} ${K.V.unit || ''}` }, t0);
    const bw = W * (portrait ? .5 : .36), bar = K.el('as-bar', null, { left: x1 - bw + 'px', top: top - (portrait ? 130 : 92) * S + 'px', width: bw + 'px', fontSize: fs + 'px', background: cb });
    const fill = K.el(null, null, { position: 'absolute', left: 0, top: 0, height: '100%', width: p0 * 100 + '%', background: ca }, bar);
    tl.to(fill, { width: p1 * 100 + '%', duration: dur, ease: 'none' }, t0);
    [[A.name, ca], [K.V.b, cb]].forEach(([nm, col], k) => { const e = K.el('as-k', null, { fontSize: fs * .9 + 'px', color: col }); e.innerHTML = `<i style="background:${col}"></i>`; e.appendChild(document.createTextNode(nm || '')); e.style.left = x1 - bw + k * bw * .5 + 'px'; e.style.top = top - (portrait ? 80 : 50) * S + 'px'; });
    const pc = K.el('c-big', Math.round(p0 * 100) + '%', { fontSize: (portrait ? 90 : 80) * S + 'px', color: ca }); pc.style.left = W / 2 - pc.offsetWidth / 2 + 'px'; pc.style.top = (top + bot) / 2 - pc.offsetHeight / 2 + 'px';
    tl.set(pc, { opacity: 0 }, 0); tl.call(() => { pc.textContent = Math.round(p1 * 100) + '%'; pc.style.left = W / 2 - pc.offsetWidth / 2 + 'px'; }, null, t0 + dur); tl.fromTo(pc, { opacity: 0, scale: 1.4 }, { opacity: 1, scale: 1, duration: .4 }, t0 + dur + .1);
    tl.to(ag.map((a) => a.g), { opacity: .35, duration: .3 }, t0 + dur);
""",
    dur=lambda d: round(.8 + max(3, min(12, int(d.get("steps") or 12))) * .45 + 2.2, 2),
    examples={"daily": {"title": "坚持日更的人，一年后还剩多少", "a": {"name": "还在更", "start": .9}, "b": "停更了", "end": "0.15", "steps": "12", "unit": "个月"}},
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
