#!/usr/bin/env python3
"""第十九批版式（12-04 晚）：像素游戏 / 仪器实证 / 印刷版画 8 个。
12-04：这几类风格靠动作和制作过程成立，是版式。原风格包已下架，按各自过程原创实现。
方向参考：Lemo-Opuscar / mg-styles-15 / OneDraft 旧风格的名字和一句话简介；代码全部 OneDraft 自写。
运行：python3 motion/tools/_gen_batch19.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")
MONO = "'SF Mono', Menlo, 'PingFang SC', monospace"
SERIF = "'Songti SC', 'Noto Serif CJK SC', serif"


def _l(d, k):
    v = d.get(k)
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: return []
    return v if isinstance(v, list) else []


WRITE_JS = """
    const write = (el, text, t, cps) => { const ch = [...text], o = { n: 0 }; el.textContent = ''; tl.to(o, { n: ch.length, duration: Math.max(.2, ch.length / (cps || 14)), ease: 'none', onUpdate: () => el.textContent = ch.slice(0, Math.round(o.n)).join('') }, t); return t + Math.max(.2, ch.length / (cps || 14)); };"""
BGPATH = "const BGP = (c) => K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, c);"

# ---------------------------------------------------------------- 1 像素 RPG 对话 + 升级
L["pixel-rpg"] = dict(
    label="像素 RPG 升级", ref="像素游戏：RPG 对话框一句句打字，属性条涨上去，最后 LEVEL UP",
    vars=V(("speaker", "说话的角色", "村长"),
           ("lines", "对话 JSON：[\"…\"] 1–3 句", ["勇者啊，你终于学会了写提示词。", "现在，去打败拖延魔王吧！"]),
           ("stats", "属性条 JSON：[{label, from: 0–1, to: 0–1}] 1–4 条", [{"label": "效率", "from": .3, "to": .9}, {"label": "产量", "from": .2, "to": .8}, {"label": "熬夜", "from": .9, "to": .2}]),
           ("levelup", "升级字", "LEVEL UP!"),
           BG),
    css="""  .pr-box { position: absolute; background: #101030; border: 6px solid #fff; box-shadow: 0 0 0 6px #101030; color: #fff; font-family: """ + MONO + """; font-weight: 700; line-height: 1.5; padding: .5em .8em; }
  .pr-nm { position: absolute; background: #E5372B; color: #fff; font-family: """ + MONO + """; font-weight: 900; padding: .1em .6em; border: 4px solid #fff; }
  .pr-l { position: absolute; color: #fff; font-family: """ + MONO + """; font-weight: 900; white-space: nowrap; }
  .pr-up { position: absolute; left: 0; width: 100%; text-align: center; color: #FFE14D; font-family: """ + MONO + """; font-weight: 900; text-shadow: 6px 6px 0 #E5372B; letter-spacing: .1em; }""",
    js=WRITE_JS + BGPATH + """
    const ls = (K.parse(K.V.lines) || []).slice(0, 3), st = (K.parse(K.V.stats) || []).slice(0, 4), px = 10 * S;
    BGP('#2A2A6A');
    for (let k = 0; k < 40; k++) K.path(K.shape(W * K.rnd(), H * .5 * K.rnd(), px * .6, px * .6, 0), null, 0, '#fff').setAttribute('opacity', .5);
    // 地面像素块
    for (let x = 0; x < W; x += px * 4) K.path(K.shape(x, H * .5, px * 4, px * 4, 0), '#1A1A40', 2 * S, (x / (px * 4)) % 2 ? '#3E8E3E' : '#4FA84F');
    // 属性条
    const fs = (portrait ? 34 : 30) * S, sx = W * .08, sy = H * (portrait ? .1 : .1), bw = W * (portrait ? .55 : .35), bh = fs * .9;
    st.forEach((s, i) => { const y = sy + i * fs * 1.8; const l = K.el('pr-l', s.label || '', { left: sx + 'px', top: y + 'px', fontSize: fs + 'px' });
      K.path(K.shape(sx + fs * 3.5, y, bw, bh, 0), '#fff', 4 * S, '#101030');
      const fill = K.path(K.shape(sx + fs * 3.5 + 4 * S, y + 4 * S, (bw - 8 * S), bh - 8 * S, 0), null, 0, (s.to || 0) < (s.from || 0) ? '#E5372B' : '#4FE04F');
      tl.fromTo(fill, { scaleX: +s.from || 0, svgOrigin: `${sx + fs * 3.5} ${y}` }, { scaleX: +s.to || 0, duration: 1.0, ease: 'steps(10)' }, 3.0 + i * .2); });
    // 对话框
    const dw = W * .9, dh = H * (portrait ? .2 : .26), dx = W * .05, dy = H * (portrait ? .74 : .68), tfs = (portrait ? 40 : 36) * S;
    const box = K.el('pr-box', '', { left: dx + 'px', top: dy + 'px', width: dw + 'px', height: dh + 'px', fontSize: tfs + 'px' });
    const nm = K.el('pr-nm', K.V.speaker || '', { fontSize: tfs * .9 + 'px' }); nm.style.left = dx + 20 * S + 'px'; nm.style.top = dy - nm.offsetHeight + 6 * S + 'px';
    tl.fromTo([box, nm], { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .25, ease: 'steps(4)' }, .3);
    let t = .6; ls.forEach((l, i) => { t = write(box, l, t, 16) + .7; });
    const up = K.el('pr-up', K.V.levelup || 'LEVEL UP!', { top: H * .32 + 'px', fontSize: (portrait ? 110 : 120) * S + 'px' });
    tl.set(up, { opacity: 0 }, 0); tl.set(up, { opacity: 1 }, 3.0 + st.length * .2 + 1.0); tl.fromTo(up, { y: 40 * S }, { y: 0, duration: .4, ease: 'steps(5)' }, 3.0 + st.length * .2 + 1.0);
    tl.to(up, { opacity: 0, duration: .08, repeat: 5, yoyo: true }, 3.0 + st.length * .2 + 1.5);
""",
    dur=lambda d: round(max(.6 + sum(len(x) / 16 + .7 for x in _l(d, "lines")[:3]), 3.0 + len(_l(d, "stats")[:4]) * .2 + 1.0) + 2.0, 2),
    examples={"hero": {"speaker": "村长", "lines": ["勇者啊，你终于学会了写提示词。", "现在，去打败拖延魔王吧！"], "stats": [{"label": "效率", "from": .3, "to": .9}, {"label": "产量", "from": .2, "to": .8}, {"label": "熬夜", "from": .9, "to": .2}], "levelup": "LEVEL UP!"}},
)

# ---------------------------------------------------------------- 2 显微镜推进
L["microscope-zoom"] = dict(
    label="显微镜下", ref="显微镜下：圆形目镜视野，先模糊后对焦，一级级放大，最后数出关键数字",
    vars=V(("levels", "放大的层级 JSON：[{label, mag}] 2–4 级", [{"label": "一条视频", "mag": "×1"}, {"label": "前 3 秒", "mag": "×10"}, {"label": "第一句话", "mag": "×100"}]),
           ("finding", "最后的发现", "决定 70% 的人走不走"),
           BG),
    css="""  .mz-l { position: absolute; font-weight: 900; color: #E8FFF6; white-space: nowrap; font-family: """ + MONO + """; text-shadow: 0 0 6px rgba(0,0,0,.7); }
  .mz-f { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #fff; }""",
    js=BGPATH + """
    const lv = (K.parse(K.V.levels) || []).slice(0, 4), n = lv.length;
    BGP('#0A0A0A');
    const cx = W / 2, cy = H * (portrait ? .46 : .42), R = Math.min(W, H) * (portrait ? .42 : .33);
    const defs = SV('defs'), cp = SV('clipPath'); cp.setAttribute('id', 'mzc'); const c = SV('circle'); c.setAttribute('cx', cx); c.setAttribute('cy', cy); c.setAttribute('r', R); cp.appendChild(c); defs.appendChild(cp); document.getElementById('ink').appendChild(defs);
    const view = SV('g'); view.setAttribute('clip-path', 'url(#mzc)'); document.getElementById('ink').appendChild(view);
    const pal = [['#F4D6E4', '#C25A8C'], ['#DDE8F6', '#3E6FB5'], ['#E4F2DA', '#4C9A4C'], ['#FBEBD0', '#C9822E']];
    const layers = lv.map((l, i) => { const g = SV('g'); view.appendChild(g); const [bg, fg] = pal[i % 4];
      K.path(K.shape(cx - R, cy - R, 2 * R, 2 * R, 0), null, 0, bg, g);
      for (let k = 0; k < 26; k++) { const x = cx + (K.rnd() - .5) * 2 * R, y = cy + (K.rnd() - .5) * 2 * R, r = R * (.06 + .08 * K.rnd()); K.path(K.roughEllipse(x, y, r, r * (.7 + .4 * K.rnd()), r * .2), fg, 2 * S, fg, g).setAttribute('fill-opacity', .35); K.path(K.roughEllipse(x, y, r * .3, r * .3, 0), null, 0, fg, g); }
      g.setAttribute('opacity', 0); return g; });
    const rim = K.path(K.roughEllipse(cx, cy, R, R, 0), '#2A2A2A', 22 * S); rim.setAttribute('fill', 'none');
    const fs = (portrait ? 40 : 36) * S;
    let t = .3;
    layers.forEach((g, i) => {
      tl.set(g, { opacity: 1 }, t); if (i) tl.set(layers[i - 1], { opacity: 0 }, t + .5);
      tl.fromTo(g, { scale: .3, svgOrigin: `${cx} ${cy}`, filter: 'blur(14px)' }, { scale: 1, filter: 'blur(14px)', duration: .5, ease: 'power2.out' }, t);
      tl.to(g, { filter: 'blur(0px)', duration: .6, ease: 'power2.out' }, t + .6);
      const l = K.el('mz-l', `${lv[i].mag || ''}  ${lv[i].label || ''}`, { fontSize: fs + 'px' }); l.style.left = cx - l.offsetWidth / 2 + 'px'; l.style.top = cy + R + 30 * S + 'px';
      tl.fromTo(l, { opacity: 0 }, { opacity: 1, duration: .2 }, t + .7); if (i < n - 1) tl.to(l, { opacity: 0, duration: .2 }, t + 1.6);
      t += 1.8;
    });
    // 最后：圈出一个细胞 + 发现
    const tx = cx + R * .15, ty = cy - R * .1, ring = K.drawable(K.path(K.roughEllipse(tx, ty, R * .22, R * .22, 3 * S), '#FFE14D', 6 * S)); ring.setAttribute('fill', 'none'); tl.to(ring, { strokeDashoffset: 0, duration: .5 }, t);
    if (K.V.finding) { const f = K.el('mz-f', K.V.finding, { top: cy + R + 100 * S + 'px', fontSize: (portrait ? 52 : 46) * S + 'px', color: '#FFE14D' }); if (!portrait) f.style.top = cy + R + 80 * S + 'px'; tl.fromTo(f, { opacity: 0 }, { opacity: 1, duration: .4 }, t + .4); }
""",
    dur=lambda d: round(.3 + len(_l(d, "levels")[:4]) * 1.8 + 2.4, 2),
    examples={"hook": {"levels": [{"label": "一条视频", "mag": "×1"}, {"label": "前 3 秒", "mag": "×10"}, {"label": "第一句话", "mag": "×100"}], "finding": "决定 70% 的人走不走"}},
)

# ---------------------------------------------------------------- 3 示波器波形
L["scope-wave"] = dict(
    label="示波器波形", ref="示波器：墨绿屏幕、刻度网格，荧光线从一种波形变成另一种",
    vars=V(("title", "左上角读数标题（可空）", "我的状态 · CH1"),
           ("states", "波形 JSON：[{label, type: flat|noise|sine|spike|square}] 2–4 段", [{"label": "刚开始：一片平", "type": "flat"}, {"label": "乱试一通", "type": "noise"}, {"label": "找到节奏", "type": "sine"}, {"label": "爆款来了", "type": "spike"}]),
           BG),
    css="""  .sw-l { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #7CFF9E; font-family: """ + MONO + """; text-shadow: 0 0 8px #2EE06A; }
  .sw-h { position: absolute; font-weight: 700; color: #4FD16E; font-family: """ + MONO + """; white-space: nowrap; }""",
    js=BGPATH + """
    const st = (K.parse(K.V.states) || []).slice(0, 4);
    BGP('#0B1510');
    const sx = W * .06, sy = H * (portrait ? .18 : .12), sw = W * .88, sh = H * (portrait ? .5 : .62), my = sy + sh / 2;
    K.path(K.shape(sx, sy, sw, sh, 12 * S), '#1E3A28', 6 * S, '#0F1F16');
    for (let k = 1; k < 10; k++) { const x = sx + sw * k / 10; K.path(`M ${x} ${sy} L ${x} ${sy + sh}`, '#1F4A2E', 1.5 * S); }
    for (let k = 1; k < 8; k++) { const y = sy + sh * k / 8; K.path(`M ${sx} ${y} L ${sx + sw} ${y}`, '#1F4A2E', 1.5 * S); }
    const f = { flat: () => 0, noise: (x, p) => (Math.sin(x * 57 + p * 9) * .5 + Math.sin(x * 131 + p * 13) * .3 + Math.sin(x * 23 + p * 5) * .2) * .7, sine: (x, p) => Math.sin(x * Math.PI * 6 + p) * .7,
      spike: (x, p) => { const u = ((x * 3 + p * .15) % 1); return u > .45 && u < .55 ? (1 - Math.abs(u - .5) * 20) * .95 : Math.sin(x * 40 + p) * .05; }, square: (x, p) => Math.sign(Math.sin(x * Math.PI * 6 + p)) * .55 };
    const wave = K.path('', '#7CFF9E', 4 * S); wave.setAttribute('fill', 'none'); wave.style.filter = `drop-shadow(0 0 ${6 * S}px #2EE06A)`;
    const o = { a: 0, b: 0, mix: 0, p: 0 };
    const draw = () => { const fa = f[(st[o.a] || {}).type] || f.flat, fb = f[(st[o.b] || {}).type] || f.flat; let d = ''; for (let i = 0; i <= 200; i++) { const x = i / 200, y = fa(x, o.p) * (1 - o.mix) + fb(x, o.p) * o.mix; d += (i ? ' L ' : 'M ') + (sx + sw * x) + ' ' + (my - y * sh * .42); } wave.setAttribute('d', d); };
    draw(); tl.to(o, { p: 40, duration: 2 + st.length * 2, ease: 'none', onUpdate: draw }, 0);
    const lab = K.el('sw-l', '', { top: sy + sh + 40 * S + 'px', fontSize: (portrait ? 50 : 46) * S + 'px' });
    if (K.V.title) K.el('sw-h', K.V.title, { left: sx + 20 * S + 'px', top: sy + 16 * S + 'px', fontSize: 26 * S + 'px' });
    st.forEach((s, i) => { const t = .4 + i * 2;
      if (i) { tl.call(() => { o.a = i - 1; o.b = i; o.mix = 0; }, null, t - .01); tl.to(o, { mix: 1, duration: .6, ease: 'power2.inOut', onUpdate: draw }, t); } else tl.call(() => { o.a = 0; o.b = 0; o.mix = 0; }, null, t);
      tl.call(() => { lab.textContent = s.label || ''; }, null, t + .2); tl.fromTo(lab, { opacity: 0 }, { opacity: 1, duration: .2 }, t + .2); });
    tl.call(() => { lab.textContent = ''; }, null, .01);
""",
    dur=lambda d: round(.4 + len(_l(d, "states")[:4]) * 2 + .8, 2),
    examples={"state": {"title": "我的状态 · CH1", "states": [{"label": "刚开始：一片平", "type": "flat"}, {"label": "乱试一通", "type": "noise"}, {"label": "找到节奏", "type": "sine"}, {"label": "爆款来了", "type": "spike"}]}},
)

# ---------------------------------------------------------------- 4 复古案卷
L["case-file"] = dict(
    label="复古案卷", ref="复古案卷：牛皮纸档案袋打开，照片别上回形针，字段一行行打字，最后盖结案章",
    vars=V(("subject", "档案对象", "拖延症"),
           ("photo", "照片位置放的 emoji / 字", "🛋"),
           ("fields", "字段 JSON：[{k, v}] 2–5 条", [{"k": "作案时间", "v": "每天晚上 9 点后"}, {"k": "作案手法", "v": "「先刷一会儿手机」"}, {"k": "受害者", "v": "三个没剪完的视频"}]),
           ("verdict", "结案章", "已结案"),
           BG),
    css="""  .cf-p { position: absolute; display: flex; align-items: center; justify-content: center; background: #ECE6D6; border: 10px solid #fff; box-shadow: .1em .15em .3em rgba(0,0,0,.3); line-height: 1; }
  .cf-k { position: absolute; font-family: """ + MONO + """; font-weight: 700; color: #6B5A3A; white-space: nowrap; }
  .cf-v { position: absolute; font-family: """ + MONO + """; font-weight: 700; color: #1E1A14; white-space: nowrap; }
  .cf-t { position: absolute; font-family: """ + SERIF + """; font-weight: 900; color: #1E1A14; white-space: nowrap; letter-spacing: .1em; }
  .cf-s { position: absolute; font-family: """ + SERIF + """; font-weight: 900; color: #B3261E; border: .12em solid #B3261E; padding: .05em .4em; white-space: nowrap; letter-spacing: .2em; }""",
    js=WRITE_JS + BGPATH + """
    const fd = (K.parse(K.V.fields) || []).slice(0, 5);
    BGP('#3A2E22');
    const fw = W * (portrait ? .9 : .7), fh = H * (portrait ? .7 : .82), fx = (W - fw) / 2, fy = (H - fh) / 2;
    const back = K.path(K.shape(fx, fy, fw, fh, 8 * S), '#8A6A3A', 3 * S, '#C9A66B');
    const tab = K.path(K.shape(fx + fw * .06, fy - 40 * S, fw * .3, 50 * S, 8 * S), '#8A6A3A', 3 * S, '#C9A66B');
    const sheet = K.path(K.shape(fx + 24 * S, fy + 24 * S, fw - 48 * S, fh - 48 * S, 0), '#B8A88A', 2 * S, '#F4EEDD');
    tl.fromTo([back, tab], { opacity: 0, y: 40 * S }, { opacity: 1, y: 0, duration: .4 }, .1); tl.fromTo(sheet, { y: fh }, { y: 0, duration: .6, ease: 'power3.out' }, .4);
    const conf = K.el('cf-s', 'CONFIDENTIAL', { fontSize: 34 * S + 'px', transform: 'rotate(-8deg)' }); conf.style.left = fx + fw - conf.offsetWidth - 50 * S + 'px'; conf.style.top = fy + 50 * S + 'px';
    tl.fromTo(conf, { opacity: 0, scale: 2 }, { opacity: .85, scale: 1, duration: .2, ease: 'power4.in' }, 1.0);
    const fs = (portrait ? 38 : 34) * S, t0 = K.el('cf-t', '档案：' + (K.V.subject || ''), { left: fx + 60 * S + 'px', top: fy + 60 * S + 'px', fontSize: fs * 1.5 + 'px' });
    let t = write(t0, '档案：' + (K.V.subject || ''), 1.1, 10);
    const pw = Math.min(fw * .3, fh * .32), px = portrait ? fx + fw - pw - 60 * S : fx + fw - pw - 70 * S, py = fy + 150 * S;
    const ph = K.el('cf-p', K.V.photo || '?', { left: px + 'px', top: py + 'px', width: pw + 'px', height: pw * 1.15 + 'px', fontSize: pw * .55 + 'px', transform: 'rotate(4deg)' });
    tl.fromTo(ph, { opacity: 0, y: -40 * S, rotation: 15 }, { opacity: 1, y: 0, rotation: 4, duration: .35, ease: 'back.out(2)' }, t);
    const clip = K.path(`M ${px + pw * .2} ${py - 30 * S} L ${px + pw * .2} ${py + 50 * S} Q ${px + pw * .2} ${py + 70 * S} ${px + pw * .28} ${py + 70 * S} Q ${px + pw * .36} ${py + 70 * S} ${px + pw * .36} ${py + 50 * S} L ${px + pw * .36} ${py - 10 * S}`, '#8A8F96', 5 * S); clip.setAttribute('fill', 'none'); tl.fromTo(clip, { opacity: 0 }, { opacity: 1, duration: .1 }, t + .3);
    t += .5;
    const lx = fx + 60 * S, ly = fy + 170 * S + (portrait ? pw * 1.2 : 0), vw = portrait ? fw - 120 * S : fw - pw - 190 * S;
    fd.forEach((f, i) => { const y = ly + i * fs * 2.4; const k = K.el('cf-k', (f.k || '') + '：', { left: lx + 'px', top: y + 'px', fontSize: fs * .8 + 'px' }); tl.fromTo(k, { opacity: 0 }, { opacity: 1, duration: .1 }, t);
      K.path(`M ${lx} ${y + fs * 2} L ${lx + vw} ${y + fs * 2}`, '#B8A88A', 1.5 * S);
      const v = K.el('cf-v', '', { left: lx + 'px', top: y + fs * .9 + 'px', fontSize: fs + 'px' }); t = write(v, f.v || '', t + .1, 16) + .15; });
    const vd = K.el('cf-s', K.V.verdict || '已结案', { fontSize: (portrait ? 80 : 76) * S + 'px', transform: 'rotate(-12deg)' }); vd.style.left = fx + fw / 2 - vd.offsetWidth / 2 + 'px'; vd.style.top = fy + fh * .7 - vd.offsetHeight / 2 + 'px';
    tl.fromTo(vd, { opacity: 0, scale: 2.5 }, { opacity: .9, scale: 1, duration: .22, ease: 'power4.in' }, t + .3);
""",
    dur=lambda d: round(1.1 + len("档案：" + (d.get("subject") or "")) / 10 + .5 + sum(.25 + len(f.get("v") or "") / 16 for f in _l(d, "fields")[:5]) + .6 + 1.8, 2),
    examples={"procras": {"subject": "拖延症", "photo": "🛋", "fields": [{"k": "作案时间", "v": "每天晚上 9 点后"}, {"k": "作案手法", "v": "「先刷一会儿手机」"}, {"k": "受害者", "v": "三个没剪完的视频"}], "verdict": "已结案"}},
)

# ---------------------------------------------------------------- 5 波普版画墙
L["pop-wall"] = dict(
    label="波普版画墙", ref="波普艺术：同一个东西印成一面墙，每格换一套撞色，最后有一格不一样",
    vars=V(("item", "被复制的东西（emoji 或 1–2 个字）", "🍌"),
           ("odd", "不一样的那一格（emoji 或字）", "⭐"),
           ("caption", "大字说明", "做得一样，就会被划走"),
           BG),
    css="""  .pw-c { position: absolute; display: flex; align-items: center; justify-content: center; line-height: 1; font-weight: 900; }
  .pw-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #111; background: #FFE14D; padding: .15em 0; border-top: 6px solid #111; border-bottom: 6px solid #111; }""",
    js=BGPATH + """
    BGP('#111');
    const cols = portrait ? 3 : 5, rows = portrait ? 4 : 3, g = 10 * S, cw = (W - g * (cols + 1)) / cols, ch = (H * (portrait ? .78 : .76) - g * (rows + 1)) / rows;
    const sets = [['#FF3E8E', '#FFE14D'], ['#3EC6FF', '#FF6A3D'], ['#FFE14D', '#3E5BFF'], ['#7CFF6B', '#FF3E8E'], ['#FF6A3D', '#3EC6FF'], ['#B07CFF', '#FFE14D']];
    const n = cols * rows, odd = Math.floor(n * .62), cells = [];
    for (let i = 0; i < n; i++) { const x = g + (i % cols) * (cw + g), y = g + Math.floor(i / cols) * (ch + g), [bg, fg] = sets[i % sets.length];
      const c = K.el('pw-c', K.V.item || '★', { left: x + 'px', top: y + 'px', width: cw + 'px', height: ch + 'px', background: bg, fontSize: Math.min(cw, ch) * .6 + 'px', color: fg, filter: `drop-shadow(${6 * S}px ${6 * S}px 0 ${fg})` });
      cells.push(c); tl.fromTo(c, { opacity: 0, scale: .8 }, { opacity: 1, scale: 1, duration: .12 }, .2 + i * .06); }
    const te = .2 + n * .06 + .3;
    tl.to(cells.filter((_, i) => i !== odd), { filter: 'grayscale(1) brightness(.5)', duration: .4 }, te);
    tl.call(() => { cells[odd].textContent = K.V.odd || '★'; }, null, te); tl.call(() => { cells[odd].textContent = K.V.item || '★'; }, null, .01);
    tl.fromTo(cells[odd], { scale: 1 }, { scale: 1.15, duration: .2, yoyo: true, repeat: 3 }, te);
    if (K.V.caption) { const c = K.el('pw-t', K.V.caption, { top: H * (portrait ? .82 : .8) + 'px', fontSize: (portrait ? 60 : 60) * S + 'px' }); tl.fromTo(c, { opacity: 0, x: -W }, { opacity: 1, x: 0, duration: .35, ease: 'power3.out' }, te + .4); }
""",
    dur=lambda d: 5.2,
    examples={"same": {"item": "🍌", "odd": "⭐", "caption": "做得一样，就会被划走"}},
)

# ---------------------------------------------------------------- 6 Riso 三版套印
L["riso-layers"] = dict(
    label="三版套印", ref="Risograph 印刷：粉、蓝、黄三版油墨一层层叠上去，错位再对齐，套出完整画面",
    vars=V(("layers", "三版分别代表 JSON：[\"…\"] 3 个", ["想法", "文案", "画面"]),
           ("result", "套印出来的大字", "一条好视频"),
           BG),
    css="""  .rl-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; line-height: 1; mix-blend-mode: multiply; }
  .rl-l { position: absolute; font-weight: 900; white-space: nowrap; mix-blend-mode: multiply; }""",
    js=BGPATH + """
    const ls = (K.parse(K.V.layers) || []).slice(0, 3); BGP('#F6F1E7');
    const inks = ['#FF48B0', '#0078BF', '#FFE800'], cx = W / 2, cy = H * .42, R = Math.min(W, H) * .22;
    const res = K.V.result || '', fs = Math.min(W * .86 / Math.max(3, [...res].length), (portrait ? 140 : 150) * S);
    const fl = (portrait ? 46 : 42) * S;
    inks.forEach((c, i) => {
      const g = SV('g'); document.getElementById('ink').appendChild(g); g.style.mixBlendMode = 'multiply';
      if (i === 0) K.path(K.roughEllipse(cx, cy, R, R, 0), null, 0, c, g);
      if (i === 1) { for (let k = 0; k < 5; k++) K.path(`M ${cx - R * 1.3} ${cy - R * .6 + k * R * .3} Q ${cx} ${cy - R * .9 + k * R * .3} ${cx + R * 1.3} ${cy - R * .6 + k * R * .3}`, c, 14 * S, null, g).setAttribute('fill', 'none'); }
      if (i === 2) K.path(`M ${cx - R * .9} ${cy + R * .9} L ${cx} ${cy - R * 1.1} L ${cx + R * .9} ${cy + R * .9} Z`, null, 0, c, g);
      const t = .4 + i * 1.0, off = [[-40, 30], [35, -25], [20, 40]][i];
      tl.fromTo(g, { opacity: 0, x: off[0] * S * 3, y: off[1] * S * 3 }, { opacity: .92, x: off[0] * S * .3, y: off[1] * S * .3, duration: .5, ease: 'power3.out' }, t);
      tl.to(g, { x: 0, y: 0, duration: .4, ease: 'power2.inOut' }, 3.6);
      const lb = K.el('rl-l', `${['第一版', '第二版', '第三版'][i]}：${ls[i] || ''}`, { fontSize: fl + 'px', color: c });
      lb.style.left = W * .06 + 'px'; lb.style.top = H * (portrait ? .7 : .72) + i * fl * 1.4 - (portrait ? 0 : fl * 1.4 * 3 + 20 * S) + 'px'; if (!portrait) lb.style.top = H * .1 + i * fl * 1.4 + 'px';
      tl.fromTo(lb, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .2);
    });
    const r = [0, 1, 2].map((i) => K.el('rl-t', res, { top: H * (portrait ? .6 : .74) - fs * .5 + 'px', fontSize: fs + 'px', color: inks[i] }));
    r.forEach((e, i) => { const off = [[-8, 6], [7, -5], [4, 8]][i]; tl.fromTo(e, { opacity: 0, x: off[0] * S * 4, y: off[1] * S * 4 }, { opacity: 1, x: off[0] * S, y: off[1] * S, duration: .3 }, 3.3 + i * .1); tl.to(e, { x: 0, y: 0, duration: .4 }, 3.9); });
""",
    dur=lambda d: 6.0,
    examples={"video": {"layers": ["想法", "文案", "画面"], "result": "一条好视频"}},
)

# ---------------------------------------------------------------- 7 旅行海报
L["travel-poster"] = dict(
    label="旅行海报", ref="旅行海报：天空、太阳、远山、近景一层层滑进来拼成一张老海报，地名大字压上",
    vars=V(("place", "大字（地名 / 目的地）", "OneDraft 岛"),
           ("tagline", "上方小字", "下一站："),
           ("date", "底部小字（可空）", "2026 · 冬季开航"),
           BG),
    css="""  .tp-p { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #FFF4DE; letter-spacing: .04em; text-shadow: .05em .05em 0 #1E3A5F; }
  .tp-g { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: #1E3A5F; letter-spacing: .3em; }
  .tp-d { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: #FFF4DE; letter-spacing: .3em; }""",
    js=BGPATH + """
    BGP('#F3E3C3');
    const m = W * .05, pw = W - 2 * m, ph = H - 2 * m;
    const sky = K.path(K.shape(m, m, pw, ph * .62, 0), null, 0, '#F2B66D'); tl.fromTo(sky, { opacity: 0 }, { opacity: 1, duration: .4 }, .1);
    const sun = K.path(K.roughEllipse(W * .66, m + ph * .34, pw * .14, pw * .14, 0), null, 0, '#F06E3A'); tl.fromTo(sun, { y: ph * .3 }, { y: 0, duration: .8, ease: 'power2.out' }, .3);
    const far = K.path(`M ${m} ${m + ph * .6} L ${m + pw * .2} ${m + ph * .38} L ${m + pw * .38} ${m + ph * .52} L ${m + pw * .6} ${m + ph * .3} L ${m + pw * .82} ${m + ph * .5} L ${m + pw} ${m + ph * .42} L ${m + pw} ${m + ph * .7} L ${m} ${m + ph * .7} Z`, null, 0, '#7A5C8A');
    const sea = K.path(K.shape(m, m + ph * .62, pw, ph * .38, 0), null, 0, '#2F6E8E');
    const near = K.path(`M ${m} ${m + ph} L ${m} ${m + ph * .74} Q ${m + pw * .25} ${m + ph * .66} ${m + pw * .45} ${m + ph * .8} L ${m + pw * .45} ${m + ph} Z`, null, 0, '#1E3A5F');
    for (let k = 0; k < 4; k++) { const y = m + ph * (.7 + k * .06); K.path(`M ${m + pw * .5} ${y} q ${pw * .05} -${10 * S} ${pw * .1} 0 t ${pw * .1} 0 t ${pw * .1} 0 t ${pw * .1} 0`, '#9CD3E8', 3 * S).setAttribute('fill', 'none'); }
    tl.fromTo(far, { y: 60 * S, opacity: 0 }, { y: 0, opacity: 1, duration: .6 }, .6); tl.fromTo(sea, { opacity: 0 }, { opacity: 1, duration: .4 }, .8); tl.fromTo(near, { x: -pw * .5 }, { x: 0, duration: .6, ease: 'power3.out' }, 1.0);
    const g = K.el('tp-g', K.V.tagline || '', { top: m + ph * .08 + 'px', fontSize: (portrait ? 44 : 40) * S + 'px' }); tl.fromTo(g, { opacity: 0 }, { opacity: 1, duration: .4 }, 1.4);
    const pl = K.V.place || '', fs = Math.min(pw * .9 / Math.max(3, [...pl].length), (portrait ? 150 : 170) * S), p = K.el('tp-p', pl, { top: m + ph * .14 + 'px', fontSize: fs + 'px' });
    tl.fromTo(p, { opacity: 0, y: -40 * S }, { opacity: 1, y: 0, duration: .5, ease: 'back.out(1.6)' }, 1.6);
    if (K.V.date) { const d = K.el('tp-d', K.V.date, { top: m + ph * .9 + 'px', fontSize: (portrait ? 34 : 30) * S + 'px' }); tl.fromTo(d, { opacity: 0 }, { opacity: 1, duration: .4 }, 2.0); }
    const fr = K.path(K.shape(m, m, pw, ph, 0), '#1E3A5F', 10 * S); fr.setAttribute('fill', 'none');
""",
    dur=lambda d: 4.6,
    examples={"island": {"place": "OneDraft 岛", "tagline": "下一站：", "date": "2026 · 冬季开航"}},
)

# ---------------------------------------------------------------- 8 木刻刻字
L["woodcut-carve"] = dict(
    label="木刻刻字", ref="木刻版画：一块黑色木板上，刻刀一刀刀刻出白色纹路，最后露出一句话",
    vars=V(("text", "刻出来的字（8 字以内最好）", "一刀一刀来"),
           ("sub", "下方小字（可空）", "慢就是快"),
           BG),
    css="""  .wc-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #F4EBD6; font-family: """ + SERIF + """; letter-spacing: .08em; }
  .wc-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 700; color: #C9B48A; font-family: """ + SERIF + """; letter-spacing: .4em; }""",
    js=BGPATH + """
    BGP('#C9A574');
    for (let k = 0; k < 40; k++) { const y = H * K.rnd(); K.path(`M 0 ${y} Q ${W / 2} ${y + (K.rnd() - .5) * 40 * S} ${W} ${y}`, '#A9824F', 2 * S).setAttribute('fill', 'none'); }
    const m = W * .07, bw = W - 2 * m, bh = H * .74, by = (H - bh) / 2;
    K.path(K.shape(m, by, bw, bh, 6 * S), null, 0, '#17130F');
    // 刻痕：许多短的白色弧线，围着中心一刀刀出现
    const cuts = [];
    for (let k = 0; k < 120; k++) { const a = K.rnd() * Math.PI * 2, r = (.25 + .7 * K.rnd()) * Math.min(bw, bh) * .5, cx = W / 2 + Math.cos(a) * r * 1.4, cy = H / 2 + Math.sin(a) * r * .8, l = (20 + 40 * K.rnd()) * S, b = a + Math.PI / 2;
      if (cx < m + 10 || cx > m + bw - 10 || cy < by + 10 || cy > by + bh - 10) continue;
      const p = K.drawable(K.path(`M ${cx - Math.cos(b) * l / 2} ${cy - Math.sin(b) * l / 2} Q ${cx} ${cy + (K.rnd() - .5) * 10 * S} ${cx + Math.cos(b) * l / 2} ${cy + Math.sin(b) * l / 2}`, '#F4EBD6', (3 + 4 * K.rnd()) * S)); p.setAttribute('fill', 'none'); p.setAttribute('stroke-linecap', 'round'); cuts.push(p); }
    cuts.forEach((p, i) => tl.to(p, { strokeDashoffset: 0, duration: .12, ease: 'power2.in' }, .3 + i * .022));
    const tEnd = .3 + cuts.length * .022;
    // 中心刻出一块白底，字是黑的（阴刻）
    const tt = K.V.text || '', fs = Math.min(bw * .66 / Math.max(3, [...tt].length), (portrait ? 140 : 150) * S);
    const plate = K.path(K.shape(W / 2 - bw * .4, H / 2 - fs * .9, bw * .8, fs * 1.8, 6 * S), null, 0, '#F4EBD6'); tl.fromTo(plate, { scaleX: 0, svgOrigin: `${W / 2 - bw * .4} ${H / 2}` }, { scaleX: 1, duration: .7, ease: 'steps(12)' }, tEnd);
    const te = K.el('wc-t', tt, { top: H / 2 - fs * .62 + 'px', fontSize: fs + 'px', color: '#17130F' }); tl.fromTo(te, { opacity: 0 }, { opacity: 1, duration: .3 }, tEnd + .6);
    if (K.V.sub) { const s = K.el('wc-s', K.V.sub, { top: by + bh + 20 * S + 'px', fontSize: (portrait ? 40 : 36) * S + 'px', color: '#3A2A18' }); tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: .4 }, tEnd + 1.0); }
""",
    dur=lambda d: 6.4,
    examples={"slow": {"text": "一刀一刀来", "sub": "慢就是快"}},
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
