#!/usr/bin/env python3
"""第二十批版式（12-04 晚）：平面 / 屏幕 / 胶片里靠动作成立的 9 个。
12-04 确认：扁平尺度漫游、形变几何、剪影律动、赛博界面、1-bit 点阵、回形针办公、后室录像带、双重曝光、胶片直刻
都改做成版式（1920s 默片已有「老电影字幕卡」newsreel）。按各自动作原创实现，代码全部 OneDraft 自写。
运行：python3 motion/tools/_gen_batch20.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")
MONO = "'SF Mono', Menlo, 'PingFang SC', monospace"


def _l(d, k):
    v = d.get(k)
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: return []
    return v if isinstance(v, list) else []


WRITE_JS = """
    const write = (el, text, t, cps) => { const ch = [...text], o = { n: 0 }; el.textContent = ''; tl.to(o, { n: ch.length, duration: Math.max(.2, ch.length / (cps || 14)), ease: 'none', onUpdate: () => el.textContent = ch.slice(0, Math.round(o.n)).join('') }, t); return t + Math.max(.2, ch.length / (cps || 14)); };"""
BGPATH = "const BGP = (c) => K.path(K.shape(-5, -5, W + 10, H + 10, 0), null, 0, c);"

# ---------------------------------------------------------------- 1 尺度漫游
L["scale-zoom"] = dict(
    label="尺度漫游", ref="扁平尺度漫游：一个个扁平图标从大到小（或从小到大）连续缩放，旁边标出尺度",
    vars=V(("stops", "站点 JSON：[{icon, label, scale}] 3–6 个，按顺序", [
               {"icon": "🌍", "label": "全网的视频", "scale": "每天 1 亿条"}, {"icon": "📱", "label": "你的推荐页", "scale": "每天 300 条"},
               {"icon": "👀", "label": "你停下来看的", "scale": "每天 20 条"}, {"icon": "❤️", "label": "你点了关注的", "scale": "每天 1 条"}]),
           BG),
    css="""  .sz-i { position: absolute; display: flex; align-items: center; justify-content: center; line-height: 1; }
  .sz-l { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--ink); }
  .sz-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--pen-red); font-variant-numeric: tabular-nums; }""",
    js="""
    const st = (K.parse(K.V.stops) || []).slice(0, 6), n = st.length, cx = W / 2, cy = H * .42, base = Math.min(W, H) * .42;
    const lab = K.el('sz-l', '', { top: H * .74 + 'px', fontSize: (portrait ? 60 : 54) * S + 'px' }), sc = K.el('sz-s', '', { top: H * .74 + (portrait ? 84 : 76) * S + 'px', fontSize: (portrait ? 44 : 40) * S + 'px' });
    // 刻度尺：每一站往右多一格
    const rx = W * .1, rw = W * .8, ry = H * .92; K.path(`M ${rx} ${ry} L ${rx + rw} ${ry}`, C('--ink'), 3 * S);
    const tick = K.path(K.roughEllipse(rx, ry, 12 * S, 12 * S, 0), null, 0, C('--pen-red'));
    st.forEach((s, i) => { K.path(`M ${rx + rw * i / Math.max(1, n - 1)} ${ry - 12 * S} L ${rx + rw * i / Math.max(1, n - 1)} ${ry + 12 * S}`, C('--ink'), 3 * S);
      const t = .3 + i * 1.5, ic = K.el('sz-i', s.icon || '●', { left: cx - base / 2 + 'px', top: cy - base / 2 + 'px', width: base + 'px', height: base + 'px', fontSize: base * .8 + 'px' });
      // 上一站缩成一个点飞走，这一站从很大缩到正常（像往里钻）
      tl.set(ic, { opacity: 0 }, 0);
      tl.fromTo(ic, { opacity: 0, scale: 6 }, { opacity: 1, scale: 1, duration: .7, ease: 'power3.out' }, t);
      if (i < n - 1) tl.to(ic, { scale: .05, opacity: 0, duration: .6, ease: 'power3.in' }, t + 1.0);
      tl.call(() => { lab.textContent = s.label || ''; sc.textContent = s.scale || ''; }, null, t + .3);
      tl.fromTo([lab, sc], { opacity: 0 }, { opacity: 1, duration: .2 }, t + .3);
      tl.to(tick, { x: rw * i / Math.max(1, n - 1), duration: .5, ease: 'power2.inOut' }, t); });
    tl.call(() => { lab.textContent = ''; sc.textContent = ''; }, null, .01);
