#!/usr/bin/env python3
"""第五批版式（12-04）：11 个。风格参考 MIT 许可的 code-video（X）/ Lemo-Opuscar（L）的风格描述，代码为 OneDraft 原创实现。
署名见 motion/THIRD_PARTY.md。运行：python3 motion/tools/_gen_batch5.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}

# ---------------------------------------------------------------- 1 突发新闻
L["breaking-news"] = dict(
    label="突发新闻", ref="X21 突发新闻 / L8 电视新闻包装",
    vars=V(("label", "角标", "突发"), ("headline", "标题", "Claude 发布新模型，编程能力再创新高"),
           ("points", "滚动条要点 JSON：[..]", ["长任务可连续工作数小时", "价格不变", "今天起全量开放"]),
           ("source", "来源", "官方博客"), ("time", "时间", "12月4日 10:00"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .bn-tag { position: absolute; display: flex; align-items: center; gap: .4em; font-weight: 900; color: #fff; background: var(--pen-red); padding: 0 .6em; white-space: nowrap; }
  .bn-dot { width: .5em; height: .5em; border-radius: 50%; background: #fff; display: inline-block; }
  .bn-h { position: absolute; font-weight: 900; line-height: 1.25; color: var(--title-ink, var(--ink)); }
  .bn-meta { position: absolute; color: var(--ink-soft); font-weight: 700; white-space: nowrap; }
  .bn-tick { position: absolute; overflow: hidden; background: var(--ink); color: var(--paper); font-weight: 700; white-space: nowrap; display: flex; align-items: center; }
  .bn-tick span { padding-right: 3em; }""",
    js="""
    const pts = K.parse(K.V.points || '[]');
    const fs = (portrait ? 50 : 44) * S, x = W * .07, top = portrait ? H * .3 : H * .22;
    const tag = K.el('bn-tag', null, { left: x + 'px', top: top + 'px', height: fs * 1.6 + 'px', fontSize: fs + 'px' });
    const dot = document.createElement('i'); dot.className = 'bn-dot'; tag.appendChild(dot); tag.appendChild(document.createTextNode(K.V.label || '突发'));
    tl.fromTo(tag, { x: -W * .5 }, { x: 0, duration: .4, ease: 'power3.out' }, .2);
    tl.to(dot, { opacity: 0, duration: .25, repeat: 9, yoyo: true }, .6);
    const meta = K.el('bn-meta', [K.V.time, K.V.source].filter(Boolean).join('  ·  '), { left: x + tag.offsetWidth + 30 * S + 'px', top: top + fs * .35 + 'px', fontSize: fs * .7 + 'px' });
    tl.fromTo(meta, { opacity: 0 }, { opacity: 1, duration: .3 }, .6);
    const hs = (portrait ? 96 : 118) * S;
    const h = K.el('bn-h', K.V.headline || '', { left: x + 'px', top: top + fs * 2.3 + 'px', width: W * .86 + 'px', fontSize: hs + 'px' });
    const bar = K.path(`M ${x} ${top + fs * 2.1} L ${x + W * .86} ${top + fs * 2.1}`, C('--pen-red'), 8 * S); K.drawable(bar);
    tl.to(bar, { strokeDashoffset: 0, duration: .4 }, .7);
    tl.fromTo(h, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: .8, ease: 'power2.out' }, .9);
    if (pts.length) {
      const th = fs * 1.7, ty = portrait ? H * .82 : H * .84;
      const tk = K.el('bn-tick', null, { left: 0, top: ty + 'px', width: W + 'px', height: th + 'px', fontSize: fs * .8 + 'px' });
      const inner = document.createElement('div'); inner.style.display = 'flex'; tk.appendChild(inner);
      pts.concat(pts).forEach(p => { const s = document.createElement('span'); s.textContent = '▸ ' + p; inner.appendChild(s); });
      tl.fromTo(tk, { y: th * 2 }, { y: 0, duration: .35 }, 1.7);
      tl.fromTo(inner, { x: W * .3 }, { x: -inner.scrollWidth / 2, duration: Math.max(4, pts.length * 2.2), ease: 'none' }, 1.9);
    }
""",
    dur=lambda d: round(1.9 + max(4, len(d.get("points", [])) * 2.2) + 0.3, 2),
    examples={"model-release": {"label": "突发", "headline": "Claude 发布新模型，编程能力再创新高", "points": ["长任务可连续工作数小时", "价格不变", "今天起全量开放"], "source": "官方博客", "time": "12月4日 10:00"}},
)

