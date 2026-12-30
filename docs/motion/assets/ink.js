/* OneDraft 版式公共工具：变量读取、确定性随机、手绘线条、标题自适应。
 * 原创（OneDraft 项目）。各版式 <script src="ink.js"> 后调用 window.OCInk.init(W, H)。
 * 注意：源码里不要出现 HyperFrames 读变量接口的名字（无头渲染会卡死）。 */
(function () {
  function init(W, H) {
    const DECL = JSON.parse(document.documentElement.getAttribute('data-composition-variables') || '[]');
    const V = Object.assign(Object.fromEntries(DECL.map(d => [d.id, d.default])), window.__OC_VARS || {});
    const portrait = H > W, S = Math.min(W, H) / 1080;
    const css = getComputedStyle(document.documentElement);
    const C = k => css.getPropertyValue(k).trim();
    const rough = parseFloat(C('--roughness') || '1');
    const SW = parseFloat(C('--stroke')) * S;
    const root = document.getElementById('root');
    const bg = String(V.bg || 'paper').trim();
    const bgNorm = /^(paper|green|white|transparent)$/.test(bg) ? bg : 'paper';
    root.classList.add('bg-' + bgNorm);
    if (bgNorm === 'transparent') document.documentElement.classList.add('bg-transparent');
    const svg = document.getElementById('ink'), layer = document.getElementById('layer');
    const NS = 'http://www.w3.org/2000/svg';

    let seed = 0; for (const ch of JSON.stringify(V)) seed = (seed * 31 + ch.charCodeAt(0)) | 0;
    function rnd() { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }
    const j = a => (rnd() - 0.5) * 2 * a * rough;

    function path(d, color, width, fill, parent) {
      const p = document.createElementNS(NS, 'path'); p.setAttribute('d', d);
      p.setAttribute('fill', fill || 'none'); p.setAttribute('stroke', color || 'none');
      p.setAttribute('stroke-width', width || 0); p.setAttribute('stroke-linecap', 'round');
      p.setAttribute('stroke-linejoin', 'round'); (parent || svg).appendChild(p); return p;
    }
    function seg(x1, y1, x2, y2, a) {
      const mx = (x1 + x2) / 2 + j(a), my = (y1 + y2) / 2 + j(a);
      return `Q ${mx} ${my} ${x2 + j(a * 0.4)} ${y2 + j(a * 0.4)}`;
    }
    function roughRect(x, y, w, h, a) {
      const o = () => j(a * 0.6), x0 = x + o(), y0 = y + o();
      return `M ${x0} ${y0} ` + seg(x0, y0, x + w, y, a) + ' ' + seg(x + w, y, x + w, y + h, a) + ' ' +
             seg(x + w, y + h, x, y + h, a) + ' ' + seg(x, y + h, x0 + j(a), y0 + a * 0.8, a);
    }
    const RAD = parseFloat(C('--radius') || '0') * S;
    function roundRect(x, y, w, h, r) {
      r = Math.min(r, w / 2, h / 2);
      return `M ${x + r} ${y} L ${x + w - r} ${y} Q ${x + w} ${y} ${x + w} ${y + r} L ${x + w} ${y + h - r} Q ${x + w} ${y + h} ${x + w - r} ${y + h} L ${x + r} ${y + h} Q ${x} ${y + h} ${x} ${y + h - r} L ${x} ${y + r} Q ${x} ${y} ${x + r} ${y} Z`;
    }
    /* 卡片外形：手绘风 = 抖动矩形；粗描边风（--roughness:0 且 --radius>0）= 圆角矩形 */
    function shape(x, y, w, h, a) { return (rough === 0 && RAD > 0) ? roundRect(x, y, w, h, RAD) : roughRect(x, y, w, h, a); }
    function roughLine(x1, y1, x2, y2, a) { return `M ${x1 + j(a * .3)} ${y1 + j(a * .3)} ` + seg(x1, y1, x2, y2, a); }
    function roughEllipse(cx, cy, rx, ry, a) {
      let d = '', n = 72, start = rnd() * Math.PI * 2, p1 = rnd() * 6.28, p2 = rnd() * 6.28;
      for (let i = 0; i <= n + (rough ? 3 : 0); i++) {
        const rr = Math.min(rough, 1), t = start + i / n * Math.PI * 2, k = 1 + rr * (0.035 * Math.sin(t * 2 + p1) + 0.02 * Math.sin(t * 3 + p2) + i / n * 0.05);
        d += (i ? ' L ' : 'M ') + (cx + Math.cos(t) * rx * k).toFixed(1) + ' ' + (cy + Math.sin(t) * ry * k).toFixed(1);
      }
      return d;
    }
    function check(cx, cy, r) {            // 手绘 ✓
      return `M ${cx - r * .55 + j(2)} ${cy + j(2)} L ${cx - r * .12 + j(2)} ${cy + r * .42 + j(2)} L ${cx + r * .6 + j(2)} ${cy - r * .5 + j(2)}`;
    }
    function cross(cx, cy, r) {            // 手绘 ✗（两笔）
      return [`M ${cx - r * .45 + j(2)} ${cy - r * .45 + j(2)} L ${cx + r * .45 + j(2)} ${cy + r * .45 + j(2)}`,
              `M ${cx + r * .45 + j(2)} ${cy - r * .45 + j(2)} L ${cx - r * .45 + j(2)} ${cy + r * .45 + j(2)}`];
    }
    function drawable(p) { const len = p.getTotalLength(); p.style.strokeDasharray = len + ' ' + (len + 20); p.style.strokeDashoffset = len + 10; return p; }
    function el(cls, text, style, parent) {
      const e = document.createElement('div'); if (cls) e.className = cls;
      if (text != null) e.textContent = text; if (style) Object.assign(e.style, style);
      (parent || layer).appendChild(e); return e;
    }
    /* 标题：缩字号（≥72%）→ 放不下再折两行；每行一道荧光笔。返回 {el, bottom, hls} */
    function title(text, opts) {
      opts = opts || {};
      const base = (opts.size || (portrait ? 92 : 84)) * S, maxW = W * (opts.maxW || (portrait ? 0.86 : 0.8));
      const t = el('title'); let size = base;
      function setLines(lines) {
        t.innerHTML = lines.map(() => '<div style="position:relative;display:table;margin:0 auto 0.12em"><span class="hl"></span><span class="txt"></span></div>').join('');
        t.querySelectorAll('.txt').forEach((s, k) => s.textContent = lines[k]); t.style.fontSize = size + 'px';
      }
      setLines([text]);
      while (t.offsetWidth > maxW && size > base * 0.72) { size -= 2 * S; t.style.fontSize = size + 'px'; }
      if (t.offsetWidth > maxW) {
        size = base; const ch = [...text], mid = Math.ceil(ch.length / 2); let cut = mid;
        for (let d = 0; d < 7; d++) { if (/[\s，。、：:,！？]/.test(ch[mid + d] || '')) { cut = mid + d + 1; break; } if (/[\s，。、：:,！？]/.test(ch[mid - d] || '')) { cut = mid - d + 1; break; } }
        setLines([ch.slice(0, cut).join('').trim(), ch.slice(cut).join('').trim()]);
        while (t.offsetWidth > maxW && size > 40 * S) { size -= 2 * S; t.style.fontSize = size + 'px'; }
      }
      t.style.left = (W - t.offsetWidth) / 2 + 'px';
      t.style.top = (opts.top != null ? opts.top : (portrait ? H * 0.08 : H * 0.09)) + 'px';
      return { el: t, bottom: t.offsetTop + t.offsetHeight, hls: [...t.querySelectorAll('.hl')] };
    }
    /* 标题入场。title_fx（变量，可由包装预设统一给）：空=上浮淡入；mask=遮罩显现；scramble=乱码解码；shine=扫光；glitch=故障抖动。
       动效名称参考 motion-prompt（MIT，Shohei Ohtaki）的词表，代码为 OneDraft 原创。 */
    function animTitle(tl, T, at) {
      const fx = String(V.title_fx || '').trim();
      const txts = [...T.el.querySelectorAll('.txt')];
      if (fx === 'mask') {
        tl.fromTo(T.el, { opacity: 1, clipPath: 'inset(0% 0% 100% 0%)', y: 24 * S }, { clipPath: 'inset(0% 0% -20% 0%)', y: 0, duration: 0.6, ease: 'power3.out' }, at);
      } else if (fx === 'scramble') {
        const pool = '#%&*+=?@$<>/\\ABCDEFGHJKLMNPQRSTUVWXYZ0123456789';
        tl.fromTo(T.el, { opacity: 0 }, { opacity: 1, duration: 0.1 }, at);
        txts.forEach((s, k) => {
          const real = [...s.textContent]; const o = { p: 0 };
          tl.to(o, { p: 1, duration: 0.8, ease: 'none', onUpdate: () => {
            const n = Math.floor(o.p * real.length);
            s.textContent = real.map((ch, i) => i < n || /\s/.test(ch) ? ch : pool[Math.floor(rnd() * pool.length)]).join('');
          }, onComplete: () => { s.textContent = real.join(''); } }, at + k * 0.15);
        });
      } else if (fx === 'glitch') {
        const a = T.el.cloneNode(true), b = T.el.cloneNode(true);
        [[a, C('--pen-red')], [b, C('--pen-blue')]].forEach(([g, c]) => { g.querySelectorAll('.hl').forEach((h) => h.remove()); g.style.color = c; g.querySelectorAll('.txt').forEach((t) => { t.style.color = c; t.style.textShadow = 'none'; }); g.style.mixBlendMode = 'screen'; g.style.pointerEvents = 'none'; T.el.parentNode.insertBefore(g, T.el); });
        tl.fromTo([T.el, a, b], { opacity: 0 }, { opacity: (k) => k ? .85 : 1, duration: 0.05 }, at);
        const steps = [[-14, 10], [9, -6], [-5, 12], [12, -10], [-3, 4], [0, 0]];
        steps.forEach(([dx, dy], k) => {
          tl.set(a, { x: dx * S, y: dy * .3 * S }, at + 0.06 * (k + 1)); tl.set(b, { x: -dx * S, y: -dy * .3 * S }, at + 0.06 * (k + 1));
          tl.set(T.el, { x: (k % 2 ? 3 : -3) * S * (k < 5 ? 1 : 0), skewX: k < 5 ? (k % 2 ? 6 : -6) : 0 }, at + 0.06 * (k + 1));
        });
        tl.to([a, b], { opacity: 0, duration: 0.15 }, at + 0.45);
      } else {
        tl.fromTo(T.el, { opacity: 0, y: 30 * S }, { opacity: 1, y: 0, duration: 0.5, ease: 'power2.out' }, at);
      }
      if (fx === 'shine') {
        txts.forEach((s) => {
          const band = s.cloneNode(true); band.className = 'shine';   // 只在字形上扫过的一道亮光
          Object.assign(band.style, { position: 'absolute', left: 0, top: 0, margin: 0, padding: 0, whiteSpace: 'nowrap', pointerEvents: 'none', textShadow: 'none', color: 'transparent',
            backgroundImage: `linear-gradient(105deg, transparent 40%, ${C('--marker') || '#fff'} 50%, transparent 60%)`, backgroundSize: '300% 100%', backgroundRepeat: 'no-repeat',
            webkitBackgroundClip: 'text', backgroundClip: 'text' });
          if (getComputedStyle(s).position === 'static') s.style.position = 'relative'; s.appendChild(band);
          tl.fromTo(band, { backgroundPosition: '100% 0' }, { backgroundPosition: '0% 0', duration: 0.9, ease: 'power1.inOut' }, at + 0.55);
        });
      }
      T.hls.forEach((hl, k) => tl.fromTo(hl, { scaleX: 0 }, { scaleX: 1, duration: 0.45, ease: 'power1.inOut' }, at + 0.45 + k * 0.3));
    }
    /* 卡片：投影 + 底色 + 两笔线框，返回需要动画的元素 */
    function card(tl, b, t, opts) {
      opts = opts || {};
      const so = parseFloat(C('--shadow-offset') || '9') * S, sa = parseFloat(C('--shadow-alpha') || '0.12');
      const shadow = path(shape(b.x + so * .9, b.y + so * 1.1, b.w, b.h, 0), null, 0, C('--shadow-color') || C('--ink'));
      const face = path(shape(b.x, b.y, b.w, b.h, 0), null, 0, opts.fill || C('--card'));
      tl.fromTo([shadow, face], { opacity: 0 }, { opacity: k => k === 0 ? sa : 1, duration: 0.25 }, t);
      const passes = rough === 0 ? [1] : [1, 0.6];
      passes.forEach((wk, k) => {
        const p = drawable(path(shape(b.x, b.y, b.w, b.h, 9 * S), opts.stroke || C('--card-stroke') || C('--ink'), SW * wk));
        tl.to(p, { strokeDashoffset: 0, duration: 0.45, ease: 'power1.inOut' }, t + k * 0.08);
      });
      return { shadow, face };
    }
    /* 骨架占位：灰色虚线框 + 问号，之后由 card() 填实（"先占位再填"揭示） */
    function skeleton(tl, b, t, q) {
      const p = path(shape(b.x, b.y, b.w, b.h, 4 * S), C('--ink-soft'), SW * .5); p.setAttribute('stroke-dasharray', `${10 * S} ${8 * S}`); p.setAttribute('opacity', .55);
      const m = el('qmark', q === false ? '' : '?', { left: b.x + 'px', top: b.y + 'px', width: b.w + 'px', height: b.h + 'px', fontSize: Math.min(b.h * .45, 110 * S) + 'px' });
      tl.fromTo([p, m], { opacity: 0 }, { opacity: k => k === 0 ? .55 : 1, duration: .3 }, t);
      return { hide: (tt) => tl.to([p, m], { opacity: 0, duration: .2 }, tt) };
    }
    function badge(tl, cx, cy, r, label, t, color) {
      const dot = path(roughEllipse(cx, cy, r, r, 4 * S), null, 0, color || C('--pen-red'));
      const b = el('badge', label, { left: cx - r + 'px', top: cy - r + 'px', width: 2 * r + 'px', height: 2 * r + 'px', fontSize: r * 1.15 + 'px' });
      tl.fromTo([dot, b], { scale: 0, transformOrigin: '50% 50%', opacity: 0 }, { scale: 1, opacity: 1, duration: 0.3, ease: 'back.out(2.5)' }, t);
    }
    /* 文字里的重点词：用荧光笔背景（行内，可跨行），返回 span 列表供动画 */
    function markWords(node, text, words) {
      node.textContent = '';
      const ws = (words || []).filter(Boolean).sort((a, b) => b.length - a.length); const spans = [];
      let i = 0;
      while (i < text.length) {
        const w = ws.find(w => text.startsWith(w, i));
        if (w) { const s = document.createElement('span'); s.className = 'kw'; s.textContent = w; node.appendChild(s); spans.push(s); i += w.length; }
        else { let k = i + 1; while (k < text.length && !ws.some(w => text.startsWith(w, k))) k++; node.appendChild(document.createTextNode(text.slice(i, k))); i = k; }
      }
      return spans;
    }
    function animMarks(tl, spans, t, gap) {
      spans.forEach((s, k) => tl.fromTo(s, { backgroundSize: '0% 42%' }, { backgroundSize: '100% 42%', duration: 0.4, ease: 'power1.inOut' }, t + k * (gap || 0.35)));
    }
    function parse(v) { return typeof v === 'string' && /^[\[{]/.test(v.trim()) ? JSON.parse(v) : v; }
    return { V, W, H, S, SW, C, portrait, rnd, j, path, seg, roughRect, roundRect, shape, skeleton, roughLine, roughEllipse, check, cross, drawable, el, title, animTitle, card, badge, markWords, animMarks, parse, svg, layer };
  }
  window.OCInk = { init };
})();
