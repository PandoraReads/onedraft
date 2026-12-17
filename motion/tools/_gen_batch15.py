#!/usr/bin/env python3
"""第十五批版式（12-04 晚）：卡通动画类 10 个。
12-04：「卡通动画」这一类风格靠动作成立，应该是版式。原来的 10 个卡通风格包已下架，这里按各自的动画手法原创实现成版式。
方向参考：Lemo-Opuscar / mg-styles-15 的风格名和一句话简介（MIT 数据）；代码全部 OneDraft 自写。
运行：python3 motion/tools/_gen_batch15.py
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


TXT = """  .e-lab { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; }
  .e-sub { position: absolute; font-weight: 700; color: var(--ink-soft); white-space: nowrap; }
  .e-note { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--ink); }"""
PASTEL = "['#FFB5C8', '#B5E3FF', '#FFE6A3', '#C9F2C7', '#E2C9FF', '#FFD3B0']"

# ---------------------------------------------------------------- 1 速度线冲刺（80 年代赛璐璐）
L["anime-dash"] = dict(
    label="速度线冲刺", ref="80 年代赛璐璐动画：夕阳天色 + 速度线，一句话像主角一样冲进画面",
    vars=V(("kicker", "左上小字（可空）", "EPISODE 03"),
           ("lines", "冲进来的句子 JSON：[\"…\"] 1–3 句", ["赶在发布前", "把视频剪完！"]),
           ("sub", "最后一句小字（可空）", "—— 工作台，出发"),
           BG),
    css="""  .ad-sky { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: linear-gradient(180deg, #2B1B5A 0%, #C2387A 52%, #FF9A5C 74%, #FFD27A 100%); }
  .ad-t { position: absolute; font-weight: 900; color: #fff; white-space: nowrap; font-style: italic; -webkit-text-stroke: .06em #2B1B5A; paint-order: stroke fill; text-shadow: .08em .08em 0 #FF3F8E; }
  .ad-k { position: absolute; font-weight: 900; color: #FFE76A; letter-spacing: .25em; font-style: italic; }
  .ad-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: #fff; }""",
    js="""
    const ls = (K.parse(K.V.lines) || []).slice(0, 3);
    const sky = K.el('ad-sky'); tl.fromTo(sky, { opacity: 0 }, { opacity: 1, duration: .3 }, 0);
    // 夕阳 + 横纹
    const sun = K.el(null, null, { position: 'absolute', left: W * .5 - W * .18 + 'px', top: H * .5 + 'px', width: W * .36 + 'px', height: W * .36 + 'px', borderRadius: '50%', background: 'repeating-linear-gradient(180deg, #FFE76A 0 14px, transparent 14px 22px)' });
    tl.fromTo(sun, { y: H * .2 }, { y: 0, duration: 1.2, ease: 'power2.out' }, .1);
    // 速度线：一组细长白条从右往左飞
    const sl = [];
    for (let i = 0; i < 26; i++) { const e = K.el(null, null, { position: 'absolute', left: 0, top: H * K.rnd() + 'px', width: W * (.2 + .4 * K.rnd()) + 'px', height: (2 + 5 * K.rnd()) * S + 'px', background: 'rgba(255,255,255,.75)', borderRadius: '4px' }); sl.push(e);
      tl.fromTo(e, { x: W * 1.1 }, { x: -W * .7, duration: .35 + .3 * K.rnd(), ease: 'none', repeat: 8 }, .2 + K.rnd() * .4); }
    if (K.V.kicker) { const k = K.el('ad-k', K.V.kicker, { left: W * .06 + 'px', top: H * .08 + 'px', fontSize: (portrait ? 40 : 34) * S + 'px' }); tl.fromTo(k, { opacity: 0, x: -40 * S }, { opacity: 1, x: 0, duration: .3 }, .4); }
    let t = .7;
    ls.forEach((s, i) => {
      const fs = Math.min(W * .86 / Math.max(3, [...s].length), (portrait ? 150 : 140) * S), e = K.el('ad-t', s, { fontSize: fs + 'px' });
      const y = H * (portrait ? .3 : .26) + i * fs * 1.25; e.style.left = (i % 2 ? W - e.offsetWidth - W * .06 : W * .06) + 'px'; e.style.top = y + 'px';
      tl.fromTo(e, { x: (i % 2 ? 1 : -1) * W, skewX: (i % 2 ? 1 : -1) * 25 }, { x: 0, skewX: -8, duration: .35, ease: 'power4.out' }, t);
      tl.to(e, { skewX: -4, duration: .2 }, t + .35);
      t += .5;
    });
    if (K.V.sub) { const s = K.el('ad-s', K.V.sub, { top: H * .9 + 'px', textShadow: '0 2px 6px rgba(0,0,0,.5)', fontSize: (portrait ? 44 : 38) * S + 'px' }); tl.fromTo(s, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, t + .2); }
""",
    dur=lambda d: round(.7 + len(_l(d, "lines")[:3]) * .5 + 2.4, 2),
    examples={"rush": {"kicker": "EPISODE 03", "lines": ["赶在发布前", "把视频剪完！"], "sub": "—— 工作台，出发"}},
)

# ---------------------------------------------------------------- 2 抖动手绘（线条 boil）
L["boil-list"] = dict(
    label="抖动手绘清单", ref="抖动手绘：每一笔线条都在轻轻抖（逐帧重画），像手绘动画",
    vars=V(("title", "标题", "做视频最耗时间的 4 件事"),
           ("items", "条目 JSON：[\"…\"] 2–6 条", ["想选题", "改文案", "找素材", "对字幕"]),
           ("hl", "要圈出来的条目（从 1 数，可空）", "4"),
           BG),
    css="""  .bl-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--ink); }
  .bl-i { position: absolute; font-weight: 800; color: var(--ink); white-space: nowrap; }""",
    js="""
    const it = (K.parse(K.V.items) || []).slice(0, 6), n = it.length, hl = parseInt(K.V.hl) || 0;
    const ink = C('--ink'), red = C('--pen-red');
    const tt = K.el('bl-t', K.V.title || '', { top: H * (portrait ? .1 : .08) + 'px', fontSize: (portrait ? 80 : 72) * S + 'px' });
    tl.fromTo(tt, { opacity: 0 }, { opacity: 1, duration: .3 }, .1);
    const top = H * (portrait ? .26 : .26), rh = (H * .86 - top) / n, x0 = W * (portrait ? .1 : .22), fs = Math.min(rh * .42, (portrait ? 64 : 56) * S);
    // boil：同一个形状准备 3 个抖动版本，每 0.12 秒轮换一次
    const boil = (mk, t0, color, w) => { const vs = [0, 1, 2].map(() => { const p = K.path(mk(), color, w); p.setAttribute('fill', 'none'); p.setAttribute('opacity', 0); return p; });
      const T1 = 30; for (let k = 0; k * .12 < T1; k++) tl.set(vs, { opacity: (j) => j === k % 3 ? 1 : 0 }, t0 + k * .12); tl.set(vs, { opacity: 0 }, 0); return vs; };
    const jit = (v) => v + (K.rnd() - .5) * 6 * S;
    const ul = (y) => () => `M ${jit(x0)} ${jit(y)} Q ${jit(W * .5)} ${jit(y + 6 * S)} ${jit(W * .9)} ${jit(y)}`;
    boil(() => `M ${jit(W * .3)} ${jit(H * (portrait ? .1 : .08) + (portrait ? 100 : 90) * S)} L ${jit(W * .7)} ${jit(H * (portrait ? .1 : .08) + (portrait ? 100 : 90) * S)}`, .3, ink, 5 * S);
    it.forEach((s, i) => {
      const y = top + i * rh, t = .6 + i * .4;
      const bx = () => { const cx = x0 + fs * .45, cy = y + rh * .45, r = fs * .42; return `M ${jit(cx - r)} ${jit(cy - r)} L ${jit(cx + r)} ${jit(cy - r)} L ${jit(cx + r)} ${jit(cy + r)} L ${jit(cx - r)} ${jit(cy + r)} Z`; };
      boil(bx, t, ink, 4 * S);
      const e = K.el('bl-i', s, { left: x0 + fs * 1.4 + 'px', top: y + rh * .45 - fs * .65 + 'px', fontSize: fs + 'px' });
      tl.fromTo(e, { opacity: 0, x: -10 * S }, { opacity: 1, x: 0, duration: .25 }, t);
      // 打勾也在抖
      boil(() => { const cx = x0 + fs * .45, cy = y + rh * .45; return `M ${jit(cx - fs * .3)} ${jit(cy)} L ${jit(cx - fs * .05)} ${jit(cy + fs * .28)} L ${jit(cx + fs * .4)} ${jit(cy - fs * .35)}`; }, t + .25, C('--pen-blue') || ink, 6 * S);
      if (i + 1 === hl) boil(() => { const cx = x0 + fs * 1.4 + e.offsetWidth / 2, cy = y + rh * .45, rx = e.offsetWidth * .65, ry = fs * .9; let d = ''; for (let k = 0; k <= 24; k++) { const a = k / 24 * Math.PI * 2.1; d += (k ? ' L ' : 'M ') + jit(cx + Math.cos(a) * rx) + ' ' + jit(cy + Math.sin(a) * ry); } return d; }, .6 + n * .4 + .3, red, 6 * S);
    });
""",
    dur=lambda d: round(.6 + len(_l(d, "items")[:6]) * .4 + 2.8, 2),
    examples={"time": {"title": "做视频最耗时间的 4 件事", "items": ["想选题", "改文案", "找素材", "对字幕"], "hl": "4"}},
)

# ---------------------------------------------------------------- 3 贴纸换主（搞笑历史卡通）
L["sticker-swap"] = dict(
    label="贴纸换主", ref="搞笑历史卡通：同一块地方被一次次撕下、贴上新的标签，住在上面的小人一步没挪",
    vars=V(("title", "标题（可空）", "同一个功能，被叫过多少名字"),
           ("place", "那块东西 / 地方", "自动回复"),
           ("owners", "依次贴上的标签 JSON：[{year, name}] 2–5 个", [
               {"year": "2015", "name": "关键词回复"}, {"year": "2020", "name": "智能客服"}, {"year": "2023", "name": "AI 助手"}, {"year": "2026", "name": "Agent"}]),
           ("note", "最后一句（可空）", "名字一直在换，它干的活没变"),
           BG),
    css="""  .ss-t { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); border: 4px solid var(--ink); border-radius: 14px; box-shadow: .2em .25em 0 rgba(0,0,0,.18); text-align: center; }
  .ss-y { position: absolute; font-weight: 900; color: var(--pen-red); white-space: nowrap; font-variant-numeric: tabular-nums; }
  .ss-p { position: absolute; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .ss-n { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--ink); }""",
    js="""
    const ow = (K.parse(K.V.owners) || []).slice(0, 5), n = ow.length, cols = """ + PASTEL + """;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const cx = W / 2, cy = H * (portrait ? .48 : .52), w = W * (portrait ? .72 : .4), h = w * .62;
    // 底下那块地：一个小人站在中间
    const land = K.path(K.roughEllipse(cx, cy + h * .62, w * .62, h * .18, 4 * S), C('--ink'), 3 * S, C('--card')); tl.fromTo(land, { opacity: 0 }, { opacity: 1, duration: .3 }, .3);
    const pl = K.el('ss-p', K.V.place || '', { fontSize: (portrait ? 38 : 34) * S + 'px' }); pl.style.left = cx - pl.offsetWidth / 2 + 'px'; pl.style.top = cy + h * .85 + 'px'; tl.fromTo(pl, { opacity: 0 }, { opacity: 1, duration: .3 }, .4);
    const guy = K.svg ? null : null, gy = cy + h * .5, hd = K.path(K.roughEllipse(cx + w * .64, gy - 70 * S, 18 * S, 18 * S, 0), C('--ink'), 4 * S, C('--paper') || '#fff');
    const bd = K.path(`M ${cx + w * .64} ${gy - 52 * S} L ${cx + w * .64} ${gy - 10 * S} M ${cx + w * .64} ${gy - 10 * S} L ${cx + w * .64 - 14 * S} ${gy + 14 * S} M ${cx + w * .64} ${gy - 10 * S} L ${cx + w * .64 + 14 * S} ${gy + 14 * S} M ${cx + w * .64 - 18 * S} ${gy - 36 * S} L ${cx + w * .64 + 18 * S} ${gy - 36 * S}`, C('--ink'), 4 * S);
    tl.fromTo([hd, bd], { opacity: 0 }, { opacity: 1, duration: .3 }, .5);
    tl.to([hd, bd], { y: -10 * S, duration: .25, yoyo: true, repeat: 1 + n * 4, ease: 'sine.inOut' }, .8);
    let t = .8; const prev = [];
    ow.forEach((o, i) => {
      const e = K.el('ss-t', o.name || '', { left: cx - w / 2 + 'px', top: cy - h / 2 + 'px', width: w + 'px', height: h + 'px', fontSize: Math.min(h * .3, w / Math.max(3, [...(o.name || '')].length) * .9) + 'px', background: cols[i % cols.length], transform: `rotate(${(i % 2 ? 1 : -1) * 3}deg)` });
      const y = K.el('ss-y', o.year || '', { fontSize: (portrait ? 64 : 56) * S + 'px' }); y.style.left = cx - w / 2 + 'px'; y.style.top = cy - h / 2 - y.offsetHeight - 10 * S + 'px';
      tl.fromTo(e, { opacity: 0, scale: 1.4, rotation: (i % 2 ? 1 : -1) * 18 }, { opacity: 1, scale: 1, rotation: (i % 2 ? 1 : -1) * 3, duration: .3, ease: 'back.out(2.5)' }, t);
      tl.fromTo(y, { opacity: 0 }, { opacity: 1, duration: .1 }, t);
      if (i < n - 1) {   // 撕掉：一角掀起，甩出画面
        tl.to(e, { rotation: (i % 2 ? -1 : 1) * 40, x: (i % 2 ? -1 : 1) * W * .7, y: -H * .3, opacity: 0, transformOrigin: i % 2 ? '100% 100%' : '0% 100%', duration: .45, ease: 'power2.in' }, t + 1.2);
        tl.to(y, { opacity: 0, duration: .1 }, t + 1.2);
      }
      t += 1.5;
    });
    if (K.V.note) { const nt = K.el('ss-n', K.V.note, { top: H * .9 + 'px', fontSize: (portrait ? 42 : 36) * S + 'px' }); tl.fromTo(nt, { opacity: 0 }, { opacity: 1, duration: .4 }, t); }
""",
    dur=lambda d: round(.8 + len(_l(d, "owners")[:5]) * 1.5 + 2.0, 2),
    examples={"agent": {"title": "同一个功能，被叫过多少名字", "place": "自动回复", "owners": [
        {"year": "2015", "name": "关键词回复"}, {"year": "2020", "name": "智能客服"}, {"year": "2023", "name": "AI 助手"}, {"year": "2026", "name": "Agent"}],
        "note": "名字一直在换，它干的活没变"}},
)

# ---------------------------------------------------------------- 4 综艺花字
L["variety-pop"] = dict(
    label="综艺花字", ref="综艺花字：大字一个个砸出来，多层描边、星星、弹跳",
    vars=V(("words", "花字 JSON：[\"…\"] 1–4 个，依次砸出", ["什么？！", "一句话", "剪完了"]),
           ("sub", "下方小字（可空）", "这也太省事了吧"),
           BG),
    css="""  .vp-w { position: absolute; font-weight: 900; white-space: nowrap; line-height: 1.05; paint-order: stroke fill; }
  .vp-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #fff; -webkit-text-stroke: .08em #222; paint-order: stroke fill; }""",
    js="""
    const ws = (K.parse(K.V.words) || []).slice(0, 4), n = ws.length;
    const sets = [['#FFE14D', '#E8341C', '#2A1A0E'], ['#FFFFFF', '#2F7BFF', '#0E1A3A'], ['#7CFF8A', '#1C9E52', '#0E2A16'], ['#FFB5E8', '#E8318F', '#3A0E26']];
    let t = .2;
    ws.forEach((w, i) => {
      const [fill, s1, s2] = sets[i % sets.length], fs = Math.min(W * .84 / Math.max(2, [...w].length), (portrait ? 190 : 170) * S);
      // 两层：外层深色粗描边做阴影，内层彩色描边
      const back = K.el('vp-w', w, { fontSize: fs + 'px', color: s2, WebkitTextStroke: fs * .16 + 'px ' + s2 });
      const front = K.el('vp-w', w, { fontSize: fs + 'px', color: fill, WebkitTextStroke: fs * .07 + 'px ' + s1 });
      const y = portrait ? H * (.22 + i * .19) : H * (.14 + i * (.62 / Math.max(1, n))), x = (W - front.offsetWidth) / 2 + (i % 2 ? 1 : -1) * W * .04;
      [back, front].forEach((e, k) => { e.style.left = x + (k ? 0 : fs * .06) + 'px'; e.style.top = y + (k ? 0 : fs * .08) + 'px'; e.style.transform = `rotate(${(i % 2 ? 1 : -1) * 5}deg)`; });
      tl.fromTo([back, front], { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .35, ease: 'back.out(3.5)' }, t);
      tl.to([back, front], { scale: 1.06, duration: .3, yoyo: true, repeat: 5, ease: 'sine.inOut' }, t + .4);
      // 星星
      for (let k = 0; k < 4; k++) { const sx = x + front.offsetWidth * (k < 2 ? -.05 : 1.02), sy = y + fs * (k % 2 ? .9 : -.1), r = (14 + 10 * K.rnd()) * S;
        const st = K.path(`M ${sx} ${sy - r} L ${sx + r * .3} ${sy - r * .3} L ${sx + r} ${sy} L ${sx + r * .3} ${sy + r * .3} L ${sx} ${sy + r} L ${sx - r * .3} ${sy + r * .3} L ${sx - r} ${sy} L ${sx - r * .3} ${sy - r * .3} Z`, '#222', 2 * S, fill);
        tl.fromTo(st, { scale: 0, rotation: 0, svgOrigin: `${sx} ${sy}` }, { scale: 1, rotation: 180, duration: .5, ease: 'back.out(3)' }, t + .15 + k * .05); }
      t += .7;
    });
    if (K.V.sub) { const s = K.el('vp-s', K.V.sub, { top: H * .86 + 'px', fontSize: (portrait ? 58 : 50) * S + 'px' }); tl.fromTo(s, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .3, ease: 'back.out(2)' }, t); }
""",
    dur=lambda d: round(.2 + len(_l(d, "words")[:4]) * .7 + 2.0, 2),
    examples={"wow": {"words": ["什么？！", "一句话", "剪完了"], "sub": "这也太省事了吧"}},
)

# ---------------------------------------------------------------- 5 种草卡片（马卡龙）
L["pastel-picks"] = dict(
    label="种草卡片", ref="马卡龙：粉彩卡片一张张弹进来，软投影、小闪光，像种草清单",
    vars=V(("title", "标题", "我离不开的 4 个小工具"),
           ("items", "卡片 JSON：[{icon, name, note?}] 2–6 张", [
               {"icon": "🧠", "name": "Claude", "note": "写稿搭子"}, {"icon": "🎬", "name": "剪映", "note": "最后精修"},
               {"icon": "📒", "name": "Obsidian", "note": "存灵感"}, {"icon": "🤖", "name": "Grok Bot", "note": "定时干活"}]),
           BG),
    css="""  .pp-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: #FFF3F6; background-image: radial-gradient(#FFD1DE 2px, transparent 2.6px); background-size: 34px 34px; }
  .pp-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #4A2A3A; }
  .pp-c { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .15em; font-weight: 900; color: #4A2A3A; border-radius: 1em; box-shadow: 0 .35em 0 rgba(74,42,58,.18); }
  .pp-c i { font-style: normal; font-size: 1.6em; line-height: 1; }
  .pp-c small { font-weight: 700; font-size: .58em; color: #8A5A70; }""",
    js="""
    const it = (K.parse(K.V.items) || []).slice(0, 6), n = it.length, cols = """ + PASTEL + """;
    const bg = K.el('pp-bg'); tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: .3 }, 0);
    const tt = K.el('pp-t', K.V.title || '', { top: H * (portrait ? .08 : .07) + 'px', fontSize: (portrait ? 76 : 66) * S + 'px' }); tl.fromTo(tt, { opacity: 0, y: -20 * S }, { opacity: 1, y: 0, duration: .4, ease: 'back.out(2)' }, .1);
    const cols_ = portrait ? 2 : Math.min(n, n > 4 ? 3 : n), rows = Math.ceil(n / cols_), top = H * (portrait ? .22 : .25), bot = H * .92, gw = W * .88, cw = gw / cols_, ch = Math.min((bot - top) / rows, cw * .9), x0 = (W - gw) / 2;
    it.forEach((x, i) => {
      const cx = x0 + (i % cols_) * cw, cy = top + Math.floor(i / cols_) * ch, t = .5 + i * .25, g = 18 * S;
      const c = K.el('pp-c', null, { left: cx + g + 'px', top: cy + g + 'px', width: cw - 2 * g + 'px', height: ch - 2 * g + 'px', background: cols[i % cols.length], fontSize: Math.min(ch * .17, (cw - 2 * g) / Math.max(4, [...(x.name || '')].length) * 1.1) + 'px' });
      c.innerHTML = `<i>${x.icon || '✿'}</i><span></span>${x.note ? '<small></small>' : ''}`; c.querySelector('span').textContent = x.name || ''; if (x.note) c.querySelector('small').textContent = x.note;
      tl.fromTo(c, { scale: 0, rotation: (i % 2 ? 8 : -8) }, { scale: 1, rotation: (i % 2 ? 2 : -2), duration: .45, ease: 'elastic.out(1, .5)' }, t);
      tl.to(c, { y: -8 * S, duration: .9, yoyo: true, repeat: 3, ease: 'sine.inOut' }, t + .5 + (i % 3) * .2);
      for (let k = 0; k < 2; k++) { const sx = cx + (k ? cw - g * 1.5 : g * 1.5), sy = cy + g * 1.5, r = 12 * S; const sp = K.el(null, '✦', { position: 'absolute', left: sx + 'px', top: sy + 'px', fontSize: 34 * S + 'px', color: '#FFFFFF', textShadow: '0 0 6px #FF8FB1' });
        tl.fromTo(sp, { scale: 0, opacity: 0 }, { scale: 1, opacity: 1, duration: .25, yoyo: true, repeat: 1 }, t + .4 + k * .15); }
    });
""",
    dur=lambda d: round(.5 + len(_l(d, "items")[:6]) * .25 + 2.6, 2),
    examples={"tools": {"title": "我离不开的 4 个小工具", "items": [
        {"icon": "🧠", "name": "Claude", "note": "写稿搭子"}, {"icon": "🎬", "name": "剪映", "note": "最后精修"},
        {"icon": "📒", "name": "Obsidian", "note": "存灵感"}, {"icon": "🤖", "name": "Grok Bot", "note": "定时干活"}]}},
)

# ---------------------------------------------------------------- 6 漫画定格分镜
L["manga-moment"] = dict(
    label="漫画分镜", ref="黑白漫画分格：一个瞬间拆成几格逐个出现，带速度线和拟声词",
    vars=V(("panels", "分格 JSON：[{text, sfx?}] 3–6 格，按顺序", [
               {"text": "凌晨两点，还在剪视频", "sfx": "哈——"}, {"text": "突然想起：工作台！", "sfx": "叮！"},
               {"text": "拖进去，点一下", "sfx": "咔"}, {"text": "草稿已生成", "sfx": "嗖——"}]),
           ("final", "最后一格大字（可空）", "睡觉！"),
           BG),
    css="""  .mm-p { position: absolute; background: #fff; border: 6px solid #111; overflow: hidden; }
  .mm-t { position: absolute; left: .5em; right: .5em; bottom: .4em; font-weight: 900; color: #111; background: #fff; border: 3px solid #111; border-radius: 1em; padding: .25em .6em; line-height: 1.25; }
  .mm-s { position: absolute; font-weight: 900; color: #111; white-space: nowrap; -webkit-text-stroke: .08em #fff; paint-order: stroke fill; font-style: italic; }
  .mm-f { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: #111; }""",
    js="""
    const ps = (K.parse(K.V.panels) || []).slice(0, 6), n = ps.length + (K.V.final ? 1 : 0);
    const bg = K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#F2F0EA');
    // 分格：横版 3 列，竖版 2 列，格子略倾斜
    const cols = portrait ? 2 : Math.min(3, Math.ceil(n / 2)), rows = Math.ceil(n / cols), m = 26 * S, gw = (W - m * (cols + 1)) / cols, gh = (H - m * (rows + 1)) / rows;
    const all = ps.concat(K.V.final ? [{ final: true, text: K.V.final }] : []);
    all.forEach((p, i) => {
      const x = m + (i % cols) * (gw + m), y = m + Math.floor(i / cols) * (gh + m), t = .3 + i * .7;
      const box = K.el('mm-p', null, { left: x + 'px', top: y + 'px', width: gw + 'px', height: gh + 'px', transform: `skewX(${(i % 2 ? 1 : -1) * 2}deg)` });
      // 速度线 / 集中线
      const svgNS = 'http://www.w3.org/2000/svg', sv = document.createElementNS(svgNS, 'svg'); sv.setAttribute('width', gw); sv.setAttribute('height', gh); sv.style.position = 'absolute'; sv.style.left = 0; sv.style.top = 0; box.appendChild(sv);
      for (let k = 0; k < 40; k++) { const a = k / 40 * Math.PI * 2, r0 = Math.min(gw, gh) * (.18 + .12 * K.rnd()), r1 = Math.max(gw, gh); const l = document.createElementNS(svgNS, 'path');
        l.setAttribute('d', `M ${gw / 2 + Math.cos(a) * r0} ${gh * .42 + Math.sin(a) * r0} L ${gw / 2 + Math.cos(a) * r1} ${gh * .42 + Math.sin(a) * r1}`); l.setAttribute('stroke', '#111'); l.setAttribute('stroke-width', (1 + 3 * K.rnd()) * S); l.setAttribute('opacity', p.final ? .9 : .35); sv.appendChild(l); }
      if (p.final) { const f = K.el('mm-f', p.text, { left: 0, top: 0, width: '100%', height: '100%', fontSize: Math.min(gh * .4, gw / Math.max(2, [...p.text].length) * .9) + 'px' }, box); f.style.position = 'absolute'; }
      else { const tx = K.el('mm-t', p.text || '', { fontSize: Math.min(gh * .1, (portrait ? 40 : 34) * S) + 'px' }, box); tx.style.position = 'absolute'; }
      if (p.sfx) { const s = K.el('mm-s', p.sfx, { left: x + gw * .12 + 'px', top: y + gh * .12 + 'px', fontSize: Math.min(gh * .2, (portrait ? 80 : 70) * S) + 'px', transform: 'rotate(-10deg)' }); tl.fromTo(s, { scale: 2, opacity: 0 }, { scale: 1, opacity: 1, duration: .2, ease: 'power4.in' }, t + .3); }
      tl.fromTo(box, { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .2, ease: 'power3.out' }, t);
      if (p.final) tl.fromTo(box, { x: -8 * S }, { x: 8 * S, duration: .05, repeat: 7, yoyo: true }, t + .2);
    });
""",
    dur=lambda d: round(.3 + (len(_l(d, "panels")[:6]) + (1 if d.get("final") else 0)) * .7 + 1.8, 2),
    examples={"night": {"panels": [
        {"text": "凌晨两点，还在剪视频", "sfx": "哈——"}, {"text": "突然想起：工作台！", "sfx": "叮！"},
        {"text": "拖进去，点一下", "sfx": "咔"}, {"text": "草稿已生成", "sfx": "嗖——"}], "final": "睡觉！"}},
)

# ---------------------------------------------------------------- 7 老科普片（50s 卡通）
L["retro-lesson"] = dict(
    label="老科普小课堂", ref="50s 卡通：老科普片的星芒背景转起来，旁白卡 + 弹跳箭头讲一个知识点",
    vars=V(("kicker", "片头小字", "知识小课堂"),
           ("title", "这节讲什么", "为什么 AI 会一本正经地胡说"),
           ("points", "要点 JSON：[\"…\"] 2–4 条", ["它在猜下一个字", "猜得像，不等于对", "给它资料，它就少猜"]),
           BG),
    css="""  .rl-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: #F6E7C8; overflow: hidden; }
  .rl-k { position: absolute; font-weight: 900; color: #FFF6E0; background: #D9572B; padding: .1em .7em; border-radius: 2em; letter-spacing: .15em; white-space: nowrap; }
  .rl-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #2E3A3A; }
  .rl-p { position: absolute; display: flex; align-items: center; gap: .5em; font-weight: 800; color: #2E3A3A; background: #FFF6E0; border: 4px solid #2E3A3A; border-radius: .6em; padding: .3em .7em; white-space: nowrap; box-shadow: .18em .18em 0 #2E3A3A; }
  .rl-p b { display: inline-flex; align-items: center; justify-content: center; width: 1.5em; height: 1.5em; border-radius: 50%; background: #5FB7A3; color: #fff; }""",
    js="""
    const pts = (K.parse(K.V.points) || []).slice(0, 4);
    const bg = K.el('rl-bg'); tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: .2 }, 0);
    // 星芒：24 条放射色块，慢慢转
    const R = Math.hypot(W, H), cx = W / 2, cy = H * .38, ray = SV('g');
    for (let k = 0; k < 24; k++) { const a0 = k / 24 * Math.PI * 2, a1 = a0 + Math.PI / 24; const p = K.path(`M ${cx} ${cy} L ${cx + Math.cos(a0) * R} ${cy + Math.sin(a0) * R} L ${cx + Math.cos(a1) * R} ${cy + Math.sin(a1) * R} Z`, null, 0, k % 2 ? '#F1D9A8' : '#F6E7C8', ray); }
    document.getElementById('ink').appendChild(ray);
    const bgr = K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#F6E7C8'); document.getElementById('ink').insertBefore(bgr, ray);
    bg.remove();
    tl.fromTo(ray, { rotation: 0, svgOrigin: `${cx} ${cy}` }, { rotation: 40, duration: 8, ease: 'none' }, 0);
    // 中间圆牌 + 片头字
    const r = Math.min(W, H) * (portrait ? .26 : .2), badge = K.path(K.roughEllipse(cx, cy, r, r, 0), '#2E3A3A', 6 * S, '#5FB7A3');
    tl.fromTo(badge, { scale: 0, svgOrigin: `${cx} ${cy}` }, { scale: 1, duration: .5, ease: 'back.out(2)' }, .2);
    const k = K.el('rl-k', K.V.kicker || '', { fontSize: (portrait ? 40 : 34) * S + 'px' }); k.style.left = cx - k.offsetWidth / 2 + 'px'; k.style.top = cy - k.offsetHeight / 2 + 'px';
    tl.fromTo(k, { scale: 0 }, { scale: 1, duration: .35, ease: 'back.out(3)' }, .5);
    const t0 = 1.2, tt = K.el('rl-t', K.V.title || '', { top: cy + r + 30 * S + 'px', fontSize: Math.min(W * .9 / Math.max(6, [...(K.V.title || '')].length), (portrait ? 64 : 58) * S) + 'px' });
    tl.fromTo(tt, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, t0);
    // 要点卡 + 弹跳箭头
    const fs = (portrait ? 40 : 36) * S, py0 = cy + r + 30 * S + fs * 2.2;
    pts.forEach((p, i) => {
      const e = K.el('rl-p', null, { fontSize: fs + 'px' }); e.innerHTML = `<b>${i + 1}</b>`; e.appendChild(document.createTextNode(p));
      const y = py0 + i * fs * 2.1; e.style.left = cx - e.offsetWidth / 2 + 'px'; e.style.top = y + 'px';
      const t = t0 + .6 + i * .7; tl.fromTo(e, { opacity: 0, scale: .6, rotation: -4 }, { opacity: 1, scale: 1, rotation: 0, duration: .4, ease: 'back.out(2.5)' }, t);
      const ar = K.el(null, '👉', { position: 'absolute', left: cx - e.offsetWidth / 2 - fs * 1.8 + 'px', top: y + 'px', fontSize: fs * 1.2 + 'px' });
      tl.set(ar, { opacity: 0 }, 0); tl.set(ar, { opacity: 1 }, t + .2); tl.to(ar, { x: 14 * S, duration: .18, yoyo: true, repeat: 3 }, t + .2); if (i < pts.length - 1) tl.set(ar, { opacity: 0 }, t + .7);
    });
""",
    dur=lambda d: round(1.2 + .6 + len(_l(d, "points")[:4]) * .7 + 2.0, 2),
    examples={"hallu": {"kicker": "知识小课堂", "title": "为什么 AI 会一本正经地胡说", "points": ["它在猜下一个字", "猜得像，不等于对", "给它资料，它就少猜"]}},
)

# ---------------------------------------------------------------- 8 橡皮管小人举牌
L["rubber-sign"] = dict(
    label="弹跳小人举牌", ref="1930s 橡皮管卡通：一个面条手臂的小东西蹦着出场，举起牌子说话",
    vars=V(("sign", "牌子上的字", "别再手动剪了！"),
           ("say", "气泡里的话（可空）", "听我的～"),
           ("body", "小人的样子：cup（咖啡杯）/ blob（团子）", "cup"),
           BG),
    css="""  .rs-sign { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: #1A1A1A; background: #FFF8E6; border: 6px solid #1A1A1A; border-radius: .3em; line-height: 1.2; }
  .rs-say { position: absolute; font-weight: 900; color: #1A1A1A; background: #fff; border: 5px solid #1A1A1A; border-radius: 1em; padding: .3em .8em; white-space: nowrap; }""",
    js="""
    const ink = '#1A1A1A', cup = (K.V.body || 'cup') !== 'blob';
    const cx = W / 2, base = H * (portrait ? .82 : .86), bw = Math.min(W, H) * (portrait ? .3 : .22), bh = bw * (cup ? 1.05 : .9);
    const g = SV('g'); document.getElementById('ink').appendChild(g);
    // 身体
    if (cup) { K.path(`M ${cx - bw / 2} ${base - bh} L ${cx + bw / 2} ${base - bh} L ${cx + bw * .4} ${base} L ${cx - bw * .4} ${base} Z`, ink, 7 * S, '#FFFFFF', g);
      K.path(`M ${cx + bw * .47} ${base - bh * .75} q ${bw * .3} ${bh * .05} ${bw * .2} ${bh * .35} q -${bw * .05} ${bh * .12} -${bw * .26} ${bh * .1}`, ink, 7 * S, null, g).setAttribute('fill', 'none');
      K.path(`M ${cx - bw / 2} ${base - bh} L ${cx + bw / 2} ${base - bh}`, ink, 10 * S, null, g); }
    else K.path(K.roughEllipse(cx, base - bh / 2, bw / 2, bh / 2, 0), ink, 7 * S, '#FFFFFF', g);
    // 脸：大眼睛 + 笑
    [-1, 1].forEach((s) => { K.path(K.roughEllipse(cx + s * bw * .16, base - bh * .62, bw * .09, bw * .13, 0), ink, 4 * S, '#fff', g); K.path(K.roughEllipse(cx + s * bw * .16 + bw * .02, base - bh * .58, bw * .04, bw * .07, 0), null, 0, ink, g); });
    K.path(`M ${cx - bw * .15} ${base - bh * .35} Q ${cx} ${base - bh * .2} ${cx + bw * .15} ${base - bh * .35}`, ink, 5 * S, null, g).setAttribute('fill', 'none');
    // 面条腿
    const legs = [-1, 1].map((s) => { const p = K.path(`M ${cx + s * bw * .2} ${base} Q ${cx + s * bw * .35} ${base + 30 * S} ${cx + s * bw * .3} ${base + 50 * S}`, ink, 8 * S, null, g); p.setAttribute('fill', 'none'); return p; });
    [-1, 1].forEach((s) => K.path(K.roughEllipse(cx + s * bw * .35, base + 54 * S, bw * .12, bw * .06, 0), null, 0, ink, g));
    // 面条手臂 + 牌子（举过头顶）
    const sw = Math.min(W * .8, bw * 3.4), sh = sw * .36, sy = base - bh - sh - bw * .7;
    const arms = [-1, 1].map((s) => { const p = K.path(`M ${cx + s * bw * .45} ${base - bh * .5} C ${cx + s * bw * .9} ${base - bh * .7}, ${cx + s * bw * .7} ${sy + sh}, ${cx + s * sw * .3} ${sy + sh}`, ink, 8 * S, null, g); p.setAttribute('fill', 'none'); return p; });
    const sign = K.el('rs-sign', K.V.sign || '', { left: cx - sw / 2 + 'px', top: sy + 'px', width: sw + 'px', height: sh + 'px', fontSize: Math.min(sh * .4, sw / Math.max(3, [...(K.V.sign || '')].length) * .95) + 'px' });
    // 出场：从底下蹦上来，弹两下（挤压拉伸）
    tl.fromTo(g, { y: H * .6 }, { y: 0, duration: .5, ease: 'back.out(1.6)' }, .2);
    tl.to(g, { scaleY: .85, scaleX: 1.12, svgOrigin: `${cx} ${base + 50 * S}`, duration: .1, yoyo: true, repeat: 1 }, .7);
    tl.fromTo(sign, { y: -H * .6, rotation: -15 }, { y: 0, rotation: -3, duration: .5, ease: 'bounce.out' }, .8);
    tl.to(g, { y: -24 * S, duration: .22, yoyo: true, repeat: 7, ease: 'sine.inOut' }, 1.4);
    tl.to(sign, { y: -24 * S, rotation: 3, duration: .22, yoyo: true, repeat: 7, ease: 'sine.inOut' }, 1.4);
    if (K.V.say) { const b = K.el('rs-say', K.V.say, { fontSize: (portrait ? 44 : 38) * S + 'px' }); b.style.left = Math.min(W - b.offsetWidth - 20 * S, cx + bw * .6) + 'px'; b.style.top = base - bh - b.offsetHeight * .2 + 'px';
      tl.fromTo(b, { scale: 0, transformOrigin: '0% 100%' }, { scale: 1, duration: .3, ease: 'back.out(3)' }, 1.5); }
""",
    dur=lambda d: 4.6,
    examples={"stop": {"sign": "别再手动剪了！", "say": "听我的～", "body": "cup"}},
)

# ---------------------------------------------------------------- 9 传送门平行宇宙
L["portal-worlds"] = dict(
    label="传送门穿越", ref="科幻情景喜剧卡通：绿色传送门打开，穿过一个又一个越来越离谱的平行宇宙",
    vars=V(("title", "标题（可空）", "如果你不用 AI 剪辑……"),
           ("worlds", "宇宙 JSON：[\"…\"] 2–5 个，越来越离谱", ["一条视频剪 3 天", "字幕一个字一个字敲", "剪完发现忘了开麦"]),
           ("final", "最后回到的宇宙", "这个宇宙：一句话出草稿"),
           BG),
    css="""  .pw-w { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: #fff; border-radius: 50%; line-height: 1.25; padding: 0 1.2em; }
  .pw-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--ink); }
  .pw-n { position: absolute; font-weight: 900; color: #7CFF6B; white-space: nowrap; font-family: 'SF Mono', Menlo, monospace; text-shadow: 0 0 6px #1F8A2E; }""",
    js="""
    const ws = (K.parse(K.V.worlds) || []).slice(0, 5).concat(K.V.final ? [K.V.final] : []), n = ws.length;
    const tt = K.el('pw-t', K.V.title || '', { top: H * .06 + 'px', fontSize: (portrait ? 64 : 56) * S + 'px' }); tl.fromTo(tt, { opacity: 0 }, { opacity: 1, duration: .3 }, .1);
    const cx = W / 2, cy = H * .52, R = Math.min(W, H) * (portrait ? .4 : .36);
    const skies = ['#5B2A86', '#B8336A', '#2A6F97', '#8A5A00', '#3A3A3A', '#1F8A2E'];
    // 传送门：绿色漩涡 = 多层旋转的弧
    const ring = SV('g'); document.getElementById('ink').appendChild(ring);
    for (let k = 0; k < 7; k++) { const r = R * (1.02 - k * .08); const p = K.path(`M ${cx + r} ${cy} A ${r} ${r * 1.15} 0 1 1 ${cx - r * .7} ${cy - r * .8}`, k % 2 ? '#7CFF6B' : '#2EC24A', (10 - k) * S, null, ring); p.setAttribute('fill', 'none'); }
    tl.fromTo(ring, { scale: 0, rotation: 0, svgOrigin: `${cx} ${cy}` }, { scale: 1, rotation: 720 * 3, duration: 1.2 + n * 1.4, ease: 'none' }, .4);
    tl.fromTo(ring, { scale: 0 }, { scale: 1, duration: .5, ease: 'back.out(2)' }, .4);
    let t = .9;
    ws.forEach((w, i) => {
      const last = i === n - 1 && !!K.V.final, e = K.el('pw-w', w, { left: cx - R * .88 + 'px', top: cy - R * .88 * 1.1 + 'px', width: R * 1.76 + 'px', height: R * 1.76 * 1.1 + 'px', fontSize: Math.min(R * .2, R * 1.4 / Math.max(4, [...w].length) * 1.6) + 'px', background: last ? '#1F8A2E' : skies[i % skies.length] });
      const lb = K.el('pw-n', last ? 'C-137 ✓' : `宇宙 #${(i + 1) * 31 + 7}`, { fontSize: (portrait ? 36 : 30) * S + 'px' }); lb.style.left = cx - lb.offsetWidth / 2 + 'px'; lb.style.top = cy - R * 1.15 * 1.1 - lb.offsetHeight + 'px';
      tl.fromTo(e, { scale: 0, rotation: 90, opacity: 1 }, { scale: 1, rotation: 0, duration: .45, ease: 'power3.out' }, t);
      tl.fromTo(lb, { opacity: 0 }, { opacity: 1, duration: .15 }, t + .2);
      if (!(i === n - 1)) { tl.to(e, { scale: 3, opacity: 0, duration: .4, ease: 'power2.in' }, t + 1.1); tl.to(lb, { opacity: 0, duration: .1 }, t + 1.1); }
      t += 1.4;
    });
""",
    dur=lambda d: round(.9 + (len(_l(d, "worlds")[:5]) + (1 if d.get("final") else 0)) * 1.4 + 1.2, 2),
    examples={"noai": {"title": "如果你不用 AI 剪辑……", "worlds": ["一条视频剪 3 天", "字幕一个字一个字敲", "剪完发现忘了开麦"], "final": "这个宇宙：一句话出草稿"}},
)

# ---------------------------------------------------------------- 10 贴纸拍板
L["sticker-slap"] = dict(
    label="贴纸拍上来", ref="贴纸讲解：一张张白边贴纸「啪」地拍在板上，带一点歪、一点掀角",
    vars=V(("title", "标题（可空）", "一个好开头的 3 个零件"),
           ("stickers", "贴纸 JSON：[{icon, text}] 2–6 张", [{"icon": "❓", "text": "抛问题"}, {"icon": "🔥", "text": "给反差"}, {"icon": "🎁", "text": "许好处"}]),
           ("center", "中间大字（可空）", "前 3 秒"),
           BG),
    css="""  .sl-s { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .1em; font-weight: 900; color: var(--ink); background: #fff; border: .12em solid #fff; border-radius: .7em; box-shadow: 0 0 0 .07em var(--ink), .1em .18em .25em rgba(0,0,0,.25); }
  .sl-s i { font-style: normal; font-size: 1.7em; line-height: 1; }
  .sl-c { position: absolute; font-weight: 900; color: var(--pen-red); white-space: nowrap; }""",
    js="""
    const st = (K.parse(K.V.stickers) || []).slice(0, 6), n = st.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .05) + 30 * S, bot = H * .94, cy = (top + bot) / 2, cx = W / 2;
    if (K.V.center) { const c = K.el('sl-c', K.V.center, { fontSize: (portrait ? 110 : 120) * S + 'px' }); c.style.left = cx - c.offsetWidth / 2 + 'px'; c.style.top = cy - c.offsetHeight / 2 + 'px'; tl.fromTo(c, { opacity: 0, scale: .7 }, { opacity: 1, scale: 1, duration: .4, ease: 'back.out(2)' }, .4); }
    const R = Math.min(W * .36, (bot - top) * .36), sz = Math.min(R * .95, (portrait ? 300 : 280) * S);
    st.forEach((s, i) => {
      const a = -Math.PI / 2 + i / n * Math.PI * 2, x = cx + Math.cos(a) * R * (portrait ? 1.05 : 1.6), y = cy + Math.sin(a) * R, rot = (K.rnd() - .5) * 18, t = .7 + i * .45;
      const e = K.el('sl-s', null, { left: x - sz / 2 + 'px', top: y - sz * .4 + 'px', width: sz + 'px', height: sz * .8 + 'px', fontSize: Math.min(sz * .15, sz * .8 / Math.max(3, [...(s.text || '')].length) * 1.2) + 'px' });
      e.innerHTML = `<i>${s.icon || '★'}</i><span></span>`; e.querySelector('span').textContent = s.text || '';
      tl.fromTo(e, { scale: 1.8, opacity: 0, rotation: rot - 25 }, { scale: 1, opacity: 1, rotation: rot, duration: .22, ease: 'power4.in' }, t);
      tl.to(e, { scale: .94, duration: .06, yoyo: true, repeat: 1 }, t + .22);
    });
""",
    dur=lambda d: round(.7 + len(_l(d, "stickers")[:6]) * .45 + 2.2, 2),
    examples={"hook": {"title": "一个好开头的 3 个零件", "stickers": [{"icon": "❓", "text": "抛问题"}, {"icon": "🔥", "text": "给反差"}, {"icon": "🎁", "text": "许好处"}], "center": "前 3 秒"}},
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
