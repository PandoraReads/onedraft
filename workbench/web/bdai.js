// 对标库里的 AI：贴链接入库、得到笔记、下载、AI 拆解报告、对标检测、深度拆解（看图）、入素材库；右下角任务中心

// ---------- 对标库顶部：素材收集栏 ----------
const BDI = { src: 'link', then: 'all', res: null, sel: new Set(), busy: '', msg: null };
try {
  BDI.src = localStorage.getItem('od_bdi_src') || 'link';
  if (!['link', 'getnote'].includes(BDI.src)) BDI.src = 'link';
  BDI.then = localStorage.getItem('od_ingest_mode') || 'all';
} catch (e) {}
const BDI_SRC = [['link', '贴链接'], ['getnote', '得到笔记']];
const BDI_THEN = [['none', '只入库'], ['dl', '入库 + 下载视频'], ['all', '入库 + 下载 + AI 拆解']];

function bdiDraw() {
  const el = document.getElementById('bdIngest'); if (!el) return;
  const S = BDI.src;
  const form = S === 'link'
    ? `<input type="text" id="bdiLink" class="grow" placeholder="贴小红书 / 抖音 / B站的分享链接或整段分享文本，回车开始">`
    : `<textarea id="bdiGn" class="grow" rows="2" placeholder="贴链接，一行一条：小红书 / 抖音 / B站 / 公众号。用得到大脑拿标题、封面和文字稿，直接入对标库（视频约 1–3 分钟一条，没有点赞数据）"></textarea>`;
  const R = BDI.res;
  el.innerHTML = `<div class="bdi-top">
      <div class="seg" id="bdiSrc">${BDI_SRC.map(([k, t]) => `<button data-s="${k}" class="${S === k ? 'on' : ''}">${t}</button>`).join('')}</div>
      <span class="k">${S === 'link' ? '已经有某条的链接：直接收进对标库' : '要文字稿时用：公众号文章也能收（需本机安装 getnote CLI）'}</span></div>
    <div class="bdi-form">${form}<button class="btn primary big" id="bdiGo" ${BDI.busy ? 'disabled' : ''}>${BDI.busy || '开始'}</button></div>
    <div class="bdi-then"><b>入库后</b><div class="seg" id="bdiThen">${BDI_THEN.map(([k, t]) => `<button data-t="${k}" class="${BDI.then === k ? 'on' : ''}">${t}</button>`).join('')}</div></div>
    ${BDI.msg ? `<div class="banner ${BDI.msg[0]} big">${BDI.msg[1]}</div>` : ''}
    ${R ? `<div class="bdi-res">
      <div class="bdi-resbar"><b>${esc(R.label)}：找到 ${R.rows.length} 条</b>
        <button class="btn sm" id="bdiAll">全选未入库</button><button class="btn sm" id="bdiNone">全不选</button>
        <button class="btn primary" id="bdiPush" ${BDI.sel.size ? '' : 'disabled'}>把选中的 ${BDI.sel.size} 条入对标库</button>
        <button class="btn sm ghost" id="bdiClose">收起结果</button></div>
      <div class="bdi-grid">${R.rows.map((n) => `<label class="bdi-card ${n.in_lib ? 'done' : ''} ${BDI.sel.has(n.id) ? 'on' : ''}">
        <input type="checkbox" data-nid="${esc(n.id)}" ${BDI.sel.has(n.id) ? 'checked' : ''} ${n.in_lib ? 'disabled' : ''}>
        <div class="bdi-cov">${n.cover ? `<img loading="lazy" src="/api/collect/img?u=${encodeURIComponent(n.cover)}">` : ''}${n.in_lib ? '<span class="bdi-tag">已在对标库</span>' : ''}${n.note_type === 'video' ? '<span class="bdi-vt">视频</span>' : ''}</div>
        <div class="bdi-t">${esc(n.title || '（无标题）')}</div>
        <div class="k">${esc(n.author || '')} · 赞 ${n.likes ?? '-'} · 藏 ${n.collects ?? '-'}</div></label>`).join('')}</div></div>` : ''}`;

  $$('#bdiSrc button', el).forEach((x) => x.onclick = () => { BDI.src = x.dataset.s; BDI.msg = null; try { localStorage.setItem('od_bdi_src', BDI.src); } catch (e) {} bdiDraw(); });
  $$('#bdiThen button', el).forEach((x) => x.onclick = () => { BDI.then = x.dataset.t; try { localStorage.setItem('od_ingest_mode', BDI.then); } catch (e) {} bdiDraw(); });
  $('#bdiGo', el).onclick = bdiGo;
  const inp = $('#bdiLink', el); if (inp) inp.onkeydown = (e) => { if (e.key === 'Enter') bdiGo(); };
  if (R) {
    $$('[data-nid]', el).forEach((c) => c.onchange = () => { c.checked ? BDI.sel.add(c.dataset.nid) : BDI.sel.delete(c.dataset.nid); bdiDraw(); });
    $('#bdiAll', el).onclick = () => { R.rows.forEach((n) => { if (!n.in_lib) BDI.sel.add(n.id); }); bdiDraw(); };
    $('#bdiNone', el).onclick = () => { BDI.sel.clear(); bdiDraw(); };
    $('#bdiClose', el).onclick = () => { BDI.res = null; BDI.sel.clear(); BDI.msg = null; bdiDraw(); };
    $('#bdiPush', el).onclick = () => bdiPush([...BDI.sel], R.rows);
  }
}

