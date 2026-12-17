#!/usr/bin/env python3
"""第九批版式（12-04）：2 个，来自对标拆解（M30 目录快闪大字、M32 侧边关键词胶囊）。
只取对标视频的「做什么」，代码为 OneDraft 原创实现。另一条对标的「冲屏变焦」用剪映原生效果，写在包装预设 p06 里，不是版式。
运行：python3 motion/tools/_gen_batch9.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}

# ---------------------------------------------------------------- 1 目录快闪大字（M30）
L["agenda-flash"] = dict(
    label="目录快闪", ref="对标拆解：开头 5 秒，本期几个环节逐个用超大字砸出",
    vars=V(("items", "环节 JSON：[\"环节 1\", \"环节 2\", …]（建议 2–4 个，每个 ≤8 字）", ["剪辑插件安装", "导演 SKILL", "复用 SKILL"]),
           ("per", "每个环节停几秒", "1.2"),
           ("bg", "背景：paper（自带动感暗底）/ green（只有大字，叠在素材上）/ white", "paper")),
    css="""  .af-scene { position: absolute; inset: 0; overflow: hidden; background: #111; opacity: 0; }
  .af-strip { position: absolute; border-radius: 6px; }
  .af-beam { position: absolute; height: 6px; border-radius: 3px; filter: blur(2px); }
  .af-big { position: absolute; left: 0; width: 100%; text-align: center; font-weight: 900; font-family: 'Noto Sans CJK SC', 'PingFang SC', 'Source Han Sans SC', sans-serif; color: #fff; white-space: nowrap; line-height: 1;
    text-shadow: 0 6px 0 rgba(0,0,0,.35), 0 0 40px rgba(0,0,0,.45); letter-spacing: .02em; }
  .af-flash { position: absolute; inset: 0; background: #fff; opacity: 0; }
  .af-idx { position: absolute; font-weight: 900; color: rgba(255,255,255,.55); white-space: nowrap; letter-spacing: .2em; }""",
    js="""
    const items = (K.parse(K.V.items) || []).map(String), per = Math.max(.6, parseFloat(K.V.per) || 1.2), green = K.V.bg === 'green';
    const pal = [C('--marker'), C('--pen-red'), C('--accent-fill'), C('--pen-blue'), '#7CE0B5', '#8E7CFF'].filter(Boolean);
    const maxLen = Math.max(2, ...items.map(s => [...s].length));
    const bf = Math.min((portrait ? 190 : 230) * S, W * .9 / (maxLen * .92));
    items.forEach((txt, i) => {
      const t0 = .1 + i * per;
      const sc = K.el('af-scene', null, green ? { background: 'transparent' } : null);
      if (!green) {
        const kind = i % 3;
        if (kind === 0) {          // 时间线色块，横向疾驰
          const row = K.el('', null, { position: 'absolute', left: '-20%', top: '8%', width: '160%', height: '84%', transform: 'perspective(900px) rotateX(18deg) rotateZ(-4deg)' }, sc);
          for (let r = 0; r < 7; r++) for (let c = 0; c < 9; c++) { const w = (120 + K.rnd() * 260) * S;
            K.el('af-strip', null, { left: c * 230 * S + K.rnd() * 60 * S + 'px', top: r * 14 + '%', width: w + 'px', height: '10%', background: pal[(r + c) % pal.length], opacity: .55 + K.rnd() * .4 }, row); }
          tl.fromTo(row, { x: 0, filter: 'blur(6px)' }, { x: -W * .35, filter: 'blur(3px)', duration: per, ease: 'power1.out' }, t0);
        } else if (kind === 1) {   // 光束斜扫
          for (let b = 0; b < 14; b++) { const y = K.rnd() * H, w = (300 + K.rnd() * 700) * S;
            const bm = K.el('af-beam', null, { left: '0px', top: y + 'px', width: w + 'px', background: pal[b % pal.length], transform: 'rotate(-12deg)', opacity: .8 }, sc);
            tl.fromTo(bm, { x: -w - K.rnd() * W * .5 }, { x: W + K.rnd() * W * .3, duration: per * (.6 + K.rnd() * .5), ease: 'none' }, t0); }
        } else {                   // 数字雨
          const cols = Math.round(W / (38 * S));
          for (let c = 0; c < cols; c++) { const col = K.el('', null, { position: 'absolute', left: c * 38 * S + 'px', top: 0, fontSize: 24 * S + 'px', lineHeight: 1.1, color: '#5BE39B', opacity: .25 + K.rnd() * .45, fontFamily: 'monospace', whiteSpace: 'pre' }, sc);
            col.textContent = Array.from({ length: 34 }, () => (K.rnd() > .5 ? '1' : '0')).join('\\n');
            tl.fromTo(col, { y: -H * (.3 + K.rnd() * .5) }, { y: H * .1, duration: per, ease: 'none' }, t0); }
        }
      }
      const big = K.el('af-big', txt, { top: H / 2 - bf * .55 + 'px', fontSize: bf + 'px' }, sc);
      if (items.length > 1) { const ix = K.el('af-idx', `0${i + 1} / 0${items.length}`, { left: W * .06 + 'px', top: H * .08 + 'px', fontSize: 30 * S + 'px' }, sc); }
      tl.set(sc, { opacity: 1 }, t0);
      tl.fromTo(big, { scale: 1.9, opacity: 0, filter: 'blur(10px)' }, { scale: 1, opacity: 1, filter: 'blur(0px)', duration: .22, ease: 'power4.out' }, t0);
      tl.to(big, { x: 8 * S, duration: .04, yoyo: true, repeat: 3 }, t0 + .22);
      tl.to(big, { scale: 1.06, duration: per - .3, ease: 'none' }, t0 + .3);
      if (i < items.length - 1) tl.set(sc, { opacity: 0 }, t0 + per);
      const fl = K.el('af-flash', null, null);
      if (!green && i > 0) tl.fromTo(fl, { opacity: .55 }, { opacity: 0, duration: .18, immediateRender: false }, t0);
    });
""",
    dur=lambda d: round(0.1 + len(d["items"]) * max(0.6, float(d.get("per") or 1.2)) + 0.4, 2),
    examples={"workbuddy": {"items": ["剪辑插件安装", "导演 SKILL", "复用 SKILL"], "per": "1.2"},
              "overlay": {"items": ["准备素材", "一键成片"], "per": "1.0", "bg": "green"}},
)

# ---------------------------------------------------------------- 2 侧边关键词胶囊（M32）
L["side-tags"] = dict(
    label="侧边关键词", ref="对标拆解：录屏旁边一列关键词胶囊，随口播逐个弹出",
    vars=V(("tags", "关键词 JSON：[\"词 1\", \"词 2\", …]（建议 2–5 个，每个 ≤6 字）", ["理解素材", "挑选片段", "黄金 3 秒"]),
           ("title", "胶囊上方小标题（可空）", "官方剪辑 Skill"),
           ("side", "放哪边：right / left", "right"),
           ("gap", "两个胶囊之间隔几秒", "0.7"),
           ("hold", "全部出完后停几秒", "2.5"),
           ("bg", "背景：green（叠在录屏上，默认）/ paper / white", "green")),
    css="""  .st-tag { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; white-space: nowrap;
    background: #fff; color: #1A1A1A; border-radius: .38em; font-family: 'Noto Sans CJK SC', 'PingFang SC', 'Source Han Sans SC', sans-serif; box-shadow: 0 .18em .5em rgba(0,0,0,.28); }
  .st-tag.hi { background: var(--accent-fill, var(--pen-red)); color: var(--on-accent, #fff); }
  .st-title { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; white-space: nowrap; color: #fff; font-family: 'Noto Sans CJK SC', 'PingFang SC', 'Source Han Sans SC', sans-serif;
    background: var(--accent-fill, var(--pen-red)); border-radius: .3em; padding: .2em .6em; transform: rotate(-3deg); box-shadow: 0 .15em .4em rgba(0,0,0,.25); }""",
    js="""
    const tags = (K.parse(K.V.tags) || []).map(String), gap = Math.max(.2, parseFloat(K.V.gap) || .7), right = (K.V.side || 'right') !== 'left';
    const n = Math.max(1, tags.length), fs = (portrait ? 66 : 60) * S, th = fs * 1.75, sp = fs * .45;
    const maxLen = Math.max(2, ...tags.map(s => [...s].length)), tw = fs * (maxLen * 1.05 + 1.4);
    const hasT = !!K.V.title, tH = hasT ? fs * 1.6 : 0;
    const total = n * th + (n - 1) * sp + tH;
    const x = right ? W * (portrait ? .94 : .955) - tw : W * (portrait ? .06 : .045), y0 = (H - total) / 2;
    if (hasT) { const t = K.el('st-title', K.V.title, { fontSize: fs * .78 + 'px' });
      t.style.left = (right ? x + tw - t.offsetWidth : x) + 'px'; t.style.top = y0 + 'px';
      tl.fromTo(t, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2.5)' }, .15); }
    tags.forEach((s, i) => {
      const e = K.el('st-tag' + (i === n - 1 && n > 2 ? '' : ''), s, { left: x + 'px', top: y0 + tH + i * (th + sp) + 'px', width: tw + 'px', height: th + 'px', fontSize: fs + 'px' });
      tl.fromTo(e, { opacity: 0, x: (right ? 1 : -1) * 120 * S, scale: .85 }, { opacity: 1, x: 0, scale: 1, duration: .35, ease: 'back.out(2)' }, .35 + i * gap);
    });
""",
    dur=lambda d: round(0.35 + len(d["tags"]) * max(0.2, float(d.get("gap") or 0.7)) + max(0.5, float(d.get("hold") or 2.5)), 2),
    examples={"chatcut-skill": {"tags": ["理解素材", "挑选片段", "黄金 3 秒"], "title": "官方剪辑 Skill", "side": "right", "gap": "0.7", "hold": "2.5", "bg": "green"},
              "paper": {"tags": ["数据表", "Agent", "权限", "支付"], "title": "后端都在这", "side": "right", "bg": "paper"}},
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
