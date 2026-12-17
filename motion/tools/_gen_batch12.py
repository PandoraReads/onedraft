#!/usr/bin/env python3
"""第十二批版式（12-04 晚）：画出来 / 演示类 10 个。
方向来自 Lemo-Opuscar 里「本质是动效」的风格（style.json 的名字和一句话简介，MIT 数据），动画全部由 OneDraft 原创实现。
运行：python3 motion/tools/_gen_batch12.py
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


TXT = """  .b-lab { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; }
  .b-sub { position: absolute; font-weight: 700; color: var(--ink-soft); white-space: nowrap; }
  .b-box { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: var(--ink); line-height: 1.2; }
  .b-box small { font-weight: 700; color: var(--ink-soft); font-size: .62em; margin-top: .2em; }
  .b-note { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--ink-soft); }"""
NOTE = ("note", "底部一句（可空）", "")
NOTE_JS = """
    if (K.V.note) { const nt = K.el('b-note', K.V.note, { top: H * .91 + 'px', fontSize: (portrait ? 42 : 36) * S + 'px' }); tl.fromTo(nt, { opacity: 0, y: 16 * S }, { opacity: 1, y: 0, duration: .4 }, END); }
"""

# ---------------------------------------------------------------- 1 笔式绘图仪
L["pen-plotter"] = dict(
    label="绘图仪画曲线", ref="Lemo 笔式绘图仪：笔头一笔笔画出数据曲线，最后写下数值",
    vars=V(("title", "标题", "我的粉丝是怎么涨起来的"),
           ("series", "曲线 JSON：[{label, values: [数字…]}] 1–3 条", [
               {"label": "粉丝", "values": [120, 180, 260, 240, 520, 900, 1400, 2600, 4100]},
               {"label": "发布数", "values": [2, 3, 3, 4, 6, 8, 8, 10, 12]}]),
           ("xlabels", "横轴刻度 JSON：[\"…\"]（可空）", ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月"]),
           ("final", "笔最后写下的字", "4,100"),
           NOTE, BG),
    css=TXT + """
  .pp-f { position: absolute; font-weight: 900; color: var(--pen-red); white-space: nowrap; font-variant-numeric: tabular-nums; }""",
    js="""
    const sr = (K.parse(K.V.series) || []).slice(0, 3), xl = K.parse(K.V.xlabels) || [];
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .1);
    const x0 = W * (portrait ? .1 : .1), x1 = W * (portrait ? .9 : .86), y0 = T.bottom + 70 * S, y1 = H * (K.V.note ? .8 : .86);
    const pens = [C('--pen-red'), C('--pen-blue'), C('--ink')];
    // 坐标纸
    for (let k = 0; k <= 4; k++) { const y = y0 + (y1 - y0) * k / 4, g = K.path(`M ${x0} ${y} L ${x1} ${y}`, C('--ink-soft'), K.SW * .25); g.setAttribute('opacity', .35); }
    const ax = K.drawable(K.path(`M ${x0} ${y0} L ${x0} ${y1} L ${x1} ${y1}`, C('--ink'), K.SW * .6)); tl.to(ax, { strokeDashoffset: 0, duration: .5 }, .5);
    const n = Math.max(...sr.map((s) => (s.values || []).length), 2), fs = (portrait ? 26 : 24) * S;
    xl.slice(0, n).forEach((l, i) => { const e = K.el('b-sub', l, { fontSize: fs + 'px' }); e.style.left = x0 + (x1 - x0) * i / (n - 1) - e.offsetWidth / 2 + 'px'; e.style.top = y1 + 10 * S + 'px'; tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .2 }, .7 + i * .03); });
    // 笔头：十字 + 圆
    const head = SV('g'); document.getElementById('ink').appendChild(head);
    [K.path(`M -18 0 L 18 0 M 0 -18 L 0 18`, C('--ink'), 2 * S), K.path(K.roughEllipse(0, 0, 9 * S, 9 * S, 0), C('--ink'), 2 * S)].forEach((p) => head.appendChild(p));
    let t = .9, last = [x0, y1];
    sr.forEach((s, k) => {
      const v = s.values || [], mx = Math.max(...v) || 1, col = pens[k % 3];
      const pts = v.map((y, i) => [x0 + (x1 - x0) * i / (v.length - 1), y1 - (y1 - y0) * (y / mx) * .92]);
      const p = K.drawable(K.path('M ' + pts.map((q) => q.join(' ')).join(' L '), col, K.SW * 1.1)), len = p.getTotalLength(), d = 1.2 + v.length * .18;
      const o = { f: 0 };
      tl.to(head, { x: pts[0][0], y: pts[0][1], duration: .3 }, t);
      tl.to(o, { f: 1, duration: d, ease: 'none', onUpdate: () => { const q = p.getPointAtLength(len * o.f); head.setAttribute('transform', `translate(${q.x},${q.y})`); p.style.strokeDashoffset = len * (1 - o.f) + 5; } }, t + .3);
      const lb = K.el('b-lab', s.label || '', { fontSize: fs * 1.25 + 'px', color: col }); lb.style.left = pts[0][0] + 14 * S + 'px'; lb.style.top = pts[0][1] - lb.offsetHeight - 8 * S + 'px';
      tl.fromTo(lb, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .3 + d);
      t += .3 + d + .3; last = pts[pts.length - 1];
    });
    tl.set(head, { attr: { transform: `translate(${x0},${y1})` } }, 0);
    if (K.V.final) { const f = K.el('pp-f', K.V.final, { fontSize: (portrait ? 90 : 80) * S + 'px' }); f.style.left = Math.min(W - f.offsetWidth - 20 * S, last[0] - f.offsetWidth * .9) + 'px'; f.style.top = Math.max(T.bottom, last[1] - f.offsetHeight * 1.6) + 'px';
      tl.fromTo(f, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: .8, ease: 'none' }, t); tl.to(head, { opacity: 0, duration: .3 }, t + .8); }
    const END = t + .9;""" + NOTE_JS,
    dur=lambda d: round(.9 + sum(.3 + 1.2 + len(s.get("values") or []) * .18 + .3 for s in _l(d, "series")[:3]) + .9 + (.5 if d.get("note") else 0) + 2.0, 2),
    examples={"fans": {"title": "我的粉丝是怎么涨起来的", "series": [
        {"label": "粉丝", "values": [120, 180, 260, 240, 520, 900, 1400, 2600, 4100]},
        {"label": "发布数", "values": [2, 3, 3, 4, 6, 8, 8, 10, 12]}],
        "xlabels": ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月"], "final": "4,100", "note": "坚持到第 5 个月，曲线才开始翘"}},
)

# ---------------------------------------------------------------- 2 一笔画
L["one-line"] = dict(
    label="一笔画", ref="Lemo 一笔画：一根不离纸的线串起所有节点",
    vars=V(("title", "标题（可空）", "从小白到做出第一个 Bot"),
           ("steps", "节点 JSON：[\"…\"] 3–7 个，按顺序", ["第一次和 AI 聊天", "学会写提示词", "让它写代码", "存成 Skill", "做出自己的 Bot"]),
           ("final", "线尾写下的一句（可空）", "接下来，轮到你"),
           BG),
    css=TXT + """
  .ol-s { position: absolute; font-weight: 800; color: var(--ink); text-align: center; line-height: 1.25; }
  .ol-f { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--pen-red); }""",
    js="""
    const st = K.parse(K.V.steps) || [], n = Math.max(2, st.length);
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 60 * S, bot = H * (K.V.final ? .78 : .9);
    // 节点位置：横版左右蛇形，竖版上下蛇形
    const pts = st.map((_, i) => portrait ? [W * (i % 2 ? .7 : .3), top + (bot - top) * i / (n - 1)] : [W * .08 + W * .84 * i / (n - 1), (top + bot) / 2 + (i % 2 ? 1 : -1) * (bot - top) * .22]);
    // 一根线：每个节点打一个小圈，节点之间是弧线
    let d = `M ${pts[0][0] - (portrait ? 0 : 60 * S)} ${pts[0][1] - (portrait ? 60 * S : 0)}`;
    const lr = 26 * S;
    pts.forEach(([x, y], i) => {
      d += ` L ${x} ${y - lr} A ${lr} ${lr} 0 1 1 ${x - .1} ${y - lr}`;
      if (i < n - 1) { const [nx, ny] = pts[i + 1], cx = (x + nx) / 2 + (portrait ? 0 : 0), cy = (y + ny) / 2 + (portrait ? 0 : (i % 2 ? -1 : 1) * 60 * S); d += ` Q ${portrait ? (x + nx) / 2 + (i % 2 ? -1 : 1) * W * .2 : cx} ${portrait ? cy : cy} ${nx} ${ny - lr}`; }
    });
    const p = K.drawable(K.path(d, C('--ink'), K.SW * 1.1)), len = p.getTotalLength();
    const dot = K.path(K.roughEllipse(0, 0, 8 * S, 8 * S, 0), null, 0, C('--pen-red'));
    const total = 1.1 * n + .6, o = { f: 0 };
    tl.to(o, { f: 1, duration: total, ease: 'none', onUpdate: () => { const q = p.getPointAtLength(len * o.f); dot.setAttribute('transform', `translate(${q.x},${q.y})`); p.style.strokeDashoffset = len * (1 - o.f) + 5; } }, .5);
    const fs = (portrait ? 40 : 34) * S, sw = portrait ? W * .5 : W * .84 / n * 1.05;
    pts.forEach(([x, y], i) => {
      const e = K.el('ol-s', st[i], { width: sw + 'px', fontSize: fs + 'px' });
      const below = portrait ? false : i % 2 === 1;
      e.style.left = (portrait ? (i % 2 ? x - sw - lr * 2 : x + lr * 2) : x - sw / 2) + 'px';
      e.style.top = (portrait ? y - lr - e.offsetHeight / 2 : below ? y + lr + 16 * S : y - lr * 2 - e.offsetHeight - 10 * S) + 'px';
      if (portrait) e.style.textAlign = i % 2 ? 'right' : 'left';
      tl.fromTo(e, { opacity: 0, y: 10 * S }, { opacity: 1, y: 0, duration: .35 }, .5 + total * (i + .5) / n);
    });
    if (K.V.final) { const f = K.el('ol-f', K.V.final, { top: H * .84 + 'px', fontSize: (portrait ? 56 : 50) * S + 'px' }); tl.fromTo(f, { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .4 }, .5 + total); }