""",
    dur=lambda d: round(.3 + len(_l(d, "stops")[:6]) * 1.5 + 1.2, 2),
    examples={"funnel": {"stops": [{"icon": "🌍", "label": "全网的视频", "scale": "每天 1 亿条"}, {"icon": "📱", "label": "你的推荐页", "scale": "每天 300 条"},
                                   {"icon": "👀", "label": "你停下来看的", "scale": "每天 20 条"}, {"icon": "❤️", "label": "你点了关注的", "scale": "每天 1 条"}]}},
)

# ---------------------------------------------------------------- 2 形变几何
L["shape-morph"] = dict(
    label="形变几何", ref="形变几何：一个色块在圆、方、三角、星形之间平滑变形，每变一次换一个词",
    vars=V(("steps", "每个形状对应的词 JSON：[\"…\"] 2–5 个（依次是圆、方、三角、星、六边形）", ["灵感", "结构", "重点", "爆点"]),
           ("caption", "底部一句（可空）", "同一个想法，换个形状讲"),
           BG),
    css="""  .sm-w { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #fff; }
  .sm-c { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--ink); }""",
    js="""
    const st = (K.parse(K.V.steps) || []).slice(0, 5), n = st.length, cx = W / 2, cy = H * .44, R = Math.min(W, H) * .3, N = 60;
    const cols = ['#FF5A5F', '#3D8BFF', '#22C55E', '#F59E0B', '#A855F7'];
    // 每种形状采样成 N 个点，在点之间插值
    const shape = (k) => [...Array(N).keys()].map((i) => { const a = -Math.PI / 2 + i / N * Math.PI * 2;
      if (k === 0) return [Math.cos(a), Math.sin(a)];
      if (k === 1) { const s = 1 / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))); return [Math.cos(a) * s * .82, Math.sin(a) * s * .82]; }
      if (k === 2) { const f = i / N * 3, side = Math.floor(f), u = f - side, P = [0, 1, 2, 3].map((j) => [Math.cos(-Math.PI / 2 + j * 2 * Math.PI / 3), Math.sin(-Math.PI / 2 + j * 2 * Math.PI / 3)]); return [P[side][0] + (P[side + 1][0] - P[side][0]) * u, P[side][1] + (P[side + 1][1] - P[side][1]) * u + .15]; }
      if (k === 3) { const f = i / N * 10, side = Math.floor(f), u = f - side, P = [...Array(11).keys()].map((j) => { const r = j % 2 ? .45 : 1, a2 = -Math.PI / 2 + j * Math.PI / 5; return [Math.cos(a2) * r, Math.sin(a2) * r]; }); return [P[side][0] + (P[side + 1][0] - P[side][0]) * u, P[side][1] + (P[side + 1][1] - P[side][1]) * u]; }
      const f = i / N * 6, side = Math.floor(f), u = f - side, P = [0, 1, 2, 3, 4, 5, 6].map((j) => [Math.cos(-Math.PI / 2 + j * Math.PI / 3), Math.sin(-Math.PI / 2 + j * Math.PI / 3)]); return [P[side][0] + (P[side + 1][0] - P[side][0]) * u, P[side][1] + (P[side + 1][1] - P[side][1]) * u]; });
    const shapes = st.map((_, i) => shape(i % 5)), blob = K.path('', null, 0, cols[0]), o = { a: 0, b: 0, f: 0 };
    const draw = () => { const A = shapes[o.a], B = shapes[o.b]; blob.setAttribute('d', 'M ' + A.map((p, i) => [cx + (p[0] + (B[i][0] - p[0]) * o.f) * R, cy + (p[1] + (B[i][1] - p[1]) * o.f) * R].join(' ')).join(' L ') + ' Z'); };
    draw(); tl.fromTo(blob, { scale: 0, svgOrigin: `${cx} ${cy}` }, { scale: 1, duration: .5, ease: 'back.out(2)' }, .2);
    const w = K.el('sm-w', '', { top: cy - (portrait ? 50 : 46) * S + 'px', fontSize: (portrait ? 90 : 80) * S + 'px' });
    st.forEach((s, i) => { const t = .5 + i * 1.4;
      if (i) { tl.call(() => { o.a = i - 1; o.b = i; o.f = 0; }, null, t - .01); tl.to(o, { f: 1, duration: .6, ease: 'power3.inOut', onUpdate: draw }, t); tl.to(blob, { attr: { fill: cols[i % 5] }, duration: .6 }, t); tl.to(blob, { rotation: i * 30, svgOrigin: `${cx} ${cy}`, duration: .6 }, t); }
      tl.call(() => { w.textContent = s; }, null, t + .3); tl.fromTo(w, { opacity: 0, scale: .7 }, { opacity: 1, scale: 1, duration: .25 }, t + .3); });
    tl.call(() => { o.a = 0; o.b = 0; o.f = 0; draw(); w.textContent = ''; }, null, .01);
    if (K.V.caption) { const c = K.el('sm-c', K.V.caption, { top: H * .84 + 'px', fontSize: (portrait ? 44 : 40) * S + 'px' }); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .4 }, .5 + n * 1.4); }
