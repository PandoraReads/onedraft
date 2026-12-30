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

# ---------------------------------------------------------------- 2 形变几何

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

# ---------------------------------------------------------------- 8 双重曝光

# ---------------------------------------------------------------- 9 胶片直刻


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
