#!/usr/bin/env python3
"""第十六批版式（12-04 晚）：立体微缩 / 2.5D 像素 / 发光线条 11 个。
12-04：这几类风格靠动作和空间感成立，是版式。原风格包已下架，这里按各自的动画手法原创实现。
方向参考：Lemo-Opuscar / mg-styles-15 的风格名和一句话简介（MIT 数据）；代码全部 OneDraft 自写。
运行：python3 motion/tools/_gen_batch16.py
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


TXT = """  .f-lab { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; }
  .f-sub { position: absolute; font-weight: 700; color: var(--ink-soft); white-space: nowrap; }
  .f-note { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--ink); }"""
BRICK = "['#E5372B', '#2F6FE0', '#F5C518', '#2BA84A', '#F28C28', '#8E44AD']"

# ---------------------------------------------------------------- 1 积木搭建
L["brick-stack"] = dict(
    label="积木搭起来", ref="积木玩具：一块块带凸点的积木从上面落下，搭成一座塔",
    vars=V(("title", "标题（可空）", "一个账号是怎么搭起来的"),
           ("blocks", "积木 JSON：从下往上 [\"…\"] 2–7 块", ["选定赛道", "固定栏目", "稳定更新", "沉淀模板", "做成产品"]),
           ("top", "塔顶小旗（可空）", "🚩 起号成功"),
           BG),
    css=TXT + """
  .bk-l { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: #fff; text-shadow: 0 2px 0 rgba(0,0,0,.25); white-space: nowrap; }""",
    js="""
    const bs = (K.parse(K.V.blocks) || []).slice(0, 7), n = bs.length, cols = """ + BRICK + """;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 80 * S, bot = H * .9, bh = Math.min((bot - top) / (n + .6), 110 * S), stud = bh * .22;
    const bwMax = W * (portrait ? .8 : .5), fs = Math.min(bh * .4, (portrait ? 46 : 40) * S);
    let t = .5;
    bs.forEach((b, i) => {
      const w = bwMax * (1 - i * .07), x = (W - w) / 2 + (i % 2 ? 1 : -1) * W * .015, y = bot - (i + 1) * bh, col = cols[i % cols.length];
      const g = SV('g'); document.getElementById('ink').appendChild(g);
      K.path(K.shape(x, y, w, bh, 6 * S), '#1A1A1A', 3 * S, col, g);
      K.path(`M ${x + 6 * S} ${y + bh - 8 * S} L ${x + w - 6 * S} ${y + bh - 8 * S}`, 'rgba(0,0,0,.2)', 6 * S, null, g);
      const ns = Math.max(2, Math.round(w / (bh * 1.1)));
      for (let k = 0; k < ns; k++) { const sx = x + w * (k + .5) / ns; K.path(K.shape(sx - stud * 1.3, y - stud, stud * 2.6, stud + 3 * S, 4 * S), '#1A1A1A', 3 * S, col, g); }
      const lb = K.el('bk-l', b, { left: x + 'px', top: y + 'px', width: w + 'px', height: bh + 'px', fontSize: fs + 'px' });
      tl.fromTo([g, lb], { y: -H * .9, opacity: 1 }, { y: 0, duration: .45, ease: 'bounce.out' }, t);
      tl.set([g, lb], { opacity: 0 }, 0); tl.set([g, lb], { opacity: 1 }, t);
      t += .45;
    });
    if (K.V.top) { const f = K.el('f-lab', K.V.top, { fontSize: (portrait ? 54 : 48) * S + 'px' }); f.style.left = W / 2 - f.offsetWidth / 2 + 'px'; f.style.top = bot - n * bh - stud - f.offsetHeight - 10 * S + 'px';
      tl.fromTo(f, { opacity: 0, y: 30 * S, scale: .6 }, { opacity: 1, y: 0, scale: 1, duration: .4, ease: 'back.out(2.5)' }, t + .2); }
""",
    dur=lambda d: round(.5 + len(_l(d, "blocks")[:7]) * .45 + 2.2, 2),
    examples={"account": {"title": "一个账号是怎么搭起来的", "blocks": ["选定赛道", "固定栏目", "稳定更新", "沉淀模板", "做成产品"], "top": "🚩 起号成功"}},
)

