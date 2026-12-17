import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from _mk import make, V, BG

# ---------------- 框架图：pyramid / quadrant / cycle ----------------
make("framework", [V("title", "标题", "PARA：四个文件夹管好所有笔记"), V("mode", "pyramid 金字塔 / quadrant 四象限 / cycle 循环", "quadrant"),
  V("items", "条目 JSON：[{text, sub?}]；金字塔从上到下 3–5 层；四象限按 右上、左上、左下、右下；循环 3–6 个", [{"text": "Projects", "sub": "有截止日期的项目"}, {"text": "Areas", "sub": "长期负责的领域"}, {"text": "Resources", "sub": "感兴趣的资料"}, {"text": "Archives", "sub": "已完成 / 不再活跃"}]),
  V("axes", "四象限坐标轴 JSON：{x:[左,右], y:[下,上]}（可空）", {}), V("highlight", "红笔圈出第几个（0 = 不圈）", "1"), BG],
'''  .it { display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; }
  .it .t { font-weight: 700; line-height: 1.15; }
  .it .s { color: var(--ink-soft); margin-top: .25em; line-height: 1.2; }
  .ax { color: var(--ink-soft); white-space: nowrap; }''',
'''    // 框架图：标题 → 按模式画结构（金字塔逐层 / 四象限坐标 + 四格 / 循环节点 + 弧形箭头）→ 红笔圈重点
    const items = K.parse(K.V.items) || [], n = items.length, mode = K.V.mode || 'pyramid', hi = parseInt(K.V.highlight || '0', 10);
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const top = T.bottom + (portrait ? 100 : 60) * S, bot = H * (portrait ? .9 : .93), cx = W / 2;
    const cells = []; const T0 = 1.3, ST = .8;
    function label(i, x, y, w, h, fsT) {
      const e = K.el('it', null, { left: x + 'px', top: y + 'px', width: w + 'px', height: h + 'px' });
      K.el('t', items[i].text || '', { position: 'static', fontSize: fsT + 'px' }, e);
      if (items[i].sub) K.el('s', items[i].sub, { position: 'static', fontSize: fsT * .6 + 'px' }, e);
      return e;
    }
    if (mode === 'pyramid') {
      const h = bot - top, bw = portrait ? W * .9 : Math.min(W * .62, h * 1.45), lh = h / n;
      items.forEach((it, i) => {
        const w0 = bw * (.22 + .78 * i / n), w1 = bw * (.22 + .78 * (i + 1) / n), y0 = top + i * lh, y1 = y0 + lh - 10 * S;
        const d = `M ${cx - w0 / 2} ${y0} L ${cx + w0 / 2} ${y0} L ${cx + w1 / 2} ${y1} L ${cx - w1 / 2} ${y1} Z`;
        const fill = K.path(d, null, 0, i === 0 ? C('--marker') : C('--card'));
        const p = K.drawable(K.path(d, C('--ink'), K.SW)); const t = T0 + i * ST;
        tl.fromTo(fill, { opacity: 0 }, { opacity: 1, duration: .3 }, t); tl.to(p, { strokeDashoffset: 0, duration: .5 }, t);
        const lw = (w0 + w1) / 2 * .8, fs = Math.min(lh * .32, (portrait ? 62 : 50) * S);
        const e = label(i, cx - lw / 2, y0, lw, lh - 10 * S, fs);
        tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .25);
        cells.push({ x: cx - (w0 + w1) / 4, y: y0, w: (w0 + w1) / 2, h: lh });
      });
    } else if (mode === 'quadrant') {
      const ax = K.parse(K.V.axes) || {}, sz = Math.min(W * (portrait ? .86 : .5), bot - top - 60 * S), x0 = cx - sz / 2, y0 = top + 10 * S;
      [[x0, y0 + sz / 2, x0 + sz, y0 + sz / 2], [cx, y0 + sz, cx, y0]].forEach((l, k) => {
        const p = K.drawable(K.path(K.roughLine(...l, 4 * S), C('--ink'), K.SW)); tl.to(p, { strokeDashoffset: 0, duration: .5 }, 1.1 + k * .2);
        const a = Math.atan2(l[3] - l[1], l[2] - l[0]), L = 24 * S, hd = `M ${l[2]} ${l[3]} L ${l[2] - L * Math.cos(a - .5)} ${l[3] - L * Math.sin(a - .5)} M ${l[2]} ${l[3]} L ${l[2] - L * Math.cos(a + .5)} ${l[3] - L * Math.sin(a + .5)}`;
        const h2 = K.drawable(K.path(hd, C('--ink'), K.SW)); tl.to(h2, { strokeDashoffset: 0, duration: .15 }, 1.55 + k * .2);
      });
      const afs = 34 * S;
      if (ax.x) { [ax.x[0], ax.x[1]].forEach((t, k) => { const e = K.el('ax', t, { fontSize: afs + 'px' }); e.style.left = (k ? x0 + sz - e.offsetWidth : x0) + 'px'; e.style.top = y0 + sz / 2 + 10 * S + 'px'; tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .3 }, 1.7); }); }
      if (ax.y) { [ax.y[0], ax.y[1]].forEach((t, k) => { const e = K.el('ax', t, { fontSize: afs + 'px' }); e.style.left = cx + 14 * S + 'px'; e.style.top = (k ? y0 - 4 * S : y0 + sz - afs * 1.3) + 'px'; tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .3 }, 1.7); }); }
      const q = sz / 2, pos = [[cx, y0], [x0, y0], [x0, y0 + q], [cx, y0 + q]];
      items.slice(0, 4).forEach((it, i) => {
        const [x, y] = pos[i], b = { x: x + 26 * S, y: y + 40 * S, w: q - 52 * S, h: q - 80 * S }, t = 1.9 + i * ST;
        K.card(tl, b, t); const e = label(i, b.x, b.y, b.w, b.h, (portrait ? 58 : 48) * S);
        tl.fromTo(e, { opacity: 0, scale: .9 }, { opacity: 1, scale: 1, duration: .3 }, t + .25); cells.push(b);
      });
    } else {   // cycle
      const R = Math.min(W * (portrait ? .3 : .2), (bot - top) * .36), cy = top + (bot - top) / 2, nw = (portrait ? 330 : 280) * S, nh = (portrait ? 170 : 130) * S;
      items.forEach((it, i) => {
        const a = -Math.PI / 2 + i / n * Math.PI * 2, x = cx + Math.cos(a) * R * (portrait ? 1 : 1.5), y = cy + Math.sin(a) * R;
        const b = { x: x - nw / 2, y: y - nh / 2, w: nw, h: nh }, t = T0 + i * ST;
        K.card(tl, b, t); const e = label(i, b.x, b.y, b.w, b.h, (portrait ? 60 : 46) * S);
        tl.fromTo(e, { opacity: 0 }, { opacity: 1, duration: .3 }, t + .25); cells.push(b);
        K.badge(tl, b.x + 4 * S, b.y + 4 * S, 30 * S, i + 1, t + .15);
        const a1 = a + .5 / n * Math.PI * 2 * .55, a2 = a + 1 / n * Math.PI * 2 - .5 / n * Math.PI * 2 * .55, ex = portrait ? 1 : 1.5;
        let d = ''; for (let k = 0; k <= 16; k++) { const aa = a1 + (a2 - a1) * k / 16; d += (k ? ' L ' : 'M ') + (cx + Math.cos(aa) * R * 1.02 * ex) + ' ' + (cy + Math.sin(aa) * R * 1.02); }
        const arc = K.drawable(K.path(d, C('--pen-blue'), K.SW)); tl.to(arc, { strokeDashoffset: 0, duration: .35 }, t + .5);
        const ax2 = cx + Math.cos(a2) * R * 1.02 * ex, ay2 = cy + Math.sin(a2) * R * 1.02, ta = Math.atan2(Math.cos(a2) * R, -Math.sin(a2) * R * ex), L = 22 * S;
        const hd = K.drawable(K.path(`M ${ax2} ${ay2} L ${ax2 - L * Math.cos(ta - .5)} ${ay2 - L * Math.sin(ta - .5)} M ${ax2} ${ay2} L ${ax2 - L * Math.cos(ta + .5)} ${ay2 - L * Math.sin(ta + .5)}`, C('--pen-blue'), K.SW));
        tl.to(hd, { strokeDashoffset: 0, duration: .12 }, t + .82);
      });
    }
    if (hi >= 1 && hi <= cells.length) {
      const b = cells[hi - 1], t = (mode === 'quadrant' ? 1.9 : T0) + n * ST + .2;
      const p = K.drawable(K.path(K.roughEllipse(b.x + b.w / 2, b.y + b.h / 2, b.w * .58, b.h * .66, 10 * S), C('--pen-red'), K.SW * 1.1));
      tl.to(p, { strokeDashoffset: 0, duration: .6, ease: 'power2.inOut' }, t);
    }
''', {"para-quadrant": {"title": "PARA：四个文件夹管好所有笔记", "mode": "quadrant", "items": [{"text": "Projects", "sub": "有截止日期的项目"}, {"text": "Areas", "sub": "长期负责的领域"}, {"text": "Resources", "sub": "感兴趣的资料"}, {"text": "Archives", "sub": "已完成 / 不再活跃"}], "axes": {"x": ["不紧急", "紧急"], "y": ["不活跃", "活跃"]}, "highlight": 1},
      "learning-pyramid": {"title": "学习金字塔：留存率差多少", "mode": "pyramid", "items": [{"text": "教别人", "sub": "90%"}, {"text": "动手做", "sub": "75%"}, {"text": "讨论", "sub": "50%"}, {"text": "看演示", "sub": "30%"}, {"text": "听讲", "sub": "5%"}], "highlight": 1},
      "content-cycle": {"title": "内容飞轮：越做越轻松", "mode": "cycle", "items": [{"text": "输入", "sub": "读 / 看 / 听"}, {"text": "整理", "sub": "第二大脑"}, {"text": "输出", "sub": "视频 / 文章"}, {"text": "反馈", "sub": "评论 / 数据"}], "highlight": 0}})

