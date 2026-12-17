#!/usr/bin/env python3
"""第六批版式（12-04）：11 个。创意方向参考 awesome-opus5-5-videos（MIT 合集，yihui-dev）里各作者公开提示词的题材，
只取「做什么」的点子，代码为 OneDraft 原创实现（不含对方代码或提示词原文）。署名见 motion/THIRD_PARTY.md。
运行：python3 motion/tools/_gen_batch6.py
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from _gen_batch4 import HEAD, V, T

L = {}
BG = ("bg", "背景：paper / green / white", "paper")

# ---------------------------------------------------------------- 1 聊天对话
L["chat-thread"] = dict(
    label="聊天对话", ref="AOV 聊天界面 / 群聊机器人",
    vars=V(("title", "标题（可空）", "在群里 @ 一下，Bot 就开工"),
           ("app", "聊天窗口名", "AI 工作群（3）"),
           ("messages", "消息 JSON：[{from: me|other|bot, name?, text}]", [
               {"from": "other", "name": "小王", "text": "周报谁来写？😭"},
               {"from": "me", "text": "@Grok Bot 把本周会议记录整理成周报"},
               {"from": "bot", "name": "Grok Bot", "text": "收到！读取 12 份记录中……"},
               {"from": "bot", "name": "Grok Bot", "text": "✓ 周报已生成，按 3 个项目分组，已发到群文件"},
               {"from": "other", "name": "小王", "text": "？？？这就好了"}]),
           BG),
    css="""  .ct-win { overflow: hidden; }
  .ct-head { position: absolute; left: 0; right: 0; top: 0; display: flex; align-items: center; justify-content: center; font-weight: 800; color: var(--ink); border-bottom: 2px solid var(--card-stroke, var(--ink)); }
  .ct-body { position: absolute; left: 0; right: 0; }
  .ct-row { position: absolute; left: 0; right: 0; display: flex; gap: .45em; align-items: flex-start; }
  .ct-row.me { flex-direction: row-reverse; }
  .ct-av { flex: none; width: 1.9em; height: 1.9em; border-radius: 30%; display: flex; align-items: center; justify-content: center; font-weight: 900; font-size: .9em; color: var(--on-accent, #fff); }
  .ct-col { display: flex; flex-direction: column; max-width: 72%; }
  .ct-row.me .ct-col { align-items: flex-end; }
  .ct-nm { font-size: .62em; color: var(--ink-soft); font-weight: 700; margin: 0 .3em .15em; }
  .ct-b { padding: .45em .75em; border-radius: .7em; line-height: 1.35; font-weight: 600; border: 2px solid var(--card-stroke, var(--ink)); background: var(--card); color: var(--ink); }
  .ct-row.me .ct-b { background: var(--accent-fill, var(--marker)); color: var(--on-accent, var(--ink)); border-color: transparent; }
  .ct-row.bot .ct-b { border-color: var(--pen-blue); }
  .ct-typing { display: inline-flex; gap: .25em; padding: .55em .8em; border-radius: .7em; border: 2px solid var(--card-stroke, var(--ink)); background: var(--card); }
  .ct-typing i { width: .38em; height: .38em; border-radius: 50%; background: var(--ink-soft); display: block; }""",
    js="""
    const ms = K.parse(K.V.messages);
    let top = portrait ? H * .1 : H * .07;
    if (K.V.title) { const T = K.title(K.V.title, { size: portrait ? 76 : 66 }); K.animTitle(tl, T, 0.2); top = T.bottom + 40 * S; }
    const w = portrait ? W * .88 : W * .5, x = (W - w) / 2, h = H * .95 - top, t0 = K.V.title ? .9 : .2;
    K.card(tl, { x, y: top, w, h }, t0);
    const win = K.el('ct-win', null, { left: x + 'px', top: top + 'px', width: w + 'px', height: h + 'px', borderRadius: '18px' });
    const fs = (portrait ? 40 : 30) * S, hh = fs * 2.4;
    const head = K.el('ct-head', K.V.app || '', { height: hh + 'px', fontSize: fs * .85 + 'px' }, win);
    tl.fromTo(head, { opacity: 0 }, { opacity: 1, duration: .3 }, t0 + .2);
    const body = K.el('ct-body', null, { top: hh + 'px', height: h - hh + 'px', fontSize: fs + 'px', overflow: 'hidden' }, win);
    const inner = K.el('', null, { position: 'absolute', left: fs * .6 + 'px', right: fs * .6 + 'px', top: 0 }, body);
    const colors = { other: C('--pen-red'), bot: C('--pen-blue'), me: C('--marker') };
    let y = fs * .7, t = t0 + .6, scroll = 0;
    ms.forEach((m) => {
      const who = m.from === 'me' ? 'me' : (m.from === 'bot' ? 'bot' : 'other');
      const row = K.el('ct-row ' + who, null, { top: y + 'px' }, inner);
      const av = K.el('ct-av', who === 'me' ? '我' : ((m.name || (who === 'bot' ? 'AI' : '？'))[0]), { background: colors[who] }, row);
      const col = K.el('ct-col', null, null, row); col.style.position = 'relative';
      if (m.name && who !== 'me') { const nm = K.el('ct-nm', m.name, null, col); nm.style.position = 'relative'; }
      const b = K.el('ct-b', m.text || '', null, col); b.style.position = 'relative';
      const rh = row.offsetHeight;
      if (who !== 'me') {     // 对方先"正在输入"
        const ty = K.el('ct-typing', null, { left: fs * 2.35 + 'px', top: y + (m.name ? fs * .85 : 0) + 'px' }, inner);
        for (let k = 0; k < 3; k++) { const d = document.createElement('i'); ty.appendChild(d); tl.fromTo(d, { y: 0 }, { y: -fs * .18, duration: .18, yoyo: true, repeat: 3, ease: 'sine.inOut' }, t + k * .09); }
        tl.fromTo(ty, { opacity: 0 }, { opacity: 1, duration: .12 }, t); tl.to(ty, { opacity: 0, duration: .08 }, t + .72);
        t += .75;
      }
      const need = y + rh + fs * .7 - (h - hh);
      if (need > scroll) { tl.to(inner, { y: -need, duration: .35, ease: 'power2.out' }, t - .05); scroll = need; }
      tl.fromTo(row, { opacity: 0, y: fs * .6, scale: .92, transformOrigin: who === 'me' ? '100% 100%' : '0% 100%' }, { opacity: 1, y: 0, scale: 1, duration: .32, ease: 'back.out(1.8)' }, t);
      y += rh + fs * .55; t += .75;
    });
""",
    dur=lambda d: round(0.9 + 0.6 + sum(1.5 if m.get("from") != "me" else 0.75 for m in d["messages"]) + 2.0, 2),
    examples={"bot-group": {"title": "在群里 @ 一下，Bot 就开工", "app": "AI 工作群（3）", "messages": [
        {"from": "other", "name": "小王", "text": "周报谁来写？😭"}, {"from": "me", "text": "@Grok Bot 把本周会议记录整理成周报"},
        {"from": "bot", "name": "Grok Bot", "text": "收到！读取 12 份记录中……"}, {"from": "bot", "name": "Grok Bot", "text": "✓ 周报已生成，按 3 个项目分组，已发到群文件"},
        {"from": "other", "name": "小王", "text": "？？？这就好了"}]}},
)

# ---------------------------------------------------------------- 2 通知轰炸
L["notif-stack"] = dict(
    label="通知轰炸", ref="AOV 锁屏通知 / 一夜战报",
    vars=V(("time", "锁屏时间", "09:41"), ("date", "日期", "12月4日 星期五"),
           ("items", "通知 JSON：[{app, icon, text}]", [
               {"app": "邮件", "icon": "✉️", "text": "客户：方案今天能发吗？"}, {"app": "飞书", "icon": "💬", "text": "老板：周报写了吗"},
               {"app": "日历", "icon": "📅", "text": "10:00 周会，还有 15 分钟"}, {"app": "微信", "icon": "🟢", "text": "工作群 99+ 条新消息"},
               {"app": "提醒", "icon": "⏰", "text": "报销截止：今天"}]),
           ("count", "最后未读数字", "128"), ("punch", "最后一句（可空）", "每天早上都是这样？"),
           BG),
    css="""  .ns-time { position: absolute; text-align: center; font-weight: 300; color: var(--title-ink, var(--ink)); letter-spacing: .02em; font-variant-numeric: tabular-nums; }
  .ns-date { position: absolute; text-align: center; color: var(--ink-soft); font-weight: 700; }
  .ns-n { position: absolute; display: flex; align-items: center; gap: .6em; padding: .55em .8em; border-radius: .8em; background: var(--card); border: 2px solid var(--card-stroke, var(--ink)); box-shadow: 0 .25em .8em rgba(0,0,0,.12); }
  .ns-ic { width: 1.7em; height: 1.7em; border-radius: 26%; display: flex; align-items: center; justify-content: center; background: var(--paper); flex: none; }
  .ns-tx { min-width: 0; } .ns-tx b { display: block; font-size: .7em; color: var(--ink-soft); } .ns-tx span { display: block; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .ns-badge { position: absolute; display: flex; align-items: center; justify-content: center; border-radius: 999px; background: var(--pen-red); color: #fff; font-weight: 900; font-variant-numeric: tabular-nums; }
  .ns-p { position: absolute; text-align: center; font-weight: 900; color: var(--title-ink, var(--ink)); }""",
    js="""
    const it = K.parse(K.V.items), n = it.length;
    const tfs = (portrait ? 210 : 150) * S, ty = portrait ? H * .08 : H * .05;
    const tm = K.el('ns-time', K.V.time || '09:41', { left: 0, width: W + 'px', top: ty + 'px', fontSize: tfs + 'px' });
    const dt = K.el('ns-date', K.V.date || '', { left: 0, width: W + 'px', top: ty + tfs * 1.15 + 'px', fontSize: tfs * .2 + 'px' });
    tl.fromTo([tm, dt], { opacity: 0, y: -20 * S }, { opacity: 1, y: 0, duration: .5, stagger: .1 }, .1);
    const w = portrait ? W * .86 : W * .44, x = (W - w) / 2, fs = (portrait ? 38 : 28) * S, nh = fs * 3.2, gap = fs * .4;
    const top = ty + tfs * 1.6, maxShow = Math.max(2, Math.floor((H * (K.V.punch ? .8 : .93) - top) / (nh + gap)));
    it.forEach((m, i) => {
      const t = .7 + i * .55;
      const nd = K.el('ns-n', null, { left: x + 'px', width: w + 'px', top: top + 'px', height: nh + 'px', fontSize: fs + 'px', zIndex: 10 + i });
      nd.innerHTML = `<div class="ns-ic"></div><div class="ns-tx"><b></b><span></span></div>`;
      nd.querySelector('.ns-ic').textContent = m.icon || '🔔'; nd.querySelector('b').textContent = (m.app || '') + ' · 现在'; nd.querySelector('span').textContent = m.text || '';
      tl.fromTo(nd, { opacity: 0, y: -nh * .8, scale: .9 }, { opacity: 1, y: 0, scale: 1, duration: .35, ease: 'back.out(1.6)' }, t);
      // 旧的往下推
      for (let k = 0; k < i; k++) {
        const depth = i - k, el = layer.querySelectorAll('.ns-n')[k];
        const vis = depth < maxShow;
        tl.to(el, { y: (nh + gap) * Math.min(depth, maxShow - 1) + (vis ? 0 : gap * .4), scale: vis ? 1 : .94, opacity: vis ? 1 : 0, duration: .3, ease: 'power2.out' }, t);
      }
    });
    // 角标数字
    const bs = fs * 1.6, bx = x + w - bs * .6, by = top - bs * .45, tb = .7 + n * .55 + .1;
    const bd = K.el('ns-badge', '0', { left: bx + 'px', top: by + 'px', minWidth: bs + 'px', height: bs + 'px', padding: '0 ' + bs * .25 + 'px', fontSize: bs * .5 + 'px', zIndex: 99 });
    const cnt = { v: 0 }, target = parseInt(K.V.count || n, 10) || n, wr = () => { bd.textContent = Math.round(cnt.v); };
    tl.fromTo(bd, { scale: 0 }, { scale: 1, duration: .3, ease: 'back.out(2.5)' }, .75);
    for (let i = 0; i < n; i++) tl.to(cnt, { v: i + 1, duration: .15, onUpdate: wr }, .75 + i * .55);
    tl.to(cnt, { v: target, duration: 1.0, ease: 'power2.in', onUpdate: wr }, tb);
    tl.to(bd, { scale: 1.35, duration: .15, yoyo: true, repeat: 1 }, tb + 1.0);
    if (K.V.punch) {
      const p = K.el('ns-p', K.V.punch, { left: 0, width: W + 'px', top: H * .86 + 'px', fontSize: (portrait ? 64 : 56) * S + 'px' });
      tl.fromTo(p, { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .4, ease: 'power2.out' }, tb + 1.2);
    }
""",
    dur=lambda d: round(0.7 + len(d["items"]) * 0.55 + 0.1 + 1.6 + (0.6 if d.get("punch") else 0) + 1.8, 2),
    examples={"monday": {"time": "09:41", "date": "12月4日 星期五", "items": [
        {"app": "邮件", "icon": "✉️", "text": "客户：方案今天能发吗？"}, {"app": "飞书", "icon": "💬", "text": "老板：周报写了吗"},
        {"app": "日历", "icon": "📅", "text": "10:00 周会，还有 15 分钟"}, {"app": "微信", "icon": "🟢", "text": "工作群 99+ 条新消息"},
        {"app": "提醒", "icon": "⏰", "text": "报销截止：今天"}], "count": "128", "punch": "每天早上都是这样？"}},
)

# ---------------------------------------------------------------- 3 界面变形
L["ui-morph"] = dict(
    label="界面变形", ref="AOV 一个形状变成多个界面状态",
    vars=V(("title", "标题（可空）", "一个按钮背后发生了什么"),
           ("states", "状态 JSON：[{kind: button|loader|search|toggle|card|check, label, text?}]，3–6 个", [
               {"kind": "button", "label": "你点了「生成」", "text": "生成周报"},
               {"kind": "loader", "label": "读取会议记录"},
               {"kind": "search", "label": "检索相关文件", "text": "会议记录 本周"},
               {"kind": "card", "label": "整理成周报", "text": "周报 · 12月第1周"},
               {"kind": "check", "label": "完成"}]),
           BG),
    css="""  .um-box { position: absolute; background: var(--card); border: calc(var(--stroke) * 1.2) solid var(--card-stroke, var(--ink)); overflow: hidden; box-sizing: border-box; }
  .um-c { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-weight: 800; color: var(--ink); white-space: nowrap; }
  .um-box.fill { background: var(--accent-fill, var(--marker)); } .um-box.fill .um-c { color: var(--on-accent, var(--ink)); }
  .um-lbl { position: absolute; text-align: center; font-weight: 800; color: var(--ink); white-space: nowrap; }
  .um-step { position: absolute; text-align: center; color: var(--ink-soft); font-weight: 700; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .um-dot { position: absolute; border-radius: 50%; background: var(--ink-soft); opacity: .35; }
  .um-dot.on { background: var(--pen-red); opacity: 1; }
  .um-line { position: absolute; height: .22em; border-radius: .11em; background: var(--ink-soft); opacity: .4; }""",
    js="""
    const st = K.parse(K.V.states), n = st.length;
    let cy = H * .5;
    if (K.V.title) { const T = K.title(K.V.title); K.animTitle(tl, T, 0.2); cy = (T.bottom + H) / 2 - 40 * S; }
    const fs = (portrait ? 48 : 42) * S, U = (portrait ? 1.15 : 1) * S;
    const dims = { button: [460, 130, 65], loader: [150, 150, 75], search: [760, 120, 60], toggle: [260, 130, 65], card: [620, 380, 34], check: [180, 180, 90] };
    const box = K.el('um-box', null, { left: W / 2 + 'px', top: cy + 'px', width: 10 + 'px', height: 10 + 'px', borderRadius: 5 + 'px' });
    const fill = K.el('', null, { position: 'absolute', inset: 0, background: C('--accent-fill') || C('--marker'), opacity: 0 }, box);
    const dots = st.map((_, i) => K.el('um-dot', null, { left: W / 2 + (i - (n - 1) / 2) * 34 * S - 7 * S + 'px', top: cy + 260 * U + fs * 2.6 + 'px', width: 14 * S + 'px', height: 14 * S + 'px' }));
    const SL = 1.6, t0 = K.V.title ? 1.0 : .3;
    const contents = [];
    st.forEach((s, i) => {
      const [w, h, r] = (dims[s.kind] || dims.button).map(v => v * U), t = t0 + i * SL;
      tl.to(box, { left: W / 2 - w / 2, top: cy - h / 2, width: w, height: h, borderRadius: r, duration: .55, ease: 'expo.inOut' }, t);
      const filled = s.kind === 'button' || s.kind === 'check';
      tl.to(fill, { opacity: filled ? 1 : 0, duration: .25 }, t + .2);
      const c = K.el('um-c', null, { opacity: 0, fontSize: fs + 'px', color: filled ? (C('--on-accent') || C('--ink')) : C('--ink') }, box); contents.push(c);
      if (s.kind === 'button') c.textContent = s.text || '开始';
      else if (s.kind === 'check') { c.textContent = '✓'; c.style.fontSize = h * .55 + 'px'; }
      else if (s.kind === 'loader') {
        const ring = K.el('', null, { position: 'absolute', left: '22%', top: '22%', width: '56%', height: '56%', borderRadius: '50%', boxSizing: 'border-box', border: `${7 * S}px solid ${C('--line') || 'rgba(127,127,127,.25)'}`, borderTopColor: C('--pen-red') }, c);
        tl.fromTo(ring, { rotation: 0 }, { rotation: 720, duration: SL, ease: 'none' }, t + .3);
      } else if (s.kind === 'search') {
        c.style.justifyContent = 'flex-start'; c.style.paddingLeft = h * .4 + 'px'; c.style.fontWeight = 600;
        const ic = document.createElement('span'); ic.textContent = '🔍 '; c.appendChild(ic);
        const tx = document.createElement('span'); c.appendChild(tx); const full = s.text || '搜索…';
        const o = { k: 0 }; tl.to(o, { k: [...full].length, duration: .7, ease: 'none', onUpdate: () => tx.textContent = [...full].slice(0, Math.round(o.k)).join('') }, t + .5);
      } else if (s.kind === 'toggle') {
        const knob = K.el('', null, { position: 'absolute', left: h * .12 + 'px', top: h * .12 + 'px', width: h * .76 + 'px', height: h * .76 + 'px', borderRadius: '50%', background: C('--ink') }, c);
        tl.to(knob, { x: w - h, background: C('--pen-red'), duration: .35, ease: 'back.out(2)' }, t + .8);
      } else if (s.kind === 'card') {
        c.style.alignItems = 'flex-start'; c.style.justifyContent = 'flex-start'; c.style.flexDirection = 'column'; c.style.padding = h * .12 + 'px'; c.style.gap = h * .08 + 'px';
        const hd = document.createElement('div'); hd.textContent = s.text || ''; hd.style.fontSize = fs * 1.0 + 'px'; c.appendChild(hd);
        [.9, .75, .82, .5].forEach((p, k) => { const ln = K.el('um-line', null, { position: 'relative', width: p * 100 + '%', fontSize: fs + 'px' }, c);
          tl.fromTo(ln, { scaleX: 0, transformOrigin: '0 50%' }, { scaleX: 1, duration: .3 }, t + .55 + k * .1); });
      }
      tl.to(contents.slice(0, -1), { opacity: 0, duration: .15 }, t);
      tl.to(c, { opacity: 1, duration: .25 }, t + .4);
      const lbl = K.el('um-lbl', s.label || '', { left: 0, width: W + 'px', top: cy + 260 * U + 'px', fontSize: fs + 'px', opacity: 0 });
      const step = K.el('um-step', `${i + 1} / ${n}`, { left: 0, width: W + 'px', top: cy + 260 * U + fs * 1.5 + 'px', fontSize: fs * .6 + 'px', opacity: 0 });
      tl.fromTo([lbl, step], { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .3 }, t + .2);
      if (i < n - 1) tl.to([lbl, step], { opacity: 0, duration: .15 }, t + SL);
      tl.to(dots[i], { opacity: 1, backgroundColor: C('--pen-red'), scale: 1.3, duration: .2 }, t + .2);
      if (i < n - 1) tl.to(dots[i], { opacity: .35, backgroundColor: C('--ink-soft'), scale: 1, duration: .2 }, t + SL);
    });
    tl.fromTo(box, { scale: 1 }, { scale: 1.08, duration: .18, yoyo: true, repeat: 1, ease: 'power1.inOut' }, t0 + (n - 1) * SL + .55);
""",
    dur=lambda d: round(1.0 + len(d["states"]) * 1.6 + 1.2, 2),
    examples={"generate": {"title": "一个按钮背后发生了什么", "states": [
        {"kind": "button", "label": "你点了「生成」", "text": "生成周报"}, {"kind": "loader", "label": "读取会议记录"},
        {"kind": "search", "label": "检索相关文件", "text": "会议记录 本周"}, {"kind": "card", "label": "整理成周报", "text": "周报 · 12月第1周"},
        {"kind": "check", "label": "完成"}]}},
)

# ---------------------------------------------------------------- 4 配方
L["recipe"] = dict(
    label="配方", ref="AOV 鸡尾酒配方动画",
    vars=V(("title", "标题", "一条好提示词的配方"),
           ("vessel", "容器名（可空）", "提示词"),
           ("items", "配料 JSON：[{name, amount}]，按倒入顺序，2–6 个", [
               {"name": "角色", "amount": "1 句"}, {"name": "背景信息", "amount": "3–5 句"},
               {"name": "具体任务", "amount": "1 段"}, {"name": "输出格式", "amount": "1 份示例"}, {"name": "限制条件", "amount": "少许"}]),
           ("result", "成品一句话（可空）", "照着配，Claude 一次就懂"),
           BG),
    css="""  .rc-lab { position: absolute; display: flex; align-items: baseline; gap: .5em; white-space: nowrap; font-weight: 800; }
  .rc-lab i { font-style: normal; color: var(--ink-soft); font-weight: 700; font-size: .78em; }
  .rc-v { position: absolute; text-align: center; font-weight: 800; color: var(--ink-soft); white-space: nowrap; }
  .rc-r { position: absolute; display: flex; align-items: center; justify-content: center; text-align: center; font-weight: 900; color: var(--on-accent, var(--ink)); line-height: 1.3; }""",
    js="""
    const it = K.parse(K.V.items), n = it.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const top = T.bottom + 60 * S, bot = H * (K.V.result ? (portrait ? .74 : .8) : .92);
    const gh = bot - top, gw = Math.min(gh * .62, W * (portrait ? .42 : .24));
    const gx = portrait ? W * .1 : W * .26, gy = top;
    // 玻璃杯（梯形）
    const inset = gw * .12, wall = `M ${gx} ${gy} L ${gx + inset} ${gy + gh} L ${gx + gw - inset} ${gy + gh} L ${gx + gw} ${gy}`;
    const g = K.drawable(K.path(wall, C('--ink'), K.SW * 1.2)); tl.to(g, { strokeDashoffset: 0, duration: .6 }, .8);
    const vl = K.el('rc-v', K.V.vessel || '', { left: gx + 'px', width: gw + 'px', top: gy + gh + 16 * S + 'px', fontSize: (portrait ? 36 : 30) * S + 'px' });
    tl.fromTo(vl, { opacity: 0 }, { opacity: 1, duration: .3 }, 1.2);
    const cols = ['--pen-red', '--marker', '--pen-blue', '--accent-fill', '--ink-soft', '--pen-red'].map(C);
    const fillTop = gy + gh * .12, lh = (gy + gh - fillTop) / n;
    const lx = gx + gw + (portrait ? 50 : 90) * S, fs = Math.min(lh * .42, (portrait ? 52 : 46) * S);
    const NS = 'http://www.w3.org/2000/svg';
    const xAt = (y) => { const k = (y - gy) / gh; return [gx + inset * k, gx + gw - inset * k]; };
    it.forEach((m, i) => {
      const y1 = gy + gh - i * lh, y0 = y1 - lh, [a0, b0] = xAt(y0), [a1, b1] = xAt(y1), t = 1.3 + i * .9;
      const pad = K.SW * .9;
      const layerP = K.path(`M ${a0 + pad} ${y0} L ${b0 - pad} ${y0} L ${b1 - pad} ${y1 - pad * .6} L ${a1 + pad} ${y1 - pad * .6} Z`, null, 0, cols[i % cols.length]);
      layerP.setAttribute('opacity', .85);
      // 倒入：先一道竖线流下来，再从底往上长
      const stream = K.path(`M ${(gx + gw / 2)} ${gy - 80 * S} L ${(gx + gw / 2)} ${y1}`, cols[i % cols.length], 14 * S);
      K.drawable(stream);
      tl.to(stream, { strokeDashoffset: 0, duration: .3, ease: 'power1.in' }, t);
      tl.to(stream, { opacity: 0, duration: .2 }, t + .55);
      tl.fromTo(layerP, { scaleY: 0, transformOrigin: '50% 100%' }, { scaleY: 1, duration: .45, ease: 'power2.out' }, t + .2);
      const lab = K.el('rc-lab', null, { left: lx + 'px', top: y0 + lh / 2 - fs * .65 + 'px', fontSize: fs + 'px' });
      lab.innerHTML = '<span></span><i></i>'; lab.firstChild.textContent = m.name || ''; lab.lastChild.textContent = m.amount || '';
      const tick = K.path(`M ${b0 + 12 * S} ${y0 + lh / 2} L ${lx - 14 * S} ${y0 + lh / 2}`, C('--ink-soft'), K.SW * .45); K.drawable(tick);
      tl.to(tick, { strokeDashoffset: 0, duration: .25 }, t + .4);
      tl.fromTo(lab, { opacity: 0, x: 30 * S }, { opacity: 1, x: 0, duration: .35, ease: 'power2.out' }, t + .45);
    });
    if (K.V.result) {
      const tr = 1.3 + n * .9 + .3, rw = portrait ? W * .84 : W * .56, rh = (portrait ? 170 : 130) * S;
      const rb = { x: (W - rw) / 2, y: H * .955 - rh, w: rw, h: rh };
      K.card(tl, rb, tr, { fill: C('--accent-fill') || C('--marker') });
      const r = K.el('rc-r', K.V.result, { left: rb.x + 'px', top: rb.y + 'px', width: rw + 'px', height: rh + 'px', fontSize: Math.min(rh * .36, (portrait ? 52 : 50) * S) + 'px' });
      tl.fromTo(r, { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .35 }, tr + .25);
    }
""",
    dur=lambda d: round(1.3 + len(d["items"]) * 0.9 + (1.0 if d.get("result") else 0) + 2.2, 2),
    examples={"prompt": {"title": "一条好提示词的配方", "vessel": "提示词", "items": [
        {"name": "角色", "amount": "1 句"}, {"name": "背景信息", "amount": "3–5 句"}, {"name": "具体任务", "amount": "1 段"},
        {"name": "输出格式", "amount": "1 份示例"}, {"name": "限制条件", "amount": "少许"}], "result": "照着配，Claude 一次就懂"}},
)

# ---------------------------------------------------------------- 5 金句搭建
L["kinetic-quote"] = dict(
    label="金句搭建", ref="AOV 字搭成地板的动态排版",
    vars=V(("lines", "垫底的句子 JSON：[..]，从下往上搭，2–5 句", ["每天花 10 分钟", "把重复的事写成提示词", "再把提示词交给定时任务"]),
           ("final", "最后站在上面的一句", "你就有了一个不下班的同事"),
           ("keywords", "重点词 JSON：[..]（可空）", ["定时任务", "不下班"]),
           BG),
    css="""  .kq-b { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; white-space: nowrap; background: var(--card); border: calc(var(--stroke) * 1.1) solid var(--card-stroke, var(--ink)); color: var(--ink); box-sizing: border-box; }
  .kq-b.alt { background: var(--ink); color: var(--paper); border-color: var(--ink); }
  .kq-f { position: absolute; text-align: center; font-weight: 900; color: var(--title-ink, var(--ink)); white-space: nowrap; }
  .kq-f .kw { background-size: 0% 42%; }
  .kq-n { position: absolute; color: var(--ink-soft); font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; }""",
    js="""
    const ls = K.parse(K.V.lines), n = ls.length, kws = K.parse(K.V.keywords || '[]');
    const maxW = W * (portrait ? .86 : .66), bh = (portrait ? 165 : 150) * S, gap = 12 * S;
    const floor = H * (portrait ? .82 : .86);
    const ground = K.drawable(K.path(`M ${W * .06} ${floor} L ${W * .94} ${floor}`, C('--ink'), K.SW)); tl.to(ground, { strokeDashoffset: 0, duration: .5 }, .1);
    let y = floor;
    ls.forEach((s, i) => {
      const fs = Math.min(bh * .42, maxW / Math.max(4, [...s].length) * .92);
      const b = K.el('kq-b' + (i % 2 ? ' alt' : ''), null, { fontSize: fs + 'px', height: bh + 'px' }); b.textContent = s;
      const w = Math.min(maxW, Math.max(b.offsetWidth + fs * 1.6, maxW * (.98 - i * .1)));
      const x = (W - w) / 2 + (i % 2 ? 1 : -1) * W * .015;
      y -= bh + (i ? gap : 0);
      Object.assign(b.style, { width: w + 'px', left: x + 'px', top: y + 'px' });
      const t = .5 + i * .75;
      tl.fromTo(b, { y: -H * .7, rotation: (i % 2 ? 4 : -4) }, { y: 0, rotation: 0, duration: .5, ease: 'bounce.out' }, t);
      const nm = K.el('kq-n', String(i + 1).padStart(2, '0'), { left: x - 70 * S + 'px', top: y + bh * .3 + 'px', fontSize: 26 * S + 'px' });
      tl.fromTo(nm, { opacity: 0 }, { opacity: 1, duration: .2 }, t + .45);
    });
    const ff = (portrait ? 84 : 78) * S, tf = .5 + n * .75 + .3;
    const f = K.el('kq-f', null, { left: 0, width: W + 'px', fontSize: ff + 'px' });
    const inner = document.createElement('span'); f.appendChild(inner);
    const spans = K.markWords(inner, K.V.final || '', kws);
    let fz = ff; while (inner.offsetWidth > W * .9 && fz > 30 * S) { fz -= 2 * S; f.style.fontSize = fz + 'px'; }
    f.style.top = y - f.offsetHeight - 24 * S + 'px';
    tl.fromTo(f, { opacity: 0, y: -60 * S, scale: 1.1 }, { opacity: 1, y: 0, scale: 1, duration: .45, ease: 'power3.out' }, tf);
    tl.to(layer.querySelectorAll('.kq-b'), { y: 6 * S, duration: .08, yoyo: true, repeat: 1, stagger: .02 }, tf + .4);
    K.animMarks(tl, spans, tf + .6);
""",
    dur=lambda d: round(0.5 + len(d["lines"]) * 0.75 + 0.3 + 0.6 + len(d.get("keywords") or []) * 0.35 + 2.2, 2),
    examples={"coworker": {"lines": ["每天花 10 分钟", "把重复的事写成提示词", "再把提示词交给定时任务"], "final": "你就有了一个不下班的同事", "keywords": ["不下班"]}},
)

# ---------------------------------------------------------------- 6 漏斗
L["funnel"] = dict(
    label="漏斗筛选", ref="AOV 一夜战报：线索→邮件→预约",
    vars=V(("title", "标题", "Bot 一晚上帮你筛了多少人"),
           ("stages", "层 JSON：[{label, value}]，从上到下，2–5 层", [
               {"label": "找到线索", "value": "2000"}, {"label": "发出邮件", "value": "200"},
               {"label": "收到回复", "value": "36"}, {"label": "约到通话", "value": "10"}]),
           ("note", "底部一句（可空）", "你睡觉的时候，它在干活"),
           BG),
    css="""  .fn-v { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .fn-v span { background: var(--card); color: var(--ink); padding: .02em .45em; border-radius: .3em; border: 2px solid var(--card-stroke, var(--ink)); }
  .fn-l { position: absolute; font-weight: 800; color: var(--ink); white-space: nowrap; display: flex; align-items: center; }
  .fn-r { position: absolute; color: var(--ink-soft); font-weight: 700; white-space: nowrap; font-variant-numeric: tabular-nums; }
  .fn-note { position: absolute; text-align: center; font-weight: 800; color: var(--ink-soft); }""",
    js="""
    const st = K.parse(K.V.stages), n = st.length;
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, 0.2);
    const top = T.bottom + 60 * S, bot = H * (K.V.note ? .86 : .93), lh = (bot - top) / n, g = 12 * S;
    const cx = portrait ? W * .5 : W * .42, w0 = W * (portrait ? .86 : .5), w1 = w0 * .26;
    const wAt = (k) => w0 - (w0 - w1) * k;
    const cols = ['--pen-red', '--marker', '--pen-blue', '--accent-fill', '--ink-soft'].map(C);
    st.forEach((s, i) => {
      const y0 = top + i * lh, y1 = y0 + lh - g, a = wAt(i / n) / 2, b = wAt((i + 1) / n) / 2, t = 1.0 + i * .8;
      const p = K.path(`M ${cx - a} ${y0} L ${cx + a} ${y0} L ${cx + b} ${y1} L ${cx - b} ${y1} Z`, C('--card-stroke') || C('--ink'), K.SW * .6, cols[i % cols.length]);
      tl.fromTo(p, { opacity: 0, scaleX: .3, transformOrigin: `${cx}px ${y0}px` }, { opacity: 1, scaleX: 1, duration: .4, ease: 'back.out(1.4)' }, t);
      const fs = Math.min(lh * .36, (portrait ? 64 : 54) * S);
      const v = K.el('fn-v', '0', { left: cx - b + 'px', width: 2 * b + 'px', top: y0 + 'px', height: lh - g + 'px', fontSize: fs + 'px' });
      const target = parseFloat(String(s.value).replace(/[^\\d.]/g, '')) || 0, suf = String(s.value).replace(/[\\d.,]/g, '');
      const vs = document.createElement('span'); v.textContent = ''; v.appendChild(vs); vs.textContent = '0';
      const o = { v: 0 }; tl.to(o, { v: target, duration: .6, ease: 'power2.out', onUpdate: () => vs.textContent = Math.round(o.v).toLocaleString() + suf }, t + .15);
      tl.fromTo(v, { opacity: 0 }, { opacity: 1, duration: .2 }, t + .15);
      const lfs = Math.min(lh * .3, (portrait ? 40 : 40) * S);
      const l = portrait ? K.el('fn-l', s.label || '', { left: cx - a + 'px', width: 2 * a + 'px', justifyContent: 'center', top: y0 + (lh - g) * .72 + 'px', fontSize: lfs * .8 + 'px', color: C('--on-accent') || C('--ink'), opacity: .85 })
                         : K.el('fn-l', s.label || '', { left: cx + a + 40 * S + 'px', top: y0 + (lh - g) / 2 - lfs * .7 + 'px', fontSize: lfs + 'px' });
      tl.fromTo(l, { opacity: 0, x: portrait ? 0 : 20 * S }, { opacity: 1, x: 0, duration: .3 }, t + .3);
      if (i > 0 && !portrait) {
        const prev = parseFloat(String(st[i - 1].value).replace(/[^\\d.]/g, '')) || 1, pct = target / prev * 100;
        const r = K.el('fn-r', `↓ ${pct >= 10 ? Math.round(pct) : pct.toFixed(1)}%`, { left: cx + a + 40 * S + 'px', top: y0 + (lh - g) / 2 + lfs * .65 + 'px', fontSize: lfs * .7 + 'px' });
        tl.fromTo(r, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .5);
      }
      // 掉落的小点
      for (let k = 0; k < 4; k++) {
        const d = K.path(K.roughEllipse(cx + (K.rnd() - .5) * b, y0 - 10 * S, 7 * S, 7 * S, 0), null, 0, C('--ink'));
        tl.fromTo(d, { opacity: 0, y: -lh * .3 }, { opacity: .8, y: lh * .5, duration: .45, ease: 'power1.in' }, t + k * .08);
        tl.to(d, { opacity: 0, duration: .1 }, t + k * .08 + .45);
      }
    });
    if (K.V.note) { const nt = K.el('fn-note', K.V.note, { left: 0, width: W + 'px', top: H * .9 + 'px', fontSize: (portrait ? 46 : 40) * S + 'px' }); tl.fromTo(nt, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, 1.0 + n * .8 + .3); }
""",
    dur=lambda d: round(1.0 + len(d["stages"]) * 0.8 + (0.7 if d.get("note") else 0) + 2.2, 2),
    examples={"leads": {"title": "Bot 一晚上帮你筛了多少人", "stages": [
        {"label": "找到线索", "value": "2000"}, {"label": "发出邮件", "value": "200"}, {"label": "收到回复", "value": "36"}, {"label": "约到通话", "value": "10"}],
        "note": "你睡觉的时候，它在干活"}},
)

# ---------------------------------------------------------------- 7 浏览器演示
L["browser-demo"] = dict(
    label="浏览器演示", ref="AOV 光标点击 / 产品界面演示",
    vars=V(("title", "标题（可空）", "不用翻教程，搜这一句就够"),
           ("url", "地址栏", "x.com/search"),
           ("query", "搜索框里打的字", "Grok Bot 自动化"),
           ("results", "结果 JSON：[{title, desc}]，2–4 条", [
               {"title": "用 Grok Bot 搭群聊助手", "desc": "3 步接入，自动整理群消息"},
               {"title": "定时任务模板合集", "desc": "日报 · 周报 · 资讯摘要"},
               {"title": "常见报错怎么解决", "desc": "权限、频率限制、超时"}]),
           ("pick", "最后点第几条（从 1 开始）", "1"),
           BG),
    css="""  .bw-bar { position: absolute; display: flex; align-items: center; gap: .5em; padding: 0 .8em; color: var(--ink-soft); font-weight: 700; box-sizing: border-box; }
  .bw-bar i { width: .6em; height: .6em; border-radius: 50%; display: block; flex: none; }
  .bw-url { flex: 1; margin-left: .8em; padding: .25em .8em; border-radius: 999px; background: var(--paper); white-space: nowrap; overflow: hidden; }
  .bw-q { position: absolute; display: flex; align-items: center; gap: .4em; padding: 0 .8em; border: 2px solid var(--card-stroke, var(--ink)); border-radius: 999px; background: var(--card); box-sizing: border-box; font-weight: 600; white-space: nowrap; overflow: hidden; }
  .bw-q .caret { width: 2px; height: 1.1em; background: var(--pen-red); display: inline-block; }
  .bw-r { position: absolute; padding: .5em .8em; border-radius: .5em; box-sizing: border-box; border: 2px solid transparent; }
  .bw-r b { display: block; color: var(--pen-blue); font-weight: 800; } .bw-r span { display: block; color: var(--ink-soft); font-size: .72em; margin-top: .2em; }
  .bw-r.hit { border-color: var(--pen-red); background: color-mix(in srgb, var(--marker) 18%, transparent); }
  .bw-cur { position: absolute; z-index: 50; }
  .bw-ripple { position: absolute; border-radius: 50%; border: 3px solid var(--pen-red); z-index: 49; }""",
    js="""
    const rs = K.parse(K.V.results), pick = Math.min(rs.length, Math.max(1, parseInt(K.V.pick || '1', 10))) - 1;
    let top = portrait ? H * .12 : H * .08;
    if (K.V.title) { const T = K.title(K.V.title, { size: portrait ? 76 : 66 }); K.animTitle(tl, T, 0.2); top = T.bottom + 40 * S; }
    const w = portrait ? W * .9 : W * .64, x = (W - w) / 2, h = Math.min(H * .95 - top, portrait ? H * .62 : H * .75), t0 = K.V.title ? .9 : .2;
    K.card(tl, { x, y: top, w, h }, t0);
    const fs = (portrait ? 38 : 30) * S, bh = fs * 2.2;
    const bar = K.el('bw-bar', null, { left: x + 'px', top: top + 'px', width: w + 'px', height: bh + 'px', fontSize: fs * .8 + 'px', borderBottom: `2px solid ${C('--card-stroke') || C('--ink')}` });
    ['--pen-red', '--marker', '--pen-blue'].forEach(k => { const i = document.createElement('i'); i.style.background = C(k); bar.appendChild(i); });
    const u = document.createElement('div'); u.className = 'bw-url mono'; u.textContent = K.V.url || ''; bar.appendChild(u);
    tl.fromTo(bar, { opacity: 0 }, { opacity: 1, duration: .3 }, t0 + .3);
    const qw = w * .8, qh = fs * 2, qx = x + (w - qw) / 2, qy = top + bh + fs * 1.4;
    const q = K.el('bw-q', null, { left: qx + 'px', top: qy + 'px', width: qw + 'px', height: qh + 'px', fontSize: fs + 'px' });
    q.innerHTML = '<span>🔍</span><span class="tx"></span><span class="caret"></span>';
    tl.fromTo(q, { opacity: 0, y: 10 * S }, { opacity: 1, y: 0, duration: .3 }, t0 + .5);
    // 光标（SVG 箭头）
    const cs = 46 * S, cur = K.el('bw-cur', null, { left: 0, top: 0, width: cs + 'px', height: cs * 1.3 + 'px' });
    cur.innerHTML = `<svg viewBox="0 0 20 26" width="100%" height="100%"><path d="M2 2 L2 21 L7 16.5 L10.5 24 L13.5 22.6 L10 15.3 L17 15.3 Z" fill="${C('--card') || '#fff'}" stroke="${C('--ink')}" stroke-width="1.6" stroke-linejoin="round"/></svg>`;
    const click = (t, cx, cy) => { const r = K.el('bw-ripple', null, { left: cx - 20 * S + 'px', top: cy - 20 * S + 'px', width: 40 * S + 'px', height: 40 * S + 'px', opacity: 0 });
      tl.fromTo(r, { scale: .3, opacity: 1 }, { scale: 1.8, opacity: 0, duration: .45 }, t); tl.to(cur, { scale: .85, duration: .08, yoyo: true, repeat: 1 }, t); };
    let t = t0 + .8;
    tl.fromTo(cur, { x: x + w * .9, y: top + h * .9, opacity: 0 }, { opacity: 1, duration: .2 }, t);
    tl.to(cur, { x: qx + qw * .3, y: qy + qh * .45, duration: .6, ease: 'power2.inOut' }, t + .1); t += .75; click(t, qx + qw * .3, qy + qh * .45);
    const tx = q.querySelector('.tx'), full = [...(K.V.query || '')], o = { k: 0 };
    tl.to(o, { k: full.length, duration: Math.min(1.4, full.length * .09), ease: 'none', onUpdate: () => tx.textContent = full.slice(0, Math.round(o.k)).join('') }, t + .15);
    t += .3 + Math.min(1.4, full.length * .09);
    const ry0 = qy + qh + fs * 1.0, rh = Math.min(fs * 2.9, (top + h - ry0 - fs) / rs.length);
    const items = rs.map((r, i) => { const e = K.el('bw-r', null, { left: qx + 'px', width: qw + 'px', top: ry0 + i * rh + 'px', height: rh - 8 * S + 'px', fontSize: fs + 'px' });
      e.innerHTML = '<b></b><span></span>'; e.firstChild.textContent = r.title || ''; e.lastChild.textContent = r.desc || '';
      tl.fromTo(e, { opacity: 0, y: 12 * S }, { opacity: 1, y: 0, duration: .3 }, t + .2 + i * .15); return e; });
    t += .4 + rs.length * .15 + .3;
    const hx = qx + qw * .25, hy = ry0 + pick * rh + fs * .6;
    tl.to(cur, { x: hx, y: hy, duration: .6, ease: 'power2.inOut' }, t); t += .65;
    tl.to(items[pick], { borderColor: C('--pen-red'), backgroundColor: 'rgba(127,127,127,.12)', duration: .15 }, t - .15); click(t, hx, hy);
    tl.to(items[pick], { scale: 1.03, duration: .15, yoyo: true, repeat: 1 }, t);
""",
    dur=lambda d: round(0.9 + 0.8 + 0.75 + 0.3 + min(1.4, len(d["query"]) * 0.09) + 0.7 + len(d["results"]) * 0.15 + 0.65 + 1.8, 2),
    examples={"search": {"title": "不用翻教程，搜这一句就够", "url": "x.com/search", "query": "Grok Bot 自动化", "results": [
        {"title": "用 Grok Bot 搭群聊助手", "desc": "3 步接入，自动整理群消息"}, {"title": "定时任务模板合集", "desc": "日报 · 周报 · 资讯摘要"},
        {"title": "常见报错怎么解决", "desc": "权限、频率限制、超时"}], "pick": "1"}},
)

# ---------------------------------------------------------------- 8 草图到成品
L["sketch-to-real"] = dict(
    label="草图到成品", ref="AOV 一支笔：纸上→蓝图→成品",
    vars=V(("title", "标题（可空）", "从一个想法到能用的工具"),
           ("stages", "三个阶段名 JSON：[..]", ["草图", "蓝图", "成品"]),
           ("name", "成品名字", "周报生成器"),
           ("fields", "成品里的几行 JSON：[..]，2–4 行", ["选择本周会议记录", "按项目自动分组", "一键导出到飞书"]),
           ("cta", "成品按钮文字", "生成"),
           BG),
    css="""  .sr-frame { position: absolute; overflow: hidden; border-radius: 14px; }
  .sr-pane { position: absolute; inset: 0; }
  .sr-lbl { position: absolute; font-weight: 900; white-space: nowrap; letter-spacing: .05em; }
  .sr-tabs { position: absolute; display: flex; gap: .4em; font-weight: 800; white-space: nowrap; }
  .sr-tabs span { padding: .2em .7em; border-radius: 999px; color: var(--ink-soft); border: 2px solid rgba(0,0,0,0); }
  .sr-t { position: absolute; white-space: nowrap; }""",
    js="""
    const sg = K.parse(K.V.stages), fl = K.parse(K.V.fields);
    let top = portrait ? H * .12 : H * .1;
    if (K.V.title) { const T = K.title(K.V.title); K.animTitle(tl, T, 0.2); top = T.bottom + 30 * S; }
    const fs = (portrait ? 40 : 32) * S;
    const tabs = K.el('sr-tabs', null, { left: 0, width: W + 'px', justifyContent: 'center', top: top + 'px', fontSize: fs + 'px' });
    const tabEls = sg.map((s) => { const e = document.createElement('span'); e.textContent = s; tabs.appendChild(e); return e; });
    tabs.style.display = 'flex';
    const fy = top + fs * 2.4, fw = portrait ? W * .84 : W * .56, fh = Math.min(H * .94 - fy, fw * (portrait ? 1.15 : .62)), fx = (W - fw) / 2;
    const frame = K.el('sr-frame', null, { left: fx + 'px', top: fy + 'px', width: fw + 'px', height: fh + 'px' });
    const NS = 'http://www.w3.org/2000/svg';
    // 三层：纸 / 蓝图 / 成品，后一层用 clip-path 从左往右擦出
    const looks = [
      { bg: C('--paper'), line: C('--ink'), dash: '', w: 3.2, rough: 7, fill: 'none', txt: C('--ink-soft') },
      { bg: '#1B3ED2', line: '#E8F0FF', dash: '', w: 1.6, rough: 0, fill: 'none', txt: '#E8F0FF' },
      { bg: C('--card'), line: C('--card-stroke') || C('--ink'), dash: '', w: 2.2, rough: 0, fill: C('--paper'), txt: C('--ink') }];
    const panes = looks.map((L, li) => {
      const p = K.el('sr-pane', null, { background: L.bg }, frame);
      const s = document.createElementNS(NS, 'svg'); s.setAttribute('width', fw); s.setAttribute('height', fh); s.style.position = 'absolute'; p.appendChild(s);
      const P = (d, f, sw) => K.path(d, L.line, (sw || L.w) * S, f || 'none', s);
      const pad = fw * .08, rr = (x, y, w, h) => L.rough ? K.roughRect(x, y, w, h, L.rough * S) : K.roundRect(x, y, w, h, li === 2 ? 12 * S : 2 * S);
      if (li === 1) { for (let gx = 0; gx < fw; gx += 40 * S) K.path(`M ${gx} 0 L ${gx} ${fh}`, 'rgba(232,240,255,.12)', 1, 'none', s); for (let gy = 0; gy < fh; gy += 40 * S) K.path(`M 0 ${gy} L ${fw} ${gy}`, 'rgba(232,240,255,.12)', 1, 'none', s); }
      const items = [];
      items.push(P(rr(pad, pad, fw - 2 * pad, fh * .14), li === 2 ? C('--accent-fill') || C('--marker') : 'none'));
      const rowH = (fh * .58) / Math.max(1, fl.length);
      fl.forEach((_, k) => { const y = pad + fh * .2 + k * rowH; items.push(P(rr(pad, y, fh * .07, fh * .07), li === 2 ? C('--pen-blue') : 'none')); items.push(P(L.rough ? K.roughLine(pad + fh * .11, y + fh * .035, fw - pad, y + fh * .035, 4 * S) : `M ${pad + fh * .11} ${y + fh * .035} L ${fw - pad} ${y + fh * .035}`, 'none', li === 2 ? .8 : null)); });
      const bw = fw * .3, bh = fh * .11, bx = fw - pad - bw, by = fh - pad - bh;
      items.push(P(rr(bx, by, bw, bh), li === 2 ? C('--pen-red') : 'none'));
      if (li === 1) { // 标注尺寸
        K.path(`M ${pad} ${fh - pad * .45} L ${fw - pad} ${fh - pad * .45}`, '#E8F0FF', 1.2 * S, 'none', s).setAttribute('stroke-dasharray', `${6 * S} ${5 * S}`);
        const dl = K.el('sr-t mono', `${Math.round(fw / S)} × ${Math.round(fh / S)}`, { left: fw / 2 - 60 * S + 'px', top: fh - pad * .45 - fs * .9 + 'px', fontSize: fs * .5 + 'px', color: '#E8F0FF' }, p);
      }
      if (li === 2) {
        const nm = K.el('sr-t', K.V.name || '', { left: pad * 1.5 + 'px', top: pad + fh * .035 + 'px', fontSize: fh * .065 + 'px', fontWeight: 900, color: C('--on-accent') || C('--ink') }, p);
        fl.forEach((f, k) => K.el('sr-t', f, { left: pad + fh * .11 + 'px', top: pad + fh * .2 + k * rowH - fh * .005 + 'px', fontSize: fh * .05 + 'px', fontWeight: 700, color: C('--ink'), background: C('--card'), paddingRight: '.4em' }, p));
        K.el('sr-t', K.V.cta || '', { left: bx + 'px', width: bw + 'px', textAlign: 'center', top: by + bh * .18 + 'px', fontSize: bh * .45 + 'px', fontWeight: 900, color: '#fff' }, p);
      }
      return { p, items };
    });
    const t0 = K.V.title ? 1.0 : .3, SL = 1.7;
    panes.forEach((pn, i) => {
      const t = t0 + i * SL;
      if (i === 0) { tl.fromTo(pn.p, { opacity: 0 }, { opacity: 1, duration: .2 }, t); pn.items.forEach((it, k) => { K.drawable(it); tl.to(it, { strokeDashoffset: 0, duration: .35 }, t + .15 + k * .1); }); }
      else { tl.fromTo(pn.p, { clipPath: 'inset(0 100% 0 0)' }, { clipPath: 'inset(0 0% 0 0)', duration: .7, ease: 'power2.inOut' }, t); }
      tl.to(tabEls[i], { color: C('--ink'), borderColor: C('--ink'), duration: .2 }, t);
      if (i) tl.to(tabEls[i - 1], { color: C('--ink-soft'), borderColor: 'rgba(0,0,0,0)', duration: .2 }, t);
    });
    tl.fromTo(frame, { scale: 1 }, { scale: 1.03, duration: .2, yoyo: true, repeat: 1 }, t0 + 2 * SL + .8);
""",
    dur=lambda d: round(1.0 + 3 * 1.7 + 1.6, 2),
    examples={"tool": {"title": "从一个想法到能用的工具", "stages": ["草图", "蓝图", "成品"], "name": "周报生成器",
                       "fields": ["选择本周会议记录", "按项目自动分组", "一键导出到飞书"], "cta": "生成"}},
)

# ---------------------------------------------------------------- 9 透视揭秘
L["xray-reveal"] = dict(
    label="透视揭秘", ref="AOV X 光聚光灯揭开内部结构",
    vars=V(("title", "标题（可空）", "你看到的 vs 它实际在做的"),
           ("surface", "表面这一层（一句话）", "「帮我写周报」"),
           ("surface_label", "表面标签", "你看到的"),
           ("inside", "里面那一层 JSON：[..]，3–6 条", ["读取 12 份会议记录", "识别 3 个项目", "抽出进展和风险", "按模板排版", "存到飞书文档"]),
           ("inside_label", "里层标签", "它实际在做的"),
           BG),
    css="""  .xr-l { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; box-sizing: border-box; border-radius: 16px; }
  .xr-top { background: var(--card); border: calc(var(--stroke) * 1.2) solid var(--card-stroke, var(--ink));
    -webkit-mask-image: radial-gradient(circle at var(--mx) var(--my), transparent var(--mr), #000 calc(var(--mr) + 2px)); mask-image: radial-gradient(circle at var(--mx) var(--my), transparent var(--mr), #000 calc(var(--mr) + 2px)); }
  .xr-in { background: var(--ink); color: var(--paper); gap: .5em; }
  .xr-in div { font-weight: 700; white-space: nowrap; font-family: 'SF Mono', Menlo, 'Noto Sans Mono CJK SC', monospace; }
  .xr-in div::before { content: '› '; color: var(--marker); }
  .xr-s { font-weight: 900; white-space: nowrap; color: var(--ink); }
  .xr-tag { position: absolute; font-weight: 800; padding: .15em .6em; border-radius: .4em; white-space: nowrap; }
  .xr-ring { position: absolute; border-radius: 50%; border: 4px solid var(--pen-red); box-sizing: border-box; pointer-events: none; }""",
    js="""
    const ins = K.parse(K.V.inside);
    let top = portrait ? H * .14 : H * .1;
    if (K.V.title) { const T = K.title(K.V.title); K.animTitle(tl, T, 0.2); top = T.bottom + 70 * S; }
    const w = portrait ? W * .86 : W * .62, h = Math.min(H * .92 - top, portrait ? H * .5 : H * .62), x = (W - w) / 2;
    const box = K.el('', null, { left: x + 'px', top: top + 'px', width: w + 'px', height: h + 'px' });
    const fsI = Math.min((portrait ? 42 : 36) * S, h / (ins.length + 2) * .55);
    const inn = K.el('xr-l xr-in', null, { fontSize: fsI + 'px' }, box); inn.style.position = 'absolute';
    ins.forEach((s) => { const d = document.createElement('div'); d.textContent = s; inn.appendChild(d); });
    const topL = K.el('xr-l xr-top', null, { '--mx': '-20%', '--my': '50%', '--mr': '0px' }, box); topL.style.position = 'absolute';
    const sfs = Math.min((portrait ? 84 : 80) * S, w / Math.max(4, [...(K.V.surface || '')].length) * .9);
    const s = K.el('xr-s', K.V.surface || '', { fontSize: sfs + 'px' }, topL); s.style.position = 'relative';
    const t0 = K.V.title ? 1.0 : .3;
    tl.fromTo(box, { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .45, ease: 'power2.out' }, t0);
    const tg1 = K.el('xr-tag', K.V.surface_label || '', { left: x + 'px', top: top - 56 * S + 'px', fontSize: 30 * S + 'px', background: C('--accent-fill') || C('--marker'), color: C('--on-accent') || C('--ink') });
    tl.fromTo(tg1, { opacity: 0 }, { opacity: 1, duration: .3 }, t0 + .3);
    const R = Math.min(w, h) * .28;
    const ring = K.el('xr-ring', null, { width: 2 * R + 'px', height: 2 * R + 'px', left: 0, top: 0, opacity: 0 });
    const pos = { px: -0.2, py: .5, r: 0 };
    const upd = () => { topL.style.setProperty('--mx', pos.px * 100 + '%'); topL.style.setProperty('--my', pos.py * 100 + '%'); topL.style.setProperty('--mr', pos.r + 'px');
      ring.style.left = x + pos.px * w - pos.r + 'px'; ring.style.top = top + pos.py * h - pos.r + 'px'; ring.style.width = ring.style.height = 2 * pos.r + 'px'; };
    upd();
    const ts = t0 + 1.0;
    tl.set(ring, { opacity: 1 }, ts);
    tl.to(pos, { r: R, px: .15, duration: .5, ease: 'power2.out', onUpdate: upd }, ts);
    tl.to(pos, { px: .5, py: .38, duration: .9, ease: 'sine.inOut', onUpdate: upd }, ts + .5);
    tl.to(pos, { px: .82, py: .62, duration: .9, ease: 'sine.inOut', onUpdate: upd }, ts + 1.4);
    tl.to(pos, { px: .5, py: .5, r: Math.hypot(w, h), duration: .8, ease: 'power2.in', onUpdate: upd }, ts + 2.4);
    tl.to(ring, { opacity: 0, duration: .3 }, ts + 2.7);
    const tg2 = K.el('xr-tag', K.V.inside_label || '', { left: x + w - 10 * S + 'px', top: top - 56 * S + 'px', fontSize: 30 * S + 'px', background: C('--pen-red'), color: '#fff', transform: 'translateX(-100%)' });
    tl.fromTo(tg2, { opacity: 0 }, { opacity: 1, duration: .3 }, ts + 2.9);
    tl.fromTo(inn.children, { x: -14 * S }, { x: 0, duration: .25, stagger: .08 }, ts + 2.9);
""",
    dur=lambda d: round(1.0 + 1.0 + 3.3 + 2.0, 2),
    examples={"weekly": {"title": "你看到的 vs 它实际在做的", "surface": "「帮我写周报」", "surface_label": "你看到的",
                         "inside": ["读取 12 份会议记录", "识别 3 个项目", "抽出进展和风险", "按模板排版", "存到飞书文档"], "inside_label": "它实际在做的"}},
)

# ---------------------------------------------------------------- 10 大数字
L["hero-stat"] = dict(
    label="大数字", ref="AOV 数字翻滚计数",
    vars=V(("pre", "数字上面一行", "用了一个月，我省下了"),
           ("number", "数字（只写数字）", "1280"),
           ("unit", "单位", "分钟"),
           ("sub", "下面一句（可空）", "≈ 21 个小时，差不多三个工作日"),
           ("chip", "角标（可空）", "↑ 每周 5 小时"),
           BG),
    css="""  .hs-pre, .hs-sub { position: absolute; text-align: center; font-weight: 800; white-space: nowrap; }
  .hs-pre { color: var(--ink); } .hs-sub { color: var(--ink-soft); }
  .hs-num { position: absolute; display: flex; align-items: flex-end; justify-content: center; font-weight: 900; color: var(--title-ink, var(--ink)); line-height: 1; font-variant-numeric: tabular-nums; }
  .hs-col { overflow: hidden; height: 1em; display: inline-block; }
  .hs-col > div { display: flex; flex-direction: column; } .hs-col span { height: 1em; display: block; text-align: center; }
  .hs-unit { font-size: .3em; margin-left: .25em; margin-bottom: .12em; color: var(--ink); }
  .hs-chip { position: absolute; font-weight: 900; padding: .25em .7em; border-radius: 999px; background: var(--pen-red); color: #fff; white-space: nowrap; }""",
    js="""
    const num = String(K.V.number || '0').replace(/[^\\d]/g, '') || '0', digs = [...num];
    const nf = Math.min((portrait ? 300 : 300) * S, W * .82 / (digs.length * .62 + 1));
    const cy = H * (portrait ? .44 : .46);
    const pre = K.el('hs-pre', K.V.pre || '', { left: 0, width: W + 'px', top: cy - nf * .5 - (portrait ? 110 : 90) * S + 'px', fontSize: (portrait ? 56 : 50) * S + 'px' });
    tl.fromTo(pre, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .4 }, .2);
    const box = K.el('hs-num', null, { left: 0, width: W + 'px', top: cy - nf * .5 + 'px', fontSize: nf + 'px', height: nf + 'px' });
    digs.forEach((d, i) => {
      const col = document.createElement('div'); col.className = 'hs-col'; const st = document.createElement('div'); col.appendChild(st);
      const loops = 2 + (digs.length - i) % 3;
      for (let k = 0; k <= loops * 10 + +d; k++) { const s = document.createElement('span'); s.textContent = k % 10; st.appendChild(s); }
      box.appendChild(col);
      if ((digs.length - i) % 3 === 0 && i) { const c = document.createElement('span'); c.textContent = ','; c.style.width = '.3em'; box.insertBefore(c, col); }
      tl.fromTo(st, { y: 0 }, { y: -(loops * 10 + +d) * nf, duration: 1.4 + i * .12, ease: 'power3.out' }, .6);
    });
    const u = document.createElement('span'); u.className = 'hs-unit'; u.textContent = K.V.unit || ''; box.appendChild(u);
    tl.fromTo(u, { opacity: 0 }, { opacity: 1, duration: .3 }, 1.6);
    const te = .6 + 1.4 + digs.length * .12;
    const ul = K.drawable(K.path(K.roughLine(W * .5 - box.firstChild.offsetLeft * 0 - W * .25, cy + nf * .58, W * .75, cy + nf * .58, 6 * S), C('--pen-red'), K.SW * 1.4));
    tl.to(ul, { strokeDashoffset: 0, duration: .4 }, te);
    if (K.V.sub) { const sb = K.el('hs-sub', K.V.sub, { left: 0, width: W + 'px', top: cy + nf * .75 + 'px', fontSize: (portrait ? 44 : 40) * S + 'px' }); tl.fromTo(sb, { opacity: 0 }, { opacity: 1, duration: .4 }, te + .3); }
    if (K.V.chip) { const ch = K.el('hs-chip', K.V.chip, { top: cy + nf * .75 + (K.V.sub ? 90 : 10) * S + 'px', fontSize: (portrait ? 40 : 36) * S + 'px' });
      ch.style.left = (W - ch.offsetWidth) / 2 + 'px';
      tl.fromTo(ch, { scale: 0, rotation: -30 }, { scale: 1, rotation: -4, duration: .4, ease: 'back.out(2.5)' }, te + .5); }
""",
    dur=lambda d: round(0.6 + 1.4 + len(str(d["number"])) * 0.12 + 1.0 + 2.0, 2),
    examples={"saved": {"pre": "用了一个月，我省下了", "number": "1280", "unit": "分钟", "sub": "≈ 21 个小时，差不多三个工作日", "chip": "↑ 每周 5 小时"}},
)

# ---------------------------------------------------------------- 11 出框
L["frame-break"] = dict(
    label="冲出画框", ref="AOV 海报冲破自己的画框",
    vars=V(("kicker", "小字（可空）", "第 3 期"), ("title", "海报标题", "别再手动整理了"),
           ("hero", "冲出来的东西（emoji 或 1–3 个字）", "🤖"), ("sub", "冲出后的一句（可空）", "让 Bot 替你干"),
           BG),
    css="""  .fb-k { position: absolute; font-weight: 800; letter-spacing: .2em; color: var(--ink-soft); white-space: nowrap; text-align: center; }
  .fb-t { position: absolute; font-weight: 900; color: var(--title-ink, var(--ink)); text-align: center; line-height: 1.15; }
  .fb-h { position: absolute; display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--pen-red); line-height: 1; z-index: 10; }
  .fb-s { position: absolute; text-align: center; font-weight: 900; white-space: nowrap; z-index: 11; }
  .fb-s span { background: var(--accent-fill, var(--marker)); color: var(--on-accent, var(--ink)); padding: .1em .5em; }""",
    js="""
    const fw = portrait ? W * .62 : W * .22, fh = fw * 1.36, fx = (W - fw) / 2, fy = portrait ? (H - fh) / 2 - 120 * S : H * .06;
    const c = K.card(tl, { x: fx, y: fy, w: fw, h: fh }, .2);
    const k = K.el('fb-k', K.V.kicker || '', { left: fx + 'px', width: fw + 'px', top: fy + fh * .07 + 'px', fontSize: fw * .05 + 'px' });
    const t = K.el('fb-t', K.V.title || '', { left: fx + fw * .08 + 'px', width: fw * .84 + 'px', top: fy + fh * .14 + 'px', fontSize: fw * .11 + 'px' });
    tl.fromTo([k, t], { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .35, stagger: .1 }, .6);
    const hs = fw * .42, hx = fx + fw / 2, hy = fy + fh * .64;
    const h = K.el('fb-h', K.V.hero || '★', { left: hx - hs / 2 + 'px', top: hy - hs / 2 + 'px', width: hs + 'px', height: hs + 'px', fontSize: hs * ([...(K.V.hero || '★')].length > 1 && !/\\p{Extended_Pictographic}/u.test(K.V.hero) ? .5 : .85) + 'px' });
    tl.fromTo(h, { scale: 0 }, { scale: 1, duration: .35, ease: 'back.out(2)' }, 1.0);
    // 抖两下，然后冲出画框
    tl.to(h, { x: 8 * S, duration: .05, yoyo: true, repeat: 5 }, 1.6);
    const tb = 2.0;
    const cracks = [];
    for (let i = 0; i < 7; i++) { const a = -Math.PI * .1 - i * Math.PI * .13, r0 = fw * .18, r1 = fw * (.35 + K.rnd() * .25);
      const p = K.drawable(K.path(K.roughLine(hx + Math.cos(a) * r0, fy + fh * .98 - fh * .02 + Math.sin(a) * r0 * .3 - (fy + fh - hy) * .0, hx + Math.cos(a) * r1, fy + fh + Math.sin(a) * r1 * .35, 5 * S), C('--ink'), K.SW * .7));
      cracks.push(p); tl.to(p, { strokeDashoffset: 0, duration: .15 }, tb + .05 + i * .015); }
    tl.to(h, { scale: 1.9, y: fh * .3, duration: .35, ease: 'back.out(1.4)' }, tb);
    tl.to(c.face, { scale: .97, transformOrigin: '50% 50%', duration: .08, yoyo: true, repeat: 1 }, tb);
    tl.to(['#layer', '#ink'], { x: 10 * S, duration: .04, yoyo: true, repeat: 5 }, tb);
    if (K.V.sub) { const s = K.el('fb-s', null, { left: 0, width: W + 'px', top: H * (portrait ? .86 : .88) + 'px', fontSize: (portrait ? 64 : 54) * S + 'px' });
      const sp = document.createElement('span'); sp.textContent = K.V.sub; s.appendChild(sp);
      tl.fromTo(s, { opacity: 0, scale: 1.4 }, { opacity: 1, scale: 1, duration: .3, ease: 'power3.out' }, tb + .5); }
""",
    dur=lambda d: round(2.0 + 0.8 + (0.4 if d.get("sub") else 0) + 2.0, 2),
    examples={"bot": {"kicker": "第 3 期", "title": "别再手动整理了", "hero": "🤖", "sub": "让 Bot 替你干"}},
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