# ---------------------------------------------------------------- 2 玻璃质感产品
L["glass-hero"] = dict(
    label="玻璃产品展示", ref="玻璃质感产品：一块磨砂玻璃卡片悬浮，光泽扫过，卖点从四周浮出来",
    vars=V(("name", "产品名", "OneDraft"),
           ("tagline", "一句话（可空）", "一句话，出一条剪映草稿"),
           ("features", "卖点 JSON：[\"…\"] 2–6 个", ["自动粗剪", "101 个版式", "一键包装", "推到剪映"]),
           BG),
    css="""  .gh-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: radial-gradient(circle at 30% 20%, #C9D8FF, transparent 50%), radial-gradient(circle at 80% 80%, #FFC9E6, transparent 50%), #EEF1F8; }
  .gh-card { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; border-radius: .5em; background: rgba(255,255,255,.45); border: 2px solid rgba(255,255,255,.9); box-shadow: 0 1.2em 2.4em rgba(60,70,120,.25), inset 0 0 0 1px rgba(255,255,255,.6); backdrop-filter: blur(12px); overflow: hidden; }
  .gh-n { font-weight: 900; color: #1E2240; letter-spacing: .02em; }
  .gh-t { font-weight: 700; color: #5A6185; font-size: .32em; margin-top: .3em; }
  .gh-sh { position: absolute; top: -20%; left: 0; width: 40%; height: 140%; background: linear-gradient(105deg, transparent, rgba(255,255,255,.85), transparent); }
  .gh-f { position: absolute; font-weight: 800; color: #1E2240; background: rgba(255,255,255,.7); border: 2px solid #fff; border-radius: 2em; padding: .3em .9em; white-space: nowrap; box-shadow: 0 .4em 1em rgba(60,70,120,.18); }""",
    js="""
    const fs_ = (K.parse(K.V.features) || []).slice(0, 6), n = fs_.length;
    const bg = K.el('gh-bg'); tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: .3 }, 0);
    const cw = W * (portrait ? .74 : .42), ch = cw * .6, cx = W / 2, cy = H * .46;
    const card = K.el('gh-card', null, { left: cx - cw / 2 + 'px', top: cy - ch / 2 + 'px', width: cw + 'px', height: ch + 'px', fontSize: Math.min(ch * .3, cw / Math.max(4, [...(K.V.name || '')].length) * 1.2) + 'px' });
    card.innerHTML = '<div class="gh-sh"></div><div class="gh-n"></div>' + (K.V.tagline ? '<div class="gh-t"></div>' : '');
    card.querySelector('.gh-n').textContent = K.V.name || ''; if (K.V.tagline) card.querySelector('.gh-t').textContent = K.V.tagline;
    tl.fromTo(card, { opacity: 0, y: 60 * S, rotationX: 25, transformPerspective: 900 }, { opacity: 1, y: 0, rotationX: 0, duration: .8, ease: 'power3.out' }, .2);
    tl.fromTo(card.querySelector('.gh-sh'), { x: -cw * .6 }, { x: cw * 1.6, duration: 1.1, ease: 'power2.inOut', repeat: 2, repeatDelay: 1.2 }, .8);
    tl.to(card, { y: -14 * S, duration: 1.4, yoyo: true, repeat: 3, ease: 'sine.inOut' }, 1.0);
    const fs = (portrait ? 38 : 32) * S;
    fs_.forEach((f, i) => {
      const a = -Math.PI / 2 + (i + .5) / n * Math.PI * 2, rx = portrait ? W * .36 : cw * .8, ry = portrait ? ch * 1.3 : ch * .95;
      const e = K.el('gh-f', f, { fontSize: fs + 'px' }); e.style.left = Math.max(10 * S, Math.min(W - e.offsetWidth - 10 * S, cx + Math.cos(a) * rx - e.offsetWidth / 2)) + 'px'; e.style.top = cy + Math.sin(a) * ry - e.offsetHeight / 2 + 'px';
      tl.fromTo(e, { opacity: 0, scale: .6, x: -Math.cos(a) * 60 * S, y: -Math.sin(a) * 60 * S }, { opacity: 1, scale: 1, x: 0, y: 0, duration: .5, ease: 'back.out(2)' }, 1.2 + i * .25);
      tl.to(e, { y: (i % 2 ? 1 : -1) * 8 * S, duration: 1.1, yoyo: true, repeat: 2, ease: 'sine.inOut' }, 1.8 + i * .25);
    });
""",
    dur=lambda d: round(1.2 + len(_l(d, "features")[:6]) * .25 + 2.6, 2),
    examples={"od": {"name": "OneDraft", "tagline": "一句话，出一条剪映草稿", "features": ["自动粗剪", "101 个版式", "一键包装", "推到剪映"]}},
)

# ---------------------------------------------------------------- 3 等距小人场景
L["iso-crowd"] = dict(
    label="等距小人场景", ref="等距小人场景：一块等距地板上，小人一个个走进来站到自己的位置",
    vars=V(("title", "标题（可空）", "一个人的公司，其实有 5 个岗位"),
           ("people", "小人 JSON：[{label, color?}] 2–8 个", [{"label": "选题"}, {"label": "编剧"}, {"label": "剪辑"}, {"label": "运营"}, {"label": "客服"}]),
           ("center", "地板中间的字（可空）", "全是你"),
           BG),
    css=TXT + """
  .ic-l { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; background: var(--card); border: 2px solid var(--ink); border-radius: .4em; padding: .05em .45em; }
  .ic-c { position: absolute; font-weight: 900; color: var(--pen-red); white-space: nowrap; }""",
    js="""
    const ps = (K.parse(K.V.people) || []).slice(0, 8), n = ps.length, cols = """ + BRICK + """;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const cx = W / 2, cy = H * (portrait ? .55 : .58), fw = Math.min(W * (portrait ? .9 : .6), H * 1.1), fh = fw * .5;
    const floor = K.path(`M ${cx} ${cy - fh / 2} L ${cx + fw / 2} ${cy} L ${cx} ${cy + fh / 2} L ${cx - fw / 2} ${cy} Z`, C('--ink'), 3 * S, C('--card'));
    const side1 = K.path(`M ${cx - fw / 2} ${cy} L ${cx} ${cy + fh / 2} L ${cx} ${cy + fh / 2 + 24 * S} L ${cx - fw / 2} ${cy + 24 * S} Z`, C('--ink'), 3 * S, C('--ink-soft')); side1.setAttribute('fill-opacity', .5);
    const side2 = K.path(`M ${cx + fw / 2} ${cy} L ${cx} ${cy + fh / 2} L ${cx} ${cy + fh / 2 + 24 * S} L ${cx + fw / 2} ${cy + 24 * S} Z`, C('--ink'), 3 * S, C('--ink-soft')); side2.setAttribute('fill-opacity', .3);
    for (let k = 1; k < 4; k++) { const f = k / 4; K.path(`M ${cx - fw / 2 + fw / 2 * f} ${cy - fh / 2 * f} L ${cx + fw / 2 * f} ${cy + fh / 2 - fh / 2 * f}`, C('--ink-soft'), 1.5 * S).setAttribute('opacity', .3); K.path(`M ${cx + fw / 2 - fw / 2 * f} ${cy - fh / 2 * f} L ${cx - fw / 2 * f} ${cy + fh / 2 - fh / 2 * f}`, C('--ink-soft'), 1.5 * S).setAttribute('opacity', .3); }
    tl.fromTo([floor, side1, side2], { opacity: 0, y: 40 * S }, { opacity: 1, y: 0, duration: .5 }, .3);
    if (K.V.center) { const c = K.el('ic-c', K.V.center, { fontSize: (portrait ? 60 : 54) * S + 'px' }); c.style.left = cx - c.offsetWidth / 2 + 'px'; c.style.top = cy - c.offsetHeight / 2 + 'px'; tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .4 }, 1.0 + n * .35); }
    const ph = Math.min(fh * .32, 120 * S), fs = (portrait ? 30 : 26) * S;
    ps.forEach((p, i) => {
      const a = -Math.PI / 2 + i / n * Math.PI * 2, px = cx + Math.cos(a) * fw * .3, py = cy + Math.sin(a) * fh * .3, col = p.color || cols[i % cols.length];
      const g = SV('g'); document.getElementById('ink').appendChild(g);
      K.path(K.roughEllipse(px, py, ph * .22, ph * .08, 0), null, 0, 'rgba(0,0,0,.2)', g);
      K.path(`M ${px - ph * .16} ${py} L ${px - ph * .16} ${py - ph * .55} Q ${px} ${py - ph * .72} ${px + ph * .16} ${py - ph * .55} L ${px + ph * .16} ${py} Z`, C('--ink'), 2.5 * S, col, g);
      K.path(K.roughEllipse(px, py - ph * .82, ph * .15, ph * .15, 0), C('--ink'), 2.5 * S, '#FFE0C2', g);
      const lb = K.el('ic-l', p.label || '', { fontSize: fs + 'px' }); lb.style.left = px - lb.offsetWidth / 2 + 'px'; lb.style.top = py - ph - lb.offsetHeight - 6 * S + 'px';
      const t = .8 + i * .35, from = { x: Math.cos(a) * W * .5, y: Math.sin(a) * H * .2, opacity: 1 };
      tl.fromTo(g, from, { x: 0, y: 0, duration: .5, ease: 'power2.out' }, t); tl.set(g, { opacity: 0 }, 0); tl.set(g, { opacity: 1 }, t);
      tl.to(g, { y: -6 * S, duration: .12, yoyo: true, repeat: 3 }, t); tl.fromTo(lb, { opacity: 0, y: 10 * S }, { opacity: 1, y: 0, duration: .25 }, t + .45);
    });
""",
    dur=lambda d: round(1.0 + len(_l(d, "people")[:8]) * .35 + 2.2, 2),
    examples={"opc": {"title": "一个人的公司，其实有 5 个岗位", "people": [{"label": "选题"}, {"label": "编剧"}, {"label": "剪辑"}, {"label": "运营"}, {"label": "客服"}], "center": "全是你"}},
)