# ---------------- 时间线 ----------------
make("timeline", [V("title", "标题", "AI 编程工具这一年"), V("events", "事件 JSON：[{time, text}]，3–6 个", [{"time": "2025.02", "text": "Vibe Coding 一词走红"}, {"time": "2025.05", "text": "Claude Code 正式发布"}, {"time": "2025.09", "text": "Agent 能连续工作数小时"}, {"time": "2026.03", "text": "人人都能做小工具"}]),
  V("highlight", "红笔圈出第几个（0 = 不圈）", "4"), BG],
'''  .tm { font-weight: 700; color: var(--pen-red); white-space: nowrap; }
  .tx { font-weight: 700; line-height: 1.25; }''',
'''    // 时间线：标题 → 主线从头画到尾 → 每个节点依次：圆点弹出 + 时间 + 事件 → 红笔圈重点
    const ev = K.parse(K.V.events) || [], n = ev.length, hi = parseInt(K.V.highlight || '0', 10);
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const top = T.bottom + (portrait ? 100 : 80) * S, bot = H * .92, pts = [];
    if (!portrait) {
      const y = top + (bot - top) * .45, x0 = W * .08, x1 = W * .92;
      const p = K.drawable(K.path(K.roughLine(x0, y, x1, y, 5 * S), C('--ink'), K.SW)); tl.to(p, { strokeDashoffset: 0, duration: .8 }, 1.0);
      ev.forEach((e, i) => pts.push({ x: x0 + (x1 - x0) * (i + .5) / n, y, up: i % 2 === 0 }));
    } else {
      const x = W * .2, y0 = top, y1 = bot;
      const p = K.drawable(K.path(K.roughLine(x, y0, x, y1, 5 * S), C('--ink'), K.SW)); tl.to(p, { strokeDashoffset: 0, duration: .8 }, 1.0);
      ev.forEach((e, i) => pts.push({ x, y: y0 + (y1 - y0) * (i + .5) / n }));
    }
    const boxes = [];
    ev.forEach((e, i) => {
      const P = pts[i], t = 1.5 + i * .8, r = 16 * S;
      const dot = K.path(K.roughEllipse(P.x, P.y, r, r, 2), null, 0, C('--pen-red'));
      tl.fromTo(dot, { scale: 0, transformOrigin: '50% 50%' }, { scale: 1, duration: .3, ease: 'back.out(3)' }, t);
      const fs = (portrait ? 64 : 44) * S, bw = portrait ? W * .68 : (W * .84) / n - 20 * S;
      const tm = K.el('tm', e.time || '', { fontSize: fs * .85 + 'px' }), tx = K.el('tx', e.text || '', { fontSize: fs + 'px', width: bw + 'px' });
      if (!portrait) {
        tm.style.left = P.x - tm.offsetWidth / 2 + 'px'; tx.style.left = P.x - bw / 2 + 'px'; tx.style.textAlign = 'center';
        if (P.up) { tm.style.top = P.y + 30 * S + 'px'; tx.style.top = P.y - 40 * S - tx.offsetHeight + 'px'; }
        else { tm.style.top = P.y - 30 * S - tm.offsetHeight + 'px'; tx.style.top = P.y + 40 * S + 'px'; }
      } else { tm.style.left = tx.style.left = P.x + 50 * S + 'px'; tm.style.top = P.y - tm.offsetHeight - 2 * S + 'px'; tx.style.top = P.y + 6 * S + 'px'; }
      tl.fromTo([tm, tx], { opacity: 0, y: 12 * S }, { opacity: 1, y: 0, duration: .35, stagger: .1 }, t + .15);
      boxes.push(tx);
    });
    if (hi >= 1 && hi <= n) {
      const e = boxes[hi - 1], x = e.offsetLeft, y = e.offsetTop, w = e.offsetWidth, h = e.offsetHeight;
      const p = K.drawable(K.path(K.roughEllipse(x + w / 2, y + h / 2, w * (portrait ? .56 : .6), h * .9 + 20 * S, 8 * S), C('--pen-red'), K.SW * 1.1));
      tl.to(p, { strokeDashoffset: 0, duration: .6 }, 1.5 + n * .8 + .2);
    }
''', {"ai-coding": {"title": "AI 编程工具这一年", "events": [{"time": "2025.02", "text": "Vibe Coding 一词走红"}, {"time": "2025.05", "text": "Claude Code 正式发布"}, {"time": "2025.09", "text": "Agent 能连续工作数小时"}, {"time": "2026.03", "text": "人人都能做小工具"}], "highlight": 4}})