async function bdiShow(r, label) {
  const { rows } = await api('/api/collect/rows', { ids: r.ids || [] });
  rows.sort((a, b) => (b.likes || 0) - (a.likes || 0));
  BDI.res = { label, rows, has_more: r.has_more }; BDI.sel = new Set(rows.filter((n) => !n.in_lib).map((n) => n.id));
}

async function bdiGo() {
  const S = BDI.src, v = (id) => ($('#' + id) || {}).value || '';
  BDI.msg = null;
  try {
    if (S === 'link') {
      const t = v('bdiLink').trim(); if (!t) return toast('先贴链接', true);
      BDI.busy = '处理中…'; bdiDraw();
      await aiSubmit('/api/bd/ingest', { text: t, auto: BDI.then });
      BDI.msg = ['ok', BDI.then === 'none' ? '已开始入库，几秒后出现在下面' : '已开始入库' + (BDI.then === 'dl' ? '并下载' : '、下载、AI 拆解') + '，进度看右下角任务中心']; jobDock();
    } else {
      const links = v('bdiGn').split(/\n+/).map((x) => x.trim()).filter(Boolean); if (!links.length) return toast('先贴链接', true);
      BDI.busy = `得到大脑解析 ${links.length} 条…`; bdiDraw();
      const r = await api('/api/collect/getnote', { links, category: '未分类' });
      await bdiShow(r, '得到笔记');
      if ((r.errors || []).length) BDI.msg = ['err', `有 ${r.errors.length} 条没采到：<br>${r.errors.map(esc).join('<br>')}`];
      if (BDI.sel.size) { BDI.busy = ''; return bdiPush([...BDI.sel], BDI.res.rows); }
    }
  } catch (e) { BDI.msg = ['err', esc(e.message)]; }
  BDI.busy = ''; bdiDraw();
}

async function bdiPush(ids, rows) {
  if (!ids.length) return;
  BDI.busy = '入库中…'; bdiDraw();
  try {
    const r = await api('/api/collect/to-library', { ids });
    let q = 0;
    if (BDI.then !== 'none') for (const bid of r.made) {
      const n = rows.find((x) => 'col-' + x.id === bid);
      if (n && n.note_type === 'image') continue;
      try { await aiSubmit(`/api/breakdowns/${encodeURIComponent(bid)}/download`, { teardown: BDI.then === 'all' }); q++; } catch (e) {}
    }
    BDI.msg = ['ok', `已入对标库 ${r.made.length} 条${r.skipped.length ? `，${r.skipped.length} 条本来就在` : ''}${q ? `；${q} 条视频${BDI.then === 'all' ? '下载 + AI 拆解' : '下载'}已排队，进度看右下角` : ''}`];
    rows.forEach((n) => { if (ids.includes(n.id)) n.in_lib = 'col-' + n.id; }); BDI.sel.clear();
    if (q) jobDock();
    LIB = await api('/api/library'); BDI.busy = '';
    if (state.tab === 'breakdowns') renderBreakdowns(); else bdiDraw();
    return;
  } catch (e) { BDI.msg = ['err', esc(e.message)]; }
  BDI.busy = ''; bdiDraw();
}