# ---------------------------------------------------------------- 4 纸片立体书
L["popup-book"] = dict(
    label="立体书翻开", ref="纸片立体书：书页翻开，纸片一层层立起来，最后一层是结论",
    vars=V(("title", "标题（可空）", "做一条视频，像搭一本立体书"),
           ("layers", "立起来的纸片 JSON：从后往前 [\"…\"] 2–5 层", ["背景：选题", "中景：文案", "前景：画面"]),
           ("final", "最前面的小牌子（可空）", "翻开就是一条视频"),
           BG),
    css=TXT + """
  .pb-l { position: absolute; display: flex; align-items: flex-start; justify-content: center; padding-top: .4em; font-weight: 900; color: var(--ink); border: 3px solid var(--ink); border-bottom: none; border-radius: .6em .6em 0 0; }""",
    js="""
    const ls = (K.parse(K.V.layers) || []).slice(0, 5), n = ls.length, cols = ['#B9D7F0', '#F7D9A6', '#C9E6C2', '#F2C2C9', '#E0D2F2'];
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const cx = W / 2, by = H * (portrait ? .72 : .76), bw = W * (portrait ? .9 : .62), bh = H * (portrait ? .08 : .1);
    // 书：两页从合拢翻开成平
    const left = K.path(`M ${cx} ${by} L ${cx - bw / 2} ${by + bh * .3} L ${cx - bw / 2} ${by + bh} L ${cx} ${by + bh * .7} Z`, C('--ink'), 3 * S, C('--card'));
    const right = K.path(`M ${cx} ${by} L ${cx + bw / 2} ${by + bh * .3} L ${cx + bw / 2} ${by + bh} L ${cx} ${by + bh * .7} Z`, C('--ink'), 3 * S, C('--card'));
    tl.fromTo(left, { scaleX: 0, svgOrigin: `${cx} ${by}` }, { scaleX: 1, duration: .6, ease: 'power2.out' }, .3);
    tl.fromTo(right, { scaleX: 0, svgOrigin: `${cx} ${by}` }, { scaleX: 1, duration: .6, ease: 'power2.out' }, .3);
    const maxH = by - (K.V.title ? T.bottom + 30 * S : H * .08), fs = (portrait ? 40 : 36) * S;
    ls.forEach((l, i) => {
      const f = 1 - i * .16, w = bw * .8 * f, h = maxH * (1 - i * .18), x = cx - w / 2, y = by + bh * .35 - h + i * bh * .12;
      const e = K.el('pb-l', l, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px', background: cols[i % cols.length], fontSize: fs + 'px', transformOrigin: '50% 100%' });
      tl.fromTo(e, { rotationX: -90, transformPerspective: 900 }, { rotationX: 0, duration: .55, ease: 'back.out(1.6)' }, .9 + i * .45);
    });
    if (K.V.final) { const fl = K.el('f-lab', K.V.final, { fontSize: fs * 1.2 + 'px', background: '#fff', border: '3px solid ' + C('--ink'), borderRadius: '.4em', padding: '.15em .6em' }); fl.style.left = cx - fl.offsetWidth / 2 + 'px'; fl.style.top = by + bh * .35 - fl.offsetHeight + 'px';
      fl.style.transformOrigin = '50% 100%'; tl.fromTo(fl, { rotationX: -90, transformPerspective: 600 }, { rotationX: 0, duration: .45, ease: 'back.out(2)' }, .9 + n * .45 + .2); }
""",
    dur=lambda d: round(.9 + len(_l(d, "layers")[:5]) * .45 + 2.4, 2),
    examples={"video": {"title": "做一条视频，像搭一本立体书", "layers": ["背景：选题", "中景：文案", "前景：画面"], "final": "翻开就是一条视频"}},
)