# ---------------- 数据条 / 关键数字 ----------------
make("data-bar", [V("title", "标题", "Apex Dashboard 下载量"), V("mode", "bars 条形图 / big 关键数字", "bars"),
  V("bars", "条形 JSON：[{label, value}]，2–6 条", [{"label": "3 月", "value": 8}, {"label": "6 月", "value": 21}, {"label": "9 月", "value": 45}, {"label": "11 月", "value": 68}]),
  V("unit", "单位", "K"), V("highlight", "高亮第几条（0 = 最大值）", "0"),
  V("big", "关键数字（big 模式）", "68K+"), V("caption", "数字下的说明（big 模式）", "累计下载，仍在增长"), BG],
'''  .lb { font-weight: 700; white-space: nowrap; }
  .vl { font-weight: 700; white-space: nowrap; }
  .big { font-weight: 700; color: var(--pen-red); white-space: nowrap; line-height: 1; }
  .cap { font-weight: 700; text-align: center; }''',
'''    // 数据条：标题 → 条形依次从 0 长到目标值（数字跟着滚动）→ 最高 / 指定条刷红并圈注
    //       big 模式：大数字从 0 滚到目标值 → 荧光笔划说明 → 红笔圈数字
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const top = T.bottom + (portrait ? 110 : 80) * S, bot = H * .9;
    if ((K.V.mode || 'bars') === 'big') {
      const raw = K.V.big || '', m = raw.match(/[\\d.]+/), num = m ? parseFloat(m[0]) : 0, pre = m ? raw.slice(0, m.index) : raw, suf = m ? raw.slice(m.index + m[0].length) : '';
      const dec = m && m[0].includes('.') ? m[0].split('.')[1].length : 0, fs = (portrait ? 290 : 240) * S;
      const bg = K.el('big', raw, { fontSize: fs + 'px' }); bg.style.left = (W - bg.offsetWidth) / 2 + 'px'; bg.style.top = top + (bot - top) * (portrait ? .38 : .32) - fs / 2 + 'px';
      const o = { v: 0 }; tl.fromTo(bg, { opacity: 0, scale: .8 }, { opacity: 1, scale: 1, duration: .4 }, 1.0);
      tl.fromTo(o, { v: 0 }, { v: num, duration: 1.2, ease: 'power2.out', onUpdate: () => { bg.textContent = pre + o.v.toFixed(dec) + suf; } }, 1.0);
      const cap = K.el('cap', null, { fontSize: (portrait ? 72 : 56) * S + 'px', width: W * .8 + 'px', left: W * .1 + 'px' });
      const sp = document.createElement('span'); sp.className = 'kw'; sp.textContent = K.V.caption || ''; cap.appendChild(sp);
      cap.style.top = bg.offsetTop + fs * 1.5 + 'px'; tl.fromTo(cap, { opacity: 0 }, { opacity: 1, duration: .3 }, 2.3); K.animMarks(tl, [sp], 2.5);
      const p = K.drawable(K.path(K.roughEllipse(W / 2, bg.offsetTop + bg.offsetHeight / 2, bg.offsetWidth * (portrait ? .58 : .65), fs * .7, 12 * S), C('--pen-red'), K.SW * 1.1));
      tl.to(p, { strokeDashoffset: 0, duration: .6 }, 3.0);
    } else {
      const bars = K.parse(K.V.bars) || [], n = bars.length, max = Math.max(...bars.map(b => +b.value), 1);
      let hi = parseInt(K.V.highlight || '0', 10); if (!hi) hi = bars.findIndex(b => +b.value === max) + 1;
      const unit = K.V.unit || '', fs = (portrait ? 58 : 42) * S;
      if (!portrait) {   // 竖条
        const x0 = W * .14, x1 = W * .86, base = bot - 60 * S, maxH = base - top - 70 * S, slot = (x1 - x0) / n, bw = Math.min(slot * .55, 200 * S);
        const ax = K.drawable(K.path(K.roughLine(x0 - 20 * S, base, x1 + 20 * S, base, 3 * S), C('--ink'), K.SW)); tl.to(ax, { strokeDashoffset: 0, duration: .5 }, .9);
        bars.forEach((b, i) => {
          const h = maxH * b.value / max, x = x0 + slot * i + (slot - bw) / 2, t = 1.3 + i * .55, red = i + 1 === hi;
          const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); K.svg.appendChild(g);
          K.path(K.roughRect(x, base - h, bw, h, 4 * S), C('--ink'), K.SW * .8, red ? C('--pen-red') : C('--marker'), g);
          tl.fromTo(g, { scaleY: 0, transformOrigin: `50% ${base}px` }, { scaleY: 1, duration: .6, ease: 'power2.out' }, t);
          const lb = K.el('lb', b.label, { fontSize: fs + 'px' }); lb.style.left = x + bw / 2 - lb.offsetWidth / 2 + 'px'; lb.style.top = base + 14 * S + 'px';
          const vl = K.el('vl', b.value + unit, { fontSize: fs + 'px', color: red ? C('--pen-red') : C('--ink') }); vl.style.left = x + bw / 2 - vl.offsetWidth / 2 + 'px'; vl.style.top = base - h - fs * 1.4 + 'px';
          const o = { v: 0 }; tl.fromTo([lb, vl], { opacity: 0 }, { opacity: 1, duration: .2 }, t);
          tl.fromTo(o, { v: 0 }, { v: +b.value, duration: .6, ease: 'power2.out', onUpdate: () => { vl.textContent = (Number.isInteger(+b.value) ? Math.round(o.v) : o.v.toFixed(1)) + unit; } }, t);
        });
      } else {           // 横条
        const lw = 200 * S, x0 = W * .08 + lw, x1 = W * .82, slot = (bot - top) / n, bh = Math.min(slot * .6, 170 * S);
        bars.forEach((b, i) => {
          const w = (x1 - x0) * b.value / max, y = top + slot * i + (slot - bh) / 2, t = 1.3 + i * .55, red = i + 1 === hi;
          const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); K.svg.appendChild(g);
          K.path(K.roughRect(x0, y, w, bh, 4 * S), C('--ink'), K.SW * .8, red ? C('--pen-red') : C('--marker'), g);
          tl.fromTo(g, { scaleX: 0, transformOrigin: `${x0}px 50%` }, { scaleX: 1, duration: .6, ease: 'power2.out' }, t);
          const lb = K.el('lb', b.label, { fontSize: fs + 'px' }); lb.style.left = x0 - 24 * S - lb.offsetWidth + 'px'; lb.style.top = y + bh / 2 - lb.offsetHeight / 2 + 'px';
          const vl = K.el('vl', b.value + unit, { fontSize: fs + 'px', color: red ? C('--pen-red') : C('--ink') }); vl.style.left = x0 + w + 20 * S + 'px'; vl.style.top = y + bh / 2 - vl.offsetHeight / 2 + 'px';
          const o = { v: 0 }; tl.fromTo([lb, vl], { opacity: 0 }, { opacity: 1, duration: .2 }, t);
          tl.fromTo(o, { v: 0 }, { v: +b.value, duration: .6, ease: 'power2.out', onUpdate: () => { vl.textContent = (Number.isInteger(+b.value) ? Math.round(o.v) : o.v.toFixed(1)) + unit; } }, t);
        });
      }
    }
''', {"apex-downloads": {"title": "Apex Dashboard 下载量", "mode": "bars", "bars": [{"label": "3 月", "value": 8}, {"label": "6 月", "value": 21}, {"label": "9 月", "value": 45}, {"label": "11 月", "value": 68}], "unit": "K"},
      "apex-big": {"title": "一个 Obsidian 插件做到了", "mode": "big", "big": "68K+", "caption": "累计下载，仍在增长"}})

