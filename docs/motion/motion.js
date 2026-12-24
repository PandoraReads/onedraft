// OneDraft 动效库页面：读 catalog.json → 筛选 + 卡片网格 → 懒挂 iframe 实时预览 → 详情弹窗。
// 预览原理：build.py 给每个版式生成了替换好画布尺寸的 index.html（t/<name>/），
// 卡片里用 iframe 加载它，把 1920×1080 的画布按卡片宽度缩放，直接跑版式自己的 GSAP 时间线。
// 纯原生 JS，无依赖。仓库相关链接集中在这里，改仓库名只改这一处。
const GITHUB = { owner: 'PandoraReads', repo: 'onedraft' };
const GH = `https://github.com/${GITHUB.owner}/${GITHUB.repo}`;
const LINKS = {
  repo: GH, releases: `${GH}/releases`, issues: `${GH}/issues`, license: `${GH}/blob/main/LICENSE`,
  readme: `${GH}#readme`, agents: `${GH}/blob/main/AGENTS.md`, third: `${GH}/blob/main/THIRD_PARTY.md`,
  schema: `${GH}/blob/main/examples/breakdown/SCHEMA.md`, watch: `${GH}`,
};

const $ = (s, el) => (el || document).querySelector(s);
const state = { q: '', slot: '', intent: '', tone: '', style: '' };
let CAT = null;            // catalog.json
let list = [];             // 当前筛出来的版式
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- 数据 ---------- */
async function init() {
  const url = new URL(location);
  CAT = await (await fetch('catalog.json', { cache: 'no-cache' })).json();
  state.style = url.searchParams.get('style') || CAT.default_style;

  $('#statLayouts').textContent = CAT.count;
  $('#statStyles').textContent = CAT.style_packs.length;
  $('#statIntents').textContent = CAT.intents.length;
  document.title = `OneDraft 动效库 · ${CAT.count} 套视频版式，实时预览，免费下载`;

  const fill = (sel, items) => {
    for (const it of items) {
      const o = document.createElement('option');
      o.value = it.id; o.textContent = it.name;
      sel.appendChild(o);
    }
  };
  fill($('#fIntent'), CAT.intents);
  const tones = [...new Set(CAT.layouts.map(l => l.tone).filter(Boolean))];
  fill($('#fTone'), tones.map(t => ({ id: t, name: t })));
  fill($('#fStyle'), CAT.style_packs.map(s => ({ id: s.name, name: s.label })));
  fill($('#dStyle'), CAT.style_packs.map(s => ({ id: s.name, name: s.label })));
  $('#fStyle').value = $('#dStyle').value = state.style;

  const slots = ['开场', '主体', '转场', '片尾', '叠层', '全屏'];
  const chips = $('#slotChips');
  for (const s of ['', ...slots]) {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = s || '全部'; b.dataset.slot = s;
    if (!s) b.classList.add('on');
    b.onclick = () => {
      state.slot = s;
      chips.querySelectorAll('button').forEach(x => x.classList.toggle('on', x.dataset.slot === s));
      render();
    };
    chips.appendChild(b);
  }

  const q = url.searchParams.get('q');
  if (q) { $('#q').value = q; state.q = q; }
  bind();
  render();
}

/* ---------- 筛选与渲染 ---------- */
function filtered() {
  const q = state.q.trim().toLowerCase();
  return CAT.layouts.filter(l => {
    if (state.slot && l.slot !== state.slot) return false;
    if (state.intent && !l.intents.includes(state.intent)) return false;
    if (state.tone && l.tone !== state.tone) return false;
    if (q) {
      const hay = `${l.name} ${l.label} ${l.when} ${l.example} ${(l.intent_names || []).join(' ')} ${l.tone}`.toLowerCase();
      if (!q.split(/\s+/).every(w => hay.includes(w))) return false;
    }
    return true;
  });
}

function render() {
  list = filtered();
  const grid = $('#grid');
  grid.innerHTML = '';
  for (const l of list) grid.appendChild(card(l));
  $('#empty').hidden = list.length > 0;
  observeCards();
}

