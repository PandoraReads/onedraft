#!/usr/bin/env python3
"""第十批版式（12-04 晚）：6 个知识讲解图表。
方向取自 motion-prompt（github.com/showheyohtaki/motion-prompt，MIT，Shohei Ohtaki）的 diagram 词表：
维恩图、四象限矩阵、逻辑树、循环图、鱼骨图、雷达图。只借名字和用途，代码为 OneDraft 原创实现。
运行：python3 motion/tools/_gen_batch10.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")
NOTE = ("note", "底部一句（可空）", "")
TXT = """  .dg-lab { position: absolute; font-weight: 900; color: var(--ink); text-align: center; line-height: 1.2; display: flex; align-items: center; justify-content: center; }
  .dg-sub { position: absolute; font-weight: 700; color: var(--ink-soft); text-align: center; line-height: 1.3; }
  .dg-chip { position: absolute; font-weight: 900; color: var(--on-accent, var(--ink)); background: var(--accent-fill, var(--marker)); border-radius: .5em; padding: .12em .6em; white-space: nowrap; }
  .dg-note { position: absolute; text-align: center; font-weight: 800; color: var(--ink-soft); }"""
NOTE_JS = """
    if (K.V.note) { const nt = K.el('dg-note', K.V.note, { left: 0, width: W + 'px', top: H * (portrait ? .9 : .9) + 'px', fontSize: (portrait ? 44 : 38) * S + 'px' }); tl.fromTo(nt, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, END); }
