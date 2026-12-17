#!/usr/bin/env python3
"""第十一批版式（12-04 晚）：片头 / 包装类 9 个。
方向来自 Lemo-Opuscar 里「本质是动效」的 9 个风格（style.json 的名字和一句话简介，MIT 数据），
动画全部由 OneDraft 原创实现，没有使用它的 STYLE.md / DEMO.md / 提示词。
运行：python3 motion/tools/_gen_batch11.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")


def _n(d, k, dflt=3):
    v = d.get(k)
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: return dflt
    return len(v) if isinstance(v, list) else dflt


# ---------------------------------------------------------------- 1 间谍片头
L["spy-titles"] = dict(
    label="间谍片头", ref="Lemo 60s 间谍片头：几何碎片飞入拼成片名",
    vars=V(("kicker", "片名上方小字（可空）", "你的账号名 出品"),
           ("title", "片名（短）", "偷走你时间的 Bot"),
           ("subtitle", "片名下方一句（可空）", "一场 24 小时的追踪"),
           BG),
    css="""  .sy-k { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; letter-spacing: .4em; color: var(--ink); }
  .sy-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; letter-spacing: .08em; color: var(--on-accent, #fff); white-space: nowrap; }
  .sy-t span { display: inline-block; }
  .sy-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 700; letter-spacing: .2em; color: var(--ink-soft); }""",
    js="""
    const ink = C('--ink'), red = C('--pen-red'), acc = C('--accent-fill') || C('--marker'), blue = C('--pen-blue');
    const cols = [red, ink, acc, blue, ink];
    // 第一段：圆和长条从两侧横扫（像追逐）
    for (let i = 0; i < 6; i++) {
      const y = H * (.18 + .13 * i), r = (portrait ? 90 : 70) * S * (1 + (i % 3) * .5), dir = i % 2 ? 1 : -1, t0 = .1 + i * .18;
      const sh = i % 3 === 1 ? K.path(K.shape(W / 2 - r * 2, y - r * .35, r * 4, r * .7, 0), null, 0, cols[i % 5]) : K.path(K.roughEllipse(W / 2, y, r, r, 0), null, 0, cols[i % 5]);
      tl.fromTo(sh, { x: -dir * (W * .8), opacity: 1 }, { x: dir * (W * .8), duration: 1.6 + (i % 2) * .4, ease: 'power1.inOut' }, t0);
      tl.set(sh, { opacity: 0 }, t0 + 2.1);
    }
    // 第二段：钥匙孔放大再收掉
    const kc = H * .45, kr = Math.min(W, H) * .1;
    const key = K.path(`M ${W / 2 - kr} ${kc} A ${kr} ${kr} 0 1 1 ${W / 2 + kr} ${kc} L ${W / 2 + kr * .55} ${kc + kr * 2.4} L ${W / 2 - kr * .55} ${kc + kr * 2.4} Z`, null, 0, ink);
    tl.fromTo(key, { scale: 0, svgOrigin: `${W / 2} ${kc + kr}`, transformOrigin: '50% 50%' }, { scale: 1.6, duration: .45, ease: 'power3.out' }, 1.9);
    tl.to(key, { scale: 0, rotation: 90, duration: .35, ease: 'power2.in' }, 2.55);
    // 第三段：碎片飞入拼成色带
    const bh = (portrait ? 190 : 170) * S, by = H * (portrait ? .46 : .44), bx0 = W * .04, bx1 = W * .96, n = 7, sk = bh * .35, sw = (bx1 - bx0 + sk) / n;
    for (let i = 0; i < n; i++) {
      const xa = bx0 + i * sw, xb = xa + sw + 2;
      const p = K.path(`M ${xa} ${by} L ${xb} ${by} L ${xb - sk} ${by + bh} L ${xa - sk} ${by + bh} Z`, null, 0, acc);
      const dx = (K.rnd() - .5) * W * 1.4, dy = (i % 2 ? -1 : 1) * H * (.4 + K.rnd() * .3);
      tl.fromTo(p, { x: dx, y: dy, rotation: (K.rnd() - .5) * 220, svgOrigin: `${(xa + xb) / 2} ${by + bh / 2}`, transformOrigin: '50% 50%', opacity: 1 }, { x: 0, y: 0, rotation: 0, duration: .55, ease: 'power3.out' }, 2.75 + i * .05);
    }
    // 片名逐字落下
    const ch = [...(K.V.title || '')], fs = Math.min(bh * .62, (bx1 - bx0) * .92 / Math.max(3, ch.length));
    const t = K.el('sy-t', null, { top: by + (bh - fs * 1.15) / 2 + 'px', fontSize: fs + 'px' });
    const spans = ch.map((c) => { const s = document.createElement('span'); s.textContent = c === ' ' ? '\\u00a0' : c; t.appendChild(s); return s; });
    tl.fromTo(spans, { y: -fs * .8, opacity: 0 }, { y: 0, opacity: 1, duration: .25, ease: 'back.out(2.5)', stagger: .05 }, 3.35);
    if (K.V.kicker) { const k = K.el('sy-k', K.V.kicker, { top: by - 80 * S + 'px', fontSize: (portrait ? 30 : 26) * S + 'px' }); tl.fromTo(k, { opacity: 0, letterSpacing: '1.2em' }, { opacity: 1, letterSpacing: '.4em', duration: .6 }, 3.3); }
    if (K.V.subtitle) { const s = K.el('sy-s', K.V.subtitle, { top: by + bh + 34 * S + 'px', fontSize: (portrait ? 38 : 32) * S + 'px' }); tl.fromTo(s, { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .5 }, 3.9 + ch.length * .05); }
