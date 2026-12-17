#!/usr/bin/env python3
"""第七批版式（12-04）：3 个，来自对标拆解 的动效条目（M14 站点换场、M20 分数仪表盘、M21 双屏对比）。
只取对标视频的「做什么」，代码为 OneDraft 原创实现。M15 逐词字幕不是版式，做在 engine/compile.py 的字幕里（karaoke）。
运行：python3 motion/tools/_gen_batch7.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")


def _cur(d):
    st = d.get("stations") or []
    try: c = int(d.get("current", 1))
    except Exception: c = 1
    c = max(1, min(len(st) or 1, c))
    s = st[c - 1] if st else {}
    return s if isinstance(s, dict) else {"name": s}


# ---------------------------------------------------------------- 1 站点路线（M14）
L["station-path"] = dict(
    label="站点路线", ref="对标拆解：站点编号换场 + 小人沿地平线前进",
    vars=V(("stations", "站点 JSON：[\"名字\"] 或 [{name, desc?}]", ["和 AI 聊天", "让它做规划", "vibe coding", "Harness", "工作台"]),
           ("current", "当前第几站（从 1 开始）", "3"),
           ("title", "本站大标题（可空，默认用站点名）", ""),
           ("accent", "标题里要标强调色的词（可空）", ""),
           ("desc", "标题下一句（可空）", ""),
           ("kicker", "左上小字（可空，默认 STATION N · 站名）", ""),
           ("mascot", "小人：on / off", "on"),
           BG),
    css="""  .sp-big { position: absolute; overflow: hidden; }
  .sp-num { position: absolute; right: 0; top: 0; line-height: 1; font-weight: 900; color: var(--ink); opacity: .08; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .sp-kick { position: absolute; font-weight: 800; letter-spacing: .16em; color: var(--accent-fill, var(--pen-red)); white-space: nowrap; }
  .sp-title { position: absolute; font-weight: var(--title-weight, 900); color: var(--title-ink, var(--ink)); line-height: 1.22; }
  .sp-title .acc { color: var(--accent-fill, var(--pen-red)); }
  .sp-desc { position: absolute; color: var(--ink-soft); font-weight: 700; line-height: 1.4; }
  .sp-lab { position: absolute; text-align: center; color: var(--ink-soft); font-weight: 700; line-height: 1.25; }
  .sp-lab.on { color: var(--accent-fill, var(--pen-red)); font-weight: 900; }
  .sp-mas { position: absolute; left: 0; }""",
    js="""
    const st = (K.parse(K.V.stations) || []).map(s => typeof s === 'string' ? { name: s } : s);
    const n = Math.max(1, st.length), cur = Math.max(1, Math.min(n, parseInt(K.V.current) || 1)), me = st[cur - 1] || { name: '' };
    const pad = v => String(v).padStart(2, '0');
    const ink = C('--ink'), acc = C('--accent-fill') || C('--pen-red'), soft = C('--ink-soft'), paper = C('--card') || '#fff';
    // 背景大号淡色编号：旧号上滑消失，新号滑入
    const nfs = portrait ? W * .5 : H * .6;
    const big = K.el('sp-big', null, { right: W * .04 + 'px', top: (portrait ? H * .02 : -H * .03) + 'px', width: nfs * 1.3 + 'px', height: nfs * 1.02 + 'px' });
    const nNew = K.el('sp-num', pad(cur), { fontSize: nfs + 'px' }, big);
    if (cur > 1) {
      const nOld = K.el('sp-num', pad(cur - 1), { fontSize: nfs + 'px' }, big);
      tl.fromTo(nOld, { opacity: 0 }, { opacity: .08, duration: .3 }, .1);
      tl.to(nOld, { y: -nfs * .5, opacity: 0, duration: .5, ease: 'power2.in' }, 1.0);
    }
    tl.fromTo(nNew, { y: nfs * .5, opacity: 0 }, { y: 0, opacity: .08, duration: .6, ease: 'power3.out', immediateRender: true }, 1.3);
    // 地平线 + 站点
    const gy = H * (portrait ? .76 : .8), gx0 = W * .06, gx1 = W * .94;
    const line = K.drawable(K.path(K.roughLine(gx0, gy, gx1, gy, 3 * S), soft, K.SW * .7));
    tl.to(line, { strokeDashoffset: 0, duration: .6, ease: 'power1.inOut' }, .15);
    const xs = st.map((_, i) => gx0 + (gx1 - gx0) * (i + .5) / n);
    const xPrev = cur > 1 ? xs[cur - 2] : gx0 + 30 * S, xCur = xs[cur - 1];
    const prog = K.path(`M ${gx0} ${gy} L ${xCur} ${gy}`, acc, K.SW * 1.3), Lp = prog.getTotalLength();
    prog.style.strokeDasharray = `${Lp} ${Lp + 40}`; prog.style.strokeDashoffset = Lp;
    tl.to(prog, { strokeDashoffset: Lp - (xPrev - gx0), duration: .5 }, .6);
    const cellW = (gx1 - gx0) / n, lfs = Math.min((portrait ? 34 : 34) * S, cellW / 4.2);
    let curDot = null, curLab = null;
    st.forEach((s, i) => {
      const past = i < cur - 1, isCur = i === cur - 1, r = (isCur ? 15 : 10) * S;
      const dot = K.path(K.roughEllipse(xs[i], gy, r, r, 2 * S), past ? ink : soft, K.SW * .6, past ? ink : paper);
      tl.fromTo(dot, { scale: 0, svgOrigin: `${xs[i]} ${gy}`, opacity: 0 }, { scale: 1, opacity: 1, duration: .25, ease: 'back.out(2.5)' }, .4 + i * .07);
      const lab = K.el('sp-lab', s.name || '', { left: xs[i] - cellW / 2 + 'px', width: cellW + 'px', top: gy + 30 * S + 'px', fontSize: lfs + 'px' });
      tl.fromTo(lab, { opacity: 0 }, { opacity: 1, duration: .3 }, .5 + i * .07);
      if (isCur) { curDot = dot; curLab = lab; }
    });
    // 小人（原创造型：圆头 + 圆角身体 + 两条腿）
    const walkT = 1.0, walk = 1.0 + .18 * Math.min(4, Math.abs(xCur - xPrev) / cellW), arrive = walkT + walk;
    if ((K.V.mascot || 'on') !== 'off') {
      const mh = (portrait ? 150 : 150) * S, mw = mh * .6;
      const m = K.el('sp-mas', null, { top: gy - mh + 'px', width: mw + 'px', height: mh + 'px' });
      m.innerHTML = `<svg viewBox="0 0 60 100" width="100%" height="100%" overflow="visible">
        <line class="lg1" x1="24" y1="70" x2="23" y2="97" stroke="${ink}" stroke-width="7" stroke-linecap="round"/>
        <line class="lg2" x1="36" y1="70" x2="37" y2="97" stroke="${ink}" stroke-width="7" stroke-linecap="round"/>
        <g class="bob"><rect x="15" y="36" width="30" height="38" rx="11" fill="${acc}"/>
        <circle cx="30" cy="20" r="15" fill="${ink}"/><circle cx="36" cy="18" r="3" fill="${paper}"/></g></svg>`;
      const lg1 = m.querySelector('.lg1'), lg2 = m.querySelector('.lg2'), bob = m.querySelector('.bob');
      gsap.set(m, { x: xPrev - mw / 2 }); gsap.set([lg1, lg2], { transformOrigin: '50% 0%' });
      tl.fromTo(m, { opacity: 0, y: -20 * S }, { opacity: 1, y: 0, duration: .3, ease: 'back.out(2)' }, .5);
      const steps = Math.max(1, Math.round(walk / .2)) | 1;
      tl.to(m, { x: xCur - mw / 2, duration: walk, ease: 'power1.inOut' }, walkT);
      tl.fromTo(lg1, { rotation: -24 }, { rotation: 24, duration: walk / (steps + 1), yoyo: true, repeat: steps, ease: 'sine.inOut', immediateRender: false }, walkT);
      tl.fromTo(lg2, { rotation: 24 }, { rotation: -24, duration: walk / (steps + 1), yoyo: true, repeat: steps, ease: 'sine.inOut', immediateRender: false }, walkT);
      tl.to([lg1, lg2], { rotation: 0, duration: .12 }, arrive);
      tl.to(bob, { y: -4, duration: walk / (steps + 1), yoyo: true, repeat: steps, ease: 'sine.inOut' }, walkT);
      tl.to(m, { y: -16 * S, duration: .16, yoyo: true, repeat: 1, ease: 'power2.out' }, arrive + .05);
    }
    tl.to(prog, { strokeDashoffset: 0, duration: walk, ease: 'power1.inOut' }, walkT);
    if (curDot) tl.to(curDot, { attr: { fill: acc, stroke: acc }, duration: .2 }, arrive);
    if (curDot) tl.fromTo(curDot, { scale: 1 }, { scale: 1.35, duration: .15, yoyo: true, repeat: 1, svgOrigin: `${xCur} ${gy}` }, arrive);
    if (curLab) tl.call(() => curLab.classList.add('on'), null, arrive);
    if (curLab) tl.call(() => curLab.classList.remove('on'), null, arrive - .01);
    // 左上小字 + 大标题 + 一句
    const tx = W * (portrait ? .07 : .08), ty = H * (portrait ? .3 : .3);
    const kick = K.el('sp-kick', K.V.kicker || `STATION ${cur} · ${me.name || ''}`, { left: tx + 'px', top: ty + 'px', fontSize: (portrait ? 36 : 34) * S + 'px' });
    let tfs = (portrait ? 84 : 104) * S;
    const ttl = K.el('sp-title', null, { left: tx + 'px', top: ty + (portrait ? 62 : 56) * S + 'px', width: W * (portrait ? .86 : .6) + 'px', fontSize: tfs + 'px' });
    const tt = K.V.title || me.name || '', ac = K.V.accent || '';
    if (ac && tt.includes(ac)) { const k = tt.indexOf(ac); ttl.append(tt.slice(0, k)); const sp = document.createElement('span'); sp.className = 'acc'; sp.textContent = ac; ttl.append(sp, tt.slice(k + ac.length)); }
    else ttl.textContent = tt;
    const tmax = W * (portrait ? .86 : .84), t0fs = tfs;
    ttl.style.whiteSpace = 'nowrap'; ttl.style.width = 'auto';
    while (ttl.offsetWidth > tmax && tfs > t0fs * .68) { tfs -= 2 * S; ttl.style.fontSize = tfs + 'px'; }
    if (ttl.offsetWidth > tmax) { ttl.style.whiteSpace = 'normal'; ttl.style.width = tmax + 'px'; tfs = t0fs * .9; ttl.style.fontSize = tfs + 'px';
      while (ttl.offsetHeight > tfs * 1.22 * 2.1 && tfs > 40 * S) { tfs -= 3 * S; ttl.style.fontSize = tfs + 'px'; } }
    const dsc = K.V.desc || me.desc || '';
    const de = dsc ? K.el('sp-desc', dsc, { left: tx + 'px', top: ttl.offsetTop + ttl.offsetHeight + 22 * S + 'px', width: W * (portrait ? .86 : .56) + 'px', fontSize: (portrait ? 42 : 42) * S + 'px' }) : null;
    tl.fromTo(kick, { opacity: 0, x: -20 * S }, { opacity: 1, x: 0, duration: .35 }, arrive - .2);
    tl.fromTo(ttl, { opacity: 0, y: 26 * S }, { opacity: 1, y: 0, duration: .45, ease: 'power3.out' }, arrive);
    if (de) tl.fromTo(de, { opacity: 0 }, { opacity: 1, duration: .4 }, arrive + .45);
""",
    dur=lambda d: round(1.0 + 1.0 + 0.18 * 1 + 0.5 + (0.45 if (d.get("desc") or _cur(d).get("desc")) else 0) + 2.2, 2),
    examples={"vibe-coding": {"stations": ["和 AI 聊天", "让它做规划", "vibe coding", "Harness", "工作台"], "current": "3",
                              "title": "vibe coding：你只当甲方", "accent": "甲方", "desc": "说大白话，AI 写代码，你负责验收"},
              "first-stop": {"stations": [{"name": "搞懂原理"}, {"name": "准备工具"}, {"name": "写稿"}, {"name": "定风格"}, {"name": "配音"}, {"name": "导出"}],
                             "current": "1", "title": "先搞懂：动画就是数随时间变", "accent": "数随时间变"}},
)

# ---------------------------------------------------------------- 2 双屏对比（M21）
L["ab-split"] = dict(
    label="双屏对比", ref="对标拆解：同一句话、用 vs 不用，两个原片并排",
    vars=V(("title", "标题（可空）", "同一句话，用 / 不用 Skill"),
           ("prompt", "顶部提示词条（可空）", "做一段 30 秒的动画：为什么我们会拖延"),
           ("left", "左屏 JSON：{label, tone: good|bad, caption?, src?（图片绝对路径；不填=绿幕，剪映里抠绿后垫视频）}", {"label": "✓ 用了新 Skill", "tone": "good", "caption": "有故事、有转场、字不挤"}),
           ("right", "右屏 JSON：{label, tone: good|bad, caption?, src?}", {"label": "✗ 没用 Skill", "tone": "bad", "caption": "字堆满屏，画面不动"}),
           ("hold", "两屏同时播放几秒", "6"),
           ("winner", "最后标出赢家：left / right / 空", "left"),
           BG),
    css="""  .ab-prompt { position: absolute; display: flex; align-items: center; gap: .6em; padding: .45em 1.1em; border-radius: 999px; background: var(--card); color: var(--ink); font-weight: 800; white-space: nowrap; border: 2px solid var(--card-stroke, var(--ink)); }
  .ab-prompt b { color: var(--accent-fill, var(--pen-red)); }
  .ab-scr { position: absolute; overflow: hidden; background: #00FF00; }
  .ab-scr img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .ab-bar { position: absolute; display: flex; gap: .45em; align-items: center; }
  .ab-bar i { width: .62em; height: .62em; border-radius: 50%; display: block; background: var(--card-stroke, var(--ink-soft)); }
  .ab-tag { position: absolute; padding: .3em .8em; border-radius: .45em; font-weight: 900; white-space: nowrap; color: #fff; }
  .ab-cap { position: absolute; text-align: center; color: var(--ink-soft); font-weight: 700; white-space: nowrap; }
  .ab-vs { position: absolute; display: flex; align-items: center; justify-content: center; border-radius: 50%; font-weight: 900; background: var(--accent-fill, var(--pen-red)); color: var(--on-accent, #fff); letter-spacing: .02em; }
  .ab-dim { position: absolute; background: var(--paper); opacity: 0; }
  .ab-stamp { position: absolute; padding: .2em .7em; border-radius: .4em; font-weight: 900; white-space: nowrap; color: var(--on-accent, #fff); background: var(--accent-fill, var(--pen-red)); }""",
    js="""
    const A = K.parse(K.V.left) || {}, B = K.parse(K.V.right) || {}, hold = Math.max(1, parseFloat(K.V.hold) || 6);
    const acc = C('--accent-fill') || C('--pen-red');
    let top = portrait ? H * .08 : H * .07;
    if (K.V.title) { const T = K.title(K.V.title, { size: portrait ? 76 : 64 }); K.animTitle(tl, T, .2); top = T.bottom + 26 * S; }
    if (K.V.prompt) {
      const pr = K.el('ab-prompt', null, { top: top + 'px', fontSize: (portrait ? 34 : 30) * S + 'px' });
      const lb = document.createElement('b'); lb.textContent = '同一句话'; const tx = document.createElement('span'); tx.textContent = K.V.prompt; pr.append(lb, tx);
      while (pr.offsetWidth > W * .9 && parseFloat(pr.style.fontSize) > 18 * S) pr.style.fontSize = parseFloat(pr.style.fontSize) - 2 * S + 'px';
      pr.style.left = (W - pr.offsetWidth) / 2 + 'px'; tl.fromTo(pr, { opacity: 0, y: -12 * S }, { opacity: 1, y: 0, duration: .35 }, .5);
      top += pr.offsetHeight + 30 * S;
    }
    const capFs = (portrait ? 34 : 30) * S, hb = 30 * S, bottom = H * (portrait ? .9 : .88), gap = (portrait ? 90 : 110) * S;
    const room = bottom - top - capFs * 1.6 - 50 * S;
    let pw, ph, rects;
    const vr = (portrait ? 54 : 58) * S;
    if (portrait) { const mid = capFs * 1.8 + 2 * vr + 24 * S; pw = W * .86; ph = pw * 9 / 16;
      if (2 * (ph + hb) + mid > room) { ph = (room - mid) / 2 - hb; pw = ph * 16 / 9; }
      const x = (W - pw) / 2; rects = [{ x, y: top }, { x, y: top + ph + hb + mid }]; }
    else { pw = (W * .9 - gap) / 2; ph = pw * 9 / 16; if (ph + hb > room) { ph = room - hb; pw = ph * 16 / 9; }
      const x0 = (W - 2 * pw - gap) / 2, dy = Math.max(0, room - ph - hb) * .45; rects = [{ x: x0, y: top + dy }, { x: x0 + pw + gap, y: top + dy }]; }
    const good = '#2E9E5B', bad = C('--ink-soft') || '#888';
    const panes = [A, B].map((D, k) => {
      const r = rects[k], t = .7 + k * .15, b = { x: r.x, y: r.y, w: pw, h: ph + hb };
      K.card(tl, b, t);
      const bar = K.el('ab-bar', null, { left: r.x + 14 * S + 'px', top: r.y + 9 * S + 'px', fontSize: hb * .5 + 'px' }); for (let i = 0; i < 3; i++) bar.appendChild(document.createElement('i'));
      const scr = K.el('ab-scr', null, { left: r.x + 6 * S + 'px', top: r.y + hb + 'px', width: pw - 12 * S + 'px', height: ph - 6 * S + 'px', borderRadius: '0 0 10px 10px' });
      if (D.src) { const im = document.createElement('img'); im.src = D.src; scr.appendChild(im); }
      tl.fromTo([bar, scr], { opacity: 0 }, { opacity: 1, duration: .3 }, t + .1);
      const tone = (D.tone || (k ? 'bad' : 'good')) === 'good';
      const tag = K.el('ab-tag', D.label || (k ? '✗ 没用' : '✓ 用了'), { left: r.x + 18 * S + 'px', fontSize: (portrait ? 34 : 30) * S + 'px', background: tone ? good : bad });
      tag.style.top = r.y + hb + ph - tag.offsetHeight - 18 * S + 'px';
      tl.fromTo(tag, { scale: 0, transformOrigin: '0% 100%' }, { scale: 1, duration: .3, ease: 'back.out(2.2)' }, 1.25 + k * .15);
      let cap = null;
      if (D.caption) { cap = K.el('ab-cap', D.caption, { left: r.x + 'px', width: pw + 'px', top: r.y + hb + ph + 16 * S + 'px', fontSize: capFs + 'px' }); tl.fromTo(cap, { opacity: 0 }, { opacity: 1, duration: .3 }, 1.4 + k * .15); }
      return { r, scr, b };
    });
    // VS
    const vx = portrait ? W / 2 : (rects[0].x + pw + rects[1].x) / 2, vy = portrait ? rects[1].y - vr - 12 * S : rects[0].y + (ph + hb) / 2;
    const vs = K.el('ab-vs', 'VS', { left: vx - vr + 'px', top: vy - vr + 'px', width: 2 * vr + 'px', height: 2 * vr + 'px', fontSize: vr * .8 + 'px' });
    tl.fromTo(vs, { scale: 0, rotation: -40 }, { scale: 1, rotation: 0, duration: .35, ease: 'back.out(2.5)' }, 1.1);
    // 共用播放进度条
    const by = portrait ? H * .94 : Math.min(H * .95, rects[0].y + hb + ph + capFs * 1.6 + 46 * S), bx0 = portrait ? rects[0].x : rects[0].x, bx1 = portrait ? rects[0].x + pw : rects[1].x + pw;
    const track = K.path(`M ${bx0} ${by} L ${bx1} ${by}`, C('--card-stroke') || C('--ink-soft'), 8 * S);
    const fill = K.path(`M ${bx0} ${by} L ${bx1} ${by}`, acc, 8 * S), Lf = fill.getTotalLength();
    fill.style.strokeDasharray = `${Lf} ${Lf + 40}`; fill.style.strokeDashoffset = Lf;
    tl.fromTo(track, { opacity: 0 }, { opacity: .6, duration: .3 }, 1.3);
    tl.to(fill, { strokeDashoffset: 0, duration: hold, ease: 'none' }, 1.6);
    // 赢家
    const wi = K.V.winner === 'left' ? 0 : K.V.winner === 'right' ? 1 : -1, t1 = 1.6 + hold;
    if (wi >= 0) {
      const w = panes[wi], l = panes[1 - wi];
      if ([A, B][1 - wi].src) {   // 绿幕屏不能盖半透明层（会破坏抠绿），只有放了图片才压暗
        const dim = K.el('ab-dim', null, { left: l.b.x + 'px', top: l.b.y + 'px', width: l.b.w + 'px', height: l.b.h + 'px', borderRadius: '10px' });
        tl.to(dim, { opacity: .55, duration: .4 }, t1); }
      const ring = K.drawable(K.path(K.roundRect(w.b.x - 10 * S, w.b.y - 10 * S, w.b.w + 20 * S, w.b.h + 20 * S, 16 * S), acc, K.SW * 1.6));
      tl.to(ring, { strokeDashoffset: 0, duration: .5, ease: 'power1.inOut' }, t1);
      const sp = K.el('ab-stamp', '✓ 胜出', { fontSize: (portrait ? 40 : 36) * S + 'px' });
      sp.style.left = w.b.x + w.b.w - sp.offsetWidth + 6 * S + 'px'; sp.style.top = w.b.y - sp.offsetHeight * .6 + 'px';
      tl.fromTo(sp, { scale: 0, rotation: -20 }, { scale: 1, rotation: 6, duration: .35, ease: 'back.out(2.5)' }, t1 + .45);
    }
""",
    dur=lambda d: round(1.6 + max(1.0, float(d.get("hold") or 6)) + (1.2 if d.get("winner") in ("left", "right") else 0) + 0.6, 2),
    examples={"skill-vs": {"title": "同一句话，用 / 不用 Skill", "prompt": "做一段 30 秒的动画：为什么我们会拖延",
                           "left": {"label": "✓ 用了新 Skill", "tone": "good", "caption": "有故事、有转场、字不挤"},
                           "right": {"label": "✗ 没用 Skill", "tone": "bad", "caption": "字堆满屏，画面不动"}, "hold": "4", "winner": "left"}},
)

# ---------------------------------------------------------------- 3 分数仪表盘（M20）
L["score-gauge"] = dict(
    label="分数仪表盘", ref="对标拆解：上一版 42 分 → 这一版 66 分",
    vars=V(("title", "标题（可空）", "加强版到底强多少？"),
           ("from", "起始分", "42"), ("to", "最终分", "66"), ("max", "满分", "100"), ("unit", "单位", "分"),
           ("from_label", "起始分的说明", "上一版"), ("to_label", "最终分的说明", "这一版"),
           ("sub", "底部一句（可空）", "四组对比，一条都没手动改"),
           BG),
    css="""  .sg-num { position: absolute; text-align: center; font-weight: 900; line-height: 1; white-space: nowrap; color: var(--title-ink, var(--ink)); font-variant-numeric: tabular-nums; }
  .sg-num small { font-size: .32em; margin-left: .12em; }
  .sg-lab { position: absolute; text-align: center; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .sg-tick { position: absolute; text-align: center; color: var(--ink-soft); font-weight: 700; white-space: nowrap; }
  .sg-ghost { position: absolute; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .sg-chip { position: absolute; font-weight: 900; padding: .2em .65em; border-radius: 999px; white-space: nowrap; color: var(--on-accent, #fff); background: var(--accent-fill, var(--pen-red)); }
  .sg-sub { position: absolute; text-align: center; font-weight: 800; color: var(--ink); white-space: nowrap; }""",
    js="""
    const mx = parseFloat(K.V.max) || 100, cl = v => Math.max(0, Math.min(mx, parseFloat(v) || 0));
    const a = cl(K.V.from), b = cl(K.V.to), unit = K.V.unit || '';
    const acc = C('--accent-fill') || C('--pen-red'), soft = C('--ink-soft'), ink = C('--ink');
    let top = portrait ? H * .1 : H * .07;
    if (K.V.title) { const T = K.title(K.V.title, { size: portrait ? 80 : 68 }); K.animTitle(tl, T, .2); top = T.bottom; }
    const R = portrait ? W * .38 : H * .28, cx = W / 2, cy = portrait ? H * .5 : top + R + 120 * S;
    const th = v => Math.PI * (1 - v / mx), P = (v, r) => [cx + r * Math.cos(th(v)), cy - r * Math.sin(th(v))];
    const sw = 26 * S, arcD = `M ${cx - R} ${cy} A ${R} ${R} 0 0 1 ${cx + R} ${cy}`;
    const track = K.path(arcD, C('--card-stroke') || soft, sw); track.setAttribute('opacity', .55);
    const tLen = track.getTotalLength(); track.style.strokeDasharray = `${tLen} ${tLen + 40}`; track.style.strokeDashoffset = tLen;
    tl.to(track, { strokeDashoffset: 0, duration: .6, ease: 'power1.inOut' }, .4);
    const val = K.path(arcD, soft, sw); const Lv = val.getTotalLength(); val.style.strokeDasharray = `${Lv} ${Lv + 40}`; val.style.strokeDashoffset = Lv;
    // 刻度
    for (let i = 0; i <= 10; i++) {
      const v = mx * i / 10, [x1, y1] = P(v, R - sw * .5 - 8 * S), [x2, y2] = P(v, R - sw * .5 - (i % 5 ? 20 : 32) * S);
      const tk = K.path(`M ${x1} ${y1} L ${x2} ${y2}`, soft, (i % 5 ? 2 : 3.5) * S); tl.fromTo(tk, { opacity: 0 }, { opacity: .8, duration: .2 }, .8 + i * .025);
      if (i % 5 === 0) { const [lx, ly] = P(v, R - sw * .5 - 62 * S); const lb = K.el('sg-tick', String(Math.round(v)), { left: lx - 60 * S + 'px', width: 120 * S + 'px', top: ly - 16 * S + 'px', fontSize: 28 * S + 'px' }); tl.fromTo(lb, { opacity: 0 }, { opacity: 1, duration: .2 }, .9); }
    }
    // 指针（向右画，再按分数旋转）
    const nl = R - sw * .5 - 46 * S;
    const needle = K.path(`M ${cx - 18 * S} ${cy} L ${cx + nl} ${cy}`, ink, 9 * S);
    const hub = K.path(K.roughEllipse(cx, cy, 20 * S, 20 * S, 0), null, 0, ink);
    const deg = v => -(180 * (1 - v / mx));
    gsap.set(needle, { svgOrigin: `${cx} ${cy}`, rotation: deg(0) });
    tl.fromTo([needle, hub], { opacity: 0 }, { opacity: 1, duration: .25 }, .95);
    // 中间大数字 + 说明
    const nfs = R * (portrait ? .42 : .4);
    const num = K.el('sg-num', '', { left: 0, width: W + 'px', top: cy + 34 * S + 'px', fontSize: nfs + 'px' });
    const lab = K.el('sg-lab', K.V.from_label || '', { left: 0, width: W + 'px', top: cy + 34 * S + nfs * 1.1 + 'px', fontSize: (portrait ? 38 : 34) * S + 'px' });
    const o = { v: 0 }, show = () => { num.innerHTML = Math.round(o.v) + `<small>${unit}</small>`; gsap.set(needle, { rotation: deg(o.v) }); val.style.strokeDashoffset = Lv * (1 - o.v / mx); };
    show(); tl.fromTo([num, lab], { opacity: 0 }, { opacity: 1, duration: .3 }, 1.0);
    tl.to(o, { v: a, duration: .7, ease: 'power2.out', onUpdate: show }, 1.05);
    // 起始分留一个淡色记号
    const [gx, gy] = P(a, R + sw * .5 + 16 * S), [gx2, gy2] = P(a, R - sw * .5 - 4 * S);
    const gm = K.path(`M ${gx2} ${gy2} L ${gx} ${gy}`, soft, 4 * S);
    const gt = K.el('sg-ghost', `${K.V.from_label || ''} ${Math.round(a)}`, { fontSize: 32 * S + 'px' });
    gt.style.left = (th(a) > Math.PI / 2 ? gx - gt.offsetWidth - 8 * S : gx + 8 * S) + 'px'; gt.style.top = gy - gt.offsetHeight - 2 * S + 'px';
    tl.fromTo([gm, gt], { opacity: 0 }, { opacity: 1, duration: .3 }, 1.8);
    // 摆到最终分
    const t2 = 2.3;
    tl.call(() => { lab.textContent = K.V.from_label || ''; }, null, t2 - .01);
    tl.call(() => { lab.textContent = K.V.to_label || ''; }, null, t2);
    tl.to(val, { stroke: acc, duration: .6 }, t2);
    tl.to(o, { v: b, duration: 1.2, ease: 'back.out(1.25)', onUpdate: show }, t2);
    tl.fromTo(lab, { opacity: .3 }, { opacity: 1, duration: .3, immediateRender: false }, t2);
    const dv = Math.round(b - a);
    const chip = K.el('sg-chip', (dv >= 0 ? '+' : '') + dv, { fontSize: nfs * .32 + 'px', background: dv >= 0 ? acc : soft });
    const nw = num.querySelector('small') ? 0 : 0; chip.style.left = cx + nfs * .9 + 'px'; chip.style.top = cy + 34 * S + nfs * .05 + 'px';
    tl.fromTo(chip, { scale: 0, rotation: -25 }, { scale: 1, rotation: -6, duration: .35, ease: 'back.out(2.5)' }, t2 + 1.2);
    if (K.V.sub) { const sb = K.el('sg-sub', K.V.sub, { left: 0, width: W + 'px', top: Math.min(H * .93, cy + 34 * S + nfs * 1.1 + 70 * S) + 'px', fontSize: (portrait ? 42 : 38) * S + 'px' });
      tl.fromTo(sb, { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .4 }, t2 + 1.5); }
""",
    dur=lambda d: round(2.3 + 1.2 + 0.4 + (0.5 if d.get("sub") else 0) + 2.0, 2),
    examples={"upgrade": {"title": "加强版到底强多少？", "from": "42", "to": "66", "max": "100", "unit": "分",
                          "from_label": "上一版", "to_label": "这一版", "sub": "四组对比，一条都没手动改"}},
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
