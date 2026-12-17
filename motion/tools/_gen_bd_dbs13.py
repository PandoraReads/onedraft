#!/usr/bin/env python3
"""对标拆解 的版式（12-07）：1 个，来自对标拆解（M44 图标卡 → 箭头 → 比喻卡、M45 中心卡 + 卫星标签、M46 三卡链条）。
只取对标视频的「做什么」，代码为 OneDraft 原创实现。
运行：python3 motion/tools/_gen_bd_dbs13.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
SANS = "'Noto Sans CJK SC', 'PingFang SC', 'Source Han Sans SC', sans-serif"

# ---------------------------------------------------------------- 概念换算卡（M44 / M45 / M46）
L["term-chain"] = dict(
    label="概念换算卡", ref="对标拆解：画面上方的白底小卡——名词 → 比喻、中心卡 + 卫星标签、几张卡串成链条，叠在口播上逐句换",
    vars=V(("cards", "卡片 JSON：[{icon, name, sub?}]（1–4 张；icon 写 emoji 或 1–2 个字）", [
               {"icon": "🪙", "name": "TOKEN", "sub": "使用额度"}, {"icon": "📞", "name": "话费", "sub": "用多少扣多少"}]),
           ("tags", "卫星标签 JSON：[\"…\"]（填了就是「中心卡 + 标签」模式，只用第一张卡）", []),
           ("pos", "位置：top（画面上方，默认，给顶部标题条留位）/ middle", "top"),
           ("hold", "全部出完后停几秒（口播一句一换时用 1 左右）", "1.2"),
           ("bg", "背景：green（叠在口播上，默认）/ paper / white", "green")),
    css=f"""  .tc-card {{ position: absolute; display: flex; flex-direction: column; align-items: center; justify-content: center; box-sizing: border-box;
    background: #FFFFFF; color: #1A1A1A; border: 2px solid #E2DED6; border-radius: .22em; box-shadow: 0 .1em .35em rgba(0,0,0,.28); font-family: {SANS}; }}
  .tc-ic {{ line-height: 1; margin-bottom: .12em; }}
  .tc-name {{ font-weight: 900; letter-spacing: .02em; white-space: nowrap; line-height: 1.05; }}
  .tc-sub {{ font-weight: 500; color: #8A857C; white-space: nowrap; margin-top: .25em; line-height: 1; }}
  .tc-tag {{ position: absolute; display: flex; align-items: center; justify-content: center; box-sizing: border-box; white-space: nowrap;
    background: #FFFFFF; color: #1A1A1A; border: .14em solid var(--marker); border-radius: .3em; font-family: {SANS}; font-weight: 900; box-shadow: 0 .08em .25em rgba(0,0,0,.25); }}
  #root.bg-paper .tc-card, #root.bg-white .tc-card {{ background: var(--card, #fff); color: var(--ink); border-color: var(--card-stroke, var(--ink)); }}
  #root.bg-paper .tc-tag, #root.bg-white .tc-tag {{ background: var(--card, #fff); color: var(--ink); }}""",
    js="""
    const cards = (K.parse(K.V.cards) || []).slice(0, 4), tags = (K.parse(K.V.tags) || []).slice(0, 4).map(String);
    const sat = tags.length > 0, list = sat ? cards.slice(0, 1) : cards, n = Math.max(1, list.length);
    const onGreen = (K.V.bg || 'green') === 'green', arrowCol = onGreen ? '#FFFFFF' : C('--ink');
    const top = (K.V.pos || 'top') === 'top';
    // 卡片尺寸：两张时最大，链条越长越小；箭头长度 = 卡宽的 0.42
    const maxW = (portrait ? 360 : 280) * S, gapR = .42;
    const cw = Math.min(maxW, W * (portrait ? .86 : .6) / (n + (n - 1) * gapR)), ch = cw * .66;
    const totalW = cw * n + cw * gapR * (n - 1), x0 = (W - totalW) / 2;
    const cy = sat ? (top ? H * (portrait ? .27 : .32) : H * .45) : (top ? H * (portrait ? .17 : .22) : H * .42);
    const step = n <= 2 ? .5 : .3;
    const mk = (d, x, y) => {
      const e = K.el('tc-card', null, { left: x + 'px', top: y + 'px', width: cw + 'px', height: ch + 'px', fontSize: cw * .19 + 'px' });
      e.innerHTML = `<div class="tc-ic" style="font-size:${cw * .2}px">${d.icon || ''}</div><div class="tc-name"></div>` + (d.sub ? `<div class="tc-sub" style="font-size:${cw * .085}px"></div>` : '');
      const nm = e.querySelector('.tc-name'); nm.textContent = d.name || '';
      const sb = e.querySelector('.tc-sub'); if (sb) sb.textContent = d.sub;
      const fit = (el, maxw) => { let f = parseFloat(getComputedStyle(el).fontSize); el.style.display = 'inline-block'; while (el.offsetWidth > maxw && f > 8) { f *= .92; el.style.fontSize = f + 'px'; } };
      fit(nm, cw * .86); if (sb) fit(sb, cw * .9);
      return e;
    };
    list.forEach((d, i) => {
      const x = x0 + i * cw * (1 + gapR), t0 = .15 + i * step;
      const e = mk(d, x, cy - ch / 2);
      tl.fromTo(e, { scale: .55, opacity: 0 }, { scale: 1, opacity: 1, duration: .26, ease: 'back.out(2.2)' }, t0);
      if (i < n - 1) {
        const ax1 = x + cw + cw * .07, ax2 = x + cw * (1 + gapR) - cw * .07, hh = cw * .07;
        const p = K.drawable(K.path(`M ${ax1} ${cy} L ${ax2} ${cy} M ${ax2 - hh} ${cy - hh} L ${ax2} ${cy} L ${ax2 - hh} ${cy + hh}`, arrowCol, 7 * S));
        tl.to(p, { strokeDashoffset: 0, duration: .22, ease: 'power2.out' }, t0 + .14);
      }
    });
    let tEnd = .15 + (n - 1) * step + .3;
    if (sat) {
      // 卫星标签：左上 → 正上 → 右上（→ 下方），每 0.2 秒弹一个
      const tf = cw * .15, slots = [[-1.05, -.55], [0, -.95], [1.05, -.55], [0, .95]];
      const ccx = W / 2;
      tags.forEach((s, k) => {
        const g = K.el('tc-tag', s, { fontSize: tf + 'px', padding: '.28em .6em' });
        const [sx, sy] = slots[k];
        g.style.left = ccx + sx * cw - g.offsetWidth / 2 + 'px'; g.style.top = cy + sy * ch - g.offsetHeight / 2 + 'px';
        tl.fromTo(g, { scale: .4, opacity: 0 }, { scale: 1, opacity: 1, duration: .22, ease: 'back.out(2.6)' }, .45 + k * .2);
      });
      tEnd = .45 + tags.length * .2 + .2;
    }
""",
    dur=lambda d: round((0.45 + len((d.get("tags") or [])[:4]) * 0.2 + 0.2) if d.get("tags") else (0.15 + (min(4, max(1, len(d.get("cards") or []))) - 1) * (0.5 if len(d.get("cards") or []) <= 2 else 0.3) + 0.3), 2)
        + max(0.3, float(d.get("hold") or 1.2)),
    examples={"token-pair": {"cards": [{"icon": "🪙", "name": "TOKEN", "sub": "使用额度"}, {"icon": "📞", "name": "话费", "sub": "用多少扣多少"}]},
              "skill-tags": {"cards": [{"icon": "🧰", "name": "SKILL", "sub": "装上就会"}], "tags": ["写作", "搜索", "自动化"]},
              "agent-chain": {"cards": [{"icon": "🧑‍💼", "name": "Agent 员工", "sub": "负责干活"}, {"icon": "🪙", "name": "Token 话费", "sub": "按量计费"}, {"icon": "🧠", "name": "Model 大脑", "sub": "负责思考"}]},
              "paper-chain": {"cards": [{"icon": "✍", "name": "写稿"}, {"icon": "🎬", "name": "剪辑"}, {"icon": "🚀", "name": "发布"}], "pos": "middle", "bg": "paper"}},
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