# ---------------------------------------------------------------- 2 博物馆展览
L["museum-exhibit"] = dict(
    label="展品陈列", ref="X20 博物馆展览",
    vars=V(("title", "标题", "我用过的 3 代笔记工具"),
           ("items", "展品 JSON：[{icon, name, year?, note?}]，2–4 件", [
               {"icon": "📓", "name": "纸质笔记本", "year": "2015", "note": "写完就找不到"},
               {"icon": "🟩", "name": "Evernote", "year": "2018", "note": "越用越乱"},
               {"icon": "💎", "name": "Obsidian", "year": "2022", "note": "双链 + 本地"}]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .mx-ic { position: absolute; display: flex; align-items: center; justify-content: center; }
  .mx-pl { position: absolute; text-align: center; line-height: 1.25; }
  .mx-pl b { display: block; font-weight: 900; }
  .mx-pl i { font-style: normal; color: var(--ink-soft); display: block; }
  .mx-spot { position: absolute; pointer-events: none; background: radial-gradient(ellipse at 50% 0%, rgba(255,255,255,.55), transparent 70%); mix-blend-mode: soft-light; }""",
    js="""
    const it = K.parse(K.V.items), n = it.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const top = T.bottom + 40 * S, bottom = H * .93;
    const cols = portrait ? 1 : n, rows = portrait ? n : 1;
    const cw = portrait ? W * .8 : W * .86 / n, ch = (bottom - top) / rows;
    it.forEach((m, i) => {
      const cx = portrait ? W / 2 : W * .07 + cw * (i + .5), y0 = portrait ? top + ch * i : top, t = 1.1 + i * .9;
      const icS = Math.min(ch * (portrait ? .5 : .34), cw * .5), py = y0 + ch * (portrait ? .62 : .66);
      const spot = K.el('mx-spot', null, { left: cx - cw * .45 + 'px', top: y0 + 'px', width: cw * .9 + 'px', height: py - y0 + 20 * S + 'px' });
      tl.fromTo(spot, { opacity: 0 }, { opacity: 1, duration: .4 }, t);
      const pw = Math.min(cw * .62, icS * 1.6), ph = 26 * S;
      K.card(tl, { x: cx - pw / 2, y: py, w: pw, h: ph }, t + .1);
      K.card(tl, { x: cx - pw * .38, y: py + ph, w: pw * .76, h: (portrait ? ch * .1 : ch * .14) }, t + .15);
      const ic = K.el('mx-ic', m.icon || '◆', { left: cx - icS / 2 + 'px', top: py - icS - 6 * S + 'px', width: icS + 'px', height: icS + 'px', fontSize: icS * .78 + 'px' });
      tl.fromTo(ic, { opacity: 0, y: -40 * S }, { opacity: 1, y: 0, duration: .5, ease: 'bounce.out' }, t + .25);
      const fs = Math.min((portrait ? 52 : 40) * S, cw * .09);
      const plw = portrait ? W * .32 : cw * .86;
      const pl = K.el('mx-pl', null, portrait ? { left: cx + pw / 2 + 30 * S + 'px', top: py - icS * .7 + 'px', width: plw + 'px', fontSize: fs + 'px', textAlign: 'left' }
                                              : { left: cx - plw / 2 + 'px', top: py + ph + ch * .17 + 'px', width: plw + 'px', fontSize: fs + 'px' });
      pl.innerHTML = `<b>${(m.name || '').replace(/</g, '&lt;')}</b>${m.year ? `<i>${m.year}</i>` : ''}${m.note ? `<i>${m.note.replace(/</g, '&lt;')}</i>` : ''}`;
      tl.fromTo(pl, { opacity: 0, y: 12 * S }, { opacity: 1, y: 0, duration: .35 }, t + .55);
    });
""",
    dur=lambda d: round(1.1 + len(d["items"]) * 0.9 + 0.5 + 2.2, 2),
    examples={"note-tools": {"title": "我用过的 3 代笔记工具", "items": [
        {"icon": "📓", "name": "纸质笔记本", "year": "2015", "note": "写完就找不到"},
        {"icon": "🟩", "name": "Evernote", "year": "2018", "note": "越用越乱"},
        {"icon": "💎", "name": "Obsidian", "year": "2022", "note": "双链 + 本地"}]}},
)

# ---------------------------------------------------------------- 3 图标卡点
L["pictogram-beats"] = dict(
    label="图标卡点", ref="L38 象形运动图形",
    vars=V(("title", "最后出现的总结标题（可空）", "一个 AI 工作日"),
           ("beats", "节拍 JSON：[{icon, text}]，3–6 个", [{"icon": "☀️", "text": "起床"}, {"icon": "🤖", "text": "AI 整理日程"},
                                                        {"icon": "✍️", "text": "写稿"}, {"icon": "🎬", "text": "剪辑"}, {"icon": "🌙", "text": "下班"}]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .pb-ic { position: absolute; display: flex; align-items: center; justify-content: center; }
  .pb-tx { position: absolute; text-align: center; font-weight: 900; white-space: nowrap; }""",
    js="""
    const bs = K.parse(K.V.beats), n = bs.length, BEAT = .75;
    const big = (portrait ? 340 : 300) * S, small = Math.min((portrait ? 170 : 200) * S, W * .8 / n * .85);
    const rowY = portrait ? H * .62 : H * .6, gapX = (portrait ? W * .86 : W * .8) / n;
    bs.forEach((b, i) => {
      const t = .3 + i * BEAT, sx = W / 2 - gapX * (n - 1) / 2 + i * gapX;
      const disc = K.path(K.roughEllipse(W / 2, H * .42, big * .62, big * .62, 0), null, 0, C('--accent-fill') || C('--marker'));
      const ic = K.el('pb-ic', b.icon || '•', { left: W / 2 - big / 2 + 'px', top: H * .42 - big / 2 + 'px', width: big + 'px', height: big + 'px', fontSize: big * .62 + 'px' });
      const tx = K.el('pb-tx', b.text || '', { left: 0, width: W + 'px', top: H * .42 + big * .72 + 'px', fontSize: (portrait ? 72 : 64) * S + 'px' });
      tl.fromTo([disc, ic], { scale: 0, transformOrigin: '50% 50%' }, { scale: 1, duration: .25, ease: 'back.out(3)' }, t);
      tl.fromTo(tx, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .2 }, t + .08);
      const end = .3 + n * BEAT + .1;
      if (i < n - 1) tl.to([disc, tx], { opacity: 0, duration: .12 }, t + BEAT - .12);
      else tl.to([disc, tx], { opacity: 0, duration: .2 }, end);
      tl.to(ic, { x: sx - W / 2, y: rowY - H * .42, scale: small / big, duration: .35, ease: 'power2.inOut' }, i < n - 1 ? t + BEAT - .12 : end);
      const lbl = K.el('pb-tx', b.text || '', { left: sx - gapX / 2 + 'px', width: gapX + 'px', top: rowY + small * .6 + 'px', fontSize: Math.min(34 * S, gapX * .16) + 'px' });
      tl.fromTo(lbl, { opacity: 0 }, { opacity: 1, duration: .3 }, end + .3);
    });
    if (K.V.title) {
      const end = .3 + n * BEAT + .1;
      const T = K.title(K.V.title, { top: portrait ? H * .3 : H * .2 }); K.animTitle(tl, T, end + .4);
    }
""",
    dur=lambda d: round(0.3 + len(d["beats"]) * 0.75 + 0.1 + 0.4 + 1.0 + 2.0, 2),
    examples={"ai-day": {"title": "一个 AI 工作日", "beats": [{"icon": "☀️", "text": "起床"}, {"icon": "🤖", "text": "AI 整理日程"}, {"icon": "✍️", "text": "写稿"}, {"icon": "🎬", "text": "剪辑"}, {"icon": "🌙", "text": "下班"}]}},
)

# ---------------------------------------------------------------- 4 等距层级
L["isometric-stack"] = dict(
    label="层级堆叠", ref="L41 等距信息图",
    vars=V(("title", "标题", "AI 应用的 4 层结构"),
           ("layers", "层 JSON：[{name, sub?}]，从下往上，3–5 层", [{"name": "算力", "sub": "GPU / 云"}, {"name": "大模型", "sub": "Claude、GPT"},
                                                                {"name": "工具与记忆", "sub": "MCP、知识库"}, {"name": "你的工作流", "sub": "Agent 帮你干活"}]),
           ("highlight", "高亮哪一层（从下往上数，0 = 不高亮）", "4"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .is-n { position: absolute; font-weight: 900; white-space: nowrap; }
  .is-s { position: absolute; color: var(--ink-soft); white-space: nowrap; }""",
    js="""
    const ly = K.parse(K.V.layers), n = ly.length, hi = parseInt(K.V.highlight || '0', 10);
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const cx = portrait ? W * .33 : W * .34, bw = (portrait ? 270 : 280) * S, dz = bw * .5, th = (portrait ? 70 : 56) * S;
    const avail = H * .93 - T.bottom - 60 * S, gap = Math.min((avail - dz * 2 - th) / Math.max(1, n - 1), th * (portrait ? 3.4 : 2.4));
    const used = dz * 2 + th + gap * (n - 1), off = Math.max(0, (avail - used) / 2);
    const baseY = T.bottom + 60 * S + off + dz + th + gap * (n - 1);
    const shade = (hex, k) => { const m = hex.match(/^#?([\\da-f]{2})([\\da-f]{2})([\\da-f]{2})$/i); if (!m) return hex; return '#' + [1, 2, 3].map(j => Math.max(0, Math.min(255, Math.round(parseInt(m[j], 16) * k))).toString(16).padStart(2, '0')).join(''); };
    ly.forEach((l, i) => {
      const y = baseY - i * gap, t = 1.1 + i * .7, top = (i + 1 === hi) ? (C('--accent-fill') || C('--marker')) : C('--card');
      const base = top.startsWith('#') ? top : (C('--paper-dot').startsWith('#') ? C('--paper-dot') : '#888888');
      const P = (pts) => 'M ' + pts.map(p => p.join(' ')).join(' L ') + ' Z';
      const T0 = [[cx, y - dz - th], [cx + bw, y - th], [cx, y + dz - th], [cx - bw, y - th]];
      const Lf = [[cx - bw, y - th], [cx, y + dz - th], [cx, y + dz], [cx - bw, y]];
      const Rf = [[cx + bw, y - th], [cx, y + dz - th], [cx, y + dz], [cx + bw, y]];
      const sk = C('--card-stroke') || C('--ink');
      const g = [K.path(P(Lf), sk, K.SW * .5, shade(base, .82)), K.path(P(Rf), sk, K.SW * .5, shade(base, .68)), K.path(P(T0), sk, K.SW * .5, top)];
      tl.fromTo(g, { opacity: 0, y: -120 * S }, { opacity: 1, y: 0, duration: .45, ease: 'bounce.out' }, t);
      const lx = cx + bw + 60 * S, fs = (portrait ? 46 : 42) * S;
      const ln = K.drawable(K.path(`M ${cx + bw * .6} ${y - th - dz * .1} L ${lx - 10 * S} ${y - th - dz * .1}`, C('--ink-soft'), K.SW * .4));
      tl.to(ln, { strokeDashoffset: 0, duration: .25 }, t + .35);
      const nm = K.el('is-n', l.name || '', { left: lx + 'px', top: y - th - dz * .1 - fs * .9 + 'px', fontSize: fs + 'px' });
      const sb = l.sub ? K.el('is-s', l.sub, { left: lx + 'px', top: y - th - dz * .1 + fs * .25 + 'px', fontSize: fs * .62 + 'px' }) : null;
      tl.fromTo([nm, sb].filter(Boolean), { opacity: 0, x: -14 * S }, { opacity: 1, x: 0, duration: .3 }, t + .45);
    });
""",
    dur=lambda d: round(1.1 + len(d["layers"]) * 0.7 + 0.5 + 2.2, 2),
    examples={"ai-stack": {"title": "AI 应用的 4 层结构", "layers": [{"name": "算力", "sub": "GPU / 云"}, {"name": "大模型", "sub": "Claude、GPT"},
                                                                {"name": "工具与记忆", "sub": "MCP、知识库"}, {"name": "你的工作流", "sub": "Agent 帮你干活"}], "highlight": "4"}},
)

# ---------------------------------------------------------------- 5 前后对比（数字滚动）
L["before-after"] = dict(
    label="前后对比", ref="L3 倒计时分屏",
    vars=V(("title", "标题", "用 AI 之后，周报时间"),
           ("left", "之前 JSON：{label, value, unit, sub?}", {"label": "之前", "value": 180, "unit": "分钟", "sub": "翻聊天记录、凑字数"}),
           ("right", "之后 JSON：{label, value, unit, sub?}", {"label": "之后", "value": 15, "unit": "分钟", "sub": "一句话交给 Claude"}),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .ba-l { position: absolute; text-align: center; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .ba-v { position: absolute; text-align: center; font-weight: 900; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .ba-v small { font-size: .32em; margin-left: .15em; }
  .ba-s { position: absolute; text-align: center; color: var(--ink-soft); }""",
    js="""
    const A = K.parse(K.V.left), B = K.parse(K.V.right);
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const top = T.bottom + 50 * S, bottom = H * .92;
    const half = portrait ? [{ x: W * .06, y: top, w: W * .88, h: (bottom - top) / 2 - 20 * S }, { x: W * .06, y: top + (bottom - top) / 2 + 20 * S, w: W * .88, h: (bottom - top) / 2 - 20 * S }]
                          : [{ x: W * .06, y: top, w: W * .42, h: bottom - top }, { x: W * .52, y: top, w: W * .42, h: bottom - top }];
    [A, B].forEach((D, k) => {
      const b = half[k], t = 1.0 + k * 1.5;
      K.card(tl, b, t, k ? { fill: C('--accent-fill') || C('--marker') } : {});
      const col = k ? 'var(--on-accent, var(--ink))' : 'var(--ink)';
      const vs = Math.min(b.h * .42, b.w * .3);
      const lb = K.el('ba-l', D.label || '', { left: b.x + 'px', width: b.w + 'px', top: b.y + b.h * .1 + 'px', fontSize: vs * .28 + 'px', color: col, opacity: .85 });
      const v = K.el('ba-v', '', { left: b.x + 'px', width: b.w + 'px', top: b.y + b.h * .5 - vs * .65 + 'px', fontSize: vs + 'px', color: col });
      const sb = D.sub ? K.el('ba-s', D.sub, { left: b.x + 'px', width: b.w + 'px', top: b.y + b.h * .78 + 'px', fontSize: vs * .2 + 'px', color: col }) : null;
      const target = parseFloat(D.value) || 0, o = { n: k ? (parseFloat(A.value) || 0) : 0 };
      const show = () => { v.innerHTML = Math.round(o.n).toLocaleString() + `<small>${D.unit || ''}</small>`; }; show();
      tl.fromTo([lb, v, sb].filter(Boolean), { opacity: 0 }, { opacity: 1, duration: .3 }, t + .2);
      tl.to(o, { n: target, duration: 1.0, ease: 'power2.out', onUpdate: show }, t + .3);
    });
    const ax = portrait ? W * .5 : W * .5, ay = portrait ? (half[0].y + half[0].h + half[1].y) / 2 : top + (bottom - top) / 2;
    const ar = K.drawable(K.path(portrait ? `M ${ax - 30 * S} ${ay - 14 * S} L ${ax} ${ay + 14 * S} L ${ax + 30 * S} ${ay - 14 * S}` : `M ${ax - 14 * S} ${ay - 30 * S} L ${ax + 14 * S} ${ay} L ${ax - 14 * S} ${ay + 30 * S}`, C('--pen-red'), K.SW * 1.2));
    tl.to(ar, { strokeDashoffset: 0, duration: .3 }, 2.3);
""",
    dur=lambda d: round(1.0 + 1.5 + 1.3 + 2.5, 2),
    examples={"weekly-report": {"title": "用 AI 之后，周报时间", "left": {"label": "之前", "value": 180, "unit": "分钟", "sub": "翻聊天记录、凑字数"},
                                "right": {"label": "之后", "value": 15, "unit": "分钟", "sub": "一句话交给 Claude"}}},
)

# ---------------------------------------------------------------- 6 数据叙事（折线）
L["data-story"] = dict(
    label="折线趋势", ref="L40 数据叙事",
    vars=V(("title", "标题", "Apex Dashboard 下载量"),
           ("points", "数据 JSON：[{x, y}]，4–12 个", [{"x": "1月", "y": 3}, {"x": "3月", "y": 8}, {"x": "5月", "y": 15}, {"x": "7月", "y": 26},
                                                    {"x": "9月", "y": 41}, {"x": "11月", "y": 68}]),
           ("unit", "单位（显示在最后一个点）", "K"),
           ("notes", "标注 JSON：[{at: 第几个点(从1数), text}]", [{"at": 3, "text": "上了插件市场首页"}, {"at": 6, "text": "出了视频教程"}]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .ds-x { position: absolute; text-align: center; color: var(--ink-soft); font-weight: 700; white-space: nowrap; }
  .ds-n { position: absolute; font-weight: 800; white-space: nowrap; background: var(--card); border: 3px solid var(--ink); border-radius: 10px; padding: .15em .5em; }
  .ds-v { position: absolute; font-weight: 900; white-space: nowrap; color: var(--pen-red); }""",
    js="""
    const P = K.parse(K.V.points), notes = K.parse(K.V.notes || '[]'), n = P.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const x0 = W * .1, x1 = W * (portrait ? .86 : .88), y1 = H * (portrait ? .78 : .82), y0 = T.bottom + (portrait ? 240 : 120) * S;
    const ymax = Math.max(...P.map(p => +p.y)) * 1.1, X = i => x0 + (x1 - x0) * i / (n - 1), Y = v => y1 - (y1 - y0) * v / ymax;
    const ax = K.drawable(K.path(`M ${x0} ${y0 - 20 * S} L ${x0} ${y1} L ${x1 + 30 * S} ${y1}`, C('--ink'), K.SW * .6));
    tl.to(ax, { strokeDashoffset: 0, duration: .5 }, .8);
    P.forEach((p, i) => { const e = K.el('ds-x', p.x, { left: X(i) - 60 * S + 'px', width: 120 * S + 'px', top: y1 + 16 * S + 'px', fontSize: 28 * S + 'px' }); tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .2 }, 1.0 + i * .05); });
    const d = P.map((p, i) => `${i ? 'L' : 'M'} ${X(i)} ${Y(+p.y)}`).join(' ');
    const area = K.path(d + ` L ${X(n - 1)} ${y1} L ${x0} ${y1} Z`, null, 0, C('--accent-fill') || C('--marker')); area.setAttribute('opacity', 0);
    const line = K.drawable(K.path(d, C('--pen-red'), K.SW * 1.2));
    const LD = .45 * (n - 1);
    tl.to(line, { strokeDashoffset: 0, duration: LD, ease: 'none' }, 1.4);
    tl.to(area, { opacity: .25, duration: .6 }, 1.4 + LD);
    P.forEach((p, i) => { const c = K.path(K.roughEllipse(X(i), Y(+p.y), 11 * S, 11 * S, 0), C('--pen-red'), 5 * S, C('--card')); tl.fromTo(c, { scale: 0, transformOrigin: `${X(i)}px ${Y(+p.y)}px` }, { scale: 1, duration: .2, ease: 'back.out(3)' }, 1.4 + .45 * i); });
    notes.forEach((nt, k) => {
      const i = Math.min(n - 1, Math.max(0, (nt.at || 1) - 1)), t = 1.4 + .45 * i + .15, fs = (portrait ? 34 : 30) * S;
      const e = K.el('ds-n', nt.text || '', { fontSize: fs + 'px' });
      const w = e.offsetWidth; e.style.left = Math.min(W - w - 20 * S, Math.max(20 * S, X(i) - w / 2)) + 'px'; e.style.top = Y(+P[i].y) - fs * 3.2 + 'px';
      const ln = K.drawable(K.path(`M ${X(i)} ${Y(+P[i].y) - 16 * S} L ${X(i)} ${Y(+P[i].y) - fs * 1.4}`, C('--ink'), K.SW * .4));
      tl.fromTo(e, { opacity: 0, y: 10 * S }, { opacity: 1, y: 0, duration: .3 }, t); tl.to(ln, { strokeDashoffset: 0, duration: .2 }, t);
    });
    const last = P[n - 1], vs = (portrait ? 96 : 88) * S;
    const v = K.el('ds-v', `${last.y}${K.V.unit || ''}`, { fontSize: vs + 'px' });
    v.style.left = Math.min(W - v.offsetWidth - 20 * S, X(n - 1) - v.offsetWidth * .5) + 'px'; v.style.top = Y(+last.y) - vs * 1.35 + 'px';
    tl.fromTo(v, { opacity: 0, scale: .4 }, { opacity: 1, scale: 1, duration: .4, ease: 'back.out(2)' }, 1.4 + LD + .2);
""",
    dur=lambda d: round(1.4 + 0.45 * (len(d["points"]) - 1) + 0.6 + 2.6, 2),
    examples={"apex-growth": {"title": "Apex Dashboard 下载量", "unit": "K",
                              "points": [{"x": "1月", "y": 3}, {"x": "3月", "y": 8}, {"x": "5月", "y": 15}, {"x": "7月", "y": 26}, {"x": "9月", "y": 41}, {"x": "11月", "y": 68}],
                              "notes": [{"at": 3, "text": "上了插件市场首页"}, {"at": 5, "text": "出了视频教程"}]}},
)

# ---------------------------------------------------------------- 7 下期预告
L["trailer"] = dict(
    label="下期预告", ref="X30 电影预告片",
    vars=V(("lines", "逐句闪现的字幕 JSON：[..]，2–5 句", ["你以为 AI 只能聊天", "其实它能替你上班", "下一期"]),
           ("title", "最后的大标题", "让 Bot 自己跑一整天"),
           ("date", "上线时间（可空）", "周五 晚 8 点"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .tr-bar { position: absolute; left: 0; width: 100%; background: #000; }
  .tr-line { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; letter-spacing: .08em; }
  .tr-date { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--pen-red); letter-spacing: .2em; }""",
    js="""
    const ls = K.parse(K.V.lines), n = ls.length, bh = H * (portrait ? .1 : .12);
    const b1 = K.el('tr-bar', null, { top: 0, height: bh + 'px' }), b2 = K.el('tr-bar', null, { bottom: 0, height: bh + 'px' });
    tl.fromTo(b1, { y: -bh }, { y: 0, duration: .4, ease: 'power2.out' }, 0); tl.fromTo(b2, { y: bh }, { y: 0, duration: .4, ease: 'power2.out' }, 0);
    const fs = (portrait ? 86 : 80) * S;
    ls.forEach((s, i) => {
      const e = K.el('tr-line', s, { top: H / 2 - fs * .7 + 'px', fontSize: fs + 'px' }), t = .5 + i * 1.1;
      tl.fromTo(e, { opacity: 0, scale: 1.25, filter: 'blur(8px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: .35, ease: 'power2.out' }, t);
      tl.to(e, { opacity: 0, duration: .2 }, t + .85);
    });
    const tt = .5 + n * 1.1 + .1;
    const T = K.title(K.V.title || '', { top: H / 2 - (portrait ? 130 : 110) * S, size: portrait ? 104 : 100 }); K.animTitle(tl, T, tt);
    if (K.V.date) { const d = K.el('tr-date', K.V.date, { top: T.bottom + 40 * S + 'px', fontSize: fs * .55 + 'px' }); tl.fromTo(d, { opacity: 0, letterSpacing: '.6em' }, { opacity: 1, letterSpacing: '.2em', duration: .6 }, tt + .6); }
""",
    dur=lambda d: round(0.5 + len(d["lines"]) * 1.1 + 0.1 + 1.2 + 2.2, 2),
    examples={"next-episode": {"lines": ["你以为 AI 只能聊天", "其实它能替你上班", "下一期"], "title": "让 Bot 自己跑一整天", "date": "周五 晚 8 点"}},
)

# ---------------------------------------------------------------- 8 天气预报
L["mood-forecast"] = dict(
    label="天气预报", ref="X25 天气预报",
    vars=V(("title", "标题", "学 AI 的心情天气预报"),
           ("days", "JSON：[{label, icon, temp, note?}]，3–5 天", [
               {"label": "第 1 周", "icon": "☀️", "temp": "28°", "note": "什么都新鲜"}, {"label": "第 2 周", "icon": "⛅", "temp": "21°", "note": "提示词不灵"},
               {"label": "第 3 周", "icon": "🌧", "temp": "12°", "note": "想放弃"}, {"label": "第 4 周", "icon": "🌈", "temp": "30°", "note": "跑通第一个工作流"}]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .mf-l { position: absolute; text-align: center; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .mf-i { position: absolute; display: flex; align-items: center; justify-content: center; }
  .mf-t { position: absolute; text-align: center; font-weight: 900; white-space: nowrap; }
  .mf-n { position: absolute; text-align: center; line-height: 1.25; }""",
    js="""
    const ds = K.parse(K.V.days), n = ds.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const top = T.bottom + 60 * S, bottom = H * .9, gap = 28 * S;
    ds.forEach((d, i) => {
      const b = portrait ? { x: W * .06, y: top + i * ((bottom - top + gap) / n), w: W * .88, h: (bottom - top + gap) / n - gap }
                         : { x: W * .06 + i * ((W * .88 + gap) / n), y: top, w: (W * .88 + gap) / n - gap, h: bottom - top };
      const t = 1.1 + i * .55; K.card(tl, b, t);
      const s = portrait ? b.h : b.w;
      const u = Math.min(b.h, b.w * .25);
      const els = portrait ? [
        K.el('mf-l', d.label || '', { left: b.x + b.w * .02 + 'px', width: b.w * .2 + 'px', top: b.y + b.h / 2 - u * .14 + 'px', fontSize: u * .19 + 'px' }),
        K.el('mf-i', d.icon || '', { left: b.x + b.w * .22 + 'px', top: b.y + 'px', width: b.w * .2 + 'px', height: b.h + 'px', fontSize: u * .5 + 'px' }),
        K.el('mf-t', d.temp || '', { left: b.x + b.w * .42 + 'px', width: b.w * .22 + 'px', top: b.y + b.h / 2 - u * .24 + 'px', fontSize: u * .34 + 'px' }),
        K.el('mf-n', d.note || '', { left: b.x + b.w * .66 + 'px', width: b.w * .32 + 'px', top: b.y + b.h / 2 - u * .14 + 'px', fontSize: u * .15 + 'px', textAlign: 'left' })]
      : [
        K.el('mf-l', d.label || '', { left: b.x + 'px', width: b.w + 'px', top: b.y + b.h * .07 + 'px', fontSize: s * .12 + 'px' }),
        K.el('mf-i', d.icon || '', { left: b.x + 'px', top: b.y + b.h * .18 + 'px', width: b.w + 'px', height: b.w * .6 + 'px', fontSize: b.w * .38 + 'px' }),
        K.el('mf-t', d.temp || '', { left: b.x + 'px', width: b.w + 'px', top: b.y + b.h * .52 + 'px', fontSize: s * .24 + 'px' }),
        K.el('mf-n', d.note || '', { left: b.x + b.w * .08 + 'px', width: b.w * .84 + 'px', top: b.y + b.h * .76 + 'px', fontSize: s * .1 + 'px' })];
      tl.fromTo(els, { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .3, stagger: .06 }, t + .2);
      tl.fromTo(els[1], { rotation: -15 }, { rotation: 0, duration: .5, ease: 'elastic.out(1, .5)' }, t + .25);
    });
""",
    dur=lambda d: round(1.1 + len(d["days"]) * 0.55 + 0.6 + 2.4, 2),
    examples={"learning-mood": {"title": "学 AI 的心情天气预报", "days": [
        {"label": "第 1 周", "icon": "☀️", "temp": "28°", "note": "什么都新鲜"}, {"label": "第 2 周", "icon": "⛅", "temp": "21°", "note": "提示词不灵"},
        {"label": "第 3 周", "icon": "🌧", "temp": "12°", "note": "想放弃"}, {"label": "第 4 周", "icon": "🌈", "temp": "30°", "note": "跑通第一个工作流"}]}},
)

# ---------------------------------------------------------------- 9 比分牌
L["scoreboard"] = dict(
    label="比分牌", ref="X27 体育直播",
    vars=V(("title", "顶部小字（赛事名）", "长文写作 · 第 3 回合"),
           ("left", "左方 JSON：{name, score}", {"name": "Claude", "score": 3}),
           ("right", "右方 JSON：{name, score}", {"name": "ChatGPT", "score": 2}),
           ("comment", "解说一句话", "Claude 在逻辑连贯上再拿一分！"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .sb-name { position: absolute; text-align: center; font-weight: 900; white-space: nowrap; }
  .sb-score { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; background: var(--ink); color: var(--paper); border-radius: 14px; font-variant-numeric: tabular-nums; }
  .sb-top { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--ink-soft); letter-spacing: .1em; white-space: nowrap; }
  .sb-low { position: absolute; display: flex; align-items: center; font-weight: 800; color: var(--on-accent, var(--ink)); background: var(--accent-fill, var(--marker)); padding: 0 .8em; white-space: nowrap; }
  .sb-low b { background: var(--pen-red); color: #fff; padding: .1em .5em; margin-right: .6em; border-radius: 6px; }""",
    js="""
    const A = K.parse(K.V.left), B = K.parse(K.V.right);
    const cy = portrait ? H * .42 : H * .45, ss = (portrait ? 220 : 200) * S;
    const top = K.el('sb-top', K.V.title || '', { top: cy - ss * 1.25 + 'px', fontSize: (portrait ? 40 : 36) * S + 'px' });
    tl.fromTo(top, { opacity: 0 }, { opacity: 1, duration: .3 }, .2);
    const pos = portrait ? [[W * .27, cy], [W * .73, cy]] : [[W * .32, cy], [W * .68, cy]];
    [A, B].forEach((D, k) => {
      const [x, y] = pos[k], t = .5 + k * .2;
      const sc = K.el('sb-score', '0', { left: x - ss / 2 + 'px', top: y - ss / 2 + 'px', width: ss + 'px', height: ss + 'px', fontSize: ss * .66 + 'px' });
      const nm = K.el('sb-name', D.name || '', { left: x - ss + 'px', width: ss * 2 + 'px', top: y + ss * .62 + 'px', fontSize: ss * .26 + 'px' });
      tl.fromTo([sc, nm], { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .35, ease: 'back.out(2)' }, t);
      const o = { n: 0 }, tgt = parseInt(D.score || 0, 10);
      tl.to(o, { n: tgt, duration: .6 + tgt * .12, ease: 'steps(' + Math.max(1, tgt) + ')', onUpdate: () => sc.textContent = Math.round(o.n) }, t + .4);
    });
    const colon = K.el('sb-name', ':', { left: W / 2 - 40 * S + 'px', width: 80 * S + 'px', top: cy - ss * .5 + 'px', fontSize: ss * .6 + 'px' });
    tl.fromTo(colon, { opacity: 0 }, { opacity: 1, duration: .3 }, .8);
    if (K.V.comment) {
      const fs = (portrait ? 50 : 44) * S, low = K.el('sb-low', null, { left: W * .06 + 'px', top: portrait ? H * .74 + 'px' : H * .8 + 'px', height: fs * 2 + 'px', fontSize: fs + 'px', maxWidth: W * .88 + 'px' });
      low.innerHTML = '<b>解说</b>' + String(K.V.comment).replace(/</g, '&lt;');
      tl.fromTo(low, { x: -W }, { x: 0, duration: .45, ease: 'power3.out' }, 2.0);
    }
""",
    dur=lambda d: round(2.0 + 0.5 + 3.0, 2),
    examples={"writing-match": {"title": "长文写作 · 第 3 回合", "left": {"name": "Claude", "score": 3}, "right": {"name": "ChatGPT", "score": 2}, "comment": "Claude 在逻辑连贯上再拿一分！"}},
)

# ---------------------------------------------------------------- 10 漫画分格
L["comic-panels"] = dict(
    label="漫画分格", ref="X18 漫画书 / X7 英雄漫画",
    vars=V(("panels", "分格 JSON：[{icon, text, caption?}]，2–4 格；text 是对白", [
               {"icon": "😩", "text": "又要写周报了……", "caption": "周五下午 5 点"},
               {"icon": "🤖", "text": "交给我，30 秒。"},
               {"icon": "😎", "text": "这就下班！", "caption": "5 点 01 分"}]),
           ("boom", "最后一格的拟声字（可空）", "搞定!"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .cp-ic { position: absolute; display: flex; align-items: flex-end; justify-content: center; }
  .cp-bub { position: absolute; background: #fff; color: #111; border: 4px solid #111; border-radius: 40px; padding: .35em .7em; font-weight: 800; line-height: 1.25; }
  .cp-cap { position: absolute; background: var(--accent-fill, var(--marker)); color: var(--on-accent, var(--ink)); font-weight: 800; padding: .15em .5em; border: 3px solid var(--ink); white-space: nowrap; }
  .cp-boom { position: absolute; font-weight: 900; color: var(--pen-red); -webkit-text-stroke: 6px var(--ink); paint-order: stroke fill; white-space: nowrap; }""",
    js="""
    const ps = K.parse(K.V.panels), n = ps.length, g = 22 * S, m = W * .05, top = H * (portrait ? .08 : .07), bottom = H * (portrait ? .92 : .93);
    const boxes = [];
    if (portrait) { const h = (bottom - top - g * (n - 1)) / n; ps.forEach((_, i) => boxes.push({ x: m, y: top + i * (h + g), w: W - 2 * m, h })); }
    else if (n <= 3) { const w = (W - 2 * m - g * (n - 1)) / n; ps.forEach((_, i) => boxes.push({ x: m + i * (w + g), y: top, w, h: bottom - top })); }
    else { const w = (W - 2 * m - g) / 2, h = (bottom - top - g) / 2; ps.forEach((_, i) => boxes.push({ x: m + (i % 2) * (w + g), y: top + Math.floor(i / 2) * (h + g), w, h })); }
    ps.forEach((p, i) => {
      const b = boxes[i], t = .3 + i * 1.1;
      K.card(tl, b, t);
      const isz = Math.min(b.h * .55, b.w * .55);
      const ic = K.el('cp-ic', p.icon || '', { left: b.x + 'px', width: b.w + 'px', top: b.y + b.h - isz * 1.05 + 'px', height: isz + 'px', fontSize: isz * .85 + 'px' });
      tl.fromTo(ic, { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .35, ease: 'back.out(2)' }, t + .2);
      const fs = Math.min((portrait ? 56 : 54) * S, b.w * .1);
      const bb = K.el('cp-bub', p.text || '', { left: b.x + b.w * .08 + 'px', top: b.y + b.h * (portrait ? .12 : .1) + 'px', maxWidth: b.w * .84 + 'px', fontSize: fs + 'px' });
      tl.fromTo(bb, { scale: 0, transformOrigin: '30% 100%' }, { scale: 1, duration: .3, ease: 'back.out(2.5)' }, t + .45);
      if (p.caption) { const cp = K.el('cp-cap', p.caption, { left: b.x + 'px', top: b.y + 'px', fontSize: fs * .7 + 'px' }); tl.fromTo(cp, { opacity: 0 }, { opacity: 1, duration: .2 }, t + .15); }
    });
    if (K.V.boom) {
      const b = boxes[n - 1], fs = Math.min(b.w * .22, (portrait ? 150 : 140) * S), t = .3 + n * 1.1;
      const e = K.el('cp-boom', K.V.boom, { left: b.x + b.w * .45 + 'px', top: b.y + b.h * .42 + 'px', fontSize: fs + 'px', transform: 'rotate(-10deg)' });
      tl.fromTo(e, { opacity: 0, scale: 3 }, { opacity: 1, scale: 1, duration: .25, ease: 'power3.in' }, t);
    }
""",
    dur=lambda d: round(0.3 + len(d["panels"]) * 1.1 + (0.4 if d.get("boom") else 0) + 2.2, 2),
    examples={"weekly-report": {"panels": [{"icon": "😩", "text": "又要写周报了……", "caption": "周五下午 5 点"}, {"icon": "🤖", "text": "交给我，30 秒。"},
                                           {"icon": "😎", "text": "这就下班！", "caption": "5 点 01 分"}], "boom": "搞定!"}},
)

# ---------------------------------------------------------------- 11 逻辑推导
L["proof-steps"] = dict(
    label="逻辑推导", ref="X31 数学证明讲课",
    vars=V(("title", "标题", "为什么要先跑通一次再自动化？"),
           ("steps", "推导 JSON：[{text, why?}]，2–5 步", [
               {"text": "自动化 = 让它在你不看的时候干活", "why": "定义"},
               {"text": "没跑通过，就不知道它会在哪出错", "why": "前提"},
               {"text": "你不看的时候出错，就没人发现", "why": "推出"}]),
           ("conclusion", "结论", "所以：先手动跑通，再交给定时任务"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .pf-n { position: absolute; font-weight: 900; color: var(--pen-red); white-space: nowrap; }
  .pf-t { position: absolute; font-weight: 700; line-height: 1.3; }
  .pf-w { position: absolute; color: var(--ink-soft); font-weight: 700; white-space: nowrap; text-align: right; }
  .pf-c { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: var(--on-accent, var(--ink)); line-height: 1.3; }""",
    js="""
    const st = K.parse(K.V.steps), n = st.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const x = W * (portrait ? .08 : .14), w = W * (portrait ? .84 : .72), top = T.bottom + 70 * S;
    const ch = (portrait ? 220 : 160) * S, avail = H * .93 - top - ch - 40 * S, rh = Math.min(avail / n, (portrait ? 230 : 150) * S);
    const fs = Math.min(rh * .34, (portrait ? 58 : 50) * S);
    st.forEach((s, i) => {
      const y = top + i * rh, t = 1.1 + i * .9;
      const nn = K.el('pf-n', i === n - 1 ? '∴' : (i === 0 ? '∵' : '⇒'), { left: x + 'px', top: y + 'px', fontSize: fs * 1.3 + 'px' });
      const tx = K.el('pf-t', s.text || '', { left: x + fs * 1.8 + 'px', top: y + fs * .1 + 'px', width: w - fs * 1.8 - (portrait ? 0 : 160 * S) + 'px', fontSize: fs + 'px' });
      const wy = s.why ? K.el('pf-w', s.why, portrait ? { left: x + fs * 1.8 + 'px', top: y + fs * 1.5 + 'px', fontSize: fs * .6 + 'px', textAlign: 'left' } : { left: x + w - 150 * S + 'px', width: 150 * S + 'px', top: y + fs * .2 + 'px', fontSize: fs * .65 + 'px' }) : null;
      tl.fromTo(nn, { opacity: 0, scale: .3 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2.5)' }, t);
      tl.fromTo(tx, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: .55, ease: 'power1.out' }, t + .1);
      if (wy) tl.fromTo(wy, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .5);
      if (i < n - 1) { const ar = K.drawable(K.path(`M ${x + fs * .55} ${y + fs * 1.6} L ${x + fs * .55} ${y + rh - fs * .2}`, C('--ink-soft'), K.SW * .5)); tl.to(ar, { strokeDashoffset: 0, duration: .25 }, t + .65); }
    });
    const cy = top + n * rh + 30 * S, cb = { x, y: cy, w, h: ch }, tc = 1.1 + n * .9 + .2;
    K.card(tl, cb, tc, { fill: C('--accent-fill') || C('--marker') });
    const c = K.el('pf-c', K.V.conclusion || '', { left: x + 30 * S + 'px', top: cy + 'px', width: w - 60 * S + 'px', height: ch + 'px', fontSize: Math.min(ch * .3, (portrait ? 54 : 50) * S) + 'px' });
    tl.fromTo(c, { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .35 }, tc + .25);
    const q = K.path(`M ${x + w - 40 * S} ${cy + ch - 40 * S} h ${22 * S} v ${22 * S} h ${-22 * S} Z`, null, 0, C('--ink'));
    tl.fromTo(q, { opacity: 0 }, { opacity: 1, duration: .2 }, tc + .7);
""",
    dur=lambda d: round(1.1 + len(d["steps"]) * 0.9 + 0.2 + 0.9 + 2.4, 2),
    examples={"run-first": {"title": "为什么要先跑通一次再自动化？", "steps": [
        {"text": "自动化 = 让它在你不看的时候干活", "why": "定义"}, {"text": "没跑通过，就不知道它会在哪出错", "why": "前提"},
        {"text": "你不看的时候出错，就没人发现", "why": "推出"}], "conclusion": "所以：先手动跑通，再交给定时任务"}},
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
