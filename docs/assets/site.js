// OneDraft 介绍页的交互：顶栏、tabs、常见问题、右侧悬浮条、演示弹窗。
// 纯原生 JS，没有依赖。仓库相关的链接集中在 OD_SITE 里，改仓库名只需要改这里。
const OD_SITE = { owner: 'PandoraReads', repo: 'onedraft' };

(function () {
  const base = `https://github.com/${OD_SITE.owner}/${OD_SITE.repo}`;
  const pages = `https://${OD_SITE.owner}.github.io/${OD_SITE.repo}/`;
  const links = {
    repo: base, releases: `${base}/releases`, issues: `${base}/issues`, license: `${base}/blob/main/LICENSE`,
    readme: `${base}#readme`, agents: `${base}/blob/main/AGENTS.md`, third: `${base}/blob/main/THIRD_PARTY.md`,
    schema: `${base}/blob/main/examples/breakdown/SCHEMA.md`, plan: pages + 'landing-plan.md',
  };
  document.querySelectorAll('[data-gh]').forEach((a) => { a.href = links[a.dataset.gh] || base; });
  // 页脚的微信号：点一下复制
  document.querySelectorAll('.copywx').forEach((b) => b.onclick = async () => {
    const t = b.textContent; let ok = false;
    try { await navigator.clipboard.writeText(b.dataset.copy); ok = true; } catch {}
    b.textContent = ok ? '已复制：' + b.dataset.copy : '微信号：' + b.dataset.copy; b.classList.add('done');
    setTimeout(() => { b.textContent = t; b.classList.remove('done'); }, 1800);
  });

  // 页面上的占位文字（比如代码块里的说明）一并换掉
  document.querySelectorAll('.owner').forEach((e) => { e.textContent = OD_SITE.owner; });

  // 顶栏：滚动后加阴影
  const nav = document.getElementById('nav');
  const onScroll = () => { nav.classList.toggle('on', window.scrollY > 8); topBtn.classList.toggle('on', window.scrollY > 600); };
  const topBtn = document.getElementById('topBtn');
  topBtn.onclick = () => window.scrollTo({ top: 0, behavior: 'smooth' });
  addEventListener('scroll', onScroll, { passive: true });

  // 移动端菜单
  const menu = document.getElementById('menuBtn'), navLinks = document.getElementById('navLinks');
  const closeMenu = () => { navLinks.classList.remove('open'); menu.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); };
  if (menu) menu.onclick = () => {
    const open = navLinks.classList.toggle('open');
    menu.classList.toggle('open', open); menu.setAttribute('aria-expanded', String(open));
  };
  navLinks.addEventListener('click', (e) => { if (e.target.tagName === 'A') closeMenu(); });
  addEventListener('resize', closeMenu);

  // tabs：同一个 data-tabs 组里的按钮切换对应的 pane
  document.querySelectorAll('[data-tabs]').forEach((box) => {
    const btns = [...box.querySelectorAll('button[data-pane]')];
    // 窄屏下整条 tabs 放不下时横向滑动：放不下就给两端加渐隐，点中的那个滚到看得见的位置（只横向滚，不动页面）
    const fits = () => box.classList.toggle('over', box.scrollWidth > box.clientWidth + 1);
    btns.forEach((b) => b.onclick = () => {
      btns.forEach((x) => x.classList.toggle('on', x === b));
      document.querySelectorAll(`#${btns.map((x) => x.dataset.pane).join(', #')}`).forEach((p) => p.classList.toggle('on', p.id === b.dataset.pane));
      if (box.classList.contains('over')) box.scrollTo({ left: Math.max(0, b.offsetLeft - box.offsetLeft - 12), behavior: 'smooth' });
    });
    fits(); addEventListener('resize', fits);
  });

  onScroll();   // 顶栏的初始状态

  // 演示视频：打开时播放，关掉时暂停
  const modal = document.getElementById('demoModal'), video = modal.querySelector('video');
  const close = () => { modal.classList.remove('on'); video.pause(); };
  document.getElementById('watch').onclick = () => { modal.classList.add('on'); video.currentTime = 0; video.play(); };
  modal.querySelector('.x').onclick = close;
  modal.onclick = (e) => { if (e.target === modal) close(); };
  addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
  video.addEventListener('loadedmetadata', () => {
    const n = Math.round(video.duration), el = document.getElementById('watchLen');
    el.textContent = `${Math.floor(n / 60)}:${String(n % 60).padStart(2, '0')}`;
  });

  // 版式片段只在看得到的时候播放，省电
  const lazy = document.querySelectorAll('video[autoplay]');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const io = new IntersectionObserver((es) => es.forEach((x) => { x.isIntersecting ? x.target.play().catch(() => {}) : x.target.pause(); }), { threshold: 0.15 });
    lazy.forEach((v) => io.observe(v));
  }
})();

// 动效库版式数量：和 docs/motion/catalog.json 保持一致（本地打不开就静默保留占位数字）
fetch('/motion/catalog.json').then(r => r.ok ? r.json() : null).then((c) => {
  if (c && c.count) document.querySelectorAll('[data-motion-count]').forEach((e) => { e.textContent = c.count; });
}).catch(() => {});

// 首屏三张浮卡随鼠标 3D 纵轴旋转（视差）；减少动效用户不启用
(function () {
  const hv = document.querySelector('.hero-visual');
  if (!hv || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const cards = [
    { el: hv.querySelector('.f1'), max: 12, base: 'rotate(-3deg)' },
    { el: hv.querySelector('.f2'), max: 8,  base: 'rotate(2.5deg)' },
    { el: hv.querySelector('.f3'), max: 16, base: 'rotate(-2deg)' },
  ].filter((c) => c.el);
  hv.addEventListener('pointermove', (e) => {
    if (e.pointerType && e.pointerType !== 'mouse') return;
    const r = hv.getBoundingClientRect();
    const nx = (e.clientX - r.left) / r.width - 0.5;    // -0.5 ~ 0.5
    const ny = (e.clientY - r.top) / r.height - 0.5;
    for (const c of cards) {
      c.el.style.transform = `perspective(900px) rotateY(${(nx * c.max).toFixed(2)}deg) rotateX(${(-ny * c.max).toFixed(2)}deg) ${c.base}`;
    }
  });
  hv.addEventListener('pointerleave', () => {
    for (const c of cards) c.el.style.transform = c.base;   // 回落到各自的静态倾角
  });
})();