(function () {
  const host = document.getElementById('bdBody'); if (!host) return;
  new MutationObserver(() => {
    const bar = host.querySelector('.bdbar');
    if (!bar || host.querySelector('#bdIngest')) return;
    const el = document.createElement('div'); el.id = 'bdIngest'; el.className = 'bdingest';
    bar.parentNode.insertBefore(el, bar); bdiDraw();
  }).observe(host, { childList: true, subtree: true });
})();

// 对标库：顶部「待拆解」条 + 卡片上的收集来源
(function () {
  const host = document.getElementById('bdBody'); if (!host) return;
  let busy = false;
  new MutationObserver(async () => {
    if (busy || !host.querySelector('.toolbar') || host.querySelector('.bdq-wrap')) return;
    busy = true;
    try {
      const wrap = document.createElement('div'); wrap.className = 'bdq-wrap'; host.querySelector('.toolbar').after(wrap);
      const cs = await api('/api/collect/candidates');
      if (cs.length) wrap.innerHTML = `<div class="bdq"><b>待拆解 ${cs.length} 条 →<br><span style="font-weight:500;font-size:13px">转入对标库后，在卡片上点「🤖 AI 拆解」</span></b>
        ${cs.map((n) => `<a class="it" href="${esc(n.url)}" target="_blank"><div class="ccov">${n.cover ? `<img src="${esc(n.cover)}" onerror="this.remove()">` : ''}${esc((n.title || '').slice(0, 8))}</div><div><b>${esc(n.title)}</b><div class="k">${esc(n.author || '')} · ♥ ${n.likes ?? 0} · ${n.note_type === 'video' ? '视频' : '图文'}</div></div></a>`).join('')}</div>`;
      (LIB && LIB.breakdowns || []).forEach((b) => { if (!b.collect) return;
        const btn = host.querySelector(`[data-cover="${CSS.escape(b.id)}"]`); const card = btn && btn.closest('.bdc'); const bh = card && (card.querySelector('.bh-main') || card.querySelector('.bh'));
        if (bh && !bh.querySelector('.bdcol')) bh.insertAdjacentHTML('beforeend', `<div class="banner ok bdcol" style="font-size:14px;margin:8px 0 0">📥 来自收集${b.collect.keyword ? `：${esc(b.collect.keyword)}` : ''} · ${esc((b.collect.added_at || '').slice(5, 10))} · ♥ ${b.collect.likes ?? 0} ★ ${b.collect.collects ?? 0} 💬 ${b.collect.comments ?? 0}</div>`); });
    } catch (e) { } finally { busy = false; }
  }).observe(host, { childList: true });
})();

// ---------- 运行一个对标库 AI 任务 ----------
async function bdAIRun(b, act, body, btn) {
  if (btn) { btn.disabled = true; btn.textContent = '已排队…'; }
  try { const j = await aiSubmit(`/api/breakdowns/${encodeURIComponent(b.id)}/${act}`, body || {}); toast(`${j.name}：已开始，进度看右下角`); jobDock(); return j; }
  catch (e) { toast(e.message, true); if (btn) btn.disabled = false; }
}

