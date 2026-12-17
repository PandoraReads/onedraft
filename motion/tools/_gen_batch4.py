#!/usr/bin/env python3
"""第四批版式（12-04）：9 个，风格参考 MIT 许可的 code-video（X 系列）/ Lemo-Opuscar（L 系列）的风格描述，
代码为 OneDraft 原创实现（不含对方代码）。署名见 motion/THIRD_PARTY.md。
运行：python3 motion/tools/_gen_batch4.py  → 写 motion/templates/<name>/template.html + examples/*.json
"""
import json, pathlib

T = pathlib.Path(__file__).resolve().parents[1] / "templates"

HEAD = """<!doctype html>
<html data-composition-variables='__VARS__'>
<head>
<meta charset="utf-8">
<link rel="stylesheet" href="fonts/lxgwwenkai-bold.css">
<link rel="stylesheet" href="fonts/lxgwwenkai-regular.css">
<link rel="stylesheet" href="style.css">
<link rel="stylesheet" href="base.css">
<style>
  #root { width: __W__px; height: __H__px; }
  .mono { font-family: 'SF Mono', Menlo, 'JetBrains Mono', 'Noto Sans Mono CJK SC', 'PingFang SC', monospace; }
__CSS__
</style>
</head>
<body>
<div id="root" data-composition-id="root" data-width="__W__" data-height="__H__" data-duration="__DUR__">
  <svg id="ink" width="__W__" height="__H__" viewBox="0 0 __W__ __H__"></svg>
  <div id="layer"></div>
  <script src="vars.js"></script>
  <script src="gsap.min.js"></script>
  <script src="ink.js"></script>
  <script>
  (function () {
    const K = OCInk.init(__W__, __H__), { W, H, S, C, portrait } = K;
    const tl = gsap.timeline({ paused: true }); tl.set({}, {}, __DUR__);
__JS__
    window.__timelines = window.__timelines || {}; window.__timelines['root'] = tl;
  })();
  </script>
</div>
</body>
</html>
"""


def V(*items):
    return json.dumps([{"id": i, "type": "string", "label": l, "default": d if isinstance(d, str) else json.dumps(d, ensure_ascii=False)} for i, l, d in items],
                      ensure_ascii=False, indent=1).replace("'", "&#39;")


L = {}

