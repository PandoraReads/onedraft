#!/usr/bin/env python3
"""第二十一批版式（12-04 晚）：拼贴杂志包装用的两个版式。
来自对标「Codex 包装视频自动剪辑动效」：口播上叠的纸片字幕卡、剪报拼字大标题。只取画面特征，代码 OneDraft 自写。
运行：python3 motion/tools/_gen_batch21.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}


def _l(d, k):
    v = d.get(k)
    if isinstance(v, str):
        try: v = json.loads(v)
        except Exception: return []
    return v if isinstance(v, list) else []


HL_JS = """
    // 【】里的字标成朱红
    const rich = (el, t) => { el.innerHTML = ''; String(t || '').split(/(【[^】]*】)/).forEach((p) => { if (!p) return; const s = document.createElement('span');
      if (p[0] === '【') { s.textContent = p.slice(1, -1); s.style.color = '#E8432E'; } else s.textContent = p; el.appendChild(s); }); };"""

# ---------------------------------------------------------------- 1 拼贴字幕卡（叠在口播上）
L["collage-card"] = dict(
    label="拼贴字幕卡", ref="对标 Codex 包装：口播画面上斜贴一张米白纸片卡，小标签 + 大字（重点词朱红）+ 一行小字，角上蹦出一个贴纸",
    vars=V(("kicker", "左上小标签（英文 / 编号，可空）", "AI · EDITORIAL CUT"),
           ("headline", "大字（用【】把重点词标红）", "全由【AI】完成"),
           ("sub", "下面一行小字（可空）", ""),
           ("sticker", "角上的贴纸 emoji（可空）", "✨"),
           ("pos", "位置：top（上方）/ mid（中间）/ low（下方）", "top"),
           ("bg", "背景：green（叠在口播上，默认）/ paper / white", "green")),
    css="""  .cc-card { position: absolute; background: #F3EEE3; color: #161616; padding: .55em .75em .6em; box-sizing: border-box;
    clip-path: polygon(0 3%, 6% 0, 18% 2%, 33% 0, 51% 2.5%, 68% 0, 84% 2%, 100% 0, 99% 50%, 100% 97%, 85% 100%, 66% 97.5%, 49% 100%, 30% 98%, 14% 100%, 0 97%, 1% 50%); }
  .cc-k { display: inline-block; background: #161616; color: #F3EEE3; font-weight: 800; letter-spacing: .08em; padding: .15em .5em; font-family: 'SF Mono', Menlo, monospace; }
  .cc-h { font-weight: 900; line-height: 1.12; margin-top: .25em; }
  .cc-s { font-weight: 700; color: #6B645A; margin-top: .3em; }
  .cc-tape { position: absolute; background: #F5C542; }
  .cc-sh { position: absolute; background: #2A2420; }
  .cc-st { position: absolute; display: flex; align-items: center; justify-content: center; line-height: 1; }""",
    js=HL_JS + """
    const pos = K.V.pos || 'top', cw = W * (portrait ? .62 : .36), fs = (portrait ? 80 : 60) * S;
    const card = K.el('cc-card', null, { width: cw + 'px', fontSize: fs + 'px' });
    if (K.V.kicker) K.el('cc-k', K.V.kicker, { fontSize: fs * .3 + 'px' }, card);
    const h = K.el('cc-h', '', {}, card); rich(h, K.V.headline);
    if (K.V.sub) K.el('cc-s', K.V.sub, { fontSize: fs * .36 + 'px' }, card);
    const ch = card.offsetHeight, x = portrait ? W * .06 : W * .05;
    const y = pos === 'low' ? H * .62 : pos === 'mid' ? H * .4 - ch / 2 : H * (portrait ? .16 : .12);
    card.style.left = x + 'px'; card.style.top = y + 'px';
    const sh = K.el('cc-sh', null, { left: x + fs * .22 + 'px', top: y + fs * .28 + 'px', width: cw + 'px', height: ch + 'px', clipPath: getComputedStyle(card).clipPath });
    card.parentNode.appendChild(card);
    const tape = K.el('cc-tape', null, { width: cw * .32 + 'px', height: fs * .5 + 'px', left: x + cw * .34 + 'px', top: y - fs * .25 + 'px' });
    tl.fromTo([sh, card], { y: 90 * S, rotation: -9, opacity: 0, transformOrigin: '20% 100%' }, { y: 0, rotation: -2.5, opacity: 1, duration: .45, ease: 'back.out(1.8)' }, .1);
    tl.fromTo(tape, { scaleX: 0, rotation: 4, transformOrigin: '0% 50%' }, { scaleX: 1, duration: .25, ease: 'power2.out' }, .45);
    if (K.V.sticker) {
      const ss = fs * 2.2, sx = x + cw - ss * .55, sy = y - ss * .35;
      const burst = K.path('M ' + [...Array(24).keys()].map((i) => { const a = i / 24 * Math.PI * 2, r = i % 2 ? ss * .32 : ss * .5; return `${sx + ss / 2 + Math.cos(a) * r} ${sy + ss / 2 + Math.sin(a) * r}`; }).join(' L ') + ' Z', '#161616', 3 * S, '#E8432E');
      const st = K.el('cc-st', K.V.sticker, { left: sx + 'px', top: sy + 'px', width: ss + 'px', height: ss + 'px', fontSize: ss * .42 + 'px' });
      tl.fromTo([burst, st], { scale: 0, rotation: -40, svgOrigin: `${sx + ss / 2} ${sy + ss / 2}`, transformOrigin: '50% 50%' }, { scale: 1, rotation: 0, duration: .4, ease: 'back.out(2.5)' }, .55);
      tl.to(burst, { rotation: 20, svgOrigin: `${sx + ss / 2} ${sy + ss / 2}`, duration: 2.4, ease: 'none' }, .95);
    }
""",
    dur=lambda d: 3.6,
    examples={"ai": {"kicker": "AI · EDITORIAL CUT", "headline": "全由【AI】完成", "sub": "真人 × 拼贴 × 动效", "sticker": "✨", "pos": "top", "bg": "green"},
              "two": {"kicker": "CORE 02 / SIMPLE FLOW", "headline": "只需要【两步】", "sub": "复杂画面，简单流程", "sticker": "🎬", "pos": "top", "bg": "green"}},
)

# ---------------------------------------------------------------- 2 剪报拼字大标题
L["ransom-title"] = dict(
    label="剪报拼字", ref="对标 Codex 包装结尾：从杂志上剪下来的字母一个个拍上来拼成大字，旁边贴上手写圈注和便利贴",
    vars=V(("word", "拼的大字（英文或短中文，≤6 个字最好看）", "STYLE"),
           ("tags", "圈注小标签 JSON：[\"…\"] 0–3 个", ["定格动效", "拼贴风"]),
           ("note", "便利贴上的字 JSON：[\"…\"] 0–3 行（可空）", ["一张提示词", "换个风格", "直接复用"]),
           ("bg", "背景：paper（默认）/ green（叠在口播上）/ white", "paper")),
    css="""  .rt-c { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; line-height: 1; box-shadow: .06em .08em 0 rgba(0,0,0,.3); }
  .rt-tag { position: absolute; font-weight: 900; color: #161616; white-space: nowrap; padding: .35em .7em; border: .12em solid #E8432E; border-radius: 50%; background: rgba(255,255,255,.85); }
  .rt-note { position: absolute; background: #F8E27A; color: #161616; font-weight: 700; line-height: 1.5; padding: .6em .8em; box-shadow: .2em .3em .5em rgba(0,0,0,.2); }""",
    js="""
    const ch = [...(K.V.word || 'STYLE')].slice(0, 8), n = ch.length, tags = (K.parse(K.V.tags) || []).slice(0, 3), note = (K.parse(K.V.note) || []).slice(0, 3);
    const sty = [['#161616', '#F3EEE3', 'Georgia, serif'], ['#E8432E', '#FFFFFF', "'Noto Sans CJK SC', sans-serif"], ['#F3EEE3', '#161616', 'Georgia, serif'],
                 ['#F5C542', '#161616', "'Noto Sans CJK SC', sans-serif"], ['#FFFFFF', '#E8432E', 'Georgia, serif'], ['#1F2A5A', '#F3EEE3', "'Noto Sans CJK SC', sans-serif"]];
    const cell = Math.min(W * (portrait ? .9 : .7) / n, H * .2), cy = H * (portrait ? .3 : .34), x0 = W / 2 - cell * n / 2;
    ch.forEach((c, i) => { const s = sty[(i * 7 + 3) % sty.length], rot = ((i * 37) % 17 - 8), dy = ((i * 53) % 9 - 4) * S * 4;
      const e = K.el('rt-c', c, { left: x0 + i * cell + cell * .04 + 'px', top: cy + dy + 'px', width: cell * .92 + 'px', height: cell * 1.15 + 'px', background: s[0], color: s[1], fontFamily: s[2], fontSize: cell * .9 + 'px', transform: `rotate(${rot}deg)` });
      tl.fromTo(e, { scale: 2.2, opacity: 0, rotation: rot - 25 }, { scale: 1, opacity: 1, rotation: rot, duration: .22, ease: 'power3.in' }, .2 + i * .16);
      tl.to(e, { x: 3 * S, duration: .04, yoyo: true, repeat: 3 }, .42 + i * .16); });
    const t1 = .3 + n * .16, fs = (portrait ? 44 : 38) * S;
    const spots = portrait ? [[.08, .5], [.58, .5], [.1, .62]] : [[.08, .62], [.62, .66], [.36, .78]];
    tags.forEach((t, i) => { const e = K.el('rt-tag', t, { fontSize: fs + 'px', left: W * spots[i][0] + 'px', top: H * spots[i][1] + 'px', transform: `rotate(${i % 2 ? 8 : -10}deg)` });
      tl.fromTo(e, { scale: 0 }, { scale: 1, duration: .3, ease: 'back.out(2.5)' }, t1 + i * .25); });
    if (note.length) { const e = K.el('rt-note', null, { fontSize: fs * .85 + 'px', right: W * .07 + 'px', top: H * (portrait ? .66 : .55) + 'px', transform: 'rotate(4deg)' });
      note.forEach((l) => { const d = document.createElement('div'); d.textContent = '☐ ' + l; e.appendChild(d); });
      tl.fromTo(e, { y: 60 * S, opacity: 0 }, { y: 0, opacity: 1, duration: .35, ease: 'back.out(1.6)' }, t1 + tags.length * .25 + .1);
      [...e.children].forEach((d, i) => tl.call(() => { d.textContent = '☑ ' + note[i]; }, null, t1 + tags.length * .25 + .6 + i * .3));
      tl.call(() => [...e.children].forEach((d, i) => d.textContent = '☐ ' + note[i]), null, .01); }
""",
    dur=lambda d: round(.3 + len(str(d.get("word") or "STYLE")[:8]) * .16 + len(_l(d, "tags")[:3]) * .25 + len(_l(d, "note")[:3]) * .3 + 2.4, 2),
    examples={"style": {"word": "STYLE", "tags": ["定格动效", "拼贴风"], "note": ["一张提示词", "换个风格", "直接复用"], "bg": "paper"}},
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
