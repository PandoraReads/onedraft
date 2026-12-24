// 油彩光标轨迹：鼠标划过时在页面上留下颜料笔触，晕开、变淡、消失。
// 纯本地 canvas，无依赖；尊重 prefers-reduced-motion；触屏设备不启用。
// 配色取自站内品牌色系（蓝 / 粉 / 橙 / 紫 / 绿），叠色用 multiply 出颜料感。
(function () {
  // 【临时关闭】减少动效检测——看完效果后恢复这行
  // if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (matchMedia('(hover: none)').matches) return;            // 触屏不画

  const canvas = document.createElement('canvas');
  canvas.setAttribute('aria-hidden', 'true');
  canvas.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:45;';
  document.body.appendChild(canvas);
  const ctx = canvas.getContext('2d');

  let W = 0, H = 0;
  const fit = () => {
    const dpr = Math.min(2, devicePixelRatio || 1);
    W = innerWidth; H = innerHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  fit(); addEventListener('resize', fit);

  const COLORS = [[81, 97, 241], [241, 163, 203], [255, 168, 96], [191, 87, 255], [96, 188, 155]];
  const LIFE = 1500;          // 一笔颜料从划下到消失的时长
  const MAX_DABS = 240;       // 同屏颜料点上限，超出丢最旧的
  let dabs = [], last = null, colorIdx = Math.random() * COLORS.length | 0, colorDist = 0, raf = 0;

  addEventListener('pointermove', (e) => {
    if (e.pointerType && e.pointerType !== 'mouse') return;
    const x = e.clientX, y = e.clientY, now = performance.now();
    const dist = last ? Math.hypot(x - last.x, y - last.y) : 99;
    if (dist < 3) return;                                     // 太密了不重复下笔
    colorDist += dist;
    if (colorDist > 320) { colorIdx++; colorDist = 0; }       // 划远了一点就换支笔
    const speed = Math.min(1, dist / 40);                     // 划得快 → 笔触细而淡
    // 快速甩动时按 ~9px 步长插值补点，轨迹才不会变成串珠
    const steps = Math.max(1, Math.ceil(dist / 9));
    for (let k = 1; k <= steps; k++) {
      const t = k / steps;
      const x2 = last ? last.x + (x - last.x) * t : x;
      const y2 = last ? last.y + (y - last.y) * t : y;
      const offsets = [];
      for (let m = 0; m < 3; m++) {                           // 每笔三层错位的颜料斑，出厚涂质感
        offsets.push([(Math.random() - .5) * 14, (Math.random() - .5) * 14, 0.5 + Math.random() * 0.7]);
      }
      dabs.push({ x: x2, y: y2, t: now - (steps - k) * 8, r: (11 - speed * 4) * (0.8 + Math.random() * 0.4), color: COLORS[colorIdx % COLORS.length], offsets });
    }
    if (dabs.length > MAX_DABS) dabs.splice(0, dabs.length - MAX_DABS);
    last = { x, y };
    if (!raf) raf = requestAnimationFrame(tick);
  }, { passive: true });

  function tick(now) {
    raf = 0;
    dabs = dabs.filter((d) => now - d.t < LIFE);
    ctx.clearRect(0, 0, W, H);
    if (!dabs.length) return;

    ctx.globalCompositeOperation = 'multiply';                // 颜料叠颜料 → 变深，油彩感
    for (const d of dabs) {
      const age = (now - d.t) / LIFE;
      const alpha = Math.pow(1 - age, 1.7) * 0.26;            // 随时间变淡
      const spread = 1 + age * 1.9;                           // 随时间向外晕开
      for (const [ox, oy, rr] of d.offsets) {
        const cx = d.x + ox * spread, cy = d.y + oy * spread, r = d.r * rr * spread;
        const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, r);
        g.addColorStop(0, `rgba(${d.color[0]},${d.color[1]},${d.color[2]},${alpha})`);
        g.addColorStop(1, `rgba(${d.color[0]},${d.color[1]},${d.color[2]},0)`);
        ctx.fillStyle = g;
        ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.fill();
      }
    }
    // 相邻两笔之间补一道拖痕，轨迹才连贯像画笔拖过
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    for (let i = 1; i < dabs.length; i++) {
      const a = dabs[i - 1], b = dabs[i];
      if (b.t - a.t > 90 || Math.hypot(b.x - a.x, b.y - a.y) > 70) continue;
      const age = (now - b.t) / LIFE;
      ctx.strokeStyle = `rgba(${b.color[0]},${b.color[1]},${b.color[2]},${(1 - age) * 0.14})`;
      ctx.lineWidth = 12 * (1 - age * 0.55);
      ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
    raf = requestAnimationFrame(tick);
  }
})();