""",
    dur=lambda d: round(.5 + len(_l(d, "steps")[:5]) * 1.4 + 1.6, 2),
    examples={"idea": {"steps": ["灵感", "结构", "重点", "爆点"], "caption": "同一个想法，换个形状讲"}},
)

# ---------------------------------------------------------------- 3 剪影律动
L["silhouette-beat"] = dict(
    label="剪影律动", ref="剪影律动：一排剪影踩着节拍上下动，只有一个慢半拍，后来跟上了",
    vars=V(("crowd", "大家是谁", "日更的博主们"),
           ("odd", "慢半拍的那个是谁", "你"),
           ("caption", "最后一句（可空）", "找到自己的节奏，就跟上了"),
           BG),
    css="""  .sb-l { position: absolute; font-weight: 900; white-space: nowrap; }
  .sb-c { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #3A1E12; }""",
    js=BGPATH + """
    BGP('#FFB37A');
    const sun = K.path(K.roughEllipse(W / 2, H * .5, Math.min(W, H) * .3, Math.min(W, H) * .3, 0), null, 0, '#FFE08A');
    K.path(K.shape(-5, H * .7, W + 10, H * .3 + 5, 0), null, 0, '#E8764A');
    const n = portrait ? 5 : 9, gy = H * .7, sw = W * .9 / n, odd = Math.floor(n / 2) + 1, beat = .45, ink = '#3A1E12';
    const figs = [...Array(n).keys()].map((i) => { const x = W * .05 + sw * (i + .5), h = sw * 1.4, g = SV('g'); document.getElementById('ink').appendChild(g);
      K.path(K.roughEllipse(x, gy - h * .9, h * .1, h * .1, 0), null, 0, ink, g);
      K.path(`M ${x - h * .1} ${gy - h * .78} L ${x + h * .1} ${gy - h * .78} L ${x + h * .14} ${gy - h * .35} L ${x - h * .14} ${gy - h * .35} Z`, null, 0, ink, g);
      K.path(`M ${x - h * .07} ${gy - h * .35} L ${x - h * .12} ${gy} M ${x + h * .07} ${gy - h * .35} L ${x + h * .12} ${gy} M ${x - h * .1} ${gy - h * .7} L ${x - h * .3} ${gy - h * .95} M ${x + h * .1} ${gy - h * .7} L ${x + h * .3} ${gy - h * .95}`, ink, h * .05, null, g);
      return { g, x, h }; });
    // 前 8 拍：大家一起跳，odd 晚半拍；后 8 拍：一起
    for (let k = 0; k < 16; k++) { const t = .5 + k * beat;
      figs.forEach((f, i) => { const late = i === odd && k < 8 ? beat * .5 : 0; tl.to(f.g, { y: -f.h * .18, duration: beat * .4, ease: 'power2.out' }, t + late); tl.to(f.g, { y: 0, duration: beat * .4, ease: 'power2.in' }, t + late + beat * .45); }); }
    const fs = (portrait ? 40 : 34) * S, f0 = figs[odd];
    const ol = K.el('sb-l', '↓ ' + (K.V.odd || ''), { fontSize: fs * 1.2 + 'px', color: '#B3261E' }); ol.style.left = f0.x - ol.offsetWidth / 2 + 'px'; ol.style.top = gy - f0.h * 1.35 - ol.offsetHeight + 'px';
    const cl = K.el('sb-l', K.V.crowd || '', { fontSize: fs + 'px', color: ink }); cl.style.left = W * .05 + 'px'; cl.style.top = H * .08 + 'px';
    tl.fromTo([cl, ol], { opacity: 0 }, { opacity: 1, duration: .3 }, .3);
    // 涟漪：跟上之后，脚下荡开一圈
    const rip = K.path(K.roughEllipse(f0.x, gy + 10 * S, f0.h * .3, f0.h * .06, 0), '#3A1E12', 3 * S); rip.setAttribute('fill', 'none'); tl.fromTo(rip, { opacity: .8, scale: .3, svgOrigin: `${f0.x} ${gy}` }, { opacity: 0, scale: 2.5, duration: 1, repeat: 2 }, .5 + 8 * beat);
    if (K.V.caption) { const c = K.el('sb-c', K.V.caption, { top: H * .82 + 'px', fontSize: (portrait ? 46 : 42) * S + 'px' }); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .4 }, .5 + 9 * beat); }
""",
    dur=lambda d: round(.5 + 16 * .45 + .8, 2),
    examples={"rhythm": {"crowd": "日更的博主们", "odd": "你", "caption": "找到自己的节奏，就跟上了"}},
)