# ---------------------------------------------------------------- 5 柔和 3D 图标
L["soft-icons"] = dict(
    label="柔和 3D 图标", ref="柔和 3D：圆润发光的图标块浮在空中，轻轻转动，一个个亮起",
    vars=V(("title", "标题（可空）", "今天要用到的 5 个工具"),
           ("items", "图标 JSON：[{icon, label}] 2–6 个", [{"icon": "🧠", "label": "写稿"}, {"icon": "🎙", "label": "录音"}, {"icon": "✂️", "label": "粗剪"}, {"icon": "🎞", "label": "版式"}, {"icon": "🚀", "label": "发布"}]),
           BG),
    css="""  .si-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: linear-gradient(160deg, #F3F0FF, #FFEFF6); }
  .si-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #2D2650; }
  .si-b { position: absolute; display: flex; align-items: center; justify-content: center; border-radius: 30%; line-height: 1; box-shadow: inset -.08em -.1em .2em rgba(0,0,0,.15), inset .08em .1em .2em rgba(255,255,255,.8), 0 .35em .6em rgba(60,40,120,.22); }
  .si-l { position: absolute; font-weight: 800; color: #2D2650; white-space: nowrap; }""",
    js="""
    const it = (K.parse(K.V.items) || []).slice(0, 6), n = it.length, cols = ['#C9B8FF', '#FFC2DA', '#B8E6FF', '#FFE2A8', '#BFF0D2', '#FFD0B8'];
    const bg = K.el('si-bg'); tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: .3 }, 0);
    if (K.V.title) { const t = K.el('si-t', K.V.title, { top: H * .1 + 'px', fontSize: (portrait ? 70 : 62) * S + 'px' }); tl.fromTo(t, { opacity: 0, y: -20 * S }, { opacity: 1, y: 0, duration: .4 }, .1); }
    const cols_ = portrait ? Math.min(3, n) : n, rows = Math.ceil(n / cols_), sz = Math.min(W * .8 / cols_ * .62, H * .5 / rows * .6), gx = W / (cols_ + 0), top = H * (portrait ? .3 : .38);
    it.forEach((x, i) => {
      const c = i % cols_, r = Math.floor(i / cols_), px = gx * (c + .5), py = top + r * sz * 2;
      const b = K.el('si-b', x.icon || '●', { left: px - sz / 2 + 'px', top: py - sz / 2 + 'px', width: sz + 'px', height: sz + 'px', fontSize: sz * .5 + 'px', background: cols[i % cols.length] });
      const l = K.el('si-l', x.label || '', { fontSize: sz * .22 + 'px' }); l.style.left = px - l.offsetWidth / 2 + 'px'; l.style.top = py + sz * .62 + 'px';
      const t = .4 + i * .2;
      tl.fromTo(b, { scale: 0, rotationY: 90, transformPerspective: 600 }, { scale: 1, rotationY: 0, duration: .6, ease: 'back.out(2)' }, t);
      tl.fromTo(l, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .3);
      tl.to(b, { y: -14 * S, rotation: (i % 2 ? 4 : -4), duration: 1.2, yoyo: true, repeat: 3, ease: 'sine.inOut' }, t + .6);
    });
    // 依次点亮（放大一下 + 光圈）
    it.forEach((x, i) => { const els = document.querySelectorAll('.si-b')[i]; tl.to(els, { scale: 1.18, duration: .2, yoyo: true, repeat: 1 }, .6 + n * .2 + .4 + i * .3); });
""",
    dur=lambda d: round(.6 + len(_l(d, "items")[:6]) * .5 + 2.4, 2),
    examples={"tools": {"title": "今天要用到的 5 个工具", "items": [{"icon": "🧠", "label": "写稿"}, {"icon": "🎙", "label": "录音"}, {"icon": "✂️", "label": "粗剪"}, {"icon": "🎞", "label": "版式"}, {"icon": "🚀", "label": "发布"}]}},
)