# ---------------- 工具卡 ----------------
make("tool-card", [V("name", "工具名", "Obsidian"), V("icon", "图标文字（1–2 字，可空则取名字首字母）", ""),
  V("tagline", "一句话介绍", "本地优先的 Markdown 笔记，搭第二大脑的首选"), V("tags", "标签 JSON", ["免费", "本地存储", "插件生态"]),
  V("features", "亮点 JSON，2–4 条", ["双向链接，笔记自动成网", "上千个社区插件", "数据全在自己电脑里"]), V("footer", "底部（价格 / 网址，可空）", "obsidian.md"), BG],
'''  .nm { font-weight: 700; white-space: nowrap; }
  .tg { font-weight: 700; color: var(--ink); white-space: nowrap; display: flex; align-items: center; justify-content: center; }
  .tline { line-height: 1.35; color: var(--ink-soft); }
  .ft { line-height: 1.3; }
  .ic { font-weight: 700; color: var(--card); display: flex; align-items: center; justify-content: center; }
  .foot { color: var(--pen-blue); font-weight: 700; }''',
'''    // 工具卡：卡片 → 图标章弹出 → 名称（荧光笔）→ 一句话 → 标签逐个贴上 → 亮点逐条打勾 → 底部网址
    const b = portrait ? { x: W * .07, y: H * .2, w: W * .86, h: H * .6 } : { x: W * .12, y: H * .1, w: W * .76, h: H * .8 };
    K.card(tl, b, .2);
    const pad = 70 * S, r = (portrait ? 90 : 80) * S, icx = b.x + pad + r, icy = b.y + pad + r;
    const icon = (K.V.icon || (K.V.name || '?').slice(0, 1)).toUpperCase();
    const disc = K.path(K.roughEllipse(icx, icy, r, r, 4 * S), null, 0, C('--pen-blue'));
    const ic = K.el('ic', icon, { left: icx - r + 'px', top: icy - r + 'px', width: 2 * r + 'px', height: 2 * r + 'px', fontSize: r * (icon.length > 1 ? .8 : 1.1) + 'px' });
    tl.fromTo([disc, ic], { scale: 0, opacity: 0, transformOrigin: '50% 50%' }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(2.5)' }, .5);
    const nx = icx + r + 40 * S, nw = b.x + b.w - pad - nx;
    const nm = K.el('nm', null, { left: nx + 'px', top: icy - r * 1.05 + 'px', fontSize: (portrait ? 100 : 88) * S + 'px' });
    const ns = document.createElement('span'); ns.className = 'kw'; ns.textContent = K.V.name || ''; nm.appendChild(ns);
    while (nm.offsetWidth > nw && parseFloat(nm.style.fontSize) > 40 * S) nm.style.fontSize = parseFloat(nm.style.fontSize) - 4 * S + 'px';
    tl.fromTo(nm, { opacity: 0, x: 20 * S }, { opacity: 1, x: 0, duration: .35 }, .8); K.animMarks(tl, [ns], 1.05);
    const tags = K.parse(K.V.tags) || [], tfs = (portrait ? 38 : 34) * S; let tx = nx;
    tags.forEach((t, i) => {
      const e = K.el('tg', t, { fontSize: tfs + 'px', padding: `${6 * S}px ${18 * S}px` }); const w = e.offsetWidth, h = e.offsetHeight;
      if (tx + w > b.x + b.w - pad) return;
      const tyy = nm.offsetTop + nm.offsetHeight + 12 * S; e.style.left = tx + 'px'; e.style.top = tyy + 'px';
      const p = K.path(K.roughRect(tx, tyy, w, h, 3 * S), C('--ink'), K.SW * .5, i % 2 ? C('--card') : C('--marker'));
      p.setAttribute('opacity', 1); K.layer.appendChild(e);
      tl.fromTo([p, e], { opacity: 0, y: -10 * S }, { opacity: 1, y: 0, duration: .25, ease: 'back.out(2)' }, 1.4 + i * .18); tx += w + 18 * S;
    });
    let y = icy + r + 50 * S;
    const tg = K.el('tline', K.V.tagline || '', { left: b.x + pad + 'px', top: y + 'px', width: b.w - 2 * pad + 'px', fontSize: (portrait ? 58 : 46) * S + 'px' });
    tl.fromTo(tg, { opacity: 0 }, { opacity: 1, duration: .4 }, 2.0); y += tg.offsetHeight + 40 * S;
    const ln = K.drawable(K.path(K.roughLine(b.x + pad, y, b.x + b.w - pad, y, 4 * S), C('--ink'), K.SW * .5)); tl.to(ln, { strokeDashoffset: 0, duration: .3 }, 2.3); y += 40 * S;
    const ffs = (portrait ? 58 : 46) * S;
    (K.parse(K.V.features) || []).forEach((f, i) => {
      const t = 2.6 + i * .45, cy = y + ffs * .65;
      const ck = K.drawable(K.path(K.check(b.x + pad + 24 * S, cy, ffs * .8), C('--pen-red'), K.SW)); tl.to(ck, { strokeDashoffset: 0, duration: .2 }, t);
      const e = K.el('ft', f, { left: b.x + pad + 70 * S + 'px', top: y + 'px', width: b.w - 2 * pad - 70 * S + 'px', fontSize: ffs + 'px' });
      tl.fromTo(e, { opacity: 0, x: 16 * S }, { opacity: 1, x: 0, duration: .3 }, t + .05); y += Math.max(e.offsetHeight, ffs * 1.3) + 22 * S;
    });
    if ((K.V.footer || '').trim()) {
      const ft = K.el('foot', K.V.footer, { fontSize: 40 * S + 'px' }); ft.style.left = b.x + b.w - pad - ft.offsetWidth + 'px'; ft.style.top = b.y + b.h - pad - ft.offsetHeight + 'px';
      tl.fromTo(ft, { opacity: 0 }, { opacity: 1, duration: .3 }, 2.8 + (K.parse(K.V.features) || []).length * .45);
    }
''', {"obsidian": {"name": "Obsidian", "tagline": "本地优先的 Markdown 笔记，搭第二大脑的首选", "tags": ["免费", "本地存储", "插件生态"], "features": ["双向链接，笔记自动成网", "上千个社区插件", "数据全在自己电脑里"], "footer": "obsidian.md"}})

