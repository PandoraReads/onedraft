#!/usr/bin/env python3
"""对标拆解 的版式模式（12-05）：给 4 个已有版式各加一个新模式，来自对标拆解。
只取对标视频的「做什么」，代码为 OneDraft 原创实现。

  text-flash-cuts  mode=relay     大字飞入接力（M40）：第一个词从右上旋转飞入落定 → 甩出 → 下一个词原地放大
  sticker-slap     mode=brush     笔刷大字砸入（M41）：一个情绪词放大砸到人物头顶，砸下瞬间放射线 + 墨点
  cycle            mode=orbit     飞轮圆环逐词（M42）：蓝色圆环绕人画出，便签沿环转，右上逐词弹出
  chapter-bar      mode=progress  顶部章节进度条（M43）：段宽按章节时长分，蓝色进度随时间从左往右填

做法（不重写原版式）：在现有 template.html 里「插入」两段，原有代码一行不动：
  1. </style> 前插入 /* dbs12-modes:start */ … /* dbs12-modes:end */ 样式；
  2. 时间线声明那一行之后插入 // dbs12-modes:start … // dbs12-modes:end：命中模式就画新模式并 return，否则走原代码。
  新变量（mode / tone / burst / hold / durations）不写进变量声明，当「隐藏开关」用：ink.js 用全部声明变量算随机种子，
  多声明一个就会让原版的手绘抖动变样。不传 mode = 原版，渲染结果和改之前逐像素一致。各模式的变量见下面 MODES[...]["vars"]。
时长：render_motion.duration_for 开头先查这里的 MODES（命中 layout + mode 才用）。
可重复运行：会先去掉上次插入的块再插。注意：重跑原批次脚本（_gen_batch3 / 10 / 11 / 15）会把模板整页重写、冲掉这些模式，重跑后要再跑一次本脚本。
绿幕规则：新模式在绿幕上不叠半透明层（显隐用 set，不做透明度渐变），颜色不用接近 #00FF00 的绿。
运行：python3 motion/tools/_gen_bd_dbs12.py
"""
import json, pathlib, re

T = pathlib.Path(__file__).resolve().parents[1] / "templates"
MARK_CSS = ("  /* dbs12-modes:start */", "  /* dbs12-modes:end */")
MARK_JS = ("    // dbs12-modes:start", "    // dbs12-modes:end")
TL_LINE = "    const tl = gsap.timeline({ paused: true }); tl.set({}, {}, __DUR__);"


TAG = "（dbs12）"


def V(i, label, default):
    return {"id": i, "type": "string", "label": label + TAG, "default": default if isinstance(default, str) else json.dumps(default, ensure_ascii=False)}


def _l(d, k):
    v = d.get(k)
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: v = []
    return v if isinstance(v, list) else []


def _f(d, k, dv):
    try: return float(d.get(k) or dv)
    except Exception: return dv


def _progress_dur(d):
    ch, ds = _l(d, "chapters"), _l(d, "durations")
    try: ds = [float(x) for x in ds]
    except Exception: ds = []
    if ch and len(ds) == len(ch) and all(x > 0 for x in ds): return round(sum(ds), 2)
    return round(2.0 * max(1, len(ch)), 2)


CSS = """  .d12-w { position: absolute; font-weight: 900; white-space: nowrap; line-height: 1; paint-order: stroke fill; }
  .d12-brush { position: absolute; font-family: 'LXGW WenKai', var(--font-hand); font-weight: 700; white-space: nowrap; line-height: 1; paint-order: stroke fill; }
  .d12-note { position: absolute; border-radius: 10%; }
  .d12-box { position: absolute; }
  .d12-seg { position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; font-weight: 700; line-height: 1.05; white-space: nowrap; overflow: hidden; }"""

DONE = "      window.__timelines = window.__timelines || {}; window.__timelines['root'] = tl; return;"