# ---------------------------------------------------------------- 4 HUD 锁定
L["hud-lock"] = dict(
    label="界面锁定扫描", ref="赛博界面：角标框锁定目标，扫描线扫过，数据读数一条条打出来",
    vars=V(("target", "锁定的目标", "爆款标题"),
           ("readouts", "读数 JSON：[{k, v}] 2–5 条", [{"k": "字数", "v": "14 字"}, {"k": "数字", "v": "有 ✓"}, {"k": "反差", "v": "强"}, {"k": "预测点击率", "v": "8.7%"}]),
           BG),
    css="""  .hl-t { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: #D7F9FF; text-align: center; }
  .hl-k { position: absolute; font-weight: 700; color: #6FA7B8; font-family: """ + MONO + """; white-space: nowrap; }
  .hl-v { position: absolute; font-weight: 900; color: #00E5FF; font-family: """ + MONO + """; white-space: nowrap; text-shadow: 0 0 8px rgba(0,229,255,.6); }""",
    js=WRITE_JS + BGPATH + """
    const rd = (K.parse(K.V.readouts) || []).slice(0, 5), cyan = '#00E5FF';
    BGP('#050B14');
    for (let k = 0; k < 24; k++) { const y = H * k / 24; K.path(`M 0 ${y} L ${W} ${y}`, cyan, 1 * S).setAttribute('opacity', .06); }
    const tw = W * (portrait ? .8 : .44), th = tw * .5, tx = portrait ? (W - tw) / 2 : W * .08, ty = portrait ? H * .14 : (H - th) / 2;
    const tg = K.el('hl-t', K.V.target || '', { left: tx + 'px', top: ty + 'px', width: tw + 'px', height: th + 'px', fontSize: Math.min(th * .3, tw / Math.max(3, [...(K.V.target || '')].length) * .9) + 'px', background: 'rgba(0,229,255,.06)' });
    tl.fromTo(tg, { opacity: 0 }, { opacity: 1, duration: .3 }, .2);
    // 四个角标从远处收拢锁定
    const L4 = 40 * S, corners = [[tx, ty, 1, 1], [tx + tw, ty, -1, 1], [tx, ty + th, 1, -1], [tx + tw, ty + th, -1, -1]].map(([x, y, sx, sy]) => { const p = K.path(`M ${x} ${y + sy * L4} L ${x} ${y} L ${x + sx * L4} ${y}`, cyan, 5 * S); p.setAttribute('fill', 'none'); return [p, sx, sy]; });
    corners.forEach(([p, sx, sy]) => tl.fromTo(p, { x: -sx * 120 * S, y: -sy * 80 * S, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: .45, ease: 'power3.out' }, .5));
    tl.to(corners.map((c) => c[0]), { opacity: .3, duration: .08, yoyo: true, repeat: 3 }, .95);
    const scan = K.path(`M ${tx} 0 L ${tx + tw} 0`, cyan, 4 * S); scan.style.filter = `drop-shadow(0 0 ${6 * S}px ${cyan})`;
    tl.fromTo(scan, { y: ty, opacity: 1 }, { y: ty + th, duration: .8, ease: 'none', repeat: 1, yoyo: true }, 1.2); tl.set(scan, { opacity: 0 }, 0); tl.set(scan, { opacity: 1 }, 1.2); tl.to(scan, { opacity: 0, duration: .2 }, 2.8);
    const fs = (portrait ? 40 : 36) * S, rx = portrait ? tx : tx + tw + 80 * S, ry = portrait ? ty + th + 80 * S : ty;
    const link = K.drawable(K.path(portrait ? `M ${tx + tw / 2} ${ty + th} L ${tx + tw / 2} ${ry - 20 * S}` : `M ${tx + tw} ${ty + th / 2} L ${rx - 20 * S} ${ty + th / 2}`, cyan, 2 * S)); tl.to(link, { strokeDashoffset: 0, duration: .3 }, 1.6);
    let t = 1.9; rd.forEach((r, i) => { const y = ry + i * fs * 1.9; const k = K.el('hl-k', (r.k || '') + ' ▸', { left: rx + 'px', top: y + 'px', fontSize: fs * .8 + 'px' }); tl.fromTo(k, { opacity: 0 }, { opacity: 1, duration: .1 }, t);
      const v = K.el('hl-v', '', { left: rx + fs * 6 + 'px', top: y - fs * .1 + 'px', fontSize: fs + 'px' }); t = write(v, r.v || '', t + .1, 18) + .15; });
""",
    dur=lambda d: round(1.9 + sum(.25 + len(r.get("v") or "") / 18 for r in _l(d, "readouts")[:5]) + 2.0, 2),
    examples={"title": {"target": "爆款标题", "readouts": [{"k": "字数", "v": "14 字"}, {"k": "数字", "v": "有 ✓"}, {"k": "反差", "v": "强"}, {"k": "预测点击率", "v": "8.7%"}]}},
)