# ---------------------------------------------------------------- 1 终端打字
L["terminal"] = dict(
    label="终端打字", ref="X14 CRT 终端 / L39 ASCII 终端",
    vars=V(("title", "标题（可空）", "一句话让 Claude 写好周报"),
           ("window", "窗口标题", "Claude Code"),
           ("lines", "行 JSON：[{type: in|out, text}]；in 是输入（逐字打出），out 是回复", [
               {"type": "in", "text": "帮我把这周的会议记录整理成周报，按项目分组"},
               {"type": "out", "text": "好的，读取了 12 份会议记录……"},
               {"type": "out", "text": "✓ 已按 3 个项目整理，保存为 周报-12月第1周.md"}]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .term { white-space: pre-wrap; word-break: break-all; line-height: 1.5; color: var(--ink); }
  .term .p { color: var(--pen-blue); font-weight: 700; }
  .term .o { color: var(--ink-soft); }
  .term .ok { color: var(--ink); font-weight: 700; }
  .cursor { display: inline-block; width: .6em; height: 1.1em; background: var(--pen-red); vertical-align: -0.15em; margin-left: 2px; }
  .wbar { display: flex; align-items: center; gap: 10px; color: var(--ink-soft); font-weight: 700; }
  .wbar i { width: 18px; height: 18px; border-radius: 50%; display: inline-block; }""",
    js="""
    const lines = K.parse(K.V.lines);
    let top = portrait ? H * 0.2 : H * 0.12;
    if (K.V.title) { const T = K.title(K.V.title); K.animTitle(tl, T, 0.2); top = T.bottom + 60 * S; }
    const bw0 = W * (portrait ? 0.88 : 0.76), fs0 = (portrait ? 40 : 36) * S, perRow = Math.max(8, Math.floor((bw0 - 80 * S) / (fs0 * 0.95)));
    const rows = lines.reduce((a, l) => a + Math.ceil(([...(l.text || '')].length + 2) / perRow) * 1.5 + .75, 0);
    const bh0 = Math.min(H * .9 - top, Math.max(rows * fs0 + 150 * S, (portrait ? 600 : 380) * S));
    const b = { x: (W - bw0) / 2, y: top + (portrait ? (H * .9 - top - bh0) * .45 : 0), w: bw0, h: bh0 };
    const t0 = K.V.title ? 1.0 : 0.3;
    K.card(tl, b, t0);
    const bar = K.el('wbar mono', null, { left: b.x + 28 * S + 'px', top: b.y + 22 * S + 'px', fontSize: 26 * S + 'px' });
    ['--pen-red', '--marker', '--pen-blue'].forEach(k => { const i = document.createElement('i'); i.style.background = C(k); i.style.width = i.style.height = 18 * S + 'px'; bar.appendChild(i); });
    bar.appendChild(document.createTextNode(K.V.window || ''));
    tl.fromTo(bar, { opacity: 0 }, { opacity: 1, duration: .3 }, t0 + .3);
    const fs = (portrait ? 40 : 36) * S;
    const box = K.el('term mono', null, { left: b.x + 40 * S + 'px', top: b.y + 80 * S + 'px', width: b.w - 80 * S + 'px', height: b.h - 110 * S + 'px', fontSize: fs + 'px', overflow: 'hidden' });
    const cur = document.createElement('span'); cur.className = 'cursor';
    let t = t0 + 0.7;
    lines.forEach((ln) => {
      const row = document.createElement('div'); row.style.marginBottom = '0.5em'; box.appendChild(row);
      if (ln.type === 'in') {
        const p = document.createElement('span'); p.className = 'p'; p.textContent = '› '; row.appendChild(p);
        const s = document.createElement('span'); row.appendChild(s); const txt = ln.text || '';
        tl.set(row, { opacity: 1 }, t); tl.call(() => s.appendChild(cur), null, t);
        const o = { n: 0 };
        tl.to(o, { n: txt.length, duration: Math.max(0.4, txt.length * 0.05), ease: 'none', onUpdate: () => { s.textContent = txt.slice(0, Math.round(o.n)); s.appendChild(cur); } }, t);
        t += Math.max(0.4, txt.length * 0.05) + 0.35;
      } else {
        row.className = /^[✓✔]/.test(ln.text || '') ? 'ok' : 'o'; row.textContent = ln.text || '';
        tl.fromTo(row, { opacity: 0, y: 10 * S }, { opacity: 1, y: 0, duration: 0.3 }, t);
        tl.call(() => row.appendChild(cur), null, t + 0.05);
        t += 0.55;
      }
      tl.set(row, { opacity: 0 }, 0);
    });
    tl.to(cur, { opacity: 0, duration: 0.01, repeat: 8, yoyo: true, repeatDelay: 0.25 }, t);
""",
    dur=lambda d: round((1.0 if d.get("title") else 0.3) + 0.7 + sum(max(0.4, len(x.get("text", "")) * 0.05) + 0.35 if x.get("type") == "in" else 0.55 for x in d["lines"]) + 2.2, 2),
    examples={"weekly-report": {"title": "一句话让 Claude 写好周报", "window": "Claude Code", "lines": [
        {"type": "in", "text": "帮我把这周的会议记录整理成周报，按项目分组"},
        {"type": "out", "text": "好的，读取了 12 份会议记录……"},
        {"type": "out", "text": "✓ 已按 3 个项目整理，保存为 周报-12月第1周.md"}]}},
)

# ---------------------------------------------------------------- 2 宜家式步骤图
L["assembly-steps"] = dict(
    label="组装步骤", ref="X28 组装说明书",
    vars=V(("title", "标题", "3 步装好 Obsidian 插件"),
           ("steps", "步骤 JSON：[{text, sub?, icon?}]，2–6 步；icon 是一个符号或 emoji", [
               {"text": "打开设置", "sub": "左下角齿轮", "icon": "⚙"},
               {"text": "关掉安全模式", "sub": "第三方插件", "icon": "🔓"},
               {"text": "搜索并安装", "sub": "输入插件名", "icon": "🔍"},
               {"text": "启用", "sub": "打开开关", "icon": "✓"}]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .step-n { font-weight: 900; line-height: 1; color: var(--ink); }
  .step-ic { display: flex; align-items: center; justify-content: center; }
  .step-t { font-weight: 800; text-align: center; line-height: 1.2; }
  .step-s { color: var(--ink-soft); text-align: center; line-height: 1.25; }""",
    js="""
    const steps = K.parse(K.V.steps), n = steps.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const top = T.bottom + 70 * S, bottom = H * (portrait ? 0.92 : 0.9);
    const cols = portrait ? (n <= 3 ? 1 : 2) : Math.min(n, n === 4 ? 4 : 3), rows = Math.ceil(n / cols);
    const gap = (portrait ? 44 : 50) * S, bw = (W * 0.88 - gap * (cols - 1)) / cols, bh = Math.min((bottom - top - gap * (rows - 1)) / rows, bw * 1.1);
    const y0 = top + (bottom - top - (rows * bh + (rows - 1) * gap)) / 2, x0 = W * 0.06;
    const boxes = steps.map((_, i) => ({ x: x0 + (i % cols) * (bw + gap), y: y0 + Math.floor(i / cols) * (bh + gap), w: bw, h: bh }));
    boxes.forEach((b, i) => {
      const t = 1.3 + i * 1.0, st = steps[i];
      K.card(tl, b, t);
      const nn = K.el('step-n', String(i + 1), { left: b.x + 22 * S + 'px', top: b.y + 16 * S + 'px', fontSize: Math.min(bh * .22, 86 * S) + 'px' });
      const icS = Math.min(bh * .34, bw * .4);
      const ring = K.drawable(K.path(K.roughEllipse(b.x + b.w / 2, b.y + bh * .36, icS * .62, icS * .62, 4 * S), C('--ink'), K.SW * .6));
      const ic = K.el('step-ic', st.icon || '•', { left: b.x + b.w / 2 - icS / 2 + 'px', top: b.y + bh * .36 - icS / 2 + 'px', width: icS + 'px', height: icS + 'px', fontSize: icS * .6 + 'px' });
      const tt = K.el('step-t', st.text || '', { left: b.x + 16 * S + 'px', width: b.w - 32 * S + 'px', top: b.y + bh * .62 + 'px', fontSize: Math.min(bh * .12, 48 * S) + 'px' });
      const ss = st.sub ? K.el('step-s', st.sub, { left: b.x + 16 * S + 'px', width: b.w - 32 * S + 'px', top: b.y + bh * .62 + Math.min(bh * .12, 48 * S) * 1.4 + 'px', fontSize: Math.min(bh * .085, 32 * S) + 'px' }) : null;
      tl.fromTo(nn, { opacity: 0, scale: .4 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2)' }, t + .15);
      tl.to(ring, { strokeDashoffset: 0, duration: .4 }, t + .2);
      tl.fromTo(ic, { opacity: 0, scale: .3, rotation: -20 }, { opacity: 1, scale: 1, rotation: 0, duration: .4, ease: 'back.out(2.2)' }, t + .35);
      tl.fromTo([tt, ss].filter(Boolean), { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .3, stagger: .1 }, t + .5);
      if (i < n - 1 && Math.floor((i + 1) / cols) === Math.floor(i / cols)) {
        const ax = b.x + b.w + gap * .15, ay = b.y + bh * .36, bx = b.x + b.w + gap * .85;
        const ar = K.drawable(K.path(`M ${ax} ${ay} L ${bx} ${ay} M ${bx - 14 * S} ${ay - 12 * S} L ${bx} ${ay} L ${bx - 14 * S} ${ay + 12 * S}`, C('--pen-red'), K.SW * .7));
        tl.to(ar, { strokeDashoffset: 0, duration: .35 }, t + .8);
      }
    });
    const last = boxes[n - 1], tc = 1.3 + n * 1.0;
    const ck = K.drawable(K.path(K.check(last.x + last.w - 50 * S, last.y + 50 * S, 34 * S), C('--pen-red'), K.SW * 1.2));
    tl.to(ck, { strokeDashoffset: 0, duration: .4 }, tc);
""",
    dur=lambda d: round(1.3 + len(d["steps"]) * 1.0 + 0.4 + 2.0, 2),
    examples={"obsidian-plugin": {"title": "4 步装好 Obsidian 插件", "steps": [
        {"text": "打开设置", "sub": "左下角齿轮", "icon": "⚙"}, {"text": "关掉安全模式", "sub": "第三方插件", "icon": "🔓"},
        {"text": "搜索并安装", "sub": "输入插件名", "icon": "🔍"}, {"text": "启用", "sub": "打开开关", "icon": "✓"}]}},
)

# ---------------------------------------------------------------- 3 路线图
L["route-map"] = dict(
    label="路线图", ref="X16 地铁线路图",
    vars=V(("title", "标题", "我的 AI 学习路线"),
           ("stations", "站点 JSON：[{name, sub?}]，3–7 站", [
               {"name": "会提问", "sub": "第 1 周"}, {"name": "会写提示词", "sub": "第 2 周"}, {"name": "用 AI 写作", "sub": "第 1 月"},
               {"name": "搭工作流", "sub": "第 2 月"}, {"name": "做自己的 Agent", "sub": "第 3 月"}]),
           ("highlight", "终点后加大号站牌（1 = 加）", "1"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .st-n { font-weight: 800; white-space: nowrap; text-align: center; }
  .st-s { color: var(--ink-soft); white-space: nowrap; text-align: center; }
  .terminus { display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--on-accent, var(--card)); background: var(--accent-fill, var(--pen-blue)); border-radius: 10px; padding: 0 .8em; white-space: nowrap; }""",
    js="""
    const st = K.parse(K.V.stations), n = st.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const pts = [];
    if (!portrait) {   // 横版：一条横线，中间起伏一次（45° 折线）
      const y1 = H * .52, y2 = H * .68, xL = W * .1, xR = W * .9;
      for (let i = 0; i < n; i++) { const x = xL + (xR - xL) * i / (n - 1); pts.push([x, i % 2 ? y2 : y1]); }
    } else {           // 竖版：蛇形向下
      const yT = T.bottom + 120 * S, yB = H * .88;
      for (let i = 0; i < n; i++) { const y = yT + (yB - yT) * i / (n - 1); pts.push([W * .2, y]); }
    }
    let d = `M ${pts[0][0]} ${pts[0][1]}`;
    for (let i = 1; i < n; i++) {
      const [ax, ay] = pts[i - 1], [bx, by] = pts[i];
      if (!portrait) { const mx = (ax + bx) / 2; d += ` L ${mx - Math.abs(by - ay) / 2} ${ay} L ${mx + Math.abs(by - ay) / 2} ${by} L ${bx} ${by}`; }
      else { d += ` L ${bx} ${by}`; }
    }
    const lineW = 22 * S;
    const shadow = K.path(d, C('--ink'), lineW + 8 * S); shadow.setAttribute('stroke-linejoin', 'round'); shadow.setAttribute('stroke-linecap', 'round'); shadow.setAttribute('opacity', .15);
    const line = K.path(d, C('--accent-fill') || C('--pen-blue'), lineW); line.setAttribute('stroke-linejoin', 'round'); line.setAttribute('stroke-linecap', 'round');
    [shadow, line].forEach(K.drawable);
    const T0 = 1.2, step = 0.8;
    tl.to([shadow, line], { strokeDashoffset: 0, duration: step * (n - 1) + .3, ease: 'none' }, T0);
    const train = K.path(K.roughEllipse(0, 0, 16 * S, 16 * S, 0), C('--card'), K.SW * .8, C('--pen-red'));
    const L0 = line.getTotalLength(), o = { p: 0 };
    tl.fromTo(train, { opacity: 0 }, { opacity: 1, duration: .2 }, T0);
    tl.to(o, { p: 1, duration: step * (n - 1) + .3, ease: 'none', onUpdate: () => { const q = line.getPointAtLength(L0 * o.p); train.setAttribute('transform', `translate(${q.x},${q.y})`); } }, T0);
    const fs = (portrait ? 46 : 40) * S;
    pts.forEach(([x, y], i) => {
      const t = T0 + i * step * (n - 1) / Math.max(1, n - 1) + .05;
      const ring = K.path(K.roughEllipse(x, y, 24 * S, 24 * S, 0), C('--ink'), 7 * S, C('--card'));
      tl.fromTo(ring, { scale: 0, transformOrigin: `${x}px ${y}px` }, { scale: 1, duration: .3, ease: 'back.out(2.5)' }, t);
      const above = portrait ? false : !(i % 2);
      const lx = portrait ? x + 60 * S : x, w = (portrait ? W * .68 : W * .8 / n);
      const nm = K.el('st-n', st[i].name || '', { fontSize: fs + 'px', width: w + 'px', left: (portrait ? lx : lx - w / 2) + 'px',
        top: (portrait ? y - fs * (st[i].sub ? 1.05 : .7) : (above ? y - 70 * S - fs * (st[i].sub ? 1.9 : 1) : y + 52 * S)) + 'px', textAlign: portrait ? 'left' : 'center' });
      const sb = st[i].sub ? K.el('st-s', st[i].sub, { fontSize: fs * .66 + 'px', width: w + 'px', left: nm.style.left, top: nm.offsetTop + fs * 1.25 + 'px', textAlign: nm.style.textAlign }) : null;
      tl.fromTo([nm, sb].filter(Boolean), { opacity: 0, y: (above ? -1 : 1) * 12 * S }, { opacity: 1, y: 0, duration: .3, stagger: .08 }, t + .1);
    });
    if (K.V.highlight === '1' || K.V.highlight === 1) {
      const [x, y] = pts[n - 1], tt = T0 + step * (n - 1) + .6;
      const big = K.path(K.roughEllipse(x, y, 40 * S, 40 * S, 0), C('--pen-red'), 9 * S);
      tl.fromTo(big, { scale: 0, transformOrigin: `${x}px ${y}px` }, { scale: 1, duration: .4, ease: 'back.out(2)' }, tt);
    }
""",
    dur=lambda d: round(1.2 + 0.8 * (len(d["stations"]) - 1) + 0.3 + 1.0 + 2.0, 2),
    examples={"ai-learning": {"title": "我的 AI 学习路线", "stations": [
        {"name": "会提问", "sub": "第 1 周"}, {"name": "会写提示词", "sub": "第 2 周"}, {"name": "用 AI 写作", "sub": "第 1 月"},
        {"name": "搭工作流", "sub": "第 2 月"}, {"name": "做自己的 Agent", "sub": "第 3 月"}], "highlight": "1"}},
)

# ---------------------------------------------------------------- 4 小票清单
L["receipt"] = dict(
    label="小票清单", ref="X15 热敏小票",
    vars=V(("title", "标题（店名位置）", "AI 工具月度账单"),
           ("items", "条目 JSON：[{name, value}]", [{"name": "ChatGPT Plus", "value": "¥145"}, {"name": "Claude Pro", "value": "¥145"},
                                                    {"name": "Midjourney", "value": "¥72"}, {"name": "剪映 VIP", "value": "¥30"}]),
           ("total", "合计 JSON：{name, value}", {"name": "合计", "value": "¥392"}),
           ("footer", "底部一句话", "每天省 2 小时，值不值？"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .rc { color: var(--ink); }
  .rc-row { display: flex; justify-content: space-between; align-items: baseline; gap: .6em; white-space: nowrap; }
  .rc-row .dots { flex: 1; border-bottom: 3px dotted var(--ink-soft); transform: translateY(-.25em); }
  .rc-head { text-align: center; font-weight: 900; }
  .rc-sep { border-top: 3px dashed var(--ink-soft); }
  .rc-total { font-weight: 900; }
  .rc-foot { text-align: center; color: var(--ink-soft); }
  .barcode { height: 1.6em; background: repeating-linear-gradient(90deg, var(--ink) 0 3px, transparent 3px 6px, var(--ink) 6px 10px, transparent 10px 12px, var(--ink) 12px 13px, transparent 13px 17px); }""",
    js="""
    const items = K.parse(K.V.items), tot = K.parse(K.V.total || '{}'), n = items.length;
    const pw = portrait ? W * .78 : W * .38, x = (W - pw) / 2, fs = (portrait ? 44 : 38) * S, lh = fs * 1.75;
    const h = lh * (n + 4.3) + (K.V.footer ? lh * 2.4 : lh * .6) + 60 * S, y = Math.max(H * .05, (H - h) / 2);
    const so = 12 * S;
    let d = `M ${x} ${y} L ${x + pw} ${y} L ${x + pw} ${y + h}`;
    const zz = 16; for (let k = zz; k >= 0; k--) d += ` L ${x + pw * k / zz} ${y + h + (k % 2 ? 18 * S : 0)}`;
    d += ' Z';
    const sh = K.path(d, null, 0, C('--ink')); sh.setAttribute('transform', `translate(${so},${so})`); sh.setAttribute('opacity', .14);
    const paper = K.path(d, C('--card-stroke') || C('--ink'), 2 * S, C('--card'));
    const clip = document.createElementNS('http://www.w3.org/2000/svg', 'clipPath'); clip.id = 'rcclip';
    const cr = document.createElementNS('http://www.w3.org/2000/svg', 'rect'); cr.setAttribute('x', 0); cr.setAttribute('y', 0); cr.setAttribute('width', W); cr.setAttribute('height', 0);
    clip.appendChild(cr); K.svg.appendChild(clip); sh.setAttribute('clip-path', 'url(#rcclip)'); paper.setAttribute('clip-path', 'url(#rcclip)');
    tl.to(cr, { attr: { height: y + h + 40 * S }, duration: .9, ease: 'power1.out' }, .2);
    const box = K.el('rc mono', null, { left: x + 44 * S + 'px', top: y + 34 * S + 'px', width: pw - 88 * S + 'px', fontSize: fs + 'px' });
    const add = (cls, html, t) => { const e = document.createElement('div'); e.className = cls; e.innerHTML = html; e.style.minHeight = lh + 'px'; e.style.display = cls.includes('rc-row') ? 'flex' : 'block'; box.appendChild(e); tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .15 }, t); return e; };
    const esc = (s) => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
    let t = .8;
    const hd = add('rc-head', esc(K.V.title || ''), t); hd.style.fontSize = fs * 1.25 + 'px'; t += .3;
    const sep = () => { const e = add('rc-sep', '', t); e.style.minHeight = '0'; e.style.margin = lh * .35 + 'px 0'; t += .15; };
    sep();
    items.forEach((it) => { add('rc-row', `<span>${esc(it.name)}</span><span class="dots"></span><span>${esc(it.value)}</span>`, t); t += .45; });
    sep();
    const tr = add('rc-row rc-total', `<span>${esc(tot.name || '合计')}</span><span class="dots"></span><span>${esc(tot.value || '')}</span>`, t + .2); tr.style.fontSize = fs * 1.3 + 'px';
    tl.fromTo(tr, { scale: 1.25, transformOrigin: '100% 50%' }, { scale: 1, duration: .35, ease: 'back.out(2)' }, t + .2); t += .9;
    if (K.V.footer) { add('rc-foot', esc(K.V.footer), t); t += .3; const bc = add('barcode', '', t); bc.style.minHeight = '0'; bc.style.margin = lh * .3 + 'px 12%'; }
""",
    dur=lambda d: round(0.8 + 0.3 + 0.3 + len(d["items"]) * 0.45 + 0.9 + (0.6 if d.get("footer") else 0) + 2.4, 2),
    examples={"ai-bill": {"title": "AI 工具月度账单", "items": [{"name": "ChatGPT Plus", "value": "¥145"}, {"name": "Claude Pro", "value": "¥145"},
                                                              {"name": "Midjourney", "value": "¥72"}, {"name": "剪映 VIP", "value": "¥30"}],
                          "total": {"name": "合计", "value": "¥392"}, "footer": "每天省 2 小时，值不值？"}},
)

# ---------------------------------------------------------------- 5 拆解图
L["exploded"] = dict(
    label="拆解图", ref="L14 爆炸图拆解",
    vars=V(("title", "标题", "一个 AI Agent 由什么组成"),
           ("center", "中心 JSON：{name, sub?}", {"name": "Agent", "sub": "智能体"}),
           ("parts", "部件 JSON：[{name, sub?}]，3–6 个", [{"name": "大模型", "sub": "大脑"}, {"name": "工具", "sub": "手脚"},
                                                          {"name": "记忆", "sub": "笔记本"}, {"name": "规划", "sub": "待办清单"}]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .ex-n { font-weight: 800; text-align: center; line-height: 1.15; }
  .ex-s { color: var(--ink-soft); text-align: center; }
  .ex-c { font-weight: 900; text-align: center; color: var(--on-accent, var(--ink)); }""",
    js="""
    const parts = K.parse(K.V.parts), cen = K.parse(K.V.center || '{}'), n = parts.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const cx = W / 2, cy = portrait ? (T.bottom + H * .96) / 2 : (T.bottom + H * .95) / 2;
    const cw = (portrait ? 340 : 320) * S, ch = (portrait ? 220 : 190) * S;
    const cb = { x: cx - cw / 2, y: cy - ch / 2, w: cw, h: ch };
    K.card(tl, cb, 1.0, { fill: C('--accent-fill') || C('--marker') });
    const cn = K.el('ex-c', cen.name || '', { left: cb.x + 'px', width: cw + 'px', top: cb.y + ch * .22 + 'px', fontSize: ch * .3 + 'px' });
    const cs = cen.sub ? K.el('ex-c', cen.sub, { left: cb.x + 'px', width: cw + 'px', top: cb.y + ch * .6 + 'px', fontSize: ch * .15 + 'px', fontWeight: 600 }) : null;
    tl.fromTo([cn, cs].filter(Boolean), { opacity: 0 }, { opacity: 1, duration: .3 }, 1.3);
    const rx = portrait ? W * .34 : W * .33, ry = portrait ? (H * .96 - T.bottom) * .36 : (H * .95 - T.bottom) * .34;
    const pw = (portrait ? 300 : 300) * S, ph = (portrait ? 170 : 150) * S;
    parts.forEach((p, i) => {
      const a = -Math.PI / 2 + i * 2 * Math.PI / n + (n % 2 ? 0 : Math.PI / n);
      const px = cx + rx * Math.cos(a), py = cy + ry * Math.sin(a), t = 1.9 + i * .7;
      const b = { x: px - pw / 2, y: py - ph / 2, w: pw, h: ph };
      const ln = K.drawable(K.path(`M ${cx + cw / 2 * Math.cos(a) * .9} ${cy + ch / 2 * Math.sin(a) * .9} L ${px - pw / 2 * Math.cos(a) * .95} ${py - ph / 2 * Math.sin(a) * .95}`, C('--ink-soft'), K.SW * .5));
      ln.setAttribute('stroke-dasharray', `${9 * S} ${7 * S}`); ln.style.strokeDasharray = `${9 * S} ${7 * S}`;
      tl.fromTo(ln, { opacity: 0 }, { opacity: .8, duration: .3 }, t + .35);
      const g = K.card(tl, b, t);
      const nm = K.el('ex-n', p.name || '', { left: b.x + 'px', width: pw + 'px', top: b.y + ph * (p.sub ? .2 : .32) + 'px', fontSize: ph * .26 + 'px' });
      const sb = p.sub ? K.el('ex-s', p.sub, { left: b.x + 'px', width: pw + 'px', top: b.y + ph * .58 + 'px', fontSize: ph * .17 + 'px' }) : null;
      const els = [g.shadow, g.face, nm, sb].filter(Boolean);
      tl.fromTo(els, { x: cx - px, y: cy - py }, { x: 0, y: 0, duration: .55, ease: 'back.out(1.4)' }, t);
      tl.fromTo([nm, sb].filter(Boolean), { opacity: 0 }, { opacity: 1, duration: .25 }, t + .3);
    });
""",
    dur=lambda d: round(1.9 + len(d["parts"]) * 0.7 + 0.6 + 2.2, 2),
    examples={"agent-parts": {"title": "一个 AI Agent 由什么组成", "center": {"name": "Agent", "sub": "智能体"},
                              "parts": [{"name": "大模型", "sub": "大脑"}, {"name": "工具", "sub": "手脚"}, {"name": "记忆", "sub": "笔记本"}, {"name": "规划", "sub": "待办清单"}]}},
)

# ---------------------------------------------------------------- 6 翻牌揭晓
L["split-flap"] = dict(
    label="翻牌揭晓", ref="X11 翻牌显示板",
    vars=V(("label", "上方小字", "Apex Dashboard 累计下载"),
           ("value", "翻出来的内容（≤10 个字符最好看）", "68,000+"),
           ("sub", "下方一句话（可空）", "一个人做的 Obsidian 插件"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .flap { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; border-radius: 10px;
    background: var(--ink); color: var(--card); overflow: hidden; }
  .flap::after { content: ''; position: absolute; left: 0; right: 0; top: 50%; height: 3px; background: var(--paper); opacity: .6; }
  .fl-label { text-align: center; font-weight: 700; color: var(--ink-soft); white-space: nowrap; }
  .fl-sub { text-align: center; font-weight: 700; white-space: nowrap; }""",
    js="""
    const val = [...String(K.V.value || '')], n = val.length;
    const fw = Math.min((portrait ? 128 : 150) * S, W * .86 / Math.max(n, 1) - 12 * S), fh = fw * 1.45, gap = 12 * S;
    const x0 = (W - (n * fw + (n - 1) * gap)) / 2, y0 = H / 2 - fh / 2;
    const lb = K.el('fl-label', K.V.label || '', { left: 0, width: W + 'px', top: y0 - (portrait ? 150 : 120) * S + 'px', fontSize: (portrait ? 52 : 46) * S + 'px' });
    tl.fromTo(lb, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, .2);
    const pool = '0123456789ABCDEFGHJKLMNPRSTUVWXYZ#%+';
    val.forEach((ch, i) => {
      const f = K.el('flap', ' ', { left: x0 + i * (fw + gap) + 'px', top: y0 + 'px', width: fw + 'px', height: fh + 'px', fontSize: fw * .78 + 'px' });
      tl.fromTo(f, { opacity: 0, scaleY: .2 }, { opacity: 1, scaleY: 1, duration: .25 }, .5 + i * .05);
      const flips = 6 + i * 2, t = .8 + i * .12;
      for (let k = 0; k < flips; k++) {
        const c = k === flips - 1 ? ch : pool[Math.floor(K.rnd() * pool.length)];
        tl.call(() => { f.textContent = c; }, null, t + k * .07);
        tl.fromTo(f, { scaleY: .85 }, { scaleY: 1, duration: .06 }, t + k * .07);
      }
      tl.call(() => { f.textContent = ch; }, null, t + flips * .07 + .01);
    });
    const tEnd = .8 + (n - 1) * .12 + (6 + (n - 1) * 2) * .07 + .2;
    if (K.V.sub) {
      const sb = K.el('fl-sub', K.V.sub, { left: 0, width: W + 'px', top: y0 + fh + (portrait ? 90 : 70) * S + 'px', fontSize: (portrait ? 56 : 50) * S + 'px' });
      tl.fromTo(sb, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, tEnd);
    }
    const ul = K.drawable(K.path(K.roughLine(x0, y0 + fh + 30 * S, x0 + n * fw + (n - 1) * gap, y0 + fh + 30 * S, 4 * S), C('--pen-red'), K.SW));
    tl.to(ul, { strokeDashoffset: 0, duration: .4 }, tEnd + .2);
""",
    dur=lambda d: round(0.8 + (len(str(d.get("value", ""))) - 1) * 0.12 + (6 + (len(str(d.get("value", ""))) - 1) * 2) * 0.07 + 0.6 + 2.5, 2),
    examples={"apex-downloads": {"label": "Apex Dashboard 累计下载", "value": "68,000+", "sub": "一个人做的 Obsidian 插件"}},
)

# ---------------------------------------------------------------- 7 线索板
L["detective-board"] = dict(
    label="线索板", ref="X22 侦探线索板",
    vars=V(("title", "标题", "为什么你的 Bot 总跑偏？"),
           ("center", "中心结论", "顺序错了"),
           ("clues", "线索 JSON：[{text}]，3–6 条", [{"text": "一上来就设定时任务"}, {"text": "没先跑通一次"}, {"text": "技能没教会"}, {"text": "记忆没打开"}]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .clue { display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 700; line-height: 1.25; padding: 0 .5em; }
  .verdict { display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: var(--on-accent, var(--ink)); }""",
    js="""
    const clues = K.parse(K.V.clues), n = clues.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const top = T.bottom + 40 * S, cx = W / 2, cy = (top + H * .95) / 2;
    const vw = (portrait ? 420 : 380) * S, vh = (portrait ? 200 : 170) * S;
    const cw = (portrait ? 360 : 330) * S, chh = (portrait ? 170 : 140) * S;
    const slots = [];
    if (!portrait) { const ys = [top + chh * .2, H * .95 - chh * 1.2]; for (let i = 0; i < n; i++) { const row = i % 2, k = Math.floor(i / 2), m = Math.ceil(n / 2); slots.push([W * (0.12 + 0.76 * (m === 1 ? .5 : k / (m - 1))) - cw / 2, ys[row]]); } }
    else { for (let i = 0; i < n; i++) { const side = i % 2, k = Math.floor(i / 2), m = Math.ceil(n / 2); const y = top + (H * .95 - top - chh) * (m === 1 ? .2 : k / (m - 1)); slots.push([side ? W * .97 - cw : W * .03, y + (side ? chh * .4 : 0)]); } }
    const vb = { x: cx - vw / 2, y: cy - vh / 2, w: vw, h: vh };
    clues.forEach((c, i) => {
      const [x, y] = slots[i], t = 1.2 + i * .7, b = { x, y, w: cw, h: chh };
      const rot = (K.rnd() - .5) * 6;
      const g = K.card(tl, b, t);
      const e = K.el('clue', c.text || '', { left: x + 'px', top: y + 'px', width: cw + 'px', height: chh + 'px', fontSize: Math.min(chh * .24, 40 * S, (cw - 30 * S) * 1.9 / Math.max(4, [...(c.text || '')].length)) + 'px', transform: `rotate(${rot}deg)` });
      [g.shadow, g.face].forEach(p => p.setAttribute('transform', `rotate(${rot} ${x + cw / 2} ${y + chh / 2})`));
      tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .25 }, t + .25);
      const pin = K.path(K.roughEllipse(x + cw / 2, y + 6 * S, 12 * S, 12 * S, 0), null, 0, C('--pen-red'));
      tl.fromTo(pin, { scale: 0, transformOrigin: `${x + cw / 2}px ${y + 6 * S}px` }, { scale: 1, duration: .2, ease: 'back.out(3)' }, t + .3);
      const sx = x + cw / 2, sy = y + 6 * S, mx = (sx + cx) / 2, my = (sy + cy) / 2 + 40 * S;
      const str = K.drawable(K.path(`M ${sx} ${sy} Q ${mx} ${my} ${cx} ${cy}`, C('--pen-red'), 4 * S));
      tl.to(str, { strokeDashoffset: 0, duration: .45 }, 1.2 + n * .7 + i * .12);
    });
    const tv = 1.2 + n * .7 + n * .12 + .4;
    K.card(tl, vb, tv, { fill: C('--accent-fill') || C('--marker') });
    const v = K.el('verdict', K.V.center || '', { left: vb.x + 'px', top: vb.y + 'px', width: vw + 'px', height: vh + 'px', fontSize: vh * .34 + 'px' });
    tl.fromTo(v, { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: .4, ease: 'back.out(2)' }, tv + .2);
""",
    dur=lambda d: round(1.2 + len(d["clues"]) * 0.82 + 0.4 + 0.6 + 2.3, 2),
    examples={"bot-off-track": {"title": "为什么你的 Bot 总跑偏？", "center": "顺序错了",
                                "clues": [{"text": "一上来就设定时任务"}, {"text": "没先跑通一次"}, {"text": "技能没教会"}, {"text": "记忆没打开"}]}},
)

# ---------------------------------------------------------------- 8 多方案对比
L["option-wall"] = dict(
    label="多方案对比", ref="L10 工程方案比较墙",
    vars=V(("title", "标题", "AI 写作工具怎么选？"),
           ("options", "方案 JSON：[{name, tag?, points:[..]}]，2–4 个", [
               {"name": "Claude", "tag": "长文", "points": ["逻辑稳", "文风自然", "上下文长"]},
               {"name": "ChatGPT", "tag": "全能", "points": ["插件多", "联网快", "出图方便"]},
               {"name": "Kimi", "tag": "中文", "points": ["读长文档", "免费额度多", "中文语感好"]}]),
           ("winner", "推荐的方案序号（0 = 不推荐）", "1"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .ow-n { font-weight: 900; text-align: center; white-space: nowrap; }
  .ow-tag { position: absolute; font-weight: 800; color: var(--on-accent, var(--ink)); background: var(--accent-fill, var(--marker)); border-radius: 8px; padding: .1em .5em; white-space: nowrap; }
  .ow-p { display: flex; align-items: center; gap: .4em; font-weight: 600; white-space: nowrap; }
  .ow-stamp { position: absolute; font-weight: 900; color: var(--pen-red); border: 5px solid var(--pen-red); border-radius: 12px; padding: .05em .4em; white-space: nowrap; }""",
    js="""
    const ops = K.parse(K.V.options), n = ops.length, win = parseInt(K.V.winner || '0', 10);
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const top = T.bottom + 70 * S, bottom = H * .92, gap = 36 * S;
    const boxes = [];
    if (!portrait) { const bw = (W * .9 - gap * (n - 1)) / n; ops.forEach((_, i) => boxes.push({ x: W * .05 + i * (bw + gap), y: top, w: bw, h: bottom - top })); }
    else { const bh = (bottom - top - gap * (n - 1)) / n; ops.forEach((_, i) => boxes.push({ x: W * .06, y: top + i * (bh + gap), w: W * .88, h: bh })); }
    let t = 1.3;
    ops.forEach((o, i) => {
      const b = boxes[i]; K.card(tl, b, t);
      const nfs = Math.min((portrait ? 58 : 54) * S, b.w * .16);
      const nm = K.el('ow-n', o.name || '', { left: portrait ? b.x + 30 * S + 'px' : b.x + 'px', width: portrait ? b.w * .34 + 'px' : b.w + 'px',
        top: portrait ? b.y + b.h / 2 - nfs * .7 + 'px' : b.y + 40 * S + 'px', fontSize: nfs + 'px', textAlign: portrait ? 'left' : 'center' });
      tl.fromTo(nm, { opacity: 0, y: -10 * S }, { opacity: 1, y: 0, duration: .3 }, t + .2);
      if (o.tag) { const tg = K.el('ow-tag', o.tag, { fontSize: nfs * .5 + 'px', left: portrait ? b.x + 30 * S + 'px' : b.x + b.w / 2 + 'px', top: portrait ? b.y + b.h / 2 + nfs * .6 + 'px' : b.y + 40 * S + nfs * 1.45 + 'px', transform: portrait ? 'none' : 'translateX(-50%)' });
        tl.fromTo(tg, { opacity: 0, scale: .5 }, { opacity: 1, scale: 1, duration: .25, ease: 'back.out(2)' }, t + .35); }
      const pfs = Math.min((portrait ? 40 : 38) * S, b.w * .1), pts = o.points || [];
      pts.forEach((p, k) => {
        const px = portrait ? b.x + b.w * .4 : b.x + b.w * .14, py = portrait ? b.y + b.h / 2 + (k - (pts.length - 1) / 2) * pfs * 1.5 - pfs * .6 : b.y + 40 * S + nfs * 3.1 + k * pfs * 1.8;
        const ck = K.drawable(K.path(K.check(px + pfs * .4, py + pfs * .6, pfs * .4), C('--pen-blue'), K.SW * .7));
        const e = K.el('ow-p', p, { left: px + pfs * 1.1 + 'px', top: py + 'px', fontSize: pfs + 'px' });
        tl.to(ck, { strokeDashoffset: 0, duration: .25 }, t + .5 + k * .3);
        tl.fromTo(e, { opacity: 0, x: 10 * S }, { opacity: 1, x: 0, duration: .25 }, t + .55 + k * .3);
      });
      t += .6 + pts.length * .3 + .2;
    });
    if (win >= 1 && win <= n) {
      const b = boxes[win - 1];
      const el = K.drawable(K.path(K.roughEllipse(b.x + b.w / 2, b.y + b.h / 2, b.w * .56, b.h * .56, 10 * S), C('--pen-red'), K.SW * 1.1));
      tl.to(el, { strokeDashoffset: 0, duration: .6 }, t + .1);
      const sp = K.el('ow-stamp', '推荐', { fontSize: (portrait ? 50 : 46) * S + 'px', left: b.x + b.w - (portrait ? 190 : 150) * S + 'px', top: b.y - 30 * S + 'px', transform: 'rotate(-12deg)' });
      tl.fromTo(sp, { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: .3, ease: 'power3.in' }, t + .6);
    }
""",
    dur=lambda d: round(1.3 + sum(0.8 + len(o.get("points", [])) * 0.3 for o in d["options"]) + (1.0 if int(d.get("winner", 0) or 0) else 0) + 2.2, 2),
    examples={"writing-tools": {"title": "AI 写作工具怎么选？", "options": [
        {"name": "Claude", "tag": "长文", "points": ["逻辑稳", "文风自然", "上下文长"]},
        {"name": "ChatGPT", "tag": "全能", "points": ["插件多", "联网快", "出图方便"]},
        {"name": "Kimi", "tag": "中文", "points": ["读长文档", "免费额度多", "中文语感好"]}], "winner": "1"}},
)

# ---------------------------------------------------------------- 9 任务清单（RPG）
L["quest-list"] = dict(
    label="任务清单", ref="X24 RPG 任务 / L49 16-bit 像素 RPG",
    vars=V(("title", "标题", "新手村任务：学会用 AI"),
           ("level", "等级徽章文字", "Lv.1"),
           ("quests", "任务 JSON：[{text, xp?}]，3–6 条", [{"text": "注册一个 AI 账号", "xp": 50}, {"text": "问出第一个好问题", "xp": 100},
                                                         {"text": "让 AI 帮你写一封邮件", "xp": 150}, {"text": "搭一个自动化工作流", "xp": 300}]),
           ("done", "完成了几条（从上往下打勾）", "3"),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .q-t { font-weight: 700; white-space: nowrap; }
  .q-xp { font-weight: 900; color: var(--pen-red); white-space: nowrap; }
  .q-lv { display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--on-accent, var(--ink)); background: var(--accent-fill, var(--marker)); border-radius: 12px; }
  .xpbar { position: absolute; border: 4px solid var(--ink); border-radius: 999px; overflow: hidden; }
  .xpbar i { display: block; height: 100%; width: 0; background: var(--accent-fill, var(--marker)); }
  .xp-lbl { font-weight: 800; white-space: nowrap; color: var(--ink-soft); }""",
    js="""
    const qs = K.parse(K.V.quests), n = qs.length, done = Math.min(n, parseInt(K.V.done || '0', 10));
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const rh0 = (portrait ? 150 : 110) * S, avail = H * (portrait ? .8 : .78) - T.bottom - 60 * S;
    const rhF = Math.min(rh0, (avail - 60 * S) / n), ph = rhF * n + 70 * S;
    const top = T.bottom + 60 * S + (portrait ? (avail - ph) * .5 : 0), bottom = top + ph;
    const pw = W * (portrait ? .88 : .66), x = (W - pw) / 2, pb = { x, y: top, w: pw, h: bottom - top };
    K.card(tl, pb, 1.0);
    const lv = K.el('q-lv', K.V.level || 'Lv.1', { left: x + pw - 170 * S + 'px', top: top - 34 * S + 'px', width: 150 * S + 'px', height: 68 * S + 'px', fontSize: 38 * S + 'px' });
    tl.fromTo(lv, { opacity: 0, scale: .4 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2.5)' }, 1.2);
    const rh = rhF, fs = Math.min(rh * .36, (portrait ? 46 : 42) * S), y0 = top + (pb.h - rh * n) / 2;
    let total = qs.reduce((a, q) => a + (q.xp || 0), 0) || 1, got = 0;
    const bar = K.el('xpbar', null, { left: x + 'px', top: bottom + 50 * S + 'px', width: pw + 'px', height: 34 * S + 'px' }); const fill = document.createElement('i'); bar.appendChild(fill);
    const xl = K.el('xp-lbl', 'EXP 0 / ' + total, { left: x + 'px', top: bottom + 96 * S + 'px', fontSize: 30 * S + 'px' });
    tl.fromTo([bar, xl], { opacity: 0 }, { opacity: 1, duration: .3 }, 1.3);
    const xps = [];
    qs.forEach((q, i) => {
      const y = y0 + i * rh, t = 1.4 + i * .5, cs = fs * 1.15, bx = x + 50 * S;
      const box = K.drawable(K.path(K.shape(bx, y + rh / 2 - cs / 2, cs, cs, 3 * S), C('--ink'), K.SW * .6));
      const tx = K.el('q-t', q.text || '', { left: bx + cs + 30 * S + 'px', top: y + rh / 2 - fs * .7 + 'px', fontSize: fs + 'px' });
      const xp = q.xp ? K.el('q-xp', '+' + q.xp + ' XP', { left: x + pw - 230 * S + 'px', width: 190 * S + 'px', textAlign: 'right', top: y + rh / 2 - fs * .6 + 'px', fontSize: fs * .8 + 'px' }) : null;
      xps.push(xp); tl.to(box, { strokeDashoffset: 0, duration: .25 }, t);
      tl.fromTo([tx, xp].filter(Boolean), { opacity: 0, x: -14 * S }, { opacity: k => k === 1 ? .35 : 1, x: 0, duration: .3 }, t + .1);
    });
    let t = 1.4 + n * .5 + .2;
    for (let i = 0; i < done; i++) {
      const q = qs[i], y = y0 + i * rh, cs = fs * 1.15, bx = x + 50 * S;
      const ck = K.drawable(K.path(K.check(bx + cs / 2, y + rh / 2, cs * .55), C('--pen-red'), K.SW * 1.1));
      tl.to(ck, { strokeDashoffset: 0, duration: .25 }, t);
      if (xps[i]) { tl.to(xps[i], { opacity: 1, duration: .1 }, t + .05); tl.fromTo(xps[i], { scale: 1 }, { scale: 1.25, duration: .15, yoyo: true, repeat: 1, transformOrigin: '100% 50%' }, t + .05); }
      got += q.xp || 0; const g = got;
      tl.to(fill, { width: (g / total * 100) + '%', duration: .35, ease: 'power2.out' }, t + .1);
      tl.call(() => { xl.textContent = `EXP ${g} / ${total}`; }, null, t + .1);
      t += .5;
    }
""",
    dur=lambda d: round(1.4 + len(d["quests"]) * 0.5 + 0.2 + min(len(d["quests"]), int(d.get("done", 0) or 0)) * 0.5 + 2.2, 2),
    examples={"ai-newbie": {"title": "新手村任务：学会用 AI", "level": "Lv.1", "done": "3", "quests": [
        {"text": "注册一个 AI 账号", "xp": 50}, {"text": "问出第一个好问题", "xp": 100},
        {"text": "让 AI 帮你写一封邮件", "xp": 150}, {"text": "搭一个自动化工作流", "xp": 300}]}},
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
