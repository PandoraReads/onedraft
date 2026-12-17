#!/usr/bin/env python3
"""第十四批版式（12-04 晚）：调查 / 简报 / 其他 9 个。
方向来自 Lemo-Opuscar 里「本质是动效」的风格（style.json 的名字和一句话简介，MIT 数据），动画全部由 OneDraft 原创实现。
运行：python3 motion/tools/_gen_batch14.py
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


TXT = """  .d-lab { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; }
  .d-sub { position: absolute; font-weight: 700; color: var(--ink-soft); white-space: nowrap; }
  .d-box { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: var(--ink); line-height: 1.25; }
  .d-box small { font-weight: 700; color: var(--ink-soft); font-size: .62em; margin-top: .2em; }
  .d-note { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--ink); }
  .d-stamp { position: absolute; font-weight: 900; color: var(--pen-red); border: .12em solid var(--pen-red); border-radius: .2em; padding: .05em .4em; white-space: nowrap; }"""
PAL = "const PAL = ['--pen-red', '--pen-blue', '--marker', '--ink', '--ink-soft'].map(C).filter(Boolean);"

# ---------------------------------------------------------------- 1 看片台 + 放大镜
L["archive-lighttable"] = dict(
    label="放大镜核对", ref="Lemo 档案看片台：灯箱上摆着几份资料，放大镜移过去，发现说法和原件对不上",
    vars=V(("title", "标题（可空）", "网上都说，其实原文是"),
           ("docs", "资料 JSON：[{label, text}] 2–4 份", [
               {"label": "转载文章", "text": "Claude 一次能读 10 本书"}, {"label": "二手笔记", "text": "上下文无限长"}, {"label": "官方文档", "text": "上下文约 100 万 tokens"}]),
           ("target", "放大镜最后停在第几份（从 1 数）", "3"),
           ("claim", "被纠正的说法", "无限长"),
           ("truth", "原件上的说法", "100 万 tokens"),
           BG),
    css=TXT + """
  .al-doc { position: absolute; background: #FFFDF6; border: 2px solid #CFC6B0; box-shadow: 0 .4em 1em rgba(0,0,0,.18); display: flex; flex-direction: column; justify-content: center; padding: 0 .8em; color: #2A251E; }
  .al-doc b { font-size: .6em; color: #8A7F66; font-weight: 800; letter-spacing: .1em; }
  .al-doc span { font-weight: 800; line-height: 1.3; }
  .al-lens { position: absolute; border-radius: 50%; border: .35em solid #2A251E; overflow: hidden; background: #FFFDF6; box-shadow: 0 .6em 1.4em rgba(0,0,0,.3); display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: #2A251E; line-height: 1.2; }
  .al-x { position: absolute; font-weight: 900; white-space: nowrap; }""",
    js="""
    const ds = (K.parse(K.V.docs) || []).slice(0, 4), n = ds.length, tg = Math.max(1, Math.min(n, parseInt(K.V.target) || n)) - 1;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 40 * S, bot = H * .9;
    const box = K.path(K.shape(W * .04, top, W * .92, bot - top, 10 * S), C('--ink'), K.SW * .5, '#F4F1E6'); tl.fromTo(box, { opacity: 0 }, { opacity: 1, duration: .3 }, .2);
    const glow = K.path(K.shape(W * .06, top + 16 * S, W * .88, bot - top - 32 * S, 6 * S), null, 0, '#FFFFFF'); glow.setAttribute('opacity', .8);
    const dw = portrait ? W * .78 : W * .84 / n - 30 * S, dh = portrait ? (bot - top) / n - 40 * S : (bot - top) * .5, fs = Math.min(dh * .16, (portrait ? 44 : 36) * S);
    const pos = ds.map((d, i) => portrait ? [W * .11, top + 20 * S + i * ((bot - top) / n)] : [W * .08 + i * (W * .84 / n) + 15 * S, top + (bot - top - dh) / 2]);
    const els = ds.map((d, i) => { const e = K.el('al-doc', null, { left: pos[i][0] + 'px', top: pos[i][1] + 'px', width: dw + 'px', height: dh + 'px', fontSize: fs + 'px', transform: `rotate(${(i % 2 ? 1 : -1) * 1.5}deg)` });
      e.innerHTML = '<b></b><span></span>'; e.querySelector('b').textContent = d.label || ''; e.querySelector('span').textContent = d.text || ''; tl.fromTo(e, { opacity: 0, y: -30 * S }, { opacity: 1, y: 0, duration: .35 }, .4 + i * .2); return e; });
    // 放大镜：依次扫过每份，最后停在目标上
    const lr = Math.min(dw, dh) * (portrait ? .42 : .5), lens = K.el('al-lens', '', { width: 2 * lr + 'px', height: 2 * lr + 'px', fontSize: lr * .28 + 'px', left: 0, top: 0 });
    const handle = K.el(null, null, { position: 'absolute', width: lr * .25 + 'px', height: lr * 1.1 + 'px', background: '#2A251E', borderRadius: lr * .1 + 'px', left: 0, top: 0 });
    const at = (i) => ({ x: pos[i][0] + dw / 2 - lr, y: pos[i][1] + dh / 2 - lr });
    tl.set([lens, handle], { opacity: 0 }, 0);
    let t = .5 + n * .2 + .3;
    tl.set(lens, at(0), 0); tl.to([lens, handle], { opacity: 1, duration: .3 }, t);
    for (let i = 0; i <= tg; i++) { const p = at(i);
      tl.to(lens, Object.assign({ duration: .7, ease: 'power2.inOut' }, p), t); tl.to(handle, { x: p.x + lr * 1.55, y: p.y + lr * 1.55, rotation: -45, duration: .7, ease: 'power2.inOut' }, t);
      tl.call(() => { lens.textContent = ds[i].text || ''; }, null, t + .5); t += 1.0; }
    tl.call(() => { lens.textContent = ''; }, null, .01);
    // 纠正：旧说法划掉，原件说法放大
    const fz = (portrait ? 56 : 50) * S, cx = K.el('al-x', K.V.claim || '', { fontSize: fz + 'px', color: C('--ink-soft') }), tr = K.el('al-x', K.V.truth || '', { fontSize: fz * 1.3 + 'px', color: C('--pen-red') });
    const ny = portrait ? bot + 10 * S : bot - 90 * S; cx.style.left = W * .1 + 'px'; cx.style.top = ny + 'px'; tr.style.left = W * .1 + cx.offsetWidth + 60 * S + 'px'; tr.style.top = ny - fz * .2 + 'px';
    const strike = K.drawable(K.path(`M ${W * .1 - 6 * S} ${ny + fz * .6} L ${W * .1 + cx.offsetWidth + 6 * S} ${ny + fz * .55}`, C('--pen-red'), 5 * S));
    tl.fromTo(cx, { opacity: 0 }, { opacity: 1, duration: .3 }, t); tl.to(strike, { strokeDashoffset: 0, duration: .3 }, t + .4); tl.fromTo(tr, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .35, ease: 'back.out(2)' }, t + .7);
""",
    dur=lambda d: round(.5 + len(_l(d, "docs")[:4]) * .2 + .3 + max(1, min(len(_l(d, "docs")[:4]), int(d.get("target") or 3))) * 1.0 + 1.1 + 1.8, 2),
    examples={"ctx": {"title": "网上都说，其实原文是", "docs": [
        {"label": "转载文章", "text": "Claude 一次能读 10 本书"}, {"label": "二手笔记", "text": "上下文无限长"}, {"label": "官方文档", "text": "上下文约 100 万 tokens"}],
        "target": "3", "claim": "无限长", "truth": "100 万 tokens"}},
)

# ---------------------------------------------------------------- 2 简报墙方案对比
L["briefing-board"] = dict(
    label="方案逐项过检", ref="Lemo 工程简报板：几个方案钉在墙上，逐项检查打勾打叉，最后拍板",
    vars=V(("title", "标题（可空）", "三种剪辑方案，哪个能落地"),
           ("options", "方案 JSON：[\"…\"] 2–4 个", ["全手动", "外包", "工作台"]),
           ("criteria", "检查项 JSON：[{name, results: [true/false…]}]，results 和方案一一对应", [
               {"name": "一天能出几条", "results": [False, True, True]}, {"name": "成本可控", "results": [True, False, True]},
               {"name": "风格统一", "results": [False, False, True]}]),
           ("winner", "胜出的方案（从 1 数）", "3"),
           ("stamp", "印章字", "就它了"),
           BG),
    css=TXT + """
  .bb-h { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); text-align: center; background: var(--card); border: 3px solid var(--ink); border-radius: .3em; }
  .bb-c { position: absolute; display: flex; align-items: center; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .bb-m { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; }""",
    js="""
    const op = (K.parse(K.V.options) || []).slice(0, 4), cr = (K.parse(K.V.criteria) || []).slice(0, 5), no = op.length, nc = cr.length, win = Math.max(1, Math.min(no, parseInt(K.V.winner) || 1)) - 1;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 40 * S, bot = H * .9, lw = W * (portrait ? .3 : .24), x0 = W * .04 + lw, cw = (W * .92 - lw) / no, rh = Math.min((bot - top) / (nc + 1.4), 130 * S), hh = rh * 1.2;
    const fs = Math.min(rh * .32, (portrait ? 38 : 34) * S);
    op.forEach((o, j) => { const e = K.el('bb-h', o, { left: x0 + j * cw + 8 * S + 'px', top: top + 'px', width: cw - 16 * S + 'px', height: hh + 'px', fontSize: Math.min(fs * 1.2, (cw - 16 * S) / Math.max(2, [...o].length) * .9) + 'px' });
      const pin = K.path(K.roughEllipse(x0 + j * cw + cw / 2, top + 4 * S, 9 * S, 9 * S, 0), null, 0, C('--pen-red'));
      tl.fromTo([e, pin], { opacity: 0, y: -20 * S }, { opacity: 1, y: 0, duration: .3, ease: 'back.out(2)' }, .4 + j * .15); });
    let t = .5 + no * .15 + .3;
    const yes = C('--pen-blue'), no_ = C('--pen-red');
    cr.forEach((c, i) => {
      const y = top + hh + 20 * S + i * rh;
      const ln = K.path(`M ${W * .04} ${y + rh} L ${W * .96} ${y + rh}`, C('--ink-soft'), K.SW * .3); ln.setAttribute('opacity', .4);
      const e = K.el('bb-c', c.name || '', { left: W * .04 + 'px', top: y + 'px', height: rh + 'px', fontSize: fs + 'px', width: lw - 10 * S + 'px', whiteSpace: 'normal' });
      tl.fromTo(e, { opacity: 0, x: -10 * S }, { opacity: 1, x: 0, duration: .25 }, t);
      (c.results || []).slice(0, no).forEach((ok, j) => { const m = K.el('bb-m', ok ? '✓' : '✗', { left: x0 + j * cw + 'px', top: y + 'px', width: cw + 'px', height: rh + 'px', fontSize: rh * .6 + 'px', color: ok ? yes : no_ });
        tl.fromTo(m, { opacity: 0, scale: 2 }, { opacity: 1, scale: 1, duration: .2, ease: 'power3.in' }, t + .25 + j * .12); });
      t += .3 + no * .12 + .2;
    });
    // 拍板：胜出那列框起来 + 盖章
    const wx = x0 + win * cw, frame = K.drawable(K.path(K.shape(wx + 2 * S, top - 8 * S, cw - 4 * S, hh + 28 * S + nc * rh, 8 * S), C('--pen-red'), 5 * S));
    tl.to(frame, { strokeDashoffset: 0, duration: .5 }, t + .1);
    if (K.V.stamp) { const s = K.el('d-stamp', K.V.stamp, { fontSize: Math.min(cw * .22, 70 * S) + 'px' }); s.style.left = wx + cw / 2 - s.offsetWidth / 2 + 'px'; s.style.top = top + hh + nc * rh * .5 - s.offsetHeight / 2 + 'px';
      tl.fromTo(s, { opacity: 0, scale: 2.4, rotation: -20 }, { opacity: .92, scale: 1, rotation: -12, duration: .3, ease: 'power4.in' }, t + .6); }
""",
    dur=lambda d: round(.8 + len(_l(d, "options")[:4]) * .15 + len(_l(d, "criteria")[:5]) * (.5 + len(_l(d, "options")[:4]) * .12) + 2.6, 2),
    examples={"edit": {"title": "三种剪辑方案，哪个能落地", "options": ["全手动", "外包", "工作台"], "criteria": [
        {"name": "一天能出几条", "results": [False, True, True]}, {"name": "成本可控", "results": [True, False, True]},
        {"name": "风格统一", "results": [False, False, True]}], "winner": "3", "stamp": "就它了"}},
)

# ---------------------------------------------------------------- 3 雷达扫描
L["radar-scan"] = dict(
    label="雷达扫描", ref="Lemo 雷达扫描纪录片：扫描线一圈圈转，目标一个个亮起来",
    vars=V(("title", "标题（可空）", "这周 AI 圈的信号"),
           ("blips", "目标 JSON：[{label, angle: 0–360, dist: 0–1, hot?: true}] 2–6 个", [
               {"label": "Claude 新模型", "angle": 40, "dist": .7, "hot": True}, {"label": "剪映 AI 字幕", "angle": 130, "dist": .5},
               {"label": "Sora 开放", "angle": 220, "dist": .8}, {"label": "Grok 定时任务", "angle": 300, "dist": .4}]),
           ("callout", "最后一句（可空）", "最强信号：Claude 新模型"),
           BG),
    css=TXT + """
  .rs-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: radial-gradient(circle at 50% 50%, #0E2A1F, #050D0A 75%); }
  .rs-l { position: absolute; font-weight: 800; color: #9DF5C4; white-space: nowrap; font-family: 'PingFang SC', sans-serif; text-shadow: 0 0 6px rgba(80,255,160,.6); }
  .rs-h { position: absolute; font-weight: 800; color: #4FD18B; font-family: 'SF Mono', Menlo, monospace; white-space: nowrap; }
  .rs-c { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #E9FFF3; }""",
    js="""
    const bl = (K.parse(K.V.blips) || []).slice(0, 6);
    const bg = K.path(K.shape(-10, -10, W + 20, H + 20, 0), null, 0, '#06110C'); tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: .3 }, 0);   // 背景放在 SVG 里，雷达线才能画在上面
    const T = K.title(K.V.title || ''); if (K.V.title) { T.el.querySelectorAll('.txt').forEach((x) => x.style.color = '#E9FFF3'); T.hls.forEach((h) => h.style.opacity = .25); K.animTitle(tl, T, .2); }
    const top = (K.V.title ? T.bottom : H * .05) + 20 * S, bot = H * (K.V.callout ? .86 : .95), cx = W / 2, cy = (top + bot) / 2, R = Math.min(W * .44, (bot - top) / 2 - 10 * S);
    const g = '#2FB774';
    [1, .75, .5, .25].forEach((f) => { const c = K.path(K.roughEllipse(cx, cy, R * f, R * f, 0), g, 2 * S); c.setAttribute('opacity', .5); c.setAttribute('fill', 'none'); });
    K.path(`M ${cx - R} ${cy} L ${cx + R} ${cy} M ${cx} ${cy - R} L ${cx} ${cy + R}`, g, 1.5 * S).setAttribute('opacity', .4);
    // 扫描扇形
    const sweep = SV('path'); const a0 = -Math.PI / 2, wd = .45;
    sweep.setAttribute('d', `M ${cx} ${cy} L ${cx + Math.cos(a0) * R} ${cy + Math.sin(a0) * R} A ${R} ${R} 0 0 0 ${cx + Math.cos(a0 - wd) * R} ${cy + Math.sin(a0 - wd) * R} Z`);
    sweep.setAttribute('fill', 'rgba(79,209,139,.28)'); document.getElementById('ink').appendChild(sweep);
    const arm = K.path(`M ${cx} ${cy} L ${cx} ${cy - R}`, '#7CFFB6', 3 * S);
    const per = 2.0, turns = 2;
    tl.fromTo([sweep, arm], { rotation: 0, svgOrigin: `${cx} ${cy}` }, { rotation: 360 * turns, duration: per * turns, ease: 'none' }, .5);
    const hud = K.el('rs-h', 'SCAN  ●  RANGE 100%', { left: W * .05 + 'px', top: bot - 30 * S + 'px', fontSize: 22 * S + 'px' }); tl.fromTo(hud, { opacity: 0 }, { opacity: 1, duration: .3 }, .4);
    const fs = (portrait ? 34 : 30) * S;
    bl.forEach((b) => {
      const ang = (+b.angle || 0) % 360, rad = (ang - 90) * Math.PI / 180, r = R * Math.max(.1, Math.min(.95, +b.dist || .5)), x = cx + Math.cos(rad) * r, y = cy + Math.sin(rad) * r;
      const t = .5 + per * ang / 360, hot = !!b.hot;
      const dot = K.path(K.roughEllipse(x, y, (hot ? 13 : 9) * S, (hot ? 13 : 9) * S, 0), null, 0, hot ? '#FF5A4F' : '#9DF5C4');
      tl.fromTo(dot, { opacity: 0, scale: 2.5, svgOrigin: `${x} ${y}` }, { opacity: 1, scale: 1, duration: .3 }, t);
      const ring = K.path(K.roughEllipse(x, y, 30 * S, 30 * S, 0), hot ? '#FF5A4F' : '#9DF5C4', 2 * S); ring.setAttribute('fill', 'none');
      tl.fromTo(ring, { opacity: .9, scale: .3, svgOrigin: `${x} ${y}` }, { opacity: 0, scale: 1.4, duration: .8, repeat: hot ? 3 : 0 }, t);
      const l = K.el('rs-l', b.label || '', { fontSize: fs * (hot ? 1.2 : 1) + 'px', color: hot ? '#FFB3AE' : '#9DF5C4' });
      l.style.left = (Math.cos(rad) >= 0 ? x + 20 * S : x - l.offsetWidth - 20 * S) + 'px'; l.style.top = y - l.offsetHeight / 2 + 'px';
      tl.fromTo(l, { opacity: 0 }, { opacity: 1, duration: .25 }, t + .1);
    });
    if (K.V.callout) { const c = K.el('rs-c', K.V.callout, { top: H * .89 + 'px', fontSize: (portrait ? 46 : 40) * S + 'px' }); tl.fromTo(c, { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .4 }, .5 + per * turns - .3); }
""",
    dur=lambda d: round(.5 + 2.0 * 2 + 1.6, 2),
    examples={"week": {"title": "这周 AI 圈的信号", "blips": [
        {"label": "Claude 新模型", "angle": 40, "dist": .7, "hot": True}, {"label": "剪映 AI 字幕", "angle": 130, "dist": .5},
        {"label": "Sora 开放", "angle": 220, "dist": .8}, {"label": "Grok 定时任务", "angle": 300, "dist": .4}], "callout": "最强信号：Claude 新模型"}},
)

# ---------------------------------------------------------------- 4 多源证据时间轴
L["evidence-timeline"] = dict(
    label="多源证据", ref="Lemo 视觉调查：视频、截图、证词、报告排上同一条时间轴，几路来源指向同一处",
    vars=V(("title", "标题（可空）", "这条爆款，到底是怎么火的"),
           ("events", "证据 JSON：[{time, source, text}] 3–6 条，source 写来源类型", [
               {"time": "周一 20:00", "source": "截图", "text": "发布，播放 300"}, {"time": "周二 09:00", "source": "后台数据", "text": "完播率 62%"},
               {"time": "周二 12:00", "source": "评论", "text": "有人问要模板"}, {"time": "周二 18:00", "source": "后台数据", "text": "推荐量翻 10 倍"}]),
           ("focus", "所有证据指向的那一条（从 1 数）", "3"),
           ("conclusion", "结论", "转折点：评论区有人要模板"),
           BG),
    css=TXT + """
  .ev-c { position: absolute; display: flex; flex-direction: column; justify-content: center; background: var(--card); border: 2px solid var(--ink); border-radius: .35em; padding: .4em .6em; box-shadow: .2em .2em 0 rgba(0,0,0,.12); }
  .ev-c b { font-size: .62em; font-weight: 900; color: #fff; align-self: flex-start; padding: .05em .45em; border-radius: .25em; }
  .ev-c span { font-weight: 800; color: var(--ink); line-height: 1.25; margin-top: .25em; font-size: 1.2em; }
  .ev-t { position: absolute; font-weight: 800; color: var(--ink-soft); white-space: nowrap; font-variant-numeric: tabular-nums; }""",
    js="""
    """ + PAL + """
    const ev = (K.parse(K.V.events) || []).slice(0, 6), n = ev.length, fc = Math.max(1, Math.min(n, parseInt(K.V.focus) || 1)) - 1;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 30 * S, bot = H * (K.V.conclusion ? .84 : .93);
    const srcs = [...new Set(ev.map((e) => e.source || ''))], colOf = (s) => PAL[srcs.indexOf(s) % PAL.length];
    const fs = (portrait ? 34 : 30) * S;
    // 时间轴：横版横着放在中间，卡片上下交错；竖版竖着放在左边，卡片在右
    const ax = portrait ? W * .16 : null, ay = portrait ? null : (top + bot) / 2;
    const line = K.drawable(K.path(portrait ? `M ${ax} ${top} L ${ax} ${bot}` : `M ${W * .04} ${ay} L ${W * .96} ${ay}`, C('--ink'), K.SW)); tl.to(line, { strokeDashoffset: 0, duration: .6 }, .3);
    const pts = ev.map((e, i) => portrait ? [ax, top + (bot - top) * (i + .5) / n] : [W * .04 + W * .92 * (i + .5) / n, ay]);
    const cw = portrait ? W * .7 : W * .92 / n - 20 * S, chh = portrait ? (bot - top) / n - 24 * S : (bot - top) / 2 - 50 * S;
    ev.forEach((e, i) => {
      const [px, py] = pts[i], t = .8 + i * .55, col = colOf(e.source || '');
      const dot = K.path(K.roughEllipse(px, py, 11 * S, 11 * S, 0), null, 0, col); tl.fromTo(dot, { scale: 0, svgOrigin: `${px} ${py}` }, { scale: 1, duration: .25, ease: 'back.out(3)' }, t);
      const tm = K.el('ev-t', e.time || '', { fontSize: fs * .8 + 'px' });
      const cx = portrait ? ax + 40 * S : px - cw / 2, cy = portrait ? py - chh / 2 : (i % 2 ? py + 50 * S : py - 50 * S - chh);
      tm.style.left = (portrait ? ax - tm.offsetWidth - 20 * S < 0 ? 4 * S : ax - tm.offsetWidth - 18 * S : px - tm.offsetWidth / 2) + 'px'; tm.style.top = (portrait ? py - tm.offsetHeight / 2 : (i % 2 ? py - 40 * S - tm.offsetHeight / 2 : py + 18 * S)) + 'px';
      if (portrait) { tm.style.left = '4px'; tm.style.width = ax - 22 * S + 'px'; tm.style.whiteSpace = 'normal'; tm.style.textAlign = 'right'; tm.style.fontSize = fs * .62 + 'px'; }
      const c = K.el('ev-c', null, { left: cx + 'px', top: cy + 'px', width: cw + 'px', height: chh + 'px', fontSize: fs + 'px' });
      c.innerHTML = `<b style="background:${col}"></b><span></span>`; c.querySelector('b').textContent = e.source || ''; c.querySelector('span').textContent = e.text || '';
      const lk = K.path(portrait ? `M ${px} ${py} L ${cx} ${py}` : `M ${px} ${py} L ${px} ${i % 2 ? cy : cy + chh}`, col, K.SW * .5);
      tl.fromTo([tm, c, lk], { opacity: 0, y: (portrait ? 0 : i % 2 ? 20 : -20) * S, x: portrait ? 20 * S : 0 }, { opacity: 1, y: 0, x: 0, duration: .35 }, t + .1);
    });
    // 所有卡片连线汇到焦点
    const tf = .8 + n * .55 + .3, [fx, fy] = pts[fc];
    ev.forEach((e, i) => { if (i === fc) return; const [px, py] = pts[i]; const q = K.drawable(K.path(`M ${px} ${py} Q ${(px + fx) / 2} ${(py + fy) / 2 + (portrait ? 0 : -120 * S)} ${fx} ${fy}`, C('--pen-red'), K.SW * .6)); tl.to(q, { strokeDashoffset: 0, duration: .5 }, tf + i * .08); });
    const ring = K.drawable(K.path(K.roughEllipse(fx, fy, 34 * S, 34 * S, 3 * S), C('--pen-red'), K.SW * 1.2)); tl.to(ring, { strokeDashoffset: 0, duration: .4 }, tf + .5);
    if (K.V.conclusion) { const cc = K.el('d-note', K.V.conclusion, { top: H * .88 + 'px', fontSize: (portrait ? 46 : 40) * S + 'px', color: C('--pen-red') }); tl.fromTo(cc, { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .4 }, tf + .9); }
""",
    dur=lambda d: round(.8 + len(_l(d, "events")[:6]) * .55 + .3 + 1.3 + 2.0, 2),
    examples={"viral": {"title": "这条爆款，到底是怎么火的", "events": [
        {"time": "周一 20:00", "source": "截图", "text": "发布，播放 300"}, {"time": "周二 09:00", "source": "后台数据", "text": "完播率 62%"},
        {"time": "周二 12:00", "source": "评论", "text": "有人问要模板"}, {"time": "周二 18:00", "source": "后台数据", "text": "推荐量翻 10 倍"}],
        "focus": "3", "conclusion": "转折点：评论区有人要模板"}},
)

# ---------------------------------------------------------------- 5 战术板
L["telestrator"] = dict(
    label="战术板画线", ref="Lemo 体育战术板：画面定格，在上面画圈、画箭头、写注解",
    vars=V(("title", "标题（可空）", "这个开头，三秒钟做了三件事"),
           ("image", "底图（项目里的图片路径或网址，可空；空则画一块示意屏）", ""),
           ("marks", "标注 JSON：[{type: circle|arrow|box, x, y, x2?, y2?, r?, label}]，坐标 0–1", [
               {"type": "circle", "x": .3, "y": .3, "r": .12, "label": "① 大字钩子"}, {"type": "arrow", "x": .75, "y": .2, "x2": .6, "y2": .55, "label": "② 手指向结果"},
               {"type": "box", "x": .15, "y": .7, "x2": .85, "y2": .88, "label": "③ 字幕先给答案"}]),
           BG),
    css=TXT + """
  .te-img { position: absolute; object-fit: cover; border: 4px solid var(--ink); border-radius: 10px; }
  .te-l { position: absolute; font-weight: 900; color: #fff; background: var(--pen-red); padding: .08em .45em; border-radius: .3em; white-space: nowrap; }
  .te-fz { position: absolute; font-weight: 900; color: var(--pen-red); letter-spacing: .2em; white-space: nowrap; }""",
    js="""
    const mk = (K.parse(K.V.marks) || []).slice(0, 6);
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .05) + 30 * S, fw = W * .9, fh = Math.min(H * .94 - top, fw * (portrait ? 1.25 : .5625)), fx = (W - fw) / 2, fy = top;
    if (K.V.image) { const im = document.createElement('img'); im.className = 'te-img'; im.src = K.V.image; Object.assign(im.style, { left: fx + 'px', top: fy + 'px', width: fw + 'px', height: fh + 'px' }); K.layer.appendChild(im); tl.fromTo(im, { opacity: 0 }, { opacity: 1, duration: .3 }, .2); }
    else { const sc = K.path(K.shape(fx, fy, fw, fh, 10 * S), C('--ink'), 4 * S, C('--card')); tl.fromTo(sc, { opacity: 0 }, { opacity: 1, duration: .3 }, .2);
      for (let i = 0; i < 6; i++) { const b = K.path(K.shape(fx + fw * (.08 + (i % 3) * .3), fy + fh * (.12 + Math.floor(i / 3) * .42), fw * .24, fh * .3, 6 * S), null, 0, C('--ink-soft')); b.setAttribute('opacity', .15); } }
    // 定格：闪白 + PAUSE
    const fl = K.path(K.shape(fx, fy, fw, fh, 10 * S), null, 0, '#fff'); tl.fromTo(fl, { opacity: 0 }, { opacity: .8, duration: .06, yoyo: true, repeat: 1 }, .7);
    const fz = K.el('te-fz', '❚❚ 定格', { left: fx + 20 * S + 'px', top: fy + 16 * S + 'px', fontSize: 30 * S + 'px' }); tl.fromTo(fz, { opacity: 0 }, { opacity: 1, duration: .2 }, .75);
    const red = C('--pen-red'), P = (u, v) => [fx + fw * u, fy + fh * v], fs = (portrait ? 38 : 34) * S;
    let t = 1.1;
    mk.forEach((m) => {
      const [x, y] = P(+m.x || .5, +m.y || .5); let p, lx = x, ly = y;
      if (m.type === 'arrow') { const [x2, y2] = P(+m.x2 || .5, +m.y2 || .5), a = Math.atan2(y2 - y, x2 - x), hd = 26 * S;
        p = K.drawable(K.path(`M ${x} ${y} Q ${(x + x2) / 2 + (y2 - y) * .2} ${(y + y2) / 2 - (x2 - x) * .2} ${x2} ${y2} M ${x2 - Math.cos(a - .5) * hd} ${y2 - Math.sin(a - .5) * hd} L ${x2} ${y2} L ${x2 - Math.cos(a + .5) * hd} ${y2 - Math.sin(a + .5) * hd}`, red, 7 * S)); }
      else if (m.type === 'box') { const [x2, y2] = P(+m.x2 || .6, +m.y2 || .6); p = K.drawable(K.path(K.roughRect ? K.shape(x, y, x2 - x, y2 - y, 6 * S) : '', red, 6 * S)); ly = y2 + 10 * S; }
      else { const r = fw * (+m.r || .1); p = K.drawable(K.path(K.roughEllipse(x, y, r, r * .8, 4 * S), red, 7 * S)); ly = y + r * .8 + 10 * S; lx = x - r * .5; }
      p.setAttribute('fill', 'none'); p.setAttribute('stroke-linecap', 'round');
      tl.to(p, { strokeDashoffset: 0, duration: .5, ease: 'power1.inOut' }, t);
      if (m.label) { const e = K.el('te-l', m.label, { fontSize: fs + 'px' }); e.style.left = Math.max(fx, Math.min(fx + fw - e.offsetWidth, lx)) + 'px'; e.style.top = Math.min(fy + fh - e.offsetHeight, ly) + 'px';
        tl.fromTo(e, { opacity: 0, scale: .7 }, { opacity: 1, scale: 1, duration: .25, ease: 'back.out(2)' }, t + .4); }
      t += .9;
    });
""",
    dur=lambda d: round(1.1 + len(_l(d, "marks")[:6]) * .9 + 2.0, 2),
    examples={"hook": {"title": "这个开头，三秒钟做了三件事", "image": "", "marks": [
        {"type": "circle", "x": .3, "y": .3, "r": .12, "label": "① 大字钩子"}, {"type": "arrow", "x": .75, "y": .2, "x2": .6, "y2": .55, "label": "② 手指向结果"},
        {"type": "box", "x": .15, "y": .7, "x2": .85, "y2": .88, "label": "③ 字幕先给答案"}]}},
)

# ---------------------------------------------------------------- 6 剖开看内部
L["cutaway"] = dict(
    label="剖开看内部", ref="Lemo 线稿剖面图解：外壳掀开，露出里面的零件，逐个引线标注",
    vars=V(("title", "标题（可空）", "一个好提示词，里面是什么"),
           ("object", "外壳上的名字", "一条提示词"),
           ("parts", "里面的零件 JSON：[{label, desc?}] 2–6 个", [
               {"label": "角色", "desc": "你是谁"}, {"label": "目标", "desc": "要做成什么"}, {"label": "素材", "desc": "给它什么"},
               {"label": "约束", "desc": "不能怎样"}, {"label": "格式", "desc": "长什么样"}]),
           ("hl", "要强调的零件（填 label，可空）", "素材"),
           BG),
    css=TXT + """
  .ca-o { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); }
  .ca-p { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); text-align: center; line-height: 1.15; }""",
    js="""
    """ + PAL + """
    const ps = (K.parse(K.V.parts) || []).slice(0, 6), n = ps.length, hl = (K.V.hl || '').trim();
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 50 * S, bot = H * .92;
    const ow = portrait ? W * .5 : W * .34, oh = Math.min(bot - top, ow * 1.6), ox = portrait ? W * .08 : W * .14, oy = (top + bot) / 2 - oh / 2;
    // 内部零件（先画，外壳盖在上面）
    const ph = (oh - 60 * S) / n - 14 * S, fs = Math.min(ph * .38, (portrait ? 40 : 34) * S);
    const parts = ps.map((p, i) => { const x = ox + 30 * S, y = oy + 30 * S + i * (ph + 14 * S), w = ow - 60 * S, on = p.label === hl;
      const r = K.path(K.shape(x, y, w, ph, 8 * S), C('--ink'), K.SW * .5, PAL[i % PAL.length]); r.setAttribute('fill-opacity', on ? .9 : .4);
      const e = K.el('ca-p', p.label || '', { left: x + 'px', top: y + 'px', width: w + 'px', height: ph + 'px', fontSize: fs + 'px' }); return { r, e, x, y, w, on }; });
    tl.set(parts.flatMap((q) => [q.r, q.e]), { opacity: 0 }, 0);
    // 外壳：两半，掀开
    const shellL = K.path(K.shape(ox, oy, ow / 2, oh, 0), C('--ink'), K.SW, C('--card')), shellR = K.path(K.shape(ox + ow / 2, oy, ow / 2, oh, 0), C('--ink'), K.SW, C('--card'));
    const name = K.el('ca-o', K.V.object || '', { left: ox + 'px', top: oy + 'px', width: ow + 'px', height: oh + 'px', fontSize: Math.min(ow / Math.max(3, [...(K.V.object || '')].length) * .9, 60 * S) + 'px' });
    tl.fromTo([shellL, shellR, name], { opacity: 0, scale: .9, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: .4 }, .3);
    const t1 = 1.3;
    tl.to(name, { opacity: 0, duration: .2 }, t1); tl.set(parts.flatMap((q) => [q.r, q.e]), { opacity: 1 }, t1);
    tl.to(shellL, { x: -ow * .2, rotation: -8, svgOrigin: `${ox} ${oy + oh}`, opacity: .25, duration: .6, ease: 'power3.out' }, t1);
    tl.to(shellR, { x: ow * .2, rotation: 8, svgOrigin: `${ox + ow} ${oy + oh}`, opacity: .25, duration: .6, ease: 'power3.out' }, t1);
    // 引线 + 说明
    const lx = ox + ow + (portrait ? 40 : 90) * S;
    parts.forEach((q, i) => { const p = ps[i], t = t1 + .7 + i * .4, my = q.y + ph / 2;
      const ld = K.drawable(K.path(`M ${q.x + q.w} ${my} L ${lx - 10 * S} ${my}`, C('--ink'), K.SW * .5)); tl.to(ld, { strokeDashoffset: 0, duration: .25 }, t);
      const d = K.el('d-lab', p.label + (p.desc ? '：' : ''), { left: lx + 'px', top: my - fs * .7 + 'px', fontSize: fs + 'px', color: q.on ? C('--pen-red') : C('--ink') });
      if (p.desc) { const s = document.createElement('span'); s.style.fontWeight = 700; s.style.color = C('--ink-soft'); s.textContent = p.desc; d.appendChild(s); }
      tl.fromTo(d, { opacity: 0, x: -10 * S }, { opacity: 1, x: 0, duration: .3 }, t + .15);
      if (q.on) tl.fromTo(q.r, { scale: 1 }, { scale: 1.06, svgOrigin: `${q.x + q.w / 2} ${my}`, duration: .2, yoyo: true, repeat: 3 }, t + .3); });
""",
    dur=lambda d: round(1.3 + .7 + len(_l(d, "parts")[:6]) * .4 + 2.0, 2),
    examples={"prompt": {"title": "一个好提示词，里面是什么", "object": "一条提示词", "parts": [
        {"label": "角色", "desc": "你是谁"}, {"label": "目标", "desc": "要做成什么"}, {"label": "素材", "desc": "给它什么"},
        {"label": "约束", "desc": "不能怎样"}, {"label": "格式", "desc": "长什么样"}], "hl": "素材"}},
)

# ---------------------------------------------------------------- 7 等距流程
L["iso-journey"] = dict(
    label="等距旅程", ref="Lemo 等距信息图：一块块等距地块连成一条路，一个小东西走过每一站",
    vars=V(("title", "标题（可空）", "一个选题的旅程"),
           ("steps", "站点 JSON：[{icon, label}] 3–7 站", [
               {"icon": "💡", "label": "冒出想法"}, {"icon": "🔍", "label": "找对标"}, {"icon": "✍️", "label": "写稿"},
               {"icon": "🎙", "label": "录口播"}, {"icon": "🎬", "label": "剪辑"}, {"icon": "🚀", "label": "发布"}]),
           ("token", "走在路上的东西（emoji）", "📦"),
           BG),
    css=TXT + """
  .ij-i { position: absolute; display: flex; align-items: center; justify-content: center; line-height: 1; }
  .ij-l { position: absolute; font-weight: 900; color: var(--ink); white-space: nowrap; text-align: center; }
  .ij-t { position: absolute; line-height: 1; }""",
    js="""
    """ + PAL + """
    const st = (K.parse(K.V.steps) || []).slice(0, 7), n = st.length;
    const T = K.title(K.V.title || ''); if (K.V.title) K.animTitle(tl, T, .1);
    const top = (K.V.title ? T.bottom : H * .06) + 60 * S, bot = H * .92;
    // 等距网格上的 Z 字形路线
    // 之字形排列：横版左右排开、上下交错；竖版上下排开、左右交错
    const tw = portrait ? Math.min(W * .5, (bot - top) / (n + .8) * 1.7) : Math.min(W * .9 / (n + .2), (bot - top) * .6), th = tw * .5;
    const raw = st.map((_, k) => portrait ? [W / 2 + (k % 2 ? 1 : -1) * tw * .32, top + th * 1.2 + k * th * 1.15] : [W * .05 + tw * .55 + k * (W * .9 - tw * 1.1) / Math.max(1, n - 1), (top + bot) / 2 + (k % 2 ? 1 : -1) * th * .45]);
    const dx = 0, dy = 0;
    const pts = raw.map(([x, y]) => [x + dx, y + dy]), fs = Math.min(tw * .17, (portrait ? 40 : 32) * S);
    pts.forEach(([x, y], k) => {
      const col = PAL[k % PAL.length], t = .5 + k * .25, d = th * .35;
      const g = SV('g'); document.getElementById('ink').appendChild(g);
      K.path(`M ${x - tw / 2} ${y} L ${x} ${y + th / 2} L ${x} ${y + th / 2 + d} L ${x - tw / 2} ${y + d} Z`, C('--ink'), K.SW * .4, col, g).setAttribute('fill-opacity', .55);
      K.path(`M ${x + tw / 2} ${y} L ${x} ${y + th / 2} L ${x} ${y + th / 2 + d} L ${x + tw / 2} ${y + d} Z`, C('--ink'), K.SW * .4, col, g).setAttribute('fill-opacity', .35);
      K.path(`M ${x} ${y - th / 2} L ${x + tw / 2} ${y} L ${x} ${y + th / 2} L ${x - tw / 2} ${y} Z`, C('--ink'), K.SW * .5, C('--card'), g);
      tl.fromTo(g, { opacity: 0, y: -40 * S }, { opacity: 1, y: 0, duration: .35, ease: 'bounce.out' }, t);
      const ic = K.el('ij-i', st[k].icon || '•', { left: x - tw * .25 + 'px', top: y - th * .9 + 'px', width: tw * .5 + 'px', height: th * .8 + 'px', fontSize: th * .55 + 'px' });
      const lb = K.el('ij-l', st[k].label || '', { fontSize: fs + 'px' }); lb.style.left = x - lb.offsetWidth / 2 + 'px'; lb.style.top = y + th / 2 + d + 6 * S + 'px';
      tl.fromTo([ic, lb], { opacity: 0, y: 10 * S }, { opacity: 1, y: 0, duration: .3 }, t + .2);
    });
    const tk = K.el('ij-t', K.V.token || '●', { fontSize: th * .5 + 'px' }), off = (p) => ({ x: p[0] - tk.offsetWidth / 2, y: p[1] - tk.offsetHeight * .9 });
    tl.set(tk, Object.assign({ opacity: 0 }, off(pts[0])), 0); tl.to(tk, { opacity: 1, duration: .2 }, .6 + n * .25);
    let t = .8 + n * .25;
    for (let k = 1; k < n; k++) { const a = off(pts[k - 1]), b = off(pts[k]), o = { f: 0 };
      tl.to(o, { f: 1, duration: .55, ease: 'power1.inOut', onUpdate: () => gsap.set(tk, { x: a.x + (b.x - a.x) * o.f, y: a.y + (b.y - a.y) * o.f - Math.sin(Math.PI * o.f) * th * .5 }) }, t); t += .7; }
""",
    dur=lambda d: round(.8 + len(_l(d, "steps")[:7]) * .25 + (len(_l(d, "steps")[:7]) - 1) * .7 + 1.8, 2),
    examples={"topic": {"title": "一个选题的旅程", "steps": [
        {"icon": "💡", "label": "冒出想法"}, {"icon": "🔍", "label": "找对标"}, {"icon": "✍️", "label": "写稿"},
        {"icon": "🎙", "label": "录口播"}, {"icon": "🎬", "label": "剪辑"}, {"icon": "🚀", "label": "发布"}], "token": "📦"}},
)

# ---------------------------------------------------------------- 8 刮版画长镜头
L["long-pan"] = dict(
    label="长镜头横移", ref="Lemo 刮版画长镜头：黑底白线的长卷一镜横移过去，数字一路从少数到多",
    vars=V(("title", "标题（可空）", "从 0 到 1 万粉，一路上"),
           ("marks", "沿途的路标 JSON：[\"…\"] 3–6 个", ["第一条视频", "第一个爆款", "开始用工作台", "日更", "1 万粉"]),
           ("from", "起始数字", "0"),
           ("to", "最终数字", "10,000"),
           ("unit", "单位", "粉丝"),
           BG),
    css=TXT + """
  .lp-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; background: #0D0D0F; }
  .lp-m { position: absolute; font-weight: 900; color: #F3EFE4; white-space: nowrap; }
  .lp-n { position: absolute; font-weight: 900; color: #F3EFE4; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .lp-u { position: absolute; font-weight: 800; color: #A9A396; white-space: nowrap; }""",
    js="""
    const mk = (K.parse(K.V.marks) || []).slice(0, 6), n = mk.length;
    const bg = K.path(K.shape(-10, -10, W + 20, H + 20, 0), null, 0, '#0D0D0F'); tl.fromTo(bg, { opacity: 0 }, { opacity: 1, duration: .3 }, 0);
    const T = K.title(K.V.title || ''); if (K.V.title) { T.el.querySelectorAll('.txt').forEach((x) => x.style.color = '#F3EFE4'); T.hls.forEach((h) => h.style.opacity = .3); K.animTitle(tl, T, .2); }
    const cream = '#F3EFE4', LW = W * (n + 1) * .7, gy = H * (portrait ? .62 : .66);
    const g = SV('g'); document.getElementById('ink').appendChild(g);
    // 长卷：三层山脊线（白色刻线）+ 地面阴影线 + 路标桩
    [[.0, .22, 1.2], [.08, .14, .8], [.16, .08, .5]].forEach(([dy, amp, wv]) => { let d = ''; for (let x = 0; x <= LW; x += 30 * S) { const y = gy - H * amp * (.5 + .5 * Math.sin(x / (W * .35) * wv + dy * 10)) + H * dy; d += (x ? ' L ' : 'M ') + x + ' ' + y; } K.path(d, cream, (1.5 + amp * 8) * S, null, g).setAttribute('opacity', .4 + amp * 2); });
    for (let x = 0; x < LW; x += 18 * S) { const l = K.path(`M ${x} ${gy + 10 * S} L ${x - 30 * S} ${gy + 10 * S + H * .25}`, cream, 1 * S, null, g); l.setAttribute('opacity', .18); }
    K.path(`M 0 ${gy} L ${LW} ${gy}`, cream, 3 * S, null, g);
    const fs = (portrait ? 40 : 36) * S, labs = [];
    mk.forEach((m, i) => { const x = W * .7 * (i + 1); K.path(`M ${x} ${gy} L ${x} ${gy - H * .12}`, cream, 3 * S, null, g); K.path(K.roughEllipse(x, gy - H * .12, 10 * S, 10 * S, 0), null, 0, C('--pen-red') || '#E5372B', g);
      const e = K.el('lp-m', m, { fontSize: fs + 'px' }); labs.push([e, x]); });
    // 横移
    const pan = 1.6 * n + .8, o = { x: 0 };
    const upd = () => { g.setAttribute('transform', `translate(${-o.x},0)`); labs.forEach(([e, x]) => { e.style.left = x - o.x - e.offsetWidth / 2 + 'px'; e.style.top = gy - H * .12 - e.offsetHeight - 20 * S + 'px'; }); };
    upd(); tl.to(o, { x: LW - W, duration: pan, ease: 'power1.inOut', onUpdate: upd }, .6);
    // 计数
    const a = parseFloat(String(K.V.from || '0').replace(/[^\\d.]/g, '')) || 0, b = parseFloat(String(K.V.to || '0').replace(/[^\\d.]/g, '')) || 0;
    const num = K.el('lp-n', String(K.V.from || '0'), { fontSize: (portrait ? 110 : 96) * S + 'px', left: W * .06 + 'px', top: H * .78 + 'px' });
    const un = K.el('lp-u', K.V.unit || '', { fontSize: (portrait ? 40 : 36) * S + 'px' });
    const c = { v: a }; tl.to(c, { v: b, duration: pan, ease: 'power2.in', onUpdate: () => { num.textContent = Math.round(c.v).toLocaleString(); un.style.left = W * .06 + num.offsetWidth + 16 * S + 'px'; un.style.top = H * .78 + num.offsetHeight - un.offsetHeight - 8 * S + 'px'; } }, .6);
    tl.call(() => { num.textContent = String(K.V.to || ''); }, null, .6 + pan + .01);
""",
    dur=lambda d: round(.6 + 1.6 * max(1, len(_l(d, "marks")[:6])) + .8 + 1.6, 2),
    examples={"fans": {"title": "从 0 到 1 万粉，一路上", "marks": ["第一条视频", "第一个爆款", "开始用工作台", "日更", "1 万粉"], "from": "0", "to": "10,000", "unit": "粉丝"}},
)

# ---------------------------------------------------------------- 9 微游戏快闪
L["microgame"] = dict(
    label="闯关快闪", ref="Lemo 微游戏快闪：一关一个指令，越来越快，最后 Boss 关和通关画面",
    vars=V(("levels", "关卡指令 JSON：[\"…\"] 3–6 关", ["找到选题！", "写出钩子！", "剪掉废话！", "配上字幕！"]),
           ("boss", "Boss 关", "按时发布！"),
           ("win", "通关字", "CLEAR!"),
           BG),
    css="""  .mg-bg { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
  .mg-lv { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; letter-spacing: .15em; color: #fff; }
  .mg-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #fff; -webkit-text-stroke: .05em #111; paint-order: stroke fill; }
  .mg-bar { position: absolute; height: 1.1em; background: #fff; border-radius: .55em; }
  .mg-w { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #FFD60A; -webkit-text-stroke: .05em #111; paint-order: stroke fill; letter-spacing: .05em; }""",
    js="""
    const lv = (K.parse(K.V.levels) || []).slice(0, 6), n = lv.length;
    const bgs = ['#FF5A5F', '#3D8BFF', '#22C55E', '#A855F7', '#F59E0B', '#14B8A6'];
    let t = .2, d = 1.4;
    const all = lv.map((s, i) => ({ s, tag: `LEVEL ${i + 1}`, col: bgs[i % bgs.length] })).concat(K.V.boss ? [{ s: K.V.boss, tag: 'BOSS', col: '#111111', boss: true }] : []);
    all.forEach((L_, i) => {
      const bg = K.el('mg-bg', null, { background: L_.col }), tag = K.el('mg-lv', L_.tag, { top: H * .26 + 'px', fontSize: (portrait ? 54 : 48) * S + 'px', color: L_.boss ? '#FF5A5F' : '#fff' });
      const fs = Math.min(W * .86 / Math.max(3, [...L_.s].length), (portrait ? 150 : 150) * S), tx = K.el('mg-t', L_.s, { top: H * .42 + 'px', fontSize: fs + 'px' });
      const bar = K.el('mg-bar', null, { left: W * .2 + 'px', top: H * .72 + 'px', width: W * .6 + 'px', fontSize: 30 * S + 'px' });
      const els = [bg, tag, tx, bar];
      tl.set(els, { opacity: 0 }, 0); tl.set(els, { opacity: 1 }, t);
      tl.fromTo(tx, { scale: 1.8 }, { scale: 1, duration: .25, ease: 'back.out(2)' }, t);
      tl.fromTo(bar, { scaleX: 1, transformOrigin: '0 50%' }, { scaleX: 0, duration: d * .85, ease: 'none' }, t + .1);
      if (L_.boss) tl.fromTo(tx, { x: -10 * S }, { x: 10 * S, duration: .05, repeat: Math.round(d / .1), yoyo: true }, t + .3);
      tl.set(els, { opacity: 0 }, t + d);
      t += d + .02; d = Math.max(.6, d * (L_.boss ? 1 : .82)); if (all[i + 1] && all[i + 1].boss) d = 2.0;
    });
    const wb = K.el('mg-bg', null, { background: '#111' }), w = K.el('mg-w', K.V.win || 'CLEAR!', { top: H * .4 + 'px', fontSize: (portrait ? 150 : 170) * S + 'px' });
    tl.set([wb, w], { opacity: 0 }, 0); tl.set([wb, w], { opacity: 1 }, t); tl.fromTo(w, { scale: 0, rotation: -15 }, { scale: 1, rotation: 0, duration: .45, ease: 'back.out(2.5)' }, t);
    for (let k = 0; k < 24; k++) { const c = K.el(null, null, { position: 'absolute', left: W / 2 + 'px', top: H * .48 + 'px', width: 16 * S + 'px', height: 26 * S + 'px', background: bgs[k % 6] });
      tl.set(c, { opacity: 0 }, 0); tl.fromTo(c, { opacity: 1, x: 0, y: 0, rotation: 0 }, { x: (K.rnd() - .5) * W, y: (K.rnd() - .3) * H * .8, rotation: K.rnd() * 720, opacity: 0, duration: 1.4, ease: 'power2.out' }, t + .1); }
""",
    dur=lambda d: round(.2 + sum(max(.6, 1.4 * .82 ** i) + .02 for i in range(len(_l(d, "levels")[:6]))) + (2.02 if d.get("boss") else 0) + 2.0, 2),
    examples={"video": {"levels": ["找到选题！", "写出钩子！", "剪掉废话！", "配上字幕！"], "boss": "按时发布！", "win": "CLEAR!"}},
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