function card(l) {
  const el = document.createElement('article');
  el.className = 'mcard'; el.dataset.name = l.name;
  // 标签最多 2 个：画风 + 第一个用途取首段（完整名在详情弹窗里；位置词不再单独占位）
  const firstIntent = (l.intent_names || [])[0] || '';
  const tags = [l.tone, firstIntent.split(' / ')[0]]
    .filter(Boolean).map(t => `<span${t === l.tone ? ' class="tone"' : ''}>${t}</span>`).join('');
  el.innerHTML = `
    <div class="pv" data-name="${l.name}"><span class="dur">${l.duration}s</span><button class="play" type="button" aria-label="播放"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8.5 6.2l10 5.8-10 5.8z"/></svg></button></div>
    <div class="meta"><b>${l.label}</b><span class="mono">${l.name}</span><a class="dl" href="packs/${l.name}.zip" download><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7.5 10.5L12 15l4.5-4.5"/><path d="M5 19.5h14"/></svg>模板包</a></div>
    <div class="tags">${tags}<a class="look">看详情 →</a></div>`;
  const pv = el.querySelector('.pv');
  el.querySelector('.play').onclick = (e) => {
    e.stopPropagation();
    if (pv._tl) pv._tl.play(0);           // 卡片可见时已挂载，直接原地重播；万一还没挂载先挂
    else { attach(pv); }
  };
  el.querySelector('.look').onclick = () => openDetail(l);
  return el;
}

/* ---------- 懒加载预览：卡片进入视口附近才挂 iframe，离开就卸掉 ---------- */
const io = ('IntersectionObserver' in window)
  ? new IntersectionObserver((es) => es.forEach(x => x.isIntersecting ? attach(x.target) : detach(x.target)),
      { rootMargin: '600px 0px' })
  : null;
const ro = ('ResizeObserver' in window)
  ? new ResizeObserver((es) => es.forEach(x => x.target.style.setProperty('--s', x.contentRect.width / 1920)))
  : null;

function observeCards() {
  document.querySelectorAll('#grid .mcard .pv').forEach(pv => {
    ro && ro.observe(pv);
    io ? io.observe(pv) : attach(pv);
  });
}

function attach(pv) {
  if (pv.dataset.on) return;
  pv.dataset.on = '1';
  const f = document.createElement('iframe');
  f.src = `t/${pv.dataset.name}/index.html`;
  f.title = pv.dataset.name; f.tabIndex = -1;
  pv.appendChild(f);
  f.addEventListener('load', () => {
    const win = f.contentWindow;
    const tl = win.__timelines && win.__timelines.root;
    if (!tl) return;
    pv._tl = tl;
    applyStyle(win, state.style);                           // 用户换过风格包的话，晚挂载的卡片也要跟上
    if (reduceMotion) { tl.progress(1).pause(); return; }   // 减少动效：播完停在完整画面当海报
    tl.eventCallback('onComplete', () => tl.play(0));       // 循环播放，直到卡片滚出视口被卸载
    tl.play(0);
  });
}

function detach(pv) {
  if (!pv.dataset.on) return;
  delete pv.dataset.on;
  pv._tl = null;
  const f = pv.querySelector('iframe');
  if (f) f.remove();
}

/* 换风格包：改已挂载 iframe 里的样式表链接，时间线从头重放 */
function applyStyle(win, style) {
  const doc = win.document;
  const link = doc.getElementById('od-style');
  if (link) link.href = `/motion/assets/styles/${style}.css`;
}

function switchStyle(style) {
  state.style = style;
  $('#fStyle').value = style;
  $('#dStyle').value = style;
  document.querySelectorAll('#grid .mcard .pv').forEach(pv => {
    if (!pv.dataset.on) return;
    const f = pv.querySelector('iframe');
    applyStyle(f.contentWindow, style);
    const tl = f.contentWindow.__timelines && f.contentWindow.__timelines.root;
    if (tl && !reduceMotion) tl.play(0);
  });
  if (detailOpen) {
    const f = $('#dPv .pv').querySelector('iframe');
    if (f && f.contentWindow) {
      applyStyle(f.contentWindow, style);
      const tl = f.contentWindow.__timelines && f.contentWindow.__timelines.root;
      if (tl && !reduceMotion) tl.play(0);
    }
  }
}