""",
    dur=lambda d: round(4.6 + len(d.get("title") or "") * .05 + 1.8, 2),
    examples={"bot": {"kicker": "你的账号名 出品", "title": "偷走你时间的 Bot", "subtitle": "一场 24 小时的追踪"}},
)

# ---------------------------------------------------------------- 2 文字闪切
L["text-flash-cuts"] = dict(
    label="文字闪切", ref="Lemo 文字闪切：一句一闪、硬切推进",
    vars=V(("words", "依次闪出的词 JSON：[\"…\"] 3–8 个", ["一个提示词", "一个 Skill", "一个定时任务", "一整晚"]),
           ("final", "最后停住的一句", "它替你干完了"),
           ("hold", "每个词停几秒", "0.55"),
           BG),
    css="""  .fc-w { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; line-height: 1; }
  .fc-inv { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: var(--ink); }
  .fc-f { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--ink); }""",
    js="""
    const ws = K.parse(K.V.words) || [], hold = Math.max(.3, parseFloat(K.V.hold) || .55);
    const spots = portrait ? [[.5, .42], [.08, .26], [.92, .62], [.5, .55], [.08, .7], [.92, .3]] : [[.5, .45], [.06, .3], [.94, .66], [.5, .58], [.06, .7], [.94, .28]];
    let t = .15;
    ws.forEach((w, i) => {
      const inv = i % 2 === 1, bg = inv ? K.el('fc-inv') : null;
      const [sx, sy] = spots[i % spots.length], fs = Math.min(W * (sx === .5 ? .82 : .6) / Math.max(2, [...w].length), (portrait ? 170 : 190) * S);
      const e = K.el('fc-w', w, { fontSize: fs + 'px', color: inv ? C('--paper') || '#fff' : C('--ink') });
      const x = sx === .5 ? (W - e.offsetWidth) / 2 : sx < .5 ? W * sx : W * sx - e.offsetWidth;
      e.style.left = x + 'px'; e.style.top = H * sy - e.offsetHeight / 2 + 'px';
      const els = bg ? [bg, e] : [e];
      tl.set(els, { opacity: 0 }, 0); tl.set(els, { opacity: 1 }, t); tl.fromTo(e, { scale: 1.12 }, { scale: 1, duration: hold, ease: 'power2.out' }, t); tl.set(els, { opacity: 0 }, t + hold);
      t += hold + .04;
    });
    const fs = Math.min(W * .86 / Math.max(3, [...(K.V.final || '')].length), (portrait ? 120 : 130) * S);
    const f = K.el('fc-f', K.V.final || '', { top: H * .45 - fs * .6 + 'px', fontSize: fs + 'px' });
    tl.fromTo(f, { opacity: 0, scale: 1.25, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: .35, ease: 'power3.out' }, t + .1);
    const uw = Math.min(W * .8, fs * [...(K.V.final || '')].length * .95); const ul = K.drawable(K.path(K.roughLine((W - uw) / 2, H * .45 + fs * .75, (W + uw) / 2, H * .45 + fs * .75, 3 * S), C('--pen-red'), K.SW * 1.2));
    tl.to(ul, { strokeDashoffset: 0, duration: .4 }, t + .45);