// ---------- AI 拆解面板 ----------
async function bdAIPanel(b) {
  const box = modal('<div id="bdaiBody"></div>'); box.style.width = 'min(860px, 95vw)';
  const draw = (jobs) => {
    b = LIB.breakdowns.find((x) => x.id === b.id) || b;
    const run = (jobs || []).find((j) => j.status === 'queued' || j.status === 'running');
    const err = (jobs || []).filter((j) => j.status === 'error')[0];
    const hasVideo = !!b.video, cand = b.candidates || {};
    const cKeys = [['title_formula', '标题公式'], ['opening_pattern', '开头模式'], ['structure_template', '结构模板'], ['cover_template', '封面模板'], ['packaging_preset', '包装预设'], ['motion_effects', '动效']].filter(([k]) => cand[k] && (!Array.isArray(cand[k]) || cand[k].length));
    $('#bdaiBody').innerHTML = `<div class="row" style="justify-content:space-between;align-items:flex-start;gap:12px"><div style="min-width:0"><h2 style="margin:0 0 4px">🤖 ${esc(b.title)}</h2><div class="k">${esc(b.source.creator || '')} · ${esc(b.source.platform || '')} · ${esc(b.id)}</div></div><button class="btn sm" onclick="closeModal()">关闭</button></div>
      ${run ? jobBanner(run) : err ? jobBanner(err) : ''}
      <div class="bdai">
        <div class="bdai-row"><div><b>① 原视频</b><span class="k">${hasVideo ? '已下载，在 _inbox/对标视频/' : (b.media || 'video') === 'video' ? '还没下载（小红书要带 xsec_token 的分享链接）' : '图文笔记，不用下载'}</span></div>
          <div>${hasVideo ? `<button class="btn sm" data-bdvideo2="1">▶ 看视频</button>` : (b.media || 'video') === 'video' ? `<button class="btn sm primary" data-a="download">⬇ 下载视频</button>` : ''}</div></div>
        <div class="bdai-row"><div><b>② AI 拆解报告</b><span class="k">所选模型读字幕 / 转写 + 切镜、语速等硬指标，出 9 章节报告。${b.ai_lead ? '<br>结论：' + esc(b.ai_lead) : ''}</span></div>
          <div>${b.ai_report ? `<a class="btn sm" href="${b.ai_report}" target="_blank">打开报告</a> <button class="btn sm ghost" data-a="teardown">重新生成</button>` : `<button class="btn sm primary" data-a="teardown">生成报告</button>`}</div></div>
        <div class="bdai-row"><div><b>③ 对标检测</b><span class="k">按 products.md 判断适不适合对标、最适合哪个产品。${b.fit ? `<br>结论：<b>${esc(b.fit.verdict || '')}</b>${b.fit.best ? '，最适合 ' + esc(b.fit.best) : ''}` : ''}<br>想更准：把评论区截图放进 breakdown/${esc(b.id)}/comments/ 再检测（会用能看图的模型）。${b.has_comments ? ' ✓ 已有评论截图' : ''}</span></div>
          <div><button class="btn sm ${b.fit ? 'ghost' : 'primary'}" data-a="fit">${b.fit ? '重新检测' : '开始检测'}</button></div></div>
        <div class="bdai-row"><div><b>④ 深度拆解（看图）</b><span class="k">${b.deep_ai ? '已完成。勾选要入素材库的候选：' : b.kind === 'imported' ? '用能看图的模型看封面、开头逐帧和镜头总览，拆标题 / 封面 / 开头 / 结构 / 动效，新建一条 dbs 拆解。需要先下载视频，耗时几分钟。' : '这条是以前在 Claude 对话里拆的，已经是深度拆解。'}</span></div>
          <div>${b.kind === 'imported' && !b.deep_ai ? `<button class="btn sm primary" data-a="deep" ${hasVideo ? '' : 'disabled title="先下载视频"'}>开始深度拆解</button>` : ''}</div></div>
        ${b.deep_ai && cKeys.length ? `<div class="bdai-cand">${(b.library_applied || []).length ? `<div class="banner ok big">✓ 已入素材库：${esc(b.library_applied.join('、'))}</div>` : ''}
          ${cKeys.map(([k, n]) => `<label class="ck"><input type="checkbox" data-ck="${k}" ${(b.library_applied || []).length ? '' : 'checked'}> <b>${n}</b> <span class="k">${esc(JSON.stringify(cand[k]).slice(0, 160))}</span></label>`).join('')}
          <button class="btn primary" data-a="apply">入素材库</button></div>` : ''}
      </div>`;
    $$('[data-a]', $('#bdaiBody')).forEach((x) => x.onclick = async () => {
      const a = x.dataset.a;
      if (a === 'apply') { const keys = $$('[data-ck]:checked').map((c) => c.dataset.ck); if (!keys.length) return toast('先勾选', true);
        try { const r = await api(`/api/breakdowns/${encodeURIComponent(b.id)}/apply-library`, { keys }); toast(`已入素材库：${r.added.join('、')}`); LIB = await api('/api/library'); draw(jobs); } catch (e) { toast(e.message, true); } return; }
      await bdAIRun(b, a, a === 'download' ? { teardown: false } : {}, x);
      watchJobs(b.id, (js) => { if ($('#bdaiBody')) draw(js); }, async (js) => { LIB = await api('/api/library'); if ($('#bdaiBody')) draw(js); if (state.tab === 'breakdowns') renderBreakdowns(); });
    });
    const v = $('[data-bdvideo2]', $('#bdaiBody')); if (v) v.onclick = () => bdVideoDialog(b);
    const pre = $('.ailive', $('#bdaiBody')); if (pre) pre.scrollTop = pre.scrollHeight;
  };
  draw([]);
  watchJobs(b.id, (js) => { if ($('#bdaiBody')) draw(js); }, async (js) => { if ($('#bdaiBody')) draw(js); });
}