# ---------------------------------------------------------------- 5 1-bit 传真打印
L["dither-print"] = dict(
    label="点阵逐行打印", ref="1-bit 点阵：画面像传真一样一行行打印出来，全是黑白网点",
    vars=V(("text", "月球图下方印的一行字（可空，短）", "LUNA 9 · 月面"),
           ("caption", "下面一句（可空）", "1966 年，第一张月面近照就是这么传回来的"),
           ("header", "顶部纸条字（可空）", "FAX · 收到 1 页"),
           BG),
    css="""  .dp-h { position: absolute; font-weight: 700; color: #111; font-family: """ + MONO + """; white-space: nowrap; }
  .dp-c { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: #111; }""",
    js=BGPATH + """
    BGP('#E9E5DA');
    const pw = W * (portrait ? .86 : .5), ph = H * (portrait ? .62 : .78), px = (W - pw) / 2, py = H * (portrait ? .1 : .06);
    K.path(K.shape(px, py, pw, ph, 0), '#BDB6A6', 2 * S, '#FBFAF6');
    if (K.V.header) K.el('dp-h', K.V.header, { left: px + 20 * S + 'px', top: py + 14 * S + 'px', fontSize: 24 * S + 'px' });
    // 离屏画出内容，按亮度做 1-bit 抖动，再一行行显示
    const cw = 120, chh = Math.round(cw * ph / pw), cv = document.createElement('canvas'); cv.width = cw; cv.height = chh; const g = cv.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, cw, chh); const tx = (K.V.text || '').trim(), mr = cw * .34, mx = cw / 2, my = chh * (tx ? .4 : .5);
    const gr = g.createRadialGradient(mx - mr * .4, my - mr * .4, mr * .1, mx, my, mr * 1.05); gr.addColorStop(0, '#f4f4f4'); gr.addColorStop(.7, '#9a9a9a'); gr.addColorStop(1, '#222'); g.fillStyle = gr; g.beginPath(); g.arc(mx, my, mr, 0, Math.PI * 2); g.fill();
    [[-.3, -.2, .18], [.25, .1, .12], [-.05, .35, .1], [.35, -.35, .08], [-.4, .25, .07]].forEach(([dx, dy, r]) => { g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.arc(mx + dx * mr, my + dy * mr, r * mr, 0, Math.PI * 2); g.fill(); });
    if (tx) { g.font = `900 ${Math.min(cw * .16, cw * .9 / [...tx].length)}px "PingFang SC","Noto Sans CJK SC",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#000'; g.fillText(tx, cw / 2, chh * .86); }
    const d = g.getImageData(0, 0, cw, chh).data, lum = new Float32Array(cw * chh);
    for (let i = 0; i < cw * chh; i++) lum[i] = (d[i * 4] * .3 + d[i * 4 + 1] * .59 + d[i * 4 + 2] * .11) / 255;
    const bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], cell = pw * .9 / cw, ox = px + pw * .05, oy = py + 70 * S;
    const rows = Math.min(chh, Math.floor((ph - 140 * S) / cell));
    for (let y = 0; y < rows; y++) { let dd = ''; for (let x = 0; x < cw; x++) if (lum[y * cw + x] < (bayer[y % 4][x % 4] + .5) / 16) dd += `M ${ox + x * cell} ${oy + y * cell} h ${cell * .9} v ${cell * .9} h -${cell * .9} Z `;
      if (!dd) continue; const p = K.path(dd, null, 0, '#111'); tl.fromTo(p, { opacity: 0 }, { opacity: 1, duration: .01 }, .5 + y * (3.2 / rows)); }
    // 打印头
    const head = K.path(K.shape(px - 10 * S, 0, pw + 20 * S, 10 * S, 0), null, 0, '#2E7BFF'); head.setAttribute('opacity', .7);
    tl.fromTo(head, { y: oy }, { y: oy + rows * cell, duration: 3.2, ease: 'none' }, .5); tl.to(head, { opacity: 0, duration: .2 }, 3.7);
    if (K.V.caption) { const c = K.el('dp-c', K.V.caption, { top: py + ph + 30 * S + 'px', fontSize: (portrait ? 42 : 36) * S + 'px' }); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .4 }, 3.9); }
""",
    dur=lambda d: 5.6,
    examples={"moon": {"text": "LUNA 9 · 月面", "caption": "1966 年，第一张月面近照就是这么传回来的", "header": "FAX · 收到 1 页"}},
)

