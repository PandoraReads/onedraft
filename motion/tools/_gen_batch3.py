"""第三批版式：来自对标拆解的入库候选。只取结构和动效思路，HTML 重新实现。"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _mk import make, V, BG

# ---------------- 系列开场卡 ----------------
make("series-open", [V("series", "系列标签", "我看谁不学"), V("title", "大标题", "Obsidian"), V("issue", "期数贴纸", "第 4 期"),
  V("tools_label", "工具区小标题", "这期用到"), V("tools", "本期工具 JSON", ["双链", "Dataview", "Apex 看板"]), BG],
'''  .ser { font-weight: 700; white-space: nowrap; display: flex; align-items: center; gap: .35em; }
  .ser .dot { width: .8em; height: .8em; border-radius: 50%; background: var(--ink); display: inline-block; }
  .big { font-weight: var(--title-weight, 700); white-space: nowrap; line-height: 1; }
  .iss { font-weight: 900; white-space: nowrap; display: flex; align-items: center; justify-content: center; color: var(--ink); }
  .tl { color: var(--ink-soft); white-space: nowrap; }
  .chip { font-weight: 700; white-space: nowrap; display: flex; align-items: center; justify-content: center; }''',
'''    // 系列开场卡：系列标签 → 超大标题 → 期数贴纸（倾斜放大后落定）→ "这期用到"工具胶囊逐个点亮
    const x0 = W * (portrait ? .08 : .07), y0 = H * (portrait ? .3 : .26);
    const ser = K.el('ser', null, { left: x0 + 'px', top: y0 + 'px', fontSize: (portrait ? 64 : 62) * S + 'px' });
    ser.innerHTML = '<span class="dot"></span>'; ser.appendChild(document.createTextNode(K.V.series || ''));
    tl.fromTo(ser, { opacity: 0, x: -20 * S }, { opacity: 1, x: 0, duration: .3 }, .1);
    const big = K.el('big', K.V.title || '', { left: x0 + 'px', top: y0 + 100 * S + 'px', fontSize: (portrait ? 210 : 240) * S + 'px' });
    while (big.offsetWidth > W * (portrait ? .84 : .62) && parseFloat(big.style.fontSize) > 70 * S) big.style.fontSize = parseFloat(big.style.fontSize) - 6 * S + 'px';
    tl.fromTo(big, { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: .35, ease: 'power2.out' }, .15);
    // 期数贴纸：横版放标题右侧，竖版放标题下方
    const ifs = (portrait ? 80 : 80) * S, iw = (K.V.issue || '').length * ifs * .8 + 70 * S, ih = ifs * 1.6;
    const ix = portrait ? x0 : Math.min(x0 + big.offsetWidth + 50 * S, W - iw - 40 * S), iy = portrait ? big.offsetTop + big.offsetHeight + 30 * S : big.offsetTop + (big.offsetHeight - ih) / 2;
    const ish = K.path(K.shape(ix + 8 * S, iy + 10 * S, iw, ih, 3 * S), null, 0, C('--ink'));
    const ibg = K.path(K.shape(ix, iy, iw, ih, 3 * S), C('--ink'), K.SW * .8, C('--marker'));
    const ie = K.el('iss', K.V.issue || '', { left: ix + 'px', top: iy + 'px', width: iw + 'px', height: ih + 'px', fontSize: ifs + 'px' });
    tl.fromTo([ish, ibg, ie], { scale: 1.6, rotation: -14, opacity: 0, transformOrigin: `${ix + iw / 2}px ${iy + ih / 2}px` },
      { scale: 1, rotation: -4, opacity: 1, duration: .45, ease: 'back.out(1.8)' }, .25);
    ie.style.transformOrigin = '50% 50%';
    // 工具胶囊
    const tools = K.parse(K.V.tools) || [], ty = (portrait ? iy + ih + 110 * S : big.offsetTop + big.offsetHeight + 110 * S);
    const tl0 = K.el('tl', K.V.tools_label || '', { left: x0 + 'px', top: ty - 56 * S + 'px', fontSize: 36 * S + 'px' });
    tl.fromTo(tl0, { opacity: 0 }, { opacity: 1, duration: .2 }, .5);
    let cx = x0, cy = ty; const cfs = (portrait ? 52 : 46) * S;
    tools.forEach((t, i) => {
      const e = K.el('chip', t, { fontSize: cfs + 'px', padding: `${10 * S}px ${30 * S}px` }); const w = e.offsetWidth, h = e.offsetHeight;
      if (cx + w > W * .94) { cx = x0; cy += h + 22 * S; }
      e.style.left = cx + 'px'; e.style.top = cy + 'px';
      const pill = K.path(K.roundRect(cx, cy, w, h, h / 2), C('--ink'), K.SW * .7, C('--card'));
      const st = .6 + i * .35;
      tl.fromTo([pill, e], { opacity: 0 }, { opacity: .35, duration: .15 }, .55 + i * .08);
      tl.to([pill, e], { opacity: 1, duration: .15 }, st);
      tl.fromTo([pill, e], { scale: .85, transformOrigin: `${cx + w / 2}px ${cy + h / 2}px` }, { scale: 1, duration: .3, ease: 'back.out(3)' }, st);
      cx += w + 24 * S;
    });
''', {"obsidian-s4": {"series": "我看谁不学", "title": "Obsidian", "issue": "第 4 期", "tools_label": "这期用到", "tools": ["双链", "Dataview", "Apex 看板"]}})

# ---------------- 章节进度条（顶部常驻，绿幕底，抠图叠加） ----------------
make("chapter-bar", [V("chapters", "章节 JSON", ["开场 · 3 个问题", "剪藏插件", "Anywhere", "推荐 Bot", "记忆管家", "收尾"]), V("current", "当前章节（从 1 开始）", "2"),
  V("bg", "背景：green（叠加用）/ paper", "green")],
'''  .seg { font-weight: 700; white-space: nowrap; display: flex; align-items: center; justify-content: center; }''',
'''    // 章节进度条：一排章节胶囊，当前章节变成墨色实心并带入场动画；已完成的章节变浅。叠加时用绿幕抠图。
    const ch = K.parse(K.V.chapters) || [], cur = parseInt(K.V.current || '1', 10), n = ch.length;
    const pad = 24 * S, h = (portrait ? 64 : 58) * S, y = (portrait ? 60 : 22) * S, gap = 10 * S;
    const totalW = W - 2 * pad, w = (totalW - gap * (n - 1)) / n, fs = Math.min(h * .48, w / 8);
    const back = K.path(K.roundRect(pad - 8 * S, y - 8 * S, totalW + 16 * S, h + 16 * S, (h + 16 * S) / 2), null, 0, C('--card'));
    back.setAttribute('opacity', .92);
    ch.forEach((name, i) => {
      const x = pad + i * (w + gap), on = i + 1 === cur, done = i + 1 < cur;
      const p = K.path(K.roundRect(x, y, w, h, h / 2), on ? C('--ink') : 'none', K.SW * .4, on ? C('--ink') : 'none');
      const e = K.el('seg', `${String(i + 1).padStart(2, '0')} ${name}`, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px', fontSize: fs + 'px',
        color: on ? C('--card') : C('--ink-soft'), opacity: done ? .55 : 1 });
      if (on) tl.fromTo([p, e], { scale: .7, opacity: 0, transformOrigin: `${x + w / 2}px ${y + h / 2}px` }, { scale: 1, opacity: 1, duration: .35, ease: 'back.out(2.5)' }, .05);
    });
''', {"chapters-paper": {"chapters": ["开场 · 3 个问题", "剪藏插件", "Anywhere", "推荐 Bot", "记忆管家", "收尾"], "current": 2, "bg": "paper"}})

# ---------------- 导流小卡（角落弹出，绿幕底） ----------------
make("guide-card", [V("label", "小标签", "往期 · 第 3 期"), V("title", "标题", "100 个 Bot 小镇"), V("corner", "位置：tl / tr / bl / br", "tl"),
  V("hold", "停留秒数", "3"), V("bg", "背景：green（叠加用）/ paper", "green")],
'''  .lb { color: var(--ink-soft); white-space: nowrap; font-weight: 700; }
  .tt { font-weight: 900; white-space: nowrap; }
  .th { display: flex; align-items: center; justify-content: center; font-weight: 900; color: var(--ink); }''',
'''    // 导流小卡：从角落弹出 → 停留 → 收回。左侧小方块（期数 / 图标），右侧两行字。
    const lfs = 30 * S, tfs = (portrait ? 46 : 40) * S, pad = 22 * S, th = tfs * 1.3 + lfs * 1.3 + 2 * pad, tw0 = th;
    const lb = K.el('lb', K.V.label || '', { fontSize: lfs + 'px' }), tt = K.el('tt', K.V.title || '', { fontSize: tfs + 'px' });
    const w = tw0 + pad * 2 + Math.max(lb.offsetWidth, tt.offsetWidth) + pad, h = th, m = 36 * S, c = K.V.corner || 'tl';
    const x = c.includes('l') ? m : W - w - m, y = c.includes('t') ? (portrait ? 160 : 90) * S : H - h - m - 80 * S;
    const sh = K.path(K.shape(x + 6 * S, y + 7 * S, w, h, 3 * S), null, 0, C('--ink')); sh.setAttribute('opacity', parseFloat(C('--shadow-alpha') || '.12'));
    const bgp = K.path(K.shape(x, y, w, h, 3 * S), C('--ink'), K.SW * .7, C('--card'));
    const tb = K.path(K.shape(x + pad * .7, y + pad * .7, tw0 - pad * .4, h - pad * 1.4, 2 * S), C('--ink'), K.SW * .5, C('--marker'));
    const num = (K.V.label || '').match(/\\d+/);
    const te = K.el('th', num ? num[0] : '★', { left: x + pad * .7 + 'px', top: y + pad * .7 + 'px', width: tw0 - pad * .4 + 'px', height: h - pad * 1.4 + 'px', fontSize: h * .38 + 'px' });
    lb.style.left = tt.style.left = x + tw0 + pad * 1.5 + 'px'; lb.style.top = y + pad + 'px'; tt.style.top = y + pad + lfs * 1.3 + 'px';
    const all = [sh, bgp, tb, te, lb, tt], dx = c.includes('l') ? -1 : 1, hold = parseFloat(K.V.hold || '3');
    tl.fromTo(all, { x: dx * (w + 80 * S), opacity: 0 }, { x: 0, opacity: 1, duration: .45, ease: 'back.out(1.6)' }, .1);
    tl.to(all, { x: dx * (w + 80 * S), opacity: 0, duration: .35, ease: 'power2.in' }, .55 + hold);
''', {"bot-town": {"label": "往期 · 第 3 期", "title": "100 个 Bot 小镇", "corner": "tl", "hold": 3, "bg": "paper"}})

# ---------------- 痛点 → 方案 ----------------
make("pain-solution", [V("title", "标题", "Bot 越用越多，最怕什么？"), V("pains", "痛点 JSON，2–4 条 [{text, level?: warn}]", [{"text": "越用越多、越杂"}, {"text": "账号丢了，记录全没了", "level": "warn"}, {"text": "想搬去别的 AI，不会迁"}]),
  V("solution", "方案 JSON {name, desc, points[]}", {"name": "记忆管家", "desc": "帮你同步、保留每一个 Bot", "points": ["一键导出人设和规则", "不用装软件，只要一个私有仓库"]}), BG],
'''  .pn { font-weight: 700; line-height: 1.25; display: flex; align-items: center; }
  .sn { font-weight: 900; white-space: nowrap; }
  .sd { font-weight: 700; line-height: 1.3; }
  .sp { line-height: 1.3; }''',
'''    // 痛点 → 方案：标题 → 左（竖版为上）痛点卡骨架 → 逐条填入（警示项红框）→ 右（下）方案卡问号占位 → 黄色方案卡弹出 → 要点打勾
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const pains = K.parse(K.V.pains) || [], sol = K.parse(K.V.solution) || {}, n = pains.length;
    const top = T.bottom + (portrait ? 80 : 60) * S, bot = H * (portrait ? .92 : .9);
    let L, R;
    if (!portrait) { const g = 50 * S, w = (W * .88 - g) / 2; L = { x: W * .06, y: top, w, h: bot - top }; R = { x: W * .06 + w + g, y: top, w, h: bot - top }; }
    else { const g = 60 * S, hh = (bot - top - g); L = { x: W * .06, y: top, w: W * .88, h: hh * .48 }; R = { x: W * .06, y: top + hh * .48 + g, w: W * .88, h: hh * .52 }; }
    const rowG = 26 * S, rh = Math.min((L.h - rowG * (n - 1)) / n, 170 * S), fs = Math.min(rh * .36, (portrait ? 56 : 50) * S);
    const rows = pains.map((p, i) => ({ x: L.x, y: L.y + i * (rh + rowG), w: L.w, h: rh }));
    const sks = rows.map((b, i) => K.skeleton(tl, b, 1.0 + i * .1, false));
    const skR = K.skeleton(tl, R, 1.2);
    rows.forEach((b, i) => {
      const t = 1.6 + i * .7, warn = pains[i].level === 'warn';
      sks[i].hide(t); K.card(tl, b, t, { stroke: warn ? C('--pen-red') : null });
      const e = K.el('pn', (warn ? '⚠  ' : '•  ') + (pains[i].text || ''), { left: b.x + 34 * S + 'px', top: b.y + 'px', width: b.w - 60 * S + 'px', height: b.h + 'px', fontSize: fs + 'px', color: warn ? C('--pen-red') : C('--ink') });
      tl.fromTo(e, { opacity: 0, x: 14 * S }, { opacity: 1, x: 0, duration: .3 }, t + .2);
    });
    const t2 = 1.8 + n * .7; skR.hide(t2);
    K.card(tl, R, t2, { fill: C('--marker') });
    const pad = 56 * S, nf = (portrait ? 96 : 96) * S;
    const nm = K.el('sn', sol.name || '', { left: R.x + pad + 'px', top: R.y + pad + 'px', fontSize: nf + 'px' });
    const ds = K.el('sd', sol.desc || '', { left: R.x + pad + 'px', top: R.y + pad + nf * 1.3 + 'px', width: R.w - 2 * pad + 'px', fontSize: nf * .5 + 'px' });
    tl.fromTo([nm, ds], { opacity: 0, y: 14 * S }, { opacity: 1, y: 0, duration: .35, stagger: .15 }, t2 + .3);
    let y = ds.offsetTop + ds.offsetHeight + 40 * S; const pf = nf * .5;
    (sol.points || []).forEach((p, i) => {
      const tt = t2 + .9 + i * .4;
      const ck = K.drawable(K.path(K.check(R.x + pad + 20 * S, y + pf * .6, pf * .85), C('--ink'), K.SW)); tl.to(ck, { strokeDashoffset: 0, duration: .2 }, tt);
      const e = K.el('sp', p, { left: R.x + pad + 60 * S + 'px', top: y + 'px', width: R.w - 2 * pad - 60 * S + 'px', fontSize: pf + 'px' });
      tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .25 }, tt + .05); y += e.offsetHeight + 14 * S;
    });
''', {"memory-keeper": {"title": "Bot 越用越多，最怕什么？", "pains": [{"text": "越用越多、越杂"}, {"text": "账号丢了，记录全没了", "level": "warn"}, {"text": "想搬去别的 AI，不会迁"}],
      "solution": {"name": "记忆管家", "desc": "帮你同步、保留每一个 Bot", "points": ["一键导出人设和规则", "不用装软件，只要一个私有仓库"]}}})

# ---------------- 品牌片尾卡 ----------------
make("brand-outro", [V("brand", "品牌名", "你的账号名"), V("tag", "黄色胶囊副标题", "AI 工作流 · 第二大脑"), V("slogan", "一句话", "带你把 AI 用进每天的工作和学习"),
  V("bg", "背景：dark / paper", "dark")],
'''  #root.bg-dark { background: #111111; }
  .bn { font-weight: 900; white-space: nowrap; color: #FFFFFF; }
  .tg { font-weight: 900; white-space: nowrap; display: flex; align-items: center; justify-content: center; color: #111111; }
  .sl { white-space: nowrap; color: #D8D8D8; }''',
'''    // 品牌片尾卡：品牌名淡入上浮 → 黄色胶囊弹出 → 一句话淡入
    const dark = (K.V.bg || 'dark') === 'dark';
    const bfs = (portrait ? 104 : 96) * S;
    const bn = K.el('bn', K.V.brand || '', { fontSize: bfs + 'px', color: dark ? '#FFFFFF' : C('--ink') });
    while (bn.offsetWidth > W * .9 && bfs > 40 * S) bn.style.fontSize = parseFloat(bn.style.fontSize) - 4 * S + 'px';
    bn.style.left = (W - bn.offsetWidth) / 2 + 'px'; bn.style.top = H / 2 - bn.offsetHeight - 30 * S + 'px';
    tl.fromTo(bn, { opacity: 0, y: 24 * S }, { opacity: 1, y: 0, duration: .5, ease: 'power2.out' }, .1);
    const tfs = (portrait ? 44 : 40) * S, tg = K.el('tg', K.V.tag || '', { fontSize: tfs + 'px', padding: `${10 * S}px ${34 * S}px` });
    const tw = tg.offsetWidth, th = tg.offsetHeight, tx = (W - tw) / 2, ty = H / 2;
    tg.style.left = tx + 'px'; tg.style.top = ty + 'px';
    const pill = K.path(K.roundRect(tx, ty, tw, th, th / 2), null, 0, '#FFD60A');
    tl.fromTo([pill, tg], { scale: 0, opacity: 0, transformOrigin: `${W / 2}px ${ty + th / 2}px` }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(2.5)' }, .55);
    const sl = K.el('sl', K.V.slogan || '', { fontSize: (portrait ? 40 : 34) * S + 'px', color: dark ? '#D8D8D8' : C('--ink-soft') });
    sl.style.left = (W - sl.offsetWidth) / 2 + 'px'; sl.style.top = ty + th + 50 * S + 'px';
    tl.fromTo(sl, { opacity: 0 }, { opacity: 1, duration: .4 }, .95);
''', {"brand": {"brand": "你的账号名", "tag": "AI 工作流 · 第二大脑", "slogan": "带你把 AI 用进每天的工作和学习", "bg": "dark"}})
print("ok")