"""
PAL = "const PAL = ['--pen-red', '--pen-blue', '--marker', '--ink', '--ink-soft'].map(C);"


def _n(d, k):
    v = d.get(k) or []
    return len(v) if isinstance(v, list) else 3


# ---------------------------------------------------------------- 1 维恩图
L["venn"] = dict(
    label="维恩图", ref="motion-prompt 217 维恩图",
    vars=V(("title", "标题", "好用的 AI 工作流 = 三件事的交集"),
           ("sets", "圈 JSON：2–3 个 [{label, items?: [\"…\"]}]", [
               {"label": "会提问", "items": ["说清目标"]}, {"label": "有素材", "items": ["笔记 / 资料"]}, {"label": "能复用", "items": ["存成 Skill"]}]),
           ("center", "交集里的字", "自动化"),
           NOTE, BG),
    css=TXT,
    js="""
    """ + PAL + """
    const sets = (K.parse(K.V.sets) || []).slice(0, 3), n = Math.max(2, sets.length);
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const top = T.bottom + 40 * S, bot = H * (K.V.note ? .86 : .94), cy0 = (top + bot) / 2;
    const r = Math.min((bot - top) * (n === 3 ? .34 : .42), W * (portrait ? .3 : .2));
    const d = r * (n === 3 ? .62 : .62);
    const cs = n === 3 ? [[-d * .87, -d * .3], [d * .87, -d * .3], [0, d * .85]] : [[-d, 0], [d, 0]];
    const cx0 = W / 2;
    sets.forEach((s, i) => {
      const [dx, dy] = cs[i], cx = cx0 + dx, cy = cy0 + dy, t = .9 + i * .55, col = PAL[i % PAL.length];
      const fill = K.path(K.roughEllipse(cx, cy, r, r, 3 * S), null, 0, col); fill.setAttribute('fill-opacity', .22);
      const ring = K.drawable(K.path(K.roughEllipse(cx, cy, r, r, 3 * S), col, K.SW * .9));
      tl.fromTo(fill, { opacity: 0, scale: .6, svgOrigin: `${cx} ${cy}`, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: .5, ease: 'back.out(1.6)' }, t);
      tl.to(ring, { strokeDashoffset: 0, duration: .6, ease: 'power1.inOut' }, t);
      const ox = dx === 0 ? 0 : Math.sign(dx), oy = n === 3 ? (dy > 0 ? 1 : -1) : 0;
      const lx = cx + ox * r * .42, ly = cy + (n === 3 ? oy * r * .45 : -r * .18), fs = (portrait ? 46 : 40) * S;
      const lab = K.el('dg-lab', s.label || '', { left: lx - r * .6 + 'px', width: r * 1.2 + 'px', top: ly - fs * .7 + 'px', height: fs * 1.4 + 'px', fontSize: fs + 'px' });
      tl.fromTo(lab, { opacity: 0, y: 12 * S }, { opacity: 1, y: 0, duration: .35 }, t + .3);
      if ((s.items || []).length) {
        const sub = K.el('dg-sub', s.items.join(' · '), { left: lx - r * .6 + 'px', width: r * 1.2 + 'px', top: ly + fs * .75 + 'px', fontSize: fs * .62 + 'px' });
        tl.fromTo(sub, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .45);
      }
    });
    const tc = .9 + n * .55 + .2;
    if (K.V.center) {
      const ccy = n === 3 ? cy0 + d * .05 : cy0, fs = (portrait ? 48 : 42) * S;
      const chip = K.el('dg-chip', K.V.center, { fontSize: fs + 'px' });
      chip.style.left = cx0 - chip.offsetWidth / 2 + 'px'; chip.style.top = ccy - chip.offsetHeight / 2 + 'px';
      tl.fromTo(chip, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(2.4)' }, tc);
    }
    const END = tc + .5;""" + NOTE_JS,
    dur=lambda d: round(.9 + min(3, _n(d, "sets")) * .55 + .7 + (.6 if d.get("note") else 0) + 2.2, 2),
    examples={"workflow": {"title": "好用的 AI 工作流 = 三件事的交集", "sets": [
        {"label": "会提问", "items": ["说清目标"]}, {"label": "有素材", "items": ["笔记 / 资料"]}, {"label": "能复用", "items": ["存成 Skill"]}],
        "center": "自动化", "note": "缺一个，就只能每次从头聊"}},
)

# ---------------------------------------------------------------- 2 四象限
L["quadrant"] = dict(
    label="四象限矩阵", ref="motion-prompt 218 四象限矩阵（2×2）",
    vars=V(("title", "标题", "这些 AI 工具，先学哪个"),
           ("x", "横轴 JSON：{low, high, name?}", {"low": "难上手", "high": "好上手", "name": "上手难度"}),
           ("y", "纵轴 JSON：{low, high, name?}", {"low": "用处小", "high": "用处大", "name": "价值"}),
           ("quads", "四个象限名 JSON：[右上, 左上, 左下, 右下]（可空）", ["马上学", "值得啃", "先放着", "随手用"]),
           ("items", "点 JSON：[{label, x: 0–1, y: 0–1, hl?: true}]", [
               {"label": "Claude", "x": .82, "y": .86, "hl": True}, {"label": "Cursor", "x": .38, "y": .78},
               {"label": "剪映", "x": .9, "y": .44}, {"label": "Notion AI", "x": .64, "y": .3}, {"label": "Midjourney", "x": .3, "y": .4}]),
           NOTE, BG),
    css=TXT + """
  .q-name { position: absolute; font-weight: 900; color: var(--ink); opacity: .16; white-space: nowrap; }
  .q-ax { position: absolute; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .q-dot { position: absolute; font-weight: 800; color: var(--ink); white-space: nowrap; }""",
    js="""
    const X = K.parse(K.V.x) || {}, Y = K.parse(K.V.y) || {}, Q = K.parse(K.V.quads) || [], items = K.parse(K.V.items) || [];
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const top = T.bottom + 60 * S, bot = H * (K.V.note ? .84 : .92);
    const side = Math.min(bot - top - 50 * S, W * (portrait ? .82 : .6)), x0 = (W - side) / 2, y0 = top, cx = x0 + side / 2, cy = y0 + side / 2;
    const ink = C('--ink'), soft = C('--ink-soft');
    const bx = K.path(K.shape(x0, y0, side, side, 4 * S), C('--card-stroke') || ink, K.SW * .5, C('--card'));
    tl.fromTo(bx, { opacity: 0 }, { opacity: 1, duration: .3 }, .7);
    const ax = K.drawable(K.path(`M ${x0} ${cy} L ${x0 + side} ${cy}`, ink, K.SW * .8)), ay = K.drawable(K.path(`M ${cx} ${y0 + side} L ${cx} ${y0}`, ink, K.SW * .8));
    tl.to([ax, ay], { strokeDashoffset: 0, duration: .5, ease: 'power1.inOut' }, .8);
    const afs = (portrait ? 30 : 26) * S;
    const lab = (t, st) => { const e = K.el('q-ax', t, Object.assign({ fontSize: afs + 'px' }, st)); tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .3 }, 1.1); return e; };
    if (X.low) lab('← ' + X.low, { left: x0 + 'px', top: y0 + side + 10 * S + 'px' });
    if (X.high) { const e = lab(X.high + ' →', { top: y0 + side + 10 * S + 'px' }); e.style.left = x0 + side - e.offsetWidth + 'px'; }
    if (X.name) { const e = lab(X.name, { top: y0 + side + 10 * S + 'px', fontWeight: 900 }); e.style.left = cx - e.offsetWidth / 2 + 'px'; }
    if (Y.high) lab('↑ ' + Y.high, { left: cx + 10 * S + 'px', top: y0 + 6 * S + 'px' });
    if (Y.low) { const e = lab('↓ ' + Y.low, { left: cx + 10 * S + 'px' }); e.style.top = y0 + side - e.offsetHeight - 6 * S + 'px'; }
    const qfs = side * .075, qpos = [[cx + side / 4, y0 + side / 4], [x0 + side / 4, y0 + side / 4], [x0 + side / 4, y0 + side * .75], [cx + side / 4, y0 + side * .75]];
    Q.slice(0, 4).forEach((q, i) => { const e = K.el('q-name', q, { fontSize: qfs + 'px' }); e.style.left = qpos[i][0] - e.offsetWidth / 2 + 'px'; e.style.top = qpos[i][1] - e.offsetHeight / 2 + 'px'; tl.fromTo(e, { opacity: 0 }, { opacity: .16, duration: .4 }, 1.2 + i * .1); });
    const dfs = (portrait ? 34 : 30) * S;
    items.forEach((it, i) => {
      const px = x0 + side * Math.max(.04, Math.min(.96, +it.x || 0)), py = y0 + side * (1 - Math.max(.04, Math.min(.96, +it.y || 0))), t = 1.7 + i * .35;
      const col = it.hl ? (C('--accent-fill') || C('--pen-red')) : C('--pen-blue');
      const dot = K.path(K.roughEllipse(px, py, 11 * S, 11 * S, 0), null, 0, col);
      tl.fromTo(dot, { scale: 0, svgOrigin: `${px} ${py}`, transformOrigin: '50% 50%' }, { scale: 1, duration: .3, ease: 'back.out(3)' }, t);
      const e = K.el('q-dot', it.label || '', { fontSize: dfs * (it.hl ? 1.15 : 1) + 'px', fontWeight: it.hl ? 900 : 800 });
      const right = px + e.offsetWidth + 24 * S < x0 + side;
      e.style.left = (right ? px + 18 * S : px - e.offsetWidth - 18 * S) + 'px'; e.style.top = py - e.offsetHeight / 2 + 'px';
      tl.fromTo(e, { opacity: 0, x: right ? -10 * S : 10 * S }, { opacity: 1, x: 0, duration: .3 }, t + .1);
      if (it.hl) { const ring = K.drawable(K.path(K.roughEllipse(px, py, 30 * S, 30 * S, 3 * S), col, K.SW * .8)); tl.to(ring, { strokeDashoffset: 0, duration: .5 }, t + .35); }
    });
    const END = 1.7 + items.length * .35 + .4;""" + NOTE_JS,
    dur=lambda d: round(1.7 + _n(d, "items") * .35 + .4 + (.6 if d.get("note") else 0) + 2.2, 2),
    examples={"tools": {"title": "这些 AI 工具，先学哪个",
        "x": {"low": "难上手", "high": "好上手"}, "y": {"low": "用处小", "high": "用处大"},
        "quads": ["马上学", "值得啃", "先放着", "随手用"],
        "items": [{"label": "Claude", "x": .82, "y": .86, "hl": True}, {"label": "Cursor", "x": .38, "y": .78},
                  {"label": "剪映", "x": .9, "y": .44}, {"label": "Notion AI", "x": .64, "y": .3}, {"label": "Midjourney", "x": .3, "y": .4}],
        "note": "右上角的，今天就能开始"}},
)

# ---------------------------------------------------------------- 3 逻辑树
L["logic-tree"] = dict(
    label="逻辑树", ref="motion-prompt 219 逻辑树",
    vars=V(("title", "标题（可空）", "视频没流量，问题出在哪"),
           ("root", "根节点", "没流量"),
           ("branches", "分支 JSON：[{label, children?: [\"…\"]}]，2–4 个", [
               {"label": "没人点", "children": ["封面不抓人", "标题太平"]},
               {"label": "点了就走", "children": ["开头没钩子", "节奏太慢"]},
               {"label": "看完不转", "children": ["没有价值点"]}]),
           ("hl", "要强调的叶子（可空，填文字）", "开头没钩子"),
           NOTE, BG),
    css=TXT + """
  .lt-n { position: absolute; font-weight: 900; color: var(--ink); display: flex; align-items: center; justify-content: center; text-align: center; line-height: 1.2; }
  .lt-n.leaf { font-weight: 800; }
  .lt-n.on { color: var(--on-accent, var(--ink)); }""",
    js="""
    """ + PAL + """
    const br = (K.parse(K.V.branches) || []).slice(0, 4), hl = (K.V.hl || '').trim();
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .2);
    const top = (K.V.title ? T.bottom : H * .06) + 50 * S, bot = H * (K.V.note ? .85 : .94);
    const leaves = br.reduce((a, b) => a + Math.max(1, (b.children || []).length), 0);
    const ink = C('--ink'), stroke = C('--card-stroke') || ink;
    const node = (txt, x, y, w, h, t, opts) => {
      opts = opts || {};
      const bg = K.path(K.shape(x, y, w, h, 10 * S), opts.stroke || stroke, K.SW * .6, opts.fill || C('--card'));
      const e = K.el('lt-n' + (opts.leaf ? ' leaf' : '') + (opts.on ? ' on' : ''), txt, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px', fontSize: opts.fs + 'px' });
      tl.fromTo([bg, e], { opacity: 0, scale: .7, svgOrigin: `${x + w / 2} ${y + h / 2}`, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: .32, ease: 'back.out(2)' }, t);
    };
    const link = (x0, y0, x1, y1, t, col, vert) => {
      const m = vert ? (y0 + y1) / 2 : (x0 + x1) / 2;
      const p = K.drawable(K.path(vert ? `M ${x0} ${y0} L ${x0} ${m} L ${x1} ${m} L ${x1} ${y1}` : `M ${x0} ${y0} L ${m} ${y0} L ${m} ${y1} L ${x1} ${y1}`, col, K.SW * .6));
      tl.to(p, { strokeDashoffset: 0, duration: .35, ease: 'power1.inOut' }, t);
    };
    let t = .9;
    if (!portrait) {   // 横版：从左往右
      const cw = W * .2, gx = (W * .9 - 3 * cw) / 2, x0 = W * .05, lh = (bot - top) / leaves, nh = Math.min(lh * .72, 90 * S);
      const ry = (top + bot) / 2 - nh / 2;
      node(K.V.root || '', x0, ry, cw, nh, t, { fs: Math.min(nh * .42, 46 * S), fill: C('--accent-fill') || C('--marker'), on: true }); t += .35;
      let k = 0;
      br.forEach((b, i) => {
        const ch = b.children || [], m = Math.max(1, ch.length), by = top + (k + m / 2) * lh - nh / 2, bx = x0 + cw + gx, col = PAL[i % PAL.length];
        link(x0 + cw, ry + nh / 2, bx, by + nh / 2, t, col); node(b.label || '', bx, by, cw, nh, t + .25, { fs: Math.min(nh * .38, 40 * S), stroke: col });
        ch.forEach((c, j) => {
          const ly = top + (k + j + .5) * lh - nh / 2, lx = bx + cw + gx, on = hl && c === hl;
          link(bx + cw, by + nh / 2, lx, ly + nh / 2, t + .5 + j * .15, col); node(c, lx, ly, cw * 1.05, nh, t + .7 + j * .15, { fs: Math.min(nh * .34, 34 * S), leaf: true, stroke: col, on, fill: on ? (C('--accent-fill') || C('--marker')) : null });
        });
        k += m; t += .7 + ch.length * .15;
      });
    } else {           // 竖版：从上往下
      const rows = 3, rh = (bot - top) / rows, nh = Math.min(rh * .42, 110 * S), rw = W * .5;
      node(K.V.root || '', (W - rw) / 2, top, rw, nh, t, { fs: Math.min(nh * .42, 52 * S), fill: C('--accent-fill') || C('--marker'), on: true }); t += .35;
      const nb = Math.max(1, br.length), bw = W * .9 / nb - 16 * S;
      br.forEach((b, i) => {
        const bx = W * .05 + i * (W * .9 / nb) + 8 * S, by = top + rh, col = PAL[i % PAL.length];
        link(W / 2, top + nh, bx + bw / 2, by, t, col, true); node(b.label || '', bx, by, bw, nh, t + .25, { fs: Math.min(nh * .36, bw / Math.max(3, [...(b.label || '')].length + 1)), stroke: col });
        const ch = b.children || [];
        ch.forEach((c, j) => {
          const ly = top + 2 * rh + j * (nh * .9 + 14 * S), on = hl && c === hl, lh2 = nh * .9;
          if (j === 0) link(bx + bw / 2, by + nh, bx + bw / 2, ly, t + .5, col, true);
          node(c, bx, ly, bw, lh2, t + .7 + j * .15, { fs: Math.min(lh2 * .32, bw / Math.max(3, [...c].length + 1)), leaf: true, stroke: col, on, fill: on ? (C('--accent-fill') || C('--marker')) : null });
        });
        t += .7 + ch.length * .15;
      });
    }
    const END = t + .2;""" + NOTE_JS,
    dur=lambda d: round(1.25 + sum(.7 + len((b or {}).get("children") or []) * .15 for b in (d.get("branches") or [])[:4]) + .2 + (.6 if d.get("note") else 0) + 2.2, 2),
    examples={"traffic": {"title": "视频没流量，问题出在哪", "root": "没流量", "branches": [
        {"label": "没人点", "children": ["封面不抓人", "标题太平"]},
        {"label": "点了就走", "children": ["开头没钩子", "节奏太慢"]},
        {"label": "看完不转", "children": ["没有价值点"]}], "hl": "开头没钩子", "note": "先查最上游的那一环"}},
)

# ---------------------------------------------------------------- 4 循环图
L["cycle"] = dict(
    label="循环图", ref="motion-prompt 223 循环图",
    vars=V(("title", "标题", "我的内容飞轮"),
           ("steps", "环节 JSON：[\"…\"] 3–6 个，顺时针", ["选题", "写稿", "录制", "剪辑发布", "看数据复盘"]),
           ("center", "中间的字（可空）", "每周转一圈"),
           ("loops", "高亮转几圈（1–2）", "1"),
           NOTE, BG),
    css=TXT + """
  .cy-s { position: absolute; font-weight: 900; color: var(--ink); text-align: center; line-height: 1.2; display: flex; align-items: center; justify-content: center; }
  .cy-c { position: absolute; font-weight: 900; color: var(--ink-soft); text-align: center; display: flex; align-items: center; justify-content: center; line-height: 1.25; }""",
    js="""
    const st = (K.parse(K.V.steps) || []).slice(0, 6), n = Math.max(3, st.length), loops = Math.max(1, Math.min(2, parseInt(K.V.loops) || 1));
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const top = T.bottom + 40 * S, bot = H * (K.V.note ? .86 : .94), cx = W / 2, cy = (top + bot) / 2;
    const R = Math.min((bot - top) / 2 - 70 * S, W * (portrait ? .32 : .2)), nr = Math.min(R * .42, 95 * S);
    const acc = C('--accent-fill') || C('--marker'), ink = C('--ink');
    const ang = (i) => -Math.PI / 2 + i * 2 * Math.PI / n, P = (i, r) => [cx + Math.cos(ang(i)) * r, cy + Math.sin(ang(i)) * r];
    const faces = [], labs = [];
    for (let i = 0; i < n; i++) {
      const [x, y] = P(i, R), t = .9 + i * .3;
      // 弧形箭头：从本节点外缘到下一节点
      const a0 = ang(i) + (nr / R) * 1.05, a1 = ang(i + 1) - (nr / R) * 1.15;
      const ax0 = cx + Math.cos(a0) * R, ay0 = cy + Math.sin(a0) * R, ax1 = cx + Math.cos(a1) * R, ay1 = cy + Math.sin(a1) * R;
      const arc = K.drawable(K.path(`M ${ax0} ${ay0} A ${R} ${R} 0 0 1 ${ax1} ${ay1}`, C('--ink-soft'), K.SW * .7));
      const hd = 14 * S, ta = a1 + Math.PI / 2, head = K.path(`M ${ax1 - Math.cos(ta - .5) * hd} ${ay1 - Math.sin(ta - .5) * hd} L ${ax1} ${ay1} L ${ax1 - Math.cos(ta + .5) * hd} ${ay1 - Math.sin(ta + .5) * hd}`, C('--ink-soft'), K.SW * .7);
      tl.to(arc, { strokeDashoffset: 0, duration: .35 }, t + .2); tl.fromTo(head, { opacity: 0 }, { opacity: 1, duration: .1 }, t + .5);
      const face = K.path(K.roughEllipse(x, y, nr, nr, 2 * S), C('--card-stroke') || ink, K.SW * .7, C('--card'));
      const fs = Math.min(nr * .42, nr * 1.7 / Math.max(2, [...(st[i] || '')].length) * 1.05);
      const lab = K.el('cy-s', st[i] || '', { left: x - nr + 'px', top: y - nr + 'px', width: 2 * nr + 'px', height: 2 * nr + 'px', fontSize: fs + 'px', padding: '0 ' + nr * .18 + 'px' });
      tl.fromTo([face, lab], { scale: 0, opacity: 0, svgOrigin: `${x} ${y}`, transformOrigin: '50% 50%' }, { scale: 1, opacity: 1, duration: .35, ease: 'back.out(2)' }, t);
      faces.push(face); labs.push(lab);
    }
    if (K.V.center) { const c = K.el('cy-c', K.V.center, { left: cx - R * .55 + 'px', top: cy - R * .3 + 'px', width: R * 1.1 + 'px', height: R * .6 + 'px', fontSize: Math.min(R * .2, 46 * S) + 'px' }); tl.fromTo(c, { opacity: 0, scale: .8 }, { opacity: 1, scale: 1, duration: .4 }, .9 + n * .3); }
    // 高亮依次走过每个环节
    let t = 1.2 + n * .3;
    for (let l = 0; l < loops; l++) for (let i = 0; i < n; i++, t += .32) {
      tl.to(faces[i], { attr: { fill: acc }, duration: .12 }, t); tl.to(labs[i], { color: C('--on-accent') || ink, duration: .12 }, t);
      tl.to(faces[i], { attr: { fill: C('--card') }, duration: .2 }, t + .3); tl.to(labs[i], { color: ink, duration: .2 }, t + .3);
    }
    const END = t;""" + NOTE_JS,
    dur=lambda d: round(1.2 + min(6, _n(d, "steps")) * .3 * (1 + max(1, min(2, int(d.get("loops") or 1)))) + (.6 if d.get("note") else 0) + 2.0, 2),
    examples={"flywheel": {"title": "我的内容飞轮", "steps": ["选题", "写稿", "录制", "剪辑发布", "看数据复盘"], "center": "每周转一圈", "loops": "1",
                           "note": "复盘出来的结论，就是下一轮的选题"}},
)

# ---------------------------------------------------------------- 5 鱼骨图
L["fishbone"] = dict(
    label="鱼骨图", ref="motion-prompt 224 鱼骨图",
    vars=V(("title", "标题（可空）", "AI 写的稿子为什么不像人话"),
           ("problem", "鱼头：问题", "不像人话"),
           ("causes", "鱼刺 JSON：[{label, items?: [\"…\"]}]，2–6 根", [
               {"label": "提示词", "items": ["没给例子"]}, {"label": "素材", "items": ["只给了主题"]},
               {"label": "语气", "items": ["没说给谁看"]}, {"label": "流程", "items": ["一次生成不改"]}]),
           NOTE, BG),
    css=TXT + """
  .fb-h { position: absolute; font-weight: 900; color: var(--on-accent, var(--ink)); display: flex; align-items: center; justify-content: center; text-align: center; line-height: 1.2; }
  .fb-c { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; }
  .fb-i { position: absolute; font-weight: 700; color: var(--ink-soft); white-space: nowrap; }""",
    js="""
    """ + PAL + """
    const cs = (K.parse(K.V.causes) || []).slice(0, 6), n = cs.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .2);
    const top = (K.V.title ? T.bottom : H * .06) + 40 * S, bot = H * (K.V.note ? .85 : .94);
    const ink = C('--ink'), acc = C('--accent-fill') || C('--pen-red');
    let t = .9;
    if (!portrait) {
      const sy = (top + bot) / 2, sx0 = W * .06, hw = W * .2, hh = Math.min(140 * S, (bot - top) * .3), sx1 = W * .94 - hw;
      const sp = K.drawable(K.path(`M ${sx0} ${sy} L ${sx1} ${sy}`, ink, K.SW * 1.3)); tl.to(sp, { strokeDashoffset: 0, duration: .5 }, t);
      const head = K.path(`M ${sx1} ${sy - hh / 2} L ${sx1 + hw * .78} ${sy - hh / 2} Q ${sx1 + hw} ${sy} ${sx1 + hw * .78} ${sy + hh / 2} L ${sx1} ${sy + hh / 2} Z`, ink, K.SW * .6, acc);
      const hl = K.el('fb-h', K.V.problem || '', { left: sx1 + 'px', top: sy - hh / 2 + 'px', width: hw * .85 + 'px', height: hh + 'px', fontSize: Math.min(hh * .32, hw * .85 / Math.max(3, [...(K.V.problem || '')].length + 1)) + 'px' });
      tl.fromTo([head, hl], { opacity: 0, x: 30 * S }, { opacity: 1, x: 0, duration: .4, ease: 'back.out(1.6)' }, t + .3); t += .7;
      const cols = Math.ceil(n / 2), gap = (sx1 - sx0) / (cols + .3), bl = (bot - top) / 2 - 40 * S, fs = (cols > 2 ? 34 : 38) * S;
      cs.forEach((c, i) => {
        const up = i % 2 === 0, k = Math.floor(i / 2), jx = sx0 + gap * (k + 1), ex = jx - bl * .45, ey = up ? sy - bl : sy + bl, col = PAL[i % PAL.length];
        const b = K.drawable(K.path(`M ${ex} ${ey} L ${jx} ${sy}`, col, K.SW * .9)); tl.to(b, { strokeDashoffset: 0, duration: .35 }, t);
        const lab = K.el('fb-c', c.label || '', { fontSize: fs + 'px', color: col }); lab.style.left = ex - lab.offsetWidth / 2 + 'px'; lab.style.top = (up ? ey - lab.offsetHeight - 6 * S : ey + 6 * S) + 'px';
        tl.fromTo(lab, { opacity: 0, y: up ? 10 * S : -10 * S }, { opacity: 1, y: 0, duration: .3 }, t + .2);
        (c.items || []).slice(0, 3).forEach((it, j) => {
          const f = (j + 1) / ((c.items.length || 1) + 1), px = ex + (jx - ex) * f, py = ey + (sy - ey) * f;
          const tk = K.path(`M ${px} ${py} L ${px - 40 * S} ${py}`, col, K.SW * .5); const e = K.el('fb-i', it, { fontSize: fs * .7 + 'px' });
          e.style.left = px - 48 * S - e.offsetWidth + 'px'; e.style.top = py - e.offsetHeight / 2 + 'px';
          tl.fromTo([tk, e], { opacity: 0 }, { opacity: 1, duration: .25 }, t + .4 + j * .12);
        });
        t += .55;
      });
    } else {
      const sx = W / 2, sy0 = top, hh = Math.min(150 * S, (bot - top) * .14), hw = W * .56, sy1 = bot - hh;
      const sp = K.drawable(K.path(`M ${sx} ${sy0} L ${sx} ${sy1}`, ink, K.SW * 1.3)); tl.to(sp, { strokeDashoffset: 0, duration: .5 }, t);
      const head = K.path(`M ${sx - hw / 2} ${sy1} L ${sx + hw / 2} ${sy1} L ${sx + hw / 2} ${sy1 + hh * .7} Q ${sx} ${sy1 + hh * 1.15} ${sx - hw / 2} ${sy1 + hh * .7} Z`, ink, K.SW * .6, acc);
      const hl = K.el('fb-h', K.V.problem || '', { left: sx - hw / 2 + 'px', top: sy1 + 'px', width: hw + 'px', height: hh * .85 + 'px', fontSize: Math.min(hh * .36, 56 * S) + 'px' });
      tl.fromTo([head, hl], { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .4, ease: 'back.out(1.6)' }, t + .3); t += .7;
      const rows = Math.ceil(n / 2), gap = (sy1 - sy0) / (rows + .2), bl = W * .36, fs = 40 * S;
      cs.forEach((c, i) => {
        const lf = i % 2 === 0, k = Math.floor(i / 2), jy = sy0 + gap * (k + 1), ex = lf ? sx - bl : sx + bl, ey = jy - gap * .45, col = PAL[i % PAL.length];
        const b = K.drawable(K.path(`M ${ex} ${ey} L ${sx} ${jy}`, col, K.SW * .9)); tl.to(b, { strokeDashoffset: 0, duration: .35 }, t);
        const lab = K.el('fb-c', c.label || '', { fontSize: fs + 'px', color: col }); lab.style.left = (lf ? ex : ex - lab.offsetWidth) + 'px'; lab.style.top = ey - lab.offsetHeight - 8 * S + 'px';
        tl.fromTo(lab, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .2);
        (c.items || []).slice(0, 2).forEach((it, j) => {
          const e = K.el('fb-i', '· ' + it, { fontSize: fs * .72 + 'px' }); e.style.left = (lf ? ex : ex - e.offsetWidth) + 'px'; e.style.top = ey + 10 * S + j * fs * .95 + 'px';
          tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .25 }, t + .4 + j * .12);
        });
        t += .55;
      });
    }
    const END = t + .2;""" + NOTE_JS,
    dur=lambda d: round(1.6 + min(6, _n(d, "causes")) * .55 + .3 + (.6 if d.get("note") else 0) + 2.2, 2),
    examples={"ai-tone": {"title": "AI 写的稿子为什么不像人话", "problem": "不像人话", "causes": [
        {"label": "提示词", "items": ["没给例子"]}, {"label": "素材", "items": ["只给了主题"]},
        {"label": "语气", "items": ["没说给谁看"]}, {"label": "流程", "items": ["一次生成不改"]}], "note": "四根刺，挨个拔"}},
)

# ---------------------------------------------------------------- 6 雷达图
L["radar"] = dict(
    label="雷达图", ref="motion-prompt 228 雷达图",
    vars=V(("title", "标题", "Claude vs GPT：写作能力对比"),
           ("axes", "维度 JSON：[{label, a: 0–10, b?: 0–10}]，3–8 个", [
               {"label": "长文逻辑", "a": 9, "b": 7}, {"label": "中文语感", "a": 8, "b": 7}, {"label": "听指令", "a": 9, "b": 8},
               {"label": "联网搜索", "a": 6, "b": 9}, {"label": "出图", "a": 3, "b": 9}, {"label": "上下文", "a": 9, "b": 7}]),
           ("names", "两组名字 JSON：{a, b}（只有一组就只填 a）", {"a": "Claude", "b": "GPT"}),
           NOTE, BG),
    css=TXT + """
  .rd-l { position: absolute; font-weight: 800; color: var(--ink); white-space: nowrap; }
  .rd-k { position: absolute; font-weight: 900; white-space: nowrap; display: flex; align-items: center; gap: .4em; }
  .rd-k i { display: inline-block; width: .8em; height: .8em; border-radius: .2em; }""",
    js="""
    const ax = (K.parse(K.V.axes) || []).slice(0, 8), n = Math.max(3, ax.length), nm = K.parse(K.V.names) || {};
    const hasB = ax.some((a) => a.b != null);
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const top = T.bottom + (portrait ? 110 : 50) * S, bot = H * (K.V.note ? .85 : .93);
    const cx = portrait ? W / 2 : W * .44, cy = (top + bot) / 2, R = Math.min((bot - top) / 2 - 50 * S, W * (portrait ? .32 : .24));
    const P = (i, r) => [cx + Math.cos(-Math.PI / 2 + i * 2 * Math.PI / n) * r, cy + Math.sin(-Math.PI / 2 + i * 2 * Math.PI / n) * r];
    const soft = C('--ink-soft'), ca = C('--accent-fill') || C('--pen-red'), cb = C('--pen-blue');
    [.25, .5, .75, 1].forEach((f, k) => {
      const d = [...Array(n).keys()].map((i) => P(i, R * f)).map(([x, y], i) => (i ? 'L' : 'M') + ` ${x} ${y}`).join(' ') + ' Z';
      const g = K.path(d, soft, K.SW * (k === 3 ? .6 : .35)); g.setAttribute('opacity', k === 3 ? .8 : .45);
      tl.fromTo(g, { opacity: 0 }, { opacity: k === 3 ? .8 : .45, duration: .3 }, .7 + k * .05);
    });
    const fs = (portrait ? 34 : 30) * S;
    for (let i = 0; i < n; i++) {
      const [x, y] = P(i, R), sp = K.path(`M ${cx} ${cy} L ${x} ${y}`, soft, K.SW * .35); sp.setAttribute('opacity', .45);
      const [lx, ly] = P(i, R + 26 * S), e = K.el('rd-l', ax[i] ? ax[i].label : '', { fontSize: fs + 'px' });
      const c = Math.cos(-Math.PI / 2 + i * 2 * Math.PI / n);
      e.style.left = (Math.abs(c) < .2 ? lx - e.offsetWidth / 2 : c > 0 ? lx : lx - e.offsetWidth) + 'px'; e.style.top = ly - e.offsetHeight / 2 + 'px';
      tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .3 }, .9 + i * .05);
    }
    const poly = (key, col, t) => {
      const o = { k: 0 }, p = K.path('', col, K.SW * .9, col); p.setAttribute('fill-opacity', .22);
      const draw = () => p.setAttribute('d', ax.map((a, i) => P(i, R * Math.max(0, Math.min(10, +a[key] || 0)) / 10 * o.k)).map(([x, y], i) => (i ? 'L' : 'M') + ` ${x} ${y}`).join(' ') + ' Z');
      draw(); tl.to(o, { k: 1, duration: .8, ease: 'back.out(1.3)', onUpdate: draw }, t);
    };
    poly('a', ca, 1.4); if (hasB) poly('b', cb, 2.1);
    const keys = [[nm.a || 'A', ca]].concat(hasB ? [[nm.b || 'B', cb]] : []);
    keys.forEach(([name, col], k) => {
      const e = K.el('rd-k', null, { fontSize: fs * 1.15 + 'px', color: col }); e.innerHTML = `<i style="background:${col}"></i>`; e.appendChild(document.createTextNode(name));
      if (portrait) { e.style.left = W / 2 + (k ? 20 * S : -e.offsetWidth - 20 * S) * (hasB ? 1 : 0) - (hasB ? 0 : e.offsetWidth / 2) + 'px'; e.style.top = T.bottom + 30 * S + 'px'; }
      else { e.style.left = W * .78 + 'px'; e.style.top = cy - 40 * S + k * fs * 1.8 + 'px'; }
      tl.fromTo(e, { opacity: 0, x: 15 * S }, { opacity: 1, x: 0, duration: .3 }, 1.4 + k * .7);
    });
    const END = hasB ? 3.0 : 2.3;""" + NOTE_JS,
    dur=lambda d: round((3.0 if any((a or {}).get("b") is not None for a in (d.get("axes") or [])) else 2.3) + (.6 if d.get("note") else 0) + 2.4, 2),
    examples={"writing": {"title": "Claude vs GPT：写作能力对比", "axes": [
        {"label": "长文逻辑", "a": 9, "b": 7}, {"label": "中文语感", "a": 8, "b": 7}, {"label": "听指令", "a": 9, "b": 8},
        {"label": "联网搜索", "a": 6, "b": 9}, {"label": "出图", "a": 3, "b": 9}, {"label": "上下文", "a": 9, "b": 7}],
        "names": {"a": "Claude", "b": "GPT"}, "note": "写长文选左边，要搜要画选右边"}},
)


def main():
    for name, d in L.items():
        p = T / name; (p / "examples").mkdir(parents=True, exist_ok=True)
        html = HEAD.replace("__VARS__", d["vars"]).replace("__CSS__", d["css"]).replace("__JS__", d["js"])
        (p / "template.html").write_text(html, encoding="utf-8")
        for ex, data in d["examples"].items():
            (p / "examples" / f"{ex}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print("写好", len(L), "个版式：", "、".join(f"{k}（{v['label']}）" for k, v in L.items()))


if __name__ == "__main__":
    main()