MODES = {
    # ------------------------------------------------------------ M40 大字飞入接力
    "text-flash-cuts": {"relay": dict(
        label="大字飞入接力（M40）",
        vars=[],
        js="""
    if ((K.V.mode || '') === 'relay') {
      // 大字飞入接力：偶数个词从右上旋转飞入、落定、再甩出；奇数个词在原地由小放大。最后一个词停住。
      const ws = (K.parse(K.V.words) || []).map(String).slice(0, 6), hold = Math.max(.45, parseFloat(K.V.hold) || .55);
      const onG = (K.V.bg || 'paper') === 'green', fill = onG ? '#FFB21E' : (C('--title-ink') || C('--ink'));
      const spots = portrait ? [[.62, .17], [.5, .4], [.38, .2], [.5, .58]] : [[.66, .22], [.5, .46], [.34, .24], [.5, .64]];
      let t = .15;
      ws.forEach((w, i) => {
        const [sx, sy] = spots[i % spots.length], last = i === ws.length - 1;
        const fs = Math.min(W * .8 / Math.max(2, [...w].length), (portrait ? 200 : 210) * S);
        const e = K.el('d12-w', w, { fontSize: fs + 'px', color: fill });
        if (onG) e.style.webkitTextStroke = fs * .08 + 'px #151515';
        e.style.left = W * sx - e.offsetWidth / 2 + 'px'; e.style.top = H * sy - e.offsetHeight / 2 + 'px';
        tl.set(e, { visibility: 'hidden' }, 0); tl.set(e, { visibility: 'visible' }, t);
        if (i % 2 === 0) tl.fromTo(e, { x: W * .5, y: -H * .2, rotation: 30, scale: 1.5 }, { x: 0, y: 0, rotation: -4, scale: 1, duration: .32, ease: 'back.out(1.6)' }, t);
        else tl.fromTo(e, { scale: .2 }, { scale: 1, duration: .35, ease: 'back.out(1.8)' }, t);
        tl.to(e, { scale: i % 2 === 0 ? 1.03 : 1.06, duration: hold, ease: 'none' }, t + .35);
        if (!last) { tl.to(e, { x: W * .55, y: -H * .25, rotation: 26, duration: .2, ease: 'power2.in' }, t + .35 + hold); tl.set(e, { visibility: 'hidden' }, t + .57 + hold); }
        t += .47 + hold;
      });
""" + DONE + """
    }""",
        dur=lambda d: round(.15 + max(1, len(_l(d, "words")[:6])) * (.47 + max(.45, _f(d, "hold", .55))) + .8, 2),
        examples={"relay": {"mode": "relay", "words": ["24小时", "600小时"], "hold": "0.6", "bg": "green"},
                  "relay-paper": {"mode": "relay", "words": ["一天", "一个月", "一暑假"], "hold": "0.5", "bg": "paper"}},
    )},
    # ------------------------------------------------------------ M41 笔刷大字砸入
    "sticker-slap": {"brush": dict(
        label="笔刷大字砸入（M41）",
        vars=[V("tone", "brush 模式：字色 red / yellow", "red"),
              V("burst", "brush 模式：砸下时放射线 1 / 0", "1"),
              V("hold", "brush 模式：砸下后停几秒", "1.6")],
        js="""
    if ((K.V.mode || '') === 'brush') {
      // 笔刷大字砸入：center 里的词从 2.6 倍砸到头顶位置，压扁回弹 + 抖两下；砸下瞬间放射线一闪，旁边留几个墨点。
      const w = String(K.V.center || ''), n = Math.max(2, [...w].length), hold = Math.max(.5, parseFloat(K.V.hold) || 1.6);
      const col = K.V.tone === 'yellow' ? '#FFB21E' : (C('--pen-red') || '#E5484D');
      const fs = Math.min(W * .84 / n, (portrait ? 280 : 250) * S);
      const e = K.el('d12-brush', w, { fontSize: fs + 'px', color: col, transformOrigin: '50% 60%' });
      e.style.webkitTextStroke = fs * .07 + 'px #151515';
      const ex = (W - e.offsetWidth) / 2, ey = H * (portrait ? .1 : .07); e.style.left = ex + 'px'; e.style.top = ey + 'px';
      const cx = ex + e.offsetWidth / 2, cy = ey + e.offsetHeight / 2, t0 = .2, hit = t0 + .16;
      tl.set(e, { visibility: 'hidden' }, 0); tl.set(e, { visibility: 'visible' }, t0);
      tl.fromTo(e, { scale: 2.6, rotation: -18 }, { scale: 1, rotation: -6, duration: .16, ease: 'power4.in' }, t0);
      tl.to(e, { scaleX: 1.1, scaleY: .88, duration: .05, yoyo: true, repeat: 1 }, hit);
      tl.to(e, { x: 9 * S, duration: .035, yoyo: true, repeat: 3 }, hit + .1);
      if ((K.V.burst || '1') !== '0') {
        const rx = e.offsetWidth * .56, ry = e.offsetHeight * .62;
        for (let k = 0; k < 10; k++) {
          const a = k / 10 * Math.PI * 2 + .2, c = Math.cos(a), s = Math.sin(a);
          const p = K.drawable(K.path(`M ${cx + c * rx} ${cy + s * ry} L ${cx + c * (rx + 70 * S)} ${cy + s * (ry + 70 * S)}`, col, 9 * S));
          tl.set(p, { visibility: 'hidden' }, 0); tl.set(p, { visibility: 'visible' }, hit);
          tl.to(p, { strokeDashoffset: 0, duration: .12, ease: 'power2.out' }, hit); tl.set(p, { visibility: 'hidden' }, hit + .3);
        }
      }
      for (let k = 0; k < 5; k++) {
        const a = K.rnd() * Math.PI * 2, r = (10 + K.rnd() * 16) * S, dx = Math.cos(a) * e.offsetWidth * (.5 + K.rnd() * .12), dy = Math.sin(a) * e.offsetHeight * (.55 + K.rnd() * .15);
        const dot = K.path(K.roughEllipse(cx + dx, cy + dy, r, r * .8, 2 * S), null, 0, col);
        tl.set(dot, { visibility: 'hidden' }, 0); tl.set(dot, { visibility: 'visible' }, hit + .02);
      }
""" + DONE + """
    }""",
        dur=lambda d: round(.2 + .3 + max(.5, _f(d, "hold", 1.6)) + .2, 2),
        examples={"brush": {"mode": "brush", "center": "凭啥", "tone": "red", "burst": "1", "hold": "1.6", "bg": "green"},
                  "brush-yellow": {"mode": "brush", "center": "困局", "tone": "yellow", "burst": "0", "hold": "1.2", "bg": "green"}},
    )},
    # ------------------------------------------------------------ M42 飞轮圆环逐词
    "cycle": {"orbit": dict(
        label="飞轮圆环逐词（M42）",
        vars=[],
        js="""
    if ((K.V.mode || '') === 'orbit') {
      // 飞轮圆环逐词：圆环绕人物画出（中间留给口播的人），四个黄色节点弹出，两张便签沿环一直转；右上逐词弹出 steps；最后亮环再描一圈。
      const st = (K.parse(K.V.steps) || []).map(String).slice(0, 6), n = st.length;
      const cx = W / 2, cy = H * (portrait ? .52 : .54), R = Math.min(W * (portrait ? .42 : .25), H * .36), sw = (portrait ? 34 : 28) * S;
      const blue = '#1F4E9C', bright = '#4C8DFF', gold = '#FFB21E', ink = '#151515';
      const circ = `M ${cx} ${cy - R} A ${R} ${R} 0 1 1 ${cx - .01} ${cy - R}`;
      const ring = K.drawable(K.path(circ, blue, sw));
      tl.to(ring, { strokeDashoffset: 0, duration: .6, ease: 'power2.inOut' }, .1);
      for (let k = 0; k < 4; k++) {
        const a = -Math.PI / 2 + k * Math.PI / 2, x = cx + Math.cos(a) * R, y = cy + Math.sin(a) * R, r = sw * .62;
        const nd = K.path(K.roughEllipse(x, y, r, r, 0), ink, 3 * S, gold);
        tl.fromTo(nd, { scale: 0, svgOrigin: `${x} ${y}` }, { scale: 1, duration: .25, ease: 'back.out(2.5)' }, .45 + k * .07);
      }
      const t1 = 1.0, END = t1 + n * .45 + .5, nsz = (portrait ? 70 : 58) * S;
      const notes = [0, 1].map(() => K.el('d12-note', null, { width: nsz + 'px', height: nsz * .82 + 'px', background: '#FFE08A', border: 3 * S + 'px solid ' + ink }));
      notes.forEach(e => { tl.set(e, { visibility: 'hidden' }, 0); tl.set(e, { visibility: 'visible' }, .6); });
      const o = { a: 0 }, place = () => notes.forEach((e, k) => { const a = -Math.PI / 2 + o.a * Math.PI * 2 + k * Math.PI;
        e.style.left = cx + Math.cos(a) * R - nsz / 2 + 'px'; e.style.top = cy + Math.sin(a) * R - nsz * .41 + 'px'; e.style.transform = `rotate(${(a * 57.3 * .15).toFixed(1)}deg)`; });
      place(); tl.to(o, { a: 1.5, duration: END + 1.6 - .6, ease: 'none', onUpdate: place }, .6);
      const wfs = (portrait ? 124 : 96) * S, lh = wfs * 1.14, y0 = portrait ? H * .17 : H * .1, xr = W * (portrait ? .94 : .8);
      st.forEach((s, i) => {
        const e = K.el('d12-w', s, { fontSize: wfs + 'px', color: gold, transformOrigin: '100% 50%' });
        e.style.webkitTextStroke = wfs * .08 + 'px ' + ink;
        e.style.left = xr - e.offsetWidth + 'px'; e.style.top = y0 + i * lh + 'px';
        const t = t1 + i * .45; tl.set(e, { visibility: 'hidden' }, 0); tl.set(e, { visibility: 'visible' }, t);
        tl.fromTo(e, { scale: 0, rotation: -8 }, { scale: 1, rotation: 0, duration: .28, ease: 'back.out(2.4)' }, t);
      });
      const ring2 = K.drawable(K.path(circ, bright, sw * .45));
      tl.to(ring2, { strokeDashoffset: 0, duration: .5, ease: 'power1.inOut' }, END - .5);
      tl.to(ring, { attr: { 'stroke-width': sw * 1.25 }, duration: .15, yoyo: true, repeat: 1 }, END - .5);
""" + DONE + """
    }""",
        dur=lambda d: round(1.0 + len(_l(d, "steps")[:6]) * .45 + .5 + 1.6, 2),
        examples={"orbit": {"mode": "orbit", "steps": ["开创", "定方向", "监督", "验收"], "bg": "green"},
                  "orbit-paper": {"mode": "orbit", "steps": ["输入", "整理", "输出"], "bg": "paper"}},
    )},
    # ------------------------------------------------------------ M43 顶部章节进度条
    "chapter-bar": {"progress": dict(
        label="顶部章节进度条（M43）",
        vars=[V("durations", "progress 模式：每章秒数 JSON，和 chapters 一一对应（空 = 每章 2 秒）；进度条按它分段、总时长 = 各章之和", [])],
        js="""
    if ((K.V.mode || '') === 'progress') {
      // 顶部章节进度条：全宽一条，段宽按章节时长分；蓝色进度随时间从左往右匀速填满；进到哪章，那章标签变白加粗。全部不透明（可叠绿幕）。
      const ch = (K.parse(K.V.chapters) || []).map(String), n = Math.max(1, ch.length);
      let ds = (K.parse(K.V.durations) || []).map(Number); if (ds.length !== ch.length || ds.some(x => !(x > 0))) ds = ch.map(() => 2);
      const tot = ds.reduce((a, b) => a + b, 0) || 2, h = (portrait ? 70 : 56) * S, y = H * (portrait ? .075 : .035), line = Math.max(2, 2 * S);
      const base = '#1B2233', fillc = '#2F5BD3', edge = '#E8ECF5', dim = '#AEB8CF';
      K.el('d12-box', null, { left: 0, top: y + 'px', width: W + 'px', height: h + 'px', background: base });
      const fill = K.el('d12-box', null, { left: 0, top: y + 'px', width: W + 'px', height: h + 'px', background: fillc, transformOrigin: '0 50%' });
      tl.fromTo(fill, { scaleX: 0 }, { scaleX: 1, duration: tot, ease: 'none' }, 0);
      K.el('d12-box', null, { left: 0, top: y - line + 'px', width: W + 'px', height: line + 'px', background: edge });
      K.el('d12-box', null, { left: 0, top: y + h + 'px', width: W + 'px', height: line + 'px', background: edge });
      let acc = 0;
      ch.forEach((name, i) => {
        const x = W * acc / tot, w = W * ds[i] / tot, len = [...name].length;
        if (i) K.el('d12-box', null, { left: x - line / 2 + 'px', top: y + 'px', width: line + 'px', height: h + 'px', background: edge });
        const e = K.el('d12-seg', null, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px', color: dim });
        let fs = Math.min(h * .44, (w - 10 * S) / Math.max(1, len)), lines = [name];
        if (fs < h * .3 && len > 2) { const half = Math.ceil(len / 2), cs = [...name]; const f2 = Math.min(h * .36, (w - 6 * S) / half);
          if (f2 > fs) { fs = f2; lines = [cs.slice(0, half).join(''), cs.slice(half).join('')]; } }
        if (fs < h * .2 && len > 1) { fs = Math.min(w * .62, h * .92 / len); e.style.writingMode = 'vertical-rl'; lines = [name]; }
        lines.forEach(s => { const d = document.createElement('div'); d.textContent = s; e.appendChild(d); }); e.style.fontSize = fs + 'px';
        const t0 = acc, t1 = acc + ds[i];
        tl.set(e, { color: '#FFFFFF', fontWeight: 900 }, t0); if (i < n - 1) tl.set(e, { color: dim, fontWeight: 700 }, t1);
        acc += ds[i];
      });
""" + DONE + """
    }""",
        dur=lambda d: _progress_dur(d),
        examples={"progress": {"mode": "progress", "chapters": ["效率差距", "默认能力", "派活方式", "飞轮四件事", "工作站标准", "FloatBoat实测", "质量与复用", "结尾"],
                                      "durations": [16, 32, 47, 6, 21, 69, 16, 21], "bg": "green"},
                  "progress-short": {"mode": "progress", "chapters": ["开场", "怎么做", "实测", "结尾"], "durations": [2, 3, 3, 2], "bg": "green"}},
    )},
}

