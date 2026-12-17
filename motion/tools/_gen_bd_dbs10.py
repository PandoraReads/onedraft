#!/usr/bin/env python3
"""对标拆解 的版式（12-04 晚）：3 个，来自对标拆解（M35 取景框问题卡、M34 双大数字 + 图标、M37 剪报拼贴字母）。
只取对标视频的「做什么」，代码为 OneDraft 原创实现。
运行：python3 motion/tools/_gen_bd_dbs10.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
SANS = "'Noto Sans CJK SC', 'PingFang SC', 'Source Han Sans SC', sans-serif"

# ---------------------------------------------------------------- 1 取景框问题卡（M35）
L["frame-question"] = dict(
    label="取景框问题", ref="对标拆解：四角括号框住两行铺垫 + 一行黄色问题",
    vars=V(("lines", "铺垫行 JSON：[\"第一行\", \"第二行\"]（可空）", ["Claude：门槛最高", "风险也最高"]),
           ("question", "问题（强调色）", "为什么学长还要用它？"),
           ("side", "位置：right / center / left", "right"),
           ("hold", "全部出完后停几秒", "2.5"),
           ("bg", "背景：green（叠在口播上，默认）/ paper / white", "green")),
    css=f"""  .fq-line {{ position: absolute; font-family: {SANS}; font-weight: 700; color: #F2F2F2; white-space: nowrap; text-shadow: 0 2px 8px rgba(0,0,0,.45); }}
  .fq-q {{ position: absolute; font-family: {SANS}; font-weight: 900; color: var(--marker); white-space: nowrap; text-shadow: 0 2px 8px rgba(0,0,0,.45); }}
  .fq-cur {{ display: inline-block; width: .08em; height: 1em; margin-left: .12em; vertical-align: -.12em; background: currentColor; }}
  .fq-bg {{ position: absolute; background: rgba(10,10,10,.42); border-radius: 6px; opacity: 0; }}
  #root.bg-paper .fq-line, #root.bg-white .fq-line {{ color: var(--ink); text-shadow: none; }}
  #root.bg-paper .fq-q, #root.bg-white .fq-q {{ color: var(--accent-fill, var(--pen-red)); text-shadow: none; }}""",
    js="""
    const lines = (K.parse(K.V.lines) || []).map(String), q = K.V.question || '', side = K.V.side || 'right';
    const fs = (portrait ? 60 : 48) * S, qfs = fs * 1.15, lh = fs * 1.55, pad = fs * 1.1;
    const all = [...lines.map(s => [...s].length * fs), [...q].length * qfs * 1.02];
    const bw = Math.min(W * (portrait ? .86 : .5), Math.max(...all) + pad * 2.2), bh = pad * 2 + lines.length * lh + qfs * 1.3;
    const bx = side === 'left' ? W * .06 : side === 'center' ? (W - bw) / 2 : W * .94 - bw, by = portrait ? H * .3 : (H - bh) / 2 - H * .04;
    const onGreen = (K.V.bg || 'green') === 'green';
    // 绿幕上不加半透明底（会破坏抠绿），只靠文字阴影
    const col = onGreen ? '#F2F2F2' : C('--ink'), arm = Math.min(bw, bh) * .2, sw = 3.5 * S;
    const corners = [[bx, by, 1, 1], [bx + bw, by, -1, 1], [bx, by + bh, 1, -1], [bx + bw, by + bh, -1, -1]];
    corners.forEach(([x, y, dx, dy], k) => {
      const p = K.path(`M ${x + dx * arm} ${y} L ${x} ${y} L ${x} ${y + dy * arm}`, col, sw);
      tl.fromTo(p, { opacity: 0, x: -dx * bw * .25, y: -dy * bh * .25 }, { opacity: 1, x: 0, y: 0, duration: .35, ease: 'power3.out' }, .1 + k * .03);
    });
    let t = .5;
    lines.forEach((s, i) => {
      const e = K.el('fq-line', '', { left: bx + pad + 'px', top: by + pad + i * lh + 'px', fontSize: fs + 'px' });
      const ch = [...s], o = { n: 0 };
      tl.to(o, { n: ch.length, duration: ch.length * .045, ease: 'none', onUpdate: () => { e.textContent = ch.slice(0, Math.round(o.n)).join(''); } }, t);
      t += ch.length * .045 + .15;
    });
    const qe = K.el('fq-q', '', { left: bx + pad + 'px', top: by + pad + lines.length * lh + fs * .1 + 'px', fontSize: qfs + 'px' });
    const qc = [...q], oq = { n: 0 }, cur = document.createElement('span'); cur.className = 'fq-cur';
    const showQ = () => { qe.textContent = qc.slice(0, Math.round(oq.n)).join(''); qe.appendChild(cur); };
    showQ(); tl.fromTo(qe, { opacity: 0 }, { opacity: 1, duration: .1 }, t);
    tl.to(oq, { n: qc.length, duration: qc.length * .06, ease: 'none', onUpdate: showQ }, t);
    const te = t + qc.length * .06, hold = Math.max(.5, parseFloat(K.V.hold) || 2.5);
    for (let k = 0; k < Math.floor(hold / .5); k++) tl.to(cur, { opacity: k % 2 ? 1 : 0, duration: .01 }, te + k * .5);
""",
    dur=lambda d: round(0.5 + sum(len(s) * 0.045 + 0.15 for s in d.get("lines") or []) + len(d.get("question", "")) * 0.06 + max(0.5, float(d.get("hold") or 2.5)), 2),
    examples={"why-claude": {"lines": ["Claude：门槛最高", "风险也最高"], "question": "为什么学长还要用它？", "side": "right", "bg": "green"},
              "paper": {"lines": ["人人都能一键成片"], "question": "那为什么你的还是很丑？", "side": "center", "bg": "paper"}},
)

# ---------------------------------------------------------------- 2 双大数字 + 图标（M34）
L["dual-stat"] = dict(
    label="双数字", ref="对标拆解：两个图标 + 两个大数字滚动 + 黄色标签",
    vars=V(("items", "数字 JSON：[{icon, value, suffix?, label}]（1–3 个；icon 写 1–2 个字或 emoji）", [
               {"icon": "✳", "value": "2400", "suffix": "次", "label": "工具调用"},
               {"icon": "▶", "value": "500", "suffix": "+次", "label": "脚本运行"}]),
           ("side", "位置：right / center / left", "right"),
           ("hold", "全部出完后停几秒", "2.5"),
           ("bg", "背景：green（叠在口播上，默认）/ paper / white", "green")),
    css=f"""  .ds-icon {{ position: absolute; display: flex; align-items: center; justify-content: center; border-radius: 24%; font-family: {SANS}; font-weight: 900; color: #fff; box-shadow: 0 .12em .4em rgba(0,0,0,.3); }}
  .ds-num {{ position: absolute; text-align: center; font-family: {SANS}; font-weight: 900; color: #fff; white-space: nowrap; line-height: 1; font-variant-numeric: tabular-nums; text-shadow: 0 3px 12px rgba(0,0,0,.45); }}
  .ds-num small {{ font-size: .38em; margin-left: .08em; }}
  .ds-lab {{ position: absolute; display: flex; align-items: center; justify-content: center; font-family: {SANS}; font-weight: 900; white-space: nowrap; background: var(--marker); color: #111; border-radius: .2em; }}
  #root.bg-paper .ds-num, #root.bg-white .ds-num {{ color: var(--title-ink, var(--ink)); text-shadow: none; }}""",
    js="""
    const it = (K.parse(K.V.items) || []).slice(0, 3), n = Math.max(1, it.length), side = K.V.side || 'right';
    const pal = [C('--pen-red'), C('--accent-fill'), C('--pen-blue'), C('--marker')].filter(Boolean);
    const colW = portrait ? W * .8 / n : W * (side === 'center' ? .7 : .42) / n;
    const x0 = portrait ? W * .1 : side === 'left' ? W * .05 : side === 'center' ? W * .15 : W * .95 - colW * n;
    const nf = Math.min(colW / (portrait ? 2.4 : 3.4), (portrait ? 170 : 140) * S), isz = nf * .95, cy = portrait ? H * .62 : H * .44;
    it.forEach((d, i) => {
      const cx = x0 + colW * (i + .5), t0 = .2 + i * .25;
      const ic = K.el('ds-icon', d.icon || '★', { left: cx - isz / 2 + 'px', top: cy - nf * .62 - isz * 1.15 + 'px', width: isz + 'px', height: isz + 'px', fontSize: isz * .55 + 'px', background: pal[i % pal.length] });
      tl.fromTo(ic, { scale: 0, rotation: -25 }, { scale: 1, rotation: 0, duration: .35, ease: 'back.out(2.4)' }, t0);
      const num = K.el('ds-num', '', { left: cx - colW / 2 + 'px', width: colW + 'px', top: cy - nf * .55 + 'px', fontSize: nf + 'px' });
      const target = parseFloat(String(d.value).replace(/[^\\d.]/g, '')) || 0, o = { v: 0 };
      const show = () => { num.innerHTML = Math.round(o.v).toLocaleString('en-US').replace(/,/g, '') + `<small>${d.suffix || ''}</small>`; }; show();
      tl.fromTo(num, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .3 }, t0 + .2);
      tl.to(o, { v: target, duration: 1.1, ease: 'power3.out', onUpdate: show }, t0 + .2);
      if (d.label) { const lb = K.el('ds-lab', d.label, { fontSize: nf * .36 + 'px', padding: `.12em .5em` });
        lb.style.left = cx - lb.offsetWidth / 2 + 'px'; lb.style.top = cy + nf * .55 + 'px';
        tl.fromTo(lb, { scaleX: 0 }, { scaleX: 1, duration: .3, ease: 'power3.out' }, t0 + 1.0); }
    });
""",
    dur=lambda d: round(0.2 + (min(3, len(d["items"])) - 1) * 0.25 + 1.4 + max(0.5, float(d.get("hold") or 2.5)), 2),
    examples={"claude-calls": {"items": [{"icon": "✳", "value": "2400", "suffix": "次", "label": "工具调用"}, {"icon": "▶", "value": "500", "suffix": "+次", "label": "脚本运行"}], "side": "right", "bg": "green"},
              "paper3": {"items": [{"icon": "剪", "value": "10", "suffix": "小时", "label": "以前自己剪"}, {"icon": "AI", "value": "3", "suffix": "小时", "label": "现在"}, {"icon": "¥", "value": "0", "suffix": "元", "label": "额外花费"}], "side": "center", "bg": "paper"}},
)

# ---------------------------------------------------------------- 3 剪报拼贴字母（M37）
L["collage-title"] = dict(
    label="剪报字母", ref="对标拆解：每个字一块不同颜色、不同字体的剪报纸片，歪着贴上",
    vars=V(("text", "主标题（字母或汉字，建议 2–8 个）", "STYLE"),
           ("sub", "副标题（贴在胶带纸条上，可空）", "OOTD"),
           ("notes", "手写圈注 JSON：[\"…\"]（可空，最多 2 个）", ["定格动效"]),
           ("bg", "背景：paper / green / white", "paper")),
    css="""  .ct-p { position: absolute; display: flex; align-items: center; justify-content: center; line-height: 1; box-shadow: .04em .06em .12em rgba(0,0,0,.35); }
  .ct-sub { position: absolute; display: flex; align-items: center; justify-content: center; line-height: 1; background: #F1EEE6; color: #222;
    font-family: 'Courier New', 'Noto Sans Mono CJK SC', monospace; font-weight: 700; box-shadow: .04em .06em .12em rgba(0,0,0,.3); }
  .ct-tape { position: absolute; background: rgba(210, 210, 200, .75); }
  .ct-note { position: absolute; font-family: 'LXGW WenKai', cursive; font-weight: 700; color: #1A1A1A; white-space: nowrap; }""",
    js="""
    const txt = [...(K.V.text || '')].filter(c => c.trim()), n = Math.max(1, txt.length);
    const papers = [['#D9483B', '#F7EFE4'], ['#F3EBDD', '#1C1C1C'], ['#1C1C1C', '#F3EBDD'], ['#E8A9A2', '#1C1C1C'], ['#C9A27E', '#1C1C1C'], ['#FFFFFF', '#C8392B'], ['#2F4B7C', '#F3EBDD']];
    const fonts = ["Georgia, 'Noto Serif CJK SC', serif", "'Noto Sans CJK SC', 'PingFang SC', sans-serif", "'Courier New', 'Noto Sans Mono CJK SC', monospace", "'Times New Roman', 'Noto Serif CJK SC', serif", "Impact, 'Noto Sans CJK SC', sans-serif"];
    const pw = Math.min((portrait ? 190 : 200) * S, W * .86 / (n * .92)), cy = H * (portrait ? .3 : .34);
    const x0 = (W - pw * n * .92) / 2;
    txt.forEach((c, i) => {
      const [bgc, fc] = papers[Math.floor(K.rnd() * papers.length)], f = fonts[Math.floor(K.rnd() * fonts.length)];
      const w = pw * (.86 + K.rnd() * .2), h = pw * (1.0 + K.rnd() * .25), r = (K.rnd() - .5) * 16;
      const p = K.el('ct-p', c, { left: x0 + i * pw * .92 + 'px', top: cy - h / 2 + (K.rnd() - .5) * pw * .18 + 'px', width: w + 'px', height: h + 'px',
        background: bgc, color: fc, fontFamily: f, fontWeight: K.rnd() > .4 ? 900 : 400, fontSize: pw * (.78 + K.rnd() * .15) + 'px', transform: `rotate(${r}deg)` });
      tl.fromTo(p, { scale: 1.6, opacity: 0, rotation: r + (K.rnd() > .5 ? 25 : -25) }, { scale: 1, opacity: 1, rotation: r, duration: .22, ease: 'back.out(2.2)' }, .2 + i * .12);
    });
    let tEnd = .2 + n * .12 + .2;
    if (K.V.sub) {
      const sf = pw * .55, sb = K.el('ct-sub', K.V.sub, { fontSize: sf + 'px', padding: '.25em .5em', transform: 'rotate(-6deg)' });
      sb.style.left = W / 2 - sb.offsetWidth * .9 + 'px'; sb.style.top = cy + pw * .85 + 'px';
      const tp = K.el('ct-tape', null, { width: sf * 1.6 + 'px', height: sf * .45 + 'px', left: sb.offsetLeft + sb.offsetWidth * .55 + 'px', top: sb.offsetTop - sf * .2 + 'px', transform: 'rotate(12deg)' });
      tl.fromTo(sb, { opacity: 0, x: -60 * S }, { opacity: 1, x: 0, duration: .3, ease: 'power3.out' }, tEnd);
      tl.fromTo(tp, { opacity: 0, scaleX: 0 }, { opacity: 1, scaleX: 1, duration: .2 }, tEnd + .25);
      tEnd += .5;
    }
    (K.parse(K.V.notes) || []).slice(0, 2).forEach((s, k) => {
      const nf = (portrait ? 54 : 46) * S, nx = k ? W * (portrait ? .56 : .62) : W * (portrait ? .08 : .2), ny = cy + pw * (k ? 1.25 : 1.85);
      const e = K.el('ct-note', s, { left: nx + 'px', top: ny + 'px', fontSize: nf + 'px', transform: `rotate(${k ? 6 : -5}deg)` });
      const rx = e.offsetWidth * .62, ry = nf * .9, ex = nx + e.offsetWidth / 2, ey = ny + nf * .62;
      const ring = K.drawable(K.path(K.roughEllipse(ex, ey, rx, ry, 4 * S), '#1A1A1A', 3 * S));
      tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .25 }, tEnd + k * .35);
      tl.to(ring, { strokeDashoffset: 0, duration: .45, ease: 'power1.inOut' }, tEnd + k * .35 + .1);
    });
""",
    dur=lambda d: round(0.2 + len([c for c in d.get("text", "") if c.strip()]) * 0.12 + 0.2 + (0.5 if d.get("sub") else 0) + len((d.get("notes") or [])[:2]) * 0.35 + 0.5 + 2.2, 2),
    examples={"style": {"text": "STYLE", "sub": "OOTD", "notes": ["定格动效"]},
              "chinese": {"text": "别再手动剪", "sub": "AI 包装", "notes": ["两步搞定", "不用开剪映"]}},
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