""",
    dur=lambda d: round(.5 + 1.1 * max(2, len(_l(d, "steps"))) + .6 + 2.2, 2),
    examples={"path": {"title": "从小白到做出第一个 Bot", "steps": ["第一次和 AI 聊天", "学会写提示词", "让它写代码", "存成 Skill", "做出自己的 Bot"], "final": "接下来，轮到你"}},
)

# ---------------------------------------------------------------- 3 桌面卡片穿梭
L["desktop-flythrough"] = dict(
    label="应用间穿梭", ref="Lemo 桌面卡片穿梭：一个东西在几个应用卡片间跳着走，镜头一路跟",
    vars=V(("title", "标题（可空）", "一条笔记，自己走完全程"),
           ("apps", "应用卡片 JSON：[{name, icon, note?}] 3–6 个，按经过顺序", [
               {"name": "微信", "icon": "💬", "note": "收到一段话"}, {"name": "Obsidian", "icon": "📝", "note": "存成笔记"},
               {"name": "Claude", "icon": "✳️", "note": "改写成文案"}, {"name": "剪映", "icon": "🎬", "note": "变成视频"}]),
           ("item", "被传来传去的东西", "📄 灵感"),
           BG),
    css=TXT + """
  .df-plane { position: absolute; left: 0; top: 0; transform-origin: 0 0; }
  .df-c { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .2em; font-weight: 900; color: var(--ink); background: var(--card); border: 3px solid var(--card-stroke, var(--ink)); border-radius: .5em; box-shadow: .25em .25em 0 rgba(0,0,0,.12); }
  .df-c i { font-style: normal; font-size: 1.8em; line-height: 1; }
  .df-c small { font-weight: 700; color: var(--ink-soft); font-size: .55em; }
  .df-it { position: absolute; font-weight: 900; color: var(--on-accent, var(--ink)); background: var(--accent-fill, var(--marker)); border-radius: .5em; padding: .2em .6em; white-space: nowrap; box-shadow: 0 .2em .5em rgba(0,0,0,.18); }""",
    js="""
    const ap = (K.parse(K.V.apps) || []).slice(0, 6), n = ap.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const plane = K.el('df-plane');
    // 大桌面：卡片错落摆放（比画面大，靠镜头移动去看）
    const cw = (portrait ? 360 : 300) * S, chh = cw * .8, fs = cw * .13;
    const spots = ap.map((_, i) => [i * cw * 1.45 + (i % 2) * cw * .2, (i % 2 ? 1 : -1) * chh * .55 + (i % 3) * chh * .2]);
    const cards = ap.map((a, i) => { const c = K.el('df-c', null, { left: spots[i][0] + 'px', top: spots[i][1] + 'px', width: cw + 'px', height: chh + 'px', fontSize: fs + 'px' }, plane);
      c.innerHTML = `<i>${a.icon || '▢'}</i><span></span>${a.note ? '<small></small>' : ''}`; c.querySelector('span').textContent = a.name || ''; if (a.note) c.querySelector('small').textContent = a.note; return c; });
    const it = K.el('df-it', K.V.item || '', { fontSize: fs * .9 + 'px' }, plane);
    const cx = W / 2, cy = (K.V.title ? (T.bottom + H) / 2 : H / 2), sc = 1;
    const cam = (i) => ({ x: cx - (spots[i][0] + cw / 2) * sc, y: cy - (spots[i][1] + chh / 2) * sc });
    tl.set(plane, Object.assign({ scale: sc }, cam(0)), 0);
    tl.fromTo(cards, { opacity: 0, scale: .8 }, { opacity: 1, scale: 1, duration: .3, stagger: .05 }, .3);
    const itPos = (i) => ({ left: spots[i][0] + cw / 2 - it.offsetWidth / 2, top: spots[i][1] - it.offsetHeight * .6 });
    tl.set(it, { x: itPos(0).left, y: itPos(0).top, opacity: 0 }, 0); tl.to(it, { opacity: 1, duration: .3 }, .7);
    let t = 1.2;
    for (let i = 1; i < n; i++) {
      const a = itPos(i - 1), b = itPos(i), o = { f: 0 }, hop = chh * .9;
      tl.to(plane, Object.assign({ duration: .9, ease: 'power2.inOut' }, cam(i)), t);
      tl.to(o, { f: 1, duration: .9, ease: 'power2.inOut', onUpdate: () => { const f = o.f; it.style.transform = `translate(${a.left + (b.left - a.left) * f}px, ${a.top + (b.top - a.top) * f - Math.sin(Math.PI * f) * hop}px) rotate(${Math.sin(Math.PI * f) * 12}deg)`; } }, t);
      tl.fromTo(cards[i], { scale: 1 }, { scale: 1.08, duration: .15, yoyo: true, repeat: 1 }, t + .9);
      t += 1.3;
    }
    // 最后拉远看全景
    const allW = spots[n - 1][0] + cw, z = Math.min(W * .9 / allW, 1);
    if (!portrait) tl.to(plane, { scale: z, x: (W - allW * z) / 2, y: cy - chh * z * .5, duration: 1, ease: 'power2.inOut' }, t);