# ---------------------------------------------------------------- 6 移轴微缩
L["tilt-shift"] = dict(
    label="移轴微缩", ref="移轴微缩：上下虚化、中间一条清楚的「小世界」，小车小人在路上跑，标签一个个冒出来",
    vars=V(("title", "标题（可空）", "你的一天，在 AI 眼里是这样"),
           ("spots", "沿路的地点 JSON：[\"…\"] 2–6 个", ["起床", "开会", "写稿", "剪辑", "下班"]),
           BG),
    css="""  .ts-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: linear-gradient(180deg, #A8D5A2, #7FBF7A 40%, #6FAF6A 60%, #9CCB94); }
  .ts-blur { position: absolute; left: 0; width: 100%; backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px); }
  .ts-l { position: absolute; font-weight: 900; color: #1F2A1E; background: #FFFDF4; border: 3px solid #1F2A1E; border-radius: .4em; padding: .05em .45em; white-space: nowrap; }
  .ts-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #fff; text-shadow: 0 2px 8px rgba(0,0,0,.4); }""",
    js="""
    const sp = (K.parse(K.V.spots) || []).slice(0, 6), n = sp.length;
    const ink = document.getElementById('ink'), sc = SV('g'); ink.appendChild(sc);
    const P = (d, c, w, f) => K.path(d, c, w, f, sc);
    P(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#86C27F');
    // 路：一条 S 形路，小房子沿路摆
    const ry = (f) => H * .5 + Math.sin(f * Math.PI * 2) * H * (portrait ? .18 : .12), rx = (f) => W * (.04 + .92 * f);
    let d = ''; for (let k = 0; k <= 60; k++) { const f = k / 60; d += (k ? ' L ' : 'M ') + rx(f) + ' ' + ry(f); }
    P(d, '#6E6E66', 46 * S).setAttribute('fill', 'none'); const dash = P(d, '#F4F1E0', 4 * S); dash.setAttribute('fill', 'none'); dash.setAttribute('stroke-dasharray', `${16 * S} ${14 * S}`);
    const hcols = ['#E85D4A', '#F2B43D', '#4A90D9', '#F4F1E0', '#8E6CCF'];
    for (let k = 0; k < 26; k++) { const f = K.rnd(), x = rx(f) + (K.rnd() - .5) * W * .06, y = ry(f) + (K.rnd() > .5 ? 1 : -1) * (60 + 80 * K.rnd()) * S, s = (22 + 20 * K.rnd()) * S;
      P(K.shape(x - s / 2, y - s * .6, s, s * .6, 2 * S), '#3A3A34', 1.5 * S, hcols[k % 5]); P(`M ${x - s * .6} ${y - s * .6} L ${x} ${y - s * 1.1} L ${x + s * .6} ${y - s * .6} Z`, '#3A3A34', 1.5 * S, '#9C5B3B'); }
    for (let k = 0; k < 30; k++) { const x = W * K.rnd(), y = H * K.rnd(), r = (10 + 14 * K.rnd()) * S; P(K.roughEllipse(x, y, r, r, 0), null, 0, '#4F8F4A').setAttribute('opacity', .8); }
    // 上下虚化带
    const defs = SV('defs'); ink.appendChild(defs);
    [[0, H * .24], [H * .76, H * .24]].forEach(([y, h], k) => { const cp = SV('clipPath'); cp.setAttribute('id', 'tsc' + k); const r = SV('rect'); r.setAttribute('x', 0); r.setAttribute('y', y); r.setAttribute('width', W); r.setAttribute('height', h); cp.appendChild(r); defs.appendChild(cp);
      const cl = sc.cloneNode(true); cl.setAttribute('clip-path', `url(#tsc${k})`); cl.style.filter = `blur(${7 * S}px)`; ink.appendChild(cl); });
    // 小车沿路跑
    const car = K.path(K.shape(-14 * S, -8 * S, 28 * S, 16 * S, 4 * S), '#222', 2 * S, '#FFD23F'), o = { f: 0 };
    tl.to(o, { f: 1, duration: 1.0 * n + 1, ease: 'none', onUpdate: () => { const f = o.f, x = rx(f), y = ry(f), x2 = rx(f + .01), y2 = ry(f + .01); car.setAttribute('transform', `translate(${x},${y}) rotate(${Math.atan2(y2 - y, x2 - x) * 180 / Math.PI})`); } }, .5);
    const fs = (portrait ? 38 : 32) * S;
    sp.forEach((s, i) => { const f = (i + .5) / n, x = rx(f), y = ry(f), e = K.el('ts-l', s, { fontSize: fs + 'px' }); e.style.left = x - e.offsetWidth / 2 + 'px'; e.style.top = y - 70 * S - e.offsetHeight + 'px';
      const pin = K.path(`M ${x} ${y - 70 * S} L ${x} ${y - 20 * S}`, '#1F2A1E', 3 * S); tl.fromTo([e, pin], { opacity: 0, y: -20 * S }, { opacity: 1, y: 0, duration: .3, ease: 'back.out(2)' }, .5 + (1.0 * n + 1) * f); });
    if (K.V.title) { const t = K.el('ts-t', K.V.title, { top: H * .07 + 'px', fontSize: (portrait ? 64 : 56) * S + 'px' }); tl.fromTo(t, { opacity: 0 }, { opacity: 1, duration: .4 }, .2); }
""",
    dur=lambda d: round(.5 + len(_l(d, "spots")[:6]) * 1.0 + 1 + 1.6, 2),
    examples={"day": {"title": "你的一天，在 AI 眼里是这样", "spots": ["起床", "开会", "写稿", "剪辑", "下班"]}},
)

# ---------------------------------------------------------------- 7 2.5D 像素闯关
L["pixel-quest"] = dict(
    label="像素闯关", ref="2.5D 像素：像素小人在有景深的平台上一路跳到旗子，每个平台是一个阶段",
    vars=V(("title", "标题（可空）", "新手做博主的五关"),
           ("stages", "平台 JSON：[\"…\"] 3–6 个", ["开号", "第一条", "第一个赞", "第一个爆款", "第一笔收入"]),
           ("goal", "终点旗子上的字", "通关！"),
           BG),
    css="""  .pq-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: linear-gradient(180deg, #2B2F6B, #5B5FB8 55%, #F4A36B); image-rendering: pixelated; }
  .pq-l { position: absolute; font-weight: 900; color: #fff; white-space: nowrap; font-family: 'SF Mono', Menlo, 'PingFang SC', monospace; text-shadow: 2px 2px 0 #000; }
  .pq-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #FFE76A; font-family: 'SF Mono', Menlo, 'PingFang SC', monospace; text-shadow: 3px 3px 0 #000; }""",
    js="""
    const st = (K.parse(K.V.stages) || []).slice(0, 6), n = st.length, px = 13 * S;
    const bg = K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#3E4290');
    // 远景：模糊的像素山（景深）
    for (let k = 0; k < 8; k++) { const x = W * k / 7, h = H * (.15 + .1 * K.rnd()); const m = K.path(`M ${x - W * .12} ${H * .7} L ${x} ${H * .7 - h} L ${x + W * .12} ${H * .7} Z`, null, 0, '#6A6FC8'); m.setAttribute('opacity', .6); m.style.filter = 'blur(3px)'; }
    K.path(K.shape(-5, H * .7, W + 10, H * .3 + 5, 0), null, 0, '#2B2F6B');
    if (K.V.title) { const t = K.el('pq-t', K.V.title, { top: H * .06 + 'px', fontSize: (portrait ? 56 : 50) * S + 'px' }); tl.fromTo(t, { opacity: 0 }, { opacity: 1, duration: .3 }, .1); }
    // 平台：逐级升高
    const pw = W * (portrait ? .3 : .16), ph = px * 4, plat = st.map((s, i) => { const f = n > 1 ? i / (n - 1) : 0; return [W * (portrait ? (i % 2 ? .6 : .12) : .06 + .78 * f), H * (portrait ? .82 - .12 * i : .78 - .1 * i)]; });
    const fs = (portrait ? 30 : 26) * S;
    plat.forEach(([x, y], i) => { const g = SV('g'); document.getElementById('ink').appendChild(g);
      K.path(K.shape(x, y, pw, ph, 0), '#000', 2 * S, '#7BC043', g); K.path(K.shape(x, y + ph, pw, ph * 1.5, 0), '#000', 2 * S, '#8B5A2B', g);
      for (let k = 0; k < pw / (px * 3); k++) K.path(K.shape(x + k * px * 3, y + ph * 1.5, px, px, 0), null, 0, '#6B4220', g);
      const l = K.el('pq-l', st[i], { fontSize: fs + 'px' }); l.style.left = x + pw / 2 - l.offsetWidth / 2 + 'px'; l.style.top = y + ph * 2.7 + 'px';
      tl.fromTo([g, l], { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .3, ease: 'back.out(2)' }, .3 + i * .1); });
    // 旗子
    const [gx, gy] = plat[n - 1], fx = gx + pw * .75; K.path(`M ${fx} ${gy} L ${fx} ${gy - 120 * S}`, '#fff', 4 * S); const flag = K.path(`M ${fx} ${gy - 120 * S} L ${fx + 60 * S} ${gy - 100 * S} L ${fx} ${gy - 80 * S} Z`, '#000', 2 * S, '#E5372B');
    const gl = K.el('pq-l', K.V.goal || '', { fontSize: fs * 1.4 + 'px', color: '#FFE76A' }); gl.style.left = Math.min(W - gl.offsetWidth - 10 * S, fx - gl.offsetWidth / 2) + 'px'; gl.style.top = gy - 120 * S - gl.offsetHeight - 10 * S + 'px'; tl.set(gl, { opacity: 0 }, 0);
    // 像素小人：方块拼的，一路跳
    const hero = SV('g'); document.getElementById('ink').appendChild(hero);
    [[1, 0, '#F4C9A0'], [2, 0, '#F4C9A0'], [0, 1, '#E5372B'], [1, 1, '#E5372B'], [2, 1, '#E5372B'], [3, 1, '#E5372B'], [1, 2, '#2F6FE0'], [2, 2, '#2F6FE0'], [1, 3, '#000'], [2, 3, '#000']].forEach(([a, b, c]) => K.path(K.shape(a * px, b * px, px, px, 0), null, 0, c, hero));
    const at = (i) => ({ x: plat[i][0] + pw * .4, y: plat[i][1] - px * 4 });
    hero.setAttribute('transform', `translate(${at(0).x},${at(0).y})`);
    let t = .5 + n * .1 + .3;
    for (let i = 1; i < n; i++) { const a = at(i - 1), b = at(i), o = { f: 0 };
      tl.to(o, { f: 1, duration: .55, ease: 'none', onUpdate: () => hero.setAttribute('transform', `translate(${a.x + (b.x - a.x) * o.f},${a.y + (b.y - a.y) * o.f - Math.sin(Math.PI * o.f) * 140 * S})`) }, t);
      const coin = K.el('pq-l', '+1', { fontSize: fs + 'px', color: '#FFE76A' }); coin.style.left = b.x + 'px'; coin.style.top = b.y - 40 * S + 'px'; tl.set(coin, { opacity: 0 }, 0); tl.fromTo(coin, { opacity: 1, y: 0 }, { opacity: 0, y: -40 * S, duration: .5 }, t + .55);
      t += .8; }
    tl.call(() => hero.setAttribute('transform', `translate(${at(0).x},${at(0).y})`), null, .01);
    tl.fromTo(flag, { scaleY: .2, svgOrigin: `${fx} ${gy - 100 * S}` }, { scaleY: 1, duration: .3, ease: 'back.out(3)' }, t); tl.fromTo(gl, { opacity: 0, scale: .5 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(3)' }, t + .1);
""",
    dur=lambda d: round(.8 + len(_l(d, "stages")[:6]) * .1 + (len(_l(d, "stages")[:6]) - 1) * .8 + 2.0, 2),
    examples={"newbie": {"title": "新手做博主的五关", "stages": ["开号", "第一条", "第一个赞", "第一个爆款", "第一笔收入"], "goal": "通关！"}},
)