# ---------------------------------------------------------------- 6 办公小助手弹窗
L["office-helper"] = dict(
    label="办公小助手", ref="回形针办公：老式桌面窗口里，一个便利贴小助手蹦出来，气泡问「看起来你在…」并给出选项",
    vars=V(("window", "窗口标题", "文案.docx"),
           ("ask", "小助手的问题", "看起来你在写口播稿，需要帮忙吗？"),
           ("options", "选项按钮 JSON：[\"…\"] 2–3 个", ["帮我写开头", "帮我改短", "不用了"]),
           ("pick", "最后被点中的选项（从 1 数）", "1"),
           BG),
    css="""  .oh-w { position: absolute; background: #ECE9D8; border: 3px solid #0A246A; box-shadow: .3em .3em 0 rgba(0,0,0,.25); }
  .oh-bar { position: absolute; left: 0; top: 0; width: 100%; background: linear-gradient(90deg, #0A246A, #3A6EA5); color: #fff; font-weight: 800; padding: .2em .6em; box-sizing: border-box; font-family: Tahoma, 'PingFang SC', sans-serif; }
  .oh-doc { position: absolute; background: #fff; border: 2px inset #ccc; color: #333; font-family: 'Times New Roman', 'Songti SC', serif; line-height: 1.6; padding: .6em; overflow: hidden; }
  .oh-b { position: absolute; background: #FFFFE1; border: 2px solid #333; border-radius: .6em; color: #111; padding: .6em .8em; font-family: Tahoma, 'PingFang SC', sans-serif; font-weight: 700; line-height: 1.35; }
  .oh-o { display: block; margin-top: .4em; padding: .15em .5em; border: 2px outset #ddd; background: #ECE9D8; font-weight: 700; }""",
    js=WRITE_JS + BGPATH + """
    const op = (K.parse(K.V.options) || []).slice(0, 3), pick = Math.max(1, Math.min(op.length, parseInt(K.V.pick) || 1)) - 1;
    BGP('#3A6EA5');
    const ww = W * (portrait ? .92 : .64), wh = H * (portrait ? .5 : .72), wx = portrait ? (W - ww) / 2 : W * .05, wy = H * (portrait ? .06 : .1), fs = (portrait ? 34 : 30) * S;
    const win = K.el('oh-w', null, { left: wx + 'px', top: wy + 'px', width: ww + 'px', height: wh + 'px' });
    const bar = K.el('oh-bar', '📄 ' + (K.V.window || ''), { fontSize: fs * .9 + 'px' }, win);
    const doc = K.el('oh-doc', '', { left: 14 * S + 'px', top: fs * 2 + 'px', width: ww - 28 * S + 'px', height: wh - fs * 2 - 14 * S + 'px', fontSize: fs + 'px', boxSizing: 'border-box' }, win);
    tl.fromTo(win, { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .25 }, .1);
    let t = write(doc, '大家好，今天我想聊一聊……', .4, 10);
    // 小助手：一张会眨眼的便利贴
    const hx = portrait ? W * .62 : wx + ww + 30 * S, hy = portrait ? wy + wh + 80 * S : wy + wh * .55, hs = (portrait ? 170 : 160) * S;
    const g = SV('g'); document.getElementById('ink').appendChild(g);
    K.path(K.shape(hx, hy, hs, hs, 6 * S), '#B8A000', 4 * S, '#FFE45C', g); K.path(`M ${hx + hs * .75} ${hy + hs} L ${hx + hs} ${hy + hs * .75} L ${hx + hs} ${hy + hs} Z`, null, 0, '#E0C400', g);
    const eyes = [K.path(K.roughEllipse(hx + hs * .35, hy + hs * .4, hs * .07, hs * .1, 0), null, 0, '#222', g), K.path(K.roughEllipse(hx + hs * .65, hy + hs * .4, hs * .07, hs * .1, 0), null, 0, '#222', g)];
    K.path(`M ${hx + hs * .32} ${hy + hs * .65} Q ${hx + hs * .5} ${hy + hs * .8} ${hx + hs * .68} ${hy + hs * .65}`, '#222', 4 * S, null, g).setAttribute('fill', 'none');
    tl.fromTo(g, { y: H * .4, opacity: 1 }, { y: 0, duration: .45, ease: 'back.out(2)' }, t + .2); tl.set(g, { opacity: 0 }, 0); tl.set(g, { opacity: 1 }, t + .2);
    tl.to(eyes, { scaleY: .1, svgOrigin: `${hx + hs / 2} ${hy + hs * .4}`, duration: .08, yoyo: true, repeat: 1 }, t + 1.2); tl.to(g, { rotation: -6, svgOrigin: `${hx + hs / 2} ${hy + hs}`, duration: .15, yoyo: true, repeat: 3 }, t + .7);
    // 气泡 + 选项
    const bw = portrait ? W * .62 : W * .3, b = K.el('oh-b', null, { fontSize: fs + 'px', width: bw + 'px' }); const q = document.createElement('div'); q.textContent = K.V.ask || ''; b.appendChild(q);
    const ob = op.map((o) => { const e = document.createElement('span'); e.className = 'oh-o'; e.textContent = '○ ' + o; b.appendChild(e); return e; });
    b.style.left = (portrait ? W * .06 : hx - bw * .55) + 'px'; b.style.top = hy - b.offsetHeight - 30 * S + 'px';
    tl.fromTo(b, { opacity: 0, scale: .6, transformOrigin: '80% 100%' }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2)' }, t + .7);
    if (ob[pick]) { tl.to(ob[pick], { backgroundColor: '#316AC5', color: '#fff', duration: .1 }, t + 2.0); tl.call(() => { ob[pick].textContent = '● ' + op[pick]; }, null, t + 2.0); tl.call(() => { ob[pick].textContent = '○ ' + op[pick]; }, null, .01);
      tl.to(b, { opacity: 0, duration: .2 }, t + 2.5); tl.call(() => {}, null, t + 2.6); t = write(doc, '大家好，今天我想聊一聊……\\n\\n✨ 你有没有发现，越努力的人，越容易被算法忽略？', t + 2.6, 18); }
""",
    dur=lambda d: 9.0,
    examples={"write": {"window": "文案.docx", "ask": "看起来你在写口播稿，需要帮忙吗？", "options": ["帮我写开头", "帮我改短", "不用了"], "pick": "1"}},
)