""",
    dur=lambda d: round(1.2 + (max(1, len(_l(d, "apps"))) - 1) * 1.3 + 1 + 2.0, 2),
    examples={"note": {"title": "一条笔记，自己走完全程", "apps": [
        {"name": "微信", "icon": "💬", "note": "收到一段话"}, {"name": "Obsidian", "icon": "📝", "note": "存成笔记"},
        {"name": "Claude", "icon": "✳️", "note": "改写成文案"}, {"name": "剪映", "icon": "🎬", "note": "变成视频"}], "item": "📄 灵感"}},
)

# ---------------------------------------------------------------- 4 小人录屏演示
L["living-screencast"] = dict(
    label="小人演示操作", ref="Lemo 像素小人录屏：一个小人在界面里走来走去点按钮",
    vars=V(("window", "窗口标题", "Claude"),
           ("steps", "操作 JSON：[{button, result}] 2–5 步，小人依次去点", [
               {"button": "打开 Plan 模式", "result": "先列计划，不急着动手"}, {"button": "确认计划", "result": "按步骤执行"},
               {"button": "让它自检", "result": "发现一处 bug 并修好"}]),
           BG),
    css=TXT + """
  .ls-win { position: absolute; background: var(--card); border: 3px solid var(--card-stroke, var(--ink)); border-radius: 18px; overflow: hidden; }
  .ls-bar { position: absolute; left: 0; top: 0; width: 100%; display: flex; align-items: center; gap: .5em; padding: 0 .8em; font-weight: 800; color: var(--ink-soft); border-bottom: 2px solid var(--card-stroke, var(--ink)); }
  .ls-bar i { width: .7em; height: .7em; border-radius: 50%; background: var(--pen-red); display: inline-block; }
  .ls-btn { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); border: 3px solid var(--ink); border-radius: .6em; background: var(--paper); white-space: nowrap; }
  .ls-out { position: absolute; font-weight: 800; color: var(--ink); line-height: 1.4; }
  .ls-out b { color: var(--pen-red); }""",
    js="""
    const st = (K.parse(K.V.steps) || []).slice(0, 5), n = st.length;
    const wx = W * .06, wy = H * (portrait ? .12 : .1), ww = W * .88, wh = H * (portrait ? .76 : .8), bh = (portrait ? 70 : 60) * S;
    const win = K.el('ls-win', null, { left: wx + 'px', top: wy + 'px', width: ww + 'px', height: wh + 'px' });
    const bar = K.el('ls-bar', null, { height: bh + 'px', fontSize: bh * .42 + 'px' }, win); bar.innerHTML = '<i></i><i style="background:var(--marker)"></i><i style="background:var(--pen-blue)"></i>'; bar.appendChild(document.createTextNode('  ' + (K.V.window || '')));
    tl.fromTo(win, { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .4, ease: 'back.out(1.6)' }, .1);
    // 按钮：横版放左栏，竖版放下方一排
    const fs = (portrait ? 46 : 44) * S, btns = st.map((s, i) => {
      const bw = portrait ? ww * .84 : ww * .34, bhh = fs * 2.1, bx = portrait ? ww * .08 : ww * .05, by = portrait ? wh * .5 + i * (bhh + 16 * S) : bh + 40 * S + i * (bhh + 24 * S);
      const b = K.el('ls-btn', s.button || '', { left: bx + 'px', top: by + 'px', width: bw + 'px', height: bhh + 'px', fontSize: fs + 'px' }, win);
      tl.fromTo(b, { opacity: 0, x: -20 * S }, { opacity: 1, x: 0, duration: .3 }, .4 + i * .1); return { b, x: wx + bx + bw * .8, y: wy + by + bhh * .5 };
    });
    const ox = portrait ? ww * .08 : ww * .45, oy = portrait ? bh + 30 * S : bh + 40 * S, ow = portrait ? ww * .84 : ww * .5;
    const out = K.el('ls-out', '', { left: ox + 'px', top: oy + 'px', width: ow + 'px', fontSize: fs * 1.05 + 'px' }, win);
    // 像素小人：方块拼的身体 + 两只脚
    const px = 12 * S, guy = K.el(null, null, { position: 'absolute', left: 0, top: 0, width: px * 6 + 'px', height: px * 7 + 'px' });
    const cells = [[1,0],[2,0],[3,0],[4,0],[0,1],[1,1],[2,1],[3,1],[4,1],[5,1],[0,2],[2,2],[3,2],[5,2],[0,3],[1,3],[2,3],[3,3],[4,3],[5,3],[1,4],[2,4],[3,4],[4,4]];
    cells.forEach(([x, y]) => K.el(null, null, { position: 'absolute', left: x * px + 'px', top: y * px + 'px', width: px + 'px', height: px + 'px', background: (y === 2 && (x === 2 || x === 3)) ? C('--paper') : C('--accent-fill') || C('--pen-red') }, guy));
    const feet = [K.el(null, null, { position: 'absolute', left: px + 'px', top: px * 5 + 'px', width: px + 'px', height: px * 1.4 + 'px', background: C('--ink') }, guy), K.el(null, null, { position: 'absolute', left: px * 4 + 'px', top: px * 5 + 'px', width: px + 'px', height: px * 1.4 + 'px', background: C('--ink') }, guy)];
    const gx0 = wx + ww * .8, gy0 = wy + wh - px * 8;
    tl.set(guy, { x: gx0, y: gy0, opacity: 0 }, 0); tl.to(guy, { opacity: 1, duration: .2 }, .8);
    let t = 1.0;
    st.forEach((s, i) => {
      const tx = btns[i].x - px * 3, ty = btns[i].y - px * 6.5;
      tl.to(guy, { x: tx, y: ty, duration: .9, ease: 'power1.inOut' }, t);
      tl.to(feet[0], { y: -px * .5, duration: .12, repeat: 7, yoyo: true }, t); tl.to(feet[1], { y: px * .5, duration: .12, repeat: 7, yoyo: true }, t);
      tl.to(guy, { y: ty + px * .8, duration: .1, yoyo: true, repeat: 1 }, t + .95);
      tl.to(btns[i].b, { backgroundColor: C('--accent-fill') || C('--marker'), scale: .95, duration: .1, yoyo: true, repeat: 1 }, t + .95);
      tl.call(() => { out.innerHTML = st.slice(0, i + 1).map((x, k) => `<div>${k === i ? '<b>→</b> ' : '✓ '}${x.result || ''}</div>`).join(''); }, null, t + 1.1);
      t += 1.6;
    });
    tl.call(() => { out.innerHTML = ''; }, null, 0);