# ---------------------------------------------------------------- 8 极光金句
L["aurora-quote"] = dict(
    label="极光金句", ref="极光：几条发光的彩带在暗色天空里慢慢流动，中间浮出一句金句",
    vars=V(("quote", "金句", "工具会过时，判断力不会"),
           ("author", "署名（可空）", "—— 作者"),
           BG),
    css="""  .aq-q { position: absolute; left: 6%; width: 88%; text-align: center; font-weight: 900; color: #F2FFFB; line-height: 1.35; text-shadow: 0 0 18px rgba(120,255,220,.55); }
  .aq-a { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 700; color: #A8E8D8; }""",
    js="""
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#06121C');
    for (let k = 0; k < 60; k++) { const s = K.path(K.roughEllipse(W * K.rnd(), H * .6 * K.rnd(), 1.6 * S, 1.6 * S, 0), null, 0, '#fff'); s.setAttribute('opacity', .3 + .5 * K.rnd()); tl.to(s, { opacity: .1, duration: .8 + K.rnd(), yoyo: true, repeat: 5 }, K.rnd()); }
    const cols = ['#3CFFB4', '#58C8FF', '#B07CFF'];
    cols.forEach((c, k) => {
      const ribbon = (ph) => { let d = ''; const y0 = H * (.25 + k * .1); for (let i = 0; i <= 40; i++) { const x = W * i / 40, y = y0 + Math.sin(i / 40 * Math.PI * 2 + ph + k) * H * .08 + Math.sin(i / 40 * Math.PI * 5 + ph * 1.7) * H * .02; d += (i ? ' L ' : 'M ') + x + ' ' + y; } return d; };
      const p = K.path(ribbon(0), c, (60 - k * 12) * S); p.setAttribute('fill', 'none'); p.setAttribute('opacity', .45); p.style.filter = `blur(${14 * S}px)`;
      const p2 = K.path(ribbon(0), c, 4 * S); p2.setAttribute('fill', 'none'); p2.setAttribute('opacity', .7);
      const o = { ph: 0 }; tl.fromTo([p, p2], { opacity: 0 }, { opacity: (j) => j ? .7 : .45, duration: 1.2 }, .2 + k * .3);
      tl.to(o, { ph: Math.PI * 1.5, duration: 7, ease: 'none', onUpdate: () => { const d = ribbon(o.ph); p.setAttribute('d', d); p2.setAttribute('d', d); } }, 0);
    });
    const q = K.V.quote || '', fs = Math.min(W * .86 / Math.max(5, Math.min(12, [...q].length)), (portrait ? 96 : 100) * S);
    const qe = K.el('aq-q', q, { top: H * .5 + 'px', fontSize: fs + 'px' }); qe.style.top = H * .52 - qe.offsetHeight / 2 + 'px';
    tl.fromTo(qe, { opacity: 0, y: 30 * S, filter: 'blur(8px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: 1.2, ease: 'power2.out' }, 1.0);
    if (K.V.author) { const a = K.el('aq-a', K.V.author, { top: H * .52 + qe.offsetHeight / 2 + 30 * S + 'px', fontSize: (portrait ? 40 : 34) * S + 'px' }); tl.fromTo(a, { opacity: 0 }, { opacity: 1, duration: .6 }, 2.1); }
""",
    dur=lambda d: 5.5,
    examples={"judge": {"quote": "工具会过时，判断力不会", "author": "—— 作者"}},
)