# ---------------- 新闻标题卡 ----------------
make("news-headline", [V("source", "栏目 / 来源标签", "AI 快讯"), V("date", "日期", "2026.12.03"),
  V("headline", "新闻标题", "Anthropic 发布新模型，编程能力再创新高"), V("marks", "重点词", ["编程能力"]),
  V("points", "要点 JSON，0–3 条", ["长任务可连续工作数小时", "价格不变", "今天起全量开放"]), V("credit", "信息来源（可空）", "来源：官方博客"), BG],
'''  .src { font-weight: 700; color: var(--card); display: flex; align-items: center; justify-content: center; white-space: nowrap; }
  .dt { color: var(--ink-soft); font-weight: 700; white-space: nowrap; }
  .hd { font-weight: 700; line-height: 1.35; }
  .pt { line-height: 1.3; }
  .cr { color: var(--ink-soft); }''',
'''    // 新闻标题卡：红色栏目章 + 日期 → 大标题逐行出现 + 荧光笔 → 要点逐条 → 来源
    const b = portrait ? { x: W * .06, y: H * .2, w: W * .88, h: H * .6 } : { x: W * .08, y: H * .1, w: W * .84, h: H * .8 };
    K.card(tl, b, .2);
    const pad = 70 * S, sfs = (portrait ? 46 : 42) * S;
    const sw = ((K.V.source || '').length * sfs + 60 * S), sh = sfs * 1.7;
    const sp = K.path(K.roughRect(b.x + pad, b.y + pad, sw, sh, 3 * S), null, 0, C('--pen-red'));
    const se = K.el('src', K.V.source || '', { left: b.x + pad + 'px', top: b.y + pad + 'px', width: sw + 'px', height: sh + 'px', fontSize: sfs + 'px' });
    tl.fromTo([sp, se], { scale: 0, opacity: 0, transformOrigin: '0% 50%' }, { scale: 1, opacity: 1, duration: .35, ease: 'back.out(2)' }, .5);
    const dt = K.el('dt', K.V.date || '', { fontSize: sfs * .9 + 'px' }); dt.style.left = b.x + b.w - pad - dt.offsetWidth + 'px'; dt.style.top = b.y + pad + (sh - dt.offsetHeight) / 2 + 'px';
    tl.fromTo(dt, { opacity: 0 }, { opacity: 1, duration: .3 }, .7);
    let y = b.y + pad + sh + 50 * S;
    const hd = K.el('hd', null, { left: b.x + pad + 'px', top: y + 'px', width: b.w - 2 * pad + 'px', fontSize: (portrait ? 92 : 76) * S + 'px' });
    const ks = K.markWords(hd, K.V.headline || '', K.parse(K.V.marks) || []);
    tl.fromTo(hd, { opacity: 0, y: 20 * S }, { opacity: 1, y: 0, duration: .5 }, 1.0); K.animMarks(tl, ks, 1.6);
    y += hd.offsetHeight + 40 * S;
    const pts = K.parse(K.V.points) || [];
    if (pts.length) {
      const ln = K.drawable(K.path(K.roughLine(b.x + pad, y, b.x + b.w - pad, y, 4 * S), C('--ink'), K.SW * .5)); tl.to(ln, { strokeDashoffset: 0, duration: .3 }, 2.0); y += 40 * S;
    }
    const pfs = (portrait ? 60 : 46) * S;
    pts.forEach((p, i) => {
      const t = 2.3 + i * .45; K.badge(tl, b.x + pad + 26 * S, y + pfs * .62, 26 * S, i + 1, t);
      const e = K.el('pt', p, { left: b.x + pad + 76 * S + 'px', top: y + 'px', width: b.w - 2 * pad - 76 * S + 'px', fontSize: pfs + 'px' });
      tl.fromTo(e, { opacity: 0, x: 16 * S }, { opacity: 1, x: 0, duration: .3 }, t + .05); y += Math.max(e.offsetHeight, pfs * 1.3) + 22 * S;
    });
    if ((K.V.credit || '').trim()) {
      const cr = K.el('cr', K.V.credit, { fontSize: 34 * S + 'px' }); cr.style.left = b.x + b.w - pad - cr.offsetWidth + 'px'; cr.style.top = b.y + b.h - pad * .8 - cr.offsetHeight + 'px';
      tl.fromTo(cr, { opacity: 0 }, { opacity: 1, duration: .3 }, 2.5 + pts.length * .45);
    }
''', {"model-release": {"source": "AI 快讯", "date": "2026.12.03", "headline": "Anthropic 发布新模型，编程能力再创新高", "marks": ["编程能力"], "points": ["长任务可连续工作数小时", "价格不变", "今天起全量开放"], "credit": "来源：官方博客（示例）"}})