/* ---------- 详情弹窗 ---------- */
let detailOpen = false;
function openDetail(l) {
  detailOpen = true;
  const pv = $('#dPv .pv');
  pv.dataset.name = l.name;
  delete pv.dataset.on; detach(pv);
  pv.style.setProperty('--s', pv.clientWidth / 1920);
  attach(pv);

  $('#dTitle').textContent = l.label;
  $('#dName').textContent = `${l.name} · ${l.duration}s · ${l.slot}`;
  $('#dWhen').textContent = l.when || '';
  $('#dEx').textContent = l.example || '';
  $('#dTags').innerHTML = [l.tone, l.slot, ...(l.intent_names || [])]
    .filter(Boolean).map(t => `<span${t === l.tone ? ' class="tone"' : ''}>${t}</span>`).join('');
  const rows = (l.vars || []).map(v => `<tr><td>${v.id}</td><td>${v.label}</td><td class="v" title="${esc(v.default)}">${esc(v.default)}</td></tr>`).join('');
  $('#dVars').innerHTML = rows
    ? `<table><thead><tr><th>字段</th><th>说明</th><th>示例值</th></tr></thead><tbody>${rows}</tbody></table>`
    : '<p style="padding:10px 12px;color:var(--muted);font-size:13px">这个版式没有可填字段。</p>';
  $('#dDl').href = `packs/${l.name}.zip`;
  $('#dStyle').value = state.style;
  $('#detail').classList.add('on');
  document.body.style.overflow = 'hidden';
}

function closeDetail() {
  detailOpen = false;
  $('#detail').classList.remove('on');
  detach($('#dPv .pv'));
  document.body.style.overflow = '';
}
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

/* ---------- 事件绑定 ---------- */
function bind() {
  let t;
  $('#q').addEventListener('input', (e) => {
    clearTimeout(t);
    t = setTimeout(() => { state.q = e.target.value; render(); }, 150);
  });
  $('#fIntent').onchange = (e) => { state.intent = e.target.value; render(); };
  $('#fTone').onchange = (e) => { state.tone = e.target.value; render(); };
  $('#fStyle').onchange = (e) => switchStyle(e.target.value);
  $('#dStyle').onchange = (e) => switchStyle(e.target.value);
  $('#clearAll').onclick = () => {
    state.q = state.slot = state.intent = state.tone = '';
    $('#q').value = ''; $('#fIntent').value = ''; $('#fTone').value = '';
    document.querySelectorAll('#slotChips button').forEach(b => b.classList.toggle('on', !b.dataset.slot));
    render();
  };

  const modal = $('#detail');
  modal.querySelector('.x').onclick = closeDetail;
  modal.onclick = (e) => { if (e.target === modal) closeDetail(); };
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && detailOpen) closeDetail(); });
  ro && ro.observe($('#dPv .pv'));

  document.querySelectorAll('[data-gh]').forEach(a => { a.href = LINKS[a.dataset.gh] || GH; });

  // 页脚微信号：点一下复制
  document.querySelectorAll('.copywx').forEach((b) => b.onclick = async () => {
    const t = b.textContent; let ok = false;
    try { await navigator.clipboard.writeText(b.dataset.copy); ok = true; } catch {}
    b.textContent = ok ? '已复制：' + b.dataset.copy : '微信号：' + b.dataset.copy; b.classList.add('done');
    setTimeout(() => { b.textContent = t; b.classList.remove('done'); }, 1800);
  });
  // 版式数量与目录保持一致
  const mc = document.querySelectorAll('[data-motion-count]');
  if (mc.length && CAT) mc.forEach(e => { e.textContent = CAT.count; });

  // 微信号：点一下复制
  const wx = $('#wxBtn');
  wx.onclick = async () => {
    let ok = false;
    try { await navigator.clipboard.writeText('PandoraReads'); ok = true; } catch {}
    const t = wx.textContent;
    wx.textContent = ok ? '已复制微信号：PandoraReads' : '微信号：PandoraReads';
    setTimeout(() => { wx.textContent = t; }, 2000);
  };

  const nav = $('#nav');
  addEventListener('scroll', () => nav.classList.toggle('on', scrollY > 8), { passive: true });

  // 移动端菜单（与首页同款交互）
  const menu = $('#menuBtn'), navLinks = $('#navLinks');
  if (menu && navLinks) {
    const close = () => { navLinks.classList.remove('open'); menu.classList.remove('open'); menu.setAttribute('aria-expanded', 'false'); };
    menu.onclick = () => {
      const open = navLinks.classList.toggle('open');
      menu.classList.toggle('open', open); menu.setAttribute('aria-expanded', String(open));
    };
    navLinks.addEventListener('click', (e) => { if (e.target.tagName === 'A') close(); });
    addEventListener('resize', close);
  }
}

init();
