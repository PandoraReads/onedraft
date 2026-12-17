#!/usr/bin/env python3
"""第八批版式（12-04）：3 个，来自对标拆解（M24 一镜到底画布、M25 斜贴胶带大字、M26 满屏色块转场）。
只取对标视频的「做什么」，代码为 OneDraft 原创实现。
运行：python3 motion/tools/_gen_batch8.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")

# ---------------------------------------------------------------- 1 一镜到底画布（M24）
L["camera-journey"] = dict(
    label="一镜到底", ref="对标拆解：所有画面摆在一张大画布上，红线串联，镜头沿线推移",
    vars=V(("scenes", "画面 JSON：[{kind: title|text|wave|steps|cards, text, sub?, items?}]", [
               {"kind": "title", "text": "AI 剪辑"},
               {"kind": "wave", "text": "这段需要动效"},
               {"kind": "cards", "text": "可以怎么动？", "items": ["文字弹入", "镜头推近", "图形生长"]},
               {"kind": "steps", "text": "交给 AI 设计", "items": ["文案", "分镜", "动画"]}]),
           ("hold", "每个画面停几秒", "1.8"),
           ("thread", "红线串联：on / off", "on"),
           BG),
    css="""  #world { position: absolute; left: 0; top: 0; transform-origin: 0 0; }
  #world svg { position: absolute; left: 0; top: 0; overflow: visible; }
  .cj-card { position: absolute; background: var(--card); border: 2px solid var(--card-stroke, var(--ink)); border-radius: calc(var(--radius, 14) * 1px);
    box-shadow: 0 calc(var(--shadow-offset, 9) * 1.4px) calc(var(--shadow-offset, 9) * 3px) rgba(80, 40, 20, .16); overflow: hidden; }
  .cj-cn { position: absolute; width: 1.1em; height: 1.1em; border-color: var(--ink); border-style: solid; border-width: 0; opacity: .7; }
  .cj-big { position: absolute; left: 0; right: 0; text-align: center; font-weight: 900; color: var(--title-ink, var(--ink)); white-space: nowrap; line-height: 1; }
  .cj-tape { position: absolute; background: var(--marker); opacity: var(--marker-alpha, .9); transform-origin: 0 50%; }
  .cj-txt { position: absolute; font-weight: 900; color: var(--title-ink, var(--ink)); white-space: nowrap; }
  .cj-sub { position: absolute; color: var(--ink-soft); font-weight: 700; white-space: nowrap; }
  .cj-bar { position: absolute; bottom: 0; background: var(--pen-red); border-radius: 3px; transform-origin: 50% 100%; }
  .cj-mini { position: absolute; background: var(--paper); border: 2px solid var(--card-stroke, var(--ink)); border-radius: 10px; display: flex; align-items: flex-end; justify-content: center; font-weight: 800; color: var(--ink); box-shadow: 0 8px 20px rgba(80, 40, 20, .14); }
  .cj-mini i { position: absolute; left: 12%; right: 12%; top: 18%; height: 34%; background: var(--marker); opacity: .75; rotate: -5deg; border-radius: 2px; }
  .cj-chip { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; border-radius: .4em; white-space: nowrap; background: var(--paper); border: 2px solid var(--card-stroke, var(--ink)); color: var(--ink); }
  .cj-chip.last { background: var(--accent-fill, var(--pen-red)); color: var(--on-accent, #fff); border-color: transparent; }""",
    js="""
    const sc = (K.parse(K.V.scenes) || []).map(s => typeof s === 'string' ? { kind: 'text', text: s } : s);
    const n = Math.max(1, sc.length), hold = Math.max(.8, parseFloat(K.V.hold) || 1.8), move = 1.1;
    const red = C('--pen-red'), ink = C('--ink');
    const world = K.el('', null, null); world.id = 'world';
    const cw = portrait ? W * .86 : W * .7, ch = portrait ? H * .4 : H * .68;
    // 画面沿之字形摆开，略微倾斜
    const P = sc.map((_, i) => portrait ? { x: W * .1 + (i % 2 ? W * .16 : -W * .02), y: i * H * .52, r: i % 2 ? 1.5 : -1.5 }
                                        : { x: i * W * .74, y: (i % 2 ? H * .34 : 0) + (i % 3 === 2 ? -H * .1 : 0), r: i % 2 ? 1.6 : -1.2 });
    const NS = 'http://www.w3.org/2000/svg', svg = document.createElementNS(NS, 'svg'); world.appendChild(svg);
    const ctr = i => [P[i].x + cw / 2, P[i].y + ch / 2];
    // 红线：穿过每张卡的右下角 → 下一张卡的左上角，带弧度
    const threads = [];
    if ((K.V.thread || 'on') !== 'off') for (let i = 0; i < n - 1; i++) {
      const a = [P[i].x + cw * .96, P[i].y + ch * .82], b = [P[i + 1].x + cw * .04, P[i + 1].y + ch * .18];
      const mx = (a[0] + b[0]) / 2, d = `M ${a[0]} ${a[1]} C ${mx} ${a[1] + (portrait ? 160 : 220) * S}, ${mx} ${b[1] - (portrait ? 160 : 220) * S}, ${b[0]} ${b[1]}`;
      const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d); p.setAttribute('fill', 'none'); p.setAttribute('stroke', red); p.setAttribute('stroke-width', 3 * S);
      p.setAttribute('stroke-linecap', 'round'); svg.appendChild(p); const len = p.getTotalLength(); p.style.strokeDasharray = `${len} ${len + 20}`; p.style.strokeDashoffset = len; threads.push(p);
      for (const q of [a, b]) { const c = document.createElementNS(NS, 'circle'); c.setAttribute('cx', q[0]); c.setAttribute('cy', q[1]); c.setAttribute('r', 6 * S); c.setAttribute('fill', red); svg.appendChild(c); }
    }
    // 镜头
    const cam = { x: ctr(0)[0], y: ctr(0)[1], s: 1.35 };
    const apply = () => { world.style.transform = `translate(${W / 2 - cam.x * cam.s}px, ${H / 2 - cam.y * cam.s}px) scale(${cam.s})`; }; apply();
    const fs = Math.min(cw, ch * 1.6) / 1080 * 1.15;   // 卡内字号基准
    let t = .2;
    tl.to(cam, { s: 1, duration: .9, ease: 'power2.out', onUpdate: apply }, t);
    sc.forEach((s, i) => {
      const card = K.el('cj-card', null, { left: P[i].x + 'px', top: P[i].y + 'px', width: cw + 'px', height: ch + 'px', transform: `rotate(${P[i].r}deg)` }, world);
      const cl = 46 * fs * 1.6;
      [['left', 'top'], ['right', 'top'], ['left', 'bottom'], ['right', 'bottom']].forEach(([h, v]) => { const c = K.el('cj-cn', null, { [h]: cl * .5 + 'px', [v]: cl * .5 + 'px', fontSize: cl + 'px', ['border' + h[0].toUpperCase() + h.slice(1) + 'Width']: 2.5 * S + 'px', ['border' + v[0].toUpperCase() + v.slice(1) + 'Width']: 2.5 * S + 'px' }, card); });
      const at = i === 0 ? .15 : t;            // 画面开始出现内容的时间
      const k = s.kind || 'text';
      if (k === 'title') {
        const bf = Math.min(ch * .42, cw / Math.max(2, [...(s.text || '')].length * .95));
        const tape = K.el('cj-tape', null, { left: cw * .14 + 'px', width: cw * .72 + 'px', top: ch * .5 - bf * .32 + 'px', height: bf * .62 + 'px', transform: 'rotate(-5deg)' }, card);
        const big = K.el('cj-big', s.text || '', { top: ch * .5 - bf * .55 + 'px', fontSize: bf + 'px' }, card);
        tl.fromTo(tape, { scaleX: 0 }, { scaleX: 1, duration: .4, ease: 'power2.out' }, at);
        tl.fromTo(big, { opacity: 0, scale: 1.18 }, { opacity: 1, scale: 1, duration: .4, ease: 'power3.out' }, at + .15);
        if (s.sub) { const sb = K.el('cj-sub', s.sub, { left: 0, right: 0, textAlign: 'center', top: ch * .78 + 'px', fontSize: 44 * fs * 1.6 + 'px' }, card); tl.fromTo(sb, { opacity: 0 }, { opacity: 1, duration: .3 }, at + .5); }
      } else {
        const tf = Math.min(84 * fs * 1.6, cw * .8 / Math.max(4, [...(s.text || '')].length));
        const tx = K.el('cj-txt', s.text || '', { left: cw * .1 + 'px', top: ch * .14 + 'px', fontSize: tf + 'px' }, card);
        tl.fromTo(tx, { opacity: 0, x: -20 * S }, { opacity: 1, x: 0, duration: .35 }, at);
        const items = s.items || [];
        if (k === 'wave') {
          const nb = 44, bw = cw * .8 / nb, by = ch * .8;
          for (let b = 0; b < nb; b++) { const hgt = ch * (.06 + .3 * Math.abs(Math.sin(b * 1.7) * Math.cos(b * .45)));
            const bar = K.el('cj-bar', null, { left: cw * .1 + b * bw + 'px', width: bw * .55 + 'px', height: hgt + 'px', top: by - hgt + 'px' }, card);
            tl.fromTo(bar, { scaleY: .05 }, { scaleY: 1, duration: .3, ease: 'back.out(2)' }, at + .2 + b * .012);
            tl.to(bar, { scaleY: .45, duration: .22, yoyo: true, repeat: Math.max(1, Math.floor(hold / .44)), ease: 'sine.inOut' }, at + .55 + (b % 5) * .04); }
        } else if (k === 'cards') {
          const m = Math.max(1, Math.min(3, items.length)), mw = cw * .29, mh = mw * .66;
          items.slice(0, 3).forEach((it, j) => { const x = cw * .07 + j * mw * .98, y = ch * .5 + (j % 2) * mh * .12, r = [-6, 4, -3][j];
            const mi = K.el('cj-mini', it, { left: x + 'px', top: y + 'px', width: mw + 'px', height: mh + 'px', fontSize: Math.min(46 * fs * 1.6, mw / Math.max(3, [...it].length) * .85) + 'px', paddingBottom: mh * .1 + 'px', boxSizing: 'border-box' }, card);
            mi.appendChild(document.createElement('i'));
            tl.fromTo(mi, { opacity: 0, x: cw * .25, rotation: r + 18 }, { opacity: 1, x: 0, rotation: r, duration: .45, ease: 'power3.out' }, at + .3 + j * .22); });
        } else if (k === 'steps') {
          const m = Math.max(1, items.length), gw = cw * .84, w1 = gw / (m * 1.3), y = ch * .52;
          items.forEach((it, j) => { const x = cw * .08 + j * w1 * 1.3;
            const c = K.el('cj-chip' + (j === m - 1 ? ' last' : ''), it, { left: x + 'px', top: y + 'px', width: w1 + 'px', height: w1 * .48 + 'px', fontSize: Math.min(64 * fs * 1.6, w1 / Math.max(2, [...it].length) * .75) + 'px' }, card);
            tl.fromTo(c, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .3, ease: 'back.out(2)' }, at + .3 + j * .3);
            if (j < m - 1) { const ar = K.el('cj-sub', '→', { left: x + w1 + w1 * .04 + 'px', top: y + w1 * .07 + 'px', fontSize: w1 * .22 + 'px' }, card); tl.fromTo(ar, { opacity: 0 }, { opacity: 1, duration: .2 }, at + .45 + j * .3); } });
        }
        if (s.sub) { const sb = K.el('cj-sub', s.sub, { left: cw * .1 + 'px', top: ch * .2 + tf * 1.35 + 'px', fontSize: 40 * fs * 1.6 + 'px' }, card); tl.fromTo(sb, { opacity: 0 }, { opacity: 1, duration: .3 }, at + .25); }
      }
      if (i === 0) t = .2 + .9 + hold; else t += hold;
      if (i < n - 1) {           // 沿红线推到下一张：先拉远再推近
        const [nx, ny] = ctr(i + 1);
        if (threads[i]) tl.to(threads[i], { strokeDashoffset: 0, duration: move * .8, ease: 'power1.inOut' }, t - .1);
        tl.to(cam, { x: nx, y: ny, duration: move, ease: 'power2.inOut', onUpdate: apply }, t);
        tl.to(cam, { s: .7, duration: move / 2, ease: 'power1.out', onUpdate: apply }, t);
        tl.to(cam, { s: 1, duration: move / 2, ease: 'power1.in', onUpdate: apply }, t + move / 2);
        t += move;
      }
    });
""",
    dur=lambda d: round(0.2 + 0.9 + len(d["scenes"]) * max(0.8, float(d.get("hold") or 1.8)) + (len(d["scenes"]) - 1) * 1.1 + 0.4, 2),
    examples={"ai-edit": {"scenes": [{"kind": "title", "text": "AI 剪辑"}, {"kind": "wave", "text": "这段需要动效"},
                                     {"kind": "cards", "text": "可以怎么动？", "items": ["文字弹入", "镜头推近", "图形生长"]},
                                     {"kind": "steps", "text": "交给 AI 设计", "items": ["文案", "分镜", "动画"]}], "hold": "1.8"}},
)

# ---------------------------------------------------------------- 2 斜贴胶带大字（M25）
L["tape-title"] = dict(
    label="胶带大字", ref="对标拆解：超粗大字压在倾斜胶带上 + 红色细线划过",
    vars=V(("kicker", "上方小字（可空）", "这期只讲一件事"), ("text", "大字（建议 2–8 个字）", "AI 剪辑"),
           ("sub", "下方一句（可空）", "动效包装怎么做"), ("tilt", "胶带倾斜角度", "-5"), BG),
    css="""  .tt-tape { position: absolute; background: var(--marker); opacity: var(--marker-alpha, .9); transform-origin: 0 50%; }
  .tt-big { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; color: var(--title-ink, var(--ink)); white-space: nowrap; line-height: 1; }
  .tt-k { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; letter-spacing: .2em; color: var(--ink-soft); white-space: nowrap; }
  .tt-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 800; color: var(--ink); white-space: nowrap; }
  .tt-plus { position: absolute; color: var(--ink); opacity: .45; font-weight: 300; line-height: 1; }""",
    js="""
    const txt = K.V.text || '', nch = Math.max(2, [...txt].length), tilt = parseFloat(K.V.tilt || '-5');
    const bf = Math.min((portrait ? 260 : 300) * S, W * .84 / (nch * .98)), cy = H * (portrait ? .46 : .5);
    const big = K.el('tt-big', txt, { top: cy - bf * .55 + 'px', fontSize: bf + 'px' });
    const bw = Math.min(W * .9, big.firstChild ? bf * nch * 1.02 : W * .6);
    const tape = K.el('tt-tape', null, { left: (W - bw * 1.1) / 2 + 'px', width: bw * 1.1 + 'px', top: cy - bf * .26 + 'px', height: bf * .6 + 'px', transform: `rotate(${tilt}deg)` });
    tape.parentNode.insertBefore(tape, big);
    tl.fromTo(tape, { scaleX: 0 }, { scaleX: 1, duration: .45, ease: 'power3.out' }, .25);
    tl.fromTo(big, { opacity: 0, y: -40 * S, scale: 1.12 }, { opacity: 1, y: 0, scale: 1, duration: .45, ease: 'back.out(1.6)' }, .45);
    // 红色细线：从左下划一道弧，绕过大字右上角
    const x0 = W / 2 - bw * .62, x1 = W / 2 + bw * .6, y0 = cy + bf * .5, y1 = cy - bf * .55;
    const sw = K.drawable(K.path(`M ${x0} ${y0} C ${W / 2 - bw * .1} ${cy + bf * .75}, ${x1 + bf * .25} ${cy + bf * .1}, ${x1} ${y1} C ${x1 - bf * .1} ${y1 - bf * .2}, ${x1 - bf * .35} ${y1 - bf * .05}, ${x1 - bf * .2} ${y1 + bf * .12}`, C('--pen-red'), 3.2 * S));
    tl.to(sw, { strokeDashoffset: 0, duration: .7, ease: 'power2.inOut' }, .85);
    // 十字标
    [[.14, .2], [.86, .74], [.2, .8]].forEach(([fx, fy], k) => { const p = K.el('tt-plus', '+', { left: W * fx + 'px', top: H * fy + 'px', fontSize: 54 * S + 'px' });
      tl.fromTo(p, { opacity: 0, rotation: -90 }, { opacity: .45, rotation: 0, duration: .4 }, .6 + k * .1); });
    if (K.V.kicker) { const k = K.el('tt-k', K.V.kicker, { top: cy - bf * .55 - (portrait ? 90 : 80) * S + 'px', fontSize: (portrait ? 40 : 36) * S + 'px' }); tl.fromTo(k, { opacity: 0 }, { opacity: 1, duration: .35 }, .2); }
    if (K.V.sub) { const s = K.el('tt-s', K.V.sub, { top: cy + bf * .62 + (portrait ? 60 : 50) * S + 'px', fontSize: (portrait ? 56 : 50) * S + 'px' }); tl.fromTo(s, { opacity: 0, y: 16 * S }, { opacity: 1, y: 0, duration: .4 }, 1.2); }
""",
    dur=lambda d: round(1.2 + (0.4 if d.get("sub") else 0) + 2.2, 2),
    examples={"ai-edit": {"kicker": "这期只讲一件事", "text": "AI 剪辑", "sub": "动效包装怎么做"}},
)

# ---------------------------------------------------------------- 3 满屏色块转场（M26）
L["color-wipe"] = dict(
    label="色块转场", ref="对标拆解：红色满屏卡 + 大白字，切出再切回",
    vars=V(("text", "大字", "Codex + Remotion"), ("sub", "下方小字（可空）", ""),
           ("color", "色块颜色（可空，默认风格包强调色）", ""), ("hold", "停留秒数", "1.0"), BG),
    css="""  .cw-blk { position: absolute; inset: 0; }
  .cw-t { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; white-space: nowrap; line-height: 1.05; color: var(--on-accent, #fff); }
  .cw-s { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 700; white-space: nowrap; color: var(--on-accent, #fff); opacity: .85; }""",
    js="""
    const col = K.V.color || C('--accent-fill') || C('--pen-red'), hold = Math.max(.4, parseFloat(K.V.hold) || 1.0);
    const blk = K.el('cw-blk', null, { background: col });
    const raw = K.V.text || '', parts = raw.split(/\\s*\\+\\s*/);
    const nch = [...raw].length, tf = Math.min((portrait ? 150 : 170) * S, W * .86 / Math.max(3, nch * .62));
    const t = K.el('cw-t', null, { top: H / 2 - tf * .6 + 'px', fontSize: tf + 'px' });
    const inner = document.createElement('span'); inner.style.display = 'inline-block'; t.appendChild(inner);
    parts.forEach((p, k) => { if (k) { const pl = document.createElement('span'); pl.textContent = ' ⊕ '; pl.style.fontSize = '.7em'; pl.style.verticalAlign = '.1em'; inner.appendChild(pl); }
      const sp = document.createElement('span'); sp.textContent = p; inner.appendChild(sp); });
    let f = tf; while (inner.offsetWidth > W * .88 && f > 50 * S) { f -= 4 * S; t.style.fontSize = f + 'px'; t.style.top = H / 2 - f * .6 + 'px'; }
    const s = K.V.sub ? K.el('cw-s', K.V.sub, { top: H / 2 + f * .65 + 'px', fontSize: (portrait ? 44 : 40) * S + 'px' }) : null;
    const line = K.drawable(K.path(`M ${-20 * S} ${H * .78} C ${W * .3} ${H * .6}, ${W * .6} ${H * .95}, ${W + 20 * S} ${H * .7}`, 'rgba(255,255,255,.55)', 2.5 * S));
    // 进：从左扫入；出：向右扫走
    tl.fromTo(blk, { clipPath: 'polygon(0 0, 0 0, -12% 100%, -12% 100%)' }, { clipPath: 'polygon(0 0, 112% 0, 100% 100%, -12% 100%)', duration: .4, ease: 'power3.inOut' }, 0);
    tl.fromTo(t, { opacity: 0, scale: 1.35 }, { opacity: 1, scale: 1, duration: .35, ease: 'power3.out' }, .25);
    tl.to(line, { strokeDashoffset: 0, duration: .6, ease: 'power1.inOut' }, .3);
    if (s) tl.fromTo(s, { opacity: 0 }, { opacity: .85, duration: .3 }, .45);
    const out = .4 + hold;
    tl.to([t, s, line].filter(Boolean), { opacity: 0, x: 60 * S, duration: .2 }, out);
    tl.to(blk, { clipPath: 'polygon(112% 0, 112% 0, 100% 100%, 100% 100%)', duration: .4, ease: 'power3.inOut' }, out + .05);
""",
    dur=lambda d: round(0.4 + max(0.4, float(d.get("hold") or 1.0)) + 0.5, 2),
    examples={"codex-remotion": {"text": "Codex + Remotion", "hold": "1.0", "bg": "green"},
              "new-section": {"text": "第二版", "sub": "加一镜到底", "hold": "1.0"}},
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