# ---------------------------------------------------------------- 7 录像带
L["vhs-tape"] = dict(
    label="录像带画面", ref="后室录像带：VHS 录像的 REC 红点、时间码、跟踪噪线和抖动，一行行字幕像监控记录",
    vars=V(("lines", "字幕 JSON：[\"…\"] 2–4 行", ["凌晨 2:13", "他还在剪那条视频", "这已经是第 7 版了"]),
           ("stamp", "右下角时间码", "DEC 04 2026"),
           BG),
    css="""  .vh-r { position: absolute; font-weight: 900; color: #fff; font-family: """ + MONO + """; white-space: nowrap; text-shadow: 2px 0 #ff0040, -2px 0 #00e0ff; }
  .vh-l { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #fff; font-family: """ + MONO + """; text-shadow: 3px 0 #ff0040, -3px 0 #00e0ff; }""",
    js=BGPATH + """
    const ls = (K.parse(K.V.lines) || []).slice(0, 4);
    BGP('#C9B458');
    // 无尽黄色走廊：几层透视墙
    for (let k = 0; k < 5; k++) { const f = k / 5, m = W * .5 * f * .9, mh = H * .5 * f * .9; K.path(K.shape(m, mh, W - 2 * m, H - 2 * mh, 0), '#8A7A30', 3 * S, k % 2 ? '#D9C66A' : '#C4B052').setAttribute('opacity', .9); }
    for (let k = 0; k < 6; k++) K.path(K.shape(W * (.1 + k * .15), H * .13, W * .08, H * .02, 0), null, 0, '#FFFBE0').setAttribute('opacity', .8);
    // 跟踪噪线 + 整体抖动
    const bands = [0, 1, 2].map(() => { const b = K.path(K.shape(0, 0, W, H * .03, 0), null, 0, '#fff'); b.setAttribute('opacity', .25); return b; });
    bands.forEach((b, i) => tl.fromTo(b, { y: -H * .1 }, { y: H * 1.05, duration: 1.6 + i * .5, ease: 'none', repeat: 5 }, i * .4));
    tl.to(['#ink', '#layer'], { x: 4 * S, duration: .05, yoyo: true, repeat: 3 }, 1.2); tl.to(['#ink', '#layer'], { x: -6 * S, skewX: 2, duration: .05, yoyo: true, repeat: 3 }, 3.5); tl.set(['#ink', '#layer'], { x: 0, skewX: 0 }, 3.8);
    const fs = (portrait ? 40 : 36) * S, rec = K.el('vh-r', '● REC', { left: W * .05 + 'px', top: H * .05 + 'px', fontSize: fs + 'px', color: '#ff2b2b' });
    tl.to(rec, { opacity: 0, duration: .01, repeat: 9, yoyo: true, repeatDelay: .5 }, .5);
    K.el('vh-r', 'PLAY ▶', { right: W * .05 + 'px', top: H * .05 + 'px', fontSize: fs + 'px' });
    const tc = K.el('vh-r', '', { fontSize: fs + 'px' }); tc.style.right = W * .05 + 'px'; tc.style.top = H * .9 + 'px'; const o = { s: 0 };
    tl.to(o, { s: 7, duration: 7, ease: 'none', onUpdate: () => tc.textContent = `${K.V.stamp || ''}  02:13:${String(Math.floor(o.s)).padStart(2, '0')}` }, 0);
    ls.forEach((l, i) => { const e = K.el('vh-l', l, { top: H * (.62 + i * .08) + 'px', fontSize: (portrait ? 52 : 48) * S + 'px' }); tl.set(e, { opacity: 0 }, 0); tl.set(e, { opacity: 1 }, .8 + i * 1.2); });
""",
    dur=lambda d: 6.6,
    examples={"night": {"lines": ["凌晨 2:13", "他还在剪那条视频", "这已经是第 7 版了"], "stamp": "DEC 04 2026"}},
)

# ---------------------------------------------------------------- 8 双重曝光
L["double-exposure"] = dict(
    label="双重曝光", ref="双重曝光：一个侧脸剪影里，叠着一幕幕画面和词，最后剪影和背景融成一张",
    vars=V(("words", "剪影里依次浮现的词 JSON：[\"…\"] 2–4 个", ["山", "海", "城市", "下一个作品"]),
           ("caption", "最后一句（可空）", "你看过的，都会变成你做的"),
           BG),
    css="""  .de-w { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #fff; mix-blend-mode: screen; letter-spacing: .1em; }
  .de-c { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: #F2E9DA; }""",
    js=BGPATH + """
    const ws = (K.parse(K.V.words) || []).slice(0, 4);
    BGP('#16141C');
    const cx = W / 2, cy = H * .44, s = Math.min(W, H) * .42;
    // 侧脸剪影
    const face = `M ${cx - s * .35} ${cy + s * .9} L ${cx - s * .3} ${cy + s * .4} Q ${cx - s * .55} ${cy + s * .1} ${cx - s * .5} ${cy - s * .3} Q ${cx - s * .4} ${cy - s * .85} ${cx + s * .1} ${cy - s * .85} Q ${cx + s * .5} ${cy - s * .8} ${cx + s * .5} ${cy - s * .35} L ${cx + s * .62} ${cy - s * .05} L ${cx + s * .5} ${cy + s * .02} Q ${cx + s * .55} ${cy + s * .15} ${cx + s * .48} ${cy + s * .22} Q ${cx + s * .5} ${cy + s * .35} ${cx + s * .3} ${cy + s * .38} L ${cx + s * .2} ${cy + s * .9} Z`;
    const defs = SV('defs'), cp = SV('clipPath'); cp.setAttribute('id', 'dec'); const cpp = SV('path'); cpp.setAttribute('d', face); cp.appendChild(cpp); defs.appendChild(cp); document.getElementById('ink').appendChild(defs);
    const sil = K.path(face, null, 0, '#F2E9DA'); tl.fromTo(sil, { opacity: 0 }, { opacity: 1, duration: .6 }, .1);
    const scenes = [['#2E5E8E', '#9CC9E8'], ['#1E6E6A', '#8FE0D0'], ['#5A3E8E', '#E0A9F2'], ['#8E4A2E', '#F2C49C']];
    const inner = SV('g'); inner.setAttribute('clip-path', 'url(#dec)'); document.getElementById('ink').appendChild(inner);
    ws.forEach((w, i) => { const g = SV('g'); inner.appendChild(g); const [a, b] = scenes[i % 4];
      K.path(K.shape(cx - s, cy - s, 2 * s, 2 * s, 0), null, 0, a, g);
      for (let k = 0; k < 3; k++) { const y = cy - s * .2 + k * s * .25; K.path(`M ${cx - s} ${y + s * .3} L ${cx - s * .5} ${y - s * (.1 + .2 * K.rnd())} L ${cx} ${y + s * .1} L ${cx + s * .45} ${y - s * (.15 + .2 * K.rnd())} L ${cx + s} ${y + s * .2} L ${cx + s} ${cy + s} L ${cx - s} ${cy + s} Z`, null, 0, b, g).setAttribute('opacity', .35 + k * .2); }
      const t = .8 + i * 1.4; tl.set(g, { opacity: 0 }, 0); tl.to(g, { opacity: 1, duration: .6 }, t); if (i < ws.length - 1) tl.to(g, { opacity: 0, duration: .6 }, t + 1.2);
      const e = K.el('de-w', w, { top: cy - (portrait ? 50 : 44) * S + 'px', fontSize: (portrait ? 90 : 80) * S + 'px' }); tl.fromTo(e, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .5 }, t + .2); if (i < ws.length - 1) tl.to(e, { opacity: 0, duration: .4 }, t + 1.2); });
    if (K.V.caption) { const c = K.el('de-c', K.V.caption, { top: cy + s + 40 * S + 'px', fontSize: (portrait ? 44 : 38) * S + 'px' }); tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: .6 }, .8 + ws.length * 1.4); }
""",
    dur=lambda d: round(.8 + len(_l(d, "words")[:4]) * 1.4 + 1.8, 2),
    examples={"seen": {"words": ["山", "海", "城市", "下一个作品"], "caption": "你看过的，都会变成你做的"}},
)