MODE_LABEL = {name: "模式：空 = 原版；" + "；".join(f"{m} = {d['label']}" for m, d in ms.items()) for name, ms in MODES.items()}


def _strip(html, a, b):
    i = html.find(a)
    if i < 0: return html
    j = html.find(b, i)
    if j < 0: raise SystemExit(f"找到开始标记却没有结束标记：{a}")
    return html[:i] + html[j + len(b) + 1:]   # 连同结束标记后的换行


def patch(name):
    p = T / name / "template.html"; html = p.read_text(encoding="utf-8")
    html = _strip(_strip(html, MARK_CSS[0], MARK_CSS[1]), MARK_JS[0], MARK_JS[1])
    ms = MODES[name]
    # 1. 变量声明：不追加（ink.js 用全部声明变量算随机种子，多声明一个就会让原版的手绘抖动变样）。
    #    新变量走「隐藏开关」：layout_catalog 会自动列出；说明见本文件 MODES 和 examples/*.json。
    #    早先版本若追加过（label 以 TAG 结尾）就去掉。
    m = re.search(r"data-composition-variables='(.*?)'>", html, re.S)
    raw = m.group(1); decl = json.loads(raw.replace("&#39;", "'"))
    keep = [v for v in decl if not v.get("label", "").endswith(TAG)]
    if len(keep) != len(decl):
        style = "indent" if raw.startswith("[\n") else "flat"
        ser = (lambda L: json.dumps(L, ensure_ascii=False, indent=1)) if style == "indent" else (lambda L: json.dumps(L, ensure_ascii=False))
        html = html[:m.start(1)] + ser(keep).replace("'", "&#39;") + html[m.end(1):]
    # 2. 样式
    if html.count("</style>") != 1: raise SystemExit(f"{name}：</style> 不是正好 1 处，停下")
    html = html.replace("</style>", f"{MARK_CSS[0]}\n{CSS}\n{MARK_CSS[1]}\n</style>")
    # 3. 脚本：时间线那一行之后
    if html.count(TL_LINE + "\n") != 1: raise SystemExit(f"{name}：找不到时间线那一行（或不止 1 处），停下")
    js = "".join(d["js"] for d in ms.values())
    html = html.replace(TL_LINE + "\n", f"{TL_LINE}\n{MARK_JS[0]}{js}\n{MARK_JS[1]}\n")
    p.write_text(html, encoding="utf-8")
    for d in ms.values():
        for ex, data in d["examples"].items():
            (T / name / "examples" / f"{ex}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def main():
    for name in MODES: patch(name)
    print("写好", sum(len(v) for v in MODES.values()), "个模式：", "、".join(f"{n} mode={m}（{d['label']}）" for n, ms in MODES.items() for m, d in ms.items()))


if __name__ == "__main__":
    main()