// ---------- 右下角任务中心：所有在跑的 AI / 下载任务 ----------
let _dockT = null, dockRequest = 0, dockWasActive = false;
let dismissedJobs = new Set();

function dockTaskName(job) {
  const platform = {bili:'B站', wx:'视频号', xhs:'小红书', douyin:'抖音'}[job.target?.split(':')[1]];
  if (job.kind === 'acc-install') return '安装浏览器组件';
  if (platform && job.kind === 'acc-bind') return '绑定' + platform + '账号';
  if (platform && job.kind === 'acc-fetch') return '读取' + platform + '数据';
  return job.name;
}

async function jobDock() {
  clearTimeout(_dockT);
  const request = ++dockRequest;
  let r;
  try { r = await api('/api/jobs'); }
  catch (e) {
    if (request === dockRequest) _dockT = setTimeout(jobDock, 3000);
    return;
  }
  if (request !== dockRequest) return;
  const jobs = r.jobs || [];
  let el = $('#jobDock');
  if (!jobs.length) {
    el?.remove();
    dismissedJobs = new Set();
    if (!dockWasActive) return;
    dockWasActive = false;
    try {
      LIB = await api('/api/library');
      if (state.tab === 'breakdowns') renderBreakdowns();
      if (state.tab === 'drafts' && typeof renderDrafts === 'function') renderDrafts();
    } catch (e) { /* 下一次打开页面时重新读取。 */ }
    return;
  }
  dockWasActive = true;
  _dockT = setTimeout(jobDock, 2500);
  const visible = jobs.filter(j => !dismissedJobs.has(j.id));
  if (!visible.length) { el?.remove(); return; }
  if (!el) {
    el = document.createElement('div');
    el.id = 'jobDock';
    el.className = 'jobdock';
    el.innerHTML = '<div class="jd-head"><b></b><button class="btn sm" type="button" aria-label="关闭任务提示" title="关闭提示，任务继续运行">关闭</button></div><div class="jd-items"></div>';
    (document.getElementById('odTaskCorner')||document.body).appendChild(el);
  }
  $('.jd-head b', el).textContent = '正在处理 ' + visible.length + ' 个任务';
  $('.jd-head button', el).onclick = () => {
    dismissedJobs = new Set(jobs.map(j => j.id));
    el.remove();
  };
  $('.jd-items', el).innerHTML = visible.slice(0, 6).map(j => {
    const target = j.target?.startsWith('acc:') ? '' : (j.target || '').replace(/^ingest:.*/, '新链接');
    const message = [target, j.progress].filter(Boolean).join(' · ');
    return `<div class="jd"><span class="spin"></span><span>${esc(dockTaskName(j))}</span><span class="k" title="${esc(message)}">${esc(message)}</span></div>`;
  }).join('');
}
document.addEventListener('visibilitychange', () => { if (!document.hidden) jobDock(); });
window.addEventListener('focus', () => { if (dockWasActive) jobDock(); });
_dockT = setTimeout(jobDock, 1500);