""",
    dur=lambda d: round(.15 + _n(d, "words", 4) * (max(.3, float(d.get("hold") or .55)) + .04) + 2.4, 2),
    examples={"night": {"words": ["一个提示词", "一个 Skill", "一个定时任务", "一整晚"], "final": "它替你干完了", "hold": "0.55"}},
)

# ---------------------------------------------------------------- 3 节奏综艺
L["game-show"] = dict(
    label="节奏综艺", ref="Lemo 节奏综艺：踩拍登场 + 成绩单",
    vars=V(("title", "标题（可空）", "AI 这三年，踩着拍子来"),
           ("items", "依次登场 JSON：[{label, tag?}] 3–8 个", [
               {"label": "ChatGPT", "tag": "2022"}, {"label": "Claude", "tag": "2023"}, {"label": "Sora", "tag": "2024"},
               {"label": "Agent", "tag": "2025"}, {"label": "你的 Bot", "tag": "2026"}]),
           ("grade", "成绩单大字", "S"),
           ("result", "成绩单一句", "全连击：你一个都没错过"),
           ("beat", "每拍秒数", "0.6"),
           BG),
    css="""  .gs-n { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); white-space: nowrap; }
  .gs-tag { position: absolute; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .gs-hit { position: absolute; font-weight: 900; color: var(--accent-fill, var(--pen-red)); letter-spacing: .06em; white-space: nowrap; }
  .gs-cb { position: absolute; font-weight: 900; color: var(--ink); font-variant-numeric: tabular-nums; white-space: nowrap; }
  .gs-g { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--on-accent, var(--ink)); }
  .gs-r { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--ink); }""",
    js="""
    const it = K.parse(K.V.items) || [], n = it.length, bt = Math.max(.35, parseFloat(K.V.beat) || .6);
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const acc = C('--accent-fill') || C('--marker'), lanes = 3, ink = C('--ink');
    const top = (K.V.title ? T.bottom : H * .05) + 30 * S, bot = H * .9;
    // 竖版：音符从上落到判定线；横版：从右滑到判定线
    const hitPos = portrait ? bot - 120 * S : W * .2, travel = 1.4;
    const lw = portrait ? W * .26 : (bot - top) / lanes * .8, lh = portrait ? 110 * S : (bot - top) / lanes * .62;
    for (let l = 0; l < lanes; l++) {
      const g = portrait ? K.path(`M ${W * (.2 + .3 * l)} ${top} L ${W * (.2 + .3 * l)} ${bot}`, C('--ink-soft'), K.SW * .35)
                         : K.path(`M ${W * .08} ${top + (l + .5) * (bot - top) / lanes} L ${W * .98} ${top + (l + .5) * (bot - top) / lanes}`, C('--ink-soft'), K.SW * .35);
      g.setAttribute('opacity', .35);
    }
    const hl = portrait ? K.path(`M ${W * .04} ${hitPos} L ${W * .96} ${hitPos}`, acc, K.SW * 1.4) : K.path(`M ${hitPos} ${top} L ${hitPos} ${bot}`, acc, K.SW * 1.4);
    tl.fromTo(hl, { opacity: 0 }, { opacity: 1, duration: .3 }, .2);
    const cb = K.el('gs-cb', '', { fontSize: (portrait ? 54 : 48) * S + 'px' });
    cb.style.right = 50 * S + 'px'; cb.style.top = (portrait ? top + 10 * S : top) + 'px';
    it.forEach((x, i) => {
      const l = i % lanes, th = .9 + travel + i * bt, fs = Math.min(lh * .38, lw / Math.max(3, [...(x.label || '')].length) * 1.3);
      const cx = portrait ? W * (.2 + .3 * l) : null, cy = portrait ? null : top + (l + .5) * (bot - top) / lanes;
      const bx = portrait ? cx - lw / 2 : hitPos - lw / 2, byv = portrait ? hitPos - lh / 2 : cy - lh / 2;
      const card = K.path(K.shape(bx, byv, lw, lh, 14 * S), ink, K.SW * .7, C('--card'));
      const lab = K.el('gs-n', x.label || '', { left: bx + 'px', top: byv + 'px', width: lw + 'px', height: lh + 'px', fontSize: fs + 'px' });
      const from = portrait ? { y: -(hitPos - top) } : { x: W * .8 };
      tl.fromTo([card, lab], Object.assign({ opacity: 1 }, from), { x: 0, y: 0, duration: travel, ease: 'none' }, th - travel);
      tl.set([card, lab], { opacity: 0 }, 0);
      tl.set([card, lab], { opacity: 1 }, th - travel);
      // 命中：闪亮 + PERFECT + 扩散圈
      tl.to(card, { attr: { fill: acc }, duration: .05 }, th);
      tl.to([card, lab], { scale: 1.25, opacity: 0, svgOrigin: `${bx + lw / 2} ${byv + lh / 2}`, transformOrigin: '50% 50%', duration: .35, ease: 'power2.out' }, th + .05);
      const ring = K.path(K.roughEllipse(bx + lw / 2, byv + lh / 2, lw * .5, lw * .5, 0), acc, K.SW * .8);
      tl.fromTo(ring, { scale: .3, opacity: 1, svgOrigin: `${bx + lw / 2} ${byv + lh / 2}`, transformOrigin: '50% 50%' }, { scale: 1.4, opacity: 0, duration: .45 }, th);
      const hp = K.el('gs-hit', 'PERFECT', { fontSize: (portrait ? 40 : 34) * S + 'px' });
      hp.style.left = bx + lw / 2 - hp.offsetWidth / 2 + 'px'; hp.style.top = byv - (portrait ? 70 : 50) * S + 'px';
      tl.fromTo(hp, { opacity: 0, y: 10 * S }, { opacity: 1, y: -10 * S, duration: .25 }, th); tl.to(hp, { opacity: 0, duration: .2 }, th + .45);
      if (x.tag) { const tg = K.el('gs-tag', x.tag, { fontSize: fs * .7 + 'px' }); tg.style.left = bx + lw / 2 - tg.offsetWidth / 2 + 'px'; tg.style.top = byv + lh + 8 * S + 'px';
        tl.fromTo(tg, { opacity: 0 }, { opacity: 1, duration: .1 }, th); tl.to(tg, { opacity: 0, duration: .2 }, th + .5); }
      tl.call(() => { cb.textContent = `COMBO ×${i + 1}`; }, null, th); tl.set(cb, { scale: 1.3, transformOrigin: '100% 50%' }, th); tl.to(cb, { scale: 1, duration: .2 }, th + .02);
    });
    tl.set(cb, { textContent: '' }, 0);
    const te = .9 + travel + (n - 1) * bt + .7, gr = Math.min(W, H) * .2;
    tl.to([...document.querySelectorAll('#ink path')].filter((p) => p !== hl).slice(0, lanes).concat([hl, cb]), { opacity: 0, duration: .3 }, te - .3);
    const gd = K.path(K.roughEllipse(W / 2, H * .46, gr, gr, 3 * S), ink, K.SW, acc);
    const g = K.el('gs-g', K.V.grade || 'S', { left: W / 2 - gr + 'px', top: H * .46 - gr + 'px', width: 2 * gr + 'px', height: 2 * gr + 'px', fontSize: gr * 1.2 + 'px' });
    tl.fromTo([gd, g], { scale: 0, rotation: -30, svgOrigin: `${W / 2} ${H * .46}`, transformOrigin: '50% 50%' }, { scale: 1, rotation: 0, duration: .5, ease: 'back.out(2)' }, te);
    if (K.V.result) { const r = K.el('gs-r', K.V.result, { top: H * .46 + gr + 40 * S + 'px', fontSize: (portrait ? 46 : 40) * S + 'px' }); tl.fromTo(r, { opacity: 0 }, { opacity: 1, duration: .4 }, te + .4); }
