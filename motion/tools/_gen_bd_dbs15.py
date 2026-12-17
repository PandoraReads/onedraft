#!/usr/bin/env python3
"""对标拆解 的版式（12-08）：2 个，来自对标拆解（M50 提示词表单逐行填写、M52 多光标协作打字）。
只取对标视频的「做什么」，代码为 OneDraft 原创实现。
运行：python3 motion/tools/_gen_bd_dbs15.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
SANS = "'Noto Sans CJK SC', 'PingFang SC', 'Source Han Sans SC', sans-serif"

# ---------------------------------------------------------------- 1 提示词表单逐行填写（M50）
L["prompt-form"] = dict(
    label="提示词表单", ref="对标拆解：一张表单（背景 / 要求 / 限制…）先是空行，随口播逐行高亮、打出内容、弹出小标签，最后盖一个「一次就能用」",
    vars=V(("title", "表单标题", "提示词 · 年终总结"),
           ("rows", "行 JSON：[{label, text, tag?}]（2–5 行）", [
               {"label": "背景", "text": "我是电商运营，这份年终总结要交给老板，老板最关心利润。", "tag": "告诉它你是谁"},
               {"label": "要求", "text": "先写结论，再分成绩、问题、明年计划三块。", "tag": "要什么结果"},
               {"label": "限制", "text": "一页以内，数据只用我给的，必须出现图表。", "tag": "规矩"}]),
           ("result", "全部填完后弹出的结果章（可空）", "一次就能用"),
           ("hold", "全部出完后停几秒", "2.0"),
           ("bg", "背景：paper（默认）/ green（叠在画面上）/ white", "paper")),
    css=f"""  .pf-card {{ position: absolute; box-sizing: border-box; background: var(--card, #fff); border: 2px solid var(--card-stroke, #1A1A1A); border-radius: .35em;
    box-shadow: .18em .22em 0 var(--shadow-color, rgba(0,0,0,.18)); font-family: {SANS}; color: var(--ink); }}
  .pf-title {{ position: absolute; font-weight: 900; letter-spacing: .02em; white-space: nowrap; }}
  .pf-row {{ position: absolute; box-sizing: border-box; border-radius: .25em; background: rgba(127,127,127,.08); }}
  .pf-lab {{ position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; border-radius: .2em; color: #fff; }}
  .pf-txt {{ position: absolute; font-weight: 600; line-height: 1.45; }}
  .pf-cur {{ display: inline-block; width: .08em; height: 1em; margin-left: .06em; vertical-align: -.12em; background: currentColor; }}
  .pf-tag {{ position: absolute; white-space: nowrap; font-weight: 700; border-radius: 1em; padding: .18em .6em; background: #fff; border: 1.5px solid currentColor; }}
  .pf-stamp {{ position: absolute; display: flex; align-items: center; gap: .3em; white-space: nowrap; font-weight: 900; color: #fff; background: var(--pen-red, #D9483B);
    border-radius: .3em; padding: .25em .7em; box-shadow: .1em .14em 0 rgba(0,0,0,.25); }}""",
    js="""
    const rows = (K.parse(K.V.rows) || []).slice(0, 5), n = Math.max(1, rows.length);
    const pal = [C('--pen-blue') || '#3A6FD8', C('--pen-red') || '#D9483B', '#2E9E6A', C('--accent-fill') || '#E0A100', '#7A5AC8'];
    const cw = W * (portrait ? .88 : .72), fs = (portrait ? 38 : 30) * S, labW = fs * 3.2, pad = fs * .9;
    const txtW = cw - pad * 3 - labW - fs * 5.5;
    const meas = document.createElement('div'); meas.className = 'pf-txt'; meas.style.cssText = `font-size:${fs}px;width:${txtW}px;visibility:hidden`; K.layer.appendChild(meas);
    const rh = rows.map(r => { meas.textContent = r.text || ''; return Math.max(fs * 2.4, meas.offsetHeight + fs * 1.1); }); meas.remove();
    const th = fs * 2.2, ch = pad + th + rh.reduce((a, b) => a + b, 0) + fs * .45 * (n - 1) + pad;
    const cx = (W - cw) / 2, cy = Math.max(H * .06, (H - ch) / 2 - (K.V.result ? fs * 1.2 : 0));
    const card = K.el('pf-card', null, { left: cx + 'px', top: cy + 'px', width: cw + 'px', height: ch + 'px', fontSize: fs + 'px' });
    tl.fromTo(card, { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .35, ease: 'power3.out' }, .1);
    const tt = K.el('pf-title', K.V.title || '', { left: cx + pad + 'px', top: cy + pad * .8 + 'px', fontSize: fs * 1.05 + 'px' });
    tl.fromTo(tt, { opacity: 0 }, { opacity: 1, duration: .25 }, .25);
    let y = cy + pad + th, t = .6;
    rows.forEach((r, i) => {
      const col = pal[i % pal.length], h = rh[i];
      const row = K.el('pf-row', null, { left: cx + pad + 'px', top: y + 'px', width: cw - pad * 2 + 'px', height: h + 'px' });
      const lab = K.el('pf-lab', r.label || '', { left: cx + pad * 1.4 + 'px', top: y + (h - fs * 1.7) / 2 + 'px', width: labW + 'px', height: fs * 1.7 + 'px', fontSize: fs * .9 + 'px', background: col });
      [row, lab].forEach(e => tl.fromTo(e, { opacity: 0 }, { opacity: .35, duration: .2 }, .45 + i * .08));
      const tx = K.el('pf-txt', '', { left: cx + pad * 2 + labW + 'px', top: y + fs * .55 + 'px', width: txtW + 'px', fontSize: fs + 'px' });
      // 轮到这一行：行底色换成该行颜色的淡色，标签变实，逐字打出
      tl.to([row, lab], { opacity: 1, duration: .2 }, t);
      tl.to(row, { backgroundColor: col + '22', duration: .25 }, t);
      const chs = [...(r.text || '')], o = { n: 0 }, cur = document.createElement('span'); cur.className = 'pf-cur';
      const show = () => { tx.textContent = chs.slice(0, Math.round(o.n)).join(''); tx.appendChild(cur); };
      tl.call(show, null, t); tl.set(cur, { opacity: 1 }, t);
      tl.to(o, { n: chs.length, duration: chs.length * .055, ease: 'none', onUpdate: show }, t + .1);
      const te = t + .1 + chs.length * .055;
      tl.set(cur, { opacity: 0 }, te + .15);
      if (r.tag) {
        const g = K.el('pf-tag', r.tag, { fontSize: fs * .62 + 'px', color: col, opacity: 0 });
        g.style.left = cx + cw - pad * 1.5 - g.offsetWidth + 'px'; g.style.top = y + (h - g.offsetHeight) / 2 + 'px';
        tl.fromTo(g, { scale: .3, opacity: 0 }, { scale: 1, opacity: 1, duration: .25, ease: 'back.out(2.5)', immediateRender: false }, te);
      }
      y += h + fs * .45; t = te + .4;
    });
    if (K.V.result) {
      const st = K.el('pf-stamp', '✓ ' + K.V.result, { fontSize: fs * 1.05 + 'px', opacity: 0 });
      st.style.left = cx + cw - st.offsetWidth - pad * .2 + 'px'; st.style.top = cy + ch + fs * .5 + 'px'; st.style.transform = 'rotate(-4deg)';
      tl.fromTo(st, { scale: 2.2, opacity: 0, rotation: -14 }, { scale: 1, opacity: 1, rotation: -4, duration: .3, ease: 'back.out(1.8)', immediateRender: false }, t);
    }
""",
    dur=lambda d: round(0.6 + sum(len(r.get("text", "")) * 0.055 + 0.5 for r in (d.get("rows") or [])[:5]) + (0.3 if d.get("result") else 0) + max(0.5, float(d.get("hold") or 2.0)), 2),
    examples={"year-report": {"title": "提示词 · 年终总结", "rows": [{"label": "背景", "text": "我是电商运营，这份年终总结要交给老板，老板最关心利润。", "tag": "告诉它你是谁"}, {"label": "要求", "text": "先写结论，再分成绩、问题、明年计划三块。", "tag": "要什么结果"}, {"label": "限制", "text": "一页以内，数据只用我给的，必须出现图表。", "tag": "规矩"}], "result": "一次就能用"},
              "lme-reading": {"title": "提示词 · 读原版书查词", "rows": [
                  {"label": "背景", "text": "我在读《原子习惯》英文版，英语四级水平。", "tag": "你是谁"},
                  {"label": "要求", "text": "解释这个词在这句里的意思，再给一个生活里的例句。", "tag": "要什么"},
                  {"label": "限制", "text": "中文解释不超过两句，不要列词典里所有义项。", "tag": "规矩"}], "result": "一次查懂"},
              "green": {"title": "三段式提示词", "rows": [{"label": "背景", "text": "你是谁、给谁看"}, {"label": "要求", "text": "要什么结果"}, {"label": "限制", "text": "有什么规矩"}], "result": "", "bg": "green"}},
)

# ---------------------------------------------------------------- 2 多光标协作打字（M52）
L["multi-cursor"] = dict(
    label="多光标协作", ref="对标拆解：几个带名字和状态的彩色光标在画面上，主光标逐字打出句子，旧句子变灰上推，关键词被选中高亮",
    vars=V(("lines", "句子 JSON：[\"…\"]（逐句打出，画面上最多留 3 句）", ["所以我做了一个", "音效 skill。", "你肯定猜到", "这个视频的音效", "就是 AI 配的"]),
           ("marks", "要选中高亮的词 JSON：[\"…\"]（可空）", ["音效 skill", "AI 配的"]),
           ("cursors", "光标 JSON：[{name, color?}]（1–5 个；第一个负责打字）", [{"name": "Claude"}, {"name": "Codex"}, {"name": "Grok"}]),
           ("status", "主光标的状态词 JSON，按句轮流", ["准备中", "打字中", "思考中", "划重点", "输出中"]),
           ("hold", "全部出完后停几秒", "1.5"),
           ("bg", "背景：dark（默认，黑底）/ green（叠在画面上）/ paper / white", "dark")),
    css=f"""  #root.bg-dark {{ background: #0B0B0D; }}
  .mc-line {{ position: absolute; text-align: left; font-family: {SANS}; font-weight: 800; white-space: nowrap; color: #FFFFFF; }}
  #root.bg-paper .mc-line, #root.bg-white .mc-line {{ color: var(--ink); }}
  .mc-ch {{ border-radius: 0; padding: .02em 0; }}
  .mc-cur {{ display: inline-block; width: .06em; height: 1.05em; margin-left: .05em; vertical-align: -.14em; background: #4C8DFF; }}
  .mc-ptr {{ position: absolute; left: 0; top: 0; }}
  .mc-name {{ position: absolute; white-space: nowrap; font-family: {SANS}; font-weight: 800; color: #fff; border-radius: .3em; padding: .12em .45em; }}
  .mc-status {{ position: absolute; white-space: nowrap; font-family: {SANS}; font-weight: 700; color: #fff; border-radius: .3em; padding: .12em .45em; }}""",
    js="""
    const lines = (K.parse(K.V.lines) || []).map(String), marks = (K.parse(K.V.marks) || []).map(String);
    const curs = (K.parse(K.V.cursors) || [{ name: 'AI' }]).slice(0, 5), status = (K.parse(K.V.status) || ['打字中']).map(String);
    const pal = ['#3D7BFF', '#E8673A', '#7B5CFF', '#19A974', '#E0A100'];
    const bg = K.V.bg || 'dark', dark = bg === 'dark' || bg === 'green';
    const selCol = dark ? '#5A5A62' : '#D6D3CC', oldCol = dark ? '#8C8C94' : '#A09A90';
    const fs = (portrait ? 84 : 72) * S, lh = fs * 1.45, cy = H * (portrait ? .42 : .45);
    // ---- 光标：SVG 箭头 + 名字牌；第一个是打字的
    const ptrs = curs.map((c, i) => {
      const col = c.color || pal[i % pal.length], sz = (portrait ? 46 : 40) * S;
      const box = K.el('mc-ptr', null, { width: sz + 'px', height: sz + 'px' });
      box.innerHTML = `<svg viewBox="0 0 24 24" width="${sz}" height="${sz}"><path d="M3 2 L21 11 L12.5 13 L9 21 Z" fill="${col}" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
      const nm = K.el('mc-name', c.name || '', { fontSize: sz * .42 + 'px', background: col }); box.appendChild(nm); nm.style.left = sz * .75 + 'px'; nm.style.top = sz * .7 + 'px';
      return { box, col, sz };
    });
    // 闲置光标在画面四周慢慢游走
    ptrs.slice(1).forEach((p, k) => {
      const spots = Array.from({ length: 8 }, () => [W * (.08 + K.rnd() * .8), H * ((K.rnd() > .5 ? .62 : .12) + K.rnd() * .22)]);
      tl.set(p.box, { x: spots[0][0], y: spots[0][1] }, 0);
      tl.fromTo(p.box, { opacity: 0, scale: .4 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2)', immediateRender: false }, .1 + k * .12);
      spots.slice(1).forEach((s, j) => tl.to(p.box, { x: s[0], y: s[1], duration: 1.6 + K.rnd(), ease: 'sine.inOut' }, .5 + j * 1.9 + k * .4));
    });
    const P0 = ptrs[0], st = K.el('mc-status', '', { fontSize: P0.sz * .4 + 'px', background: P0.col, opacity: .92 });
    P0.box.appendChild(st); st.style.left = P0.sz * .75 + 'px'; st.style.top = -P0.sz * .2 + 'px';
    tl.set(P0.box, { x: W * .3, y: H * .75 }, 0);
    tl.fromTo(P0.box, { opacity: 0, scale: .4 }, { opacity: 1, scale: 1, duration: .3, ease: 'back.out(2)', immediateRender: false }, .1);
    // ---- 逐句打字
    const els = []; let t = .6;
    lines.forEach((s, i) => {
      const e = K.el('mc-line', null, { top: cy - fs * .6 + 'px', fontSize: fs + 'px', opacity: 0 });
      const chs = [...s]; e.innerHTML = chs.map(c => `<span class="mc-ch" style="opacity:0">${c === ' ' ? '&nbsp;' : c.replace(/</g, '&lt;')}</span>`).join('');
      const spans = [...e.querySelectorAll('.mc-ch')];
      spans.forEach(sp => sp.style.opacity = 1); const fw = e.offsetWidth, lx = (W - fw) / 2; e.style.left = lx + 'px';
      spans.forEach(sp => { sp.style.display = 'none'; });
      const cur = document.createElement('span'); cur.className = 'mc-cur'; e.appendChild(cur);
      // 旧句子上推变灰，超过 3 句的淡出
      tl.to(e, { opacity: 1, duration: .01 }, t);
      els.forEach((o, k) => {
        const up = els.length - k;
        tl.to(o, { y: -lh * up, color: oldCol, fontSize: fs * .82 + 'px', opacity: up >= 3 ? 0 : 1, duration: .3, ease: 'power2.out' }, t);
        tl.set(o.querySelector('.mc-cur'), { opacity: 0 }, t);
      });
      els.push(e);
      // 主光标飞到句子末尾附近，换状态词
      const ex = lx + fw + fs * .15;
      tl.to(P0.box, { x: ex, y: cy + fs * .2, duration: .35, ease: 'power2.inOut' }, t - .25);
      tl.call(() => { st.textContent = status[i % status.length] + ' ···'; }, null, t - .2);
      spans.forEach((sp, k) => tl.set(sp, { display: 'inline' }, t + .05 + k * .075));
      const te = t + .05 + chs.length * .075;
      // 选中高亮：句子里出现 marks 里的词，就给那几个字加底色
      const m = marks.find(mk => s.includes(mk));
      let extra = 0;
      if (m) {
        const at = s.indexOf(m), sel = spans.slice([...s.slice(0, at)].length, [...s.slice(0, at)].length + [...m].length);
        tl.call(() => { st.textContent = '划重点 ···'; }, null, te + .1);
        sel.forEach((sp, k) => tl.to(sp, { backgroundColor: selCol, duration: .04 }, te + .15 + k * .04));
        extra = .25 + sel.length * .04;
      }
      t = te + .35 + extra;
    });
    tl.call(() => { st.textContent = '完成 ✓'; }, null, t);
""",
    dur=lambda d: round(0.6 + sum(len(s) * 0.075 + 0.4 for s in (d.get("lines") or [])) + 0.5 * len(d.get("marks") or []) + max(0.5, float(d.get("hold") or 1.5)), 2),
    examples={"sfx-skill": {"lines": ["所以我做了一个", "音效 skill。", "你肯定猜到", "这个视频的音效", "就是 AI 配的"], "marks": ["音效 skill", "AI 配的"], "cursors": [{"name": "Claude"}, {"name": "Codex"}, {"name": "Grok"}], "bg": "dark"},
              "botoffice": {"lines": ["需求只说一次", "Claude 写代码", "Codex 跑测试", "Grok 查资料", "谁卡住了，群里喊你"], "marks": ["只说一次", "群里喊你"],
                            "cursors": [{"name": "Claude"}, {"name": "Codex"}, {"name": "Grok"}, {"name": "你"}], "bg": "dark"},
              "green": {"lines": ["三个 AI", "同时在写"], "marks": ["同时"], "bg": "green"}},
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