# ---------------------------------------------------------------- 9 胶片直刻
L["scratch-film"] = dict(
    label="胶片直刻", ref="胶片直刻：黑色胶片上手刻的发光线条一帧帧抖动，画出一个形状，再刻出一句话",
    vars=V(("text", "刻出来的一句话", "在黑暗里，也要自己发光"),
           ("shape", "先刻出的形状：fish（小鱼）/ star（星星）/ heart（心）", "fish"),
           BG),
    css="""  .sf-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: #FFF2B0; text-shadow: 0 0 10px #FFB800, 0 0 24px #FF7A00; }""",
    js=BGPATH + """
    BGP('#0A0806');
    // 胶片齿孔
    for (const x of [W * .03, W * .97 - 24 * S]) for (let y = 0; y < H; y += 60 * S) K.path(K.shape(x, y, 24 * S, 34 * S, 4 * S), null, 0, '#2A221A');
    const cx = W / 2, cy = H * .4, R = Math.min(W, H) * .22, sh = K.V.shape || 'fish';
    const shp = sh === 'star' ? [...Array(11).keys()].map((i) => { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? R * .45 : R; return [cx + Math.cos(a) * r, cy + Math.sin(a) * r]; })
      : sh === 'heart' ? [...Array(41).keys()].map((i) => { const t = i / 40 * Math.PI * 2; return [cx + R * .06 * 16 * Math.pow(Math.sin(t), 3), cy - R * .06 * (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t))]; })
      : [[cx - R, cy], [cx - R * .3, cy - R * .5], [cx + R * .5, cy - R * .3], [cx + R, cy], [cx + R * .5, cy + R * .3], [cx - R * .3, cy + R * .5], [cx - R, cy], [cx - R * 1.4, cy - R * .4], [cx - R * 1.4, cy + R * .4], [cx - R, cy]];
    // boil：同一形状 3 个抖动版本轮换，像手刻的一帧帧
    const jit = (v) => v + (K.rnd() - .5) * 8 * S, vers = [0, 1, 2].map(() => { const p = K.path('M ' + shp.map(([x, y]) => `${jit(x)} ${jit(y)}`).join(' L '), '#FFE07A', 6 * S); p.setAttribute('fill', 'none'); p.style.filter = `drop-shadow(0 0 ${8 * S}px #FFB800)`; p.setAttribute('opacity', 0); return p; });
    const draw = K.drawable(vers[0]); tl.set(vers[0], { opacity: 1 }, .3); tl.to(draw, { strokeDashoffset: 0, duration: 1.2, ease: 'none' }, .3);
    for (let k = 0; k < 50; k++) tl.set(vers, { opacity: (j) => j === k % 3 ? 1 : 0 }, 1.6 + k * .09);
    if (sh === 'fish') { const eye = K.path(K.roughEllipse(cx + R * .55, cy - R * .08, 8 * S, 8 * S, 0), null, 0, '#FFE07A'); tl.fromTo(eye, { opacity: 0 }, { opacity: 1, duration: .1 }, 1.5); }
    // 胶片划痕
    for (let k = 0; k < 4; k++) { const sc = K.path(`M ${W * (.15 + .2 * k)} 0 L ${W * (.15 + .2 * k) + 10 * S} ${H}`, '#FFF2B0', 1 * S); sc.setAttribute('opacity', 0); tl.to(sc, { opacity: .3, duration: .05, yoyo: true, repeat: 7, repeatDelay: .4 }, .5 + k * .3); }
    const tt = K.V.text || '', fs = Math.min(W * .84 / Math.max(4, [...tt].length), (portrait ? 80 : 76) * S), e = K.el('sf-t', tt, { top: cy + R * 1.5 + 'px', fontSize: fs + 'px' });
    tl.fromTo(e, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: Math.min(2, [...tt].length * .12), ease: 'none' }, 2.0);
    tl.to(e, { opacity: .75, duration: .09, yoyo: true, repeat: 15 }, 2.0);
""",
    dur=lambda d: 6.2,
    examples={"light": {"text": "在黑暗里，也要自己发光", "shape": "fish"}},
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