# ---------------- 回顾总结 ----------------
make("recap", [V("title", "标题", "今天这期你学到了"), V("items", "要点 JSON，2–5 条", ["Agent 是能自己把事做完的 AI", "PARA 用四个文件夹管好笔记", "先搭系统，再换工具"]),
  V("cta", "结尾引导（可空）", "觉得有用就点个收藏吧"), BG],
'''  .it { line-height: 1.3; font-weight: 700; }
  .cta { font-weight: 700; white-space: nowrap; color: var(--card); display: flex; align-items: center; justify-content: center; }''',
'''    // 回顾总结：标题 → 便签纸 → 每条 画勾选框 + 打勾 + 文字 → 结尾引导（红色按钮弹出）
    const T = K.title(K.V.title || ''); K.animTitle(tl, T, .2);
    const items = K.parse(K.V.items) || [], n = items.length, fs = (portrait ? 66 : 52) * S, hasC = !!(K.V.cta || '').trim();
    const top = T.bottom + (portrait ? 90 : 60) * S, bot = H * (hasC ? (portrait ? .8 : .78) : .9);
    const w = portrait ? W * .9 : W * .66, x = (W - w) / 2, pad = 60 * S, rowH = Math.min((bot - top - 2 * pad) / n, fs * (portrait ? 3.3 : 2.4));
    const h0 = 0; const h = rowH * n + 2 * pad, y0 = top + (bot - top - h) / 2;
    const note = K.path(K.roughRect(x, y0, w, h, 6 * S), C('--ink'), K.SW * .8, C('--card'));
    tl.fromTo(note, { opacity: 0, rotation: -2, transformOrigin: '50% 50%' }, { opacity: 1, rotation: 0, duration: .35 }, 1.0);
    items.forEach((it, i) => {
      const y = y0 + pad + i * rowH, cy = y + rowH / 2, bs = fs * .9, t = 1.4 + i * .7, bx = x + pad;
      const box = K.drawable(K.path(K.roughRect(bx, cy - bs / 2, bs, bs, 3 * S), C('--ink'), K.SW * .8)); tl.to(box, { strokeDashoffset: 0, duration: .25 }, t);
      const ck = K.drawable(K.path(K.check(bx + bs * .55, cy - bs * .1, bs * 1.1), C('--pen-red'), K.SW * 1.2)); tl.to(ck, { strokeDashoffset: 0, duration: .25 }, t + .3);
      const e = K.el('it', it, { left: bx + bs + 36 * S + 'px', width: w - 2 * pad - bs - 36 * S + 'px', fontSize: fs + 'px' }); e.style.top = cy - e.offsetHeight / 2 + 'px';
      tl.fromTo(e, { opacity: 0, x: 16 * S }, { opacity: 1, x: 0, duration: .3 }, t + .2);
    });
    if (hasC) {
      const cfs = (portrait ? 54 : 48) * S, cw = K.V.cta.length * cfs + 100 * S, ch = cfs * 2, cx = (W - cw) / 2, cy = y0 + h + (portrait ? 90 : 60) * S;
      const p = K.path(K.roughRect(cx, cy, cw, ch, 4 * S), null, 0, C('--pen-red'));
      const e = K.el('cta', K.V.cta, { left: cx + 'px', top: cy + 'px', width: cw + 'px', height: ch + 'px', fontSize: cfs + 'px' });
      tl.fromTo([p, e], { scale: 0, opacity: 0, transformOrigin: '50% 50%' }, { scale: 1, opacity: 1, duration: .4, ease: 'back.out(2.5)' }, 1.6 + n * .7);
      tl.to([p, e], { scale: 1.06, duration: .3, yoyo: true, repeat: 3, ease: 'sine.inOut', transformOrigin: '50% 50%' }, 2.1 + n * .7);
    }
''', {"episode": {"title": "今天这期你学到了", "items": ["Agent 是能自己把事做完的 AI", "PARA 用四个文件夹管好笔记", "先搭系统，再换工具"], "cta": "觉得有用就点个收藏吧"}})
print("ok")