# ---------------------------------------------------------------- 9 萤火聚字
L["firefly-text"] = dict(
    label="萤火聚字", ref="萤火光点：满屏光点四处飘，慢慢聚成一个词 / 一个数字",
    vars=V(("text", "聚成的字（短，1–6 个字）", "10 万+"),
           ("caption", "下面一句（可空）", "一个个小动作，聚成一次爆发"),
           BG),
    css="""  .ft-c { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: #FFE9A8; text-shadow: 0 0 10px rgba(255,200,80,.6); }""",
    js="""
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#0B0F14');
    // 把字画到离屏 canvas 上，取像素点作为目标位置
    const txt = K.V.text || '★', cv = document.createElement('canvas'), cw = Math.round(W / 6), ch = Math.round(H / 6); cv.width = cw; cv.height = ch;
    const cx = cv.getContext('2d'), fz = Math.min(cw * .9 / Math.max(1, [...txt].length) * 1.25, ch * .45);
    cx.fillStyle = '#fff'; cx.font = `900 ${fz}px "PingFang SC","Noto Sans CJK SC",sans-serif`; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(txt, cw / 2, ch * .45);
    const data = cx.getImageData(0, 0, cw, ch).data, tg = [];
    for (let y = 0; y < ch; y += 2) for (let x = 0; x < cw; x += 2) if (data[(y * cw + x) * 4 + 3] > 128) tg.push([x * 6, y * 6]);
    const N = Math.min(tg.length, 700), step = tg.length / N, dots = [];
    for (let i = 0; i < N; i++) { const [tx, ty] = tg[Math.floor(i * step)], sx = W * K.rnd(), sy = H * K.rnd(), r = (2.5 + 2.5 * K.rnd()) * S;
      const d = K.path(K.roughEllipse(0, 0, r, r, 0), null, 0, K.rnd() > .3 ? '#FFD86B' : '#FFF4C2'); d.style.filter = `drop-shadow(0 0 ${4 * S}px #FFB84D)`;
      d.setAttribute('transform', `translate(${sx},${sy})`); dots.push({ d, sx, sy, tx, ty, wx: (K.rnd() - .5) * 120 * S, wy: (K.rnd() - .5) * 120 * S }); }
    const o = { f: 0, w: 0 };
    const upd = () => dots.forEach((p) => { const e = o.f * o.f * (3 - 2 * o.f), x = p.sx + p.wx * Math.sin(o.w + p.sx) * (1 - e) + (p.tx - p.sx) * e, y = p.sy + p.wy * Math.cos(o.w + p.sy) * (1 - e) + (p.ty - p.sy) * e; p.d.setAttribute('transform', `translate(${x},${y})`); });
    tl.to(o, { w: 6, duration: 5, ease: 'none', onUpdate: upd }, 0);
    tl.to(o, { f: 1, duration: 2.2, ease: 'none', onUpdate: upd }, 1.2);
    tl.fromTo(dots.map((p) => p.d), { opacity: 0 }, { opacity: 1, duration: .6, stagger: { amount: .6 } }, 0);
    if (K.V.caption) { const c = K.el('ft-c', K.V.caption, { top: H * .78 + 'px', fontSize: (portrait ? 44 : 38) * S + 'px' }); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .6 }, 3.5); }
""",
    dur=lambda d: 5.6,
    examples={"burst": {"text": "10 万+", "caption": "一个个小动作，聚成一次爆发"}},
)

# ---------------------------------------------------------------- 10 液态变形
L["liquid-morph"] = dict(
    label="液态变形", ref="液态流体：一团液体在几个关键词之间流动变形（黏滞融合效果）",
    vars=V(("words", "依次出现的词 JSON：[\"…\"] 2–5 个", ["想法", "文案", "画面", "作品"]),
           ("hold", "每个词停几秒", "1.0"),
           BG),
    css="""  .lm-w { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #fff; }""",
    js="""
    const ws = (K.parse(K.V.words) || []).slice(0, 5), n = ws.length, hold = Math.max(.6, parseFloat(K.V.hold) || 1);
    K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, '#101018');
    // 黏滞滤镜：模糊 + 提高透明度对比，让几颗球粘成一团
    const svg = document.getElementById('ink'), defs = SV('defs'), f = SV('filter'); f.setAttribute('id', 'goo'); f.setAttribute('x', '-50%'); f.setAttribute('y', '-50%'); f.setAttribute('width', '200%'); f.setAttribute('height', '200%');
    const b = SV('feGaussianBlur'); b.setAttribute('in', 'SourceGraphic'); b.setAttribute('stdDeviation', 22 * S); const cm = SV('feColorMatrix'); cm.setAttribute('values', '1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 28 -12');
    f.appendChild(b); f.appendChild(cm); defs.appendChild(f); svg.appendChild(defs);
    const gr = SV('linearGradient'); gr.setAttribute('id', 'lg'); [['0%', '#7B5CFF'], ['100%', '#FF5CA8']].forEach(([o, c]) => { const s = SV('stop'); s.setAttribute('offset', o); s.setAttribute('stop-color', c); gr.appendChild(s); }); defs.appendChild(gr);
    const g = SV('g'); g.setAttribute('filter', 'url(#goo)'); svg.appendChild(g);
    const cx = W / 2, cy = H * .5, R = Math.min(W, H) * .2, blobs = [];
    for (let k = 0; k < 7; k++) { const c = SV('circle'); c.setAttribute('cx', cx); c.setAttribute('cy', cy); c.setAttribute('r', R * (k ? .45 : 1)); c.setAttribute('fill', 'url(#lg)'); g.appendChild(c); blobs.push(c); }
    let t = .3;
    ws.forEach((w, i) => {
      // 每个词：小球甩出去再收回，主球形状变一下
      blobs.slice(1).forEach((c, k) => { const a = (k / 6 + i * .17) * Math.PI * 2, d = R * (1.1 + .4 * K.rnd());
        tl.to(c, { attr: { cx: cx + Math.cos(a) * d, cy: cy + Math.sin(a) * d * .7 }, duration: .4, ease: 'power2.out' }, t); tl.to(c, { attr: { cx: cx, cy: cy }, duration: .5, ease: 'power2.in' }, t + .45); });
      tl.to(blobs[0], { attr: { r: R * (i % 2 ? .9 : 1.1) }, duration: .6, ease: 'elastic.out(1, .4)' }, t + .4);
      const fs = Math.min(R * 1.4 / Math.max(1, [...w].length) * 1.5, R * .7), e = K.el('lm-w', w, { top: cy - fs * .6 + 'px', fontSize: fs + 'px' });
      tl.fromTo(e, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .35, ease: 'back.out(2)' }, t + .7);
      if (i < n - 1) tl.to(e, { opacity: 0, scale: 1.3, duration: .25 }, t + .7 + hold);
      t += .7 + hold + .1;
    });
""",
    dur=lambda d: round(.3 + len(_l(d, "words")[:5]) * (.8 + max(.6, float(d.get("hold") or 1))) + 1.4, 2),
    examples={"flow": {"words": ["想法", "文案", "画面", "作品"], "hold": "1.0"}},
)