""",
    dur=lambda d: round(.9 + 1.4 + (_n(d, "items", 5) - 1) * max(.35, float(d.get("beat") or .6)) + .7 + 2.2, 2),
    examples={"ai": {"title": "AI 这三年，踩着拍子来", "items": [
        {"label": "ChatGPT", "tag": "2022"}, {"label": "Claude", "tag": "2023"}, {"label": "Sora", "tag": "2024"},
        {"label": "Agent", "tag": "2025"}, {"label": "你的 Bot", "tag": "2026"}], "grade": "S", "result": "全连击：你一个都没错过", "beat": "0.6"}},
)

# ---------------------------------------------------------------- 4 字幕新闻
L["caption-news"] = dict(
    label="字幕新闻", ref="Lemo 字幕新闻：静音也能看懂的大字新闻",
    vars=V(("kicker", "左上角标签", "一分钟新闻"),
           ("lines", "大字句子 JSON：[\"…\"] 2–5 句，数字会自动高亮", ["美国一年死掉 130 万箱蜜蜂", "蜂箱总数却涨了 6%", "因为养蜂人每年都在补"]),
           ("source", "来源（可空）", "来源：美国农业部"),
           BG),
    css="""  .cn-k { position: absolute; font-weight: 900; color: var(--on-accent, #fff); background: var(--accent-fill, var(--pen-red)); padding: .15em .6em; white-space: nowrap; }
  .cn-l { position: absolute; font-weight: 900; color: var(--paper, #fff); line-height: 1.25; }
  .cn-l span.b { display: inline; background: var(--ink); box-decoration-break: clone; -webkit-box-decoration-break: clone; padding: .06em .3em; }
  .cn-l .num { color: var(--marker); display: inline-block; }
  .cn-s { position: absolute; font-weight: 700; color: var(--ink-soft); }""",
    js="""
    const ls = K.parse(K.V.lines) || [], n = ls.length, pad = W * .07;
    const k = K.el('cn-k', K.V.kicker || '', { left: pad + 'px', top: H * (portrait ? .1 : .08) + 'px', fontSize: (portrait ? 36 : 30) * S + 'px' });
    tl.fromTo(k, { opacity: 0, x: -30 * S }, { opacity: 1, x: 0, duration: .35 }, .1);
    const fs = (portrait ? 74 : 64) * S, top0 = H * (portrait ? .2 : .2), lineH = (H * (portrait ? .62 : .62)) / Math.max(1, n);
    ls.forEach((s, i) => {
      const e = K.el('cn-l', null, { left: pad + 'px', width: W - 2 * pad + 'px', top: top0 + i * lineH + 'px', fontSize: fs + 'px' });
      const b = document.createElement('span'); b.className = 'b'; e.appendChild(b);
      const nums = [];
      s.split(/(\\d[\\d,.]*\\s*[%万亿千百个箱倍人年天秒分元]*)/).forEach((part, j) => {
        if (!part) return;
        if (j % 2) { const x = document.createElement('span'); x.className = 'num'; x.textContent = part; b.appendChild(x); nums.push(x); }
        else b.appendChild(document.createTextNode(part));
      });
      const t = .5 + i * 1.6;
      tl.fromTo(e, { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .3, ease: 'power3.out' }, t);
      nums.forEach((x) => tl.fromTo(x, { scale: 1.6, transformOrigin: '0% 80%' }, { scale: 1, duration: .4, ease: 'back.out(2)' }, t + .25));
      if (i < n - 1) tl.to(e, { opacity: .45, duration: .3 }, t + 1.5);
    });
    if (K.V.source) { const s = K.el('cn-s', K.V.source, { left: pad + 'px', top: H * .9 + 'px', fontSize: (portrait ? 28 : 24) * S + 'px' }); tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: .4 }, .5 + n * 1.6); }
""",
    dur=lambda d: round(.5 + _n(d, "lines", 3) * 1.6 + 2.0, 2),
    examples={"bees": {"kicker": "一分钟新闻", "lines": ["美国一年死掉 130 万箱蜜蜂", "蜂箱总数却涨了 6%", "因为养蜂人每年都在补"], "source": "来源：美国农业部"}},
)

# ---------------------------------------------------------------- 5 电视新闻包装
L["news-package"] = dict(
    label="电视新闻包装", ref="Lemo 电视新闻包装：串联单 + 标题条 + 台标",
    vars=V(("show", "节目名（台标）", "AI 早报"),
           ("date", "日期 / 期号（可空）", "12 月 4 日"),
           ("items", "串联单 JSON：[\"…\"] 3–6 条", ["Claude 新模型发布", "剪映上线 AI 字幕", "Grok Bot 能定时了", "本周工具推荐"]),
           ("current", "现在讲第几条（从 1 开始）", "3"),
           ("headline", "标题条大字（空则用当前条）", ""),
           ("sub", "标题条小字（可空）", "只要一句话，Bot 每天早上 8 点自己干活"),
           BG),
    css="""  .np-bug { position: absolute; display: flex; align-items: center; gap: .5em; font-weight: 900; color: var(--on-accent, #fff); background: var(--accent-fill, var(--pen-red)); padding: .25em .7em; white-space: nowrap; }
  .np-bug i { width: .55em; height: .55em; border-radius: 50%; background: #fff; display: inline-block; }
  .np-dt { position: absolute; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .np-ri { position: absolute; display: flex; align-items: center; gap: .6em; font-weight: 800; color: var(--ink); white-space: nowrap; }
  .np-ri b { font-variant-numeric: tabular-nums; color: var(--ink-soft); font-weight: 800; }
  .np-ri.on { color: var(--on-accent, var(--ink)); }
  .np-ri.on b { color: var(--on-accent, var(--ink)); }
  .np-h { position: absolute; font-weight: 900; color: var(--paper, #fff); white-space: nowrap; overflow: hidden; }
  .np-s { position: absolute; font-weight: 700; color: var(--ink); white-space: nowrap; overflow: hidden; }
  .np-tk { position: absolute; font-weight: 700; color: var(--paper, #fff); white-space: nowrap; }""",
    js="""
    const it = K.parse(K.V.items) || [], n = it.length, cur = Math.max(1, Math.min(n, parseInt(K.V.current) || 1));
    const acc = C('--accent-fill') || C('--pen-red'), ink = C('--ink'), card = C('--card');
    const bug = K.el('np-bug', null, { fontSize: (portrait ? 36 : 30) * S + 'px' }); bug.innerHTML = '<i></i>'; bug.appendChild(document.createTextNode(K.V.show || ''));
    bug.style.right = W * .05 + 'px'; bug.style.top = H * .05 + 'px';
    tl.fromTo(bug, { opacity: 0, x: 30 * S }, { opacity: 1, x: 0, duration: .35 }, .1);
    tl.to(bug.querySelector('i'), { opacity: .2, duration: .4, repeat: 7, yoyo: true }, .5);
    if (K.V.date) { const d = K.el('np-dt', K.V.date, { fontSize: (portrait ? 28 : 24) * S + 'px' }); d.style.right = W * .05 + 'px'; d.style.top = H * .05 + bug.offsetHeight + 10 * S + 'px'; tl.fromTo(d, { opacity: 0 }, { opacity: 1, duration: .3 }, .3); }
    // 串联单
    const rx = W * .06, ry = H * (portrait ? .16 : .2), rw = portrait ? W * .88 : W * .46, rh = (portrait ? 82 : 74) * S, fs = rh * .42;
    it.forEach((s, i) => {
      const y = ry + i * (rh + 10 * S), on = i + 1 === cur;
      const bg = K.path(K.shape(rx, y, rw, rh, 4 * S), C('--card-stroke') || ink, K.SW * .4, card);
      const e = K.el('np-ri', null, { left: rx + 24 * S + 'px', top: y + 'px', height: rh + 'px', fontSize: fs + 'px' });
      e.innerHTML = `<b>${String(i + 1).padStart(2, '0')}</b>`; e.appendChild(document.createTextNode(s));
      tl.fromTo([bg, e], { opacity: 0, x: -40 * S }, { opacity: 1, x: 0, duration: .3, ease: 'power2.out' }, .3 + i * .12);
      if (on) {
        const hl = K.path(K.shape(rx, y, rw, rh, 4 * S), null, 0, acc);
        e.parentNode.appendChild(e);
        tl.fromTo(hl, { scaleX: 0, svgOrigin: `${rx} ${y}`, transformOrigin: '50% 50%' }, { scaleX: 1, duration: .4, ease: 'power3.out' }, .5 + n * .12);
        tl.call(() => e.classList.add('on'), null, .6 + n * .12); tl.call(() => e.classList.remove('on'), null, 0);
      }
    });
    // 标题条
    const ly = H * (portrait ? .66 : .7), lh = (portrait ? 120 : 100) * S, lw = W * (portrait ? .9 : .78), lx = W * .05;
    const bar = K.path(K.shape(lx, ly, lw, lh, 0), null, 0, ink), tag = K.path(K.shape(lx, ly, 22 * S, lh, 0), null, 0, acc);
    const subBar = K.path(K.shape(lx, ly + lh, lw * .8, lh * .6, 0), null, 0, card);
    const head = K.el('np-h', K.V.headline || it[cur - 1] || '', { left: lx + 46 * S + 'px', top: ly + lh * .16 + 'px', width: lw - 70 * S + 'px', fontSize: lh * .55 + 'px' });
    const sub = K.el('np-s', K.V.sub || '', { left: lx + 46 * S + 'px', top: ly + lh + lh * .1 + 'px', width: lw * .8 - 60 * S + 'px', fontSize: lh * .34 + 'px' });
    for (let f = lh * .34; sub.scrollWidth > sub.clientWidth && f > lh * .2; f -= 1) sub.style.fontSize = f + 'px';
    for (let f = lh * .55; head.scrollWidth > head.clientWidth && f > lh * .3; f -= 1) head.style.fontSize = f + 'px';
    const t2 = .9 + n * .12;
    tl.fromTo(bar, { scaleX: 0, svgOrigin: `${lx} ${ly}`, transformOrigin: '50% 50%' }, { scaleX: 1, duration: .45, ease: 'power3.out' }, t2);
    tl.fromTo(tag, { opacity: 0 }, { opacity: 1, duration: .1 }, t2);
    tl.fromTo(head, { opacity: 0, y: lh * .4 }, { opacity: 1, y: 0, duration: .35 }, t2 + .3);
    if (K.V.sub) { tl.fromTo(subBar, { scaleX: 0, svgOrigin: `${lx} ${ly}`, transformOrigin: '50% 50%' }, { scaleX: 1, duration: .35 }, t2 + .45); tl.fromTo(sub, { opacity: 0 }, { opacity: 1, duration: .3 }, t2 + .65); } else subBar.setAttribute('opacity', 0);
    // 底部滚动条
    const ty = H * .93, th = (portrait ? 56 : 48) * S;
    const tb = K.path(K.shape(0, ty, W, th, 0), null, 0, acc); tl.fromTo(tb, { opacity: 0 }, { opacity: 1, duration: .3 }, t2 + .2);
    const tk = K.el('np-tk', it.map((s) => '◆ ' + s).join('     ') + '     ', { top: ty + th * .14 + 'px', fontSize: th * .55 + 'px', left: W + 'px' });
    tl.fromTo(tk, { x: 0 }, { x: -(W + tk.offsetWidth), duration: 8, ease: 'none' }, t2 + .3);
""",
    dur=lambda d: round(.9 + _n(d, "items", 4) * .12 + 4.5, 2),
    examples={"daily": {"show": "AI 早报", "date": "12 月 4 日", "items": ["Claude 新模型发布", "剪映上线 AI 字幕", "Grok Bot 能定时了", "本周工具推荐"], "current": "3", "headline": "", "sub": "只要一句话，Bot 每天早上 8 点自己干活"}},
)

# ---------------------------------------------------------------- 6 1920s 新闻影片（字幕卡）
L["newsreel"] = dict(
    label="老电影字幕卡", ref="Lemo 1920s 新闻影片：默片字幕卡 + 闪烁 + 划痕",
    vars=V(("cards", "字幕卡 JSON：[\"…\"] 1–4 张，一张一句", ["1926 年，报纸说：", "跳查尔斯顿舞会跳坏膝盖。", "孩子们照跳不误。"]),
           ("hold", "每张停几秒", "1.8"),
           BG),
    css="""  .nr-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: #14110E; }
  .nr-c { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; color: #EFE6D2; font-family: 'Songti SC', 'Noto Serif CJK SC', serif; font-weight: 900; line-height: 1.35; padding: 0 1em; }
  .nr-sc { position: absolute; top: 0; width: 2px; height: 100%; background: rgba(239,230,210,.35); }""",
    js="""
    const cs = K.parse(K.V.cards) || [], hold = Math.max(1, parseFloat(K.V.hold) || 1.8), cream = '#EFE6D2';
    const bg = K.el('nr-bg'); tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: .2 }, 0);
    // 双线花边框
    const m = Math.min(W, H) * .07, fw = W - 2 * m, fh = H - 2 * m;
    const f1 = K.path(K.shape(m, m, fw, fh, 0), cream, 3 * S), f2 = K.path(K.shape(m + 16 * S, m + 16 * S, fw - 32 * S, fh - 32 * S, 0), cream, 1.5 * S);
    [[m, m], [m + fw, m], [m, m + fh], [m + fw, m + fh]].forEach(([x, y]) => K.path(K.roughEllipse(x, y, 12 * S, 12 * S, 0), null, 0, cream));
    // 胶片划痕 + 整体闪烁
    for (let i = 0; i < 3; i++) { const s = K.el('nr-sc', null, { left: W * (.2 + .3 * i) + 'px' }); tl.fromTo(s, { x: 0, opacity: 0 }, { x: (K.rnd() - .5) * W * .3, opacity: 1, duration: 1.2, ease: 'none', repeat: 3, yoyo: true }, .2 + i * .3); }
    let t = .3;
    cs.forEach((c, i) => {
      const fs = Math.min(fw * .8 / Math.max(4, Math.min(14, [...c].length)), (portrait ? 96 : 86) * S);
      const e = K.el('nr-c', c, { left: m + 'px', top: m + 'px', width: fw + 'px', height: fh + 'px', fontSize: fs + 'px' });
      tl.fromTo(e, { opacity: 0, clipPath: 'circle(0% at 50% 50%)' }, { opacity: 1, clipPath: 'circle(75% at 50% 50%)', duration: .4, ease: 'power2.out' }, t);
      for (let k = 0; k < 5; k++) tl.to(e, { opacity: .82 + K.rnd() * .18, duration: .06 }, t + .5 + k * hold / 6);
      if (i < cs.length - 1) tl.to(e, { clipPath: 'circle(0% at 50% 50%)', duration: .35, ease: 'power2.in' }, t + hold);
      t += hold + .35;
    });
""",
    dur=lambda d: round(.3 + _n(d, "cards", 3) * (max(1, float(d.get("hold") or 1.8)) + .35) + 1.2, 2),
    examples={"charleston": {"cards": ["1926 年，报纸说：", "跳查尔斯顿舞会跳坏膝盖。", "孩子们照跳不误。"], "hold": "1.8"}},
)

# ---------------------------------------------------------------- 7 构成主义蒙太奇
L["kino-montage"] = dict(
    label="构成主义蒙太奇", ref="Lemo 构成主义蒙太奇：斜切色块 + 大数字砸下",
    vars=V(("lines", "斜条里的短句 JSON：[\"…\"] 1–3 句", ["帝国大厦", "是谁盖的？"]),
           ("number", "砸下来的大数字", "2,500"),
           ("unit", "数字单位 / 说明", "人 / 每天"),
           BG),
    css="""  .km-l { position: absolute; font-weight: 900; color: var(--paper, #fff); white-space: nowrap; transform-origin: 0 50%; }
  .km-n { position: absolute; font-weight: 900; color: var(--ink); font-variant-numeric: tabular-nums; white-space: nowrap; line-height: 1; -webkit-text-stroke: .06em var(--paper, #fff); paint-order: stroke fill; }
  .km-u { position: absolute; font-weight: 900; color: var(--pen-red); white-space: nowrap; letter-spacing: .1em; }""",
    js="""
    const ls = K.parse(K.V.lines) || [], red = C('--pen-red'), ink = C('--ink'), acc = C('--accent-fill') || C('--marker');
    // 斜切大色块
    const w1 = K.path(`M ${-W * .1} ${H * .62} L ${W * 1.1} ${H * .18} L ${W * 1.1} ${H * .42} L ${-W * .1} ${H * .86} Z`, null, 0, red);
    const w2 = K.path(`M ${W * .62} ${-H * .1} L ${W * .92} ${-H * .1} L ${W * .4} ${H * 1.1} L ${W * .1} ${H * 1.1} Z`, null, 0, ink); w2.setAttribute('opacity', .9);
    const c1 = K.path(K.roughEllipse(W * .8, H * .78, Math.min(W, H) * .16, Math.min(W, H) * .16, 0), null, 0, acc);
    tl.fromTo(w1, { x: -W }, { x: 0, duration: .45, ease: 'power4.out' }, .1);
    tl.fromTo(w2, { y: -H }, { y: 0, duration: .45, ease: 'power4.out' }, .3);
    tl.fromTo(c1, { scale: 0, svgOrigin: `${W * .8} ${H * .78}`, transformOrigin: '50% 50%' }, { scale: 1, duration: .4, ease: 'back.out(2)' }, .5);
    // 斜条短句
    const ang = -Math.atan2(H * .44, W * 1.2) * 180 / Math.PI;
    ls.forEach((s, i) => {
      const fs = (portrait ? 84 : 70) * S, y = H * (portrait ? .3 : .22) + i * fs * 1.5 - i * W * .08 * Math.tan(-ang * Math.PI / 180);
      const bar = K.el('km-l', s, { left: W * (.06 + i * .08) + 'px', top: y + 'px', fontSize: fs + 'px', transform: `rotate(${ang}deg)`, background: ink, padding: '.05em .4em' });
      tl.fromTo(bar, { scaleX: 0, opacity: 1 }, { scaleX: 1, duration: .35, ease: 'power4.out' }, .8 + i * .35);
    });
    // 大数字砸下 + 计数 + 震屏
    const tn = .9 + ls.length * .35 + .2, num = String(K.V.number || ''), target = parseFloat(num.replace(/[^\\d.]/g, '')) || 0;
    const nfs = Math.min(W * .78 / Math.max(3, num.length * .62), (portrait ? 300 : 280) * S);
    const ne = K.el('km-n', '0', { fontSize: nfs + 'px' }); ne.textContent = num; const nw = ne.offsetWidth; ne.textContent = '0';
    ne.style.left = (W - nw) / 2 + 'px'; ne.style.top = H * (portrait ? .6 : .6) - nfs * .5 + 'px'; ne.style.width = nw + 'px'; ne.style.textAlign = 'center';
    tl.fromTo(ne, { scale: 3, opacity: 0, transformOrigin: '50% 50%' }, { scale: 1, opacity: 1, duration: .3, ease: 'power4.in' }, tn);
    const o = { v: 0 }; tl.to(o, { v: target, duration: .8, ease: 'power2.out', onUpdate: () => ne.textContent = Math.round(o.v).toLocaleString() }, tn + .3);
    tl.call(() => ne.textContent = num, null, tn + 1.12);
    tl.fromTo(['#layer', '#ink'], { x: 0 }, { x: 14 * S, duration: .05, repeat: 5, yoyo: true }, tn + .3); tl.set(['#layer', '#ink'], { x: 0 }, tn + .6);
    if (K.V.unit) { const u = K.el('km-u', K.V.unit, { fontSize: (portrait ? 52 : 46) * S + 'px' }); u.style.left = (W - u.offsetWidth) / 2 + 'px'; u.style.top = H * .6 + nfs * .58 + 'px'; tl.fromTo(u, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .35 }, tn + .9); }
""",
    dur=lambda d: round(.9 + _n(d, "lines", 2) * .35 + .2 + 1.3 + 2.0, 2),
    examples={"empire": {"lines": ["帝国大厦", "是谁盖的？"], "number": "2,500", "unit": "人 / 每天"}},
)

# ---------------------------------------------------------------- 8 城市交响曲（节拍网格 + 今昔对比）
L["city-symphony"] = dict(
    label="节拍网格", ref="Lemo 城市交响曲：格子踩着节拍亮起，最后今昔并排",
    vars=V(("title", "标题（可空）", "一个博主的一天"),
           ("cells", "格子里的词 JSON：[\"…\"] 6–16 个", ["选题", "查资料", "写稿", "改稿", "录口播", "补录", "剪辑", "字幕", "封面", "标题", "发布", "回评论"]),
           ("beat", "每格间隔秒数", "0.25"),
           ("then", "左边（以前）JSON：{label, value}", {"label": "以前", "value": "6 小时"}),
           ("now", "右边（现在）JSON：{label, value}", {"label": "用了 Bot", "value": "40 分钟"}),
           BG),
    css="""  .cs-c { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); text-align: center; line-height: 1.2; }
  .cs-l { position: absolute; text-align: center; font-weight: 800; color: var(--ink-soft); }
  .cs-v { position: absolute; text-align: center; font-weight: 900; color: var(--ink); font-variant-numeric: tabular-nums; white-space: nowrap; }""",
    js="""
    const cs = K.parse(K.V.cells) || [], n = cs.length, bt = Math.max(.12, parseFloat(K.V.beat) || .25);
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const cols = portrait ? 3 : 4, rows = Math.ceil(n / cols), top = (K.V.title ? T.bottom : H * .06) + 40 * S, bot = H * .92;
    const gw = W * (portrait ? .9 : .84), gh = bot - top, cw = gw / cols, ch = gh / rows, x0 = (W - gw) / 2, g = 10 * S;
    const acc = C('--accent-fill') || C('--marker'), cards = [];
    cs.forEach((s, i) => {
      const x = x0 + (i % cols) * cw, y = top + Math.floor(i / cols) * ch, t = .5 + i * bt;
      const bg = K.path(K.shape(x + g, y + g, cw - 2 * g, ch - 2 * g, 8 * S), C('--card-stroke') || C('--ink'), K.SW * .4, C('--card'));
      const e = K.el('cs-c', s, { left: x + g + 'px', top: y + g + 'px', width: cw - 2 * g + 'px', height: ch - 2 * g + 'px', fontSize: Math.min(ch * .26, (cw - 2 * g) / Math.max(2, [...s].length) * .9) + 'px' });
      tl.fromTo([bg, e], { opacity: 0, scale: .7, svgOrigin: `${x + cw / 2} ${y + ch / 2}`, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: .15 }, t);
      tl.to(bg, { attr: { fill: acc }, duration: .05 }, t); tl.to(bg, { attr: { fill: C('--card') }, duration: .3 }, t + .12);
      cards.push(bg, e);
    });
    // 收拢成今昔两栏
    const tc = .5 + n * bt + .5, A = K.parse(K.V.then) || {}, B = K.parse(K.V.now) || {};
    tl.to(cards, { opacity: 0, scale: .4, duration: .35, stagger: .01 }, tc);
    const half = portrait ? null : W / 2, pw = portrait ? W * .8 : W * .38, ph = portrait ? H * .3 : H * .5;
    [[A, 0], [B, 1]].forEach(([d, k]) => {
      const px = portrait ? (W - pw) / 2 : (k ? W * .55 : W * .07), py = portrait ? H * (k ? .55 : .18) : H * .27, t = tc + .5 + k * .4;
      const p = K.path(K.shape(px, py, pw, ph, 14 * S), C('--ink'), K.SW * .8, k ? acc : C('--card'));
      const l = K.el('cs-l', d.label || '', { left: px + 'px', width: pw + 'px', top: py + ph * .14 + 'px', fontSize: ph * .13 + 'px', color: k ? (C('--on-accent') || C('--ink')) : C('--ink-soft') });
      const v = K.el('cs-v', d.value || '', { left: px + 'px', width: pw + 'px', top: py + ph * .4 + 'px', fontSize: Math.min(ph * .32, pw / Math.max(3, [...(d.value || '')].length) * 1.3) + 'px', color: k ? (C('--on-accent') || C('--ink')) : C('--ink') });
      tl.fromTo([p, l, v], { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .4, ease: 'back.out(1.5)' }, t);
    });
""",
    dur=lambda d: round(.5 + _n(d, "cells", 12) * max(.12, float(d.get("beat") or .25)) + .5 + .9 + 2.2, 2),
    examples={"day": {"title": "一个博主的一天", "cells": ["选题", "查资料", "写稿", "改稿", "录口播", "补录", "剪辑", "字幕", "封面", "标题", "发布", "回评论"],
                      "beat": "0.25", "then": {"label": "以前", "value": "6 小时"}, "now": {"label": "用了 Bot", "value": "40 分钟"}}},
)

# ---------------------------------------------------------------- 9 倒计时分屏
L["countdown"] = dict(
    label="倒计时分屏", ref="Lemo 实时倒计时分屏：一秒一格，最后合成一格",
    vars=V(("title", "标题（可空）", "发布前最后 9 秒"),
           ("panels", "每秒打开的一格 JSON：[\"…\"] 3–9 个", ["文案写好", "口播录完", "版式渲染", "字幕校对", "封面做好", "标题定稿", "音乐对齐", "导出草稿", "检查一遍"]),
           ("final", "归零时的大字", "发布！"),
           BG),
    css="""  .cd-n { position: absolute; font-weight: 900; color: var(--pen-red); font-variant-numeric: tabular-nums; white-space: nowrap; line-height: 1; }
  .cd-p { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); text-align: center; line-height: 1.2; }
  .cd-p b { font-size: .55em; color: var(--ink-soft); font-variant-numeric: tabular-nums; }
  .cd-f { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--on-accent, var(--ink)); }""",
    js="""
    const ps = (K.parse(K.V.panels) || []).slice(0, 9), n = ps.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const cols = n <= 4 ? 2 : 3, rows = Math.ceil(n / cols), top = (K.V.title ? T.bottom : H * .05) + (portrait ? 190 : 30) * S, bot = H * .94;
    const gx0 = portrait ? W * .05 : W * .3, gw = portrait ? W * .9 : W * .66, cw = gw / cols, ch = (bot - top) / rows, g = 8 * S;
    // 大倒计时数字（横版在左，竖版在顶）
    const nfs = portrait ? 150 * S : Math.min(W * .2, H * .45), ne = K.el('cd-n', String(n), { fontSize: nfs + 'px' });
    const nx = portrait ? W / 2 : W * .16, ny = portrait ? top - 120 * S : H * .5;
    const place = () => { ne.style.left = nx - ne.offsetWidth / 2 + 'px'; ne.style.top = ny - ne.offsetHeight / 2 + 'px'; }; place();
    tl.fromTo(ne, { opacity: 0 }, { opacity: 1, duration: .2 }, .3);
    const boxes = [];
    for (let i = 0; i < n; i++) {
      const t = .5 + i * 1.0, x = gx0 + (i % cols) * cw, y = top + Math.floor(i / cols) * ch;
      tl.call(() => { ne.textContent = String(n - i); place(); }, null, t); tl.fromTo(ne, { scale: 1.35 }, { scale: 1, duration: .3, ease: 'power3.out' }, t);
      const bg = K.path(K.shape(x + g, y + g, cw - 2 * g, ch - 2 * g, 6 * S), C('--card-stroke') || C('--ink'), K.SW * .5, C('--card'));
      const e = K.el('cd-p', null, { left: x + g + 'px', top: y + g + 'px', width: cw - 2 * g + 'px', height: ch - 2 * g + 'px', fontSize: Math.min(ch * .2, (cw - 2 * g) / Math.max(3, [...ps[i]].length) * 1.05) + 'px' });
      e.innerHTML = `<b>T-${n - i}</b>`; e.appendChild(document.createTextNode(ps[i]));
      tl.fromTo([bg, e], { opacity: 0, clipPath: 'inset(50% 0 50% 0)' }, { opacity: 1, clipPath: 'inset(0% 0 0% 0)', duration: .3, ease: 'power3.out' }, t);
      boxes.push(bg, e);
    }
    tl.call(() => { ne.textContent = String(n); place(); }, null, 0);
    // 归零：所有格子合成一格
    const tz = .5 + n * 1.0;
    tl.call(() => { ne.textContent = '0'; place(); }, null, tz);
    tl.to(boxes, { opacity: 0, duration: .25 }, tz);
    const fb = K.path(K.shape(gx0 + g, top + g, gw - 2 * g, bot - top - 2 * g, 10 * S), C('--ink'), K.SW, C('--accent-fill') || C('--marker'));
    const fe = K.el('cd-f', K.V.final || '', { left: gx0 + 'px', top: top + 'px', width: gw + 'px', height: bot - top + 'px', fontSize: Math.min((bot - top) * .3, gw / Math.max(2, [...(K.V.final || '')].length) * .9) + 'px' });
    tl.fromTo([fb, fe], { opacity: 0, scale: .6, svgOrigin: `${gx0 + gw / 2} ${(top + bot) / 2}`, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: .45, ease: 'back.out(2)' }, tz + .15);
""",
    dur=lambda d: round(.5 + min(9, _n(d, "panels", 9)) * 1.0 + 2.6, 2),
    examples={"launch": {"title": "发布前最后 9 秒", "panels": ["文案写好", "口播录完", "版式渲染", "字幕校对", "封面做好", "标题定稿", "音乐对齐", "导出草稿", "检查一遍"], "final": "发布！"}},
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