""",
    dur=lambda d: round(1.0 + len(_l(d, "steps")) * 1.6 + 2.0, 2),
    examples={"plan": {"window": "Claude", "steps": [
        {"button": "打开 Plan 模式", "result": "先列计划，不急着动手"}, {"button": "确认计划", "result": "按步骤执行"},
        {"button": "让它自检", "result": "发现一处 bug 并修好"}]}},
)

# ---------------------------------------------------------------- 5 安检 X 光
L["security-xray"] = dict(
    label="安检扫描", ref="Lemo 安检 X 光：传送带上的东西一件件过机，可疑的被框出来",
    vars=V(("title", "标题（可空）", "你的提示词，过一遍安检"),
           ("items", "过机的东西 JSON：[{label, flag?: true, reason?}] 2–5 件", [
               {"label": "角色设定"}, {"label": "任务目标"}, {"label": "\"写得好一点\"", "flag": True, "reason": "太模糊"}, {"label": "输出格式"}]),
           BG),
    css="""  .xr-scr { position: absolute; background: #0B1A2E; border: 4px solid #2A3B52; border-radius: 12px; overflow: hidden; }
  .xr-lab { position: absolute; font-weight: 900; color: #E8F2FF; white-space: nowrap; text-shadow: 0 0 6px rgba(0,0,0,.6); }
  .xr-fl { position: absolute; font-weight: 900; color: #fff; background: #E5372B; padding: .1em .5em; white-space: nowrap; }
  .xr-hud { position: absolute; font-weight: 800; color: #7FD3FF; font-family: 'SF Mono', Menlo, monospace; white-space: nowrap; }""",
    js="""
    const it = (K.parse(K.V.items) || []).slice(0, 5), n = it.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const sx = W * .05, sy = (K.V.title ? T.bottom : H * .05) + 30 * S, sw = W * .9, sh = H * (portrait ? .62 : .66);
    const scr = K.path(K.shape(sx, sy, sw, sh, 12 * S), '#2A3B52', 4 * S, '#0B1A2E');   // 屏幕画在 SVG 里，包裹才能叠在上面
    tl.fromTo(scr, { opacity: 0 }, { opacity: 1, duration: .3 }, .2);
    const hud = K.el('xr-hud', 'XRAY-02   ●REC', { left: sx + 20 * S + 'px', top: sy + 14 * S + 'px', fontSize: 24 * S + 'px' });
    tl.fromTo(hud, { opacity: 0 }, { opacity: 1, duration: .2 }, .3);
    // 传送带（屏幕下方）
    const by = sy + sh + 20 * S, belt = K.path(K.shape(0, by, W, 30 * S, 4 * S), C('--ink'), K.SW * .5, C('--ink-soft'));
    const cols = ['#F2A541', '#57C3F2', '#7BE08A', '#E98CF0'];
    let t = .8;
    it.forEach((x, i) => {
      const bw = sw * .3, bh2 = sh * .46, cy = sy + sh * .52, gx = (W - bw) / 2, ty = cy - bh2 / 2;
      // 包：外轮廓 + 里面几块半透明东西
      const g = SV('g'); document.getElementById('ink').appendChild(g);
      const shell = K.path(K.shape(gx, ty, bw, bh2, 18 * S), '#9FB8D6', 3 * S, 'rgba(159,184,214,.12)'); g.appendChild(shell);
      for (let k = 0; k < 4; k++) { const c = K.path(K.shape(gx + bw * (.1 + .2 * k), ty + bh2 * (.15 + (k % 2) * .3), bw * .25, bh2 * .4, 10 * S), null, 0, cols[(i + k) % 4]); c.setAttribute('fill-opacity', .45); g.appendChild(c); }
      const lb = K.el('xr-lab', x.label || '', { fontSize: (portrait ? 40 : 36) * S + 'px' }); lb.style.left = (W - lb.offsetWidth) / 2 + 'px'; lb.style.top = ty + bh2 + 14 * S + 'px';
      tl.fromTo(g, { x: W * .7, opacity: 1 }, { x: 0, duration: .8, ease: 'power2.out' }, t);
      tl.set(g, { opacity: 0 }, 0); tl.set(g, { opacity: 1 }, t);
      tl.fromTo(lb, { opacity: 0 }, { opacity: 1, duration: .2 }, t + .7);
      let hold = .9;
      if (x.flag) {
        const box = K.drawable(K.path(K.shape(gx - 16 * S, ty - 16 * S, bw + 32 * S, bh2 + 32 * S, 0), '#E5372B', 5 * S));
        tl.to(box, { strokeDashoffset: 0, duration: .35 }, t + .9);
        const fl = K.el('xr-fl', '⚠ ' + (x.reason || '可疑'), { fontSize: (portrait ? 40 : 36) * S + 'px' }); fl.style.left = gx - 16 * S + 'px'; fl.style.top = ty - 16 * S - fl.offsetHeight + 'px';
        tl.fromTo(fl, { opacity: 0 }, { opacity: 1, duration: .1, repeat: 3, yoyo: true }, t + 1.0); tl.set(fl, { opacity: 1 }, t + 1.4);
        hold = 2.0; if (i < n - 1) tl.to([box, fl], { opacity: 0, duration: .2 }, t + 2.4);
      }
      if (i < n - 1) { tl.to(g, { x: -W * .7, duration: .7, ease: 'power2.in' }, t + .8 + hold); tl.to(lb, { opacity: 0, duration: .2 }, t + .8 + hold); }
      t += 1.5 + hold;
    });
""",
    dur=lambda d: round(.8 + sum(1.5 + (2.0 if x.get("flag") else .9) for x in _l(d, "items")[:5]) + 1.0, 2),
    examples={"prompt": {"title": "你的提示词，过一遍安检", "items": [
        {"label": "角色设定"}, {"label": "任务目标"}, {"label": "\"写得好一点\"", "flag": True, "reason": "太模糊"}, {"label": "输出格式"}]}},
)

# ---------------------------------------------------------------- 6 热成像
L["thermal-camera"] = dict(
    label="热成像找热点", ref="Lemo 热成像：热像仪扫过画面，标出发热的地方和温度",
    vars=V(("title", "标题（可空）", "你的时间都烧在哪了"),
           ("spots", "热点 JSON：[{label, temp, x: 0–1, y: 0–1}] 2–5 个", [
               {"label": "回消息", "temp": "38°", "x": .25, "y": .35}, {"label": "找文件", "temp": "34°", "x": .7, "y": .3},
               {"label": "重复剪辑", "temp": "45°", "x": .55, "y": .7}, {"label": "写周报", "temp": "29°", "x": .2, "y": .75}]),
           ("hot", "最热的那个（填 label，可空）", "重复剪辑"),
           BG),
    css="""  .tc-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: radial-gradient(ellipse at 30% 30%, #3B0F6B, #12052A 70%); }
  .tc-t { position: absolute; font-weight: 900; color: #fff; white-space: nowrap; font-family: 'SF Mono', Menlo, 'PingFang SC', monospace; text-shadow: 0 0 6px #000; }
  .tc-l { position: absolute; font-weight: 900; color: #fff; white-space: nowrap; text-shadow: 0 0 8px #000; }
  .tc-bar { position: absolute; border-radius: 6px; background: linear-gradient(0deg, #12052A, #5B1A8F, #C2266B, #F2662B, #FFD23F, #FFFFFF); }
  .tc-hd { position: absolute; font-weight: 800; color: #FFD23F; font-family: 'SF Mono', Menlo, monospace; white-space: nowrap; }""",
    js="""
    const sp = (K.parse(K.V.spots) || []).slice(0, 5), hot = (K.V.hot || '').trim();
    const bg = K.el('tc-bg'); tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: .3 }, 0);
    const T = K.title(K.V.title || ''); if (K.V.title) { T.el.querySelectorAll('.txt').forEach((x) => { x.style.color = '#fff'; }); T.hls.forEach((h) => h.style.opacity = .35); K.animTitle(tl, T, .2); }
    const top = (K.V.title ? T.bottom : H * .05) + 30 * S, bot = H * .94, x0 = W * .06, x1 = W * (portrait ? .86 : .88);
    const bar = K.el('tc-bar', null, { left: W * (portrait ? .9 : .92) + 'px', top: top + 'px', width: 24 * S + 'px', height: bot - top + 'px' });
    tl.fromTo(bar, { scaleY: 0, transformOrigin: '50% 100%' }, { scaleY: 1, duration: .5 }, .3);
    const hud = K.el('tc-hd', 'IR  ▲ MAX  ' + (sp.find((s) => s.label === hot) || sp[0] || {}).temp, { left: x0 + 'px', top: bot - 40 * S + 'px', fontSize: 24 * S + 'px' });
    tl.fromTo(hud, { opacity: 0 }, { opacity: 1, duration: .3 }, .5);
    const R = Math.min(x1 - x0, bot - top) * .2;
    let t = .8;
    sp.forEach((s, i) => {
      const cx = x0 + (x1 - x0) * (+s.x || .5), cy = top + (bot - top) * (+s.y || .5), on = s.label === hot, r = R * (on ? 1.3 : .8 + K.rnd() * .3);
      const blob = K.el(null, null, { position: 'absolute', left: cx - r + 'px', top: cy - r * .85 + 'px', width: 2 * r + 'px', height: 1.7 * r + 'px', borderRadius: '50%',
        background: 'radial-gradient(closest-side, #FFFFFF, #FFD23F 25%, #F2662B 55%, #C2266B 80%, rgba(91,26,143,0))' }); bg.after(blob);
      tl.fromTo(blob, { opacity: 0, scale: .3, svgOrigin: `${cx} ${cy}`, transformOrigin: '50% 50%' }, { opacity: on ? 1 : .8, scale: 1, duration: .6, ease: 'power2.out' }, t);
      const ch = K.path(`M ${cx - 22 * S} ${cy} L ${cx + 22 * S} ${cy} M ${cx} ${cy - 22 * S} L ${cx} ${cy + 22 * S}`, '#fff', 2.5 * S);
      const tt = K.el('tc-t', s.temp || '', { fontSize: (on ? 56 : 40) * S + 'px' }); tt.style.left = cx + 26 * S + 'px'; tt.style.top = cy - tt.offsetHeight - 4 * S + 'px';
      const lb = K.el('tc-l', s.label || '', { fontSize: (on ? 46 : 36) * S + 'px' }); lb.style.left = cx + 26 * S + 'px'; lb.style.top = cy + 4 * S + 'px';
      tl.fromTo([ch, tt, lb], { opacity: 0 }, { opacity: 1, duration: .25 }, t + .4);
      if (on) { const ring = K.path(K.roughEllipse(cx, cy, r * .55, r * .55, 0), '#fff', 3 * S); ring.setAttribute('stroke-dasharray', `${10 * S} ${8 * S}`); tl.fromTo(ring, { opacity: 0, rotation: 0, svgOrigin: `${cx} ${cy}`, transformOrigin: '50% 50%' }, { opacity: 1, rotation: 90, duration: 1.2 }, t + .5); }
      t += .7;
    });
""",
    dur=lambda d: round(.8 + len(_l(d, "spots")[:5]) * .7 + 2.4, 2),
    examples={"time": {"title": "你的时间都烧在哪了", "spots": [
        {"label": "回消息", "temp": "38°", "x": .25, "y": .35}, {"label": "找文件", "temp": "34°", "x": .7, "y": .3},
        {"label": "重复剪辑", "temp": "45°", "x": .55, "y": .7}, {"label": "写周报", "temp": "29°", "x": .2, "y": .75}], "hot": "重复剪辑"}},
)

# ---------------------------------------------------------------- 7 产品拆解（分层 + 尺寸线）
L["teardown"] = dict(
    label="分层拆开", ref="Lemo 产品拆解：一层层拆开，标尺寸，再合上",
    vars=V(("title", "标题（可空）", "一个 Skill 里面有什么"),
           ("layers", "层 JSON：从上到下 [{label, size?}] 2–6 层", [
               {"label": "说明（SKILL.md）", "size": "1 页"}, {"label": "示例", "size": "3 个"},
               {"label": "脚本", "size": "可选"}, {"label": "素材 / 模板", "size": "可选"}]),
           ("name", "合上后显示的名字", "一个 Skill"),
           BG),
    css=TXT,
    js="""
    const ly = (K.parse(K.V.layers) || []).slice(0, 6), n = ly.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 40 * S, bot = H * .92;
    const lw = W * (portrait ? .62 : .32), lh = Math.min((bot - top) / (n * 1.6), 90 * S), cx = portrait ? W * .4 : W * .42, sk = lw * .25;
    const closedY = (top + bot) / 2 - (n * lh * .35) / 2, gap = (bot - top - n * lh) / Math.max(1, n - 1);
    const PAL = ['--pen-red', '--pen-blue', '--marker', '--accent-fill', '--ink-soft', '--card'].map(C);
    const fs = Math.min(lh * .42, (portrait ? 38 : 32) * S);
    const parts = ly.map((l, i) => {
      const g = SV('g'); document.getElementById('ink').appendChild(g);
      const x = cx - lw / 2, d = `M ${x + sk} 0 L ${x + lw + sk} 0 L ${x + lw} ${lh} L ${x} ${lh} Z`;
      const face = K.path(d, C('--ink'), K.SW * .7, PAL[i % PAL.length]); face.setAttribute('fill-opacity', .85); g.appendChild(face);
      const side = K.path(`M ${x} ${lh} L ${x + lw} ${lh} L ${x + lw} ${lh + 12 * S} L ${x} ${lh + 12 * S} Z`, C('--ink'), K.SW * .5, C('--ink')); side.setAttribute('fill-opacity', .25); g.appendChild(side);
      const lb = K.el('b-lab', l.label || '', { fontSize: fs + 'px' }), sz = l.size ? K.el('b-sub', l.size, { fontSize: fs * .8 + 'px' }) : null;
      return { g, lb, sz, x, i };
    });
    parts.forEach((p, i) => {
      const yc = closedY + i * lh * .35, yo = top + i * (lh + gap);
      tl.set(p.g, { y: yc }, 0); tl.fromTo(p.g, { opacity: 0 }, { opacity: 1, duration: .2 }, .3 + i * .05);
      tl.to(p.g, { y: yo, duration: .7, ease: 'power3.inOut' }, 1.0);
      // 引线 + 标签 + 尺寸
      const lx = cx + lw / 2 + sk + 30 * S, lyy = yo + lh / 2;
      const ld = K.drawable(K.path(`M ${cx + lw / 2 + sk * .6} ${lyy} L ${lx} ${lyy}`, C('--ink'), K.SW * .5));
      p.lb.style.left = lx + 10 * S + 'px'; p.lb.style.top = lyy - p.lb.offsetHeight / 2 + 'px';
      tl.to(ld, { strokeDashoffset: 0, duration: .3 }, 1.8 + i * .25); tl.fromTo(p.lb, { opacity: 0, x: -10 * S }, { opacity: 1, x: 0, duration: .3 }, 1.9 + i * .25);
      if (p.sz) { p.sz.style.left = lx + 10 * S + p.lb.offsetWidth + 14 * S + 'px'; p.sz.style.top = lyy - p.sz.offsetHeight / 2 + 'px'; tl.fromTo(p.sz, { opacity: 0 }, { opacity: 1, duration: .3 }, 2.0 + i * .25);
        tl.to([ld, p.lb, p.sz], { opacity: 0, duration: .25 }, 2.3 + n * .25 + 1.4); } else tl.to([ld, p.lb], { opacity: 0, duration: .25 }, 2.3 + n * .25 + 1.4);
      tl.to(p.g, { y: yc, duration: .7, ease: 'power3.inOut' }, 2.3 + n * .25 + 1.6);
    });
    // 尺寸线（左侧总高）
    const dx = cx - lw / 2 - 40 * S, dl = K.drawable(K.path(`M ${dx} ${top} L ${dx} ${top + (n - 1) * (lh + gap) + lh} M ${dx - 12 * S} ${top} L ${dx + 12 * S} ${top} M ${dx - 12 * S} ${top + (n - 1) * (lh + gap) + lh} L ${dx + 12 * S} ${top + (n - 1) * (lh + gap) + lh}`, C('--pen-red'), K.SW * .5));
    tl.to(dl, { strokeDashoffset: 0, duration: .5 }, 1.7); tl.to(dl, { opacity: 0, duration: .3 }, 2.3 + n * .25 + 1.4);
    const nm = K.el('b-lab', K.V.name || '', { fontSize: (portrait ? 60 : 52) * S + 'px' }); nm.style.left = cx + sk / 2 - nm.offsetWidth / 2 + 'px'; nm.style.top = closedY + n * lh * .35 + lh + 40 * S + 'px';
    tl.fromTo(nm, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, 2.3 + n * .25 + 2.3);
""",
    dur=lambda d: round(2.3 + len(_l(d, "layers")[:6]) * .25 + 2.3 + 1.8, 2),
    examples={"skill": {"title": "一个 Skill 里面有什么", "layers": [
        {"label": "说明（SKILL.md）", "size": "1 页"}, {"label": "示例", "size": "3 个"},
        {"label": "脚本", "size": "可选"}, {"label": "素材 / 模板", "size": "可选"}], "name": "一个 Skill"}},
)

# ---------------------------------------------------------------- 8 齿轮联动（分色机械图解）
L["precise-mechanism"] = dict(
    label="齿轮联动", ref="Lemo 分色机械图解：几组齿轮按系统分色，能量一路传下去",
    vars=V(("title", "标题（可空）", "一条自动化是怎么转起来的"),
           ("parts", "齿轮 JSON：[{label, desc?}] 2–5 个，按传动顺序", [
               {"label": "触发", "desc": "每天 8 点"}, {"label": "Bot", "desc": "读邮件"}, {"label": "Skill", "desc": "写摘要"}, {"label": "推送", "desc": "发到微信"}]),
           ("note", "底部一句（可空）", "卡住一个齿，后面全停"),
           BG),
    css=TXT,
    js="""
    const ps = (K.parse(K.V.parts) || []).slice(0, 5), n = ps.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 40 * S, bot = H * (K.V.note ? .84 : .92);
    const PAL = ['--pen-red', '--pen-blue', '--marker', '--accent-fill', '--ink-soft'].map(C);
    const gear = (cx, cy, r, teeth) => { let d = ''; const th = r * .16; for (let k = 0; k < teeth; k++) { const a0 = k / teeth * Math.PI * 2, a1 = a0 + Math.PI / teeth * .45, a2 = a0 + Math.PI / teeth * .55, a3 = a0 + Math.PI / teeth;
      const P = (a, rr) => `${cx + Math.cos(a) * rr} ${cy + Math.sin(a) * rr}`; d += (k ? ' L ' : 'M ') + P(a0, r) + ' L ' + P(a1, r + th) + ' L ' + P(a2, r + th) + ' L ' + P(a3, r); }
      return d + ` Z M ${cx + r * .28} ${cy} A ${r * .28} ${r * .28} 0 1 0 ${cx - r * .28} ${cy} A ${r * .28} ${r * .28} 0 1 0 ${cx + r * .28} ${cy} Z`; };
    // 齿轮沿对角 / 竖直排开，相邻相切
    const R = Math.min(portrait ? W * .19 : (W * .8) / (n * 1.9), (bot - top) * (portrait ? .5 / n : .32));
    const cs = ps.map((_, i) => { const r = R * (i % 2 ? .72 : 1); return { r, teeth: Math.round(r / R * 14) }; });
    let x = portrait ? W * .32 : W * .1 + cs[0].r, y = portrait ? top + cs[0].r * 1.15 : (top + bot) / 2;
    cs.forEach((c, i) => { if (i) { const d = cs[i - 1].r + c.r + R * .1; if (portrait) { x += (i % 2 ? 1 : -1) * d * .5; y += d * .87; } else { x += d * .94; y += (i % 2 ? 1 : -1) * d * .34; } } c.x = x; c.y = y; });
    let t = .6;
    const fs = (portrait ? 40 : 34) * S;
    ps.forEach((p, i) => {
      const c = cs[i], col = PAL[i % PAL.length];
      const g = K.path(gear(c.x, c.y, c.r, Math.max(8, c.teeth)), C('--ink'), K.SW * .6, col); g.setAttribute('fill-rule', 'evenodd'); g.setAttribute('fill-opacity', .85);
      tl.fromTo(g, { scale: 0, svgOrigin: `${c.x} ${c.y}`, transformOrigin: '50% 50%' }, { scale: 1, duration: .4, ease: 'back.out(1.8)' }, t);
      // 转动：相邻齿轮反向，速度和半径成反比
      tl.to(g, { rotation: (i % 2 ? -1 : 1) * 360 * (R / c.r) * 1.2, svgOrigin: `${c.x} ${c.y}`, transformOrigin: '50% 50%', duration: 6, ease: 'none' }, .6 + n * .3);
      const lb = K.el('b-lab', p.label || '', { fontSize: fs + 'px', color: col }), side = portrait ? (i % 2 ? -1 : 1) : 0;
      lb.style.left = (portrait ? (side > 0 ? c.x + c.r * 1.25 : c.x - c.r * 1.25 - lb.offsetWidth) : c.x - lb.offsetWidth / 2) + 'px';
      lb.style.top = (portrait ? c.y - lb.offsetHeight : (i % 2 ? c.y + c.r * 1.25 : c.y - c.r * 1.25 - lb.offsetHeight * (p.desc ? 2.1 : 1))) + 'px';
      tl.fromTo(lb, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .2);
      if (p.desc) { const ds = K.el('b-sub', p.desc, { fontSize: fs * .7 + 'px' }); ds.style.left = (portrait ? (side > 0 ? c.x + c.r * 1.25 : c.x - c.r * 1.25 - ds.offsetWidth) : c.x - ds.offsetWidth / 2) + 'px'; ds.style.top = parseFloat(lb.style.top) + lb.offsetHeight + 'px'; tl.fromTo(ds, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .3); }
      t += .3;
    });
    const END = .6 + n * .3 + 1.2;""" + NOTE_JS,
    dur=lambda d: round(.6 + len(_l(d, "parts")[:5]) * .3 + 4.5, 2),
    examples={"auto": {"title": "一条自动化是怎么转起来的", "parts": [
        {"label": "触发", "desc": "每天 8 点"}, {"label": "Bot", "desc": "读邮件"}, {"label": "Skill", "desc": "写摘要"}, {"label": "推送", "desc": "发到微信"}],
        "note": "卡住一个齿，后面全停"}},
)

# ---------------------------------------------------------------- 9 流水线
L["assembly-line"] = dict(
    label="流水线加工", ref="Lemo 流水线图解：一件东西一站站被加工，每站变一个样",
    vars=V(("title", "标题（可空）", "一段口播是怎么变成视频的"),
           ("input", "最开始的东西", "🎙 一段口播"),
           ("stations", "工位 JSON：[{name, output}] 2–5 站", [
               {"name": "转写", "output": "📝 逐字稿"}, {"name": "粗剪", "output": "✂️ 去掉口误"}, {"name": "加版式", "output": "🎞 有画面"}, {"name": "推到剪映", "output": "✅ 草稿"}]),
           BG),
    css=TXT + """
  .al-st { position: absolute; display: flex; align-items: flex-end; justify-content: center; font-weight: 900; color: var(--ink); text-align: center; padding-bottom: .3em; }
  .al-it { position: absolute; font-weight: 900; color: var(--on-accent, var(--ink)); background: var(--accent-fill, var(--marker)); border-radius: .5em; padding: .15em .55em; white-space: nowrap; }""",
    js="""
    const st = (K.parse(K.V.stations) || []).slice(0, 5), n = st.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 40 * S, bot = H * .92;
    const fs = (portrait ? 40 : 34) * S;
    // 传送带：横版一条横线，竖版一条竖线
    const pos = (k) => portrait ? [W * .5, top + 80 * S + (bot - top - 160 * S) * k / n] : [W * .06 + W * .88 * k / n, (top + bot) / 2 + 60 * S];
    const [ax, ay] = pos(0), [bx, by] = pos(n);
    const belt = K.drawable(K.path(portrait ? `M ${ax} ${ay} L ${bx} ${by}` : `M ${ax} ${ay} L ${bx} ${by}`, C('--ink'), K.SW * 1.6)); tl.to(belt, { strokeDashoffset: 0, duration: .5 }, .3);
    for (let k = 0; k <= 16; k++) { const f = k / 16, x = ax + (bx - ax) * f, y = ay + (by - ay) * f, r = K.path(K.roughEllipse(x + (portrait ? 14 * S : 0), y + (portrait ? 0 : 14 * S), 6 * S, 6 * S, 0), C('--ink'), K.SW * .4); tl.fromTo(r, { opacity: 0 }, { opacity: 1, duration: .1 }, .4 + f * .3); }
    // 工位：机器方块 + 名字
    const sw = portrait ? W * .36 : W * .88 / n * .7, sh = portrait ? (bot - top) / n * .5 : (bot - top) * .3;
    st.forEach((s, i) => {
      const [x, y] = pos(i + .5), mx = portrait ? x + 40 * S : x - sw / 2, my = portrait ? y - sh / 2 : y - sh - 30 * S;
      const m = K.path(K.shape(mx, my, sw, sh, 10 * S), C('--ink'), K.SW * .7, C('--card'));
      const arm = K.path(portrait ? `M ${mx} ${y} L ${x + 18 * S} ${y}` : `M ${x} ${my + sh} L ${x} ${y - 18 * S}`, C('--ink'), K.SW * .9);
      const e = K.el('al-st', s.name || '', { left: mx + 'px', top: my + 'px', width: sw + 'px', height: sh + 'px', fontSize: Math.min(fs, sw / Math.max(2, [...(s.name || '')].length) * .9) + 'px' });
      tl.fromTo([m, arm, e], { opacity: 0, y: -20 * S }, { opacity: 1, y: 0, duration: .3 }, .6 + i * .12);
    });
    // 物件：沿带子走，每到一站停一下、机器臂压一下、换样子
    const it = K.el('al-it', K.V.input || '', { fontSize: fs + 'px' });
    const place = (k) => { const [x, y] = pos(k); return portrait ? { x: x - it.offsetWidth - 30 * S, y: y - it.offsetHeight / 2 } : { x: x - it.offsetWidth / 2, y: y - it.offsetHeight - 16 * S }; };
    tl.set(it, Object.assign({ opacity: 0 }, place(0)), 0); tl.to(it, { opacity: 1, duration: .3 }, 1.0);
    let t = 1.3;
    st.forEach((s, i) => {
      tl.to(it, Object.assign({ duration: .7, ease: 'power1.inOut' }, place(i + .5)), t);
      tl.to(it, { scale: .8, duration: .12, yoyo: true, repeat: 1 }, t + .75);
      tl.call(() => { it.textContent = s.output || ''; const p = place(i + .5); gsap.set(it, p); }, null, t + .87);
      tl.call(() => { it.textContent = i ? st[i - 1].output || '' : K.V.input || ''; }, null, t + .86);
      t += 1.3;
    });
    tl.to(it, Object.assign({ duration: .6, ease: 'power1.inOut' }, place(n)), t);
    tl.call(() => { it.textContent = K.V.input || ''; }, null, .01);
""",
    dur=lambda d: round(1.3 + len(_l(d, "stations")[:5]) * 1.3 + .6 + 1.8, 2),
    examples={"video": {"title": "一段口播是怎么变成视频的", "input": "🎙 一段口播", "stations": [
        {"name": "转写", "output": "📝 逐字稿"}, {"name": "粗剪", "output": "✂️ 去掉口误"}, {"name": "加版式", "output": "🎞 有画面"}, {"name": "推到剪映", "output": "✅ 草稿"}]}},
)

# ---------------------------------------------------------------- 10 说明书
L["instruction-manual"] = dict(
    label="说明书步骤", ref="Lemo 说明书插画：一张说明书上排满编号步骤，最后一步说明书里没有",
    vars=V(("title", "标题（可空）", "装好你的第一个 Bot"),
           ("steps", "步骤 JSON：[{text, icon?}] 3–9 步", [
               {"text": "注册账号", "icon": "👤"}, {"text": "新建 Bot", "icon": "➕"}, {"text": "写一句话的任务", "icon": "✏️"},
               {"text": "接上 Skill", "icon": "🧩"}, {"text": "设定时间", "icon": "⏰"}, {"text": "点运行", "icon": "▶️"}]),
           ("last", "最后一格（说明书里没有的那步，可空）", "去睡觉"),
           BG),
    css=TXT + """
  .im-p { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .25em; font-weight: 800; color: var(--ink); text-align: center; line-height: 1.2; }
  .im-p i { font-style: normal; font-size: 1.9em; line-height: 1; }
  .im-n { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--paper, #fff); background: var(--ink); border-radius: 50%; }
  .im-q { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--pen-red); }""",
    js="""
    const st = (K.parse(K.V.steps) || []).slice(0, 9), last = K.V.last || '', all = st.concat(last ? [{ text: last, icon: '?' , last: true }] : []), n = all.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const cols = portrait ? (n > 6 ? 3 : 2) : (n > 8 ? 5 : n > 6 ? 4 : 3), rows = Math.ceil(n / cols);
    const top = (K.V.title ? T.bottom : H * .05) + 30 * S, bot = H * .94, gw = W * .9, x0 = W * .05, cw = gw / cols, ch = (bot - top) / rows, g = 10 * S;
    const page = K.path(K.shape(x0 - 10 * S, top - 10 * S, gw + 20 * S, bot - top + 20 * S, 4 * S), C('--ink'), K.SW * .5, C('--card')); tl.fromTo(page, { opacity: 0 }, { opacity: 1, duration: .3 }, .2);
    all.forEach((s, i) => {
      const x = x0 + (i % cols) * cw, y = top + Math.floor(i / cols) * ch, t = .6 + i * .45;
      const fr = K.path(K.shape(x + g, y + g, cw - 2 * g, ch - 2 * g, 2 * S), C('--ink'), K.SW * .4); if (s.last) fr.setAttribute('stroke-dasharray', `${10 * S} ${8 * S}`);
      const fs = Math.min(ch * .14, (cw - 2 * g) / Math.max(4, [...(s.text || '')].length) * 1.1);
      const p = K.el('im-p', null, { left: x + g + 'px', top: y + g + 'px', width: cw - 2 * g + 'px', height: ch - 2 * g + 'px', fontSize: fs + 'px' });
      p.innerHTML = s.last ? '' : `<i>${s.icon || '•'}</i>`; const sp = document.createElement('span'); sp.textContent = s.text || ''; p.appendChild(sp);
      if (s.last) { const q = K.el('im-q', '?', { left: x + g + 'px', top: y + g + 'px', width: cw - 2 * g + 'px', height: (ch - 2 * g) * .6 + 'px', fontSize: ch * .4 + 'px' }); tl.fromTo(q, { opacity: 0, scale: .5 }, { opacity: 1, scale: 1, duration: .4, ease: 'back.out(2.5)' }, t + .2); sp.style.marginTop = '2.4em'; sp.style.color = C('--pen-red'); sp.style.fontWeight = 900; }
      const r = Math.min(cw, ch) * .1, nb = K.el('im-n', String(i + 1), { left: x + g + 10 * S + 'px', top: y + g + 10 * S + 'px', width: 2 * r + 'px', height: 2 * r + 'px', fontSize: r * 1.1 + 'px' });
      tl.fromTo([fr, p, nb], { opacity: 0, y: 12 * S }, { opacity: 1, y: 0, duration: .3 }, t);
    });
""",
    dur=lambda d: round(.6 + (len(_l(d, "steps")[:9]) + (1 if d.get("last") else 0)) * .45 + 2.0, 2),
    examples={"bot": {"title": "装好你的第一个 Bot", "steps": [
        {"text": "注册账号", "icon": "👤"}, {"text": "新建 Bot", "icon": "➕"}, {"text": "写一句话的任务", "icon": "✏️"},
        {"text": "接上 Skill", "icon": "🧩"}, {"text": "设定时间", "icon": "⏰"}, {"text": "点运行", "icon": "▶️"}], "last": "去睡觉"}},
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