# ---------------------------------------------------------------- 11 合成波片头
L["synthwave-title"] = dict(
    label="合成波片头", ref="合成波：霓虹网格地面向前滚动，条纹夕阳升起，镀铬大字砸下来",
    vars=V(("title", "大标题", "AI 剪辑 2026"),
           ("sub", "副标题（可空）", "NEW SEASON"),
           BG),
    css="""  .sw-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; font-style: italic; color: transparent; background: linear-gradient(180deg, #FFFFFF 0%, #B8E9FF 45%, #3A1C6E 50%, #FF9AE8 75%, #FFFFFF 100%); -webkit-background-clip: text; background-clip: text; -webkit-text-stroke: .02em #FF4FD8; filter: drop-shadow(0 .06em 0 #2A0E4A) drop-shadow(0 0 .2em rgba(255,79,216,.6)); }
  .sw-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #3FF0FF; letter-spacing: .5em; text-shadow: 0 0 10px #3FF0FF; }""",
    js="""
    const sky = K.path(K.shape(-5, -5, W + 10, H * .6 + 5, 0), null, 0, '#1A0B3A'), gnd = K.path(K.shape(-5, H * .6, W + 10, H * .4 + 5, 0), null, 0, '#12062A');
    // 条纹夕阳
    const sr = Math.min(W, H) * .26, scx = W / 2, scy = H * .6;
    const defs = SV('defs'), gr = SV('linearGradient'); gr.setAttribute('id', 'sun'); gr.setAttribute('x1', 0); gr.setAttribute('y1', 0); gr.setAttribute('x2', 0); gr.setAttribute('y2', 1);
    [['0%', '#FFE76A'], ['60%', '#FF6AB0'], ['100%', '#B63CFF']].forEach(([o, c]) => { const s = SV('stop'); s.setAttribute('offset', o); s.setAttribute('stop-color', c); gr.appendChild(s); }); defs.appendChild(gr); document.getElementById('ink').appendChild(defs);
    const sun = SV('g'); document.getElementById('ink').appendChild(sun);
    K.path(`M ${scx - sr} ${scy} A ${sr} ${sr} 0 0 1 ${scx + sr} ${scy} Z`, null, 0, 'url(#sun)', sun);
    for (let k = 0; k < 6; k++) { const y = scy - sr * (.1 + k * .13); K.path(K.shape(scx - sr, y, sr * 2, (6 - k) * 2.2 * S, 0), null, 0, '#1A0B3A', sun); }
    tl.fromTo(sun, { y: sr * .8 }, { y: 0, duration: 1.4, ease: 'power2.out' }, .1);
    // 透视网格：横线不断朝镜头滚，竖线放射
    const hz = H * .6, vp = W / 2;
    for (let k = -14; k <= 14; k++) { const p = K.path(`M ${vp + k * W * .02} ${hz} L ${vp + k * W * .16} ${H}`, '#FF4FD8', 2 * S); p.setAttribute('opacity', .8); }
    const hl = []; for (let k = 0; k < 12; k++) { const p = K.path(`M 0 0 L ${W} 0`, '#FF4FD8', 2 * S); hl.push(p); }
    const o = { f: 0 }; const upd = () => hl.forEach((p, k) => { const z = ((k + o.f) % 12) / 12, y = hz + (H - hz) * z * z; p.setAttribute('transform', `translate(0,${y})`); p.setAttribute('opacity', .2 + .8 * z); });
    upd(); tl.to(o, { f: 12, duration: 6, ease: 'none', onUpdate: upd }, 0);
    // 镀铬大字
    const tt = K.V.title || '', fs = Math.min(W * .9 / Math.max(3, [...tt].length) * 1.15, (portrait ? 160 : 180) * S), te = K.el('sw-t', tt, { top: H * .26 + 'px', fontSize: fs + 'px' });
    tl.fromTo(te, { opacity: 0, scale: 2.2, y: -60 * S }, { opacity: 1, scale: 1, y: 0, duration: .45, ease: 'power4.in' }, 1.2);
    tl.fromTo(['#layer', '#ink'], { x: 0 }, { x: 10 * S, duration: .04, repeat: 5, yoyo: true }, 1.65); tl.set(['#layer', '#ink'], { x: 0 }, 1.9);
    if (K.V.sub) { const s = K.el('sw-s', K.V.sub, { top: H * .26 + fs * 1.15 + 'px', fontSize: (portrait ? 40 : 36) * S + 'px' }); tl.fromTo(s, { opacity: 0, letterSpacing: '1.4em' }, { opacity: 1, letterSpacing: '.5em', duration: .6 }, 1.9); }
""",
    dur=lambda d: 5.0,
    examples={"season": {"title": "AI 剪辑 2026", "sub": "NEW SEASON"}},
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
