// OneDraft 剪辑工作台 · 前端（无框架）
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const api = async (url, body) => {
  const r = await fetch(url, body === undefined ? {} : { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({ error: r.status === 404 ? '工作台后台是旧版本，还没有这个功能：关掉「启动 OneDraft」的终端窗口，再双击重新打开' : `工作台后台没有正常回应（${r.status}）：重启一次「启动 OneDraft」再试` }));
  if (j && j.error) throw new Error(j.error);
  return j;
};
function toast(msg, err) {
  const t = $('#toast'); t.setAttribute('role', err ? 'alert' : 'status'); t.textContent = msg; t.className = 'toast' + (err ? ' err' : ''); t.hidden = false;
  clearTimeout(toast._t); toast._t = setTimeout(() => (t.hidden = true), err ? 6000 : 2600);
}
function modal(html, small) { LayoutGrid.suspend(); TalkPreview.dispose(); const m = $('#modal'), b = $('#mbox'); b.className = 'mbox' + (small ? ' small' : ''); b.innerHTML = html; m.hidden = false; return b; }
$('#modal').addEventListener('click', (e) => { if (e.target.id === 'modal') closeModal(); });
function closeModal() { LayoutGrid.resume(); TalkPreview.dispose(); $('#modal').hidden = true; $('#mbox').innerHTML = ''; window.__odOpenBid = ''; window.__odOpenNoteId = ''; window.__odOpenLayout = ''; }

var LIB = null; let LIB_VER = 0; let LAST_LIB_VER = -1; var PNAV_LOCK = 0; var PNAV_CLICKED = '';
const state = { tab: 'home', sub: 'layouts', pid: null, style: 'neo-brutal', aspect: '16x9', poll: null, view: 'active', bdGroup: false, bdSmall: true, bdSort: 'added', bdQ: '', dashFilter: '' };
let PLIST = [];
async function refreshLib(syncProject, isCurrent = () => true, layoutsOnly = false) {
  const data = await api(layoutsOnly ? '/api/library?section=layouts' : '/api/library');
  if (!isCurrent()) return null;
  LayoutGrid.invalidate();
  LIB = layoutsOnly ? {...LIB, layouts:data.layouts, styles:data.styles, intents:data.intents} : data;
  window.LIB = LIB;
  LIB_VER++;
  if (syncProject && state.pid) { LAST = ''; if (state.tab === 'projects') renderProject(); }
  return LIB;
}

// ---------------- 导航 ----------------
$$('.top nav button').forEach((b) => b.onclick = () => showTab(b.dataset.tab));
function showTab(t, initialLibrary = false) {
  if (t !== 'library') {
    layoutSearchRevision++;
    LayoutGrid.dispose();
  }
  if (t !== 'library') PackagePreview.stop();
  state.tab = t;
  try { localStorage.setItem('od-tab', t); } catch {}   // 12-09：刷新页面停在原来那一页
  try { pickBar(); } catch {}   // 12-10 离开素材库时收起「添加至草稿」条
  $$('.top nav button').forEach((b) => b.classList.toggle('on', b.dataset.tab === t));
  $$('.tab').forEach((s) => s.classList.toggle('on', s.id === 'tab-' + t));
  if (t === 'projects' && state.pid && LAST_LIB_VER !== LIB_VER) { LAST = ''; renderProject(); }
  if (t === 'library') renderLib(initialLibrary);
  if (t === 'presets') renderPresets();
  if (t === 'breakdowns') renderBreakdowns();
  if (t === 'drafts') renderDrafts();
  if (t === 'review') renderReview();
  if (t === 'collect' && typeof renderCollect === 'function') renderCollect();   // 采集标签页是私有版自带的，开源版没有
  if (t === 'home' && typeof renderHome === 'function') renderHome();
}
$$('#libNav button').forEach(b => b.onclick = () => {
  if (state.sub !== b.dataset.sub) $('#libBody').scrollTop = 0;
  state.sub = b.dataset.sub;
  $$('#libNav button').forEach(x => x.classList.toggle('on', x === b));
  renderLib();
});

// ---------------- 项目 ----------------
const PHASE = { queued: ['排队中', 'var(--skip)'], running: ['运行中', 'var(--run)'], error: ['出错', 'var(--err)'], to_push: ['待推送', 'var(--warn)'], pushed: ['已推送', 'var(--ok)'], todo: ['未完成', 'var(--soft)'] };
let _lastProjectsSig = '';
async function loadProjects(force = false) {
  PLIST = await api('/api/projects');
  if (PLIST.length && PLIST.some((p) => !p.phase)) {   // 页面是新的、后台服务还是旧的
    $('#projectList').innerHTML = `<div class="banner err" style="margin-top:12px">工作台后台还是旧版本。请关掉所有「启动 OneDraft」的终端窗口，再双击「启动 OneDraft.command」。</div>`;
    return;
  }
  const sig = JSON.stringify([state.view, state.dashFilter, state.pid, PLIST.map((p) => [p.id, p.phase, p.done, p.total, p.archived, p.title])]);
  if (!force && sig === _lastProjectsSig) return;
  _lastProjectsSig = sig;
  renderDash();
  const arch = PLIST.filter((p) => p.archived), act = PLIST.filter((p) => !p.archived);
  $('#histN').textContent = arch.length ? `（${arch.length}）` : '';
  $('#histBtn').classList.toggle('on', state.view === 'archived');
  let list = state.view === 'archived' ? arch : act;
  if (state.dashFilter && state.view !== 'archived') list = list.filter((p) => state.dashFilter === 'todo' ? ['todo', 'error'].includes(p.phase) : state.dashFilter === 'running' ? ['running', 'queued'].includes(p.phase) : p.phase === state.dashFilter);
  const head = state.view === 'archived' ? `<div class="listhead"><b>历史项目</b><button class="btn sm" id="backActive">← 返回进行中</button></div>`
    : state.dashFilter ? `<div class="listhead"><b>筛选：${({ todo: '未完成', running: '正在跑', to_push: '待推送' })[state.dashFilter]}</b><button class="btn sm" id="clearFilter">显示全部</button></div>` : '';
  $('#projectList').innerHTML = head + (list.length ? list.map((p) => `
    <div class="pitem ${p.id === state.pid ? 'on' : ''}" data-id="${esc(p.id)}">
      <div class="t">${p.test ? '<span class="testtag">测试</span>' : ''}${esc(p.title)}</div>
      <div class="m"><span>${p.aspect === '9x16' ? '竖版' : '横版'}</span><span>${p.mode === 'screencast' ? '录屏即口播' : p.mode === 'tts' ? '配音 + 素材' : p.mode === 'rework' ? '成片重剪' : p.mode === 'footage' ? '素材剪辑' : ''}</span><span>${esc((p.created || '').slice(5))}</span><b style="color:${(PHASE[p.phase] || PHASE.todo)[1]}">${(PHASE[p.phase] || PHASE.todo)[0]}</b></div>
      <div class="bar"><i style="width:${Math.round(p.done / p.total * 100)}%"></i></div>
    </div>`).join('') : `<p style="color:var(--soft);margin-top:16px">${state.view === 'archived' ? '还没有归档的项目' : '没有项目'}</p>`);
  $$('.pitem').forEach((el) => el.onclick = () => openProject(el.dataset.id));
  $('#backActive') && ($('#backActive').onclick = () => { state.view = 'active'; loadProjects(); });
  $('#clearFilter') && ($('#clearFilter').onclick = () => { state.dashFilter = ''; loadProjects(); });
}
function renderDash() {
  const act = PLIST.filter((p) => !p.archived);
  const n = (f) => act.filter(f).length;
  const items = [['todo', '未完成', n((p) => ['todo', 'error'].includes(p.phase)), 'todo'], ['running', '正在跑', n((p) => ['running', 'queued'].includes(p.phase)), 'run'],
    ['to_push', '待推送', n((p) => p.phase === 'to_push'), 'push']];
  $('#dash').innerHTML = items.map(([k, label, v, cls]) => `<button class="dk ${cls} ${v ? 'has' : ''} ${state.dashFilter === k ? 'on' : ''}" data-k="${k}"><b>${v}</b><span>${label}</span></button>`).join('');
  $$('#dash .dk').forEach((b) => b.onclick = () => { state.dashFilter = state.dashFilter === b.dataset.k ? '' : b.dataset.k; state.view = 'active'; showTab('projects'); loadProjects(); });
}
$('#histBtn').onclick = () => { state.view = state.view === 'archived' ? 'active' : 'archived'; state.dashFilter = ''; loadProjects(); };
setInterval(() => { if (!document.hidden) loadProjects().catch(() => {}); }, 3000);

// 项目页左侧导航抽屉：平时收起，鼠标移入左边缘/把手展开，移出延迟收起，不挤压详情区
(() => {
  const dock = $('#plistDock');
  if (!dock) return;
  let closeTimer = null;
  const setOpen = (on) => { clearTimeout(closeTimer); dock.classList.toggle('open', !!on); };
  const scheduleClose = () => { clearTimeout(closeTimer); closeTimer = setTimeout(() => dock.classList.remove('open'), 180); };
  ['.plist-edge', '.plist-handle', '.plist'].forEach((sel) => {
    const el = $(sel, dock);
    if (!el) return;
    el.addEventListener('mouseenter', () => setOpen(true));
    el.addEventListener('mouseleave', scheduleClose);
  });
  $('#plistHandle', dock)?.addEventListener('click', () => setOpen(!dock.classList.contains('open')));
  $('#projectList', dock)?.addEventListener('click', (e) => { if (e.target.closest('.pitem')) setOpen(false); });
})();

// 项目页右上角 / 空状态「新建项目」按钮点击委托
$('#projectDetail')?.addEventListener('click', (e) => {
  if (e.target.closest('#newProject, [data-new-project]')) openNewProjectDialog();
});

async function openNewProjectDialog(startMode) {
  if (!LIB) LIB = await api('/api/library');
  const b = modal(`<h2>新建剪辑项目</h2>
    <div class="np-source">
      <label class="f">项目名<input type="text" id="np_title" placeholder="例如：Grok Bot 自动化工作流"></label>
      <label class="f">文案（script.json，任意 AI 或手写都可以）<select id="np_script"><option value="">不使用文案</option>
        ${LIB.scripts.map((s) => `<option value="${esc(s.path)}">${esc(s.topic)}（${s.lines} 句）</option>`).join('')}</select></label>
    </div>
    <div class="modes" id="np_mode" role="group" aria-label="剪辑方式">
      <button class="mode" data-mode="footage"><b>从素材开始</b><span>多段视频、图片、独立声音或自由录屏。可以先剪画面，之后再配旁白。</span></button>
      <button class="mode on" data-mode="talking"><b>口播 + 录屏</b><span>口播和录屏分开录。录屏按文案放到对应句子上，人像在版式 / 录屏时变成小窗。</span></button>
      <button class="mode" data-mode="screencast"><b>录屏即口播</b><span>一边操作一边讲，录屏自带声音。不说话的操作段自动加速而不是剪掉；有摄像头画面可以做成小窗。</span></button>
      <button class="mode" data-mode="tts"><b>配音 + 素材</b><span>不出镜。口播稿用 MiniMax 配音，画面全部由素材站空镜、版式、录屏组成。要先选文案。</span></button>
      <button class="mode" data-mode="rework"><b>成片重剪</b><span>已经有一条完整的片子？上传上来，AI 按转写挑出值得保留的部分，重新剪紧凑，字幕照常加。不用选文案。</span></button>
    </div>
    <div class="np-options">
      <label class="f">画幅<select id="np_aspect"><option value="9x16">竖版 9:16</option><option value="16x9">横版 16:9</option></select></label>
      <label class="f">视频类型<select id="np_kind">${DirectorUI.types('auto','随导演稿或自动判断')}</select></label>
      <label class="f">动效主题<select id="np_style"><option value="" selected>按包装推荐</option>${styleOptions('')}</select></label>
    </div>
    <div class="row np-actions">
      <span>选了文案，画幅和风格就跟文案走。</span>
      <button class="btn" onclick="closeModal()">取消</button>
      <button class="btn primary" id="np_ok">创建</button>
    </div>`);
  b.style.removeProperty('width');
  b.classList.add('new-project');
  let mode = 'talking';
  const setMode = (m) => {
    mode = m;
    $$('#np_mode .mode', b).forEach((x) => {
      const selected = x.dataset.mode === m;
      x.classList.toggle('on', selected);
      x.setAttribute('aria-pressed', String(selected));
    });
  };
  setMode(startMode === 'footage' ? 'footage' : 'talking');
  if(startMode==='footage'){
    $('#np_kind').value=$('#hmType')?.value||'auto';
  }
  $$('#np_mode .mode', b).forEach((el) => el.onclick = () => setMode(el.dataset.mode));
  $('#np_script', b).onchange = () => {
    const sc = (LIB.scripts || []).find((s) => s.path === $('#np_script', b).value);
    if (!sc) return;
    if (mode!=='footage' && ['tts', 'screencast', 'talking'].includes(sc.record_mode)) setMode(sc.record_mode);
    if (['9x16', '16x9'].includes(sc.aspect)) $('#np_aspect', b).value = sc.aspect;
    if (!$('#np_title', b).value.trim() && sc.topic) $('#np_title', b).value = sc.topic;
  };
  $('#np_ok', b).onclick = async () => {
    const title = $('#np_title').value.trim(); if (!title) return toast('先填项目名', true);
    if (mode === 'tts' && !$('#np_script').value) return toast('配音 + 素材模式要先选一份文案', true);
    const btn = $('#np_ok'); btn.disabled = true; btn.textContent = '正在创建…';
    try {
      const r = await api('/api/projects', { title, video_type: $('#np_kind').value, aspect: $('#np_aspect').value, style: $('#np_style').value, script: $('#np_script').value, mode });
      closeModal(); showTab('projects'); state.view = 'active'; state.dashFilter = ''; await loadProjects(); openProject(r.id);
      toast(`已创建「${title}」，项目文件夹已保存`);
    } catch (e) {
      btn.disabled = false; btn.textContent = '创建';
      $('#np_err')?.remove();
      btn.closest('.row').insertAdjacentHTML('beforebegin', `<div class="banner err" id="np_err">没创建成功：${esc(e.message)}。项目没有保存，请把这段话发给 AI 助手。</div>`);
    }
  };
}

const emptyProjectHTML = $('#projectDetail').innerHTML;
async function archiveProject(pid, restore, button) {
  if (button.disabled || state.pid !== pid) return;
  const visible = () => $$('#projectList .pitem').map(el=>el.dataset.id);
  const before = visible(), index = before.indexOf(pid);
  const neighbors = index<0 ? [] : [...before.slice(index+1), ...before.slice(0,index).reverse()];
  button.disabled = true;
  try {
    await api('/api/projects/'+encodeURIComponent(pid)+'/update', {archived:!restore});
    toast(restore ? '已恢复到进行中' : '已归档，可在「历史项目」中查看');
    if (state.pid !== pid) return loadProjects();
    state.view = 'active';
    if (restore) state.dashFilter = '';
    await loadProjects(true);
    if (state.pid !== pid) return;
    if (!visible().length && state.dashFilter) {
      state.dashFilter = '';
      await loadProjects(true);
      if (state.pid !== pid) return;
    }
    const ids = visible();
    const next = restore ? pid : neighbors.find(id=>ids.includes(id)) || ids[0] || null;
    await openProject(next);
    $('#projectList .pitem.on')?.scrollIntoView({block:'nearest'});
  } catch (error) {
    toast(error.message,true);
  } finally {
    button.disabled = false;
  }
}

async function openProject(pid) {
  state.pid = pid; LAST = ''; window.PRAW = []; window.BRSX = null; clearInterval(state.poll);
  $$('.pitem').forEach((el) => el.classList.toggle('on', el.dataset.id === pid));
  if (!pid) {
    state.selBlock = null;
    state.selBlocks = [];
    $('#projectDetail').innerHTML = emptyProjectHTML;
    window.OD_AGENT?.sync();
    return;
  }
  await renderProject();
  if (state.pid !== pid) return;
  state.poll = setInterval(async () => { if (!document.hidden && state.tab === 'projects' && state.pid === pid) await renderProject(true); }, 2500);
}

let LAST = '';
// 项目页顶部通知条关闭记录（按 项目ID::类型 记住已关闭的结果签名，轮询/刷新不重复弹出，新结果自动重新弹出）
const BANNER_STORE = 'od-dismissed-banners';
function loadDismissedBanners() {
  try { return JSON.parse(localStorage.getItem(BANNER_STORE) || '{}') || {}; } catch { return {}; }
}
function isBannerDismissed(pid, key, sig) {
  return loadDismissedBanners()[`${pid}::${key}`] === String(sig ?? '');
}
function dismissBanner(pid, key, sig) {
  try {
    const m = loadDismissedBanners();
    m[`${pid}::${key}`] = String(sig ?? '');
    const ks = Object.keys(m);
    if (ks.length > 200) ks.slice(0, ks.length - 200).forEach((k) => delete m[k]);
    localStorage.setItem(BANNER_STORE, JSON.stringify(m));
  } catch {}
}
// 12-20 时间线悬停浮层：body 上的单例。整页重渲染 / 重画动效轨会换掉触发它的块，旧块的 mouseleave 不再派发，
// 所以凡是重画之前都先 tlTipHide() 关一次，否则显示着内容的浮层没人再去关它。
window.tlTip = function () {
  let t = document.querySelector('.tl-tip');
  if (!t) { t = document.createElement('div'); t.className = 'tl-tip'; t.style.display = 'none'; document.body.appendChild(t); }
  return t;
};
window.tlTipHide = function () { const t = document.querySelector('.tl-tip'); if (t) t.style.display = 'none'; };
// 录屏小条拖动时画的「插到这里」线；换一个位置 / 松手 / 取消都要擦掉
window.tlDragClear = function () { document.querySelectorAll('.tl-chip.ins-before, .tl-chip.ins-after').forEach((x) => x.classList.remove('ins-before', 'ins-after')); };

async function renderProject(isPoll) {
  const pid = state.pid; if (!pid) return;
  if (!LIB) await refreshLib(false);
  if(isPoll && (Footage.showing(pid) || $('#odDialog[open]'))) return;
  const projectData = await api('/api/projects/' + encodeURIComponent(pid));
  if (pid!==state.pid) return;
  if(projectData.project.mode==='footage'||Footage.active(pid))return Footage.open(pid,projectData);
  const D = projectData.track_lines ? {...projectData,script:{...projectData.script,lines:projectData.track_lines}} : projectData;
  const sig = JSON.stringify({files:D.files, project:D.project, revision:D.tracks?.revision,
    content:[D.status,D.artifacts,D.src,D.script,D.layouts,D.motion_versions,D.layout_runs,D.captions,D.bilingual,LIB_VER]});   // D.src：原片时间轴；LIB_VER：自定义包装/版式增删后立即同步
  // Publishing an AI candidate adds a file without committing the selected clip.
  if (isPoll && !D.status.running && $('#projectDetail .script-studio .clip-editor') && LAST) {
    const prior=JSON.parse(LAST);
    const before=prior.files?.raw||[];
    const added=D.files.raw.filter(name=>!before.includes(name));
    if(added.length && before.every(name=>D.files.raw.includes(name)) &&
        added.every(name=>/^ai_(image|video|motion)_/.test(name)) &&
        prior.revision===D.tracks?.revision && JSON.stringify(D.project)===JSON.stringify(prior.project))return;
  }
  if (isPoll && sig === LAST) return; LAST = sig; LAST_LIB_VER = LIB_VER;
  const p = D.project, st = D.status, portrait = p.aspect === '9x16', SCM = p.mode === 'screencast', TTSM = p.mode === 'tts', RWM = p.mode === 'rework';
  const samePid = window.__TL_PID === pid;
  if (!samePid) { window.__TL_PID = pid; state.selBlock = null; state.selBlocks = []; }   // 换了项目：上一个项目里选中的块不带过来（详情栏按块的类型和 id 渲染）
  const studioView = TimelineUI.snapshot(samePid && $('#projectDetail .script-studio'));
  const slotsOf = (v) => (Array.isArray(v) ? v : typeof v === 'object' && v ? [v] : v ? [{ file: v, start: 0 }] : []).filter((x) => x && x.file);   // 12-18 一位多条录屏：[{file,start,why},...] / 单值 / 空都认
  const missSlot = (v) => !slotsOf(v).length;
  if (TTSM && !window.MEDIA) { try { window.MEDIA = await api('/api/media/config'); } catch (e) { window.MEDIA = { voices: [], presets: [] }; } }
  const _M = window.MEDIA || {};
  const TTSP = _M.tts_provider || 'minimax';
  const TTS_CFG = _M[TTSP] || _M.minimax || {};
  const TTS_PRE = (_M.provider_presets && _M.provider_presets[TTSP]) || (TTSP === 'minimax' ? (_M.presets || []) : []);
  const VOICES = TTSM ? [...(TTS_CFG.voices || []), ...TTS_PRE].filter((v, i, a) => a.findIndex((x) => x.id === v.id) === i) : [];
  const PK = DirectorUI.currentPack(p.packaging || D.script?.packaging_preset);
  const capV = p.caption_variant || (PK.caption_variants || [])[0]?.id;
  const mainName = SCM ? '讲解录屏' : RWM ? '原片视频' : '口播';
  const running = st.running, done = (s) => st.stages[s]?.state === 'done';
  const err = st.order.map((s) => st.stages[s]).find((x) => x.state === 'error');
  const pushSt = st.stages.push?.state;
  if (window.__PUSH_WATCH && window.__PUSH_WATCH.pid === pid) {
    if (pushSt === 'done') {
      window.__PUSH_WATCH = null;
      toast('✓ 已推送到剪映草稿箱：「' + (st.draft || p.title) + '」');
    } else if (pushSt === 'error') {
      window.__PUSH_WATCH = null;
      toast('推送失败：' + (st.stages.push?.msg || '请查看处理记录'), true);
    }
  }
  const music = LIB.audio.filter((a) => a.sub === 'music' && (a.cache_file || a.src_url));
  const looks = Object.keys(LIB.presets.looks || {}).filter((k) => !k.startsWith('_'));
  const scroll = $('#projectDetail').scrollTop;
  const vids = D.files.raw.filter((f) => /\.(mp4|mov|m4v|mkv|webm)$/i.test(f));
  const auds = D.files.raw.filter((f) => /\.(m4a|mp3|wav|aac|flac|ogg)$/i.test(f));   // 12-18 配音音频：tts 模式可指派为口播
  const imgs = D.files.raw.filter((f) => /\.(png|jpe?g|webp)$/i.test(f));            // AI 生图与本地图片素材（可拖到 B-roll 轨道）
  const scrUses = (f) => Object.entries(p.screens || {}).filter(([, v]) => slotsOf(v).some((x) => x.file === f)).map(([k]) => k);   // 这条文件被哪些录屏位引用
  // 12-20 时间线画布数据。12-21 起四种模式都画时间线，时间轴按情况取三种来源（TL.base）：
  //   aligned  成片时间：有导演稿且对齐过（口播 + 录屏 / 配音 + 素材 / 录屏即口播 / 成片重剪出了方案之后）
  //   est      估算：有导演稿但还没转写对齐——句子按字数排位置（标明是估算），素材现在就能配；对齐后自动换成成片时间
  //   src      原片时间：没有导演稿（纯口播 / 录屏即口播不选文案 / 成片重剪出方案之前）——主素材自己的时长 + 转写的每一句 + 粗剪的区间
  //   none     没有导演稿、也还没选主素材：时间轴画不出来，各轨留空位（素材照样能拖进去指派）
  // 录屏即口播：引擎认导演稿的版式句和素材句、忽略录屏句；成片重剪出了方案，导演稿的每一句就是原片里保留的一段。
  const TL = (() => {
    const al = {}; (D.align || []).forEach((a) => { al[a.id] = a; });
    const said = (l) => !['', '—', '-'].includes(String(l.text || '').trim());   // 和后台 broll_view 同一个口径：没有口播文字的句子不进时间线
    let base = 'none', lines = [], total = 0.1;
    if (D.script && D.align.length) { base = 'aligned'; lines = D.script.lines.filter((l) => al[l.id]); total = Math.max(0.1, D.align[D.align.length - 1].span_end); }
    else if (D.script) {
      base = 'est'; lines = D.script.lines.filter(said);
      let t = 0;   // 按字数估：中文口播一分钟约 250 字（4.2 字 / 秒），标点不算，每句至少 1.2 秒
      lines.forEach((l) => { const n = Math.max(1, String(l.text).replace(/[\s，。？！；、,.?!;：:“”"'（）()《》—…·]/g, '').length), d = Math.max(1.2, n / 4.2);
        al[l.id] = { start: +t.toFixed(2), end: +(t + d).toFixed(2), span_end: +(t + d).toFixed(2), guess: true }; t += d; });
      total = Math.max(0.1, t);
    }
    else if (D.src) { base = 'src'; total = Math.max(0.1, D.src.dur); }
    const pct = (t) => Math.max(0, Math.min(100, t / total * 100));
    const skey = (l) => { const s = String((l.visual || {}).need || l.id).split('：')[0].split(':')[0].trim(); return s.replace(/\s*后半$/, ''); };
    const slots = (D.needs || []).map((k) => {
      const ls = lines.filter((l) => (l.visual || {}).type === 'screen' && skey(l) === k);
      if (!ls.length) return null;
      const t0 = Math.min(...ls.map((l) => al[l.id].start));
      const t1 = Math.max(...ls.map((l) => al[l.id].span_end));
      return { key: k, t0, t1, segs: slotsOf(p.screens?.[k]), need: ls.map((l) => (l.visual || {}).need || '').find(Boolean) || '', lines: ls };
    }).filter(Boolean);
    const count = base === 'src' ? ((D.src?.segs || []).length) : lines.length;
    const {zoom, lanePx, ticks} = TimelineUI.scale(count, window.TL_ZOOM);
    return { al, total, pct, lines, skey, slots, base, est: base === 'est', src: D.src || null, count, lanePx, ticks, zoom };
  })();
  // 下面这些是画时间线各行用的片段和说法，按模式和 TL.base 取
  const selOf = (kind, same) => (state.selBlock?.kind === kind && (!same || same(state.selBlock)) ? 'sel' : '');
  const gone = (f) => !!f && !D.files.raw.includes(f);   // 选过的文件不在素材池里了（改名 / 删了）
  const LAB_MAIN = SCM ? '讲解录屏' : RWM ? '原片' : TTSM ? '配音' : '主口播', LAB_SEG = RWM ? '原片内容' : SCM ? '录屏内容' : '口播内容', MAINWORD = mainName + (SCM || RWM ? '' : '视频');   // 「口播视频」「讲解录屏」「原片视频」
  const TN = [], TG = (st.stages.transcribe || {}).name || '转写口播';
  if (TL.base === 'est') TN.push(`还没有逐句时间：块的位置是按字数估算的（预计全片约 ${Math.round(TL.total)} 秒）。${running ? '正在处理，' : `跑一次「${esc(TG)}」或「▶ 一键剪辑」，`}对齐以后就是真实时间。录屏位、素材现在就可以配，不用等。`);
  if (TL.base === 'src' && RWM) TN.push('还没有剪辑方案：点下面「✂ AI 生成剪辑方案」，AI 挑出值得保留的区间后，这里按保留区间逐句排列。');
  if (TL.base === 'none') TN.push(TTSM ? '配音 + 素材模式不用准备口播视频，AI 按口播稿配。点「▶ 一键剪辑」后，这里按导演稿逐句排开。'
    : `还没有${LAB_MAIN}：把素材池里的视频拖到下面「${LAB_MAIN}」块上（或点那个块选）。选好并转写后，这里按原片时间画出每一句。`);
  const scrHere = (D.script ? D.script.lines : []).filter((l) => (l.visual || {}).type === 'screen');
  if (SCM && scrHere.length) TN.push(`录屏即口播的画面就是讲解录屏本身：导演稿里标了「录屏」的句子（${scrHere.map((l) => l.id).join('、')}）不用另外配录屏。`);
  const TLSUB = TL.base === 'aligned' ? (RWM ? '成片时间 · 每个块 = 原片里保留的一段 · 想换取舍，在下面「AI 重剪」里改要求重出方案'
      : SCM ? '按导演稿逐句自动排列 · 点素材块搜素材、换 AI 动效 · 点击块在下方编辑'
      : '按导演稿逐句自动排列 · 一个位配了多条录屏时拖 ⠿ 换顺序 · 素材卡拖到块上指派 · 点击块在下方编辑')
    : TL.base === 'est' ? '还没转写对齐，时间戳是按字数估算的'
    : TL.base === 'src' ? `按${LAB_MAIN}自己的时间画 · 斜纹 = 加速 / 剪掉的区间，点开看原因`
    : TTSM ? '配音生成后按导演稿逐句排列' : '选好主素材、转写以后自动排列';
  const tlFmt = TimelineUI.time;
  const referenceKey = 'onedraft_script_dim:' + pid;
  const tlLayerOn = k => k === 'script' ? sessionStorage.getItem(referenceKey) !== '1' : !(p.track_mutes || []).includes(k);
  const tlLabSw = (k, label, title) => {
    const hints = {script:'仅调整参考文字显示，不影响成片', aud:'控制原声或配音及背景音乐，音效单独控制',
      main:TTSM?'控制配音，保留其他画面':'控制基准画面，原声由音频轨控制'};
    return TimelineUI.label(k, label, TimelineUI.toggle(k, label, tlLayerOn(k), running, hints[k]), title);
  };
  const pvFirstScr = (() => { for (const k of Object.keys(p.screens || {})) { const arr = slotsOf(p.screens[k]); if (arr.length && arr[0].file && !gone(arr[0].file)) return arr[0].file; } return ''; })();
  const pvFinal = !st.source_dirty && D.artifacts.preview ? `${D.artifacts.preview}?v=${encodeURIComponent(st.stages.preview?.ended || '')}` : '';
  const pvMain = (TTSM ? [p.voice_audio] : [p.aroll, pvFirstScr]).find(f => f && !gone(f)) || '';
  const PFXITEMS = TL.lines.filter((l) => l.aroll_fx).map((l) => ({ id: l.id, name: String(l.aroll_fx.name || l.aroll_fx), a: TL.al[l.id] })).filter((x) => x.a);
  const CAMFXITEMS = TL.lines.filter(l => l.camera).map(l => {
    const start=TL.al[l.id], last=l.camera.planned && TL.al[l.camera.until];
    const a=start && last && last.span_end>start.span_end ? {...start,span_end:last.span_end} : start;
    return {id:l.id, label:TimelineUI.cameraLabel(l.camera), a};
  }).filter(x => x.a && x.label);
  const KWITEMS = []; TL.lines.forEach((l) => { const a = TL.al[l.id]; if (!a) return; const fx = (l.kw_fx && typeof l.kw_fx === 'object') ? l.kw_fx : {}; const marks = Array.isArray(l.marks) ? l.marks : []; const kws = Array.isArray(l.keywords) ? l.keywords : []; const words = [...new Set([...marks, ...kws, ...Object.keys(fx)].map((w) => String(w || '').trim()).filter(Boolean))]; words.forEach((word, idx) => { const val = fx[word] || {}; const hasFx = !!(val.huazi || val.anim_in || val.anim_loop || val.anim_out); KWITEMS.push({ id: l.id, word, val, hasFx, isMark: marks.includes(word), idx, count: words.length, a }); }); });
  const SFXITEMS = []; TL.lines.forEach((l) => { const a = TL.al[l.id]; if (!a || !Array.isArray(l.sfx)) return; l.sfx.forEach((name, idx) => { SFXITEMS.push({ id: l.id, name: String(name), idx, a }); }); });
  const CAPITEMS = Array.isArray(D.captions) ? D.captions.filter((c) => c && typeof c.start === 'number' && typeof c.end === 'number') : [];
  const PFXROW = D.script ? `<div class="tl-row tl-layer-row ${tlLayerOn('pfx') ? '' : 'tl-layer-off'}">${tlLabSw('pfx', '人物特效', '导演稿中的人物特效（aroll_fx）')}<div class="tl-lane">${PFXITEMS.map((x) => `<div class="tl-block tl-pfx ${selOf('pfx', (s) => s.id === x.id)}" style="left:${TL.pct(x.a.start).toFixed(2)}%;width:${Math.max(4, TL.pct(x.a.span_end) - TL.pct(x.a.start)).toFixed(2)}%" data-pfx="${esc(x.id)}" data-t0="${x.a.start}" title="${esc(x.id)} 人物特效：${esc(x.name)}"><b>${esc(x.name)}｜${esc(x.id)}</b></div>`).join('') || '<div class="tl-empty">导演稿暂无人物特效</div>'}</div></div>` : '';
  const CAMFXROW = (D.script && !TTSM && !SCM) ? `<div class="tl-row tl-layer-row ${tlLayerOn('camfx') ? '' : 'tl-layer-off'}">${tlLabSw('camfx', '出镜运镜', '口播画面缩放运镜（camera：硬切放大 / 缓推 / 缓拉），点选导演稿句子也可添加')}<div class="tl-lane">${CAMFXITEMS.map((x) => `<div class="tl-block tl-camfx ${selOf('camfx', (s) => s.id === x.id)}" style="left:${TL.pct(x.a.start).toFixed(2)}%;width:${Math.max(4, TL.pct(x.a.span_end) - TL.pct(x.a.start)).toFixed(2)}%" data-camfx="${esc(x.id)}" data-t0="${x.a.start}" title="${esc(x.id)} 出镜运镜：${esc(x.label)}（可拖到相邻句）"><b>${esc(x.label)}｜${esc(x.id)}</b></div>`).join('') || '<div class="tl-empty">暂无出镜运镜（点击上方导演稿句子即可给口播添加放大/推拉）</div>'}</div></div>` : '';
  const KWROW = D.script ? `<div class="tl-row tl-layer-row ${tlLayerOn('kw') ? '' : 'tl-layer-off'}">${tlLabSw('kw', '关键词', '口播划重点（marks）与自动重点词（keywords），点击可配置花字与动画')}<div class="tl-lane">${KWITEMS.map((x) => { const span = Math.max(0.2, x.a.span_end - x.a.start); const seg = span / Math.max(1, x.count); const t0 = x.a.start + seg * x.idx; const wPct = TL.pct(t0 + seg) - TL.pct(t0); const fxDesc = x.hasFx ? [x.val.huazi && '花字:' + x.val.huazi, x.val.anim_in && '入场:' + x.val.anim_in, x.val.anim_loop && '循环:' + x.val.anim_loop, x.val.anim_out && '出场:' + x.val.anim_out].filter(Boolean).join(' · ') : '未配动画（点击下方设置花字/动画）'; return `<div class="tl-block tl-kw ${x.hasFx ? '' : 'tl-kw-plain'} ${selOf('kw', (s) => s.id === x.id && s.word === x.word)}" style="left:${TL.pct(t0).toFixed(5)}%;width:${wPct.toFixed(5)}%" data-kw-id="${esc(x.id)}" data-kw-word="${esc(x.word)}" data-t0="${t0}" title="${esc(x.id)} 关键词「${esc(x.word)}」${x.isMark ? '（你划的重点）' : '（自动重点词）'} · ${esc(fxDesc)}"><b>${x.hasFx ? '✦ ' : ''}${esc(x.word)}｜${esc(x.id)}</b></div>`; }).join('') || '<div class="tl-empty">口播稿与导演稿暂无重点词</div>'}</div></div>` : '';
  const SFXROW = D.script ? `<div class="tl-row tl-layer-row ${tlLayerOn('sfx') ? '' : 'tl-layer-off'}">${tlLabSw('sfx', '音效', '导演稿中的音效（sfx）')}<div class="tl-lane">${SFXITEMS.map((x) => `<div class="tl-block tl-sfx ${selOf('sfx', (s) => s.id === x.id && s.name === x.name)}" style="left:${TL.pct(x.a.start + x.idx * 0.4).toFixed(2)}%;width:${Math.max(3.5, Math.min(8, TL.pct(x.a.span_end) - TL.pct(x.a.start))).toFixed(2)}%" data-sfx-id="${esc(x.id)}" data-sfx-name="${esc(x.name)}" data-t0="${x.a.start}" title="${esc(x.id)} 音效：${esc(x.name)}"><b>${esc(x.name)}｜${esc(x.id)}</b></div>`).join('') || '<div class="tl-empty">导演稿暂无音效</div>'}</div></div>` : '';
  const BI = (D.bilingual && typeof D.bilingual === 'object') ? D.bilingual : { enabled: false, lang: 'English', items: [], stale_count: 0 };
  const BI_ON = !!BI.enabled;
  const BI_ITEMS = Array.isArray(BI.items) ? BI.items : [];
  const BI_LANGS = ['English', '日本語', '한국어', '繁體中文', 'Español', 'Français', 'Deutsch'];
  const BI_IS_CUSTOM = !!(BI.lang && !BI_LANGS.includes(BI.lang));
  const CAPROW = (CAPITEMS.length || D.script) ? `<div class="tl-row tl-layer-row ${tlLayerOn('cap') ? '' : 'tl-layer-off'}">${tlLabSw('cap', '字幕', '已生成的字幕（captions.json）')}<div class="tl-lane">${CAPITEMS.map((c, ci) => `<div class="tl-block tl-cap ${selOf('cap', (s) => s.i === ci)}" style="left:${TL.pct(c.start).toFixed(5)}%;width:${Math.max(0, TL.pct(c.end) - TL.pct(c.start)).toFixed(5)}%" data-cap="${ci}" data-t0="${c.start}" title="${tlFmt(c.start)} ${esc(c.text || '')}"><b>${esc(c.text || '')}</b></div>`).join('') || '<div class="tl-empty">还没生成字幕（跑完字幕步骤后显示）</div>'}</div></div>` : '';
  const CAP2ROW = BI_ON ? `<div class="tl-row tl-layer-row ${tlLayerOn('cap2') ? '' : 'tl-layer-off'}">${tlLabSw('cap2', '译文字幕', `双语译文字幕（${BI.lang || 'English'}）`)}<div class="tl-lane">${BI_ITEMS.filter((x) => x && x.text).map((c) => `<div class="tl-block tl-cap2 ${c.stale ? 'is-stale' : ''} ${selOf('cap2', (s) => s.i === c.i)}" style="left:${TL.pct(c.start).toFixed(5)}%;width:${Math.max(0, TL.pct(c.end) - TL.pct(c.start)).toFixed(5)}%" data-cap2="${c.i}" data-t0="${c.start}" title="${tlFmt(c.start)} ${esc(c.text || '')}（原文：${esc(c.src || '')}）"><b>${esc(c.text || '')}</b></div>`).join('') || `<div class="tl-empty">已开启双语字幕（${esc(BI.lang || 'English')}），点上方「✨ AI 翻译字幕」即可生成</div>`}</div></div>` : '';
  const BIBAR = (CAPITEMS.length && (window.__TL_BI_OPEN || BI_ON)) ? `<div class="tl-bi-bar" id="tlBiBar">
    <label class="tl-bi-sw"><input type="checkbox" id="tlBiToggle" ${BI_ON ? 'checked' : ''}><span>双语字幕</span></label>
    <select id="tlBiLang" class="tl-bi-sel" title="选择目标语言">${BI_LANGS.map((lg) => `<option value="${esc(lg)}" ${BI.lang === lg ? 'selected' : ''}>${esc(lg)}</option>`).join('')}<option value="__custom__" ${BI_IS_CUSTOM ? 'selected' : ''}>自定义语言…</option></select>
    <input type="text" id="tlBiLangCustom" class="tl-bi-custom" placeholder="输入语言名（如 泰语）" value="${BI_IS_CUSTOM ? esc(BI.lang) : ''}" ${BI_IS_CUSTOM ? '' : 'hidden'}>
    <button type="button" class="btn sm primary" id="tlBiTranslate" ${running ? 'disabled' : ''}>✨ ${BI.translated_count ? '重新全量翻译' : 'AI 翻译字幕'}</button>
    ${(BI.cached_langs||[]).includes(BI.lang) && BI.stale_count > 0 ? `<button type="button" class="btn sm" id="tlBiSync" ${running ? 'disabled' : ''} title="只翻译新增或已改动的主字幕，保留原文相同的手动译文">↻ 同步更新（${BI.stale_count} 条）</button>` : ''}
    ${BI_ON ? `<button type="button" class="btn sm" id="tlBiStyleBtn" title="前往剪辑设置调整译文字体、字号、颜色与双行间距">🎨 样式</button>` : ''}
    <span class="tl-bi-meta">${BI.translated_count ? `已译 ${BI.translated_count}/${BI.total_main} 条` : '尚未翻译'}${(BI.cached_langs || []).length > 1 ? ` · 已缓存 ${BI.cached_langs.length} 语种` : ''}</span>
  </div>` : '';
  // 逐句行：有导演稿（成片时间 / 估算）画导演稿；没有导演稿但选了主素材，画转写出来的每一句（原片时间）
  const TRACKROWS = TrackEditor.rows(D,TL,running);
  const SCRIPTROW = `<div class="tl-row tl-script tl-layer-row ${tlLayerOn('script') ? '' : 'tl-layer-off'}">${tlLabSw('script', RWM ? '保留区间' : '导演稿', '导演稿逐句内容与画面安排')}<div class="tl-lane">${TL.lines.map((l) => { const a = TL.al[l.id], v = l.visual || {}, lay = v.type === 'layout' && v.layout ? (layoutLabel(v.layout) || v.layout) : '', need = v.need || (lay ? '版式：' + lay : '');
    return `<div class="tl-sline ${a.guess ? 'tl-guess' : ''} ${selOf('line', (s) => s.id === l.id)}" style="left:${TL.pct(a.start).toFixed(2)}%;width:${(TL.pct(a.span_end) - TL.pct(a.start)).toFixed(2)}%" data-line="${esc(l.id)}" data-t="${esc(l.text || '')}" data-need="${esc(need)}" title="${esc(l.id)} ${esc(l.text || '')}"><div class="tl-sh"><b>${esc(l.id)}</b>${lay ? `<span class="k">◇${esc(lay)}</span>` : need ? `<span class="k">◆${esc(need)}</span>` : ''}</div><div class="tl-stxt">${esc(l.text || '')}</div></div>`; }).join('') || `<div class="tl-empty">${TL.est ? '导演稿里没有带口播文字的句子' : '导演稿还没有对齐时间'}</div>`}</div></div>`;
  const SEGROW = `<div class="tl-row tl-script tl-layer-row ${tlLayerOn('script') ? '' : 'tl-layer-off'}">${tlLabSw('script', LAB_SEG, '转写内容')}<div class="tl-lane">${(D.src?.segs || []).length ? D.src.segs.map((g, i) => `<div class="tl-sline tl-seg ${selOf('seg', (s) => s.i === i)}" style="left:${TL.pct(g.start).toFixed(2)}%;width:${Math.max(0.4, TL.pct(g.end) - TL.pct(g.start)).toFixed(2)}%" data-seg="${i}" title="第 ${i + 1} 句 · 原片 ${g.start.toFixed(1)}–${g.end.toFixed(1)}s　${esc(g.text)}"><div class="tl-sh"><b>${i + 1}</b></div><div class="tl-stxt">${esc(g.text || '')}</div></div>`).join('')
    : `<div class="tl-empty">${done('transcribe') ? '转写里没有识别到人声' : RWM ? '还没转写：点下面「✂ AI 生成剪辑方案」会先转写' : `还没转写：跑一次「${esc(TG)}」或「▶ 一键剪辑」，这里出现每一句的位置`}</div>`}</div></div>`;
  const EMPTYROW = `<div class="tl-row tl-script tl-layer-row ${tlLayerOn('script') ? '' : 'tl-layer-off'}">${tlLabSw('script', LAB_SEG, '转写内容')}<div class="tl-lane"><div class="tl-empty">${TTSM ? '配音还没生成' : `选好${LAB_MAIN}并转写后，这里按原片时间显示每一句`}</div></div></div>`;
  // 主素材行。配音 + 素材模式的基准轨是配音：引擎跑过以后 aroll 指向它自己生成的「配音口播.mp4」，不当成用户选的文件显示
  const MAINDUR = TL.base === 'aligned' ? (RWM ? `剪成成片 ${TL.total.toFixed(1)}s${TL.src ? `（原片 ${TL.src.dur.toFixed(1)}s）` : ''}` : `决定全片长度 ${TL.total.toFixed(1)}s · 字幕按它逐字对齐`)
    : TL.base === 'est' ? `预计全片约 ${Math.round(TL.total)}s（按字数估算）` : TL.base === 'src' ? `${TL.total.toFixed(1)}s` : '';
  const MAINBLOCK = TTSM
    ? `<div class="tl-block tl-voice ${selOf('aud', (s) => !s.row)}" data-main="1" data-aud="1" title="配音是基准轨：字幕和所有画面按它对齐"><b>配音（基准轨）</b><small>${p.voice_audio ? '音频文件 · ' + esc(p.voice_audio) : 'AI 按口播稿配'}${MAINDUR ? ' · ' + MAINDUR : ''}</small></div>`
    : p.aroll && gone(p.aroll) ? `<div class="tl-block tl-voice tl-miss ${selOf('main')}" data-main="1" data-aroll="1"><b>${mainName}的文件不见了</b><small>${esc(p.aroll)} 不在素材池里：点这里重新选、把视频拖到这个块上，或把文件放回项目文件夹</small></div>`
    : p.aroll ? `<div class="tl-block tl-voice ${TL.base === 'src' ? 'tl-srcmain' : ''} ${selOf('main')}" data-main="1" data-aroll="1" title="基准轨：字幕和所有画面按它对齐"><b>${MAINWORD}（基准轨）</b><small>${esc(p.aroll)}${MAINDUR ? ' · ' + MAINDUR : ''}</small></div>`
    : `<div class="tl-block tl-drop ${selOf('main')}" data-main="1" data-aroll="1"><b>还没选${mainName}</b><small>把素材池里的视频拖到这个块上，或点这里选</small></div>`;
  const bgCardsList = (LIB && Array.isArray(LIB.bg_cards) && LIB.bg_cards.length) ? LIB.bg_cards : [
    { id: 'aurora-card', name: '流光极简框' }, { id: 'grid-tape', name: '手帐胶带框' }, { id: 'macos-window', name: 'macOS 窗口' }, { id: 'dark-viewfinder', name: '复古取景框' },
    { id: 'cyber-grid', name: '科技脉冲网格' }, { id: 'editorial-paper', name: '杂志画报框' }, { id: 'sunset-glow', name: '日落氛围光' }, { id: 'neon-glass', name: '赛博霓虹玻璃' }
  ];
  const bgc = (p.bg_card && typeof p.bg_card === 'object') ? p.bg_card : {};
  const bgcOn = !!bgc.enabled;
  const bgcTpl = bgc.template || 'aurora-card';
  const bgcHit = bgCardsList.find((x) => x.id === bgcTpl);
  const bgcModeTxt = bgc.broll_mode === 'frame' ? '素材全部装框' : bgc.broll_mode === 'full' ? '素材全部全屏' : '素材智能按比例';
  const BGCARDBLOCK = `<div class="tl-block tl-bgcard ${bgcOn ? 'on' : 'off'} ${selOf('bgcard')}" data-bgcard="1" title="全片动态背景卡（0%–100% 铺底 + 模拟视频框）"><b>${bgcOn ? '动态背景卡 · ' + esc(bgcHit ? bgcHit.name : bgcTpl) : '动态背景卡（未开启）'}</b><small>${bgcOn ? `框比例 ${esc(bgc.frame_ratio === 'auto' || !bgc.frame_ratio ? '自动' : bgc.frame_ratio)} · ${bgcModeTxt}` : `点击开启并挑选背景卡（内置 + 自定义共 ${bgCardsList.length} 款）`}</small></div>`;
  // 原片时间：粗剪的区间叠在主素材块的下沿——黄色斜纹 = 加速播放的操作段，灰色斜纹 = 剪掉的
  const TLOV = TL.base !== 'src' ? '' : (() => {
    const ov = [], S = TL.src;
    (S.cuts || []).forEach((c, ci) => { if (c.v) ov.push({ k: 'fast', i: ci, s: c.s, e: c.e, t: c.v + '×' }); });
    (S.removed || []).forEach((r, i) => ov.push({ k: 'cut', i, s: r.s, e: r.e, t: '剪掉' }));
    return ov.map((x) => { const w = TL.pct(x.e) - TL.pct(x.s); return `<div class="tl-ov tl-${x.k} ${w < 2.2 ? 'tl-thin' : ''} ${selOf('ov', (s) => s.k === x.k && s.i === x.i)}" style="left:${TL.pct(x.s).toFixed(2)}%;width:${Math.max(0.6, w).toFixed(2)}%" data-ov="${x.k}" data-i="${x.i}" title="${x.k === 'fast' ? '加速播放的操作段' : '剪掉的部分'} · 原片 ${x.s.toFixed(1)}–${x.e.toFixed(1)}s"><span>${x.t}</span></div>`; }).join('');
  })();
  const CAMBLOCK = p.camera && !gone(p.camera) ? `<div class="tl-block tl-cam ${selOf('cam')}" data-cam="1"><b>摄像头小窗</b><small>${esc(p.camera)} · 叠在讲解录屏上</small></div>`
    : `<div class="tl-block ${p.camera ? 'tl-voice tl-miss' : 'tl-drop'} ${selOf('cam')}" data-cam="1"><b>${p.camera ? '摄像头文件不见了' : '摄像头小窗（可选）'}</b><small>${p.camera ? `${esc(p.camera)} 不在素材池里：点这里重新选、把视频拖到这个块上` : '有的话把视频拖到这个块上，或点这里选：做成小窗叠在录屏上'}</small></div>`;
  // 音频行：配音 + 素材模式的配音块可以换成自己的配音音频；其余模式的声音来自主素材，只是说明
  const bgmEffVol = p.bgm_volume_custom ? (p.bgm_volume || 0.22) : ((PK.bgm || {}).volume || p.bgm_volume || 0.22);
  const AUDBLOCK = `<div class="tl-audrow"><div class="tl-block tl-aud ${TTSM ? selOf('aud', (s) => s.row) : ''}" data-aud="1"${TTSM ? ' data-voice="1" title="拖音频文件到这里 = 用自己的配音"' : ''}><b>${p.voice_audio ? '配音 · ' + esc(p.voice_audio) : TTSM ? 'AI 配音' : SCM ? '录屏原声' : RWM ? '原片原声' : '口播原声'}</b><small>${TTSM ? (p.voice_audio ? '使用指定音频' : '按口播稿配音') : SCM ? '来自讲解录屏' : RWM ? '来自原片' : '来自口播视频'}${TL.base === 'none' ? '' : TL.est ? ' · ≈' + Math.round(TL.total) + 's' : ' · ' + TL.total.toFixed(1) + 's'}</small></div>${p.bgm ? `<div class="tl-block tl-aud tl-bgm"><b>BGM · ${esc(p.bgm)}</b><small>全程 ${Math.round(bgmEffVol * 100)}%</small></div>` : ''}</div>`;
  const tlSrcTools = () => {   // 原片时间轴（没有导演稿）时工具条上的统计：没有逐句素材可配，就不放素材那些按钮
    const s = TL.src || {}, fast = (s.cuts || []).filter((c) => c.v).length, cut = (s.removed || []).length;
    return '<span class="tl-count">原片 ' + TL.total.toFixed(0) + ' 秒' + ((s.segs || []).length ? ' · 转写 ' + s.segs.length + ' 句' : ' · 还没转写') + (fast ? ' · ' + fast + ' 段加速' : '') + (cut ? ' · 剪掉 ' + cut + ' 处' : '') + '</span>';
  };
  // 成片重剪出了方案：AI 重剪卡里的「原片取舍」条——原片时间里保留的区间（绿，标 L#）和删掉的（灰斜纹）
  const RWKEEP = D.plan && D.plan.ranges ? D.plan.ranges.map((r, i) => ({ r, id: ((D.script || {}).lines || [])[i]?.id || '' })) : [];
  const RWD = TL.src ? TL.src.dur : Math.max(0.1, ...RWKEEP.map((x) => x.r.end));   // 原片总长
  const RWSTEP = RWD > 600 ? 60 : RWD > 180 ? 30 : 10;   // 刻度：每 10 秒一条细线（长片 30 / 60 秒）
  const RWSTRIP = RWKEEP.length ? `<div class="rw-grid" style="background-size:${(RWSTEP / RWD * 100).toFixed(3)}% 100%"></div>` + RWKEEP.map(({ r, id }) =>
    `<button type="button" class="rw-keep ${state.selBlock?.kind === 'line' && state.selBlock?.id === id ? 'sel' : ''}" data-rw="${esc(id)}" style="left:${(r.start / RWD * 100).toFixed(2)}%;width:${Math.max(0.8, (r.end - r.start) / RWD * 100).toFixed(2)}%" title="${esc(id)} · ${esc(TL_ROLE[r.role] || r.role || '')} · 原片 ${r.start.toFixed(1)}–${r.end.toFixed(1)}s　${esc(r.why || '')}"><b>${esc(id)}</b><i>${esc(TL_ROLE[r.role] || r.role || '')}</i></button>`).join('') : '';
  if (window.tlTipHide) window.tlTipHide();   // 时间线悬停浮层挂在 body 上：整页重渲染前先收掉——离开项目页以后没有谁来关它
  const poolCard = ({ f, aud }) => `
        <div class="file ${f === p.aroll ? 'role-aroll' : ''} ${aud === 1 ? 'is-aud' : aud === 2 ? 'is-img' : ''}" draggable="true" role="button" tabindex="0" data-df="${esc(f)}" data-daud="${aud}" title="${esc(f)} · 点击预览，拖到轨道指派">
          ${aud === 1 ? '<div class="audmark">♪</div>' : aud === 2 ? `<img src="/files/projects/${encodeURIComponent(pid)}/raw/${encodeURIComponent(f)}" loading="lazy" draggable="false" alt="${esc(f)}">` : `<video src="/files/projects/${encodeURIComponent(pid)}/raw/${encodeURIComponent(f)}#t=1" ${/\.mov$/i.test(f)?'poster="/api/projects/'+encodeURIComponent(pid)+'/source-poster?name='+encodeURIComponent(f)+'"':''} preload="metadata" muted></video>`}
          <div class="nm">${f === p.aroll && !TTSM ? `<span class="role">${mainName}</span>` : ''}${f === p.voice_audio ? '<span class="role">配音</span>' : ''}${f === p.camera ? '<span class="role cam">摄像头</span>' : ''}${aud === 2 ? `<span class="role img">${/^(aiimg_|ai_image_)/.test(f) ? 'AI 配图' : '图片'}</span>` : ''}${scrUses(f).map((k) => `<span class="role scr">${esc(k)}</span>`).join('')}${esc(f)}</div>
        </div>`;
  $('#projectDetail').innerHTML = `
  <div class="ph project-bar">
    ${TimelineUI.projectTitle(p.title)}
    <button class="btn sm" id="openDirector" ${D.draft_id ? 'title="一键跳转到导演稿编辑"' : 'disabled title="当前项目没有关联的草稿导演稿"'}>✎ 导演稿</button>
    <span style="flex:1"></span>
    <button class="btn primary" id="newProject">＋ 新建项目</button>
    <button class="btn" id="derive" ${done('preview') || done('timeline') ? '' : 'disabled title="先跑完一次再二创"'}>✨ 二创</button>
    <button class="btn" id="archive">${p.archived ? '↩ 恢复' : '🗂 归档'}</button>
  </div><div class="ph project-meta">
    <select class="chip chip-sel" id="phAspect" title="切换屏幕比例" ${running ? 'disabled' : ''}>
      <option value="9x16" ${portrait ? 'selected' : ''}>竖版 9:16</option>
      <option value="16x9" ${!portrait ? 'selected' : ''}>横版 16:9</option>
    </select>
    <select class="chip chip-sel ${SCM || TTSM ? 'mode-chip' : ''}" id="phMode" title="切换录制方式" ${running ? 'disabled' : ''}>
      <option value="talking" ${!SCM && !RWM && !TTSM ? 'selected' : ''}>口播 + 录屏</option>
      <option value="tts" ${TTSM ? 'selected' : ''}>配音 + 素材</option>
      <option value="screencast" ${SCM ? 'selected' : ''}>录屏即口播</option>
      <option value="rework" ${RWM ? 'selected' : ''}>成片重剪</option>
    </select>
    <label class="chip chip-sel-wrap" title="切换动效主题">
      <span>动效主题</span>
      <select class="chip-sel-in" id="phStyle" ${running ? 'disabled' : ''}>
        <option value="" ${!p.style_custom ? 'selected' : ''}>按包装推荐（${esc(styleLabel(PK.style_pack || p.style))}）</option>
        ${styleOptions(p.style_custom ? p.style : '')}
      </select>
    </label>
    ${D.script ? `<span class="chip" title="${esc(D.script.topic||p.title)}">文案：${esc(D.script.topic||p.title)}（${D.script.lines.length} 句）</span>` : `<span class="chip">${SCM ? '没有文案' : '纯口播'}</span>`}
  </div>
  ${(() => {
    const pBanner = (key, cls, bsig, html) => isBannerDismissed(pid, key, bsig) ? ''
      : `<div class="banner ${cls} has-x" data-bkey="${esc(key)}" data-bsig="${esc(bsig)}">${html}<button type="button" class="banner-x" title="关闭这条通知" aria-label="关闭通知">×</button></div>`;
    const curRun = st.order.map((s) => st.stages[s]).find((x) => x.state === 'running') || {};
    const miss = [...(!p.aroll && !TTSM ? [mainName] : []), ...(D.tracks?.active ? (D.needs||[]).filter(k=>missSlot(p.screens?.[k])) : Object.entries(p.screens || {}).filter(([,v])=>missSlot(v)).map(([k])=>k)).map(k=>'录屏：'+k)];
    const next = RWM ? '「AI 生成剪辑方案」' : '「▶ 一键剪辑」';
    return [
      err ? pBanner('err', 'err', `${err.name}|${err.msg}|${err.ended || ''}`, `「${esc(err.name)}」出错了：${esc(err.msg)}　—— 改好后点这一步右上角的 ↻ 重跑，或再点一键剪辑。`) : '',
      p.note ? pBanner('note', 'warn', p.note, esc(p.note)) : '',
      miss.length && !p.archived ? pBanner('next', 'next', miss.join('|'), `<b>下一步：</b>把缺的素材传到「素材池」，拖到时间线里对应的块上（或点块选），再点${next}<div class="chips">${miss.map((m) => `<span>${esc(m)}</span>`).join('')}</div>`) : '',
      p.archived ? pBanner('archived', 'warn', 'archived', '这个项目已归档。点右上角「恢复」放回进行中的项目。') : '',
      st.queued ? pBanner('run', 'run', 'queued', '排队中：同时跑的项目已满，前面的跑完会自动开始。可以离开这个页面。')
        : running ? pBanner('run', 'run', `run|${curRun.name || ''}|${curRun.started || ''}`, `正在处理：${esc(curRun.name || '')}……可以离开这个页面，处理会在后台继续。`) : '',
      st.draft && done('push') ? pBanner('push', 'ok', `${st.draft}|${st.stages.push?.ended || ''}`, `已推送到剪映草稿箱：「${esc(st.draft)}」。打开剪映就能看到，接着精修吧。`) : '',
    ].join('');
  })()}

  ${TimelineUI.workspace({
    p, pack: PK, paceReport:D.status?.stages?.timeline?.state==='done'?D.status.pace_report:'', previewWarning: D.status?.preview_warning, timeline: TL, count: vids.length + imgs.length + auds.length,
    pool: `<div class="drop ${vids.length + auds.length + imgs.length ? 'has' : ''}" id="drop">${vids.length + auds.length + imgs.length ? `<div class="files">${[...vids.map((f) => ({ f, aud: 0 })), ...imgs.map((f) => ({ f, aud: 2 })), ...auds.map((f) => ({ f, aud: 1 }))].map(poolCard).join('')}</div>` : ''}</div>`,
    captionTools: `${(!TTSM && (p.aroll || pvFirstScr)) ? `<button type="button" class="btn sm tl-tool-btn" id="tlAlignBtn" ${running ? 'disabled' : ''} title="只跑转写、对齐和字幕，快速读取精确时间戳">↻ 对齐时间轴</button>` : ''}${CAPITEMS.length ? `<button type="button" class="btn sm tl-tool-btn" id="tlPolishCap" ${running ? 'disabled' : ''} title="参考导演稿校对字幕，并按口播时间复核断句">✨ AI 精修字幕</button><button type="button" class="btn sm tl-tool-btn ${BI_ON ? 'tl-bi-on' : ''}" id="tlBiBtn" title="开启或配置双语字幕轨与 AI 翻译">🌐 双语字幕${BI_ON ? ' · ' + esc(BI.lang || 'EN') : ''}</button>` : ''}`,
    tools: `${TL.base === 'src' ? tlSrcTools() : ''}${DirectorUI.tools(D)}${TrackEditor.preview(D,running)}`,
    notes: `${BIBAR}
      ${TN.map((t) => `<div class="tl-note">${t}</div>`).join('')}`,
    rows: `${TL.base === 'src' ? SEGROW : TL.base === 'none' ? EMPTYROW : SCRIPTROW}
      ${PFXROW}
      ${CAMFXROW}
      ${KWROW}
      ${SCM ? `<div class="tl-row tl-layer-row ${tlLayerOn('cam') ? '' : 'tl-layer-off'}">${tlLabSw('cam', '摄像头', '摄像头小窗')}<div class="tl-lane">${CAMBLOCK}</div></div>` : ''}
      ${TRACKROWS}
      ${CAPROW}
      ${CAP2ROW}
      ${SFXROW}
      <div class="tl-row tl-mainrow tl-layer-row ${tlLayerOn('main') ? '' : 'tl-layer-off'} ${TL.base === 'src' ? 'tl-src' : ''}">${tlLabSw('main', LAB_MAIN, '基准轨：字幕和画面按它对齐')}<div class="tl-lane">${MAINBLOCK}${TLOV}</div></div>
      <div class="tl-row tl-layer-row ${tlLayerOn('bgcard') ? '' : 'tl-layer-off'}">${tlLabSw('bgcard', '背景卡', '全片动态背景卡：0%–100% 铺底 + 模拟视频框')}<div class="tl-lane">${BGCARDBLOCK}</div></div>
      <div class="tl-row tl-layer-row ${tlLayerOn('aud') ? '' : 'tl-layer-off'}">${tlLabSw('aud', '音频', '原声 / 配音与背景音乐')}<div class="tl-lane">${AUDBLOCK}</div></div>${MusicUI.row(p.bgm && TL.total)}`,
    inspector: state.selBlock && window.tlInspHTML ? window.tlInspHTML(pid, p, D, TL, window.BRSX || null, running) : `<div class="tl-insp-empty">点选时间线上的片段，查看或调整内容。${TRACKROWS ? '<br>点击轨道空白处可新增片段。' : ''}</div>`
  })}
  ${RWM ? `<div class="card"><h3><span class="n">✂</span>AI 重剪这条成片</h3>
    ${D.plan ? `<div class="banner ok big">方案已出：保留 ${D.plan.kept} 秒 / 删掉 ${D.plan.dropped} 秒（${(D.plan.ranges || []).length} 段）。${esc(D.plan.summary || '')}
      ${D.artifacts && D.artifacts.listen ? `<div class="rw-listen"><span class="k">先听听保留段（${D.plan.kept} 秒，原声拼的）：确认没把精彩画面连同话一起剪掉，再往下跑。</span><audio controls preload="none" src="${D.artifacts.listen}" style="width:100%;height:34px;margin-top:6px"></audio></div>` : ''}</div>` : `<div class="banner info big">上传原片后点下面的按钮：本机转写 → AI 挑出值得保留的区间 → 按方案剪出紧凑新片，字幕照常加。</div>`}
    ${RWSTRIP ? `<div class="rw-scale"><span>原片取舍</span><div class="rw-strip">${RWSTRIP}</div><span>${RWD.toFixed(0)}s</span></div>` : ''}   <!-- 12-21 原片取舍条：出了方案才有 -->
    <label class="f">重剪要求（可选）<textarea id="rwNote" rows="2" placeholder="例如：只保留讲方法和演示的部分，砍掉开头寒暄；目标 60 秒内">${esc(p.rework_note || '')}</textarea></label>
    <div class="row"><button class="btn primary" id="rwGo" ${running || !p.aroll ? 'disabled' : ''}>${D.plan ? '↻ AI 重新剪' : '✂ AI 生成剪辑方案'}</button>
      <span class="k">可以离开这个页面，处理在后台继续。背景音乐太重的片子转写会不准，方案也会跟着不准。</span></div>
    ${D.plan ? `<details><summary>剪辑方案明细（每段为什么保留）</summary><table class="t"><tr><th>原片时间</th><th>作用</th><th>理由</th></tr>${(D.plan.ranges || []).map((r) => `<tr><td>${r.start.toFixed(1)}–${r.end.toFixed(1)}s</td><td>${esc(TL_ROLE[r.role] || r.role)}</td><td>${esc(r.why || '')}</td></tr>`).join('')}</table></details>` : ''}
  </div>` : ''}
  <div class="card flow">
    <div class="flowhead">
      <h3><span class="n">3</span>剪辑流程</h3>
      <div class="flowsum">${flowSummary(st)}</div>
      <span style="flex:1"></span>
      ${!p.aroll && !TTSM ? `<span style="color:var(--err);font-weight:700">先在时间线里选${mainName}${SCM ? '' : '视频'}</span>` : ''}
      <button class="btn big primary" id="runAll" ${running || (!p.aroll && !TTSM) ? 'disabled' : ''}>▶ 一键剪辑</button>
      <button class="btn big" id="push" ${running || !done('preview') ? 'disabled' : ''}>${pushSt === 'running' ? '推送中…' : done('push') ? '✓ 已推送 · 重新推送到剪映' : pushSt === 'error' ? '推送失败 · 点击重试' : '推送到剪映草稿箱'}</button>
      
    </div>
    ${(() => {   // 12-10 剪辑进度 · 方案 B：标尺 + 轨道片段 + 红色播放头
      const n = st.order.length, ri = st.order.findIndex((s) => st.stages[s].state === 'running');
      const nd = st.order.filter((s) => ['done', 'skipped'].includes(st.stages[s].state)).length;
      const ph = ri >= 0 ? (ri + 0.6) / n : nd / n;
      return `<div class="cliptl">
        <div class="clipruler">${st.order.map((s, i) => `<span style="left:${i / n * 100}%">${String(i + 1).padStart(2, '0')}</span>`).join('')}</div>
        <div class="cliptrack" style="--n:${n}">
          ${st.order.map((s, i) => { const x = st.stages[s]; const cls = { done: 'done', running: 'run', error: 'err', skipped: 'skip' }[x.state] || 'todo';
            return `<div class="clp ${cls}" title="${esc(x.msg || '')}"><b>${esc(x.name)}</b><small>${esc(x.state === 'running' ? '进行中…' : x.state === 'error' ? '出错' : x.state === 'todo' ? '未开始' : x.state === 'skipped' ? '跳过' : String(x.msg || '完成').slice(0, 30))}</small></div>`; }).join('')}
          <div class="cliphead" style="left:calc(6px + (100% - 12px) * ${ph.toFixed(4)})"></div>
        </div>
        <div class="clipredo" style="--n:${n}">${st.order.map((s) => { const x = st.stages[s]; return `<div>${x.state !== 'running' && !running && x.state !== 'todo' ? `<button class="redo" data-from="${s}" title="从这一步重跑">↻ 从这步重跑</button>` : x.state === 'todo' && !running ? `<button class="redo ghost" data-from="${s}" title="从这一步开始跑">从这步开始</button>` : ''}</div>`; }).join('')}</div>
      </div>`; })()}
    <details ${running || err ? 'open' : ''}><summary>处理记录与用量</summary>
      <div class="od-log-actions"><button type="button" class="btn sm" data-od="usage">模型用量</button></div>
      <div class="log" id="log">${esc((st.log || []).join('\n'))}</div></details>
  </div>

  <div class="ps-row">   <!-- 12-21 起四种模式都是：第一模块（素材池 + 包装 + 时间线）→ 剪辑设置 → 剪辑流程 → 预览 -->
  <div class="card ps-card">
    <div class="ps-card-head">
      <h3><span class="n">4</span>剪辑设置${LIB?.private_preferences?'<button type="button" class="btn sm" data-od="preferences">剪辑偏好</button>':''}</h3>
      <span class="ps-rerun-tip"><i class="ps-rerun-dot"></i>改完设置，从「渲染版式」重跑即可${SCM ? '；改「不说话的操作段」要从「粗剪」重跑' : ''}${TTSM ? '；换音色或语速后点「生成预览」，将重新配音并对齐' : ''}</span>
    </div>
    ${pkgSettingsHTML(p, PK, { other: `
          ${TTSM ? ProjectVoice.controls(p,TTS_CFG,VOICES,running) : ''}
          <label class="f" ${TTSM ? 'hidden' : ''}>${SCM ? '摄像头美颜' : '美颜'}<select data-k="look"><option value="">不加</option>${looks.map((k) => `<option ${k === p.look ? 'selected' : ''}>${esc(k)}</option>`).join('')}</select></label>
          <label class="f">背景音乐<div class="bgmrow"><select data-k="bgm"><option value="">不加</option>${music.map((a) => `<option ${a.name === p.bgm ? 'selected' : ''} data-src="${esc(a.src_url || '/music/'+encodeURIComponent(a.cache_file))}">${esc(a.name)}</option>`).join('')}</select><button type="button" class="bgmplay ${window.BGM && !BGM.paused ? 'on' : ''}" id="bgmPlay" title="试听选中的背景音乐">${window.BGM && !BGM.paused ? '❚❚ 停止' : '▶ 试听'}</button><button type="button" class="bgmplay" id="odPickMusic">自动选曲</button></div></label>
          <label class="f">背景音乐音量<select data-k="bgm_volume"><option value="" ${!p.bgm_volume_custom ? 'selected' : ''}>按包装推荐（${Math.round((((PK.bgm || {}).volume || 0.22)) * 100)}%）</option>${[0.1, 0.15, 0.22, 0.3, 0.4].map((x) => `<option value="${x}" ${p.bgm_volume_custom && Number(p.bgm_volume) === x ? 'selected' : ''}>${Math.round(x * 100)}%</option>`).join('')}</select></label>
          ${SCM ? `<label class="f">不说话的操作段<select data-k="gap_keep"><option value="1.5" ${p.gap_keep == 1.5 ? 'selected' : ''}>超过 1.5 秒就加速</option><option value="3" ${p.gap_keep == 3 ? 'selected' : ''}>超过 3 秒才加速</option><option value="9999" ${p.gap_keep >= 9999 ? 'selected' : ''}>不加速，全部保留</option></select></label>`
            : TTSM ? '' : `<label class="f">口播动效底色<select data-k="motion_transparent"><option value="1" ${p.motion_transparent !== false ? 'selected' : ''}>透明叠加口播（默认）</option><option value="0" ${p.motion_transparent === false ? 'selected' : ''}>实底（口播缩小屏）</option></select></label>`}
` })}
      </div>
    </div>

  ${MotionVersions.html(D.motion_versions,running)}
  ${D.fast?.length ? `<div class="card">
    ${D.fast && D.fast.length ? `<details><summary>加速播放的操作段（${D.fast.length} 段，没有剪掉）</summary><table class="t"><tr><th>原片时间</th><th>原长</th><th>倍速</th></tr>${D.fast.map((c) => `<tr><td>${c.src_start.toFixed(1)}–${c.src_end.toFixed(1)}s</td><td>${(c.src_end - c.src_start).toFixed(1)} 秒</td><td>${c.speed}×</td></tr>`).join('')}</table></details>` : ''}
  </div>` : ''}`;
  $('#projectDetail').scrollTop = scroll;
  const lg = $('#log'); if (lg) lg.scrollTop = lg.scrollHeight;

  // 事件
  $$('.banner-x', $('#projectDetail')).forEach((btn) => btn.onclick = () => {
    const el = btn.closest('.banner');
    if (el && el.dataset.bkey) dismissBanner(pid, el.dataset.bkey, el.dataset.bsig || '');
    el?.remove();
  });
  // 12-11 背景音乐试听：点「试听」播放当前选中的那首；试听时换一首，会直接切过去播放
  MusicUI.bind($('#projectDetail'),pid,TL.total,false);
  { const sel = $('select[data-k="bgm"]'), btn = $('#bgmPlay');
    if (sel && btn) {
      window.BGM ||= new Audio(); BGM.volume = 0.7;
      const src = () => (sel.selectedOptions[0] || {}).dataset?.src || '';
      const paint = (on) => { const b = $('#bgmPlay'); if (b) { b.classList.toggle('on', on); b.textContent = on ? '❚❚ 停止' : '▶ 试听'; } };
      BGM.onended = BGM.onpause = () => paint(false); BGM.onplay = () => paint(true);
      btn.disabled = !src();
      btn.onclick = () => { if (!BGM.paused) return BGM.pause(); const s0 = src(); if (!s0) return; if (!BGM.src.endsWith(s0)) BGM.src = s0; BGM.play().catch((e) => toast('播放失败：' + e.message, true)); };
      sel.addEventListener('change', () => { btn.disabled = !src(); if (!BGM.paused) { const s0 = src(); if (s0) { BGM.src = s0; BGM.play(); } else BGM.pause(); } });
    } }
  TrackEditor.bind(pid,D,TL,running);
  if (window.tlBindMultiSelect) window.tlBindMultiSelect();
  $$('select[data-k]').forEach((s) => s.onchange = async () => {
    const k = s.dataset.k;
    if(TTSM && ['voice','voice_audio','voice_speed'].includes(k)){
      const provider=_M.tts_providers?.find(item=>item.id===TTSP)?.name||TTSP;
      return ProjectVoice.change(pid,p,s,provider);
    }
    let payload;
    if (k === 'motion_transparent') payload = { motion_transparent: s.value === '1' };
    else if (k === 'bgm_volume') payload = s.value === '' ? { bgm_volume: 0.22, bgm_volume_custom: false } : { bgm_volume: Number(s.value), bgm_volume_custom: true };
    else {
      let v = s.value;
      if (k === 'gap_keep') v = Number(v);
      payload = { [k]: v };
    }
    await api(`/api/projects/${encodeURIComponent(pid)}/update`, payload); LAST = ''; renderProject();
  });
  $$('input[data-k]').forEach((inp) => inp.onchange = async () => {
    const k = inp.dataset.k, v = Number(inp.value) || 0;
    await api(`/api/projects/${encodeURIComponent(pid)}/update`, { [k]: v });
    if (k === 'camera_offset') toast('摄像头时间偏移已保存，重跑「生成时间线」后生效');
    LAST = ''; renderProject();
  });
  DirectorUI.bind(pid);
  pkgSettingsBind(pid, p, PK, () => { LAST = ''; renderProject(); });   // 12-11 包装 + 单项微调
  $('#phAspect') && ($('#phAspect').onchange = async (e) => {
    const v = e.target.value;
    await api(`/api/projects/${encodeURIComponent(pid)}/update`, { aspect: v });
    toast(`已切换为${v === '9x16' ? '竖版 9:16' : '横版 16:9'}，重跑「渲染版式」后生效`);
    LAST = ''; renderProject();
  });
  $('#phMode') && ($('#phMode').onchange = async (e) => {
    const v = e.target.value;
    const patch = { mode: v };
    if (v === 'tts') Object.assign(patch, { look: '', pip_on_broll: false, aroll_fx_off: true, before_tts_aroll:p.aroll || '', aroll:'' });
    else if (v === 'rework') Object.assign(patch, { look: '', pip_on_broll: false });
    else patch.aroll_fx_off = false;
    if (p.mode === 'tts' && v !== 'tts') patch.aroll = p.before_tts_aroll || '';
    await api(`/api/projects/${encodeURIComponent(pid)}/update`, patch);
    const msg = v === 'tts' ? '已切换为「配音 + 素材」，可在下方选音色或直接点一键剪辑'
      : v === 'screencast' ? '已切换为「录屏即口播」'
      : v === 'rework' ? '已切换为「成片重剪」'
      : '已切换为「口播 + 录屏」';
    toast(msg);
    LAST = ''; renderProject();
  });
  $('#phStyle') && ($('#phStyle').onchange = async (e) => {
    const v = e.target.value;
    await api(`/api/projects/${encodeURIComponent(pid)}/update`, v ? { style: v, style_custom: true } : { style_custom: false });
    toast('已切换风格，重跑「渲染版式」后生效');
    LAST = ''; renderProject();
  });
  // 12-18 录屏位一位多条：screensDump 把项目里的值（字符串 / 对象 / 数组）统一成列表，改完写回
  // （一条时仍写单值对象 {file,start,why}，多条写数组；未选择的空行只存在 TEMP_SLOTS 内存里，选了文件才写进项目）
  window.TEMP_SLOTS = window.TEMP_SLOTS || {};
  const screensDump = (k) => { const v = p.screens?.[k]; return (Array.isArray(v) ? v : typeof v === 'object' && v ? [v] : v ? [{ file: v, start: 0 }] : []).map((x) => ({ file: x.file || '', start: Number(x.start) || 0, why: x.why || '' })); };
  const writeScreens = async (k, list) => {
    const clean = list.filter((x) => x.file);
    const v = !clean.length ? '' : clean.length === 1 ? { file: clean[0].file, start: clean[0].start || 0, why: clean[0].why || '' } : clean;
    await api(`/api/projects/${encodeURIComponent(pid)}/update`, { screens: { ...(p.screens || {}), [k]: v } }); LAST = ''; renderProject();
  };
  $('#rwGo') && ($('#rwGo').onclick = async () => {
    await api(`/api/projects/${encodeURIComponent(pid)}/rework`, { note: $('#rwNote') ? $('#rwNote').value.trim() : '' });
    toast('AI 开始重剪：转写 → 定保留区间 → 出预览。可以离开这个页面'); LAST = ''; renderProject();
  });
  $('#runAll') && ($('#runAll').onclick = async () => { const r = await api(`/api/projects/${encodeURIComponent(pid)}/run`, {}); if (!r.ok) toast(r.msg, true); LAST = ''; renderProject(); });
  $('#push') && ($('#push').onclick = async (e) => {
    const btn = e.currentTarget; btn.disabled = true; btn.textContent = '推送中…';
    window.__PUSH_WATCH = { pid, ts: Date.now() };
    try {
      await api(`/api/projects/${encodeURIComponent(pid)}/push`, {});
      toast('开始推送到剪映草稿箱……'); LAST = ''; renderProject();
    } catch (ex) {
      window.__PUSH_WATCH = null;
      toast('推送启动失败：' + ex.message, true);
      btn.disabled = false; btn.textContent = '推送到剪映草稿箱';
    }
  });
  $$('.redo').forEach((b) => b.onclick = async () => {
    const from = st.order.indexOf(b.dataset.from); const stages = st.order.slice(from).filter((s) => s !== 'push');
    await api(`/api/projects/${encodeURIComponent(pid)}/run`, { stages: stages.length ? stages : ['push'] }); LAST = ''; renderProject();
  });
  $('#archive').onclick = event => archiveProject(pid, p.archived, event.currentTarget);
  $('#derive').onclick = () => deriveDialog(p);
  $('#openFootage').onclick=()=>Footage.open(pid,D);
  if ($('#openDirector') && D.draft_id) $('#openDirector').onclick = () => { showTab('drafts'); openWriter(D.draft_id, 'director'); };
  $$('[data-edit-layout]', $('#projectDetail')).forEach((el) => el.onclick = () => openLineLayout(pid, p, D, el.dataset.editLayout, running));
  MotionVersions.bind($('#projectDetail'),D.motion_versions,async choice=>{
    await api('/api/projects/'+encodeURIComponent(pid)+'/motion-choice',choice);
    if(state.pid===pid)await renderProject();
  });
  const drop = $('#drop');
  // 12-20 拖入和「点框选文件」走同一个入口。raw/ 里是素材原件，接口对同名文件是直接覆盖，所以先问一句
  const uploadFiles = async (list) => {
    const dup = list.filter(f => $$('.file',drop).some(card=>card.dataset.df===f.name));
    if (dup.length && !await odConfirm('覆盖同名素材？', `${dup.map(f => `「${f.name}」`).join('、')} 已在项目中。覆盖后无法找回原文件。`, '覆盖文件', {danger:true})) return;
    for (const f of list) {
      const hint = $('#dropHint', drop.closest('.pool-card')); if (hint) hint.textContent = `正在上传 ${f.name}（${(f.size / 1e6).toFixed(0)} MB）……`;
      const r = await fetch(`/api/projects/${encodeURIComponent(pid)}/upload?name=${encodeURIComponent(f.name)}`, { method: 'POST', body: f });
      if (!r.ok) return toast(`「${f.name}」上传失败（${r.status}）`, true);
    }
    toast(`已上传 ${list.length} 个文件`); LAST = ''; renderProject();
  };
  const pick = document.createElement('input'); pick.type = 'file'; pick.multiple = true; pick.hidden = true; drop.appendChild(pick);
  TimelineUI.bindPool(drop.closest('.pool-card'), pid, pick, uploadFiles);
  // 12-20 素材卡可以拖：拖到时间线的块上完成指派（录屏位 / 主素材 / 摄像头 / 配音音频 / 素材句），各块的 drop 在下面各自绑定
  drop.addEventListener('dragstart', e=>{
    const card=e.target.closest('.file');
    if(!card)return;
    e.dataTransfer.setData('text/plain',card.dataset.df);
    e.dataTransfer.setData('application/x-od-assign',card.dataset.daud);
    e.dataTransfer.effectAllowed='copyMove';
  });
  const desk = drop.closest('.script-studio');
  desk.addEventListener('project-asset', e=>{
    const {file:f,type}=e.detail;
    if($$('.file',drop).some(el=>el.dataset.df===f))return;
    if(!$('.files',drop))drop.insertAdjacentHTML('afterbegin','<div class="files"></div>');
    drop.classList.add('has');
    $('.files',drop).insertAdjacentHTML('afterbegin',poolCard({f,aud:type==='image'?2:0}));
    $('.pool-card .cut-count',desk).textContent=$$('.file',drop).length;
    $('#tlRawMode',desk).disabled=false;
    const select=$('#tlInsp .clip-editor #trSource',desk);
    if(select && (type==='video'||$('#clipOnline',desk)))select.add(new Option(f,f));
    drop.scrollTop=0;
  });
  // 12-20 时间线画布绑定（12-21 起四种模式都进来）
  if (TL) {
    window.TLX = TL; window.TLXP = { pid, p, D, running };
    const tip = window.tlTip(); tip.style.display = 'none';
    // 拖动时每次移动 / 每进入一个新元素，都先擦掉上一次画的插入线（捕获阶段，先于小条自己的事件），停着的小条再画新的；松手 / 取消也擦
    if (!window.__tlDragBound) {
      window.__tlDragBound = true;
      const clr = () => window.tlDragClear();
      document.addEventListener('dragenter', clr, true);
      document.addEventListener('dragover', clr, true);
      document.addEventListener('drop', clr, true);
      document.addEventListener('dragend', () => { window.__tlDrag = null; clr(); document.querySelectorAll('.tl-chip.dragging').forEach((x) => x.classList.remove('dragging')); }, true);
    }
    const tipShow = (e, html) => { tip.innerHTML = html; tip.style.display = 'block'; const r2 = e.currentTarget.getBoundingClientRect();
      tip.style.left = Math.max(8, Math.min(window.innerWidth - 350, r2.left)) + 'px'; tip.style.top = (window.scrollY + r2.bottom + 8) + 'px'; };
    const tipHide = () => { tip.style.display = 'none'; };
    $$('.tl-sline[data-line]').forEach((el) => {
      el.addEventListener('mouseenter', (e) => tipShow(e, `<b>${esc(el.dataset.line)}</b>　${esc(el.dataset.t || '')}<br><span style="color:#FFE44D">◆ ${esc(el.dataset.need || '（无特别要求）')}</span>`));
      el.addEventListener('mouseleave', tipHide);
      el.addEventListener('click', () => {
        const id = el.dataset.line;
        if (TL.al[id]) tlSeekTo(TL.al[id].start);
        state.selBlock = { kind: 'line', id }; state.selScroll = 1; LAST = ''; renderProject();
      });
    });
    $$('.tl-block[data-slot]').forEach((el) => {
      el.addEventListener('mouseenter', (e) => { const s = TL.slots.find((x) => x.key === el.dataset.slot); if (!s) return;
        tipShow(e, `<b>${esc(s.key)} · ${s.segs.length} 段</b><br>${s.segs.length ? s.segs.map((x) => esc(x.file)).join(' → ') : '还没配素材'}<br><span style="color:#FFE44D">◆ ${esc(s.need || '（无特别要求）')}</span>`); });
      el.addEventListener('mouseleave', tipHide);
      el.addEventListener('click', () => { state.selBlock = { kind: 'screen', key: el.dataset.slot }; state.selScroll = 1; LAST = ''; renderProject(); });   // selScroll：重绘后详情栏不在屏幕里就滚进屏幕
      el.addEventListener('dragover', (e) => { if ([...e.dataTransfer.types].includes('application/x-od-assign')) { e.preventDefault(); e.dataTransfer.dropEffect = 'copy'; el.classList.add('drag-hi'); } });
      el.addEventListener('dragleave', () => el.classList.remove('drag-hi'));
      el.addEventListener('drop', (e) => {
        el.classList.remove('drag-hi');
        if (![...e.dataTransfer.types].includes('application/x-od-assign')) return;
        e.preventDefault();
        const f = e.dataTransfer.getData('text/plain'), kind = e.dataTransfer.getData('application/x-od-assign');
        if (kind !== '0') return toast('录屏位要拖视频文件（图片请拖到 B-roll「素材」轨）', true);
        const list = screensDump(el.dataset.slot); list.push({ file: f, start: 0, why: '' });
        writeScreens(el.dataset.slot, list); toast(`「${f}」已加进「${el.dataset.slot}」，重跑「生成时间线」后生效`);
      });
      // 位里配了多条：小条拖 ⠿ 换顺序（只在同一个位里）；从素材池拖录屏到小条上 = 插到它前面 / 后面。
      // 拖动期间拿不到 dataTransfer 的内容，所以「现在拖的是哪个位的第几条」记在 window.__tlDrag 里
      el.querySelectorAll('.tl-chip').forEach((chip) => {
        const where = (e) => { const r = chip.getBoundingClientRect(); return Number(chip.dataset.i) + (e.clientX < r.left + r.width / 2 ? 0 : 1); };   // 插到第几条之前
        chip.addEventListener('dragstart', (e) => {
          window.__tlDrag = { slot: el.dataset.slot, i: Number(chip.dataset.i) };
          e.dataTransfer.setData('application/x-od-order', '1'); e.dataTransfer.effectAllowed = 'move'; chip.classList.add('dragging');
        });
        // Chromium 里指针刚进入一个元素时先派发 dragenter，要等指针在它上面再动一下才有 dragover；
        // 「拖过去直接松手」就只有 dragenter，所以两种事件都画插入线（松手后的位置按松手坐标另算，不依赖这条线）
        const over = (e) => {
          const ty = [...e.dataTransfer.types], ord = ty.includes('application/x-od-order');
          if (!ord && !ty.includes('application/x-od-assign')) return;
          if (ord && (window.__tlDrag || {}).slot !== el.dataset.slot) return;   // 不跨位：要挪到别的位，从素材池拖过去
          e.preventDefault(); e.stopPropagation(); e.dataTransfer.dropEffect = ord ? 'move' : 'copy';
          const before = where(e) === Number(chip.dataset.i);
          chip.classList.toggle('ins-before', before); chip.classList.toggle('ins-after', !before);
        };
        chip.addEventListener('dragenter', over);
        chip.addEventListener('dragover', over);
        chip.addEventListener('drop', async (e) => {
          const ty = [...e.dataTransfer.types], ord = ty.includes('application/x-od-order'), src = window.__tlDrag || {};
          if (!ord && !ty.includes('application/x-od-assign')) return;
          if (ord && src.slot !== el.dataset.slot) return;
          e.preventDefault(); e.stopPropagation(); window.tlDragClear();
          const k = el.dataset.slot, list = screensDump(k), to = where(e);
          if (ord) {
            const x = list[src.i];
            if (!x || src.i === to || src.i + 1 === to) return;   // 放回了原处
            list.splice(src.i, 1); list.splice(src.i < to ? to - 1 : to, 0, x);
            await writeScreens(k, list); toast(`「${k}」的播放顺序改好了，重跑「生成时间线」后生效`);
          } else {
            const f = e.dataTransfer.getData('text/plain'), kind = e.dataTransfer.getData('application/x-od-assign');
            if (kind !== '0') return toast('录屏位要拖视频文件（图片请拖到 B-roll「素材」轨）', true);
            list.splice(to, 0, { file: f, start: 0, why: '' });
            await writeScreens(k, list); toast(`「${f}」已插进「${k}」第 ${to + 1} 条，重跑「生成时间线」后生效`);
          }
        });
      });
    });
    // 12-21 主素材 / 摄像头 / 配音 / 原片时间的每一句和区间 / 成片重剪的原片取舍条：点块 = 在下方详情栏里选文件、看说明；素材卡拖到块上 = 直接指派
    const selClick = (el, kind, extra) => el.addEventListener('click', (e) => { if (e.target.closest('select, button, input, a')) return; state.selBlock = { kind, ...(extra || {}) }; state.selScroll = 1; LAST = ''; renderProject(); });   // selScroll：重绘后详情栏不在屏幕里就滚进屏幕
    const dropZone = (el, key, what, wantAud) => {
      el.addEventListener('dragover', (e) => { if ([...e.dataTransfer.types].includes('application/x-od-assign')) { e.preventDefault(); el.classList.add('drag-hi'); } });
      el.addEventListener('dragleave', () => el.classList.remove('drag-hi'));
      el.addEventListener('drop', async (e) => {
        el.classList.remove('drag-hi');
        if (![...e.dataTransfer.types].includes('application/x-od-assign')) return;
        e.preventDefault();
        const f = e.dataTransfer.getData('text/plain'), kind = e.dataTransfer.getData('application/x-od-assign');
        if (kind === '2') return toast('图片素材只能拖到时间线的 B-roll「素材」轨道块上', true);
        const aud = kind === '1';
        if (aud !== wantAud) return toast(wantAud ? '配音要拖音频文件' : `${what}要拖视频文件`, true);
        await api(`/api/projects/${encodeURIComponent(pid)}/update`, { [key]: f }); toast(`${what}已指派为「${f}」`); LAST = ''; renderProject();
      });
    };
    // 配音 + 素材模式：主块（配音 · 基准轨）和音频行里的配音块是同一条轨，row 记下点的是哪一个（只高亮那一个）；两处都能把音频拖进来
    $$('[data-main]').forEach((el) => { selClick(el, TTSM ? 'aud' : 'main', TTSM ? { row: 0 } : undefined); if (el.dataset.aroll) dropZone(el, 'aroll', MAINWORD, false); else if (TTSM) dropZone(el, 'voice_audio', '配音', true); });
    $$('[data-bgcard]').forEach((el) => selClick(el, 'bgcard'));
    $$('[data-cam]').forEach((el) => { selClick(el, 'cam'); dropZone(el, 'camera', '摄像头', false); });
    $$('[data-voice]').forEach((el) => { selClick(el, 'aud', { row: 1 }); dropZone(el, 'voice_audio', '配音', true); });
    $$('.tl-seg[data-seg]').forEach((el) => selClick(el, 'seg', { i: Number(el.dataset.seg) }));
    $$('.tl-ov[data-ov]').forEach((el) => selClick(el, 'ov', { k: el.dataset.ov, i: Number(el.dataset.i) }));
    const studio = $('#projectDetail .script-studio');
    const tlSeekTo = TimelineUI.bindWorkspace(studio, {
      pid, timeline:TL, main:pvMain, final:pvFinal, dirty:st.tracks_dirty,
      saved:studioView, selectClip:state.selScroll && state.selBlock, pick
    });
    const pvVid = $('#tlPreviewVideo');
    const openLargePreview = () => {
      if (pvVid.hidden) return $('#tlPreviewImage').click();
      const pvSrc = pvVid.getAttribute('src');
      if (!pvSrc) return;
      const pvTag = $('#tlPlaying').textContent;
      const t = pvVid.currentTime || 0;
      const wasPlaying = !pvVid.paused;
      pvVid.pause();
      const box = modal(`<div class="tl-pv-modal"><div class="tl-pv-modal-head"><b>${esc(pvTag || '视频预览')}</b><button type="button" class="btn sm ghost" id="tlPvClose">✕ 关闭</button></div><video id="tlPvBig" src="${esc(pvSrc)}" controls controlsList="nofullscreen" playsinline></video></div>`, true);
      const big = $('#tlPvBig', box);
      const syncBack = () => {
        if (big && pvVid && isFinite(big.currentTime)) {
          try { pvVid.currentTime = big.currentTime; } catch (_) {}
        }
      };
      if (big) {
        big.addEventListener('loadedmetadata', () => {
          if (t > 0 && isFinite(big.duration)) big.currentTime = Math.min(t, big.duration);
          if (wasPlaying) big.play().catch(() => {});
        }, { once: true });
        big.addEventListener('webkitbeginfullscreen', (ev) => { ev.preventDefault(); });
      }
      const closeBtn = $('#tlPvClose', box);
      const finish = () => { syncBack(); if (big) big.pause(); closeModal(); };
      if (closeBtn) closeBtn.onclick = finish;
      const bg = box.closest('.modal-bg, .mask, .modal');
      if (bg) bg.addEventListener('click', (ev) => { if (ev.target === bg) finish(); }, { once: true });
    };
    if (pvVid) {
      pvVid.addEventListener('webkitbeginfullscreen', (ev) => { ev.preventDefault(); openLargePreview(); });
      pvVid.addEventListener('dblclick', (ev) => { ev.preventDefault(); openLargePreview(); });
    }
    const pvExp = $('#tlPvExpand');
    if (pvExp) pvExp.onclick = (ev) => { ev.stopPropagation(); openLargePreview(); };
    const alignBtn = $('#tlAlignBtn');
    if (alignBtn) alignBtn.onclick = async () => {
      const stages = ['transcribe', 'captions', 'align'].filter((s) => st.order.includes(s));
      if (!stages.length) return toast('当前模式不支持单独对齐时间轴', true);
      alignBtn.disabled = true; alignBtn.textContent = '对齐中…';
      try {
        const r = await api(`/api/projects/${encodeURIComponent(pid)}/run`, { stages });
        if (!r.ok) toast(r.msg, true);
        else toast('开始读取精确时间轴与字幕……');
        LAST = ''; renderProject();
      } catch (ex) { toast(ex.message, true); alignBtn.disabled = false; alignBtn.textContent = '↻ 对齐时间轴'; }
    };
    const polishBtn = $('#tlPolishCap');
    if (polishBtn) polishBtn.onclick = async () => {
      polishBtn.disabled = true; polishBtn.textContent = '精修中…';
      try {
        const r = await api(`/api/projects/${encodeURIComponent(pid)}/captions-polish`, {});
        toast(r.changed ? `AI 精修完成：修正了 ${r.changed} 条字幕（时间轴未变）` : '检查完毕，没有发现明显错别字');
        LAST = ''; renderProject();
      } catch (ex) { toast(ex.message, true); polishBtn.disabled = false; polishBtn.textContent = '✨ AI 精修字幕'; }
    };
    const biBtn = $('#tlBiBtn');
    if (biBtn) biBtn.onclick = async () => {
      if (!BI_ON && !window.__TL_BI_OPEN) {
        window.__TL_BI_OPEN = true;
        try { await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'config', enabled: true }); } catch (ex) { toast(ex.message, true); }
        LAST = ''; renderProject(); return;
      }
      window.__TL_BI_OPEN = !window.__TL_BI_OPEN;
      LAST = ''; renderProject();
    };
    const biToggle = $('#tlBiToggle');
    if (biToggle) biToggle.onchange = async () => {
      try {
        await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'config', enabled: biToggle.checked });
        if (!biToggle.checked) window.__TL_BI_OPEN = false;
        LAST = ''; renderProject();
      } catch (ex) { toast(ex.message, true); biToggle.checked = !biToggle.checked; }
    };
    const biLangSel = $('#tlBiLang'), biLangCus = $('#tlBiLangCustom');
    if (biLangSel) biLangSel.onchange = async () => {
      if (biLangSel.value === '__custom__') {
        if (biLangCus) { biLangCus.hidden = false; biLangCus.focus(); }
        return;
      }
      if (biLangCus) biLangCus.hidden = true;
      try {
        await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'config', lang: biLangSel.value });
        LAST = ''; renderProject();
      } catch (ex) { toast(ex.message, true); }
    };
    if (biLangCus) biLangCus.onchange = async () => {
      const v = biLangCus.value.trim(); if (!v) return;
      try {
        await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'config', lang: v });
        LAST = ''; renderProject();
      } catch (ex) { toast(ex.message, true); }
    };
    const biTrBtn = $('#tlBiTranslate');
    if (biTrBtn) biTrBtn.onclick = async () => {
      const langVal = (biLangSel && biLangSel.value === '__custom__') ? (biLangCus?.value.trim() || BI.lang || 'English') : (biLangSel?.value || BI.lang || 'English');
      biTrBtn.disabled = true; biTrBtn.textContent = '翻译中…';
      try {
        const r = await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'translate', enabled: true, lang: langVal });
        toast(`双语字幕（${r.lang}）翻译完成：共 ${r.translated_count} 条`);
        LAST = ''; renderProject();
      } catch (ex) { toast(ex.message, true); biTrBtn.disabled = false; biTrBtn.textContent = '✨ AI 翻译字幕'; }
    };
    const biSyncBtn = $('#tlBiSync');
    if (biSyncBtn) biSyncBtn.onclick = async () => {
      biSyncBtn.disabled = true; biSyncBtn.textContent = '同步中…';
      try {
        const r = await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'sync', enabled: true });
        toast(r.translated_now ? `已增量同步 ${r.translated_now} 条译文（保留手动修改）` : '译文已是最新');
        LAST = ''; renderProject();
      } catch (ex) { toast(ex.message, true); biSyncBtn.disabled = false; biSyncBtn.textContent = '↻ 同步更新'; }
    };
    const biStyleBtn = $('#tlBiStyleBtn');
    if (biStyleBtn) biStyleBtn.onclick = () => {
      if (window.psSetCapTab) window.psSetCapTab('bi');
      LAST = ''; renderProject().then(() => {
        const el = document.querySelector('.ps-bi-tabs-wrap') || document.querySelector('.psbody');
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      });
    };
    TimelineUI.bindZoom($('#projectDetail'), TL, zoom => { window.TL_ZOOM = zoom; });
    TimelineUI.bindSwitches($('#projectDetail'), async (track, enabled) => {
      if (track === 'script') {
        sessionStorage.setItem(referenceKey, enabled ? '0' : '1');
        return;
      }
      if (!Array.isArray(D.tracks?.muted_clips)) throw Error('轨道开关需要新版后台，请重启 OneDraft 后刷新页面');
      const result = await api(`/api/projects/${encodeURIComponent(pid)}/tracks`, {
        act:'switch', track, enabled, revision:D.tracks.revision
      });
      if (!result.ok) throw Error('轨道开关未保存，请重新启动工作台服务');
      if (state.pid !== pid) return;
      LAST = '';
      await renderProject();
      toast('轨道设置已保存，重新生成预览后生效');
    });
    const bindFxDrag = (el, kind, id, extra) => {
      el.addEventListener('pointerdown', (e) => {
        if (e.button !== 0 || e.target.closest('button,input,select,a')) return;
        const lane = el.closest('.tl-lane');
        if (!lane || !TL.lines.length || !(TL.total > 0)) return;
        const startX = e.clientX, origLeft = el.style.left;
        const laneRect = lane.getBoundingClientRect();
        const elRect = el.getBoundingClientRect();
        const grabOff = e.clientX - elRect.left;
        let moved = false, targetLine = null;
        const findLine = (clientX) => {
          const pct = Math.max(0, Math.min(1, (clientX - laneRect.left) / Math.max(1, laneRect.width)));
          const t = pct * TL.total;
          let best = null, bestDist = Infinity;
          for (const l of TL.lines) {
            const a = TL.al[l.id]; if (!a) continue;
            if (t >= a.start && t <= a.span_end) return l;
            const mid = (a.start + a.span_end) / 2;
            const d = Math.abs(t - mid);
            if (d < bestDist) { bestDist = d; best = l; }
          }
          return best;
        };
        const tip = document.createElement('div');
        tip.className = 'tl-drag-tip';
        const onMove = (ev) => {
          if (!moved && Math.abs(ev.clientX - startX) < 5) return;
          if (!moved) {
            moved = true;
            el.classList.add('is-dragging');
            document.body.appendChild(tip);
            try { el.setPointerCapture(e.pointerId); } catch {}
          }
          const px = Math.max(0, Math.min(laneRect.width - elRect.width, ev.clientX - laneRect.left - grabOff));
          el.style.left = (px / Math.max(1, laneRect.width) * 100).toFixed(2) + '%';
          targetLine = findLine(ev.clientX);
          if (targetLine) {
            tip.textContent = targetLine.id === id ? `当前位置：${targetLine.id}` : `松开挪到 ${targetLine.id}`;
            tip.style.left = (ev.clientX + 12) + 'px';
            tip.style.top = (ev.clientY - 28) + 'px';
          }
        };
        const onUp = async () => {
          window.removeEventListener('pointermove', onMove);
          window.removeEventListener('pointerup', onUp);
          el.removeEventListener('pointercancel', onUp);
          if (tip.parentNode) tip.remove();
          el.classList.remove('is-dragging');
          if (!moved) return;
          window.__tlSkipClick = Date.now() + 200;
          if (!targetLine || targetLine.id === id) { el.style.left = origLeft; return; }
          try {
            const body = { id, kind, act: 'move', name: extra.name || '', word: extra.word || '', to_id: targetLine.id };
            const r = await api(`/api/projects/${encodeURIComponent(pid)}/line-fx`, body);
            const selKind = kind === 'aroll_fx' ? 'pfx' : kind === 'camera' ? 'camfx' : kind === 'kw_fx' ? 'kw' : 'sfx';
            state.selBlock = { kind: selKind, ...extra, id: targetLine.id };
            toast('已挪动到 ' + targetLine.id + (r.synced ? ' 并同步到导演稿' : ''));
            LAST = ''; renderProject();
          } catch (ex) {
            el.style.left = origLeft;
            toast(ex.message, true);
          }
        };
        window.addEventListener('pointermove', onMove);
        window.addEventListener('pointerup', onUp);
        el.addEventListener('pointercancel', onUp);
      });
    };
    const bindJump = (el, kind, extra) => {
      el.addEventListener('click', (e) => {
        if (window.__tlSkipClick && Date.now() < window.__tlSkipClick) return;
        if (e.target.closest('button,input,select,a')) return;
        const t0 = Number(el.dataset.t0);
        if (!isNaN(t0)) tlSeekTo(t0);
        state.selBlock = { kind, ...extra }; state.selScroll = 1; LAST = ''; renderProject();
      });
    };
    $$('.tl-pfx[data-pfx]').forEach((el) => { bindJump(el, 'pfx', { id: el.dataset.pfx }); bindFxDrag(el, 'aroll_fx', el.dataset.pfx, {}); });
    $$('.tl-camfx[data-camfx]').forEach((el) => { bindJump(el, 'camfx', { id: el.dataset.camfx }); bindFxDrag(el, 'camera', el.dataset.camfx, {}); });
    $$('.tl-sfx[data-sfx-id]').forEach((el) => { bindJump(el, 'sfx', { id: el.dataset.sfxId, name: el.dataset.sfxName }); bindFxDrag(el, 'sfx', el.dataset.sfxId, { name: el.dataset.sfxName }); });
    $$('.tl-kw[data-kw-id]').forEach((el) => { bindJump(el, 'kw', { id: el.dataset.kwId, word: el.dataset.kwWord }); bindFxDrag(el, 'kw_fx', el.dataset.kwId, { word: el.dataset.kwWord }); });
    $$('.tl-cap[data-cap]').forEach((el) => bindJump(el, 'cap', { i: Number(el.dataset.cap) }));
    $$('.tl-cap2[data-cap2]').forEach((el) => bindJump(el, 'cap2', { i: Number(el.dataset.cap2) }));
    $$('.rw-keep[data-rw]').forEach((el) => { if (el.scrollWidth > el.clientWidth) el.classList.add('rw-narrow'); });   // 原片里很短的一段放不下「L# + 作用名」：只显示 L#，作用名在悬停提示里
    $$('.rw-keep[data-rw]').forEach((el) => el.addEventListener('click', async () => {   // 点取舍条上的保留段 = 选中时间线里对应的那句，并把时间线滚到眼前
      state.selBlock = { kind: 'line', id: el.dataset.rw }; state.selScroll = 1; LAST = ''; await renderProject();   // 先等重绘完再滚：重绘要先取一次数据，详情栏变高时浏览器还会自己调滚动位置
      $('#projectDetail .script-studio')?.scrollIntoView({behavior:'smooth', block:'start'});
    }));
    const insp = document.getElementById('tlInsp');
    if (insp && state.selScroll) {
      state.selScroll = 0;
      studio.querySelector('.cut-side').scrollIntoView({block:'nearest', inline:'nearest'});
    }
    if (insp) {
      const readBgcForm = () => {
        const cur = Object.assign({ enabled: false, template: 'aurora-card', frame_ratio: 'auto', fit: 'cover', valign: 'center', broll_mode: 'auto', title: '', brand: '' }, (p.bg_card && typeof p.bg_card === 'object') ? p.bg_card : {});
        $$('[data-bgc-k]', insp).forEach((el) => {
          const k = el.dataset.bgcK;
          cur[k] = el.type === 'checkbox' ? !!el.checked : el.value;
        });
        return cur;
      };
      const saveBgc = async (nextCfg, rerender = false) => {
        await api(`/api/projects/${encodeURIComponent(pid)}/update`, { bg_card: nextCfg });
        p.bg_card = nextCfg;
        if (rerender) {
          const r = await api(`/api/projects/${encodeURIComponent(pid)}/run`, { stages: ['broll', 'timeline', 'preview'] });
          if (r && r.ok === false) toast(r.msg || '当前项目正在运行', true);
        }
        LAST = ''; renderProject();
      };
      insp.addEventListener('change', async (e) => {
        const el = e.target.closest('[data-bgc-k]');
        if (!el || el.tagName === 'INPUT' && el.type === 'text') return;
        try {
          await saveBgc(readBgcForm(), false);
        } catch (ex) { toast(ex.message, true); }
      });
      insp.addEventListener('click', async (e) => {
        const navBtn = e.target.closest('[data-tl-nav]');
        if (navBtn && !navBtn.disabled && typeof tlBlockNavInfo === 'function') {
          const nav = tlBlockNavInfo(state.selBlock, D, TL, window.BRSX || null);
          const target = navBtn.dataset.tlNav === 'prev' ? (nav && nav.prev) : (nav && nav.next);
          if (target) {
            if (target.kind === 'line' && TL.al[target.id]) tlSeekTo(TL.al[target.id].start);
            state.selBlock = target;
            LAST = '';
            renderProject();
          }
          return;
        }
        const bgBtn = e.target.closest('[data-bgc]');
        if (bgBtn) {
          const act = bgBtn.dataset.bgc;
          try {
            const next = readBgcForm();
            if (act === 'pick') {
              next.template = bgBtn.dataset.tpl || 'aurora-card';
              next.enabled = true;
              await saveBgc(next, false);
            } else if (act === 'save') {
              bgBtn.disabled = true;
              await saveBgc(next, false);
              toast('背景卡设置已保存');
            } else if (act === 'rerender') {
              bgBtn.disabled = true;
              bgBtn.textContent = '重渲中…';
              await saveBgc(next, true);
            } else if (act === 'open-lib') {
              state.sub = 'bgcards';
              $$('#libNav button').forEach((x) => x.classList.toggle('on', x.dataset.sub === 'bgcards'));
              showTab('library');
            }
          } catch (ex) { toast(ex.message, true); bgBtn.disabled = false; }
          return;
        }
        const removeWord = e.target.closest('[data-remove-keyword], [data-lfx="delete"][data-kind="kw_fx"]');
        if (removeWord) {
          const {id, word, removeKeyword} = removeWord.dataset;
          const buttons = $$('[data-remove-keyword], [data-lfx="delete"][data-kind="kw_fx"]', insp);
          buttons.forEach(b => b.disabled = true);
          try {
            const r = await api(`/api/projects/${encodeURIComponent(pid)}/tracks`, {
              act:'remove_keyword', id, word:removeKeyword || word, revision:D.tracks.revision
            });
            if (state.pid !== pid) return;
            if (state.selBlock?.kind === 'kw' && state.selBlock.id === id) state.selBlock = {kind:'line', id};
            toast(r.synced ? '已移除重点样式并同步导演稿' : r.linked ? '项目已更新，关联导演稿未匹配，已保留原稿' : '已移除重点样式，字幕保留');
            LAST = '';
            await renderProject();
          } catch (err) { toast(err.message, true); }
          finally { buttons.forEach(b => b.disabled = false); }
          return;
        }
        const lfx = e.target.closest('[data-lfx]');
        if (lfx) {
          const act2 = lfx.dataset.lfx, kind = lfx.dataset.kind, lid = lfx.dataset.id;
          if (['save','apply-all'].includes(act2) && ['kw_fx','cap','cap2'].includes(kind)) {
            const bar = lfx.closest('.tl-kw-bar');
            const fields = $$('select[data-text-effect]',bar);
            if (fields.length!==4) return toast('请重新打开片段',true);
            const track = kind==='kw_fx' ? 'kw' : kind;
            const label = {kw:'关键词',cap:'主字幕',cap2:'译文字幕'}[track];
            const all = act2==='apply-all';
            const buttons = $$('button',bar);
            buttons.forEach(b=>b.disabled=true);
            try {
              const r = await api(`/api/projects/${encodeURIComponent(pid)}/tracks`,{
                act:'text_fx',track,scope:all?'all':'one',revision:D.tracks.revision,
                id:lid,word:lfx.dataset.word,index:track==='kw'?undefined:Number(lfx.dataset.i),
                value:Object.fromEntries(fields.map(s=>[s.dataset.textEffect,s.value]))
              });
              if (state.pid!==pid) return;
              toast(all ? `已应用到${label}轨的 ${r.count} 个片段` : `已保存这条${label}的动画`);
              LAST = '';
              await renderProject();
            } catch (err) { toast(err.message,true); }
            finally { buttons.forEach(b=>b.disabled=false); }
            return;
          }
          if (act2 === 'jump-dir' && D.draft_id) { showTab('drafts'); openWriter(D.draft_id, 'director'); return; }
          if (act2 === 'polish-cap') {
            lfx.disabled = true; lfx.textContent = '精修中…';
            try {
              const r = await api(`/api/projects/${encodeURIComponent(pid)}/captions-polish`, {});
              toast(r.changed ? `AI 精修完成：修正了 ${r.changed} 条字幕` : '检查完毕，没有发现明显错别字');
              LAST = ''; renderProject();
            } catch (ex) { toast(ex.message, true); lfx.disabled = false; lfx.textContent = '✨ AI 精修全部字幕'; }
            return;
          }
          if (act2 === 'bi-save') {
            const ta = $('#inspBiTxt', insp);
            const idx = Number(lfx.dataset.i);
            if (!ta || isNaN(idx)) return;
            lfx.disabled = true; lfx.textContent = '保存中…';
            try {
              await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'edit_one', index: idx, text: ta.value });
              toast('译文已保存（增量同步时将保留这条手动修改）');
              LAST = ''; renderProject();
            } catch (ex) { toast(ex.message, true); lfx.disabled = false; lfx.textContent = '保存译文'; }
            return;
          }
          if (act2 === 'bi-retranslate-one') {
            const idx = Number(lfx.dataset.i);
            if (isNaN(idx)) return;
            lfx.disabled = true; lfx.textContent = '重译中…';
            try {
              await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'retranslate_one', index: idx });
              toast('已重新翻译这条字幕');
              LAST = ''; renderProject();
            } catch (ex) { toast(ex.message, true); lfx.disabled = false; lfx.textContent = '↻ 重译此条'; }
            return;
          }
          if (act2 === 'bi-retranslate-all') {
            lfx.disabled = true; lfx.textContent = '全量翻译中…';
            try {
              const r = await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'translate', enabled: true });
              toast(`已完成全量翻译（${r.lang} · ${r.translated_count} 条）`);
              LAST = ''; renderProject();
            } catch (ex) { toast(ex.message, true); lfx.disabled = false; lfx.textContent = '✨ 重译全部'; }
            return;
          }
          if (act2 === 'bi-style') {
            if (window.psSetCapTab) window.psSetCapTab('bi');
            LAST = ''; renderProject().then(() => {
              const el = document.querySelector('.ps-bi-tabs-wrap') || document.querySelector('.psbody');
              if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
            });
            return;
          }
          if (act2 === 'play-sfx') {
            const inp = $('#lfxVal', insp);
            const nm = (inp ? inp.value.trim() : '') || lfx.dataset.name || '';
            const libAudio = ((LIB || window.LIB || {}).audio || []);
            const a = libAudio.find((x) => x.sub === 'sound_effect' && x.name === nm && x.cache_file);
            if (!a) return toast(`「${nm || '未选音效'}」本机没有缓存试听文件，剪映里可用`, true);
            const url = '/music/' + encodeURIComponent(a.cache_file);
            const au = (window.SFX_AUD ||= new Audio());
            if (!au.paused && au.dataset.sfx === nm) { au.pause(); au.currentTime = 0; lfx.textContent = '▶ 试听'; return; }
            au.pause();
            au.dataset.sfx = nm;
            au.src = url;
            au.onplay = () => { lfx.textContent = '■ 停止'; };
            au.onpause = () => { lfx.textContent = '▶ 试听'; };
            au.onended = () => { lfx.textContent = '▶ 试听'; };
            au.play().catch((err) => { lfx.textContent = '▶ 试听'; toast('试听失败：' + err.message, true); });
            return;
          }
          try {
            const body = { id: lid, kind, act: act2, name: lfx.dataset.name || '', old: lfx.dataset.old || '', word: lfx.dataset.word || '', to_id: lfx.dataset.to || '' };
            if (act2 === 'save') {
              body.act = 'set';
              const inp = $('#lfxVal', insp);
              body.name = inp ? inp.value.trim() : '';
              if (!body.name) return toast('请先选择或输入名称', true);
            }
            const r = await api(`/api/projects/${encodeURIComponent(pid)}/line-fx`, body);
            if (act2 === 'delete') state.selBlock = null;
            else if (act2 === 'move' && body.to_id) state.selBlock = { ...state.selBlock, id: body.to_id };
            else if (body.act === 'set' && kind === 'sfx') state.selBlock = { ...state.selBlock, name: body.name };
            toast(act2 === 'delete' ? '已删除' + (r.synced ? '并同步到导演稿' : '') : act2 === 'move' ? '已挪动到 ' + body.to_id + (r.synced ? ' 并同步到导演稿' : '') : '已更新' + (r.synced ? '并同步到导演稿' : ''));
            LAST = ''; renderProject();
          } catch (ex) { toast(ex.message, true); }
          return;
        }
        const sb = e.target.closest('[data-ins]');
        if (sb) {
          const k = sb.dataset.k, act2 = sb.dataset.ins, i = Number(sb.dataset.i);
          if (act2 === 'plan') { try { await api(`/api/projects/${encodeURIComponent(pid)}/screen-plan`, { keys: [k] }); toast('AI 正在转写录屏、找这一位的起点……'); LAST = ''; renderProject(); } catch (ex) { toast(ex.message, true); } return; }
          if (act2 === 'fill') { try { await api(`/api/projects/${encodeURIComponent(pid)}/motion-fill`, { keys: [k] }); toast('AI 正在给这一位配动效画面……'); LAST = ''; renderProject(); } catch (ex) { toast(ex.message, true); } return; }
          const list = screensDump(k);
          if (act2 === 'up' && i > 0) { [list[i - 1], list[i]] = [list[i], list[i - 1]]; await writeScreens(k, list); }
          else if (act2 === 'down' && i < list.length - 1) { [list[i + 1], list[i]] = [list[i], list[i + 1]]; await writeScreens(k, list); }
          else if (act2 === 'del') {
            if (i < list.length) { list.splice(i, 1); await writeScreens(k, list); }
            else { (window.TEMP_SLOTS[k] ||= []).splice(i - list.length, 1); LAST = ''; renderProject(); }
          }
          else if (act2 === 'add') { (window.TEMP_SLOTS[k] ||= []).push({ file: '', start: 0, why: '' }); LAST = ''; renderProject(); }
          return;
        }
        const le = e.target.closest('[data-layout-edit]');
        if (le) { openLineLayout(pid, p, D, le.dataset.layoutEdit, running); return; }
        const lr = e.target.closest('[data-layout-rm]');
        if (lr) {
          const lid = lr.dataset.layoutRm;
          if (!await odConfirm('移除当前版式？', `${lid} 将恢复为普通口播画面。`, '移除版式', {danger:true})) return;
          try {
            const r = await api(`/api/projects/${encodeURIComponent(pid)}/line-layout`, { id: lid, act: 'remove' });
            toast(`${lid} 已改回口播画面${r.synced ? '（已同步到草稿）' : ''}，重跑「渲染版式」或「生成时间线」生效`);
            LAST = ''; renderProject();
          } catch (ex) { toast(ex.message, true); }
          return;
        }
        const fb = e.target.closest('[data-fx]');
        if (fb) { tlFxClick(fb, { pid, p, D, TL, running }); return; }   // 素材句的全部操作在文件尾的 tlFxClick
        const ab2 = e.target.closest('[data-head]');
        if (ab2) {
          try { await api(`/api/projects/${encodeURIComponent(pid)}/${ab2.dataset.head}`, { keys: D.needs || [] });
            toast(ab2.dataset.head === 'screen-plan' ? 'AI 正在转写录屏、给每个位定起点……' : 'AI 正在给缺素材的位配动效……'); LAST = ''; renderProject();
          } catch (ex) { toast(ex.message, true); }
        }
      });
      insp.addEventListener('change', async (e) => {
        const sf = e.target.closest('[data-ins="file"]');
        if (sf) {
          const k = sf.dataset.k, i = Number(sf.dataset.i), val = sf.value, list = screensDump(k);
          if (i < list.length) {
            if (val) list[i].file = val;
            else list.splice(i, 1);
            await writeScreens(k, list);
          } else if (val) {
            (window.TEMP_SLOTS[k] ||= []).splice(i - list.length, 1);
            list.push({ file: val, start: 0, why: '' });
            await writeScreens(k, list);
          }
          return;
        }
        const st = e.target.closest('[data-ins="start"]');
        if (st) {
          const k = st.dataset.k, i = Number(st.dataset.i), list = screensDump(k);
          if (list[i] && list[i].file) { list[i].start = Math.max(0, Number(st.value) || 0); await writeScreens(k, list); toast('起点已保存，重跑「生成时间线」后生效'); }
          return;
        }
        const lf = e.target.closest('[data-fxsel]');
        if (lf && lf.value) tlFxChange(lf, { pid, p, D, TL, running });
      });
    }
  }
}

function flowSummary(st) {
  const n = st.order.filter((s) => ['done', 'skipped'].includes(st.stages[s].state)).length;
  const cur = st.order.map((s) => st.stages[s]).find((x) => x.state === 'running');
  const sub = cur && (st.log || []).slice(-1)[0]?.match(/（(\d+\/\d+)）/);
  if (st.queued) return `<b>排队中</b>`;
  if (cur) return `<b>${n}/${st.order.length}</b> · 正在：${esc(cur.name)}${sub ? `（${sub[1]}）` : ''}`;
  return `<b>${n}/${st.order.length}</b> 步完成`;
}

function deriveDialog(p) {
  const PK = DirectorUI.currentPack(p.packaging);
  const b = modal(`<h2>二创：「${esc(p.title)}」</h2>
    <p style="color:var(--soft)">只重做版式、时间线和预览，原项目不受影响。</p>
    <label class="f">新项目名<input type="text" id="dv_title" value="${esc(p.title)}·${p.aspect === '9x16' ? '横版' : '竖版'}"></label>
    <div class="row" style="margin-top:12px">
      <label class="f">画幅<select id="dv_aspect"><option value="9x16" ${p.aspect !== '9x16' ? 'selected' : ''}>竖版 9:16</option><option value="16x9" ${p.aspect === '9x16' ? 'selected' : ''}>横版 16:9</option></select></label>
      <label class="f">版式风格<select id="dv_style"><option value="" ${!p.style_custom ? 'selected' : ''}>按包装推荐（${esc(styleLabel(PK.style_pack || p.style))}）</option>${styleOptions(p.style_custom ? p.style : '')}</select></label>
    </div>
    <div class="row" style="margin-top:16px;justify-content:flex-end"><button class="btn" onclick="closeModal()">取消</button><button class="btn primary" id="dv_ok">创建并开始剪辑</button></div>`, true);
  $('#dv_aspect', b).onchange = () => { $('#dv_title').value = `${p.title}·${$('#dv_aspect').value === '9x16' ? '竖版' : '横版'}`; };
  $('#dv_ok', b).onclick = async () => {
    const r = await api(`/api/projects/${encodeURIComponent(p.id)}/derive`, { title: $('#dv_title').value.trim(), aspect: $('#dv_aspect').value, style: $('#dv_style').value });
    closeModal(); toast('已创建二创项目，正在剪辑'); await loadProjects(); openProject(r.id);
  };
}

function alignTable(D) {
  if (!D.script) return '';
  const al = Object.fromEntries((D.align || []).map((a) => [a.id, a]));
  const label = { aroll: '口播', layout: '版式', screen: '录屏', title: '标题' };
  return `<table class="t"><tr><th>#</th><th>时间</th><th>画面</th><th>文案</th></tr>${D.script.lines.filter((l) => l.text).map((l) => {
    const a = al[l.id], v = l.visual || {};
    return `<tr><td>${esc(l.id)}</td><td>${a ? `${a.start.toFixed(1)}s ${a.guess ? '<span class="tag guess">估算</span>' : ''}` : '—'}</td>
      <td><span class="tag ${v.type}">${label[v.type] || v.type || ''}</span> ${v.layout ? esc(layoutLabel(v.layout)) : ''}${v.type === 'layout' ? `<button class="btn sm ghost" data-edit-layout="${esc(l.id)}" style="padding:1px 6px;font-size:11px;margin-left:4px">改版式</button>` : ''}</td><td>${esc(l.text)}</td></tr>`;
  }).join('')}</table>`;
}

// ---------------- 素材库 · 背景卡 ----------------
async function renderBgCards(body) {
  let items = (LIB && Array.isArray(LIB.bg_cards)) ? LIB.bg_cards : [];
  let bezels = (LIB && Array.isArray(LIB.bg_card_bezels)) ? LIB.bg_card_bezels : [
    { id: 'aurora-card', name: '玻璃圆角框' }, { id: 'macos-window', name: 'macOS 窗口框' }, { id: 'grid-tape', name: '手帐拍立得框' },
    { id: 'dark-viewfinder', name: '复古取景器 HUD' }, { id: 'cyber-grid', name: '科技脉冲双角框' }, { id: 'editorial-paper', name: '杂志极细双线框' },
    { id: 'sunset-glow', name: '柔白玻璃卡片框' }, { id: 'neon-glass', name: '霓虹发光圆角框' }, { id: 'none', name: '无边框（仅保留背景）' }
  ];
  try {
    const r = await api('/api/bgcards');
    if (r && Array.isArray(r.items)) { items = r.items; if (LIB) LIB.bg_cards = items; }
    if (r && Array.isArray(r.bezels)) { bezels = r.bezels; if (LIB) LIB.bg_card_bezels = bezels; }
  } catch (_) {}
  const built = items.filter((x) => !x.custom);
  const custom = items.filter((x) => x.custom);
  const bezelOpts = (cur) => bezels.map((b) => `<option value="${esc(b.id)}"${b.id === cur ? ' selected' : ''}>${esc(b.name)}</option>`).join('');
  const bezelName = (id) => (bezels.find((b) => b.id === id) || {}).name || id;
  body.innerHTML = `
    <div class="bgclib-up">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
        <div><b>＋ 上传自定义背景卡</b><div style="font-size:12px;color:var(--soft);margin-top:2px">支持上传循环动态视频（MP4 / MOV / WebM / GIF）或图片（PNG / JPG / WebP），搭配内置模拟视频边框后即可在任意项目时间线的「背景卡」轨直接使用。</div></div>
      </div>
      <div class="bgclib-up-row">
        <label><span>选择视频或图片（≤ 100MB）</span><input type="file" id="bgcFile" accept="video/mp4,video/quicktime,video/webm,image/gif,image/png,image/jpeg,image/webp,.mp4,.mov,.webm,.gif,.png,.jpg,.jpeg,.webp"></label>
        <label><span>背景卡名称</span><input type="text" id="bgcName" placeholder="留空则自动用文件名"></label>
        <label><span>搭配模拟视频框</span><select id="bgcBezel">${bezelOpts('aurora-card')}</select></label>
        <button type="button" class="btn primary" id="bgcUploadBtn">上传并入库</button>
      </div>
    </div>
    <h2 class="sec">自定义背景卡（${custom.length}）</h2>
    ${custom.length ? `<div class="bgclib-grid">${custom.map((c) => `
      <div class="bgclib-card" data-bgcid="${esc(c.id)}">
        <div class="bgc-pv bgc-pv-custom" style="${c.thumb_url ? `background-image:url('${esc(c.thumb_url)}')` : ''}"><div class="bgc-pv-win"></div><span class="bgc-tag">${c.media_type === 'video' ? '视频循环' : '静态图'}</span></div>
        <div class="bgclib-card-h"><b>${esc(c.name)}</b><button type="button" class="btn sm danger" data-bgc-del="${esc(c.id)}">删除</button></div>
        <div class="bgclib-card-desc">${esc(c.desc || '')}${c.uploaded_at ? ' · ' + esc(c.uploaded_at) : ''}</div>
        <div class="bgclib-card-foot"><span>边框样式</span><select data-bgc-bezel="${esc(c.id)}">${bezelOpts(c.bezel_style || 'aurora-card')}</select></div>
      </div>`).join('')}</div>` : '<div class="banner info" style="margin:8px 0 20px">还没有自定义背景卡，在上方选择一个循环背景视频或图片上传即可。</div>'}
    <h2 class="sec">内置动态背景卡（${built.length}）</h2>
    <div class="bgclib-grid">${built.map((t) => `
      <div class="bgclib-card">
        <div class="bgc-pv pv-${esc(t.id)}"><div class="bgc-pv-win"></div></div>
        <div class="bgclib-card-h"><b>${esc(t.name)}</b><span class="chip">内置 · 6s 循环</span></div>
        <div class="bgclib-card-desc">${esc(t.desc || '')}</div>
        <div class="bgclib-card-foot"><span>支持 9:16 / 16:9 / 3:4 / 1:1</span><span>ID: ${esc(t.id)}</span></div>
      </div>`).join('')}</div>
  `;
  const upBtn = $('#bgcUploadBtn', body);
  const fileInp = $('#bgcFile', body);
  const nameInp = $('#bgcName', body);
  const bezelSel = $('#bgcBezel', body);
  if (fileInp) fileInp.onchange = () => {
    const f = fileInp.files && fileInp.files[0];
    if (f && nameInp && !nameInp.value.trim()) nameInp.value = f.name.replace(/\.[^.]+$/, '');
  };
  if (upBtn) upBtn.onclick = async () => {
    const f = fileInp && fileInp.files && fileInp.files[0];
    if (!f) { toast('请先选择要上传的视频或图片文件', true); return; }
    upBtn.disabled = true; upBtn.textContent = '上传中…';
    try {
      const qs = new URLSearchParams({
        filename: f.name,
        name: (nameInp && nameInp.value.trim()) || f.name.replace(/\.[^.]+$/, ''),
        bezel_style: (bezelSel && bezelSel.value) || 'aurora-card'
      });
      const res = await fetch('/api/bgcards/upload?' + qs.toString(), { method: 'POST', body: f });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || data.error) throw new Error(data.error || ('上传失败 ' + res.status));
      toast(`背景卡「${data.item?.name || f.name}」已入库`);
      renderBgCards(body);
    } catch (ex) { toast(ex.message, true); upBtn.disabled = false; upBtn.textContent = '上传并入库'; }
  };
  $$('[data-bgc-del]', body).forEach((b) => b.onclick = async () => {
    const id = b.dataset.bgcDel;
    if (!await odConfirm('删除背景卡？', '这张自定义背景卡将从素材库中移除。', '删除背景卡', {danger:true})) return;
    b.disabled = true;
    try {
      await api('/api/bgcards/delete', { id });
      toast('已删除自定义背景卡');
      renderBgCards(body);
    } catch (ex) { toast(ex.message, true); b.disabled = false; }
  });
  $$('[data-bgc-bezel]', body).forEach((sel) => sel.onchange = async () => {
    const id = sel.dataset.bgcBezel;
    try {
      await api('/api/bgcards/update', { id, bezel_style: sel.value });
      toast(`边框已切换为「${bezelName(sel.value)}」`);
      const r = await api('/api/bgcards');
      if (r && Array.isArray(r.items) && LIB) LIB.bg_cards = r.items;
    } catch (ex) { toast(ex.message, true); }
  });
}

// ---------------- 素材库 ----------------
let libraryRequest = 0;
async function renderLib(initialLibrary = false) {
  layoutSearchRevision++;
  LayoutGrid.dispose();
  PackagePreview.stop();
  const sub = state.sub;
  const request = ++libraryRequest;
  // 切换页面后丢弃旧请求，避免覆盖新数据或中断用户刚开始的预览。
  const isCurrent = () => request === libraryRequest && state.tab === 'library' && sub === state.sub;
  if ((!initialLibrary && !await refreshLib(false, isCurrent, sub === 'layouts' && !!LIB)) || !isCurrent()) return;
  const body = $('#libBody');
  if (sub === 'motion-storage') return MotionStorage.library(body);
  if (sub === 'layouts') return renderLayouts(body);
  if (sub === 'packaging') return renderPackages(body);
  if (sub === 'bgcards') return renderBgCards(body);
  if (sub === 'audio') {
    const sec = (title, arr, actions = '') => `${actions ? `<div class="aud-sec-head"><h2 class="sec">${title}（${arr.length}）</h2>${actions}</div>` : `<h2 class="sec">${title}（${arr.length}）</h2>`}<div class="list">${arr.map((a) => {
      const playSrc = a.src_url || (a.cache_file ? `/music/${encodeURIComponent(a.cache_file)}` : '');
      return `<div class="li"><button class="play" ${playSrc ? '' : 'disabled'} data-src="${esc(playSrc)}" title="${playSrc ? '试听' : '本机缓存里没有，在剪映里用一次即可'}">▶</button>
      <div class="meta"><b>${esc(a.name)}${a.custom ? ' <span class="chip" style="margin-left:6px">自定义</span>' : ''}</b><span>${a.custom ? (a.uploaded_at ? '上传于 ' + esc(a.uploaded_at) : '本地上传') : `ID ${esc(a.id)} · 用过 ${a.drafts?.length || 0} 次${a.vip === '1' ? ' · 会员' : ''}${a.cache_file ? '' : ' · <b style="display:inline;color:var(--err)">未缓存</b>'}`}</span></div>
      ${a.sub==='music'&&playSrc?`<button class="btn sm" type="button" data-music-info="${esc(a.id)}">分析节奏</button>`:''}
      ${a.custom ? `<button type="button" class="btn sm danger" data-aud-del="${esc(a.id)}">删除</button>` : ''}</div>`;
    }).join('')}</div>`;
    const aud = LIB.audio.slice().sort((a, b) => (b.custom ? 1 : 0) - (a.custom ? 1 : 0) || (b.drafts?.length || 0) - (a.drafts?.length || 0));
    const topBtns = `<div class="aud-top-actions">
      <button type="button" class="btn primary" data-aud-add="music">＋ 添加背景音乐</button>
      <button type="button" class="btn" data-aud-add="sound_effect">＋ 添加音效</button>
    </div>`;
    body.innerHTML = sec('背景音乐', aud.filter((a) => a.sub === 'music'), topBtns) + sec('音效', aud.filter((a) => a.sub === 'sound_effect'));
    const player = new Audio();
    $$('.play', body).forEach((b) => b.onclick = () => { if (player.src.endsWith(b.dataset.src) && !player.paused) { player.pause(); b.textContent = '▶'; return; } $$('.play', body).forEach((x) => x.textContent = '▶'); player.src = b.dataset.src; player.play(); b.textContent = '❚❚'; player.onended = () => (b.textContent = '▶'); });
    MusicUI.library(body);
    $$('[data-aud-del]', body).forEach((b) => b.onclick = async () => {
      if (!await odConfirm('删除音频？', '这条自定义音频将从素材库中移除。', '删除音频', {danger:true})) return;
      b.disabled = true;
      try {
        await api('/api/audio/delete', { id: b.dataset.audDel });
        LIB = await api('/api/library');
        renderLib();
      } catch (ex) { toast(ex.message, true); b.disabled = false; }
    });
    const openAudioModal = (kind) => {
      const label = kind === 'sound_effect' ? '音效' : '背景音乐';
      const files = [];
      const box = modal(`
        <div class="row" style="justify-content:space-between;align-items:center;margin-bottom:10px">
          <h2 style="margin:0">添加${label}</h2>
          <button type="button" class="btn sm ghost" id="audMClose">✕</button>
        </div>
        <div class="aud-dz" id="audDz">
          <div class="aud-dz-ico">♫</div>
          <div class="aud-dz-txt">将多个${label}文件拖入此处</div>
          <div class="aud-dz-sub">支持批量拖入或选择 MP3 / WAV / M4A / AAC / OGG / FLAC（单文件 ≤ 50MB）</div>
          <button type="button" class="btn primary" id="audPickBtn">选择本地音频文件（可多选）</button>
          <input type="file" id="audFileInp" multiple accept="audio/*,.mp3,.wav,.m4a,.aac,.ogg,.flac,.opus" hidden>
        </div>
        <div class="aud-queue" id="audQueue"></div>
        <div class="row" style="justify-content:flex-end;gap:8px;margin-top:12px">
          <button type="button" class="btn" id="audMCancel">取消</button>
          <button type="button" class="btn primary" id="audMGo" disabled>开始批量添加</button>
        </div>
      `, true);
      const dz = $('#audDz', box), inp = $('#audFileInp', box), pickBtn = $('#audPickBtn', box), qEl = $('#audQueue', box), goBtn = $('#audMGo', box);
      const drawQ = () => {
        if (!files.length) {
          qEl.innerHTML = '';
          goBtn.disabled = true;
          goBtn.textContent = '开始批量添加';
          return;
        }
        qEl.innerHTML = files.map((f, i) => `<div class="aud-q-item"><span class="aud-q-name">${esc(f.name)}</span><span class="aud-q-sz">${(f.size / 1048576).toFixed(2)} MB</span><button type="button" class="btn sm ghost" data-rm="${i}">✕</button></div>`).join('');
        $$('[data-rm]', qEl).forEach((btn) => btn.onclick = () => { files.splice(Number(btn.dataset.rm), 1); drawQ(); });
        goBtn.disabled = false;
        goBtn.textContent = `批量添加到${label}库（${files.length} 个）`;
      };
      const addFiles = (list) => {
        const allow = /\.(mp3|wav|m4a|aac|ogg|flac|opus)$/i;
        let skipped = 0;
        Array.from(list || []).forEach((f) => {
          if (!allow.test(f.name) && !(f.type || '').startsWith('audio/')) { skipped++; return; }
          if (!files.some((x) => x.name === f.name && x.size === f.size)) files.push(f);
        });
        if (skipped) toast(`已忽略 ${skipped} 个非音频文件`, true);
        drawQ();
      };
      $('#audMClose', box).onclick = closeModal;
      $('#audMCancel', box).onclick = closeModal;
      pickBtn.onclick = (e) => { e.stopPropagation(); inp.click(); };
      dz.onclick = () => inp.click();
      inp.onchange = () => { addFiles(inp.files); inp.value = ''; };
      dz.ondragover = (e) => { e.preventDefault(); dz.classList.add('over'); };
      dz.ondragleave = () => dz.classList.remove('over');
      dz.ondrop = (e) => { e.preventDefault(); dz.classList.remove('over'); addFiles(e.dataTransfer?.files); };
      goBtn.onclick = async () => {
        if (!files.length) return;
        goBtn.disabled = true;
        let okN = 0, failN = 0;
        for (let i = 0; i < files.length; i++) {
          const f = files[i];
          goBtn.textContent = `上传中 ${i + 1}/${files.length}…`;
          try {
            const qs = new URLSearchParams({ sub: kind, filename: f.name, name: f.name.replace(/\.[^.]+$/, '') });
            const r = await fetch('/api/audio/upload?' + qs.toString(), { method: 'POST', body: f });
            const d = await r.json().catch(() => ({}));
            if (!r.ok || d.error) throw new Error(d.error || ('HTTP ' + r.status));
            okN++;
          } catch (_) { failN++; }
        }
        closeModal();
        toast(failN ? `已添加 ${okN} 个${label}，${failN} 个失败` : `已批量添加 ${okN} 个${label}`);
        LIB = await api('/api/library');
        renderLib();
      };
    };
    $$('[data-aud-add]', body).forEach((b) => b.onclick = () => openAudioModal(b.dataset.audAdd));
    return;
  }
  if (sub === 'text') {
    const T = await api('/api/jy-assets');
    state.jyType ||= 1; state.jyQ ||= '';
    const cur = T.types.find((t) => t.type === state.jyType) || T.types[0];
    const R = await api('/api/jy-assets?type=' + cur.type);
    const q = state.jyQ.trim().toLowerCase();
    if (!isCurrent()) return;
    const people = cur.type===8;
    const downloaded = R.items.filter(h=>h.downloaded);
    const pool = people&&state.onlyDownloaded?downloaded:R.items;
    const items = pool.filter((h) => !q || (h.title || '').toLowerCase().includes(q) || String(h.id).includes(q));
    const wide = [19, 13, 7, 12, 6, 48].includes(cur.type);   // 横向预览图
    state.picks ||= new Map();   // 12-10 选中要「添加至草稿」的素材：key = 类型|ID
    const pk = (h) => `${cur.name}|${h.id}`;
    const card = (h) => `<div class="tcard ${state.picks.has(pk(h)) ? 'picked' : ''}" data-copy="${esc(h.id)}" data-pk="${esc(pk(h))}" title="点一下复制 ID">
      <button class="tpick" data-pick="${esc(h.id)}" title="选中，之后可以「添加至草稿」">${state.picks.has(pk(h)) ? '✓ 已选' : '＋ 选中'}</button>
      <div class="timg">${h.img ? `<img src="${esc(h.img)}" data-raw="${esc(h.raw || '')}" referrerpolicy="no-referrer" loading="lazy" onerror="if(this.dataset.raw&&this.src!==this.dataset.raw){this.src=this.dataset.raw}else{this.parentNode.classList.add('bad');this.remove()}">` : ''}<span class="noimg">暂无预览图</span></div>
      <b>${h.downloaded?'<i class="subtag">已下载</i>':''}${h.sub ? `<i class="subtag">${esc(h.sub)}</i>` : ''}${esc(h.title)}</b><span>${h.vip ? '会员 · ' : ''}ID ${esc(h.id)}</span></div>`;
    const PAGE = 120; let shown = PAGE;
    const withImg = items.filter((h) => h.img).length;
    body.innerHTML = `<div class="stylebar">${T.types.map((t) => `<button class="schip ${t.type === cur.type ? 'on' : ''}" data-jy="${t.type}">${esc(t.name)} <span style="color:var(--soft);font-weight:600">${t.n}</span></button>`).join('')}</div>
      ${T.busy ? '<div class="banner run">正在后台读取剪映素材库（第一次要几十秒），稍后点右边的「刷新」。</div>' : ''}
      <div class="banner warn" id="thumbBanner" ${!T.busy && (!items.length || withImg < items.length * .5) ? '' : 'hidden'}>${items.length ? `「${esc(cur.name)}」大部分还没有预览图` : `还没有读到「${esc(cur.name)}」`}：打开剪映，把对应面板的各个分类点一遍，再点右边的「刷新」。取到过一次的图会存在本机。</div>
      <div class="toolbar"><input type="text" id="jyQ" placeholder="搜名字或 ID" value="${esc(state.jyQ)}" style="max-width:260px"><span style="color:var(--soft)">${items.length} 个</span>${people?`<label><input type="checkbox" id="showDownloaded" ${state.onlyDownloaded?'checked':''}> 仅已下载（${downloaded.length}）</label>`:''}<span style="flex:1"></span><button class="btn" id="refreshThumbs">${people?'同步剪映下载':'刷新'}</button></div>
      <div class="tgrid ${wide ? 'wide' : ''}" id="jyGrid">${items.slice(0, shown).map(card).join('')}</div>
      <div class="row" style="justify-content:center;margin-top:16px"><button class="btn" id="jyMore" ${items.length > shown ? '' : 'hidden'}>再显示 ${PAGE} 个</button></div>`;
    const byId = new Map(items.map((h) => [String(h.id), h]));
    const bind = () => {
      $$('[data-copy]', body).forEach((el) => el.onclick = () => { navigator.clipboard?.writeText(el.dataset.copy); toast('已复制 ID ' + el.dataset.copy); });
      $$('[data-pick]', body).forEach((b) => b.onclick = (e) => { e.stopPropagation(); const h = byId.get(b.dataset.pick); if (!h) return; const k = pk(h);
        if (state.picks.has(k)) state.picks.delete(k); else state.picks.set(k, { kind: cur.name, id: String(h.id), title: h.title, vip: !!h.vip });
        const c = b.closest('.tcard'); c.classList.toggle('picked', state.picks.has(k)); b.textContent = state.picks.has(k) ? '✓ 已选' : '＋ 选中'; pickBar(); });
    };
    bind(); pickBar();
    $('#jyMore').onclick = () => { $('#jyGrid').insertAdjacentHTML('beforeend', items.slice(shown, shown + PAGE).map(card).join('')); shown += PAGE; $('#jyMore').hidden = items.length <= shown; bind(); };
    $$('[data-jy]', body).forEach((b) => b.onclick = () => { state.jyType = +b.dataset.jy; state.jyQ = ''; renderLib(); });
    $('#jyQ').onkeydown = (e) => { if (e.key === 'Enter') { state.jyQ = e.target.value; renderLib(); } };
    if(people) $('#showDownloaded').onchange=e=>{state.onlyDownloaded=e.target.checked;renderLib();};
    $('#refreshThumbs').onclick = async e => {
      const b=e.currentTarget;
      b.disabled=true;
      b.textContent='正在同步…';
      try {
        const r=await api('/api/thumbs/refresh',{});
        if(isCurrent()) await renderLib();
        toast(people?`已收录 ${r.people} 款已下载人物特效，${r.free} 款可供导演自动选用`:`读到 ${r.n} 个可用的预览图`);
      } catch(err){toast(err.message,true);}
      finally{b.disabled=false;b.textContent=people?'同步剪映下载':'刷新';}
    };
    return;
  }
  if (sub === 'patterns') {
    const L = LIB.library;
    const tabs = [
      { id: 'titles', label: '标题公式', arr: L.title_formulas || [], render: (x) => `<div class="pat"><h4>${esc(x.pattern)}</h4><div class="k">${esc(x.use || '')} · 例：${esc(x.example || '')} · 来源 ${esc(x.from || '')}</div></div>` },
      { id: 'covers', label: '封面模板', arr: L.cover_templates || [], render: (x) => `<div class="pat"><h4>${esc(x.name)}</h4><div>${esc(x.layout)}</div><div class="k">文字规则：${esc(x.text_rule || '')} · 回答：${esc((x.answers || []).join(' / '))}</div></div>` },
      { id: 'openings', label: '开头模式', arr: L.opening_patterns || [], render: (x) => `<div class="pat"><h4>${esc(x.pattern)}</h4><div class="k">短版：${esc(x.short_version || '')}<br>首句模板：${esc(x.first_line_template || '')}</div></div>` },
      { id: 'structures', label: '结构模板', arr: L.structures || [], render: (x) => `<div class="pat"><h4>${esc(x.name)}</h4><div class="k">适合：${esc((x.topic_types || []).join('、'))}</div><ul>${(x.roles || []).map((r) => `<li><b>${esc(r.role)}</b> ${esc(r.how || '')} ${r.visual ? '→ ' + esc(r.visual) : ''}</li>`).join('')}</ul></div>` },
      { id: 'packaging', label: '对标包装案例', arr: L.packaging_presets || [], render: (x) => `<div class="pat"><h4>${esc(x.name)}</h4><ul>${(x.rules || []).map((r) => `<li>${esc(r)}</li>`).join('')}</ul></div>` },
      { id: 'motions', label: '动效', arr: L.motion_effects || [], render: (x) => `<div class="pat"><h4>${esc(x.name)}</h4><div class="k">用在：${esc(x.in)}</div></div>` },
    ];
    if (!state.patTab) { try { state.patTab = localStorage.getItem('od-pattab') || 'titles'; } catch { state.patTab = 'titles'; } }
    const cur = tabs.find((t) => t.id === state.patTab) || tabs[0];
    state.patTab = cur.id;
    body.innerHTML = `<div class="pat-tabs" role="tablist">${tabs.map((t) => `<button type="button" class="pat-tab ${t.id === cur.id ? 'on' : ''}" data-pat-tab="${t.id}" role="tab" aria-selected="${t.id === cur.id}">${esc(t.label)}<i>${t.arr.length}</i></button>`).join('')}</div>
      <div class="pat-list">${cur.arr.length ? cur.arr.map(cur.render).join('') : '<p style="color:var(--soft)">还没有，拆解对标后会自动增加。</p>'}</div>`;
    $$('[data-pat-tab]', body).forEach((b) => b.onclick = () => {
      state.patTab = b.dataset.patTab;
      try { localStorage.setItem('od-pattab', state.patTab); } catch {}
      renderLib();
    });
    return;
  }
}

// ---------------- 12-10 素材库「添加至草稿」 ----------------
function pickBar() {
  let bar = $('#pickBar'); const P = state.picks || new Map();
  if (!P.size || state.tab !== 'library') { if (bar) bar.remove(); return; }
  if (!bar) { bar = document.createElement('div'); bar.id = 'pickBar'; document.body.appendChild(bar); }
  const by = {}; P.forEach((x) => { by[x.kind] = (by[x.kind] || 0) + 1; });
  bar.innerHTML = `<b>已选 ${P.size} 个素材</b><span class="k">${Object.entries(by).map(([k, n]) => `${esc(k)} ${n}`).join(' · ')}</span><span style="flex:1"></span>
    ${state.tab === 'library' && TalkPreview.selection().length >= 2 ? '<button class="btn sm" id="pkSequence">连播已选</button>' : ''}
    <button class="btn sm ghost" id="pkClear">清空</button><button class="btn primary" id="pkAdd">添加至草稿</button>`;
  if ($('#pkSequence')) $('#pkSequence').onclick = TalkPreview.playlist;
  $('#pkClear').onclick = () => { state.picks.clear(); $$('.lcard.picked').forEach((c) => { c.classList.remove('picked'); const b = $('.tpick', c); if (b) b.textContent = '＋ 选中'; }); $$('.tcard.picked').forEach((c) => { c.classList.remove('picked'); const b = $('.tpick', c); if (b) b.textContent = '＋ 选中'; }); pickBar(); };
  $('#pkAdd').onclick = pickToDraft;
}

async function pickToDraft() {
  const D = await api('/api/drafts'); const cards = D.cards.filter((c) => !c.archived);
  const items = [...state.picks.values()];
  const box = modal(`<h2 style="margin:0 0 6px">添加至草稿</h2>
    <div class="k" style="margin-bottom:12px">${items.length} 个素材：${items.map((x) => `${esc(x.kind)}「${esc(x.label || x.title)}」`).join('、')}<br>导演稿会把这些都用上，再照着它们的风格去素材库挑别的，保持统一又更丰富。</div>
    <input type="search" id="pkQ" placeholder="搜草稿标题" style="width:100%;margin-bottom:10px">
    <div class="pklist" id="pkList"></div>
    <div class="row" style="justify-content:flex-end;margin-top:12px"><button class="btn" onclick="closeModal()">取消</button></div>`);
  box.style.width = 'min(640px, 94vw)';
  const draw = (q) => { $('#pkList', box).innerHTML = cards.filter((c) => !q || (c.titles[0] || c.topic).includes(q)).map((c) => `<button class="pkrow" data-cid="${esc(c.id)}"><span class="stg">${esc(c.stage)}</span><b>${esc(c.titles[0] || c.topic)}</b>${(c.picks || []).length ? `<i>已有 ${c.picks.length} 个指定素材</i>` : ''}</button>`).join('') || '<div class="k">没有草稿，先去草稿页添加一张选题卡</div>';
    $$('[data-cid]', box).forEach((b) => b.onclick = async () => { b.disabled = true;
      try { const r = await api(`/api/drafts/${encodeURIComponent(b.dataset.cid)}/picks`, { items });
        const c = cards.find((x) => x.id === b.dataset.cid);
        box.innerHTML = `<div class="banner ok big">✓ 已添加 ${r.added} 个素材到「${esc(c.titles[0] || c.topic)}」${r.added < items.length ? `（${items.length - r.added} 个之前已经加过）` : ''}</div>
          <div class="k" style="margin:10px 0">${c.has_script ? '这篇的导演稿已经写好了：在草稿页打开「写稿」，重新生成导演稿就会用上。' : '在草稿页「写稿」生成导演稿时会自动用上。'}</div>
          <div class="row" style="justify-content:flex-end"><button class="btn primary" onclick="closeModal()">好的</button></div>`;
        state.picks.clear(); $$('.lcard.picked').forEach((x) => { x.classList.remove('picked'); const t = $('.tpick', x); if (t) t.textContent = '＋ 选中'; }); $$('.tcard.picked').forEach((x) => { x.classList.remove('picked'); const t = $('.tpick', x); if (t) t.textContent = '＋ 选中'; }); pickBar(); }
      catch (er) { toast(er.message, true); b.disabled = false; } }); };
  draw(''); $('#pkQ', box).oninput = (e) => draw(e.target.value.trim());
}

// ---------------- 对标拆解 ----------------
async function renderBreakdowns() {
  if (!LIB) LIB = await api('/api/library');
  if (!renderBreakdowns._v) { renderBreakdowns._v = 1; try { state.bdMedia = localStorage.getItem('od-bdmedia') || '全部'; } catch {} try { const v = localStorage.getItem('od-bdview2'); if (v) { state.bdGroup = v === 'g'; state.bdSmall = v === 's'; } } catch {} }
  const body = $('#bdBody'); body.classList.remove('bdselmode');
  const likes = (b) => b.likes_n || (() => { const m = String(b.source.likes || '').match(/点赞\s*([\d.]+)(万?)/); return m ? +m[1] * (m[2] ? 10000 : 1) : parseInt(String(b.source.likes || '').replace(/[^\d]/g, '')) || 0; })();
  const sorters = { added: (a, b) => b.added - a.added, likes: (a, b) => likes(b) - likes(a), title: (a, b) => (a.title || '').localeCompare(b.title || '', 'zh') };
  const q = state.bdQ.trim().toLowerCase();
  const FITV = { '强烈推荐对标': 'v3', '可以对标': 'v2', '只学形式': 'v1', '不建议': 'v0' };
  const fitOf = (b) => (b.fit && b.fit.verdict) || '未检测';
  state.bdFit = state.bdFit || '全部';
  // 12-09：打开页面时，记住的「视频 / 图文 / 未标类型」筛选如果一条都没有，回到全部，免得一打开就是空的
  if (!renderBreakdowns._m) { renderBreakdowns._m = 1; if (state.bdMedia && state.bdMedia !== '全部' && !LIB.breakdowns.some((b) => (b.media || 'unknown') === state.bdMedia)) state.bdMedia = '全部'; }
  const arr = LIB.breakdowns.filter((b) => !q || [b.title, b.source.creator, b.topic, b.source.platform].join(' ').toLowerCase().includes(q))
    .filter((b) => state.bdFit === '已归档' ? b.archived : !b.archived)
    .filter((b) => !state.bdMedia || state.bdMedia === '全部' || (b.media || 'unknown') === state.bdMedia)
    .filter((b) => state.bdFit === '全部' || state.bdFit === '已归档' || (state.bdFit === '收藏' ? b.fav : state.bdFit === '监控新帖' ? b.monitor : state.bdFit === '推荐转选题' ? (b.rec && b.rec.recommend) : state.bdFit === '适合对标' ? ['强烈推荐对标', '可以对标'].includes(fitOf(b)) : fitOf(b) === state.bdFit)).sort(state.bdFit === '推荐转选题' ? (a, b) => b.rec.score - a.rec.score : sorters[state.bdSort]);
  const dots = (n) => `<span class="sc">${[1, 2, 3, 4, 5].map((k) => `<i class="${k <= (+n || 0) ? 'on' : ''}"></i>`).join('')}</span>`;
  const fitBlock = (b) => { const f = b.fit; if (!f) return '';
    const a = f.audience || {};
    return `<details class="bm m-fit"><summary class="bl"><i>05</i>对标检测 <span>${esc(f.verdict || '')}${f.best ? ' · 最适合 ' + esc(f.best) : ''}</span></summary>
      <div class="aud"><b>想吸引</b><span>${esc(a.targeted || '—')}</span><b>实际来了</b><span>${esc(a.actual || '（没有评论区截图，只能推断）')}</span></div>
      ${(f.products || []).map((p) => `<div class="fitp ${p.product === f.best ? 'best' : ''}"><div class="ph"><b>${esc(p.product)}</b><span class="sl">人群</span>${dots(p.people_fit)}<span class="sl">需求激发</span>${dots(p.need_trigger)}<span class="fitv ${FITV[p.verdict] || 'none'}" style="margin:0;font-size:12.5px;padding:2px 9px">${esc(p.verdict || '')}</span></div>
        ${p.why ? `<div class="why">${esc(p.why)}</div>` : ''}${p.bridge ? `<div class="bridge">改写思路：${esc(p.bridge)}${p.hook_example ? `<br>开头示例：「${esc(p.hook_example)}」` : ''}</div>` : ''}</div>`).join('')}
      </details>`; };
  const creators = [...new Set(LIB.breakdowns.map((b) => b.source.creator || '未知博主'))];
  const ROLE = { series_open: '系列开场', intro: '开场', recap: '往期回顾', hook: '钩子', pain: '痛点', concept: '概念', point: '要点', demo: '演示', bonus: '彩蛋', pitfall: '避坑', summary: '总结', cta: '引导', outro: '片尾' };
  const RC = { series_open: 1, intro: 1, recap: 1, hook: 2, pain: 2, concept: 3, point: 3, demo: 3, bonus: 4, pitfall: 2, summary: 4, cta: 5, outro: 5 };
  const mmss = (x) => { x = Math.round(+x || 0); return `${Math.floor(x / 60)}:${String(x % 60).padStart(2, '0')}`; };
  const card = (b) => {
    const st = b.structure || [], tot = st.length ? +st[st.length - 1].end || 1 : 1;
    const tk = (b.takeaways || []).map((t) => { const bad = /^(不完全适合|不适合|不足|问题)/.test(t), good = /^值得学/.test(t);
      return { cls: bad ? 'bad' : good ? 'good' : 'mid', text: t.replace(/^(值得学|不完全适合|不适合)\s*[：:]\s*/, '') }; });
    const hooks = (b.title_info.hooks || []).map((h) => `<span class="hk">${esc(h)}</span>`).join('');
    return `
      <div class="bdc" draggable="true" data-od-drag-kind="breakdown" data-od-drag-id="${esc(b.id)}" data-od-drag-title="${esc(b.title || b.id)}">
        <div class="covercol"><img class="cover" src="${b.cover}">${b.cover ? `<a class="ib cvdl" href="${b.cover}" download="${esc(bdCoverName(b))}" title="下载封面图">${ICON.download}</a>` : ''}${b.cover_custom ? '<span class="covtag">已换过</span>' : ''}
          ${b.fit ? `<div class="cvd ${FITV[b.fit.verdict] || 'none'}">${esc(b.fit.verdict || '已检测')}${b.fit.best ? `<span>最适合 ${esc(b.fit.best)}</span>` : ''}</div>` : '<div class="cvd none">未做对标检测</div>'}
          <div class="cpair"><button class="cbtn" data-cover="${esc(b.id)}">✎ 换封面</button>${b.video ? `<button class="cbtn" data-bdvideo="${esc(b.id)}">▶ 看视频</button>` : ''}</div>
          ${bdBdBtn(b, 'cbtn')}
          <a class="cbtn" data-report href="${b.report || `/files/breakdown/${encodeURIComponent(b.id)}/report.html`}" target="_blank">📄 完整报告</a>${b.ai_report ? `<a class="cbtn" href="${b.ai_report}" target="_blank" onclick="event.stopPropagation()">🧾 AI 报告</a>` : b.wb_report ? `<a class="cbtn" href="${b.wb_report}" target="_blank" onclick="event.stopPropagation()" title="WorkBuddy 素材库的 AI 拆解，作参考">WorkBuddy 报告</a>` : ''}
          <button class="cbtn pri" data-totopic="${esc(b.id)}">→ 转选题</button>
          <div class="cmore"><button class="cbtn sm" data-arch="${esc(b.id)}">${b.archived ? '取消归档' : '归档'}</button><button class="cbtn sm dng" data-del="${esc(b.id)}">删除</button></div>
        </div>
        <div class="bdc-body">
          <div class="bh">
            <div class="bh-main">
            <h3>${bdSrc(b) ? `<a class="tlinkh" href="${esc(bdSrc(b).href)}" target="_blank" rel="noopener" title="${esc(bdSrc(b).tip)}" onclick="event.stopPropagation()">${esc(b.title)}</a>` : esc(b.title)}</h3>
            <div class="who"><b>${esc(b.source.creator || '')}</b> · ${esc(b.source.platform || '')}${b.source.likes ? ` · ♥ ${esc(b.source.likes)}` : ''}</div>${b.topic ? `<div class="tpa">${esc(b.topic)}</div>` : ''}
            ${b.from_collect ? '<span class="bdm-mon col" style="display:inline-block;margin-top:8px;margin-right:6px">📥 来自采集</span>' : ''}${b.monitor ? `<span class="bdm-mon" style="display:inline-block;margin-top:8px">🆕 监控新帖 · ${esc((b.monitored_at || '').slice(0, 16))}</span>` : ''}${b.rec && b.rec.recommend ? `<div class="rec-tag">★ 推荐转选题<span>${esc(b.rec.reasons.join(' · '))}</span></div>` : ''}${(b.topics_made || []).length ? `<span class="made-tag">已转选题 ${b.topics_made.length} 张</span>` : ''}
            <div class="k">${b.kind === 'imported' ? '来自航海资料站 · 只有标题、数据和解析文本' : `${esc(b.id)} · 拆于 ${new Date(b.added * 1000).toLocaleDateString('zh-CN')} · 入库 ${b.lib_n} 条`}</div>
            </div>
          </div>
          <div class="bms">
          <section class="bm m-title"><div class="bl"><i>01</i>标题</div>
            <div class="fm">${esc(b.title_info.formula || '—')}</div>${hooks ? `<div class="hks">${hooks}</div>` : ''}</section>
          <section class="bm m-open"><div class="bl"><i>02</i>开头</div>
            <blockquote>${esc(b.opening.first_3s || '—')}</blockquote>${b.opening.technique ? `<div class="tech">${esc(b.opening.technique)}</div>` : ''}</section>
          ${st.length ? `` : '<!--'}<details class="bm m-struct"><summary class="bl"><i>03</i>结构 <span>${st.length} 段 · ${mmss(tot)}</span></summary>
            <div class="sbar">${st.map((x) => `<span class="r${RC[x.role] || 3}" style="flex:${Math.max(+x.end - +x.start, tot * .025)}" title="${esc(ROLE[x.role] || x.role)}：${esc(x.summary || '')}"></span>`).join('')}</div>
            <div class="lg">${[...st.reduce((m, x) => (m.has(RC[x.role] || 3) || m.set(RC[x.role] || 3, x.role), m), new Map()).values()].map((r) => `<span class="r${RC[r] || 3}">${esc(ROLE[r] || r)}</span>`).join('')}</div>
            <ol class="sl">${st.map((x) => `<li class="r${RC[x.role] || 3}"><span class="t">${mmss(x.start)}</span><b>${esc(ROLE[x.role] || x.role)}</b><span class="d">${esc(x.summary || '')}</span></li>`).join('')}</ol></details>${st.length ? '' : '-->'}
          ${tk.length ? '' : '<!--'}<details class="bm m-take"><summary class="bl"><i>04</i>要点 <span>${tk.filter((t) => t.cls === 'good').length} 条值得学 · ${tk.filter((t) => t.cls === 'bad').length} 条要注意</span></summary>
            <ul>${tk.map((t) => `<li class="${t.cls}">${esc(t.text)}</li>`).join('')}</ul></details>${tk.length ? '' : '-->'}
          ${b.parsed_text ? `<details class="bm m-take"><summary class="bl"><i>文</i>解析文本 <span>${b.parsed_text.length} 字</span></summary><div style="white-space:pre-wrap;line-height:1.7;max-height:420px;overflow:auto">${esc(b.parsed_text)}</div></details>` : ''}
          ${fitBlock(b)}
          </div>
          ${b.kind === 'imported' ? '' : `<details class="media"><summary>开头逐帧 · 镜头总览 · 动效截图</summary><img class="sheet" src="${b.opening_sheet}">${b.sheets.map((x) => `<img class="sheet" src="${x}">`).join('')}</details>`}
        </div></div>`; };
  let list;
  if (state.bdGroup) {
    // 按博主分组（12-08）：左侧博主名单，右侧这位博主的作品横条卡片，点卡片弹出大卡
    const groups = {};
    arr.forEach((b) => (groups[b.source.creator || '未知博主'] ||= []).push(b));
    const names = Object.entries(groups).sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0], 'zh'));
    if (state.bdCreator !== '__all' && !groups[state.bdCreator]) state.bdCreator = state.bdFit === '推荐转选题' || !names.length ? '__all' : names[0][0];
    const xs = state.bdCreator === '__all' ? arr : (groups[state.bdCreator] || []);
    const intro = (b) => { const t = b.opening.first_3s || (b.parsed_text || '').slice(0, 80) || (b.takeaways || [])[0] || ''; return t.length > 80 ? t.slice(0, 80) + '…' : t; };
    const row = (b) => `
      <div class="bdrow" data-open="${esc(b.id)}" draggable="true" data-od-drag-kind="breakdown" data-od-drag-id="${esc(b.id)}" data-od-drag-title="${esc(b.title || b.id)}">
        <div class="rcwrap"><img class="rcover" src="${b.cover}" loading="lazy">${b.video ? `<button class="rplay" data-bdvideo="${esc(b.id)}" title="看原视频">▶</button>` : ''}</div>
        <div class="rbody">
          <h4>${bdSrc(b) ? `<a class="tlinkh" href="${esc(bdSrc(b).href)}" target="_blank" rel="noopener" title="${esc(bdSrc(b).tip)}" onclick="event.stopPropagation()">${esc(b.title || '')}</a>` : esc(b.title || '')}</h4>
          <div class="rmeta">${state.bdCreator === '__all' ? `<b>${esc(b.source.creator || '')}</b> · ` : ''}${b.source.likes ? `♥ ${esc(String(b.source.likes).replace(/（.*$/, ''))}` : ''}${b.topic ? ` <span class="tp">${esc(b.topic.replace(/（.*$/, ''))}</span>` : ''}${b.source.published ? ` · ${esc(b.source.published)}` : ''}</div>
          <div class="rintro">${esc(intro(b))}</div>
          <div class="rtags">${b.rec && b.rec.recommend ? '<span class="rtag rec">★ 推荐转选题</span>' : ''}${(b.topics_made || []).length ? `<span class="rtag made">已转选题 ${b.topics_made.length} 张</span>` : ''}${b.fit ? `<span class="fitv ${FITV[b.fit.verdict] || 'none'}">${esc(b.fit.verdict || '')}</span>` : ''}${b.kind === 'imported' ? '<span class="rtag src">航海资料站</span>' : `<span class="rtag src">${esc(b.id)}</span>`}</div>
        </div>
        <div class="rgo-col"><button class="btn primary sm rgo" data-totopic="${esc(b.id)}">→ 转选题</button><a class="btn sm" data-report href="${b.report || `/files/breakdown/${encodeURIComponent(b.id)}/report.html`}" target="_blank" onclick="event.stopPropagation()">📄 报告</a></div>
      </div>`;
    list = `<div class="bdsplit">
      <aside class="bdnames"><button data-creator="__all" class="${state.bdCreator === '__all' ? 'on' : ''}"><span>全部博主</span><i>${arr.length}</i></button>${names.map(([c, ys]) => `<button data-creator="${esc(c)}" class="${c === state.bdCreator ? 'on' : ''}"><span>${esc(c)}</span><i>${ys.length}</i></button>`).join('')}</aside>
      <section class="bdrows"><h2 class="sec">${state.bdCreator === '__all' ? '全部博主' : esc(state.bdCreator)} <span class="k">${xs.length} 条${state.bdCreator === '__all' ? '' : ' · ' + esc((xs[0] && xs[0].source.platform) || '')}</span></h2>${xs.map(row).join('')}</section>
    </div>`;
    if (!names.length) list = '';
  } else if (state.bdSmall) {
    // 小卡片视图（12-09，方案 3 原比例瀑布流）：只放封面、标题、元数据和标签；点卡片看大卡
    const lk = (b) => { const m = String(b.source.likes || '').match(/点赞\s*([\d.]+万?)/); return m ? m[1] : (/^\d/.test(String(b.source.likes || '')) ? String(b.source.likes).replace(/（.*$/, '') : ''); };
    const sm = (b) => `<div class="bdm" data-rep="${esc(b.id)}" draggable="true" data-od-drag-kind="breakdown" data-od-drag-id="${esc(b.id)}" data-od-drag-title="${esc(b.title || b.id)}"><div class="bdm-im"><img src="${b.cover}" loading="lazy">${b.video ? `<button class="bdm-play" data-bdvideo="${esc(b.id)}" title="看原视频">▶</button>` : ''}
        <button class="ib fav bdm-fav ${b.fav ? 'on' : ''}" data-fav="${esc(b.id)}" title="${b.fav ? '取消收藏' : '收藏'}">${ICON.heart}</button>
        <div class="bdm-tl">${b.cover ? `<a class="ib" href="${b.cover}" download="${esc(bdCoverName(b))}" title="下载封面图" onclick="event.stopPropagation()">${ICON.download}</a>` : ''}${b.cover ? `<button class="ib" data-copycover="${esc(b.cover)}" title="复制封面图链接">${ICON.link}</button>` : ''}</div><div class="bdm-cvops"><button class="ib" data-arch="${esc(b.id)}" title="${b.archived ? '取消归档' : '归档'}">${b.archived ? ICON.unarchive : ICON.archive}</button><button class="ib del" data-del="${esc(b.id)}" title="删除">${ICON.trash}</button></div></div>
      <div class="bdm-bd"><div class="bdm-t">${bdSrc(b) ? `<a class="tlinkh" href="${esc(bdSrc(b).href)}" target="_blank" rel="noopener" title="${esc(bdSrc(b).tip)}" onclick="event.stopPropagation()">${esc(b.title || '')}</a>` : esc(b.title || '')}</div><div class="bdm-m">${esc(b.source.creator || '')} · ${esc(b.source.platform || '')}${lk(b) ? ` · ♥ ${esc(lk(b))}` : ''}</div>
      <div class="bdm-tags">${b.fetching ? `<span class="bdm-q ${b.fetching.startsWith('下载失败') ? 'err' : ''}">${esc(b.fetching === '下载中' ? '视频下载中…' : b.fetching)}</span>` : ''}${b.monitor ? '<span class="bdm-mon">🆕 监控新帖</span>' : ''}${b.from_collect ? '<span class="bdm-mon col">📥 来自采集</span>' : ''}${b.from_wb ? '<span class="bdm-mon wb">来自 WorkBuddy</span>' : ''}${b.rec && b.rec.recommend ? '<span class="bdm-rec">★ 推荐转选题</span>' : ''}${(b.topics_made || []).length ? `<span class="bdm-made">已转 ${b.topics_made.length}</span>` : ''}${b.fit ? `<span class="bdm-vd ${FITV[b.fit.verdict] || 'none'}">${esc(b.fit.verdict || '')}</span>` : ''}</div>
      <div class="bdm-acts"><button class="bdm-go" data-totopic="${esc(b.id)}">→ 转选题</button>${bdBdBtn(b, 'bdm-go alt')}</div></div></div>`;
    // 按行从左到右排：每张放进当前最矮的一列（高度按原片比例估算），保证「最近拆的在前」从左往右读
    const ncol = Math.max(2, Math.floor(((body.clientWidth || 1200) + 14) / 214));
    const ratio = (b) => { const [w, h] = b.dims || []; if (w && h) return h / w; const m = String(b.source.aspect || '').match(/(\d+)x(\d+)/); return m ? +m[2] / +m[1] : 4 / 3; };
    const cols = Array.from({ length: ncol }, () => ({ h: 0, xs: [] }));
    arr.forEach((b) => { const c = cols.reduce((m, x) => (x.h < m.h - 1 ? x : m), cols[0]); c.xs.push(b); c.h += ratio(b) + 0.45; });
    list = `<div class="bdmason" style="grid-template-columns:repeat(${ncol},1fr)">${cols.map((c) => `<div class="bdmcol">${c.xs.map(sm).join('')}</div>`).join('')}</div>`;
    if (!renderBreakdowns._rz) { renderBreakdowns._rz = 1; let t; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => { if (state.tab === 'breakdowns' && state.bdSmall && !state.bdGroup) renderBreakdowns(); }, 250); }); }
  } else list = `<div class="bdgrid">${arr.map(card).join('')}</div>`;
  const cnt = (f) => LIB.breakdowns.filter((b) => f(b) && !b.archived).length;
  const TABS = [['全部', ''], ['收藏', cnt((b) => b.fav)], ['推荐转选题', cnt((b) => b.rec && b.rec.recommend)], ['监控新帖', cnt((b) => b.monitor)], ['适合对标', ''], ['已归档', LIB.breakdowns.filter((b) => b.archived).length]];
  const MORE = ['只学形式', '不建议', '未检测'];
  body.innerHTML = `<div class="bdbar">
      <div class="bdtabs" id="bdFit">${TABS.map(([x, n]) => `<button data-v="${x}" class="${state.bdFit === x ? 'on' : ''}">${x}${n !== '' ? `<i>${n}</i>` : ''}</button>`).join('')}
        <select id="bdFitMore" class="${MORE.includes(state.bdFit) ? 'on' : ''}" title="按对标检测结论筛"><option value="">更多筛选</option>${MORE.map((x) => `<option ${state.bdFit === x ? 'selected' : ''}>${x}</option>`).join('')}</select>
        <div class="bdview bdmedia" id="bdMedia">${[['全部', '全部'], ['video', '视频'], ['image', '图文'], ['unknown', '未标类型']].map(([v, n]) => { const c = v === '全部' ? '' : LIB.breakdowns.filter((b) => !b.archived && (b.media || 'unknown') === v).length; return v === 'unknown' && !c ? '' : `<button data-v="${v}" class="${(state.bdMedia || '全部') === v ? 'on' : ''}" ${v === 'unknown' ? 'title="航海资料站导入的帖子没有记录是视频还是图文"' : ''}>${n}${c !== '' ? ` <i>${c}</i>` : ''}</button>`; }).join('')}</div></div>
      <div class="bdtools">
        <div class="bdview" id="bdGroup"><button data-v="s" class="${!state.bdGroup && state.bdSmall ? 'on' : ''}">小卡片</button><button data-v="b" class="${!state.bdGroup && !state.bdSmall ? 'on' : ''}">大卡片</button><button data-v="g" class="${state.bdGroup ? 'on' : ''}">按博主</button></div>
        <select id="bdSort" title="排序"><option value="added">最近拆的在前</option><option value="likes">点赞多的在前</option><option value="title">按标题</option></select>
        <button class="tb ${state.bdSel ? 'on' : ''}" id="bdSelBtn">${ICON.check}${state.bdSel ? '退出多选' : '多选'}</button>
        <button class="tb" id="bdRefresh" title="重新读取对标库并按 recommend.py 的规则重新打分">${ICON.refresh}重新计算推荐</button>
        ${LIB.wbsync ? `<button class="tb" id="bdWb" title="把 WorkBuddy 素材库里新下好的视频并进对标库（平时每天自动同步一次）">${ICON.refresh}同步 WorkBuddy</button>` : ''}
        <span class="bdcount">${state.bdFit !== '全部' || (state.bdMedia && state.bdMedia !== '全部') ? `筛出 ${arr.length} 条 / ` : ''}共 ${LIB.breakdowns.length} 条 · ${creators.length} 位博主</span>
        <input type="search" id="bdQ" placeholder="搜标题、博主、题材" value="${esc(state.bdQ)}">
        <button class="tb pri" id="bdMon">${ICON.users}对标账号监控</button>
      </div></div>
    ${LIB.breakdowns.length && !('rec' in LIB.breakdowns[0]) ? '<div class="banner err big" style="margin:0 0 14px">工作台还在用旧版本：推荐转选题、转选题、解析文本这些新功能要<b>关掉工作台再重新打开</b>才会生效。</div>' : ''}
    ${list || '<p style="color:var(--soft)">没有符合的拆解。</p>'}`;
  $('#bdSort').value = state.bdSort;
  body.dataset.bd = 'b';
  $$('[data-cover]', body).forEach((x) => x.onclick = () => coverDialog(LIB.breakdowns.find((b) => b.id === x.dataset.cover)));
  $$('[data-bdvideo]', body).forEach((x) => x.onclick = (e) => { e.stopPropagation(); bdVideoDialog(LIB.breakdowns.find((b) => b.id === x.dataset.bdvideo)); });
  $$('[data-bdai]', body).forEach((x) => x.onclick = (e) => { e.stopPropagation(); const b = LIB.breakdowns.find((y) => y.id === x.dataset.bdai); if (x.dataset.aiact === 'download') bdAIRun(b, 'download', { teardown: false }, x); else bdAIPanel(b); });
  $$('[data-totopic]', body).forEach((x) => x.onclick = (e) => { e.stopPropagation(); bdToTopic(LIB.breakdowns.find((b) => b.id === x.dataset.totopic)); });
  bdBindManage(body);
  $$('[data-creator]', body).forEach((x) => x.onclick = () => { state.bdCreator = x.dataset.creator; renderBreakdowns(); $('#bdBody').scrollIntoView({ block: 'start' }); });
  $$('[data-open]', body).forEach((x) => x.onclick = () => {
    const b = LIB.breakdowns.find((y) => y.id === x.dataset.open); if (!b) return;
    window.__odOpenBid = b.id;
    const box = modal(`<div class="row" style="justify-content:flex-end;margin-bottom:8px"><button class="btn" onclick="closeModal()">关闭</button></div><div id="bdBigOne" data-bd="b">${card(b)}</div>`);
    box.style.width = 'min(1100px, 96vw)';
    $$('[data-cover]', box).forEach((y) => y.onclick = () => coverDialog(b));
    $$('[data-totopic]', box).forEach((y) => y.onclick = () => bdToTopic(b));
    $$('[data-bdvideo]', box).forEach((y) => y.onclick = () => bdVideoDialog(b));
    bdBindManage(box, true); bdBindBreak(box);
  });
  bdBindBreak(body);
  $$('[data-rep]', body).forEach((x) => x.onclick = () => bdReportDialog(LIB.breakdowns.find((y) => y.id === x.dataset.rep)));
  $$('#bdMedia button').forEach((b) => b.onclick = () => { state.bdMedia = b.dataset.v; state.bdCreator = ''; try { localStorage.setItem('od-bdmedia', b.dataset.v); } catch {} renderBreakdowns(); });
  $$('#bdGroup button').forEach((b) => b.onclick = () => { state.bdGroup = b.dataset.v === 'g'; state.bdSmall = b.dataset.v === 's'; try { localStorage.setItem('od-bdview2', b.dataset.v); } catch {} renderBreakdowns(); });
  $$('#bdFit > button').forEach((b) => b.onclick = () => { state.bdFit = b.dataset.v; state.bdCreator = ''; renderBreakdowns(); });
  $('#bdFitMore').onchange = (e) => { state.bdFit = e.target.value || '全部'; state.bdCreator = ''; renderBreakdowns(); };
  $('#bdSort').onchange = (e) => { state.bdSort = e.target.value; renderBreakdowns(); };
  $('#bdMon').onclick = () => monitorDialog();
  if (!arr.length && LIB.breakdowns.length) {   // 12-09 筛选后一条都没有：给一个醒目的横幅和「回到全部」，别让页面看着像坏了
    const bar = $('.bdbar', body); const tip = document.createElement('div'); tip.className = 'banner warn big'; tip.style.margin = '16px 0';
    tip.innerHTML = `当前筛选下没有内容${state.bdMedia && state.bdMedia !== '全部' ? `（「${state.bdMedia === 'image' ? '图文' : state.bdMedia === 'video' ? '视频' : '未标类型'}」0 条）` : ''}。 <button class="btn sm primary" id="bdReset">回到全部</button>`;
    if (bar) bar.after(tip);
    $('#bdReset', tip).onclick = () => { state.bdMedia = '全部'; state.bdFit = '全部'; state.bdQ = ''; try { localStorage.setItem('od-bdmedia', '全部'); } catch {} renderBreakdowns(); };
  }
  if ($('#bdWb')) $('#bdWb').onclick = async (e) => { const x = e.currentTarget; x.disabled = true; x.textContent = '同步中…';
    try { const r = await api('/api/wbsync', {});
      if (r.ok === false) throw new Error(r.error || '同步失败');
      const n = (r.new || []).length, u = (r.updated || []).length;
      LIB = await api('/api/library'); renderBreakdowns();
      const b = $('#bdWb'); if (b) { b.textContent = n || u ? `✓ 新增 ${n} 条${u ? ` · 补全 ${u} 条` : ''}` : '✓ 没有新视频'; b.classList.add('copied'); b.disabled = true;
        setTimeout(() => { const y = $('#bdWb'); if (y) { y.innerHTML = `${ICON.refresh}同步 WorkBuddy`; y.classList.remove('copied'); y.disabled = false; } }, 4000); }
      if ((r.errors || []).length) toast(`有 ${r.errors.length} 条没同步成：${r.errors[0]}`, true); }
    catch (er) { toast(er.message, true); x.disabled = false; x.innerHTML = `${ICON.refresh}同步 WorkBuddy`; } };
  $('#bdSelBtn').onclick = () => { state.bdSel = state.bdSel ? null : new Set(); renderBreakdowns(); };
  if (state.bdSel) bdSelectMode(body, arr);
  $('#bdRefresh').onclick = async (e) => { e.target.disabled = true; e.target.textContent = '正在计算…'; LIB = await api('/api/library'); renderBreakdowns(); toast(LIB.breakdowns.length && !('rec' in LIB.breakdowns[0]) ? '工作台还没重启，推荐功能还没生效' : `已重新计算：推荐 ${LIB.breakdowns.filter((b) => b.rec && b.rec.recommend).length} 条`, !('rec' in (LIB.breakdowns[0] || {}))); };
  $('#bdQ').oninput = (e) => { state.bdQ = e.target.value; clearTimeout(renderBreakdowns._t); renderBreakdowns._t = setTimeout(() => { renderBreakdowns(); const i = $('#bdQ'); i.focus(); i.setSelectionRange(i.value.length, i.value.length); }, 300); };
}

async function monitorDialog() {
  // 对标账号监控（12-09）：贴主页链接 → 解析 → 加入；开关「自动监控」「自动下载视频」；新帖子元数据自动进对标库
  const PL = { xhs: '小红书', bilibili: 'B站', douyin: '抖音' };
  let S = await api('/api/monitor'), parsed = null, timer = null, xhsChk = null;
  window.MON_CFG = S.config;
  const box = modal('<div id="monBody"></div>');
  box.style.width = 'min(980px, 96vw)';
  const draw = () => {
    const A = S.accounts || [], R = (S.runs || [])[0];
    $('#monBody', box).innerHTML = `<div class="row" style="justify-content:space-between;align-items:center;margin-bottom:12px"><h2 style="margin:0">👤 对标账号监控</h2><button class="btn sm" onclick="closeModal()">关闭</button></div>
      <div class="monadd"><input type="text" id="monUrl" placeholder="贴博主主页链接：小红书 xiaohongshu.com/user/profile/…（要带 xsec_token）或 B站 space.bilibili.com/…">
        <button class="btn primary" id="monParse">解析</button></div>
      ${parsed ? `<div class="monparsed"><div class="mpav">${parsed.avatar ? `<img src="${esc(parsed.avatar)}" referrerpolicy="no-referrer">` : esc((parsed.name || '?')[0])}</div>
        <div style="flex:1;min-width:0"><div class="row" style="gap:8px;align-items:center"><span class="monpl ${parsed.platform}">${esc(parsed.platform_cn)}</span><input type="text" id="monName" value="${esc(parsed.name)}" placeholder="昵称没解析到，手动填一下" style="max-width:260px"></div>
          <div class="k" style="margin-top:4px">ID ${esc(parsed.user_id)}${parsed.followers != null ? ` · 粉丝 ${parsed.followers}` : ''}${parsed.note ? ` · ${esc(parsed.note)}` : ''}</div></div>
        <label class="ck"><input type="checkbox" id="monF"> 自动下载视频</label>
        ${parsed.exists ? '<span class="banner warn">已经在列表里了</span>' : '<button class="btn primary" id="monAdd">确认加入监控</button>'}</div>` : ''}
      <div class="monbar"><span><b>${A.filter((a) => a.monitor).length}</b> 个账号在监控 · 每 <input type="number" id="monInt" min="1" value="${S.config.interval_hours}" style="width:54px"> 小时检查一次（工作台开着时自动跑）${S.next ? ` · 下次约 ${esc(S.next)}` : ''}</span>
        <span class="row" style="gap:8px"><button class="btn sm primary" id="monRunAll" ${S.running ? 'disabled' : ''}>${S.running ? `正在检查${S.current ? '：' + esc(S.current) : ''}…` : '↻ 全部检查一遍'}</button></span></div>
      <div class="monxhs ${S.config.xhs_use_mcp ? 'on' : ''}"><label class="msw"><input type="checkbox" id="monMcp" ${S.config.xhs_use_mcp ? 'checked' : ''}><i></i></label>
        <div style="flex:1;min-width:0"><b>小红书用登录态（BitBrowser + xiaohongshu-mcp）</b><div class="k">打开后拿到每条笔记自己的访问参数，小红书视频才能自动下载；要先开着 BitBrowser 并在里面登录小红书。关着时只能匿名拿标题和数据。</div></div>
        <button class="btn sm" id="monMcpChk">检查连接</button></div>
      ${xhsChk ? `<div class="banner ${xhsChk.ok ? 'ok' : 'warn'} big">${xhsChk.ok ? '✓ 小红书登录态可用，可以打开小红书账号的「自动下载视频」了' : '✗ 小红书登录态不可用：' + esc(xhsChk.msg)}</div>` : ''}
      ${S.running ? `<div class="banner run big">正在检查${S.current ? `「${esc(S.current)}」` : ''}，新帖子会直接进对标库。可以关掉这个窗口，不影响。</div>` : R ? `<div class="banner ${R.accounts.some((x) => x.error) ? 'warn' : 'ok'} big">上次检查 ${esc(R.at)}：新帖子 ${R.new} 条${R.fetched ? ` · 下载视频 ${R.fetched} 个` : ''}${R.accounts.filter((x) => x.error).map((x) => `<br>「${esc(x.name)}」没查成：${esc(x.error)}`).join('')}</div>` : ''}
      <table class="montab"><thead><tr><th>账号</th><th>平台</th><th>自动监控</th><th>自动下载视频</th><th>上次检查</th><th></th></tr></thead><tbody>
      ${A.map((a) => `<tr><td><a class="monname" href="${esc(a.profile_url)}" target="_blank" title="打开主页">${esc(a.name)} <span>↗</span></a><button class="ib monren" data-monren="${a.id}" title="改昵称">${ICON.pen}</button><div class="k">${esc(a.user_id)}</div>${a.last_error ? `<div class="monerr">${esc(a.last_error)}</div>` : ''}</td>
        <td><span class="monpl ${a.platform}">${PL[a.platform] || esc(a.platform)}</span></td>
        <td><label class="msw"><input type="checkbox" data-mon="${a.id}" data-k="monitor" ${a.monitor ? 'checked' : ''}><i></i></label></td>
        <td><label class="msw"><input type="checkbox" data-mon="${a.id}" data-k="auto_fetch" ${a.auto_fetch ? 'checked' : ''}><i></i></label></td>
        <td class="k">${a.last_checked ? esc(a.last_checked.slice(5, 16)) + (a.last_new ? ` · 新 ${a.last_new}` : '') : '还没查过'}</td>
        <td><div class="row" style="gap:4px;justify-content:flex-end;flex-wrap:nowrap"><button class="btn sm" data-monrun="${a.id}" ${S.running ? 'disabled' : ''}>立即检查</button><button class="btn sm ghost danger" data-mondel="${a.id}" title="移出监控（已入库的帖子不删）">✕</button></div></td></tr>`).join('') || '<tr><td colspan="6" class="k" style="padding:18px;text-align:center">还没有对标账号。在上面贴主页链接加一个。</td></tr>'}
      </tbody></table>
      <div class="k" style="margin-top:10px">新帖子只抓元数据（标题、封面、数据、简介）进对标库，带「🆕 监控新帖」标签。「自动下载视频」打开时会顺便把视频下到 _inbox/对标视频/，等对标拆解 Skill 来拆；一般关着，想拆哪条再下。小红书优先走本机 xiaohongshu-mcp（要开着 BitBrowser 并登录小红书），不可用时只能匿名拿元数据。</div>`;
    bind();
  };
  const refresh = async () => { S = await api('/api/monitor'); draw();
    clearTimeout(timer); if (S.running && document.body.contains(box)) timer = setTimeout(async () => { await refresh(); if (!S.running) { LIB = await api('/api/library'); renderBreakdowns(); } }, 4000); };
  const bind = () => {
    const go = async () => { const u = $('#monUrl', box).value.trim(); if (!u) return toast('先贴主页链接', true);
      const b = $('#monParse', box); b.disabled = true; b.textContent = '解析中…';
      try { parsed = await api('/api/monitor/resolve', { url: u }); draw(); } catch (er) { toast(er.message, true); b.disabled = false; b.textContent = '解析'; } };
    $('#monParse', box).onclick = go; $('#monUrl', box).onkeydown = (e) => { if (e.key === 'Enter') go(); };
    const add = $('#monAdd', box);
    if (add) add.onclick = async () => { add.disabled = true;
      try { const a = await api('/api/monitor/accounts', { ...parsed, name: $('#monName', box).value, auto_fetch: $('#monF', box).checked, monitor: true });
        parsed = null; toast(`已加入：${a.name}，正在拉它最近的帖子`); try { await api('/api/monitor/run', { id: a.id }); } catch (er) { toast(er.message, true); } await refresh(); }
      catch (er) { toast(er.message, true); add.disabled = false; } };
    $$('[data-mon]', box).forEach((x) => x.onchange = async () => { try { await api(`/api/monitor/accounts/${x.dataset.mon}`, { [x.dataset.k]: x.checked }); S = await api('/api/monitor'); } catch (er) { toast(er.message, true); } });
    $$('[data-monrun]', box).forEach((x) => x.onclick = async () => { try { await api('/api/monitor/run', { id: x.dataset.monrun }); } catch (er) { toast(er.message, true); } await refresh(); });
    $$('[data-monren]', box).forEach((x) => x.onclick = async () => { const a = S.accounts.find((y) => y.id === x.dataset.monren);
      const nm = await odInput('修改账号昵称', '昵称', a.name); if (!nm || !nm.trim() || nm.trim() === a.name) return;
      try { await api(`/api/monitor/accounts/${a.id}`, { name: nm.trim() }); toast('昵称已改，之后进对标库的帖子用新昵称'); await refresh(); } catch (er) { toast(er.message, true); } });
    $$('[data-mondel]', box).forEach((x) => x.onclick = async () => { const a = S.accounts.find((y) => y.id === x.dataset.mondel); if (!await odConfirm('停止监控账号？', `「${a.name}」将从监控列表移除。已收录的帖子会保留在对标库。`, '停止监控')) return; await api(`/api/monitor/accounts/${a.id}/delete`, {}); if (parsed && parsed.platform === a.platform && parsed.user_id === a.user_id) parsed.exists = false; await refresh(); });
    $('#monMcp', box).onchange = async (e) => { S.config = await api('/api/monitor/config', { xhs_use_mcp: e.target.checked }); xhsChk = null; window.MON_CFG = S.config;
      if (e.target.checked) { xhsChk = { ok: false, msg: '检查中…' }; draw(); try { xhsChk = await api('/api/monitor/xhs-check'); } catch (er) { xhsChk = { ok: false, msg: er.message }; } }
      draw(); };
    $('#monMcpChk', box).onclick = async (e) => { e.target.disabled = true; e.target.textContent = '检查中…';
      try { xhsChk = await api('/api/monitor/xhs-check'); } catch (er) { xhsChk = { ok: false, msg: er.message }; } draw(); };
    $('#monRunAll', box).onclick = async () => { try { await api('/api/monitor/run', {}); } catch (er) { toast(er.message, true); } await refresh(); };
    $('#monInt', box).onchange = async (e) => { S.config = await api('/api/monitor/config', { interval_hours: e.target.value }); toast(`改成每 ${S.config.interval_hours} 小时检查一次`); };
  };
  draw(); if (S.running) refresh();
}

function bdSelectMode(body, arr) {
  // 多选（12-09）：点卡片 = 勾选；底部操作条批量归档 / 删除 / 复制链接 / 排队拆解
  const S = state.bdSel; const ids = new Set(arr.map((b) => b.id));
  [...S].forEach((id) => { if (!ids.has(id)) S.delete(id); });
  const cards = [...$$('.bdm[data-rep]', body).map((el) => [el, el.dataset.rep]), ...$$('.bdrow[data-open]', body).map((el) => [el, el.dataset.open]),
    ...$$('.bdc', body).map((el) => [el, (el.querySelector('[data-cover]') || {}).dataset ? el.querySelector('[data-cover]').dataset.cover : ''])].filter((x) => x[1]);
  body.classList.add('bdselmode');
  const paint = () => { cards.forEach(([el, id]) => el.classList.toggle('sel', S.has(id))); bar.querySelector('b').textContent = S.size; $$('button[data-need]', bar).forEach((x) => x.disabled = !S.size); };
  cards.forEach(([el, id]) => {
    const ck = document.createElement('span'); ck.className = 'selck'; ck.textContent = '✓'; el.prepend(ck);
    el.addEventListener('click', (e) => { e.preventDefault(); e.stopPropagation(); S.has(id) ? S.delete(id) : S.add(id); paint(); }, true);
  });
  const arch = state.bdFit === '已归档';
  const bar = document.createElement('div'); bar.className = 'selbar';
  bar.innerHTML = `<span>已选 <b>0</b> 条</span><button class="btn sm" data-a="all">全选这一页（${cards.length}）</button><button class="btn sm" data-a="none">清空</button><span class="selbar-sep" aria-hidden="true"></span>
    <button class="btn sm" data-need data-a="copy">🔗 复制链接</button><button class="btn sm" data-need data-a="queue">🤖 批量 AI 拆解</button>
    <button class="btn sm" data-need data-a="arch">${arch ? '↩︎ 取消归档' : '🗄 归档'}</button><button class="btn sm danger" data-need data-a="del">🗑 删除</button><button class="btn sm" data-a="exit">退出多选</button>`;
  body.appendChild(bar);
  const pick = () => LIB.breakdowns.filter((b) => S.has(b.id));
  const runAll = async (label, fn, xs = pick()) => { let ok = 0, bad = [];
    for (const b of xs) { try { await fn(b); ok++; } catch (er) { bad.push(`${b.title || b.id}：${er.message}`); } }
    S.clear(); LIB = await api('/api/library'); renderBreakdowns();
    toast(`${label} ${ok} 条${bad.length ? `，${bad.length} 条失败：${bad[0]}` : ''}`, !!bad.length); };
  bar.onclick = async (e) => { const a = e.target.dataset && e.target.dataset.a; if (!a) return;
    if (a === 'all') { cards.forEach(([, id]) => S.add(id)); paint(); }
    else if (a === 'none') { S.clear(); paint(); }
    else if (a === 'exit') { state.bdSel = null; renderBreakdowns(); }
    else if (a === 'copy') { const us = pick().map((b) => b.source.url).filter(Boolean);
      try { await navigator.clipboard.writeText(us.join('\n')); toast(`已复制 ${us.length} 条链接（一行一条）${us.length < S.size ? `，${S.size - us.length} 条没有链接` : ''}`); } catch { toast('复制失败', true); } }
    else if (a === 'queue') { const xs = pick(); let n = 0;   // 12-10：没视频的先下载再拆，有视频的直接出 AI 报告
      for (const b of xs) { try {
        if (b.kind === 'imported' && !b.video && (b.media || 'video') === 'video' && b.source.url) await api(`/api/breakdowns/${encodeURIComponent(b.id)}/download`, { teardown: true });
        else await api(`/api/breakdowns/${encodeURIComponent(b.id)}/teardown`, {});
        n++; } catch (er) { } }
      toast(`已排队 ${n} 条（下载 + AI 拆解），进度看右下角`); jobDock(); }
    else if (a === 'arch') await runAll(arch ? '已取消归档' : '已归档', (b) => api(`/api/breakdowns/${encodeURIComponent(b.id)}/archive`, { archived: !arch }));
    else if (a === 'del') {
      const xs = pick();
      const titles = xs.slice(0, 8).map(b => b.title || b.id).join('\n');
      const extra = xs.length > 8 ? `\n还有 ${xs.length - 8} 条` : '';
      if (!await odConfirm(`删除选中的 ${xs.length} 条对标？`,
        `文件将移入 breakdown/_trash/，可以手动恢复。已收录的素材不受影响。\n\n${titles}${extra}`,
        '删除对标', {danger:true})) return;
      await runAll('已删除', b => api(`/api/breakdowns/${encodeURIComponent(b.id)}/delete`, {}), xs);
    }
  };
  paint();
}

const ICON = (() => { const sv = (d) => `<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  return { pen: sv('<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>'),
    check: sv('<rect x="3" y="3" width="18" height="18" rx="3"/><path d="m8 12 3 3 5-6"/>'),
    refresh: sv('<path d="M21 12a9 9 0 1 1-2.64-6.36"/><path d="M21 3v6h-6"/>'),
    users: sv('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7"/><path d="M18 14.5a6.5 6.5 0 0 1 3.5 5.5"/>'),
    download: sv('<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>'),
    link: sv('<path d="M10 13a5 5 0 0 0 7.07 0l3-3a5 5 0 0 0-7.07-7.07l-1.5 1.5"/><path d="M14 11a5 5 0 0 0-7.07 0l-3 3a5 5 0 0 0 7.07 7.07l1.5-1.5"/>'),
    heart: sv('<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/>'),
    video: sv('<rect x="2" y="5" width="15" height="14" rx="2"/><path d="m17 10 5-3v10l-5-3"/>'),
    archive: sv('<rect x="2" y="3" width="20" height="5" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/><path d="M10 12h4"/>'),
    unarchive: sv('<rect x="2" y="3" width="20" height="5" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/><path d="m9 15 3-3 3 3"/><path d="M12 12v6"/>'),
    trash: sv('<path d="M3 6h18"/><path d="M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/>') }; })();

// 标题链接（12-09）：小红书裸链接（没有 xsec_token）网页版常打不开 → 有采集到的完整链接就用它，否则跳小红书搜索这条标题
function bdSrc(b) {
  const u = (b.source && b.source.url) || '', plat = (b.source && b.source.platform) || '';
  const isXhs = /xiaohongshu\.com|xhslink\.com/.test(u) || (!u && /小红书/.test(plat));
  if (!isXhs) return u ? { href: u, tip: `打开原文（${plat || '原平台'}）` } : null;
  const full = [u, b.collect && b.collect.url].find((x) => x && (/xsec_token=/.test(x) || /xhslink\.com/.test(x)));
  if (full) return { href: full, tip: '打开小红书原文' };
  const kw = String(b.title || '').replace(/[\u{1F000}-\u{1FFFF}\u{2600}-\u{27BF}]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 40);
  if (!kw) return u ? { href: u, tip: '打开小红书原文（可能打不开）' } : null;
  return { href: `https://www.xiaohongshu.com/search_result?keyword=${encodeURIComponent(kw)}&source=web_search_result_notes`, tip: '在小红书搜索这条标题（原链接缺少访问参数，直接打开常失效）' };
}

function bdCoverName(b) {
  const ext = ((String(b.cover || '').split('?')[0].match(/\.(jpe?g|png|webp|gif)$/i) || [])[1] || 'jpg').toLowerCase();
  const nm = `${b.source.creator || ''}-${b.title || b.id}`.replace(/[\\/:*?"<>|#&'\s]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 60);
  return `${nm || b.id}-封面.${ext}`;
}

function S_MCP_ON() { return !!(window.MON_CFG && window.MON_CFG.xhs_use_mcp); }
function bdBdBtn(b, cls) {
  // 12-10：拆解不再去 Claude 对话。没有视频的先「下载视频」（小红书 / 抖音 / B站都行），有了就「🤖 AI 拆解」打开面板：AI 报告、对标检测、深度拆解、入素材库
  if (b.fetching === '下载中') return `<button class="${cls}" disabled>下载中…</button>`;
  const isVideo = (b.media || 'video') === 'video';
  if (b.kind === 'imported' && !b.video && isVideo && b.source.url) return `<button class="${cls}" data-bdai="${esc(b.id)}" data-aiact="download">⬇ 下载视频</button>`;
  return `<button class="${cls}" data-bdai="${esc(b.id)}">🤖 AI 拆解${b.ai_report || b.deep_ai ? ' ✓' : ''}</button>`;
}

function bdCmd(ids) {
  // 发给任何 agent 都看得懂：第一行给 Skill 认，后面写清在哪、看什么、按什么步骤拆
  const ROOT = (window.APP_CFG && window.APP_CFG.data_root) || '';
  const rows = ids.map((id) => { const b = (LIB.breakdowns || []).find((x) => x.id === id) || { source: {} };
    return `- ${id}：《${b.title || ''}》${b.source.creator ? ' · ' + b.source.creator : ''}${b.source.platform ? ' · ' + b.source.platform : ''}${b.video ? `\n  视频：${decodeURIComponent(String(b.video).replace(/^\/files\//, ''))}` : ''}${b.source.url ? `\n  链接：${b.source.url}` : ''}`; }).join('\n');
  return `拆对标库 ${ids.join(' ')}

数据目录：${ROOT}
要拆的条目（${ids.length} 条）：
${rows}
条目的完整信息：在程序目录下运行 python3 workbench/monitor.py show ${ids.join(' ')}
拆解步骤和结果放哪：按数据目录里的 breakdown/对标拆解指南-给其他agent.md 做（数据格式看 breakdown/SCHEMA.md），结果写进数据目录的 breakdown/dbsN/。`;
}

function bdBindBreak(root) {
  $$('[data-copycover]', root).forEach((x) => x.onclick = async (e) => { e.stopPropagation();
    const u = new URL(x.dataset.copycover, location.origin).href;
    try { await navigator.clipboard.writeText(u); x.classList.add('copied'); toast('已复制封面图链接'); setTimeout(() => x.classList.remove('copied'), 1500); } catch { toast('复制失败：' + u, true); } });
  $$('[data-fav]', root).forEach((x) => x.onclick = async (e) => { e.stopPropagation();
    const b = LIB.breakdowns.find((y) => y.id === x.dataset.fav); if (!b) return;
    try { const r = await api(`/api/breakdowns/${encodeURIComponent(b.id)}/fav`, { fav: !b.fav }); b.fav = r.fav; x.classList.toggle('on', r.fav); x.title = r.fav ? '取消收藏' : '收藏'; toast(r.fav ? '已收藏，在「收藏」筛选里能找到' : '已取消收藏'); }
    catch (er) { toast(er.message, true); } });
  $$('[data-copyurl]', root).forEach((x) => x.onclick = async (e) => { e.stopPropagation();
    try { await navigator.clipboard.writeText(x.dataset.copyurl); if (x.querySelector('svg')) { x.classList.add('copied'); toast('已复制视频链接'); setTimeout(() => x.classList.remove('copied'), 1500); return; } const t = x.textContent; x.textContent = x.textContent.length > 2 ? '✓ 已复制' : '✓'; x.classList.add('copied'); setTimeout(() => { x.textContent = t; x.classList.remove('copied'); }, 1600); }
    catch { toast('复制失败：' + x.dataset.copyurl, true); } });
  $$('[data-bdcmd]', root).forEach((x) => x.onclick = async (e) => { e.stopPropagation();
    const cmd = bdCmd([x.dataset.bdcmd]);
    try { await navigator.clipboard.writeText(cmd); const t = x.textContent; x.textContent = '✓ 已复制'; x.classList.add('copied'); setTimeout(() => { x.textContent = t; x.classList.remove('copied'); }, 2200); }
    catch { toast('复制失败，指令是：' + cmd, true); } });
  $$('[data-bdfetch]', root).forEach((x) => x.onclick = async (e) => {
    e.stopPropagation(); x.disabled = true; x.textContent = '⬇ 下载中…';
    try { await api(`/api/breakdowns/${encodeURIComponent(x.dataset.bdfetch)}/fetch`, {});
      toast('开始下载，下好后卡片上会出现「复制拆解指令」'); const b = LIB.breakdowns.find((y) => y.id === x.dataset.bdfetch); if (b) b.fetching = '下载中';
      const poll = async () => { LIB = await api('/api/library'); const nb = LIB.breakdowns.find((y) => y.id === x.dataset.bdfetch);
        if (state.tab === 'breakdowns' && !$('#modal:not([hidden])')) renderBreakdowns();
        if (nb && nb.fetching === '下载中') setTimeout(poll, 8000); else if (nb && nb.fetching) toast(nb.fetching, true); };
      setTimeout(poll, 8000); }
    catch (er) { toast(er.message, true); x.disabled = false; x.textContent = '⬇ 下载视频'; } });
}

function bdReportDialog(b) {
  // 小卡片点开：直接看完整拆解报告（12-09）
  if (!b) return;
  window.__odOpenBid = b.id;
  const url = b.report || `/files/breakdown/${encodeURIComponent(b.id)}/report.html`;
  const box = modal(`<div class="row" style="justify-content:space-between;align-items:center;gap:12px;margin-bottom:10px"><div style="min-width:0"><h2 style="margin:0 0 2px">${esc(b.title)}</h2><div class="k">${esc(b.source.creator || '')} · ${esc(b.source.platform || '')} · ${esc(b.id)}</div></div>
    <div class="row" style="gap:8px;flex:none">${b.video ? '<button class="btn sm" data-v>▶ 看原视频</button>' : ''}<button class="btn primary sm" data-t>→ 转选题</button><a class="btn sm" href="${url}" target="_blank">↗ 新窗口打开</a><button class="btn sm" onclick="closeModal()">关闭</button></div></div>
    <iframe class="bdrep" src="${url}"></iframe>`);
  box.style.width = 'min(1200px, 96vw)';
  const v = box.querySelector('[data-v]'); if (v) v.onclick = () => bdVideoDialog(b);
  box.querySelector('[data-t]').onclick = () => bdToTopic(b);
}

function bdVideoDialog(b) {
  // 12-09：视频框按原片比例显示；下面一条时间轴标出段落 / 开头逐句 / 动效，点哪里跳到哪里
  const ROLE = { series_open: '系列开场', intro: '开场', recap: '往期回顾', hook: '钩子', pain: '痛点', concept: '概念', point: '要点', demo: '演示', bonus: '彩蛋', pitfall: '避坑', summary: '总结', cta: '引导', outro: '片尾', proof: '证据', case: '案例' };
  const mmss = (x) => { x = Math.round(+x || 0); return `${Math.floor(x / 60)}:${String(x % 60).padStart(2, '0')}`; };
  const secOf = (s) => { s = String(s || ''); let m = s.match(/(\d+):(\d{2})/); if (m) return +m[1] * 60 + +m[2]; m = s.match(/(\d+(?:\.\d+)?)\s*(?:s|秒|[–—-])/); return m ? +m[1] : null; };
  const [W0, H0, D0] = b.dims || [];
  const st = b.structure || [];
  let dur = +D0 || (st.length ? +st[st.length - 1].end : 0) || 0;
  const pts = [];
  st.forEach((x, i) => pts.push({ t: +x.start || 0, end: +x.end || 0, kind: 'seg', tag: '段落', label: x.label || ROLE[x.role] || x.role, text: x.summary || '', sub: x.deliverable || x.technique || '', i }));
  ((b.opening || {}).lines || []).forEach((x) => { const t = secOf(x.t); if (t != null) pts.push({ t, kind: 'open', tag: '开头', label: `「${x.text || ''}」`, text: x.does || '', sub: '' }); });
  (b.motion || []).forEach((x) => { const t = secOf(x.where); if (t != null) pts.push({ t, kind: 'motion', tag: '动效', label: x.name || '', text: x.how || '', sub: x.where || '' }); });
  pts.sort((a, c) => a.t - c.t || (a.kind === 'seg' ? -1 : 1));
  const strip = (s) => String(s || '').replace(/\*\*|==/g, '');
  const COLORS = ['#3F6B52', '#5B8A6F', '#DE7B5F', '#C9A227', '#6E8FB5', '#8F6BB5', '#B56B8F', '#7A8F5B', '#B5886B'];
  const ar = W0 && H0 ? `${W0} / ${H0}` : '16 / 9', portrait = W0 && H0 ? H0 > W0 : /9x16|3x4/.test(b.source.aspect || '');
  const box = modal(`<div class="row" style="justify-content:space-between;align-items:flex-start;gap:12px"><div><h2 style="margin:0 0 4px">${esc(b.title)}</h2><div class="k">${esc(b.source.creator || '')} · ${esc(b.source.platform || '')} · ${esc(b.id)}</div></div>
      <div class="row" style="gap:8px">${b.report ? `<a class="btn sm" href="${b.report}" target="_blank">📄 完整报告</a>` : ''}${b.wb_report ? `<a class="btn sm" href="${b.wb_report}" target="_blank">WorkBuddy 报告</a>` : ''}<button class="btn sm" onclick="closeModal()">关闭</button></div></div>
    <div class="bdvwrap ${portrait ? 'v' : 'h'}">
      <div class="bdvleft" style="width:min(100%, calc(${portrait ? 70 : 60}vh * ${W0 && H0 ? W0 / H0 : 16 / 9}))"><div class="bdvframe" style="aspect-ratio:${ar}"><video src="${b.video}" controls autoplay playsinline preload="metadata"></video></div>
        <div class="bdtl" title="点时间轴跳转"><div class="bdtl-segs">${st.map((x, i) => `<span data-seek="${+x.start || 0}" style="flex:${Math.max((+x.end || 0) - (+x.start || 0), 0.3)};background:${COLORS[i % COLORS.length]}" title="${esc(mmss(x.start))} ${esc(x.label || ROLE[x.role] || x.role)}：${esc(strip(x.summary))}">${esc(x.label || ROLE[x.role] || x.role)}</span>`).join('') || '<span style="flex:1;background:var(--sunk)"></span>'}</div>
          <div class="bdtl-marks"></div><div class="bdtl-head"></div></div>
        <div class="bdtl-legend"><span><i class="mk open"></i>开头逐句</span><span><i class="mk motion"></i>动效</span><span class="k">点色块或标记跳到那一刻</span></div></div>
      <ol class="bdvst">${pts.map((p, n) => `<li data-t="${p.t}" class="${p.kind}"><span class="t">${mmss(p.t)}</span><b class="tg ${p.kind}">${p.tag}</b><div><div class="lb">${esc(strip(p.label))}</div>${p.text ? `<div class="tx">${esc(strip(p.text))}</div>` : ''}${p.sub ? `<div class="sb">${esc(strip(p.sub))}</div>` : ''}</div></li>`).join('') || '<li class="k">这条还没有分析的时间点</li>'}</ol>
    </div>`);
  box.style.width = portrait ? 'min(1100px, 96vw)' : 'min(1320px, 96vw)';
  const v = box.querySelector('video'), marks = box.querySelector('.bdtl-marks'), head = box.querySelector('.bdtl-head');
  const drawMarks = () => { if (!dur) return; marks.innerHTML = pts.filter((p) => p.kind !== 'seg').map((p) => `<i class="mk ${p.kind}" data-seek="${p.t}" style="left:${Math.min(100, p.t / dur * 100)}%" title="${esc(mmss(p.t))} ${esc(strip(p.label))}"></i>`).join(''); bindSeek(marks); };
  const seek = (t) => { v.currentTime = Math.max(0, +t); v.play().catch(() => {}); };
  const bindSeek = (root) => $$('[data-seek]', root).forEach((x) => x.onclick = (e) => { e.stopPropagation(); seek(x.dataset.seek); });
  bindSeek(box.querySelector('.bdtl-segs')); drawMarks();
  box.querySelector('.bdtl').onclick = (e) => { if (!dur) return; const r = e.currentTarget.getBoundingClientRect(); seek((e.clientX - r.left) / r.width * dur); };
  v.onloadedmetadata = () => { if (v.duration && isFinite(v.duration)) { dur = v.duration; drawMarks(); }
    if (!W0) { const p = v.videoHeight > v.videoWidth; const fr = box.querySelector('.bdvframe'); fr.style.aspectRatio = `${v.videoWidth} / ${v.videoHeight}`; box.querySelector('.bdvleft').style.width = `min(100%, calc(${p ? 70 : 60}vh * ${v.videoWidth / v.videoHeight}))`; const w = box.querySelector('.bdvwrap'); w.classList.toggle('v', p); w.classList.toggle('h', !p); } };
  $$('.bdvst [data-t]', box).forEach((li) => li.onclick = () => seek(li.dataset.t));
  const lis = $$('.bdvst [data-t]', box); let lastCur = null;
  v.ontimeupdate = () => { const t = v.currentTime; if (dur) head.style.left = `${Math.min(100, t / dur * 100)}%`;
    let cur = null; lis.forEach((li) => { if (+li.dataset.t <= t + 0.05) cur = li; li.classList.remove('on'); });
    if (cur) { cur.classList.add('on'); if (cur !== lastCur) cur.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } lastCur = cur; };
  const mo = new MutationObserver(() => { if ($('#modal').hidden || !document.body.contains(v)) { v.pause(); mo.disconnect(); } }); mo.observe($('#modal'), { attributes: true, childList: true, subtree: true });
}

function coverDialog(b) {
  let data = null;
  const box = modal(`<h2>换封面：${esc(b.title)}</h2>
    <div class="covedit">
      <div class="covprev"><img id="cvImg" src="${b.cover}"><div class="covnote" id="cvNote">现在的封面</div></div>
      <div>
        <label class="f">上传图片（png / jpg / webp）
          <div class="drop" id="cvDrop">把图片拖到这里，或 <a href="#" id="cvPick">选择文件</a><input type="file" id="cvFile" accept="image/*" hidden></div></label>
        <label class="f" style="margin-top:14px">或者填网络图片地址
          <div class="row"><input type="text" id="cvUrl" placeholder="https://…（在图片上右键「复制图片地址」）" style="flex:1"><button class="btn" id="cvLoad">预览</button></div></label>
        <div id="cvErr"></div>
        <div class="row" style="margin-top:18px;justify-content:flex-end">
          ${b.cover_custom ? '<button class="btn ghost" id="cvRestore">恢复原封面</button><span style="flex:1"></span>' : ''}
          <button class="btn" onclick="closeModal()">取消</button><button class="btn primary" id="cvSave" disabled>保存封面</button></div>
      </div></div>`);
  box.style.width = 'min(780px, 94vw)';
  const err = (m) => { $('#cvErr', box).innerHTML = m ? `<div class="banner err">${esc(m)}</div>` : ''; };
  const ready = (src, note) => { $('#cvImg', box).src = src; $('#cvNote', box).textContent = note; $('#cvNote', box).classList.add('new'); $('#cvSave', box).disabled = false; err(''); };
  const useFile = (f) => {
    if (!f || !/^image\//.test(f.type)) return err('请选择图片文件');
    if (f.size > 20e6) return err('图片太大了（超过 20MB）');
    const r = new FileReader(); r.onload = () => { data = { data: r.result }; ready(r.result, '新封面（上传）：' + f.name); }; r.readAsDataURL(f);
  };
  $('#cvPick', box).onclick = (e) => { e.preventDefault(); $('#cvFile', box).click(); };
  $('#cvFile', box).onchange = (e) => useFile(e.target.files[0]);
  const dz = $('#cvDrop', box);
  dz.ondragover = (e) => { e.preventDefault(); dz.classList.add('over'); }; dz.ondragleave = () => dz.classList.remove('over');
  dz.ondrop = (e) => { e.preventDefault(); dz.classList.remove('over'); useFile(e.dataTransfer.files[0]); };
  box.onpaste = (e) => { const f = [...(e.clipboardData?.files || [])][0]; if (f) useFile(f); };
  $('#cvLoad', box).onclick = () => {
    const u = $('#cvUrl', box).value.trim(); if (!/^https?:\/\//.test(u)) return err('图片地址要以 http:// 或 https:// 开头');
    const im = new Image(); im.referrerPolicy = 'no-referrer';
    im.onload = () => { data = { url: u }; ready(u, '新封面（网络图片）'); };
    im.onerror = () => { data = { url: u }; $('#cvSave', box).disabled = false; err('浏览器里预览不了这个地址（有的网站不让外链）。可以直接点「保存封面」，工作台会尝试下载；不行的话先存到电脑再上传。'); };
    im.src = u;
  };
  $('#cvUrl', box).onkeydown = (e) => { if (e.key === 'Enter') $('#cvLoad', box).click(); };
  const save = async (payload, btn) => {
    btn.disabled = true; const t = btn.textContent; btn.textContent = '保存中…';
    try { await api(`/api/breakdowns/${encodeURIComponent(b.id)}/cover`, payload); closeModal(); LIB = await api('/api/library'); renderBreakdowns(); toast(payload.restore ? '已恢复原封面' : '封面已更新（原封面保留在档案里）'); }
    catch (e) { err(e.message); btn.disabled = false; btn.textContent = t; }
  };
  $('#cvSave', box).onclick = (e) => data && save(data, e.target);
  const rs = $('#cvRestore', box); if (rs) rs.onclick = (e) => save({ restore: true }, e.target);
}

function layoutThemeColors(theme) {
  return ['--paper', '--card', '--ink', '--marker', '--pen-red']
    .filter(key => CSS.supports('color', theme.vars[key]))
    .map(key => `<i style="background:${esc(theme.vars[key])}"></i>`).join('');
}

function layoutThemeButton(theme, current) {
  const selected = theme.name === current;
  return `<button type="button" class="schip${selected ? ' on' : ''}" aria-pressed="${selected}" data-v="${esc(theme.name)}"><span class="sw" aria-hidden="true">${layoutThemeColors(theme)}</span>${esc(theme.label)}</button>`;
}

let layoutSearchRevision = 0;
async function renderLayouts(body) {
  const revision = ++layoutSearchRevision;
  const query = state.libQuery || '';
  const curIntent = state.libIntent || '';
  const capability = state.libCapability;
  const previousSearch = $('#libMotionQuery',body);
  let hits = null;
  if (query) {
    const params = new URLSearchParams({q:query,intent:curIntent,capability:capability || ''});
    try {
      const result = await api('/api/layout-search?' + params);
      if (revision !== layoutSearchRevision || state.tab !== 'library' || state.sub !== 'layouts') return;
      hits = new Map(result.items.map(hit => [hit.name, hit]));
    } catch (error) {
      if (revision === layoutSearchRevision && state.tab === 'library' && state.sub === 'layouts')
        toast('搜索失败：' + error.message, true);
      return;
    }
  }
  LayoutGrid.dispose();
  const portrait = state.aspect === '9x16';
  // 12-18 风格与动效解耦：默认「预览跟随风格」关闭——版式卡片用固定的中性风格渲染（看的是动效结构），
  // 切风格 chips 只改「选中的风格」（要添加至草稿的那个），不重刷所有卡片预览；打开开关才恢复联动换皮。
  try { state.libFollow = localStorage.getItem('od-libfollow') === '1'; } catch {}
  if (!state.baseStyle) state.baseStyle = (LIB.styles.find((s) => s.name === 'neo-brutal') || LIB.styles[0]).name;
  const prevStyle = state.libFollow ? state.style : state.baseStyle;
  const cur = LIB.styles.find((s) => s.name === state.style) || LIB.styles[0];
  const themes = [...LIB.styles].sort((a, b) => a.label.localeCompare(b.label, 'zh'));
  // 录屏圈注与装饰框依赖项目画布，保留在剪辑流程里。
  const cards = LIB.layouts.filter(l => l.previewable);
  const intents = LIB.intents || [];
  const searchHadFocus = previousSearch && document.activeElement === previousSearch;
  const draftQuery = searchHadFocus ? previousSearch.value : null;
  const filtered = cards.filter(l=>(!curIntent || (l.intents||[]).includes(curIntent)) &&
    (!capability || (capability==='resume' && l.capabilities?.resume) || l.capabilities?.events?.includes(capability) || l.capabilities?.modes?.includes(capability) || l.capabilities?.continuity===capability));
  const byName = new Map(filtered.map(layout => [layout.name, layout]));
  const shownLayouts = hits ? [...hits.keys()].map(name => byName.get(name)).filter(Boolean) : filtered;
  const curItObj = intents.find((x) => x.id === curIntent);
  const themesOpen = $('#libThemeToggle', body)?.getAttribute('aria-expanded') === 'true';
  body.innerHTML = `<div class="stylenow">
      <button type="button" id="libThemeToggle" aria-controls="libThemes" aria-expanded="${themesOpen}">
        <span class="sw" aria-hidden="true">${layoutThemeColors(cur)}</span>预览动效主题 <b title="${esc(cur.name)}">${esc(cur.label)}</b>
      </button>

      <label class="followw" title="打开后，切风格会联动刷新下面所有版式的预览；默认关闭，看版式动效结构不被风格打扰"><input type="checkbox" role="switch" id="libFollow" ${state.libFollow ? 'checked' : ''}>预览跟随风格</label>
      <div class="od-template-actions">
        <span class="count">${LIB.styles.length} 风格 · ${curIntent || capability || query ? `${shownLayouts.length} / ${cards.length}` : cards.length} 版式</span>
        <a class="btn sm" href="/web/motion-adoptions.html" target="_blank" rel="noopener">采用记录</a>
        <a class="btn sm" href="/api/motion/template-sample" download="onedraft-motion-template.zip" title="下载自定义 Motion 模板示例包（含 template.html、meta.json、examples/demo.json 与说明）">${odIcon('download')}下载模板</a>
        <button class="btn sm primary" id="motionUploadBtn" title="上传修改好的 .zip 模板包或单个 .html 模板">${odIcon('download')}自定义上传</button>
      </div>
      <div class="stylebar od-themes" id="libThemes" ${themesOpen ? '' : 'hidden'}>${themes.map(theme => layoutThemeButton(theme, cur.name)).join('')}</div>
    </div>
    <div class="od-layout-tools">
      <div class="od-layout-filters">
        <form id="libMotionSearch" class="motion-search" role="search" aria-label="搜索动效版式">
          <input id="libMotionQuery" type="search" maxlength="160" value="${esc(query)}" aria-label="描述画面或搜索版式" placeholder="搜索动效" autocomplete="off">
          <button class="motion-search-submit" type="submit" aria-label="搜索动效" title="搜索动效">${odIcon('search',16)}</button>
          ${query ? '<button class="motion-search-clear" type="button" data-clear-motion aria-label="清除搜索" title="清除搜索">×</button>' : ''}
        </form>
        ${intents.length ? `<label>
            <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M2 6h3m5 0h8M2 14h8m5 0h3"/><circle cx="7.5" cy="6" r="2.5"/><circle cx="12.5" cy="14" r="2.5"/></svg>
            <select id="libCapability" aria-label="按动效能力筛选"><option value="">全部能力</option><option value="reveal">随讲解逐项出现</option><option value="resume">跨镜头接续</option><option value="overlay">透明叠加</option><option value="inset">画中卡片</option><option value="hold">单次入场</option></select>
          </label>
          <label>
            <svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="7.5"/><circle cx="10" cy="10" r="4"/><circle cx="10" cy="10" r="1" fill="currentColor" stroke="none"/></svg>
            <select id="libIntentSel" aria-label="按意图筛选"><option value="">全部意图（${cards.length} 个版式）</option>${intents.map((it) => { const cnt = cards.filter((l) => (l.intents || []).includes(it.id)).length; return `<option value="${esc(it.id)}" ${it.id === curIntent ? 'selected' : ''}>${esc(it.name)}（${cnt}）</option>`; }).join('')}</select>
          </label>` : ''}
      </div>
      <div class="ot-bar">
        <label class="od-autoplay"><input type="checkbox" id="libAutoplay">自动预览</label>
        <div class="seg" id="segAspect" role="group" aria-label="画幅">
          <button data-v="16x9" class="${!portrait ? 'on' : ''}" aria-pressed="${!portrait}">横版</button>
          <button data-v="9x16" class="${portrait ? 'on' : ''}" aria-pressed="${portrait}">竖版</button>
        </div>
      </div>
    </div>
    ${query ? `<p class="od-intent-hint" role="status">找到 ${shownLayouts.length} 个候选</p>` : ''}
    ${curItObj?.signal ? `<div class="od-intent-hint">${esc(curItObj.signal)}</div>` : ''}
    ${(() => {
      const latestBuiltinBatch = Math.max(1, ...cards.filter((x) => !x.custom).map((x) => x.batch));
      const isLatest = l => !l.custom && latestBuiltinBatch > 1 && l.batch === latestBuiltinBatch;
      const card = (l) => {
        const tags = [l.capabilities?.events?.includes("reveal")?"随讲解":null,...(l.intent_names || []).slice(0, 2), l.tone].filter(Boolean);
        const detail = [...tags, l.name].join(' · ');
        const hit = hits?.get(l.name);
        const evidence = hit ? [
          hit.reasons.join(' · '),
          hit.unverified.length ? '待试配：' + hit.unverified.join('、') : ''
        ].filter(Boolean).join('。') : '';
        const badge = l.custom ? '<span class="newtag customtag">自定义</span>' : (isLatest(l) ? '<span class="newtag">新增</span>' : '');
        return `
      <div class="lcard ${state.picks?.has('版式|' + l.name) ? 'picked' : ''}" data-name="${esc(l.name)}" draggable="true" data-od-drag-kind="motion_layout" data-od-drag-id="${esc(l.name)}" data-od-drag-title="${esc(l.label || l.name)}" title="${esc(l.when || '')}"><button class="tpick" data-lpick="${esc(l.name)}" title="选中，之后可以「添加至草稿」">${state.picks?.has('版式|' + l.name) ? '✓ 已选' : '＋ 选中'}</button><div class="frame"></div>
      <div class="cap"><b>${esc(l.label)}</b>${badge}<span class="layout-meta" title="${esc(detail)}">${esc(detail)}</span></div>
      ${hit ? `<p class="motion-hit" title="${esc(evidence)}">${esc(evidence)}</p>` : ''}</div>`;
      };
      if (query && !shownLayouts.length)
        return '<p class="motion-search-empty">没有找到匹配的版式。可缩短描述、换个动作词或清除筛选。</p>';
      if (!shownLayouts.length) return '<p style="color:var(--soft);margin-top:16px">没有符合当前筛选条件的版式。</p>';
      const latest = shownLayouts.filter(isLatest);
      const rest = shownLayouts.filter(l => !isLatest(l));
      const grid = rows => rows.length
        ? `<div class="lgrid ${portrait ? 'portrait' : 'landscape'}">${rows.map(card).join('')}</div>` : '';
      if (query) return grid(shownLayouts);
      const heading = latest.length
        ? `<h2 class="sec" style="margin-top:18px">${esc(latest[0].batch_name || '新增')}（${latest.length}）</h2>` : '';
      return heading + grid(latest) + grid(rest);
    })()}`;
  const searchForm = $('#libMotionSearch', body);
  const searchField = $('#libMotionQuery', body);
  const runSearch = value => {
    state.libQuery = value.trim();
    body.scrollTop = 0;
    renderLayouts(body);
  };
  searchForm.onsubmit = event => { event.preventDefault(); runSearch(searchField.value); };
  const clearSearch = $('[data-clear-motion]', searchForm);
  if (clearSearch) clearSearch.onclick = () => runSearch('');
  searchField.addEventListener('search', () => { if (!searchField.value && query) runSearch(''); });
  if (searchHadFocus) {
    searchField.value = draftQuery;
    searchField.focus({preventScroll:true});
  }
  const themeToggle = $('#libThemeToggle', body);
  const themeList = $('#libThemes', body);
  themeToggle.onclick = () => {
    themeList.hidden = !themeList.hidden;
    themeToggle.setAttribute('aria-expanded', String(!themeList.hidden));
  };
  const capSelect=$('#libCapability',body);
  if(capSelect){capSelect.value=capability||'';capSelect.onchange=()=>{state.libCapability=capSelect.value;renderLayouts(body);};}
  TalkPreview.grid(body);
  $('#libIntentSel', body) && ($('#libIntentSel', body).onchange = (e) => { state.libIntent = e.target.value; renderLayouts(body); });
  $$('.schip', themeList).forEach((b) => b.onclick = () => {
    state.style = b.dataset.v;
    if (state.libFollow) return renderLayouts(body);   // 联动开：整页换皮（原行为）
    // 联动关：只更新「选中风格」的展示，不重刷卡片预览
    $$('.schip', themeList).forEach(x => {
      x.classList.toggle('on', x === b);
      x.setAttribute('aria-pressed', String(x === b));
    });
    $('.sw', themeToggle).replaceChildren(...$$('.sw i', b).map(el => el.cloneNode()));
    const label = $('b', themeToggle);
    label.textContent = b.textContent.trim();
    label.title = state.style;

  });
  $('#libFollow') && ($('#libFollow').onchange = (e) => { state.libFollow = e.target.checked; try { localStorage.setItem('od-libfollow', e.target.checked ? '1' : '0'); } catch {} renderLayouts(body); });
  $$('#segAspect button').forEach((b) => b.onclick = () => { state.aspect = b.dataset.v; renderLayouts(body); });
  LayoutGrid.mount(body, shownLayouts, prevStyle, state.aspect);
  state.picks ||= new Map();
  $$('[data-lpick]', body).forEach((b) => b.onclick = (e) => { e.stopPropagation(); const l = LIB.layouts.find((x) => x.name === b.dataset.lpick); const k = '版式|' + l.name;
    if (state.picks.has(k)) state.picks.delete(k); else state.picks.set(k, { kind: '版式', id: l.name, title: l.name, label: l.label });
    b.closest('.lcard').classList.toggle('picked', state.picks.has(k)); b.textContent = state.picks.has(k) ? '✓ 已选' : '＋ 选中'; pickBar(); });
  $('#motionUploadBtn', body) && ($('#motionUploadBtn', body).onclick = () => openMotionUploadModal(body));
  pickBar();
}

function openMotionUploadModal(libBody) {
  let fileObj = null, fileB64 = '';
  const intents = (LIB && LIB.intents) || [];
  const box = modal(`<div class="row" style="justify-content:space-between;align-items:center;margin-bottom:10px">
      <h2 style="margin:0">上传自定义 Motion 版式</h2>
      <a class="btn sm" href="/api/motion/template-sample" download="onedraft-motion-template.zip">⬇ 下载标准模板包</a>
    </div>
    <p class="k" style="margin:0 0 12px">先下载标准模板包（含 <code>template.html</code>、<code>meta.json</code>、<code>examples/demo.json</code> 和说明），按规范修改后上传 <b>.zip</b> 或单个 <b>.html</b>，工作台会自动校验并注册到素材库。</p>
    <div class="upload-drop" id="muDrop">
      <div id="muDropTxt">把 <b>.zip</b> 或 <b>.html</b> 拖到这里，或点击选择文件</div>
      <input type="file" id="muFile" accept=".zip,.html,.htm" hidden>
    </div>
    <div class="upload-grid">
      <label class="f">版式 ID（留空则读 meta.json / 文件名）<input type="text" id="muId" placeholder="如 my-highlight-card（小写英文/数字/连字符）"></label>
      <label class="f">中文名称<input type="text" id="muLabel" placeholder="如 我的重点卡片"></label>
      <label class="f">默认时长（秒）<input type="number" id="muDur" step="0.5" min="1" max="60" value="4.5"></label>
      <label class="f">风格调性<input type="text" id="muTone" placeholder="如 通用 / 清爽 / 科技"></label>
    </div>
    ${intents.length ? `<label class="f" style="margin-top:10px">适用意图（可多选，用于筛选与 AI 推荐）<div class="row" style="gap:8px;flex-wrap:wrap;margin-top:4px">${intents.map((it) => `<label class="ck" style="font-size:12.5px"><input type="checkbox" name="muIntent" value="${esc(it.id)}"> ${esc(it.name)}</label>`).join('')}</div></label>` : ''}
    <label class="f" style="margin-top:10px">适用场景说明（可选）<input type="text" id="muWhen" placeholder="如：强调核心结论或金句"></label>
    <label class="ck" style="margin-top:10px"><input type="checkbox" id="muOver"> 覆盖同名的已上传自定义版式</label>
    <div id="muErr" style="margin-top:8px"></div>
    <div class="row" style="margin-top:16px;justify-content:flex-end">
      <button class="btn" onclick="closeModal()">取消</button>
      <button class="btn primary" id="muOk" disabled>校验并上传</button>
    </div>`);
  box.style.width = 'min(680px, 95vw)';
  const setErr = (m) => { $('#muErr', box).innerHTML = m ? `<div class="banner err">${esc(m)}</div>` : ''; };
  const pickFile = (f) => {
    if (!f) return;
    if (!/\.(zip|html?)$/i.test(f.name)) return setErr('只支持 .zip 模板包或 .html 文件');
    if (f.size > 20 * 1024 * 1024) return setErr('文件超过 20MB 上限');
    const r = new FileReader();
    r.onload = () => {
      fileObj = f; fileB64 = String(r.result || '');
      $('#muDropTxt', box).innerHTML = `已选择：<b>${esc(f.name)}</b>（${(f.size / 1024).toFixed(1)} KB）· 点击可重选`;
      if (!$('#muId', box).value.trim()) {
        const guess = f.name.replace(/\.(zip|html?)$/i, '').toLowerCase().replace(/[^a-z0-9-]+/g, '-').replace(/^-+|-+$/g, '');
        if (guess && guess !== 'template') $('#muId', box).value = guess;
      }
      $('#muOk', box).disabled = false; setErr('');
    };
    r.readAsDataURL(f);
  };
  const dz = $('#muDrop', box);
  dz.onclick = () => $('#muFile', box).click();
  $('#muFile', box).onchange = (e) => pickFile(e.target.files[0]);
  dz.ondragover = (e) => { e.preventDefault(); dz.classList.add('over'); };
  dz.ondragleave = () => dz.classList.remove('over');
  dz.ondrop = (e) => { e.preventDefault(); dz.classList.remove('over'); pickFile(e.dataTransfer.files[0]); };
  $('#muOk', box).onclick = async (e) => {
    if (!fileObj || !fileB64) return setErr('请先选择模板文件');
    const btn = e.currentTarget; btn.disabled = true; btn.textContent = '校验并构建预览中…'; setErr('');
    try {
      const intentsSel = $$('input[name="muIntent"]:checked', box).map((x) => x.value);
      const res = await api('/api/motion/upload', {
        filename: fileObj.name, data: fileB64,
        id: $('#muId', box).value.trim(), label: $('#muLabel', box).value.trim(),
        duration: $('#muDur', box).value, tone: $('#muTone', box).value.trim(),
        intents: intentsSel, when: $('#muWhen', box).value.trim(),
        overwrite: $('#muOver', box).checked,
      });
      closeModal();
      await refreshLib(true);
      renderLayouts(libBody || $('#libBody'));
      toast(`已上传自定义版式「${res.label}」（${res.id}）`);
      openLayout(res.id);
    } catch (er) {
      setErr(er.message); btn.disabled = false; btn.textContent = '校验并上传';
    }
  };
}

async function openLayout(name, plain = false, initialData = null, preferences = {}) {
  const l = LIB.layouts.find((x) => x.name === name);
  if (!l || !l.previewable) return toast('这个版式跟随录屏使用，在项目里预览');
  if (!plain && TalkPreview.enabled()) return TalkPreview.open([l],initialData,preferences);
  window.__odOpenLayout = name;
  let aspect = preferences.aspect || state.aspect;
  let style = preferences.style || state.style;
  const ratios = {'16x9':'16/9','9x16':'9/16','3x4':'3/4'};
  const maxHeight = () => aspect === '16x9' ? 'none' : '70vh';
  const aspectButtons = Object.entries({'16x9':'横版 16:9','9x16':'竖版 9:16','3x4':'预览 3:4'})
    .map(([value,label]) => `<button type="button" data-v="${value}" class="${value === aspect ? 'on' : ''}" aria-pressed="${value === aspect}">${label}</button>`).join('');

  const b = modal(`<h2>${esc(l.label)} <span style="color:var(--soft);font-size:15px">${esc(name)}</span></h2>
    <div class="stylebar" id="mStyle" role="group" aria-label="预览风格">
      ${LIB.styles.map(theme => layoutThemeButton(theme, style)).join('')}
    </div>
    <div class="row" style="margin-bottom:12px">
      <div class="seg" id="mAspect" role="group" aria-label="详情画幅">${aspectButtons}</div>
      ${l.examples.length > 1 ? `<label class="f" style="flex-direction:row;align-items:center">示例<select id="mEx">${l.examples.map((e) => `<option>${esc(e)}</option>`).join('')}</select></label>` : ''}
      <button class="btn" id="mTalk">口播讲解</button>
      <button class="btn" id="mPause" disabled>暂停</button>
      <button class="btn" id="mReplay" disabled>重播</button>
      <button type="button" class="btn" id="mSource">导出源码</button>
      <button class="btn ${state.picks?.has('版式|' + name) ? 'primary' : ''}" id="mPick">${state.picks?.has('版式|' + name) ? '✓ 已选这个版式' : '＋ 选中这个版式'}</button>
    </div>
    <div class="drawer"><div class="big" id="mBig" style="aspect-ratio:${ratios[aspect]};max-height:${maxHeight()}"></div>
      <div>${(l.intent_names || []).length || l.when ? `<div style="margin-bottom:10px;padding:8px 10px;border-radius:8px;background:var(--sunk);font-size:12px;line-height:1.6">${(l.intent_names || []).length ? `<div><b>适用意图：</b>${esc(l.intent_names.join('、'))}${l.tone ? ` · 调性：${esc(l.tone)}` : ''}</div>` : ''}${l.when ? `<div><b>使用场景：</b>${esc(l.when)}</div>` : ''}${l.example ? `<div style="color:var(--soft)">例句：「${esc(l.example)}」</div>` : ''}</div>` : ''}<div class="k" style="color:var(--soft);margin-bottom:6px">字段</div>
      <ul style="font-size:12px;color:var(--soft);margin-top:0">${l.vars.map((v) => `<li><b>${esc(v.id)}</b>：${esc(v.label)}</li>`).join('')}</ul>
      <textarea id="mData" aria-label="试配版式数据"></textarea>
      <div class="row" style="margin-top:8px"><button class="btn primary" id="mApply">用这段数据预览</button><button class="btn" onclick="closeModal()">关闭</button>${l.custom ? '<button class="btn danger" id="mDelCustom" style="margin-left:auto">🗑 删除自定义版式</button>' : ''}</div></div></div>`);
  let data = initialData, revision = 0;
  let remembered = {time:0, playing:true};
  const preview = $('#mBig',b), editor = $('#mData',b), pause = $('#mPause',b), replay = $('#mReplay',b);
  const timeline = () => $('iframe',preview)?.contentWindow?.__timelines?.root;
  const setPlayingLabel = playing => { pause.textContent = playing ? '暂停' : '播放'; };
  if (initialData !== null) editor.value = JSON.stringify(initialData, null, 1);
  const show = async ({reset = false, updateEditor = false} = {}) => {
    const old = preview.dataset.ready === 'true' && timeline();
    if (old) {
      remembered = {time:old.time(), playing:!old.paused()};
      old.pause();
    }
    const playback = reset ? {...remembered,time:0} : remembered;
    const ticket = ++revision;
    const draft = editor.value;
    const isCurrent = () => preview.isConnected && ticket === revision;
    preview.dataset.ready = 'false';
    preview.setAttribute('aria-busy','true');
    pause.disabled = replay.disabled = true;
    try {
      const r = await api('/api/preview-layout', {name, style, aspect, data, example:$('#mEx',b)?.value});
      if (!isCurrent()) return;
      data = r.data;
      if ((!draft || updateEditor) && editor.value === draft) editor.value = JSON.stringify(r.data,null,1);
      preview.style.aspectRatio = ratios[aspect];
      preview.style.maxHeight = maxHeight();
      const frame = document.createElement('iframe');
      frame.title = l.label;
      const fail = () => {
        if (!isCurrent()) return;
        preview.removeAttribute('aria-busy');
        toast('未能播放此版式，请重试或切换主题。', true);
      };
      frame.onload = async () => {
        try {
          if (!isCurrent()) return;
          await frame.contentDocument.fonts.ready;
          if (!isCurrent()) return;
          const rootTimeline = frame.contentWindow.__timelines?.root;
          if (!rootTimeline) return fail();
          const at = Math.min(playback.time,rootTimeline.duration());
          rootTimeline.pause().seek(at,true);
          if (typeof frame.contentWindow.ODSeek === 'function') await frame.contentWindow.ODSeek(at);
          if (!isCurrent()) return;
          if (playback.playing) rootTimeline.play();
          remembered = {time:at, playing:playback.playing};
          setPlayingLabel(playback.playing);
          pause.disabled = replay.disabled = false;
          preview.dataset.ready = 'true';
          preview.removeAttribute('aria-busy');
        } catch { fail(); }
      };
      frame.onerror = fail;
      frame.src = r.url;
      preview.replaceChildren(frame);
    } catch (e) {
      if (!isCurrent()) return;
      preview.removeAttribute('aria-busy');
      if (old) {
        if (playback.playing) old.play();
        preview.dataset.ready = 'true';
        pause.disabled = replay.disabled = false;
      }
      toast('预览失败：' + e.message, true);
    }
  };
  const choose = (selector, apply) => $$(selector,b).forEach(button => button.onclick = () => {
    if (button.getAttribute('aria-pressed') === 'true') return;
    apply(button.dataset.v);
    $$(selector,b).forEach(option => {
      option.classList.toggle('on', option === button);
      option.setAttribute('aria-pressed', String(option === button));
    });
    show();
  });
  choose('#mStyle button', value => {style = value;});
  choose('#mAspect button', value => {aspect = value;});
  const example = $('#mEx',b);
  if (example) example.onchange = () => { data = null; show({reset:true,updateEditor:true}); };
  $('#mSource',b).onclick = async (event) => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
      const {source} = await api('/api/motion-inspect?' + new URLSearchParams({layout:name,style,aspect}));
      if (!source?.url?.startsWith('/api/motion-export?')) throw Error(source?.unavailable || '源码不可用');
      const link = document.createElement('a');
      link.href = source.url;
      link.download = '';
      link.click();
    } catch (error) {
      toast(error.message,true);
    } finally {
      button.disabled = false;
    }
  };
  $('#mTalk',b).onclick = () => {
    try { TalkPreview.open([l], JSON.parse(editor.value || 'null'), {aspect,style}); }
    catch { toast('请先检查版式数据的 JSON 格式', true); }
  };
  pause.onclick = () => {
    const root = timeline();
    if (!root) return;
    const playing = root.paused();
    root.paused(!playing);
    setPlayingLabel(playing);
  };
  replay.onclick = () => {
    timeline()?.restart();
    setPlayingLabel(true);
  };
  $('#mPick').onclick = (e) => { state.picks ||= new Map(); const k = '版式|' + name;
    if (state.picks.has(k)) state.picks.delete(k); else state.picks.set(k, { kind: '版式', id: name, title: name, label: l.label });
    const on = state.picks.has(k); e.currentTarget.classList.toggle('primary', on); e.currentTarget.textContent = on ? '✓ 已选这个版式' : '＋ 选中这个版式';
    const c = $(`.lcard[data-name="${name}"]`); if (c) { c.classList.toggle('picked', on); const t = $('.tpick', c); if (t) t.textContent = on ? '✓ 已选' : '＋ 选中'; } pickBar(); };
  $('#mApply').onclick = () => { try { data = JSON.parse(editor.value); show(); } catch { toast('数据格式不对：要是 JSON', true); } };
  $('#mDelCustom', b) && ($('#mDelCustom', b).onclick = async () => {
    if (!await odConfirm('删除自定义版式？', `「${l.label}」（${name}）的原文件将移入 _work/custom_trash/。`, '删除版式', {danger:true})) return;
    try {
      await api('/api/motion/delete', { id: name });
      closeModal(); await refreshLib(true); renderLayouts($('#libBody'));
      toast(`已删除自定义版式「${l.label}」`);
    } catch (er) { toast(er.message, true); }
  });
  show();
}

// ---------------- 常用设置（可编辑） ----------------
const BEAUTY_CN = { 'skin.smooth': '磨皮', 'skin.whitening': '美白', 'skin.even': '匀肤', 'skin.bright_eye': '亮眼', 'shape.slim': '瘦脸', 'skin.sharpen': '清晰', 'shape.big_eye': '大眼', 'skin.dark_circle': '黑眼圈', 'skin.nasolabial': '法令纹', 'skin.white_teeth': '白牙' };
const ADJ_CN = { brightness: '亮度', contrast: '对比度', saturation: '饱和度', temperature: '色温', tone: '色调', highlight: '高光', shadow: '阴影', sharpen: '锐化', vignetting: '暗角', light_sensation: '光感', fade: '褪色', particle: '颗粒' };
const THEMES = [
  { id: 'light', name: '浅色 · 花园', desc: '暖白纸面 + 墨绿点缀，标题用宋体，柔和阴影。', c: ['#F5F3EC', '#FFFFFF', '#2F6B4F', '#1F2A24', '#D9714E'] },
  { id: 'dark', name: '暗色 · 暗房', desc: '剪辑软件同款深灰底，橙色强调。晚上剪片不刺眼，素材颜色更准。', c: ['#0F1012', '#17191C', '#FF8A3D', '#ECEDEF', '#8F7CFF'] },
  { id: 'auto', name: '跟随系统', desc: 'Mac 是浅色就用花园，深色就用暗房，跟着系统自动换。' },
];
const THEME_CSS = { light: 'garden', dark: 'studio' };
const darkMQ = window.matchMedia('(prefers-color-scheme: dark)');
function themePref() { try { const v = localStorage.getItem('od-theme'); return THEMES.some((t) => t.id === v) ? v : 'light'; } catch { return 'light'; } }
function resolvedTheme(pref = themePref()) { return pref === 'auto' ? (darkMQ.matches ? 'dark' : 'light') : pref; }
function applyTheme(pref) {
  if (pref) { try { localStorage.setItem('od-theme', pref); } catch {} }
  const r = resolvedTheme();
  document.documentElement.dataset.theme = THEME_CSS[r];
  const b = $('#themeTog'); if (b) { b.textContent = r === 'dark' ? '☀︎' : '☾'; b.title = r === 'dark' ? '切到浅色' : '切到暗色'; }
}
darkMQ.addEventListener?.('change', () => { if (themePref() === 'auto') applyTheme(); });
$('#themeTog').onclick = () => { applyTheme(resolvedTheme() === 'dark' ? 'light' : 'dark'); if (state.tab === 'presets') renderPresets(); };

const DENS = { low: '少', mid: '适中', high: '多', off: '不贴' }, SHAPE = { circle: '圆形', roundrect: '圆角方形' }, CORNER = { br: '右下', bl: '左下', tr: '右上', tl: '左上', bc: '下方居中' };
// 包装卡片（12-04 晚）：预览区按包装的风格配色画一个小样（上屏下人的包装画成上屏下人），每种字幕样式各一行
function renderPackages(body, selected = 'preset') {
  PackagePreview.stop();
  body.innerHTML = `<div class="od-pack-library">
    <div class="od-pack-head">
      <div class="od-layout-tools">
        <div class="seg" role="tablist" aria-label="整片包装">
          <button type="button" role="tab" id="pkPresetTab" aria-controls="pkPreset">预置包装</button>
          <button type="button" role="tab" id="pkMineTab" aria-controls="pkMine">我的包装</button>
        </div>
      </div>
      <div class="od-template-actions">
      <a class="btn sm" href="/api/packaging/template-sample" download="onedraft-packaging-template.json" title="下载标准包装预设 JSON 模板">⬇ 下载模板</a><button class="btn sm primary" id="pkUploadBtn" title="上传修改好的包装预设 JSON">⬆ 自定义上传</button>
      </div>
    </div>
    ${DirectorUI.packages(pkCard)}
  </div>`;
  DirectorUI.bindPackageTabs(body, selected);
  PackagePreview.bind(body);
  $('#pkUploadBtn', body).onclick = openPackagingUploadModal;
  $$('[data-del-pk]', body).forEach((b) => b.onclick = async () => {
    const pid = b.dataset.delPk, item = (LIB.packaging || []).find((x) => x.id === pid);
    if (!await odConfirm('删除包装预设？', `「${item ? item.name : pid}」的原文件将移入 _work/custom_trash/。`, '删除预设', {danger:true})) return;
    try { await api('/api/packaging/delete', { id: pid }); toast('已删除自定义包装预设'); await refreshLib(true); if (state.sub === 'packaging') renderPackages(body, 'mine'); }
    catch (er) { toast(er.message, true); }
  });
}

function pkCard(k) {
  const vs = (k.caption_variants || []).length ? k.caption_variants : [{ name: '', captions: k.captions || {} }];
  const t = k.titles || {}, l = k.layouts || {}, ch = k.chapter || {}, pp = k.pip || {}, sc = k.screens || {}, sk = k.stickers || {};
  const S = LIB.styles.find((x) => x.name === k.style_pack) || {}, V = S.vars || {};
  const st = S.label || k.style_pack || '—';
  const cap = (c) => `<span class="pkcap" style="font-family:${esc(c.font && c.font !== '系统' ? c.font : 'inherit')};color:${c.color || '#2B2622'};${c.bg ? `background:${c.bg.color};padding:2px 10px;border-radius:8px;` : ''}${c.stroke ? `-webkit-text-stroke:${Math.max(1, (c.stroke.width || 30) / 25)}px ${c.stroke.color};paint-order:stroke fill;` : ''}">先跑通，再<b style="color:${(c.keywords || {}).color || 'inherit'}">存成 Skill</b></span>`;
  const stack = sc.layout === 'stack';
  const paper = V['--paper'] || '#F4EFE6', card = V['--card'] || '#fff', ink = V['--ink'] || '#2B2622', mk = V['--marker'] || '#FFD60A', red = V['--pen-red'] || '#E5484D';
  const demoBg = stack ? `background:linear-gradient(180deg,${(sc.bg || ['#141A33', '#5A1A2B'])[0]},${(sc.bg || ['#141A33', '#5A1A2B'])[1]})` : `background:${paper}`;
  const mock = stack
    ? `<div class="pkm stack"><i class="scr" style="background:${paper}"><em style="background:${card};border-color:${ink}"></em></i><i class="pipw"></i></div>`
    : `<div class="pkm"><i class="ttl" style="color:${ink}"><u style="background:${mk}">${esc(t.preset || '标题')}</u></i><i class="crd" style="background:${card};border-color:${ink};box-shadow:4px 4px 0 ${V['--shadow-color'] || 'transparent'}"><em style="background:${red}"></em><em style="background:${ink};opacity:.5"></em></i></div>`;
  const lum = (h) => { const m = /^#?([0-9a-f]{6})$/i.exec(h || ''); if (!m) return 0; const n = parseInt(m[1], 16); return ((n >> 16) * .3 + ((n >> 8) & 255) * .59 + (n & 255) * .11) / 255; };
  const caps = vs.map((v) => `<div class="pkcapr"${!(v.captions || {}).bg && lum((v.captions || {}).color) > .75 ? ' style="background:rgba(30,30,30,.55);padding:4px 8px;border-radius:8px"' : ''}>${cap(v.captions || {})}${v.name ? `<small>${esc(v.name)}</small>` : ''}</div>`).join('');
  const row = (a, b) => `<div class="pkr"><span>${a}</span><b>${b}</b></div>`;
  const c0 = vs[0].captions || {};
  return `<div class="pkc"><div class="pkh"><b>${esc(k.name)}</b>${k.id === 'default' ? '<span class="tp">旧版</span>' : ''}${k.custom ? `<span class="tp custom">自定义</span><button class="btn ghost sm danger" data-del-pk="${esc(k.id)}" style="margin-left:auto">删除</button>` : ''}</div>
    <div class="pkdemo" style="${demoBg}">${mock}<div class="pkcaps">${caps}</div>${PackagePreview.button(k)}</div>
    <p>${esc(k.desc || '')}</p>
    ${row('字幕', vs.length > 1 ? `${vs.length} 种可选：${vs.map((v) => esc(v.name)).join(' / ')}` : `${esc(c0.font || '默认字体')}${c0.bg ? ' · 底色' : ''}${c0.karaoke ? ' · 逐字点亮' : ''}${c0.anim_in ? ' · ' + esc(c0.anim_in) : ''}`)}
    ${row('标题', `${esc(t.preset || '—')}${t.sfx ? ' · 音效 ' + esc(t.sfx) : ''}`)}
    ${row('版式进出场', `${esc(l.anim_in || '无')} / ${esc(l.anim_out || '无')}${l.sfx ? ' · ' + esc(l.sfx) : ''}`)}
    ${row('录屏', stack ? '竖版上屏下人（录屏在上、口播大窗在下）' : `${esc(sc.anim_in || '渐显')}进场`)}
    ${row('章节', `自动 · 超过 3 分钟的教程全片显示 · 转场 ${Array.isArray(ch.transition) ? ch.transition.map(esc).join(' / ') + '（优先）' : esc(ch.transition || '无')}`)}
    ${row('人像小窗', pp.on_broll === false ? '不显示' : `${SHAPE[pp.shape] || pp.shape} · ${CORNER[pp.corner] || pp.corner}${stack ? '（录屏时下方居中大窗）' : ''}`)}
    ${row('音效 / 贴纸', `${DENS[(k.sfx || {}).density] || '适中'} / ${sk.density && sk.density !== 'off' ? esc(sk.flavor || '手绘') + '·' + DENS[sk.density] : '不贴'}`)}
    ${row('动效主题建议', esc(st) + ((k.layout_tones || []).length ? ` · 版式偏${k.layout_tones.map(esc).join('、')}` : ''))}
  </div>`;
}

async function renderPresets() {
  await refreshLib(false);
  const P = JSON.parse(JSON.stringify(LIB.presets)), looks = P.looks || {}, rules = P.sfx_rules || {}, vocab = P.vocab || {};
  rules.keywords ||= {}; vocab.terms ||= []; vocab.fixes ||= {};
  const sfxNames = LIB.audio.filter((a) => a.sub === 'sound_effect').map((a) => a.name);
  // 用数组承载可编辑的行，方便增删；保存时再转回对象
  let kws = Object.entries(rules.keywords), fixes = Object.entries(vocab.fixes);
  let dirty = new Set();
  const body = $('#presetBody'), scrollY = body.scrollTop;
  const names = () => Object.keys(looks).filter((k) => !k.startsWith('_'));
  const fav = () => new Set(looks._常用 || []);

  const draw = () => {
    const curTheme = themePref();
    const ks = names();
    const bKeys = Object.keys(BEAUTY_CN).filter((k) => ks.some((n) => looks[n].beauty && k in looks[n].beauty));
    const aKeys = Object.keys(ADJ_CN).filter((k) => ks.some((n) => looks[n].adjust && k in looks[n].adjust));
    const F = fav();
    const cell = (n, grp, k) => { const v = looks[n][grp]?.[k];
      return v === undefined ? `<td><button class="add" data-add="${esc(n)}|${grp}|${k}" title="加上这一项">＋</button></td>`
        : `<td><input class="num" type="number" min="${grp === 'adjust' ? -50 : 0}" max="100" value="${v}" data-path="${esc(n)}|${grp}|${k}"></td>`; };
    const extra = (v) => [v.makeup && `美妆 ${v.makeup} ${v.makeup_intensity ?? ''}`, v.skin_tone && `肤色 ${v.skin_tone} ${v.skin_tone_intensity ?? ''}`, v.cold_warm !== undefined && `冷暖 ${v.cold_warm}`].filter(Boolean).join(' · ');
    const lookRows = ks.map((n) => { const v = looks[n]; return `<tr>
        <td><button class="star ${F.has(n) ? 'on' : ''}" data-fav="${esc(n)}" title="设为常用">${F.has(n) ? '★' : '☆'}</button></td>
        <td class="nm l">${esc(n)}${v._来源 ? `<small title="${esc(v._来源)}">${esc(v._来源.length > 34 ? v._来源.slice(0, 34) + '…' : v._来源)}</small>` : ''}</td>
        <td class="flt">${v.filter !== undefined ? `${esc(v.filter || '无')} <input class="num" type="number" min="0" max="100" value="${v.filter_intensity ?? 100}" data-path="${esc(n)}|filter_intensity">` : '<span style="color:var(--faint)">不加</span>'}</td>
        ${bKeys.map((k) => cell(n, 'beauty', k)).join('')}${aKeys.map((k) => cell(n, 'adjust', k)).join('')}
        <td class="l" style="color:var(--soft);font-size:12px">${esc(extra(v))}</td>
        <td class="acts"><button class="btn ghost sm" data-dup="${esc(n)}">复制</button>${n === '口播·常用' ? '' : `<button class="btn ghost sm" data-del="${esc(n)}">删除</button>`}</td></tr>`; }).join('');

    body.innerHTML = `<div class="pset">
      <nav class="pnav">
        <a href="#ps-theme" class="on">界面配色</a><a href="#ps-skills">导演技能库</a><a href="#ps-looks">画面调色</a><a href="#ps-sfx">自动音效</a><a href="#ps-vocab">字幕词表</a>
        <div class="pnav-ver" id="pnavVer"></div>
      </nav>
      <div>
        <section class="psec" id="ps-theme"><header><h2>界面配色</h2></header>
          <div class="themes">${THEMES.map((t) => { const mini = (c) => `<div class="mini" style="background:${c[0]}"><div class="tb" style="background:${c[0] === '#0F1012' ? '#0A0B0D' : '#fff'};border-bottom:1px solid rgba(127,127,127,.18)"><i style="background:${c[2]}"></i><i style="background:${c[3]};opacity:.25"></i><i style="background:${c[3]};opacity:.25"></i></div>
              <div class="bd2"><i style="background:${c[1]};border:1px solid rgba(127,127,127,.15)"></i><div style="display:grid;gap:6px;grid-template-rows:1fr 1fr"><i style="background:${c[1]};border:1px solid rgba(127,127,127,.15)"></i><i style="background:${c[1]};border:1px solid rgba(127,127,127,.15);position:relative"><span style="position:absolute;left:8px;top:8px;width:34px;height:8px;border-radius:4px;background:${c[2]}"></span><span style="position:absolute;left:48px;top:8px;width:20px;height:8px;border-radius:4px;background:${c[4]}"></span></i></div></div></div>`;
            const pic = t.c ? mini(t.c) : `<div class="splitmini"><div>${mini(THEMES[0].c)}</div><div>${mini(THEMES[1].c)}</div></div>`;
            return `<button class="theme ${t.id === curTheme ? 'on' : ''}" data-theme-id="${t.id}">${pic}
            <div class="tx"><b>${t.name}</b>${t.id === curTheme ? ' <span style="color:var(--accent);font-weight:700">· 使用中</span>' : ''}<p>${t.desc}</p></div></button>`; }).join('')}</div>
        </section>

        ${SkillShelf.shell()}
        <section class="psec" id="ps-looks"><header><h2>画面调色</h2></header>
          <div style="overflow-x:auto"><table class="mx"><thead><tr><th></th><th class="l">名称</th><th class="l">滤镜 · 强度</th>
            ${bKeys.map((k) => `<th>${BEAUTY_CN[k]}</th>`).join('')}${aKeys.map((k) => `<th>${ADJ_CN[k]}</th>`).join('')}<th class="l">其他</th><th></th></tr></thead>
            <tbody>${lookRows}</tbody></table></div>
        </section>

        <section class="psec" id="ps-sfx"><header><h2>自动音效</h2></header>
          <div class="inl"><label>两个音效至少间隔 <input type="number" id="minGap" step="0.1" value="${rules.min_gap}"> 秒</label>
            <label>同一音效不重复 <input type="number" id="sameGap" step="0.5" value="${rules.same_sound_gap}"> 秒</label>
            <label>音效音量 <input type="number" id="sfxVol" step="0.05" min="0" max="1" value="${rules.volume ?? 0.8}"> （0–1）</label></div>
          <div class="psub">关键词 → 音效（${kws.length}）</div>
          <div class="kwgrid" id="kwGrid">${kws.map(([k, v], i) => { const opts = sfxNames.includes(v) || !v ? sfxNames : [v, ...sfxNames];
            return `<div class="kwrow"><input type="text" value="${esc(k)}" placeholder="比如：点击" data-kw="${i}"><span class="arrow">→</span><select data-kwv="${i}">${opts.map((o) => `<option ${o === v ? 'selected' : ''}>${esc(o)}</option>`).join('')}</select><button class="x" data-rmkw="${i}" title="删除">×</button></div>`; }).join('')}</div>
          <button class="addline" id="addKw">＋ 加一条</button>
        </section>

        <section class="psec" id="ps-vocab"><header><h2>字幕词表</h2></header>
          <div class="psub" style="margin-top:0">专有名词 · 统一写法（${vocab.terms.length}）</div>
          <div class="terms">${vocab.terms.map((t, i) => `<span class="term">${esc(t)}<button class="x" data-rmterm="${i}" title="删除">×</button></span>`).join('')}<input type="text" id="newTerm" placeholder="＋ 输入新词，回车添加"></div>
          <div class="psub">错字修正（${fixes.length}）</div>
          <div class="kwgrid">${fixes.map(([a, b], i) => `<div class="kwrow"><input type="text" value="${esc(a)}" data-fa="${i}"><span class="arrow">→</span><input type="text" value="${esc(b)}" data-fb="${i}"><button class="x" data-rmfix="${i}" title="删除">×</button></div>`).join('')}</div>
          <button class="addline" id="addFix">＋ 加一条</button>
        </section>
        <div class="savebar" id="saveBar" ${dirty.size ? '' : 'hidden'}><span>有未保存的修改（${[...dirty].map((d) => ({ looks: '画面风格包', sfx_rules: '自动音效', vocab: '字幕词表' }[d])).join('、')}）</span>
          <button class="btn ghost" id="discard">放弃修改</button><button class="btn primary big" id="saveAll">保存</button></div>
      </div></div>`;
    body.scrollTop = scrollY;
    bind();
    odRenderUpdateBadge(_OD_LAST_UPDATE);
  };
  const mark = (k) => { const had = dirty.has(k); dirty.add(k); const bar = $('#saveBar'); bar.hidden = false;
    if (!had) $('span', bar).textContent = `有未保存的修改（${[...dirty].map((d) => ({ looks: '画面风格包', sfx_rules: '自动音效', vocab: '字幕词表' }[d])).join('、')}）`; };
  const redraw = () => { const keep = new Set(dirty); draw(); dirty = keep; if (dirty.size) { dirty.forEach((d) => { dirty.delete(d); mark(d); }); } };

  const bind = () => {
    // 左侧导航
    // 12-11 左侧目录：点击用事件委托（后加进来的「AI 模型」「素材与配音」也管得到）；滚动时高亮跟着当前看到的那一节走
    SkillShelf.bind(body);
    const pnav = $('.pnav', body);
    const mark = (id) => $$('.pnav a', body).forEach((x) => x.classList.toggle('on', x.getAttribute('href') === '#' + id));
    pnav.onclick = (e) => { const a = e.target.closest('a'); if (!a) return; e.preventDefault(); const sec = $(a.getAttribute('href'), body); if (!sec) return;
      PNAV_LOCK = Date.now() + 900; window.PNAV_CLICKED = sec.id; mark(sec.id); sec.scrollIntoView({ behavior: 'smooth', block: 'start' }); };
    if (!window.PNAV_SPY) {
      window.PNAV_SPY = true;
      const spy = (sc) => {
        if (Date.now() < (window.PNAV_LOCK || 0)) return;
        const host = $('#presetBody'); if (!host || !host.offsetParent) return;
        const secs = $$('.psec', host); if (!secs.length || !(sc === document.scrollingElement || sc.contains(host))) return;
        const top0 = sc === document.scrollingElement ? 0 : sc.getBoundingClientRect().top;
        let cur = secs[0]; for (const x of secs) { if (x.getBoundingClientRect().top - top0 <= 140) cur = x; }
        if (sc.scrollTop + sc.clientHeight >= sc.scrollHeight - 4) {   // 滚到底了：最后几节顶不到上面，以点过的那一节为准，没点过就高亮最后一节
          const clicked = window.PNAV_CLICKED && $('#' + window.PNAV_CLICKED, host);
          const vis = clicked && clicked.getBoundingClientRect().top < innerHeight - 60;
          cur = vis ? clicked : secs[secs.length - 1];
        }
        $$('.pnav a', host).forEach((a) => a.classList.toggle('on', a.getAttribute('href') === '#' + cur.id));
      };
      addEventListener('scroll', (e) => { const sc = e.target === document ? document.scrollingElement : e.target; if (!(sc instanceof Element)) return;
        cancelAnimationFrame(window.PNAV_RAF); window.PNAV_RAF = requestAnimationFrame(() => spy(sc)); }, { passive: true, capture: true });
    }
    // 主题
    $$('[data-theme-id]', body).forEach((b) => b.onclick = () => { applyTheme(b.dataset.themeId); toast(`已切换到「${THEMES.find((t) => t.id === b.dataset.themeId).name}」`); redraw(); });
    // 风格包
    $$('.mx input.num', body).forEach((i) => i.oninput = () => { const [n, a, b] = i.dataset.path.split('|'); const v = Number(i.value); if (b) looks[n][a][b] = v; else looks[n][a] = v; mark('looks'); });
    $$('[data-add]', body).forEach((b) => b.onclick = () => { const [n, g, k] = b.dataset.add.split('|'); (looks[n][g] ||= {})[k] = 0; mark('looks'); redraw(); });
    $$('[data-fav]', body).forEach((b) => b.onclick = () => { const n = b.dataset.fav, F = fav(); F.has(n) ? F.delete(n) : F.add(n); looks._常用 = names().filter((x) => F.has(x)); mark('looks'); redraw(); });
    $$('[data-dup]', body).forEach((b) => b.onclick = async () => { const k = b.dataset.dup; let n = k + '·副本', i = 2; while (looks[n]) n = `${k}·副本${i++}`; const name = await odInput('复制预设', '新预设名称', n, {action:'创建副本'}); if (!name || looks[name]) return; looks[name] = JSON.parse(JSON.stringify(looks[k])); delete looks[name]._来源; mark('looks'); redraw(); });
    $$('[data-del]', body).forEach((b) => b.onclick = async () => { const n = b.dataset.del; if (!await odConfirm('删除预设？', `保存后将删除「${n}」，旧版本会自动备份。`, '删除预设', {danger:true})) return; delete looks[n]; looks._常用 = (looks._常用 || []).filter((x) => x !== n); mark('looks'); redraw(); });
    // 音效
    const num = (id, k) => { $(id, body).oninput = (e) => { rules[k] = Number(e.target.value); mark('sfx_rules'); }; };
    num('#minGap', 'min_gap'); num('#sameGap', 'same_sound_gap'); num('#sfxVol', 'volume');
    $$('[data-kw]', body).forEach((i) => i.oninput = () => { kws[+i.dataset.kw][0] = i.value; mark('sfx_rules'); });
    $$('[data-kwv]', body).forEach((i) => i.onchange = () => { kws[+i.dataset.kwv][1] = i.value; mark('sfx_rules'); });
    $$('[data-rmkw]', body).forEach((b) => b.onclick = () => { kws.splice(+b.dataset.rmkw, 1); mark('sfx_rules'); redraw(); });
    $('#addKw', body).onclick = () => { kws.push(['', sfxNames[0] || '']); mark('sfx_rules'); redraw(); const ins = $$('[data-kw]', body); ins[ins.length - 1]?.focus(); };
    // 词表
    $$('[data-rmterm]', body).forEach((b) => b.onclick = () => { vocab.terms.splice(+b.dataset.rmterm, 1); mark('vocab'); redraw(); });
    $('#newTerm', body).onkeydown = (e) => { if (e.key !== 'Enter') return; const v = e.target.value.trim(); if (v && !vocab.terms.includes(v)) { vocab.terms.push(v); mark('vocab'); redraw(); $('#newTerm', body).focus(); } };
    $$('[data-fa]', body).forEach((i) => i.oninput = () => { fixes[+i.dataset.fa][0] = i.value; mark('vocab'); });
    $$('[data-fb]', body).forEach((i) => i.oninput = () => { fixes[+i.dataset.fb][1] = i.value; mark('vocab'); });
    $$('[data-rmfix]', body).forEach((b) => b.onclick = () => { fixes.splice(+b.dataset.rmfix, 1); mark('vocab'); redraw(); });
    $('#addFix', body).onclick = () => { fixes.push(['', '']); mark('vocab'); redraw(); const ins = $$('[data-fa]', body); ins[ins.length - 1]?.focus(); };
    // 保存 / 放弃
    $('#discard', body).onclick = async () => { if (await odConfirm('放弃未保存的修改？', '预设将恢复到上次保存的状态。', '放弃修改', {danger:true})) renderPresets(); };
    $('#saveAll', body).onclick = async (e) => {
      e.target.disabled = true; e.target.textContent = '保存中…';
      try {
        if (dirty.has('looks')) await api('/api/presets/looks', looks);
        if (dirty.has('sfx_rules')) { rules.keywords = Object.fromEntries(kws.filter(([k]) => k.trim()).map(([k, v]) => [k.trim(), v])); await api('/api/presets/sfx_rules', rules); }
        if (dirty.has('vocab')) { vocab.fixes = Object.fromEntries(fixes.filter(([a, b]) => a.trim() && b.trim()).map(([a, b]) => [a.trim(), b.trim()])); await api('/api/presets/vocab', vocab); }
        toast('已保存，之后的项目都会用上'); renderPresets();
      } catch (err) { toast('保存失败：' + err.message, true); e.target.disabled = false; e.target.textContent = '保存'; }
    };
  };
  draw();
}

function openPackagingUploadModal() {
  const box = modal(`<div class="row" style="justify-content:space-between;align-items:center;margin-bottom:10px">
      <h2 style="margin:0">上传自定义包装预设</h2>
      <a class="btn sm" href="/api/packaging/template-sample" download="onedraft-packaging-template.json">⬇ 下载 JSON 模板</a>
    </div>
    <p class="k" style="margin:0 0 12px">先下载标准 JSON 模板，修改 <code>id</code>、<code>name</code> 以及字幕、标题、小窗、音效等参数后上传，即可直接应用到剪辑项目中。</p>
    <div class="upload-drop" id="pkDrop">
      <div id="pkDropTxt">把 <b>.json</b> 文件拖到这里，或点击选择文件（也可直接在下方粘贴编辑）</div>
      <input type="file" id="pkFile" accept=".json,application/json" hidden>
    </div>
    <div class="upload-grid">
      <label class="f">预设 ID（留空则读取 JSON 里的 id）<input type="text" id="pkId" placeholder="如 custom-clean（小写英文/数字/连字符）"></label>
      <label class="f">预设名称（留空则读取 JSON 里的 name）<input type="text" id="pkName" placeholder="如 我的自定义包装"></label>
    </div>
    <label class="f" style="margin-top:10px">JSON 内容<textarea id="pkJson" rows="11" style="font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px" placeholder="选择 .json 文件会自动填入这里，也可以直接粘贴 JSON"></textarea></label>
    <label class="ck" style="margin-top:10px"><input type="checkbox" id="pkOver"> 覆盖同名的已上传自定义包装</label>
    <div id="pkErr" style="margin-top:8px"></div>
    <div class="row" style="margin-top:16px;justify-content:flex-end">
      <button class="btn" onclick="closeModal()">取消</button>
      <button class="btn primary" id="pkOk">校验并保存</button>
    </div>`);
  box.style.width = 'min(720px, 95vw)';
  const setErr = (m) => { $('#pkErr', box).innerHTML = m ? `<div class="banner err">${esc(m)}</div>` : ''; };
  const readFile = (f) => {
    if (!f) return;
    if (!/\.json$/i.test(f.name) && f.type !== 'application/json') return setErr('请选择 .json 文件');
    const r = new FileReader();
    r.onload = () => {
      const txt = String(r.result || '');
      $('#pkJson', box).value = txt;
      $('#pkDropTxt', box).innerHTML = `已加载：<b>${esc(f.name)}</b>（${(f.size / 1024).toFixed(1)} KB）· 可直接校验保存`;
      try {
        const obj = JSON.parse(txt);
        if (obj.id && !$('#pkId', box).value.trim()) $('#pkId', box).value = obj.id;
        if (obj.name && !$('#pkName', box).value.trim()) $('#pkName', box).value = obj.name;
        setErr('');
      } catch { setErr('文件内容不是合法 JSON，请检查下方文本框'); }
    };
    r.readAsText(f, 'utf-8');
  };
  const dz = $('#pkDrop', box);
  dz.onclick = () => $('#pkFile', box).click();
  $('#pkFile', box).onchange = (e) => readFile(e.target.files[0]);
  dz.ondragover = (e) => { e.preventDefault(); dz.classList.add('over'); };
  dz.ondragleave = () => dz.classList.remove('over');
  dz.ondrop = (e) => { e.preventDefault(); dz.classList.remove('over'); readFile(e.dataTransfer.files[0]); };
  $('#pkOk', box).onclick = async (e) => {
    const raw = $('#pkJson', box).value.trim();
    if (!raw) return setErr('请先选择 .json 文件或粘贴 JSON 内容');
    const btn = e.currentTarget; btn.disabled = true; btn.textContent = '校验并保存中…'; setErr('');
    try {
      const res = await api('/api/packaging/upload', {
        raw_json: raw, id: $('#pkId', box).value.trim(), name: $('#pkName', box).value.trim(),
        overwrite: $('#pkOver', box).checked,
      });
      closeModal();
      toast(`已上传自定义包装「${res.name}」（${res.id}）`);
      await refreshLib(true);
      if (state.sub === 'packaging') renderPackages($('#libBody'), 'mine');
    } catch (er) {
      setErr(er.message); btn.disabled = false; btn.textContent = '校验并保存';
    }
  };
}

function styleLabel(name) { return (LIB.styles.find((s) => s.name === name) || {}).label || name || '手绘标注'; }
function layoutLabel(name) { return ((LIB && LIB.layouts || []).find((x) => x.name === name) || {}).label || name || ''; }
function styleOptions(cur) {
  const o = (s) => `<option value="${s.name}" ${s.name === cur ? 'selected' : ''}>${esc(s.label)}</option>`;
  const fav = LIB.styles.filter((s) => s.fav), rest = LIB.styles.filter((s) => !s.fav);
  return `${fav.length ? `<optgroup label="★ 常用">${fav.map(o).join('')}</optgroup>` : ''}${styleGroups().map(([c, arr]) => `<optgroup label="${esc(c)}">${arr.map(o).join('')}</optgroup>`).join('')}`;
}
// 风格不再分类，非常用的全部放一组，按名字排
function styleGroups() {
  const arr = LIB.styles.filter((s) => !s.fav).sort((a, b) => a.label.localeCompare(b.label, 'zh'));
  return arr.length ? [['更多', arr]] : [];
}

// Windows 桌面版的窗口是包里 Chromium 的应用窗口，不是系统浏览器：从它里面打开新窗口的链接（拆解报告、官网、GitHub），出来的是一个没有书签、
// 也没有登录态的光秃秃的浏览器窗口。这些链接交给本地服务用系统默认浏览器打开（macOS 的窗口自己就是这么做的）。
// 管：会开新窗口的链接（target=_blank）和站外的 http / https 链接；不管：带 download 的下载（照常下载）和本站的普通链接。
function winExternalLinks() {
  const C = window.APP_CFG || {};
  if (!(C.is_desktop && C.platform === 'win32')) return;
  document.addEventListener('click', (e) => {
    const a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a || a.hasAttribute('download') || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    let u; try { u = new URL(a.getAttribute('href'), location.href); } catch { return; }
    if (!/^https?:$/.test(u.protocol)) return;
    const blank = (a.getAttribute('target') || '').toLowerCase() === '_blank';
    if (!blank && u.host === location.host) return;
    e.preventDefault();
    api('/api/open-external', { url: u.href }).catch((err) => toast(`没能用系统浏览器打开：${err.message}`, true));
  }, true);   // 捕获阶段：卡片自己的 onclick 里有 stopPropagation，冒泡阶段收不到
}

// ---------------- 启动 ----------------
applyTheme();
(async () => {
  try { window.APP_CFG = await api('/api/config'); } catch (e) { window.APP_CFG = {}; }
  winExternalLinks();
  odInitDesktopMode(); odObserveMedia();
  setTimeout(() => odCheckUpdate(false), 2500);
  try {
    LIB = await api('/api/library');
    state.style = (LIB.styles.find((s) => s.fav) || LIB.styles[0] || {}).name || state.style;
    { const en = LIB.brand.en || 'OneDraft', m = en.match(/^([A-Z][a-z]+)(.*)$/); $('#brandEn').innerHTML = m && m[2] ? `<i class="wm1">${esc(m[1])}</i><i class="wm2">${esc(m[2])}</i>` : esc(en); } document.title = `${LIB.brand.en} · 从选题到成片`;   // 顶栏不再显示「剪辑工作台」
  } catch (e) { toast('素材库加载失败：' + e.message, true); }
  await loadProjects();
  const requested = new URLSearchParams(location.search).get('project');
  const linked = PLIST.find(p=>p.id===requested&&!p.archived);
  const t = linked||PLIST.find((p) => !p.archived);
  if (t && !state.pid) openProject(t.id);
  // 12-09：刷新后回到上次的页面、筛选和滚动位置
  let ui = {}; try { ui = JSON.parse(localStorage.getItem('od-ui') || '{}'); } catch {}
  ['bdFit', 'bdCreator', 'bdSort', 'sub'].forEach((k) => { if (ui[k] !== undefined) state[k] = ui[k]; });
  if (ui.sub) $$('#libNav button').forEach((x) => x.classList.toggle('on', x.dataset.sub === ui.sub));
  let tab = 'home'; try { tab = localStorage.getItem('od-tab') || 'home'; } catch {}
  if (!$(`.top nav button[data-tab="${tab}"]`) || $(`.top nav button[data-tab="${tab}"]`).style.display === 'none') tab = 'home';
  {
    showTab(linked?'projects':tab, !!LIB);
    if (!linked && ui.scroll && ui.tab === tab) { let n = 0; const go = () => { if (document.documentElement.scrollHeight > ui.scroll + innerHeight * 0.5 || n++ > 20) scrollTo(0, ui.scroll); else setTimeout(go, 150); }; setTimeout(go, 200); }
  }
  addEventListener('beforeunload', () => { try { localStorage.setItem('od-ui', JSON.stringify({ tab: state.tab, scroll: scrollY, bdFit: state.bdFit, bdCreator: state.bdCreator, bdSort: state.bdSort, sub: state.sub })); } catch {} });
})();


// ---------- 对标库卡片 → 转选题（12-08） ----------
const BD_USE = { topic: ['参考写选题', '新建一张选题卡片，附上这条对标作参考，文案 Skill 领取后写我们自己的稿子。'],
  replicate: ['照它复刻', '新建一张选题卡片，文案 Skill 照这条对标的结构复刻成你的视频文案。'],
  derive: ['二创这条', '新建一张选题卡片，文案 Skill 把这条对标改写成你的视频文案。'] };
function bdToTopic(b) {
  if (!b) return;
  let intent = 'topic', asp = '9x16';
  const box = modal(`<h2>转为选题</h2>
    <div class="banner info big" id="tDesc">${BD_USE.topic[1]}</div>
    <ul class="cuselist"><li><b>${esc(b.title || '')}</b> · ${esc(b.source.creator || '')}${b.source.likes ? ` · ♥ ${esc(b.source.likes)}` : ''}</li></ul>
    <div class="row" style="margin-top:10px"><span class="k">用法</span><div class="seg" id="tI">${Object.entries(BD_USE).map(([k, v]) => `<button data-i="${k}" class="${k === 'topic' ? 'on' : ''}">${v[0]}</button>`).join('')}</div></div>
    <label class="f" style="margin-top:10px">选题名（可改）<input type="text" id="tTopic" value="${esc(b.title || '')}"></label>
    <label class="f" style="margin-top:10px">补充说明（想怎么写、给谁看，可不填）<textarea id="tNote" rows="3"></textarea></label>
    <div class="row" style="margin-top:10px"><span class="k">画幅</span><div class="seg" id="tA"><button data-a="9x16" class="on">竖版 9:16</button><button data-a="16x9">横版 16:9</button></div></div>
    <div id="tE"></div>
    <div class="row" style="margin-top:16px;justify-content:flex-end"><button class="btn" onclick="closeModal()">取消</button><button class="btn primary big" id="tOk">确定</button></div>`);
  box.style.width = 'min(640px, 94vw)';
  $$('#tI button', box).forEach((x) => x.onclick = () => { intent = x.dataset.i; $$('#tI button', box).forEach((y) => y.classList.toggle('on', y === x)); $('#tDesc', box).textContent = BD_USE[intent][1]; });
  $$('#tA button', box).forEach((x) => x.onclick = () => { asp = x.dataset.a; $$('#tA button', box).forEach((y) => y.classList.toggle('on', y === x)); });
  $('#tOk', box).onclick = async (e) => {
    e.target.disabled = true;
    try {
      const r = await api(`/api/breakdowns/${encodeURIComponent(b.id)}/to-topic`, { intent, topic: $('#tTopic', box).value, note: $('#tNote', box).value, aspect: asp });
      const b2 = modal(`<h2>已建好选题卡片</h2>
        <div class="banner ok big">卡片 <b>${esc(r.id)}</b> 已经在「草稿」页的「选题」栏。</div>
        <div class="row" style="margin-top:14px;justify-content:flex-end"><button class="btn" onclick="closeModal()">留在对标库</button><button class="btn" id="tGo">去草稿页</button><button class="btn primary big" id="tCopy">✍️ 现在就写稿</button></div>`);
      b2.style.width = 'min(640px, 94vw)';
      $('#tCopy', b2).onclick = () => { showTab('drafts'); openWriter(r.id, 'voice'); };   // 12-10 直接在工作台写稿
      $('#tGo', b2).onclick = () => { closeModal(); showTab('drafts'); };
    } catch (er) { $('#tE', box).innerHTML = `<div class="banner err big">${esc(er.message)}</div>`; e.target.disabled = false; }
  };
}


// ---------- 对标库卡片：归档 / 删除（12-08，悬停才显示） ----------
function bdBindManage(root, inModal) {
  $$('[data-arch]', root).forEach((x) => x.onclick = async (e) => {
    e.stopPropagation(); const b = LIB.breakdowns.find((y) => y.id === x.dataset.arch); if (!b) return;
    try { const r = await api(`/api/breakdowns/${encodeURIComponent(b.id)}/archive`, { archived: !b.archived });
      b.archived = r.archived; if (inModal) closeModal(); renderBreakdowns(); toast(r.archived ? '已归档，在「已归档」里能找到' : '已取消归档'); }
    catch (er) { toast(er.message, true); } });
  $$('[data-del]', root).forEach((x) => x.onclick = async (e) => {
    e.stopPropagation();
    const b = LIB.breakdowns.find(y => y.id === x.dataset.del);
    if (!b || !await odConfirm('删除这条对标？',
      `「${b.title || b.id}」的文件将移入 breakdown/_trash/，可以手动恢复。已收录的素材不受影响。`,
      '删除对标', {danger:true})) return;
    x.disabled = true;
    try {
      await api(`/api/breakdowns/${encodeURIComponent(b.id)}/delete`, {});
      LIB = {...LIB, breakdowns: LIB.breakdowns.filter(y => y.id !== b.id)};
      if (inModal && x.isConnected) closeModal();
      renderBreakdowns();
      toast('已删除');
    } catch (er) { toast(er.message, true); x.disabled = false; }
  });
}

// ---------------- 12-20 时间线画布：详情栏渲染 + 素材轨增量绘制 + 素材操作 ----------------
// 12-20 第二期：B-roll 的全部能力搬进画布；12-21 起项目页下方那块「获取更多素材（B-roll）」面板撤掉，逐句配素材只在这里。
// 时间线标题右侧的工具条（统计 / 显示全部句子 / AI 帮我挑句子 / 重新剪 / 素材来源）和点开一句后的详情栏（搜一批 / 候选挑选 /
// 用 AI 动效 / 重新生成动效 / 不要素材 / 本地文件 / 改回原来的画面）调的都是 /broll 接口的动作（和原来的面板一样）。
// 操作成功后整页重渲染；只有「搜一批」不整页重渲染——只重画详情栏，保住输入框焦点，方便改词再搜。
const TL_VT = { aroll: '出镜', screen: '录屏', layout: '版式', broll: '素材 / B-roll' };
// 剪辑方案里每一段的作用（成片重剪）：原片取舍条、方案明细、详情栏共用一个说法
const TL_ROLE = { hook: '钩子', pain: '痛点', concept: '概念', point: '要点', demo: '演示', pitfall: '避坑', summary: '总结', cta: '行动号召' };

// 这句现在是什么画面：块上、悬停、详情栏标题共用一个说法。块窄，块上用短说法（第三个）；选了还没剪进成片的，块上第二行开头带一个「待…」（第四个）
// r.clip = work 里有这句的片段文件（详情栏能预览）；r.stale = 选了之后又改过、还没重新剪（后端记的；旧数据没这个字段 = 没改过）。
// 先看现在选的是什么，再看剪没剪：片段文件在但选择改过了，算「待剪 / 待生成」，不算完成。
function tlFxState(r) {
  if (r.off) return ['off', '不用素材'];
  const has = !!r.clip, site = (r.pick && r.pick.site) || '素材站';
  if (r.motion) return has && !r.stale ? ['clip', 'AI 动效'] : ['motion', 'AI 动效 · ' + (has ? '待剪' : '待生成'), 'AI 动效', has ? '待剪' : '待生成'];
  if (r.local) return has && !r.stale ? ['clip', '本地文件'] : ['local', '本地文件 · 待剪', '本地文件', '待剪'];
  if (r.pick) return has && !r.stale ? ['clip', site] : ['pick', site + ' · 已挑未剪', site, '待剪'];
  return ['none', '还没配', '还没配', '点这里配画面'];
}

// 详情栏里候选缩略图悬停播放预览；搜索词框里按回车 = 搜一批 / 改成素材
document.addEventListener('mouseover', (e) => {
  const c = e.target.closest && e.target.closest('#tlInsp .br-cand[data-url]');
  if (!c || c.querySelector('video')) return;
  const v = document.createElement('video'); v.src = c.dataset.url; v.muted = true; v.loop = true; v.playsInline = true; v.autoplay = true; c.appendChild(v);
});
document.addEventListener('mouseout', (e) => {
  const c = e.target.closest && e.target.closest('#tlInsp .br-cand[data-url]');
  if (c && !c.contains(e.relatedTarget)) { const v = c.querySelector('video'); if (v) v.remove(); }
});
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Enter' || e.isComposing || !e.target || e.target.id !== 'inspQ') return;
  const b = document.querySelector('#tlInsp [data-fx="search"], #tlInsp [data-fx="add"]:not([disabled])');
  if (b) { e.preventDefault(); b.click(); }
});
document.addEventListener('click', (e) => {
  const img = e.target.closest && e.target.closest('[data-img-zoom]');
  if (!img) return;
  e.stopPropagation();
  const src = img.dataset.imgZoom || img.getAttribute('src') || '';
  if (!src) return;
  const title = img.getAttribute('alt') || img.getAttribute('title') || '图片预览';
  modal(
    `<div style="display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:12px">` +
      `<h3 style="margin:0;font-size:15px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(title)}</h3>` +
      `<button class="btn sm" onclick="closeModal()">关闭</button>` +
    `</div>` +
    `<div style="text-align:center;background:#111;border-radius:10px;padding:8px">` +
      `<img src="${esc(src)}" alt="${esc(title)}" style="max-width:100%;max-height:76vh;object-fit:contain;border-radius:6px;display:block;margin:0 auto">` +
    `</div>`
  );
});

// 全局弹出面板 / 下拉菜单统一收起（点击面板外部、选中菜单项或按 Esc）
document.addEventListener('pointerdown', (e) => {
  const t = e.target;
  if (!t || !t.closest) return;
  document.querySelectorAll('details.br-more[open], details[data-pop-menu][open]').forEach((d) => {
    if (!d.contains(t)) d.removeAttribute('open');
  });
  const um = document.getElementById('uModes');
  if (um && !um.hidden && !um.contains(t) && !t.closest('#uMode')) um.hidden = true;
  const wp = document.getElementById('wfPop');
  if (wp && !wp.hidden && !wp.contains(t) && !t.closest('#wfDoc')) wp.hidden = true;
  const dock = document.querySelector('.plist-dock.open');
  if (dock && !dock.contains(t)) dock.classList.remove('open');
}, true);
document.addEventListener('click', (e) => {
  const btn = e.target && e.target.closest ? e.target.closest('details.br-more[open] .br-menu button') : null;
  if (btn) {
    const d = btn.closest('details.br-more');
    if (d) setTimeout(() => d.removeAttribute('open'), 0);
  }
});
document.addEventListener('keydown', (e) => {
  if (e.key !== 'Escape' || e.isComposing) return;
  let closed = false;
  document.querySelectorAll('details.br-more[open], details[data-pop-menu][open]').forEach((d) => {
    d.removeAttribute('open'); closed = true;
  });
  const um = document.getElementById('uModes');
  if (um && !um.hidden) { um.hidden = true; closed = true; }
  const wp = document.getElementById('wfPop');
  if (wp && !wp.hidden) { wp.hidden = true; closed = true; }
  const dock = document.querySelector('.plist-dock.open');
  if (dock) { dock.classList.remove('open'); closed = true; }
  if (!closed) {
    const m = document.getElementById('modal');
    if (m && !m.hidden && typeof closeModal === 'function') closeModal();
  }
});

function tlBlockNavInfo(sel, D, TL, BD) {
  if (!sel || !sel.kind) return null;
  let list = [];
  let match = () => false;
  const lines = (TL && Array.isArray(TL.lines) && TL.lines.length) ? TL.lines : ((D && D.script && D.script.lines) || []);
  if (sel.kind === 'cap' || sel.kind === 'cap2') {
    const caps = Array.isArray(D && D.captions) ? D.captions : [];
    list = caps.map((_, i) => ({ kind: sel.kind, i }));
    match = (x) => x.i === sel.i;
  } else if (sel.kind === 'fx' && BD && Array.isArray(BD.rows)) {
    const rowsAll = BD.rows.filter((r) => !TL || !TL.al || TL.al[r.id]);
    const act = rowsAll.filter((r) => r.broll);
    const use = (window.TL_FX_ALL || !act.some((r) => r.id === sel.id)) ? rowsAll : act;
    list = use.map((r) => ({ kind: 'fx', id: r.id }));
    match = (x) => x.id === sel.id;
  } else if (sel.kind === 'line') {
    const use = (TL && TL.al && Object.keys(TL.al).length) ? lines.filter((l) => TL.al[l.id]) : lines;
    list = use.map((l) => ({ kind: 'line', id: l.id }));
    match = (x) => x.id === sel.id;
  } else if (sel.kind === 'screen' && TL && Array.isArray(TL.slots)) {
    list = TL.slots.map((s) => ({ kind: 'screen', key: s.key }));
    match = (x) => x.key === sel.key;
  } else if (sel.kind === 'pfx') {
    list = lines.filter((l) => l.aroll_fx && (!TL || !TL.al || TL.al[l.id])).map((l) => ({ kind: 'pfx', id: l.id }));
    match = (x) => x.id === sel.id;
  } else if (sel.kind === 'camfx') {
    list = lines.filter((l) => (typeof l.camera === 'string' ? l.camera : (l.camera && l.camera.mode)) && (!TL || !TL.al || TL.al[l.id])).map((l) => ({ kind: 'camfx', id: l.id }));
    match = (x) => x.id === sel.id;
  } else if (sel.kind === 'sfx') {
    lines.forEach((l) => {
      if ((TL && TL.al && !TL.al[l.id]) || !Array.isArray(l.sfx)) return;
      l.sfx.forEach((name) => list.push({ kind: 'sfx', id: l.id, name: String(name) }));
    });
    match = (x) => x.id === sel.id && x.name === sel.name;
  } else if (sel.kind === 'kw') {
    lines.forEach((l) => {
      if (TL && TL.al && !TL.al[l.id]) return;
      const fx = (l.kw_fx && typeof l.kw_fx === 'object') ? l.kw_fx : {};
      const marks = Array.isArray(l.marks) ? l.marks : [];
      const kws = Array.isArray(l.keywords) ? l.keywords : [];
      const words = [...new Set([...marks, ...kws, ...Object.keys(fx)].map((w) => String(w || '').trim()).filter(Boolean))];
      words.forEach((word) => list.push({ kind: 'kw', id: l.id, word }));
    });
    match = (x) => x.id === sel.id && x.word === sel.word;
  } else if (sel.kind === 'seg' && TL && TL.src && Array.isArray(TL.src.segs)) {
    list = TL.src.segs.map((_, i) => ({ kind: 'seg', i }));
    match = (x) => x.i === sel.i;
  } else if (sel.kind === 'ov' && TL && TL.src) {
    if (sel.k === 'fast') {
      (TL.src.cuts || []).forEach((c, i) => { if (Number(c && c.v) > 0) list.push({ kind: 'ov', k: 'fast', i }); });
    } else {
      (TL.src.removed || []).forEach((_, i) => list.push({ kind: 'ov', k: sel.k || 'cut', i }));
    }
    match = (x) => x.i === sel.i;
  }
  const idx = list.findIndex(match);
  if (idx < 0 || list.length <= 1) return null;
  return {
    idx,
    total: list.length,
    prev: idx > 0 ? list[idx - 1] : null,
    next: idx < list.length - 1 ? list[idx + 1] : null,
  };
}

function tlInspHTML(pid, p, D, TL, BD, running) {
  const sel = state.selBlock || {};
  const missSlot = (v) => !(Array.isArray(v) ? v : typeof v === 'object' && v ? [v] : v ? [{ file: v, start: 0 }] : []).filter((x) => x && x.file).length;
  const escq = (s) => esc(String(s ?? ''));
  const nav = tlBlockNavInfo(sel, D, TL, BD);
  const idxHTML = nav ? `<span class="tl-insp-idx">${nav.idx + 1}/${nav.total}</span>` : '';
  const navGroup = (withIndex) => nav
    ? '<span class="tl-insp-nav">' + (withIndex ? idxHTML : '') +
      '<button type="button" class="btn sm ghost" data-tl-nav="prev"' + (nav.prev ? '' : ' disabled') + ' title="切换到上一条">‹ 上一条</button>' +
      '<button type="button" class="btn sm ghost" data-tl-nav="next"' + (nav.next ? '' : ' disabled') + ' title="切换到下一条">下一条 ›</button></span>'
    : '';
  const navHTML = navGroup(true);
  const spokenHead = (title, text) => `<div class="tl-insp-h tl-spoken-head"><b title="${escq(title)}">${escq(title)}</b>${navGroup(false)}</div>
    <div class="tl-insp-req tl-spoken-row"><span class="tl-spoken-text">口播：${escq(text)}</span>${idxHTML}</div>`;
  const head = (t) => '<div class="tl-insp-h"><b>' + esc(t) + '</b>' + navHTML + '</div>';
  const req = (t) => '<div class="tl-insp-req">' + escq(t) + '</div>';
  const empty = (t) => '<div class="tl-empty">' + escq(t) + '</div>';
  const addq = (id) => '<div class="fx-addq"><input id="inspQ" placeholder="想要什么画面（中英文都行），留空 = 按这句口播配"><button class="btn sm" data-fx="add" data-id="' + escq(id) + '"' + (running ? ' disabled' : '') + '>改成素材画面</button></div>';
  const H = [];
  if (sel.kind === 'bgcard') {
    const bgc = Object.assign({ enabled: false, template: 'aurora-card', frame_ratio: 'auto', fit: 'cover', valign: 'center', broll_mode: 'auto', title: '', brand: '' }, (p.bg_card && typeof p.bg_card === 'object') ? p.bg_card : {});
    const tpls = (LIB && Array.isArray(LIB.bg_cards) && LIB.bg_cards.length) ? LIB.bg_cards : [
      { id: 'aurora-card', name: '流光极简框', desc: '深色流光渐变 + 磨砂圆角框' },
      { id: 'grid-tape', name: '手帐胶带框', desc: '暖白网格纸 + 半透明胶带拍立得框' },
      { id: 'macos-window', name: 'macOS 窗口', desc: '柔彩渐变 + 拟物浏览器/窗口边框' },
      { id: 'dark-viewfinder', name: '复古取景框', desc: '暗色胶片微粒 + 相机取景器 HUD' },
      { id: 'cyber-grid', name: '科技脉冲网格', desc: '深蓝脉冲光格 + 霓虹青科技 HUD 框' },
      { id: 'editorial-paper', name: '杂志画报框', desc: '暖米白美术纸微光 + 极细黑线双框' },
      { id: 'sunset-glow', name: '日落氛围光', desc: '暖橘粉紫流动光晕 + 柔白玻璃卡片框' },
      { id: 'neon-glass', name: '赛博霓虹玻璃', desc: '深紫品红流动极光 + 霓虹发光圆角框' }
    ];
    const opt = (vals, cur) => vals.map(([v, l]) => `<option value="${escq(v)}"${cur === v ? ' selected' : ''}>${escq(l)}</option>`).join('');
    const pvHtml = (t) => t.custom
      ? `<div class="bgc-pv bgc-pv-custom" style="${t.thumb_url ? `background-image:url('${escq(t.thumb_url)}')` : ''}"><div class="bgc-pv-win"></div><span class="bgc-tag">自定义</span></div>`
      : `<div class="bgc-pv pv-${escq(t.id)}"><div class="bgc-pv-win"></div></div>`;
    H.push(head('动态背景卡 · 全片底轨'));
    H.push(`<div class="bgc-top"><label class="bgc-toggle"><input type="checkbox" data-bgc-k="enabled" ${bgc.enabled ? 'checked' : ''}><span>启用全片动态背景卡（0%–100% 循环铺底 + 模拟视频框）</span></label><button type="button" class="btn sm ghost" data-bgc="open-lib">＋ 去素材库上传自定义背景卡</button></div>`);
    H.push('<div class="bgc-grid">' + tpls.map((t) => `<button type="button" class="bgc-card${bgc.template === t.id ? ' on' : ''}" data-bgc="pick" data-tpl="${escq(t.id)}">${pvHtml(t)}<b>${escq(t.name)}</b><small>${escq(t.desc || '')}</small></button>`).join('') + '</div>');
    H.push(`<div class="bgc-controls">
      <label><span>视频框比例</span><select data-bgc-k="frame_ratio">${opt([['auto', '自动（跟随主视频）'], ['1:1', '1:1 正方'], ['3:4', '3:4 竖框'], ['4:3', '4:3 横框'], ['16:9', '16:9 宽屏'], ['9:16', '9:16 竖屏']], bgc.frame_ratio || 'auto')}</select></label>
      <label><span>画面填充</span><select data-bgc-k="fit">${opt([['cover', '铺满裁切（无黑边）'], ['contain', '完整显示（不裁切）']], bgc.fit || 'cover')}</select></label>
      <label><span>窗口位置</span><select data-bgc-k="valign">${opt([['center', '居中（避开字幕区）'], ['top', '偏上（下方留字幕区）']], bgc.valign || 'center')}</select></label>
      <label><span>素材 / 录屏策略</span><select data-bgc-k="broll_mode">${opt([['auto', '智能按比例（不匹配装框 / 匹配全屏）'], ['frame', '全部装进背景卡框'], ['full', '全部全屏盖住背景卡']], bgc.broll_mode || 'auto')}</select></label>
      <label><span>顶部标题（可选）</span><input type="text" data-bgc-k="title" value="${escq(bgc.title || '')}" placeholder="如：效率工具分享 / 窗口标题"></label>
      <label><span>角标文字（可选）</span><input type="text" data-bgc-k="brand" value="${escq(bgc.brand || '')}" placeholder="如：@PandoraReads / REC"></label>
    </div>`);
    H.push(`<div class="insp-btns" style="margin-top:10px"><button class="btn sm" data-bgc="save">保存设置</button><button class="btn sm primary" data-bgc="rerender"${running ? ' disabled' : ''}>▶ 保存并重渲预览</button></div>`);
    H.push('<div class="tl-insp-note">动效版式（Motion）天然匹配画布比例，会自动全屏盖住背景卡；素材和录屏在「智能按比例」模式下，仅当原片比例与画布差异较大时才装进视频框。推送剪映后会自动生成「背景」循环轨与「背景卡边框」透明遮罩轨。</div>');
    return H.join('');
  }
  if (sel.kind === 'pfx' || sel.kind === 'camfx' || sel.kind === 'sfx' || sel.kind === 'kw' || sel.kind === 'cap' || sel.kind === 'cap2') {
    const lines = (D.script && D.script.lines) || [];
    if (sel.kind === 'cap' || sel.kind === 'cap2') {
      const c = (Array.isArray(D.captions) ? D.captions : [])[sel.i];
      if (!c) return empty('这条字幕已不存在。');
      const bi = (D.bilingual && typeof D.bilingual === 'object') ? D.bilingual : {};
      const biIt = (Array.isArray(bi.items) ? bi.items : [])[sel.i] || null;
      const label = sel.kind === 'cap2' ? '译文字幕' : '主字幕';
      const text = sel.kind === 'cap2' ? biIt?.text : c.text;
      H.push(`<div class="tl-insp-h tl-spoken-head"><b>${label} · ${c.start.toFixed(1)}–${c.end.toFixed(1)}s</b>${navGroup(false)}</div>
        <div class="tl-insp-req tl-spoken-row"><span class="tl-spoken-text" title="${escq(text)}">${escq(text || '（空字幕）')}</span>${idxHTML}</div>`);
      H.push(TimelineUI.textEffects(D,sel,running));
      if (bi.enabled) {
        H.push(`<div class="insp-bi-box"><div class="insp-bi-h"><span>译文（${escq(bi.lang || 'English')}）</span>${biIt && biIt.manual ? '<span class="chip">已手动修改</span>' : ''}${biIt && biIt.stale ? '<span class="chip" style="color:var(--warn)">待同步</span>' : ''}</div><textarea id="inspBiTxt" rows="1" placeholder="输入译文或点下方重译">${escq((biIt && biIt.text) || '')}</textarea><div class="insp-btns"><button class="btn sm primary" data-lfx="bi-save" data-i="${sel.i}">保存译文</button><button class="btn sm" data-lfx="bi-retranslate-one" data-i="${sel.i}">↻ 重译此条</button><button class="btn sm" data-lfx="bi-retranslate-all">✨ 重译全部</button><button class="btn sm ghost" data-lfx="bi-style">🎨 调样式</button></div></div>`);
      }
      H.push('<div class="insp-btns"><button class="btn sm" data-lfx="polish-cap">✨ AI 精修全部主字幕</button>' + (D.draft_id ? '<button class="btn sm" data-lfx="jump-dir">✎ 去导演稿改文案</button>' : '') + '</div>');
      H.push('<div class="tl-insp-note">字幕按配音逐字对齐生成；推送到剪映后主字幕与译文字幕会生成两条独立文字轨。</div>');
      return H.join('');
    }
    const idx = lines.findIndex((x) => x.id === sel.id);
    const l = idx >= 0 ? lines[idx] : null;
    if (!l) return empty('找不到对应的导演稿句子。');
    const lib = LIB || window.LIB || {};
    if (sel.kind === 'pfx') {
      const cur = l.aroll_fx?.name || l.aroll_fx || '';
      const seen = new Set();
      const fxList = (lib.effects || lib.video_effects || []).map((x) => typeof x === 'string' ? { name: x, vip: false, fav: false } : x)
        .filter((x) => x && x.name && !seen.has(x.name) && seen.add(x.name));
      const hasCur = cur && seen.has(cur);
      const localFx = fxList.filter((x) => x.local);
      const favFx = fxList.filter((x) => x.cached), otherFx = fxList.filter((x) => !x.cached && !x.local);
      const optOf = (x) => `<option value="${escq(x.name)}" ${x.name === cur ? 'selected' : ''}>${escq(x.name)}${x.vip ? '（VIP）' : ''}</option>`;
      const optHtml = (cur && !hasCur ? `<option value="${escq(cur)}" selected>${escq(cur)}（当前）</option>` : '')
        + (localFx.length ? `<optgroup label="本地口播强调 · 可预览">${localFx.map(optOf).join('')}</optgroup>` : '')
        + (favFx.length ? `<optgroup label="剪映已缓存">${favFx.map(optOf).join('')}</optgroup>` : '')
        + (otherFx.length ? `<optgroup label="剪映其他特效 · 使用前确认下载（${otherFx.length}）">${otherFx.map(optOf).join('')}</optgroup>` : '');
      H.push(spokenHead(`人物特效 · ${l.id}`, l.text));
      H.push(`<div class="tl-insp-sel"><span>特效名称</span><select id="lfxVal">${optHtml || `<option value="${escq(cur)}">${escq(cur || '暂无人物特效')}</option>`}</select><button class="btn sm primary" data-lfx="save" data-kind="aroll_fx" data-id="${escq(l.id)}">保存重选</button><button class="btn sm danger" data-lfx="delete" data-kind="aroll_fx" data-id="${escq(l.id)}">🗑 删除</button>${D.draft_id ? '<button class="btn sm ghost" data-lfx="jump-dir">✎ 打开导演稿</button>' : ''}</div>`);
      return H.join('');
    }
    if (sel.kind === 'camfx') {
      const cur = typeof l.camera === 'string' ? l.camera : ((l.camera && l.camera.mode) || '');
      const camOpts = [['punch_in', '硬切放大'], ['push_in', '缓慢推近'], ['pull_out', '缓慢拉远']];
      H.push(spokenHead(`出镜运镜 · ${l.id}`, l.text));
      H.push(`<div class="tl-insp-sel"><span>运镜方式</span><select id="lfxVal">${camOpts.map(([k, lb]) => `<option value="${k}" ${k === cur ? 'selected' : ''}>${lb}</option>`).join('')}</select><button class="btn sm primary" data-lfx="save" data-kind="camera" data-id="${escq(l.id)}">保存</button><button class="btn sm danger" data-lfx="delete" data-kind="camera" data-id="${escq(l.id)}">🗑 删除</button>${D.draft_id ? '<button class="btn sm ghost" data-lfx="jump-dir">✎ 打开导演稿</button>' : ''}</div>`);
      if (l.camera?.planned) {
        const info = [TimelineUI.cameraLabel(l.camera), l.camera.word && '说到「'+l.camera.word+'」时开始',
          l.camera.until && l.camera.until!==l.id && '持续至 '+l.camera.until, l.camera.why].filter(Boolean);
        H.push('<div class="tl-insp-note">'+esc(info.join(' · '))+'</div>');
      }
      return H.join('');
    }
    if (sel.kind === 'sfx') {
      const cur = sel.name || '';
      const seen = new Set();
      const sfxList = (lib.audio || []).filter((a) => a.sub === 'sound_effect' && a.name).slice()
        .sort((a, b) => (b.cache_file ? 1 : 0) - (a.cache_file ? 1 : 0) || (b.drafts?.length || 0) - (a.drafts?.length || 0))
        .filter((a) => !seen.has(a.name) && seen.add(a.name));
      const hasCur = cur && seen.has(cur);
      const optHtml = (cur && !hasCur ? `<option value="${escq(cur)}" selected>${escq(cur)}（当前）</option>` : '')
        + sfxList.map((a) => `<option value="${escq(a.name)}" ${a.name === cur ? 'selected' : ''}>${escq(a.name)}${a.cache_file ? '' : '（未缓存）'}</option>`).join('');
      H.push(spokenHead(`音效 · ${l.id}`, l.text));
      H.push(`<div class="tl-insp-sel"><span>音效名称</span><select id="lfxVal">${optHtml || `<option value="${escq(cur)}">${escq(cur || '素材库暂无音效')}</option>`}</select><button class="btn sm" data-lfx="play-sfx" data-name="${escq(cur)}">▶ 试听</button><button class="btn sm primary" data-lfx="save" data-kind="sfx" data-id="${escq(l.id)}" data-old="${escq(cur)}">保存重选</button><button class="btn sm danger" data-lfx="delete" data-kind="sfx" data-id="${escq(l.id)}" data-name="${escq(cur)}">🗑 删除</button>${D.draft_id ? '<button class="btn sm ghost" data-lfx="jump-dir">✎ 打开导演稿</button>' : ''}</div>`);
      return H.join('');
    }
    if (sel.kind === 'kw') {
      const word = sel.word || '';
      const val = (l.kw_fx || {})[word] || {};
      const isMark = Array.isArray(l.marks) && l.marks.includes(word);
      H.push(spokenHead(`关键词 · ${l.id}「${word}」${isMark ? '（你划的重点）' : '（自动重点词）'}`, l.text));
      H.push(TimelineUI.textEffects(D,sel,running,val));
      return H.join('');
    }
  }
  // 12-21 主素材 / 摄像头 / 配音 / 原片时间的每一句和区间：没有导演稿的项目（和所有模式的主素材）也在时间线里选文件、看说明
  if (sel.kind === 'main' || sel.kind === 'cam' || sel.kind === 'aud') {
    const SCM = p.mode === 'screencast', RWM = p.mode === 'rework', TTSM = p.mode === 'tts', raw = (D.files || {}).raw || [];
    const vids = raw.filter((f) => /\.(mp4|mov|m4v|mkv|webm)$/i.test(f)), auds = raw.filter((f) => /\.(m4a|mp3|wav|aac|flac|ogg)$/i.test(f));
    const opts = (cur, list, blank) => '<option value="">' + blank + '</option>' + (cur && !list.includes(cur) ? [cur] : list).map((f) => '<option' + (f === cur ? ' selected' : '') + '>' + escq(f) + '</option>').join('');
    const ran = (s) => ((D.status || {}).stages || {})[s] || {};
    const MN = SCM ? '讲解录屏' : RWM ? '原片视频' : '口播视频';
    const addSpeaker = TrackEditor.enabled(D) && !D.tracks.aroll_shots.length && !running
      ? '<button type="button" class="btn sm" data-add-speaker>添加局部出镜</button>' : '';
    if (sel.kind === 'main' && !TTSM) {
      H.push(head(MN + ' · 基准轨'), addSpeaker);
      H.push('<div class="tl-insp-sel"><span>用哪条视频</span><select data-k="aroll">' + opts(p.aroll, vids, '（选一个）') + '</select></div>');
      H.push('<div class="tl-insp-note">' + (p.aroll && !vids.includes(p.aroll) ? '⚠ 选中的「' + escq(p.aroll) + '」不在素材池里了（改名或删了）：重新选一条、把视频拖到这个块上，或把文件放回项目文件夹。' : '') +
        '全片的长度和字幕都按它来：字幕逐字对齐它的声音，其他画面排在它上面。也可以从素材池直接拖视频到这个块上。' +
        (vids.length ? '' : '素材池里还没有视频：先把文件传上去。') +
        (['done', 'error'].includes(ran('transcribe').state) ? '换文件以后，点「' + escq(ran('transcribe').name || '转写口播') + '」那一步的 ↻ 重跑，转写和后面的步骤才会按新文件来。' : '') + '</div>');
      return H.join('');
    }
    if (sel.kind === 'cam') {
      H.push(head('摄像头小窗（可选）'));
      H.push('<div class="tl-insp-sel"><span>用哪条视频</span><select data-k="camera">' + opts(p.camera, vids, '（没有）') + '</select></div>');
      H.push('<div class="tl-insp-sel"><span>时间偏移（秒）</span><input type="number" step="0.1" data-k="camera_offset" value="' + Number(p.camera_offset || 0) + '" style="width:96px"><span class="k" style="margin-left:8px">摄像头比录屏晚开始填正数，早开始填负数</span></div>');
      H.push('<div class="tl-insp-note">' + (p.camera && !vids.includes(p.camera) ? '⚠ 选中的「' + escq(p.camera) + '」不在素材池里了（改名或删了）：重新选一条，或把文件放回项目文件夹。' : '') +
        '选了以后做成小窗叠在讲解录屏上；不选就是纯录屏。也可以从素材池拖视频到这个块上。' +
        (vids.length ? '' : '素材池里还没有视频：先把文件传上去。') +
        (['done', 'error'].includes(ran('timeline').state) ? '换文件以后，点「' + escq(ran('timeline').name || '生成时间线') + '」那一步的 ↻ 重跑才会用上。' : '') + '</div>');
      return H.join('');
    }
    // 配音（配音 + 素材模式的基准轨）
    H.push(head('配音 · 基准轨'), addSpeaker);
    H.push('<div class="tl-insp-sel"><span>用自己的配音</span><select data-k="voice_audio">' + opts(p.voice_audio, auds, '（不选：用 AI 按口播稿配音）') + '</select></div>');
    H.push('<div class="tl-insp-note">' + (auds.length ? '选定音频后按文件原声播放。在「剪辑设置」选择音色可切回配音服务。也可以从素材池拖音频到「音频」块上。'
      : '还没有音频文件：把配音（mp3 / m4a / wav）传到素材池，就能用自己的声音；不传就用 AI 按口播稿配。音色、语速在下面「剪辑设置」里。') +
      (p.voice_audio && !auds.includes(p.voice_audio) ? '　⚠ 选中的「' + escq(p.voice_audio) + '」不在素材池里了，重新选一条。' : '') + '</div>');
    return H.join('');
  }
  // 原片时间（没有导演稿）：转写出来的一句 / 粗剪的区间
  if ((sel.kind === 'seg' || sel.kind === 'ov') && TL && TL.src) {
    const S = TL.src;
    if (sel.kind === 'seg') {
      const g = (S.segs || [])[sel.i];
      if (!g) return empty('这一句不在转写里了。');
      H.push(head('第 ' + (sel.i + 1) + ' 句 · 原片 ' + g.start.toFixed(1) + '–' + g.end.toFixed(1) + 's'));
      H.push(req(g.text));
      H.push('<div class="tl-insp-note">这是转写识别出来的一句，按' + (p.mode === 'rework' ? '原片' : p.mode === 'screencast' ? '讲解录屏' : '口播视频') + '自己的时间排的。' +
        (p.mode === 'rework' ? '出了剪辑方案以后，这里变成按保留区间逐句排列，每句可以单独配画面。' : '现在没有导演稿，所以只看得到每句的位置；带文案的项目按导演稿逐句排列，每句可以指定画面。') + '</div>');
      return H.join('');
    }
    if (sel.k === 'fast') {
      const c = (S.cuts || [])[sel.i], v = c ? Number(c.v) : 0;
      if (!c || !v) return empty('这一段不在剪切方案里了。');
      H.push(head('加速播放 · 原片 ' + c.s.toFixed(1) + '–' + c.e.toFixed(1) + 's'));
      H.push(req('这一段没有人说话，' + c.v + '× 速度播放：' + (c.e - c.s).toFixed(1) + ' 秒压成 ' + ((c.e - c.s) / v).toFixed(1) + ' 秒，没有剪掉。'));
      H.push('<div class="tl-insp-note">录屏即口播里不说话的操作段超过设定长度才加速，阈值在下面「剪辑设置 → 不说话的操作段」；改了要从「粗剪」起重跑。</div>');
    } else {
      const r = (S.removed || [])[sel.i], info = (((D.roughcut || {}).removed || [])[sel.i]) || {};
      if (!r) return empty('这一段不在剪切方案里了。');
      H.push(head('剪掉 · 原片 ' + r.s.toFixed(1) + '–' + r.e.toFixed(1) + 's'));
      H.push(req('原因：' + (info.reason || '（没有记录原因）') + (info.text ? '　内容：' + info.text : '')));
      H.push('<div class="tl-insp-note">这一段不会出现在成片里，前后的内容直接接上。</div>');
    }
    return H.join('');
  }
  if (sel.kind === 'screen' && TL) {
    const s = TL.slots.find((x) => x.key === sel.key);
    if (!s) return empty('这个录屏位不在导演稿里了。');
    const list = [...s.segs, ...((window.TEMP_SLOTS || {})[s.key] || [])];
    const rawVids = ((D.files || {}).raw || []).filter((f) => /\.(mp4|mov|m4v|mkv|webm)$/i.test(f));
    const fileOpts = (cur) => {
      const arr = cur && !rawVids.includes(cur) ? [cur, ...rawVids] : rawVids;
      return '<option value="">（选择录屏文件）</option>' + arr.map((f) => '<option value="' + esc(f) + '"' + (f === cur ? ' selected' : '') + '>' + esc(f) + '</option>').join('');
    };
    H.push(head(s.key + ' · 覆盖 ' + s.lines.map((l) => l.id).join('、')));
    H.push(req('导演稿要求：' + (s.need || '（导演稿没写特别要求）')));
    H.push('<div class="tl-segs">' + (list.length ? list.map((x, i) =>
      '<div class="insp-row seg-line"><span class="si">' + (i + 1) + '</span><select data-ins="file" data-k="' + esc(s.key) + '" data-i="' + i + '">' + fileOpts(x.file || '') + '</select>' +
      (x.file ? '<input type="number" data-ins="start" data-k="' + esc(s.key) + '" data-i="' + i + '" value="' + (x.start || 0) + '" min="0" step="0.5" title="这条从第几秒开始">秒起' : '') +
      '<button class="mini" data-ins="up" data-k="' + esc(s.key) + '" data-i="' + i + '"' + (!x.file || i === 0 ? ' disabled' : '') + ' title="上移">↑</button>' +
      '<button class="mini" data-ins="down" data-k="' + esc(s.key) + '" data-i="' + i + '"' + (!x.file || i >= s.segs.length - 1 ? ' disabled' : '') + ' title="下移">↓</button>' +
      '<button class="mini" data-ins="del" data-k="' + esc(s.key) + '" data-i="' + i + '" title="移除这条">✕</button></div>').join('') : empty('还没配素材：把左侧录屏卡拖到上面的块上，或点「＋ 加一条」')) + '</div>');
    H.push('<div class="insp-btns"><button class="btn sm" data-ins="add" data-k="' + esc(s.key) + '">＋ 加一条录屏</button>' +
      '<button class="btn sm ghost" data-ins="plan" data-k="' + esc(s.key) + '" title="AI 读这条录屏的转写，给这个位定起点">🎯 AI 找起点</button>' +
      (missSlot(p.screens?.[s.key]) ? '<button class="btn sm ghost" data-ins="fill" data-k="' + esc(s.key) + '" title="没有录屏素材时，AI 选版式把这句内容做成动效">✨ 用动效补</button>' : '') + '</div>');
    H.push('<div class="tl-insp-note">多条按顺序接着播：上一条播完自动换下一条；每条可单独设起点。顺序也可以直接在时间线上拖这个小条的 ⠿。一条录屏要用在几个位：每个位都拖同一条，再点「🎯 AI 找起点」让 AI 定各自从哪秒开始。</div>');
    return H.join('');
  }
  if (sel.kind === 'fx' && BD && BD.rows) {
    const r = BD.rows.find((x) => x.id === sel.id);
    if (!r) return empty('这句不在素材清单里了。');
    const a = TL && TL.al[r.id], st = r.broll ? tlFxState(r) : ['plain', (TL_VT[r.type] || '出镜') + '画面'], rid = escq(r.id);
    H.push('<div class="tl-insp-h"><b>' + rid + '</b><span class="tl-st tl-st-' + st[0] + '">' + escq(st[1]) + '</span>' +
      (a ? '<span class="tl-pos">' + (a.guess ? '预计在 ' : '在成片里 ') + a.start.toFixed(1) + '–' + a.span_end.toFixed(1) + 's' + (!a.guess && r.need != null ? ' · 约 ' + r.need + ' 秒' : '') + '</span>' : '') + navHTML + '</div>');
    if (r.text) H.push(req('口播：' + r.text));
    if (r.zh) H.push(req('导演稿要求：' + r.zh));
    if (!r.broll) {
      // 出镜 / 录屏 / 版式句（勾了「显示全部可配素材句」才出现在素材轨里）：可以直接改成素材句，改的是导演稿
      H.push(addq(r.id));
      H.push('<div class="tl-insp-note">现在是' + escq(TL_VT[r.type] || '出镜') + '画面。改成素材后，这句剪辑时铺满网络素材或 AI 动效，口播自动变小窗；改动会同步回草稿的导演稿。</div>');
      return H.join('');
    }
    const M = [];
    if (r.off) {
      M.push('<div class="banner info big">这句先不用素材，显示口播画面</div>');
      M.push('<div class="insp-btns"><button class="btn sm" data-fx="on" data-id="' + rid + '">恢复素材</button></div>');
      M.push('<div class="tl-insp-note">也可以从素材池拖一个视频到这句的块上，会自动恢复并换成那个文件。</div>');
    } else {
      const isM = !!r.motion;   // 这句现在选的是 AI 动效：主按钮是「重新生成动效」。（换回素材后旧的版式名还留在数据里，但那不是当前选择——按它判断的话「换回素材」点了按钮不变）
      const enSites = Array.isArray(BD.enabled_sites) ? BD.enabled_sites : [];
      if (r.err) M.push('<div class="banner warn big">' + escq(r.err) + '</div>');
      if (!BD.ready) M.push('<div class="banner warn big">当前没有启用的视频素材站：到「常用设置 → 素材与配音 → 素材站」勾选并填写 Pexels 或 Pixabay 的 Key。AI 动效、Pexafy 免费图片和本地文件不受影响。</div>');
      M.push('<div class="br-q"><input id="inspQ" value="' + escq(r.query) + '" placeholder="英文搜索词，比如 person typing laptop night"><button class="btn sm" data-fx="search" data-id="' + rid + '">搜一批</button></div>');
      if (enSites.length) M.push('<div class="br-q-sites">当前视频素材站：' + escq(enSites.join(' + ')) + '</div>');
      // 状态说明：挑选 / 动效理由、动效自检、改动有没有剪进成片
      const notes = [];
      if (r.motion && r.m_why) notes.push('动效理由：' + r.m_why); else if (!r.motion && r.why) notes.push('挑选理由：' + r.why);
      const mc = r.m_check || {}, cut = st[0] === 'clip';   // 自检结果是剪进成片那版动效的；待剪 / 待生成的先不提
      if (r.motion && cut) {
        if (mc.ok === true) notes.push('动效自检 ✓' + (mc.fixed ? '（' + mc.fixed + '）' : ''));
        else if (mc.ok === null) notes.push((mc.issues || []).join(' · ') || '未执行动效自检');
        else if (mc.ok === false) notes.push('动效自检未过：' + (mc.issues || []).join('；') + (mc.fixed ? '（' + mc.fixed + '）' : ''));
        else if (mc.fixed) notes.push('已自动调整：' + mc.fixed);
      }
      const old = !!r.clip && !cut && !r.off;   // 预览里是改之前的片段
      if (!cut && st[0] !== 'none') notes.push((old ? '预览里是改之前的片段。' : '') + '改动还没剪进成片，点右上角「按现在的选择重新剪」生效');
      else if (old) notes.push('预览里是上一次的片段；这句现在还没选画面，下面挑一个');
      if (notes.length) M.push('<div class="tl-insp-note">' + notes.map(escq).join('<br>') + '</div>');
      if ((r.cands || []).length) M.push('<div class="br-cands">' + r.cands.map((c) => {
        const on = r.pick && r.pick.id === c.id;
        return '<button class="br-cand ' + (on ? 'on' : '') + '" data-fx="pick" data-id="' + rid + '" data-cand="' + escq(c.id) + '" data-url="' + escq(c.url) + '" title="' + escq((c.site || '') + ' · ' + (c.author || '') + ' · ' + Math.round(c.dur) + ' 秒' + (on ? ' · 已选' : '')) + '">' +
          (c.thumb ? '<img src="' + escq(c.thumb) + '" alt="" loading="lazy" onerror="this.remove()">' : '') +
          (c.site ? '<i class="br-cand-site">' + escq(c.site) + '</i>' : '') +
          '<span>' + Math.round(c.dur) + '″</span></button>';
      }).join('') + '</div>');
      else M.push('<div class="tl-insp-note">' + (isM ? '没有现成的候选：这句现在用的是动效画面。想换成网络素材，改搜索词点「搜一批」，点缩略图挑选。' : '没有现成的候选：改搜索词点「搜一批」（网络素材），或点「默认动效 / ✨ AI 动效」生成动态画面。') + '</div>');
      M.push('<div class="br-acts">' +
        (isM
          ? '<button class="btn sm primary" data-fx="craft" data-id="' + rid + '" title="打开动效工坊：自由写提示词生成 HTML 动画，或切换版式实时预览采纳">✨ AI 动效</button><button class="btn sm" data-fx="pexafy" data-id="' + rid + '" title="用 Pexafy 搜索免费高清图片作为 B-roll（自动加缓慢推近动效）">🔍 搜免费图片</button><button class="btn sm btn-aivid" data-fx="ai_image" data-id="' + rid + '" title="复用工作台生图 API，直接生成配图作为 B-roll（自动加缓慢推近动效）并存入素材池">🖼 AI 生图</button><button class="btn sm btn-aivid" data-fx="ai_video" data-id="' + rid + '" title="调用已配置的 AI 视频生成 API（按量付费），根据提示词生成视频并保存进素材池">✦ AI 生视频</button><button class="btn sm ghost" data-fx="repick" data-id="' + rid + '">换回素材</button>'
          : '<button class="btn sm ghost" data-fx="motion" data-id="' + rid + '" title="从默认/素材库动效版式中自动匹配，把这句内容做成动态图文画面">默认动效</button><button class="btn sm btn-aivid" data-fx="craft" data-id="' + rid + '" title="打开动效工坊：自由写提示词让 AI 编写 HTML 动画，或指定版式渲染预览">✨ AI 动效</button><button class="btn sm" data-fx="pexafy" data-id="' + rid + '" title="用 Pexafy 搜索免费高清图片作为 B-roll（自动加缓慢推近动效）">🔍 搜免费图片</button><button class="btn sm btn-aivid" data-fx="ai_image" data-id="' + rid + '" title="复用工作台生图 API，直接生成配图作为 B-roll（自动加缓慢推近动效）并存入素材池">🖼 AI 生图</button><button class="btn sm btn-aivid" data-fx="ai_video" data-id="' + rid + '" title="调用已配置的 AI 视频生成 API（按量付费），根据提示词生成视频并保存进素材池">✦ AI 生视频</button><button class="btn sm ghost" data-fx="repick" data-id="' + rid + '">重新挑</button>') +
        '<details class="br-more"><summary title="更多操作">⋯ 更多</summary><div class="br-menu">' +
        '<button class="btn sm ghost" data-fx="off" data-id="' + rid + '">这句不要素材</button>' +
        '<label class="br-morefile">用本地文件<select data-fxsel="local" data-id="' + rid + '"><option value="">选文件…</option>' + (window.PRAW || []).map((fn) => '<option' + (fn === r.local ? ' selected' : '') + '>' + escq(fn) + '</option>').join('') + '</select></label>' +
        '<button class="btn sm ghost" data-fx="remove" data-id="' + rid + '">改回原来的画面</button>' +
        '</div></details></div>');
    }
    const wide = String(p.aspect || '9x16').startsWith('16');
    const isLocalImg = !!(r.local && /\.(png|jpe?g|webp)$/i.test(r.local));
    const rawImgUrl = isLocalImg ? '/files/projects/' + encodeURIComponent(pid) + '/raw/' + encodeURIComponent(r.local) : '';
    const prev = (r.clip && !r.stale) ? '<video src="' + escq(r.clip) + '" controls muted loop playsinline preload="metadata"></video>'
      : isLocalImg ? '<img src="' + escq(rawImgUrl) + '" data-img-zoom="' + escq(rawImgUrl) + '" alt="' + escq(r.local) + '" title="点击查看大图">'
      : r.clip ? '<video src="' + escq(r.clip) + '" controls muted loop playsinline preload="metadata"></video>'
      : '<div class="fx-empty">' + escq(r.off ? '不用素材' : r.local ? '本地文件已选（' + r.local + '），重新剪之后出现在这里' : r.motion ? '动效还没渲染' : r.pick ? '已挑好，还没剪进成片' : '还没配画面') + '</div>';
    H.push('<div class="fx-grid" style="grid-template-columns:' + (wide ? 216 : 124) + 'px minmax(0, 1fr)"><div class="fx-prev" style="aspect-ratio:' + (wide ? '16 / 9' : '9 / 16') + '">' + prev + '</div><div class="fx-main">' + M.join('') + '</div></div>');
    return H.join('');
  }
  if (sel.kind === 'line') {
    const l = (D.script.lines || []).find((x) => x.id === sel.id), a = TL && TL.al[sel.id];
    if (!l) return empty('这句不在导演稿里了。');
    const v = l.visual || {};
    H.push(head(sel.id + ' · 导演稿'));
    const rows = [];
    if (l.text) rows.push(`<div class="tl-line-row"><span class="od-mark">口播</span><div class="tl-line-val tl-line-spoken">${esc(l.text)}</div></div>`);
    { const k = (D.script.lines || []).indexOf(l), rr = p.mode === 'rework' ? (((D.plan || {}).ranges || [])[k]) : null;   // 成片重剪：这一句 = 原片里保留的这一段
      if (rr) {
        const rwTxt = rr.start.toFixed(1) + '–' + rr.end.toFixed(1) + 's · ' + (TL_ROLE[rr.role] || rr.role || '') + (rr.why ? '：' + rr.why : '');
        rows.push(`<div class="tl-line-row"><span class="od-mark">原片</span><div class="tl-line-val">${esc(rwTxt)}</div></div>`);
      } else {
        const vTxt = (TL_VT[v.type] || '出镜') + (v.type === 'layout' && v.layout ? ' · ' + (layoutLabel(v.layout) || v.layout) + '（' + v.layout + '）' + (v.style ? ' · 单句风格：' + styleLabel(v.style) : '') : '') + (v.need ? ' —— ' + v.need : '');
        rows.push(`<div class="tl-line-row"><span class="od-mark">画面</span><div class="tl-line-val">${esc(vTxt)}</div></div>`);
      }
    }
    const kws = [...new Set([...(l.marks || []), ...(l.keywords || []), ...(v.keywords || []),
      ...Object.keys(l.kw_fx || {})].map(w => String(w).trim()).filter(Boolean))];
    if (kws.length) rows.push(`<div class="tl-line-row"><span class="od-mark">重点词</span><div class="tl-line-val tl-kw-chips">${kws.map(w =>
      `<span class="tl-kw-item"><span class="tl-kw-chip">${esc(w)}</span><button type="button" data-remove-keyword="${escq(w)}" data-id="${escq(l.id)}"
        title="移除「${escq(w)}」的重点样式，保留字幕" aria-label="移除「${escq(w)}」的重点样式" ${running?'disabled':''}>${odIcon('trash')}</button></span>`).join('')}</div></div>`);
    if (rows.length) H.push(`<div class="tl-line-detail">${rows.join('')}</div>`);
    const layOver = v.type === 'layout' && !v.pip && v.overlay !== false && (((v.data && (v.data.bg === 'green' || v.data.bg === 'transparent')) || ((!v.data || !v.data.bg) && p.mode === 'talking' && !!p.aroll && p.motion_transparent !== false && v.layout !== 'vertical-frame')));
    if (p.mode !== 'tts' && p.mode !== 'screencast' && (!v.type || v.type === 'aroll' || layOver)) {
      const curCam = typeof l.camera === 'string' ? l.camera : ((l.camera && l.camera.mode) || '');
      const camOpts = [['', '无运镜（原景别 1.0x）'], ['punch_in', '硬切放大（1.15x）'], ['push_in', '缓慢推近（1.0 → 1.12x）'], ['pull_out', '缓慢拉远（1.12 → 1.0x）']];
      H.push(`<div class="tl-insp-sel"><span>出镜运镜</span><select id="lfxVal">${camOpts.map(([k, lb]) => `<option value="${k}" ${k === curCam ? 'selected' : ''}>${lb}</option>`).join('')}</select><button class="btn sm primary" data-lfx="save" data-kind="camera" data-id="${escq(l.id)}">应用运镜</button></div>`);
    }
    if (a) H.push('<div class="tl-insp-note">' + (a.guess ? '预计位置（按字数估算，还没对齐）：' : '在成片里的位置：') + a.start.toFixed(1) + '–' + a.span_end.toFixed(1) + 's</div>');
    if (TrackEditor.enabled(D)) return H.join('')+'<p class="tl-insp-note">点击对应轨道里的片段，可修改起止句、内容和页内事件。</p>';
    const br = BD && BD.rows ? BD.rows.find((x) => x.id === sel.id) : null;
    if (v.type === 'layout') {
      H.push('<div class="insp-btns"><button class="btn sm primary" data-layout-edit="' + escq(sel.id) + '">✎ 修改版式 / 文案</button><button class="btn sm ghost" data-layout-rm="' + escq(sel.id) + '"' + (running ? ' disabled' : '') + '>改回口播</button></div>');
      H.push('<div class="tl-insp-note">可以直接在这里更换 Motion 版式、编辑显示文字或用 AI 重新填字段，保存后一键重渲版式并更新预览（同步回草稿）。</div>');
    } else if (br && br.broll) {
      H.push('<div class="insp-btns"><button class="btn sm" data-fx="goto" data-goto="' + escq(sel.id) + '">在素材轨里改这句的画面 →</button><button class="btn sm ghost" data-layout-edit="' + escq(sel.id) + '">改成 Motion 版式</button></div>');
      H.push('<div class="tl-insp-note">这句的素材 / 动效在下面的素材轨里：点它的块可以搜网络素材、换 AI 动效；也可以直接改成固定 Motion 版式。</div>');
    } else if (br) {
      H.push('<div class="insp-btns"><button class="btn sm" data-layout-edit="' + escq(sel.id) + '">✨ 改成 Motion 版式</button></div>');
      H.push(addq(sel.id));
      H.push('<div class="tl-insp-note">现在是' + escq(TL_VT[v.type] || '出镜') + '画面。可以点「改成 Motion 版式」套用动态图文版式，或在上面写想要什么画面点「改成素材画面」。</div>');
    } else {
      H.push('<div class="insp-btns"><button class="btn sm" data-layout-edit="' + escq(sel.id) + '">✨ 改成 Motion 版式</button></div>');
      H.push('<div class="tl-insp-note">可以直接给这一句套用 Motion 版式，或去「草稿」页编辑导演稿。</div>');
    }
    return H.join('');
  }
  return '<div class="tl-insp-empty">这个块现在不在时间线上了，点别的块。</div>';
}

// 12-21 点了时间线里的块以后，把详情栏滚进屏幕；整条都已经在屏幕里就不动。
// 时间线在素材池下面一整排，屏幕不够高时详情栏长在屏幕外，不滚的话点了块像没反应（预览、搜素材、换动效都在详情栏里）。
// 底边贴屏幕底：点的那一块（素材轨就在音频轨上面）尽量还留在眼前
// 详情栏 / 工具条上的素材操作：全部走 /broll 接口的动作。成功后整页重渲染；
// 只有「搜一批」不整页重渲染——只重画详情栏（新候选的缩略图），保住输入框焦点，方便改词再搜。
async function tlFxClick(btn, ctx) {
  const pid = ctx.pid, id = btn.dataset.id || '', a = btn.dataset.fx, B = window.BRSX || {};
  if (a === 'goto') { state.selBlock = { kind: 'fx', id: btn.dataset.goto }; state.selScroll = 1; LAST = ''; renderProject(); return; }
  if (a === 'craft') { const row = (B.rows || []).find((x) => x.id === id); if (row && window.openCraft) window.openCraft(pid, row, ctx.running); return; }
  const q = ((document.getElementById('inspQ') || {}).value || '').trim();
  if (a === 'search' && !q) { toast('先写搜索词', true); const inp = document.getElementById('inspQ'); if (inp) inp.focus(); return; }
  let aiPrompt = '';
  if (a === 'ai_video') {
    const br = window.BRSX || {};
    if (!br.ai_video_ready) { toast('还没填 AI 视频 API Key：请先到「常用设置 → 素材与配音 → AI 视频生成」里配置', true); return; }
    const curRow = (br.rows || []).find((x) => x.id === id) || {};
    const defPrompt = q || curRow.query || curRow.text || '';
    const ptxt = await odInput('生成 AI 视频', '视频提示词', defPrompt, {
      type: 'textarea', action: '付费生成', message: '生成完成后，视频将自动存入素材池。',
      note: '本次将调用付费视频生成 API。'
    });
    if (ptxt === null) return;
    aiPrompt = ptxt.trim();
    if (!aiPrompt) { toast('提示词不能为空', true); return; }
  } else if (a === 'pexafy') {
    const br = window.BRSX || {};
    if (!br.pexafy_ready) { toast('还没填 Pexafy API Key：请先到「常用设置 → 素材与配音 → 素材站 → Pexafy」里配置', true); return; }
    const curRow = (br.rows || []).find((x) => x.id === id) || {};
    openPexafyModal(pid, id, curRow, q, ctx);
    return;
  } else if (a === 'ai_image') {
    const br = window.BRSX || {};
    if (!br.ai_image_ready) { toast('还没填 AI 生图 API Key：请先到「常用设置 → 素材与配音 → AI 图片生成」里配置', true); return; }
    const curRow = (br.rows || []).find((x) => x.id === id) || {};
    openAiImageModal(pid, id, curRow, q, ctx);
    return;
  }
  const body = a === 'search' ? { id, act: 'search', query: q }
    : a === 'add' ? { id, act: 'add', query: q }
    : a === 'pick' ? { id, act: 'pick', cand: btn.dataset.cand }
    : a === 'ai' ? { act: 'ai_pick' }
    : a === 'ai_video' ? { id, act: 'ai_video', prompt: aiPrompt }
    : a === 'ai_image' ? { id, act: 'ai_image', prompt: aiPrompt }
    : { id, act: a };
  const cand = btn.classList.contains('br-cand'), was = btn.textContent;
  btn.disabled = true;
  if (!cand) btn.textContent = a === 'search' ? '搜索中…' : a === 'ai' ? 'AI 在读导演稿…' : a === 'ai_video' ? 'AI 生成视频中…（约 30–120 秒）' : a === 'ai_image' ? 'AI 生图中…（约 15–40 秒）' : '处理中…';
  try {
    const r = await api('/api/projects/' + encodeURIComponent(pid) + '/broll', body);
    window.BRSX = r;
    if (a === 'search') {
      const n = ((r.rows || []).find((x) => x.id === id) || {}).cands || [];
      toast(n.length + ' 个候选，点缩略图挑选（悬停可预览）；也可以从素材池拖视频到这句的块上');
      const insp = document.getElementById('tlInsp');
      if (insp) insp.innerHTML = tlInspHTML(pid, ctx.p, ctx.D, ctx.TL, r, ctx.running);
      const inp = document.getElementById('inspQ');
      if (inp) { inp.focus(); try { inp.setSelectionRange(inp.value.length, inp.value.length); } catch {} }
      return;
    }
    const sync = r.synced ? '，也同步到了草稿的导演稿' : r.synced_err ? '（同步草稿没成功：' + r.synced_err + '）' : '';
    const row = (r.rows || []).find((x) => x.id === id) || {};
    toast(a === 'pick' ? id + ' 选好了，点「按现在的选择重新剪」生效'
      : a === 'motion' ? id + ' 改成默认动效了，点「按现在的选择重新剪」生效'
      : a === 'ai_video' ? id + ' 的 AI 视频已生成并存入素材池（' + (row.local || '') + '），点「按现在的选择重新剪」生效'
      : a === 'ai_image' ? id + ' 的 AI 图片已生成并存入素材池（' + (row.local || '') + '），点「按现在的选择重新剪」生效（自动加缓推动效）'
      : a === 'repick' ? '清掉了选择，重新剪时按默认规则重挑'
      : a === 'off' ? id + ' 不用素材了，显示口播画面'
      : a === 'on' ? id + ' 恢复用素材' + (row.clip && !row.stale ? '' : '，点「按现在的选择重新剪」生效')
      : a === 'remove' ? id + ' 改回原来的画面了' + sync
      : a === 'add' ? id + ' 改成素材画面了' + sync + '，点「搜一批」挑候选'
      : a === 'ai' ? 'AI 挑了 ' + ((r.changed || []).join('、') || '（没有新增）') + '，搜索词写好了' + sync + '。看一眼候选，没问题就点「搜素材并剪进去」'
      : '好了');
    LAST = ''; renderProject();
  } catch (ex) {
    toast(ex.message, true);
    btn.disabled = false; if (!cand) btn.textContent = was;
  }
}

function openAiImageModal(pid, id, curRow, q, ctx) {
  const escq = (s) => esc(String(s ?? ''));
  const br = window.BRSX || {};
  const defAspect = (ctx && ctx.p && ctx.p.aspect) || '9x16';
  const defPrompt = (q || curRow.ai_prompt || curRow.zh || curRow.query || curRow.text || '').trim();
  const RATIOS = [['9x16', '9:16 竖屏'], ['16x9', '16:9 横屏'], ['3x4', '3:4 竖版'], ['1x1', '1:1 方图']];
  const STYLES = [['', '不限风格'], ['写实摄影', '写实摄影'], ['电影质感', '电影质感'], ['极简插画', '极简插画'], ['手绘水彩', '手绘水彩'], ['3D 渲染', '3D 渲染'], ['高级暗调', '高级暗调'], ['信息图风', '信息图风'], ['复古胶片', '复古胶片']];
  const TAGS = ['无文字纯画面', '主体特写', '广角场景', '干净留白', '柔和自然光', '景深虚化'];
  let selRatio = RATIOS.some(([k]) => k === defAspect) ? defAspect : '9x16';
  let selStyle = '';
  const selTags = new Set(['无文字纯画面']);

  const box = modal(`
    <div class="aiimg-hd">
      <div>
        <h2>🖼 AI 生成配图 · ${escq(id)}</h2>
        <p class="aiimg-sub">复用工作台生图 API${br.ai_image_model ? '（' + escq(br.ai_image_model) + '）' : ''} · 生成后自动存入素材池并加缓慢推近动效</p>
      </div>
      <button class="btn sm ghost" id="aiImgClose" title="关闭">✕</button>
    </div>
    ${curRow.text ? `<div class="aiimg-line"><span class="od-mark">本句口播</span><span>${escq(curRow.text)}</span></div>` : ''}
    <div class="aiimg-sec">
      <div class="aiimg-lbl">画幅比例</div>
      <div class="aiimg-pills">${RATIOS.map(([k, lb]) => `<button type="button" class="aiimg-pill ${k === selRatio ? 'on' : ''}" data-img-ratio="${k}">${lb}</button>`).join('')}</div>
    </div>
    <div class="aiimg-sec">
      <div class="aiimg-lbl">视觉风格</div>
      <div class="aiimg-pills">${STYLES.map(([k, lb]) => `<button type="button" class="aiimg-pill ${k === selStyle ? 'on' : ''}" data-img-style="${escq(k)}">${lb}</button>`).join('')}</div>
    </div>
    <div class="aiimg-sec">
      <div class="aiimg-lbl">快捷画面要求（可多选）</div>
      <div class="aiimg-pills">${TAGS.map((t) => `<button type="button" class="aiimg-pill ${selTags.has(t) ? 'on' : ''}" data-img-tag="${escq(t)}">${t}</button>`).join('')}</div>
    </div>
    <div class="aiimg-sec">
      <div class="aiimg-bar">
        <span class="aiimg-lbl">生图提示词</span>
        <button type="button" class="btn sm" id="aiImgGenPrompt">✨ AI 生成提示词</button>
      </div>
      <textarea id="aiImgPrompt" class="aiimg-ta" rows="4" placeholder="描述想要的画面主体、场景、光线与构图…也可以点右上角「✨ AI 生成提示词」自动扩写">${escq(defPrompt)}</textarea>
    </div>
    <div class="aiimg-foot">
      <span class="aiimg-tip" id="aiImgTip">点选上方比例与风格后，可直接生成，或先让 AI 扩写为完整画面提示词。</span>
      <button type="button" class="btn" id="aiImgCancel">取消</button>
      <button type="button" class="btn primary" id="aiImgSubmit">🖼 生成图片并加入素材</button>
    </div>
  `);
  box.style.width = 'min(640px, 94vw)';

  const close = () => closeModal();
  $('#aiImgClose', box).onclick = close;
  $('#aiImgCancel', box).onclick = close;

  $$('[data-img-ratio]', box).forEach((b) => b.onclick = () => {
    selRatio = b.dataset.imgRatio;
    $$('[data-img-ratio]', box).forEach((x) => x.classList.toggle('on', x === b));
  });
  $$('[data-img-style]', box).forEach((b) => b.onclick = () => {
    selStyle = b.dataset.imgStyle;
    $$('[data-img-style]', box).forEach((x) => x.classList.toggle('on', x === b));
  });
  $$('[data-img-tag]', box).forEach((b) => b.onclick = () => {
    const t = b.dataset.imgTag;
    if (selTags.has(t)) selTags.delete(t); else selTags.add(t);
    b.classList.toggle('on', selTags.has(t));
  });

  const ta = $('#aiImgPrompt', box);
  const tip = $('#aiImgTip', box);
  const btnP = $('#aiImgGenPrompt', box);
  const btnGo = $('#aiImgSubmit', box);

  btnP.onclick = async () => {
    btnP.disabled = true; btnGo.disabled = true;
    const was = btnP.textContent; btnP.textContent = '✨ AI 正在构思…';
    tip.textContent = '正在结合口播上下文与已选风格生成提示词…';
    try {
      const r = await api('/api/projects/' + encodeURIComponent(pid) + '/broll', {
        id, act: 'ai_image_prompt', prompt: ta.value.trim(), aspect: selRatio, style: selStyle, tags: [...selTags]
      });
      if (r && r.prompt) {
        ta.value = r.prompt;
        tip.textContent = '提示词已生成，可直接微调后点「生成图片并加入素材」。';
      }
    } catch (ex) {
      toast(ex.message, true);
      tip.textContent = '生成提示词失败：' + ex.message;
    } finally {
      btnP.disabled = false; btnGo.disabled = false; btnP.textContent = was;
    }
  };

  btnGo.onclick = async () => {
    const ptxt = ta.value.trim();
    if (!ptxt) { toast('请先填写生图提示词，或点「✨ AI 生成提示词」', true); ta.focus(); return; }
    btnGo.disabled = true; btnP.disabled = true;
    const was = btnGo.textContent; btnGo.textContent = 'AI 生图中…（约 15–40 秒）';
    tip.textContent = '正在调用生图 API，请稍候，完成后将自动存入素材池…';
    try {
      const r = await api('/api/projects/' + encodeURIComponent(pid) + '/broll', {
        id, act: 'ai_image', prompt: ptxt, aspect: selRatio, style: selStyle, tags: [...selTags]
      });
      window.BRSX = r;
      const row = (r.rows || []).find((x) => x.id === id) || {};
      closeModal();
      toast(id + ' 的 AI 图片已生成并存入素材池（' + (row.local || '') + '），点「按现在的选择重新剪」生效（自动加缓推动效）');
      LAST = ''; renderProject();
    } catch (ex) {
      toast(ex.message, true);
      tip.textContent = '生图失败：' + ex.message;
      btnGo.disabled = false; btnP.disabled = false; btnGo.textContent = was;
    }
  };
}

function openPexafyModal(pid, id, curRow, q, ctx) {
  const escq = (s) => esc(String(s ?? ''));
  const defAspect = (ctx && ctx.p && ctx.p.aspect) || '9x16';
  const defQuery = (q || curRow.query || curRow.zh || curRow.text || '').trim();
  const ORIENTS = [['9x16', '竖屏'], ['16x9', '横屏'], ['1x1', '方形'], ['any', '不限']];
  let selOrient = ORIENTS.some(([k]) => k === defAspect) ? defAspect : '9x16';
  let curItems = [];

  const box = modal(`
    <div class="aiimg-hd">
      <div>
        <h2>🔍 搜免费图片（Pexafy）· ${escq(id)}</h2>
        <p class="aiimg-sub">聚合免费商用高清图片 · 选定后下载进素材池并自动加缓慢推近动效</p>
      </div>
      <button class="btn sm ghost" id="pxfClose" title="关闭">✕</button>
    </div>
    ${curRow.text ? `<div class="aiimg-line"><span class="od-mark">本句口播</span><span>${escq(curRow.text)}</span></div>` : ''}
    <div class="pxf-bar">
      <input type="text" id="pxfQuery" value="${escq(defQuery)}" placeholder="输入中文或英文关键词，如 minimalist desk / 城市夜景">
      <button type="button" class="btn primary" id="pxfSearch">搜索</button>
    </div>
    <div class="pxf-orients">
      <span class="aiimg-lbl" style="margin:0 4px 0 0">方向</span>
      ${ORIENTS.map(([k, lb]) => `<button type="button" class="aiimg-pill ${k === selOrient ? 'on' : ''}" data-pxf-or="${k}">${lb}</button>`).join('')}
    </div>
    <div class="pxf-status" id="pxfStatus">输入关键词后点击「搜索」，点击任意图片即可设为本句素材。</div>
    <div class="pxf-grid" id="pxfGrid"></div>
  `);
  box.style.width = 'min(760px, 95vw)';

  const close = () => closeModal();
  $('#pxfClose', box).onclick = close;
  const inp = $('#pxfQuery', box);
  const btnS = $('#pxfSearch', box);
  const stEl = $('#pxfStatus', box);
  const grid = $('#pxfGrid', box);

  const doSearch = async () => {
    const kw = inp.value.trim();
    if (!kw) { toast('先输入搜索词', true); inp.focus(); return; }
    btnS.disabled = true; btnS.textContent = '搜索中…';
    stEl.textContent = '正在通过 Pexafy 搜索免费图片…';
    grid.innerHTML = '';
    try {
      const r = await api('/api/projects/' + encodeURIComponent(pid) + '/broll', {
        id, act: 'pexafy_search', query: kw, aspect: selOrient
      });
      curItems = (r && r.items) || [];
      if (!curItems.length) {
        stEl.textContent = '没有找到匹配的免费图片，换个英文或更简洁的关键词试试。';
      } else {
        stEl.textContent = '找到 ' + curItems.length + ' 张免费图片，点击任意一张即可下载并设为本句素材：';
        grid.innerHTML = curItems.map((it, i) => {
          const dim = (it.w && it.h) ? (it.w + '×' + it.h) : '';
          const meta = [it.source || 'Pexafy', it.author, dim].filter(Boolean).join(' · ');
          return `<button type="button" class="pxf-card" data-pxf-i="${i}" title="${escq((it.alt || meta) + '（点击选用）')}">` +
            `<div class="pxf-thumb"><img src="${escq(it.thumb || it.url)}" alt="${escq(it.alt || '')}" loading="lazy"></div>` +
            `<div class="pxf-meta">${escq(meta || 'Pexafy')}</div></button>`;
        }).join('');
      }
    } catch (ex) {
      toast(ex.message, true);
      stEl.textContent = '搜索失败：' + ex.message;
    } finally {
      btnS.disabled = false; btnS.textContent = '搜索';
    }
  };

  $$('[data-pxf-or]', box).forEach((b) => b.onclick = () => {
    selOrient = b.dataset.pxfOr;
    $$('[data-pxf-or]', box).forEach((x) => x.classList.toggle('on', x === b));
    if (inp.value.trim()) doSearch();
  });

  btnS.onclick = doSearch;
  inp.onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); doSearch(); } };

  grid.onclick = async (e) => {
    const card = e.target.closest('[data-pxf-i]');
    if (!card || card.disabled) return;
    const it = curItems[Number(card.dataset.pxfI)];
    if (!it || !it.url) return;
    $$('.pxf-card', grid).forEach((x) => { x.disabled = true; });
    card.classList.add('picking');
    stEl.textContent = '正在下载所选图片到项目素材池…';
    try {
      const r = await api('/api/projects/' + encodeURIComponent(pid) + '/broll', {
        id, act: 'pexafy_pick', url: it.url, author: it.author || '', source: it.source || 'Pexafy', query: inp.value.trim()
      });
      window.BRSX = r;
      const row = (r.rows || []).find((x) => x.id === id) || {};
      closeModal();
      toast(id + ' 已选用 Pexafy 免费图片（' + (row.local || '') + '），点「按现在的选择重新剪」生效（自动加缓推动效）');
      LAST = ''; renderProject();
    } catch (ex) {
      toast(ex.message, true);
      stEl.textContent = '下载失败：' + ex.message;
      $$('.pxf-card', grid).forEach((x) => { x.disabled = false; });
      card.classList.remove('picking');
    }
  };

  if (defQuery) doSearch();
}

// 详情栏「用本地文件」下拉：选了文件就走 /broll 的 local 动作
async function tlFxChange(sel, ctx) {
  if (!sel.value) return;
  try {
    const r = await api('/api/projects/' + encodeURIComponent(ctx.pid) + '/broll', { id: sel.dataset.id, act: 'local', file: sel.value });
    window.BRSX = r; toast(sel.dataset.id + ' 用本地素材「' + sel.value + '」了，点「按现在的选择重新剪」生效'); LAST = ''; renderProject();
  } catch (ex) { toast(ex.message, true); sel.value = ''; }
}

// 项目页直接编辑单句的 Motion 版式（切换版式 / 编辑字段 / 单句风格 / AI 自动填充 / 实时预览 / 保存并重渲）
async function openLineLayout(pid, p, D, lid, running) {
  await refreshLib(false);
  const line = ((D.script || {}).lines || []).find((x) => x.id === lid);
  if (!line) return toast('找不到这一句：' + lid, true);
  const v = line.visual || {};
  const PK = DirectorUI.currentPack(p.packaging || D.script?.packaging_preset);
  const projStyle = p.style_custom ? p.style : (PK.style_pack || p.style || 'neo-brutal');
  const aspect = p.aspect || '9x16', portrait = aspect === '9x16';
  const layouts = (LIB.layouts || []).filter((x) => x.previewable || x.name === v.layout);
  const intents = LIB.intents || [];
  if (!layouts.length) return toast('素材库里还没有可用的 Motion 版式', true);
  const origLayout = v.type === 'layout' && v.layout ? v.layout : '';
  const origData = v.type === 'layout' && v.data && typeof v.data === 'object' ? JSON.parse(JSON.stringify(v.data)) : null;
  let curLayout = origLayout && layouts.some((x) => x.name === origLayout) ? origLayout : layouts[0].name;
  let curStyle = v.style || '';
  let curIntent = '';
  let curData = curLayout === origLayout && origData ? JSON.parse(JSON.stringify(origData)) : null;
  let curBgMode = v.pip === true || v.overlay === false ? 'pip'
    : ((origData && origData.bg === 'transparent') ? 'transparent'
      : ((origData && origData.bg === 'green') ? 'green'
        : ((origData && (origData.bg === 'paper' || origData.bg === 'white')) ? 'pip' : 'auto')));
  const buildLayoutOpts = (intentId, selected) => {
    const filtered = intentId ? layouts.filter((x) => (x.intents || []).includes(intentId) || x.name === selected) : layouts;
    const batches = [...new Set(filtered.map((x) => x.batch))].sort((a, b) => b - a);
    return batches.map((bt) => {
      const xs = filtered.filter((x) => x.batch === bt);
      const grp = bt > 1 ? (xs[0].batch_name || '新增') : '基础版式';
      return `<optgroup label="${esc(grp)}">${xs.map((x) => `<option value="${esc(x.name)}" ${x.name === selected ? 'selected' : ''}>${esc(x.label)}（${esc(x.name)}）${x.tone ? ' · ' + esc(x.tone) : ''}</option>`).join('')}</optgroup>`;
    }).join('');
  };
  const box = modal(`<div class="row" style="justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:8px">
      <div style="min-width:0"><h2 style="margin:0 0 6px">${esc(lid)} · 编辑 Motion 版式</h2><div class="ll-spoken"><span class="od-mark">口播</span><span class="ll-spoken-txt"><span class="od-mark-line">${esc(line.text || '（无口播文字）')}</span></span></div></div>
      <button class="btn sm" onclick="closeModal()">关闭</button>
    </div>
    <div class="row" style="margin-bottom:10px;gap:10px;align-items:flex-end;flex-wrap:wrap">
      ${intents.length ? `<label class="f" style="min-width:170px">按意图筛选<select id="llIntent"><option value="">全部意图（${layouts.length}）</option>${intents.map((it) => { const cnt = layouts.filter((x) => (x.intents || []).includes(it.id)).length; return `<option value="${esc(it.id)}">${esc(it.name)}（${cnt}）</option>`; }).join('')}</select></label>` : ''}
      <label class="f" style="min-width:220px;flex:1">版式<select id="llLayout">${buildLayoutOpts('', curLayout)}</select></label>
      <label class="f" style="min-width:170px">单句风格<select id="llStyle"><option value="" ${!curStyle ? 'selected' : ''}>跟随项目（${esc(styleLabel(projStyle))}）</option>${styleOptions(curStyle)}</select></label>
      <label class="f" style="min-width:170px">底色 / 叠加<select id="llBgMode"><option value="auto" ${curBgMode === 'auto' ? 'selected' : ''}>跟随项目（${p.mode === 'talking' && p.aroll && p.motion_transparent !== false ? '透明叠加口播' : '实底'}）</option><option value="transparent" ${curBgMode === 'transparent' ? 'selected' : ''}>透明叠加口播</option><option value="pip" ${curBgMode === 'pip' ? 'selected' : ''}>实底（口播缩小屏）</option><option value="green" ${curBgMode === 'green' ? 'selected' : ''}>绿幕抠像</option></select></label>
      <button class="btn" id="llReplay">↺ 重播</button>
    </div>
    <div class="row" style="margin-bottom:10px;gap:8px;align-items:center;flex-wrap:wrap">
      <input type="text" id="llPrompt" placeholder="动效提示词：可手写要求，或点右侧「AI 分析」自动根据口播生成" style="flex:1;min-width:220px">
      <button class="btn sm primary" id="llAiAnalyze" title="AI 分析口播稿内容，生成动效提示词并按决策库推荐最合适的版式">🧠 AI 分析</button>
      <button class="btn sm" id="llAiFill" title="保持当前选中的版式，让 AI 按口播和提示词重写字段">✨ AI 填当前版式</button>
      <button class="btn sm ghost" id="llAiPick" title="让 AI 按决策库重选最合适的版式并填好字段">🎲 AI 重选版式</button>
    </div>
    <div id="llAiBox" class="ll-ai-box" style="display:none"></div>
    <div class="drawer">
      <div class="big" id="llBig" style="aspect-ratio:${portrait ? '9/16;max-height:64vh' : '16/9'}"></div>
      <div style="display:flex;flex-direction:column;min-width:0">
        <div class="ll-doc-card">
          <div id="llMeta" class="ll-meta"></div>
          <div class="ll-vars-hd">版式字段说明</div>
          <div id="llVars" class="ll-vars"></div>
        </div>
        <textarea id="llData" style="min-height:175px;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12.5px"></textarea>
        <div class="row" style="margin-top:8px;gap:8px">
          <button class="btn sm" id="llPreview">刷新预览</button>
          <button class="btn sm ghost" id="llExample">恢复示例数据</button>
        </div>
      </div>
    </div>
    <div class="row" style="margin-top:14px;justify-content:space-between;align-items:center;gap:8px">
      <div>${v.type === 'layout' ? `<button class="btn sm ghost" id="llRm" ${running ? 'disabled' : ''}>改回口播画面</button>` : ''}</div>
      <div class="row" style="gap:8px">
        <button class="btn" onclick="closeModal()">取消</button>
        <button class="btn" id="llSave">仅保存</button>
        <button class="btn primary" id="llSaveRun" ${running ? 'disabled title="当前有任务正在运行"' : ''}>保存并重渲预览</button>
      </div>
    </div>`);
  box.style.width = 'min(1080px, 96vw)';
  const paintVars = () => {
    const meta = layouts.find((x) => x.name === curLayout);
    const mEl = $('#llMeta', box);
    if (mEl) {
      const badges = [];
      if (meta && (meta.intent_names || []).length) {
        meta.intent_names.forEach((n) => badges.push(`<span class="ll-meta-pill intent">${esc(n)}</span>`));
      }
      if (meta && meta.tone) badges.push(`<span class="ll-meta-pill tone">调性 · ${esc(meta.tone)}</span>`);
      const whenHtml = meta && meta.when ? `<div class="ll-meta-when">${esc(meta.when)}</div>` : '';
      mEl.innerHTML = (badges.length ? `<div class="ll-meta-badges">${badges.join('')}</div>` : '') + whenHtml;
      mEl.style.display = (badges.length || whenHtml) ? '' : 'none';
    }
    $('#llVars', box).innerHTML = meta && (meta.vars || []).length
      ? meta.vars.map((vr) => `<div class="ll-var-row"><code class="ll-var-id">${esc(vr.id)}</code><span class="ll-var-desc">${esc(vr.label || '')}</span></div>`).join('')
      : '<div class="ll-var-empty">无额外字段说明</div>';
  };
  const effBgForPreview = (d) => {
    const out = d && typeof d === 'object' ? { ...d } : null;
    const wantTrans = curLayout !== 'vertical-frame' && (curBgMode === 'transparent' || (curBgMode === 'auto' && p.mode === 'talking' && !!p.aroll && p.motion_transparent !== false));
    if (!out) return wantTrans ? { bg: 'transparent' } : (curBgMode === 'green' ? { bg: 'green' } : (curBgMode === 'pip' ? { bg: 'paper' } : null));
    if (wantTrans) out.bg = 'transparent';
    else if (curBgMode === 'green') out.bg = 'green';
    else if (curBgMode === 'pip' && (!out.bg || out.bg === 'transparent' || out.bg === 'green')) out.bg = 'paper';
    return out;
  };
  const show = async (useData) => {
    paintVars();
    const effStyle = curStyle || projStyle;
    const big = $('#llBig', box);
    big.innerHTML = '<div class="na">预览渲染中…</div>';
    try {
      const baseData = useData !== undefined ? useData : curData;
      const r = await api('/api/preview-layout', { name: curLayout, style: effStyle, aspect, data: effBgForPreview(baseData) });
      curData = r.data || {};
      if (curBgMode === 'auto' && curData.bg === 'transparent' && !(baseData && baseData.bg === 'transparent')) {
        const clean = { ...curData }; delete clean.bg;
        $('#llData', box).value = JSON.stringify(clean, null, 2);
      } else {
        $('#llData', box).value = JSON.stringify(curData, null, 2);
      }
      big.style.aspectRatio = portrait ? '9/16' : '16/9';
      big.style.maxHeight = portrait ? '64vh' : '';
      big.innerHTML = `<iframe src="${r.url}"></iframe>`;
    } catch (e) {
      big.innerHTML = `<div class="na">预览失败：${esc(e.message)}</div>`;
      toast('预览失败：' + e.message, true);
    }
  };
  const parseEditor = () => {
    try {
      const obj = JSON.parse($('#llData', box).value);
      if (!obj || typeof obj !== 'object' || Array.isArray(obj)) { toast('数据格式不对：必须是 JSON 对象 {...}', true); return null; }
      return obj;
    } catch { toast('数据格式不对：请检查 JSON 语法（引号、逗号、括号）', true); return null; }
  };
  const selectLayout = (name) => {
    if (!name || !layouts.some((x) => x.name === name)) return;
    curLayout = name;
    const sel = $('#llLayout', box);
    if (![...sel.options].some((o) => o.value === curLayout)) {
      curIntent = '';
      const isel = $('#llIntent', box); if (isel) isel.value = '';
      sel.innerHTML = buildLayoutOpts('', curLayout);
    }
    sel.value = curLayout;
  };
  const renderAnalysis = (res) => {
    const ab = $('#llAiBox', box); if (!ab || !res) return;
    const recs = res.recommendations || [];
    ab.style.display = 'block';
    ab.innerHTML = `<div class="ll-ai-head">
        <b class="ll-ai-title">🎯 决策库判定：${esc(res.intent_name || res.intent || '—')}</b>
        ${res.secondary_intent_name ? `<span class="tag">次选：${esc(res.secondary_intent_name)}</span>` : ''}
        ${res.reason ? `<span class="ll-ai-reason">${esc(res.reason)}</span>` : ''}
      </div>
      ${recs.length ? `<div class="ll-rec-grid">${recs.map((rc) => `
        <div class="ll-rec-card${rc.name === curLayout ? ' on' : ''}" data-rec-card="${esc(rc.name)}">
          <div class="ll-rec-top"><b class="ll-rec-name">${esc(rc.label)}</b>${rc.tone ? `<span class="ll-rec-tone">${esc(rc.tone)}</span>` : ''}</div>
          <div class="ll-rec-code">${esc(rc.name)}</div>
          ${rc.why || rc.when ? `<div class="ll-rec-desc">${esc((rc.why || rc.when).slice(0, 44))}</div>` : ''}
          <div class="ll-rec-acts">
            <button type="button" class="btn sm ghost" data-rec-pick="${esc(rc.name)}">预览</button>
            <button type="button" class="btn sm" data-rec-fill="${esc(rc.name)}">AI 填此版式</button>
          </div>
        </div>`).join('')}</div>` : ''}`;
    const hi = () => $$('[data-rec-card]', ab).forEach((el) => el.classList.toggle('on', el.dataset.recCard === curLayout));
    $$('[data-rec-card]', ab).forEach((el) => el.onclick = (e) => {
      if (e.target.closest('button')) return;
      selectLayout(el.dataset.recCard); curData = curLayout === origLayout && origData ? JSON.parse(JSON.stringify(origData)) : null;
      hi(); show(curData);
    });
    $$('[data-rec-pick]', ab).forEach((b) => b.onclick = (e) => {
      e.stopPropagation(); selectLayout(b.dataset.recPick); curData = curLayout === origLayout && origData ? JSON.parse(JSON.stringify(origData)) : null;
      hi(); show(curData);
    });
    $$('[data-rec-fill]', ab).forEach((b) => b.onclick = (e) => {
      e.stopPropagation(); selectLayout(b.dataset.recFill); hi(); runAi(b, true);
    });
  };
  $('#llIntent', box) && ($('#llIntent', box).onchange = (e) => {
    curIntent = e.target.value;
    $('#llLayout', box).innerHTML = buildLayoutOpts(curIntent, curLayout);
  });
  $('#llLayout', box).onchange = (e) => {
    curLayout = e.target.value;
    curData = curLayout === origLayout && origData ? JSON.parse(JSON.stringify(origData)) : null;
    show(curData);
  };
  $('#llStyle', box).onchange = (e) => { curStyle = e.target.value; const obj = parseEditor(); show(obj || curData); };
  $('#llBgMode', box) && ($('#llBgMode', box).onchange = (e) => {
    curBgMode = e.target.value;
    const obj = parseEditor() || curData || {};
    const next = { ...obj };
    if (curBgMode === 'transparent') next.bg = 'transparent';
    else if (curBgMode === 'green') next.bg = 'green';
    else if (curBgMode === 'pip') { if (!next.bg || next.bg === 'transparent' || next.bg === 'green') next.bg = 'paper'; }
    else delete next.bg;
    curData = next;
    show(curData);
  });
  $('#llReplay', box).onclick = () => $('#llBig iframe', box)?.contentWindow.postMessage('restart', '*');
  $('#llPreview', box).onclick = () => { const obj = parseEditor(); if (obj) { curData = obj; show(curData); } };
  $('#llExample', box).onclick = () => { curData = null; show(null); };
  const runAi = async (btn, forceLayout) => {
    const old = btn.textContent; btn.disabled = true; btn.textContent = 'AI 生成中…';
    try {
      const r = await api(`/api/projects/${encodeURIComponent(pid)}/line-layout`, {
        id: lid, act: 'ai_fill', layout: forceLayout ? curLayout : '', prompt: $('#llPrompt', box).value.trim()
      });
      if (r.layout && layouts.some((x) => x.name === r.layout)) selectLayout(r.layout);
      if (r.analysis) {
        if (r.analysis.prompt && !$('#llPrompt', box).value.trim()) $('#llPrompt', box).value = r.analysis.prompt;
        renderAnalysis(r.analysis);
      }
      curData = r.data || {};
      await show(curData);
      toast('AI 已填好版式数据，满意后点保存即可');
    } catch (ex) { toast('AI 填充失败：' + ex.message, true); }
    finally { btn.disabled = false; btn.textContent = old; }
  };
  $('#llAiAnalyze', box).onclick = async (e) => {
    const btn = e.currentTarget, old = btn.textContent;
    btn.disabled = true; btn.textContent = 'AI 分析中…';
    try {
      const res = await api(`/api/projects/${encodeURIComponent(pid)}/motion-analyze`, {
        id: lid, prompt: $('#llPrompt', box).value.trim()
      });
      if (res.prompt) $('#llPrompt', box).value = res.prompt;
      renderAnalysis(res);
      toast(`已判定为「${res.intent_name || res.intent}」，生成提示词并推荐 ${(res.recommendations || []).length} 个版式`);
    } catch (ex) { toast('AI 分析失败：' + ex.message, true); }
    finally { btn.disabled = false; btn.textContent = old; }
  };
  $('#llAiFill', box).onclick = (e) => runAi(e.currentTarget, true);
  $('#llAiPick', box).onclick = (e) => runAi(e.currentTarget, false);
  const doSave = async (andRun, btn) => {
    const obj = parseEditor(); if (!obj) return;
    if (curBgMode === 'transparent') obj.bg = 'transparent';
    else if (curBgMode === 'green') obj.bg = 'green';
    else if (curBgMode === 'pip') { if (obj.bg === 'transparent' || obj.bg === 'green') obj.bg = 'paper'; }
    else if (curBgMode === 'auto' && obj.bg === 'transparent') delete obj.bg;
    const old = btn.textContent; btn.disabled = true; btn.textContent = andRun ? '保存并开始重渲…' : '保存中…';
    try {
      const r = await api(`/api/projects/${encodeURIComponent(pid)}/line-layout`, {
        id: lid, act: 'save', layout: curLayout, data: obj, style: curStyle, pip: curBgMode === 'pip'
      });
      if (andRun) {
        const order = ((D.status || {}).order) || ['layouts', 'timeline', 'preview'];
        const stages = ['layouts', 'timeline', 'preview'].filter((s) => order.includes(s));
        const rr = await api(`/api/projects/${encodeURIComponent(pid)}/run`, { stages: stages.length ? stages : ['layouts', 'timeline', 'preview'] });
        if (!rr.ok) toast(rr.msg, true);
        else toast(`${lid} 版式已更新${r.synced ? '（已同步草稿）' : ''}，正在重新渲染版式与预览`);
      } else {
        toast(`${lid} 版式已保存${r.synced ? '（已同步草稿）' : ''}，从「渲染版式」重跑后生效`);
      }
      closeModal(); LAST = ''; renderProject();
    } catch (ex) {
      toast('保存失败：' + ex.message, true);
      btn.disabled = false; btn.textContent = old;
    }
  };
  $('#llSave', box).onclick = (e) => doSave(false, e.currentTarget);
  $('#llSaveRun', box).onclick = (e) => doSave(true, e.currentTarget);
  const rmBtn = $('#llRm', box);
  if (rmBtn) rmBtn.onclick = async () => {
    if (!await odConfirm('移除当前版式？', `${lid} 将恢复为普通口播画面。`, '移除版式', {danger:true})) return;
    try {
      const r = await api(`/api/projects/${encodeURIComponent(pid)}/line-layout`, { id: lid, act: 'remove' });
      closeModal(); toast(`${lid} 已改回口播画面${r.synced ? '（已同步到草稿）' : ''}，重跑「渲染版式」或「生成时间线」生效`);
      LAST = ''; renderProject();
    } catch (ex) { toast(ex.message, true); }
  };
  show(curData);
}


// ---------------- 桌面端性能保护 & 版本检测更新 ----------------
let _OD_LAST_UPDATE = null;
function odInitDesktopMode() {
  const isDesk = Boolean((window.APP_CFG && window.APP_CFG.is_desktop) || window.pywebview || /OneDraft/i.test(navigator.userAgent));
  if (isDesk) document.documentElement.classList.add('is-desktop');
}
function odObserveMedia() {
  if (window._odMediaObsInit || typeof IntersectionObserver === 'undefined') return;
  window._odMediaObsInit = true;
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      const v = e.target;
      if (!e.isIntersecting && !v.paused && !v.dataset.keepPlaying) {
        try { v.pause(); } catch (_) {}
      }
    }
  }, { rootMargin: '200px 0px' });
  const attach = (root) => {
    (root.querySelectorAll ? root.querySelectorAll('video') : []).forEach((v) => {
      if (!v.dataset.odObs) { v.dataset.odObs = '1'; io.observe(v); }
    });
  };
  attach(document);
  const mo = new MutationObserver((muts) => {
    for (const m of muts) m.addedNodes.forEach((n) => {
      if (n.nodeType !== 1) return;
      if (n.tagName === 'VIDEO') { if (!n.dataset.odObs) { n.dataset.odObs = '1'; io.observe(n); } }
      else if (n.querySelectorAll) attach(n);
    });
  });
  if (document.body) mo.observe(document.body, { childList: true, subtree: true });
}
function odOpenExternal(url) {
  if (!url) return;
  if (window.APP_CFG && window.APP_CFG.is_desktop) {
    api('/api/open-external', { method: 'POST', body: JSON.stringify({ url }) }).catch(() => window.open(url, '_blank', 'noopener'));
  } else {
    window.open(url, '_blank', 'noopener');
  }
}
function odRenderUpdateBadge(info) {
  const box = $('#pnavVer');
  if (!box) return;
  const d = info || _OD_LAST_UPDATE || null;
  const cur = (d && d.current) || (window.APP_CFG && window.APP_CFG.version) || '';
  const isDev = Boolean((d && d.is_dev) || (cur && /^[0-9a-f]{7,}$/i.test(cur)));
  const verText = cur ? (isDev ? '开发版' : `v${cur}`) : '当前版本';
  const hasNew = Boolean(d && d.has_update && d.latest);
  const stHtml = d && d.error
    ? `<span class="pnav-vst err" title="${esc(d.error)}">检查失败</span>`
    : hasNew
      ? `<span class="pnav-vst" style="color:var(--accent,#E05A2B);font-weight:600">有新版</span>`
      : d
        ? `<span class="pnav-vst ok">已是最新</span>`
        : '';
  const btnText = hasNew ? `↓ 下载新版 v${esc(d.latest)}` : '检查新版本';
  const btnTitle = hasNew
    ? `发现新版本 v${d.latest}（当前 ${verText}），点击查看并下载`
    : `当前版本 ${verText}，点击检查更新`;
  box.innerHTML = `<div class="pnav-ver-row"><span class="pnav-vtag" title="当前版本">${esc(verText)}</span>${stHtml}</div>
    <button type="button" class="pnav-upd-btn ${hasNew ? 'has-new' : ''}" id="pnavUpdBtn" title="${esc(btnTitle)}">${btnText}</button>`;
  const btn = $('#pnavUpdBtn', box);
  if (btn) {
    btn.onclick = async () => {
      if (hasNew) { odShowUpdateModal(d); return; }
      btn.disabled = true; btn.textContent = '检查中…';
      const r = await odCheckUpdate(true);
      odShowUpdateModal(r);
    };
  }
}
async function odCheckUpdate(force = false) {
  try {
    const info = await api(`/api/update/check${force ? '?force=1' : ''}`);
    _OD_LAST_UPDATE = info;
    odRenderUpdateBadge(info);
    return info;
  } catch (e) {
    return { error: String(e), has_update: false };
  }
}
function odShowUpdateModal(info) {
  const d = info || _OD_LAST_UPDATE;
  if (!d) { odCheckUpdate(true).then((r) => odShowUpdateModal(r)); return; }
  const old = $('#odUpdModal'); if (old) old.remove();
  const wrap = document.createElement('div');
  wrap.id = 'odUpdModal';
  wrap.className = 'upd-modal-mask';
  const curLabel = d.is_dev ? `开发版（${esc(d.current || 'dev')}）` : `v${esc(d.current || '?')}`;
  const latLabel = d.latest ? `v${esc(d.latest)}` : '未获取到';
  const statusHtml = d.error
    ? `<div class="upd-st err">检查更新失败：${esc(d.error)}</div>`
    : d.has_update
      ? `<div class="upd-st new">发现新版本 <b>${latLabel}</b>（当前 ${curLabel}）</div>`
      : `<div class="upd-st ok">${d.is_dev ? `当前运行源码开发版，最新公开发布版为 <b>${latLabel}</b>` : `已是最新版本（${curLabel}）`}</div>`;
  const dlText = d.asset_name ? `下载安装包（${esc(d.asset_name)}）` : '前往 GitHub 下载新版';
  const notes = (d.notes || '').trim();
  wrap.innerHTML = `<div class="upd-modal">
    <div class="upd-hd"><b>版本与更新</b><button class="btn sm ghost" id="updClose">✕</button></div>
    ${statusHtml}
    ${notes ? `<div class="upd-notes"><div class="upd-notes-t">更新说明</div><pre>${esc(notes)}</pre></div>` : ''}
    <div class="upd-ft">
      <button class="btn sm ghost" id="updRecheck">重新检查</button>
      ${d.release_url ? `<button class="btn sm ghost" id="updRel">发布页</button>` : ''}
      ${d.download_url ? `<button class="btn sm primary" id="updDl">${dlText}</button>` : ''}
    </div>
  </div>`;
  document.body.appendChild(wrap);
  const close = () => wrap.remove();
  wrap.onclick = (e) => { if (e.target === wrap) close(); };
  $('#updClose', wrap).onclick = close;
  $('#updRecheck', wrap).onclick = async () => {
    const b = $('#updRecheck', wrap); b.disabled = true; b.textContent = '检查中…';
    const r = await odCheckUpdate(true);
    odShowUpdateModal(r);
  };
  if ($('#updRel', wrap)) $('#updRel', wrap).onclick = () => odOpenExternal(d.release_url);
  if ($('#updDl', wrap)) $('#updDl', wrap).onclick = () => odOpenExternal(d.download_url);
}
window.odCheckUpdate = odCheckUpdate;
window.odShowUpdateModal = odShowUpdateModal;
window.odOpenExternal = odOpenExternal;


// ---------------- 阶段三：时间线多选（拖拽框选 / Cmd+Click / Shift+Click / 批量操作栏） ----------------
(function () {
  const SEL_SELECTOR = '.tl-sline[data-line], .tl-block[data-fxid], .tl-block[data-fx], .tl-pfx[data-pfx], .tl-camfx[data-camfx], .tl-sfx[data-sfx-id], .tl-kw[data-kw-id], .tl-block[data-slot], .tl-cap[data-cap], .tl-cap2[data-cap2]';

  function blockFromEl(el) {
    if (!el || !el.dataset) return null;
    if (el.dataset.line) return { kind: 'line', id: el.dataset.line };
    if (el.dataset.fxid || el.dataset.fx) return { kind: 'fx', id: el.dataset.fxid || el.dataset.fx };
    if (el.dataset.pfx) return { kind: 'pfx', id: el.dataset.pfx };
    if (el.dataset.camfx) return { kind: 'camfx', id: el.dataset.camfx };
    if (el.dataset.sfxId) return { kind: 'sfx', id: el.dataset.sfxId, name: el.dataset.sfxName || '' };
    if (el.dataset.kwId) return { kind: 'kw', id: el.dataset.kwId, word: el.dataset.kwWord || '' };
    if (el.dataset.slot) return { kind: 'screen', key: el.dataset.slot };
    if (el.dataset.cap !== undefined) return { kind: 'cap', i: Number(el.dataset.cap) };
    if (el.dataset.cap2 !== undefined) return { kind: 'cap2', i: Number(el.dataset.cap2) };
    return null;
  }

  function blockKey(b) {
    if (!b || !b.kind) return '';
    return `${b.kind}|${b.id || b.key || ''}|${b.i ?? ''}|${b.name || b.word || ''}`;
  }
  window.tlBlockKey = blockKey;

  function uniqueBlocks(arr) {
    const out = [], seen = new Set();
    for (const b of (arr || [])) {
      const k = blockKey(b);
      if (k && !seen.has(k)) { seen.add(k); out.push(b); }
    }
    return out;
  }

  function openBatchBrollModal(ctx, list, lineIds) {
    const old = document.getElementById('odBatchBrollModal');
    if (old) old.remove();
    const mask = document.createElement('div');
    mask.id = 'odBatchBrollModal';
    mask.className = 'bpick-mask';
    mask.innerHTML = `<div class="bpick-modal">
      <div class="bpick-hd"><h3>🔍 批量搜视频素材（已选 ${lineIds.length} 句）</h3><button type="button" class="btn sm ghost" id="bpClose">✕</button></div>
      <div class="bpick-bar">
        <input type="text" id="bpQuery" placeholder="可选：补充统一风格/关键词（如 暗色科技、极简办公；留空按各句原意搜）">
        <label class="bpick-ov" title="勾选后所有选中句子都直接用上方关键词搜索；不勾选则追加到各句原词后面"><input type="checkbox" id="bpOverride"> 覆盖各句原词</label>
        <button type="button" class="btn sm" id="bpSearch">重新搜索</button>
        <button type="button" class="btn sm ghost" id="bpAutoPick" title="为每句自动挑选一个不重复的排前候选">⚡ 自动选最优</button>
      </div>
      <div class="bpick-body" id="bpBody"><div class="bpick-empty">正在为 ${lineIds.length} 句并发搜索候选素材…</div></div>
      <div class="bpick-ft">
        <span class="tl-batch-sum" id="bpFootSum">已选 0 / ${lineIds.length} 句</span>
        <div class="bpick-ft-acts">
          <button type="button" class="btn sm ghost" id="bpCancel">取消</button>
          <button type="button" class="btn sm primary" id="bpApply" disabled>应用已选素材</button>
        </div>
      </div>
    </div>`;
    document.body.appendChild(mask);
    const close = () => mask.remove();
    mask.onclick = (e) => { if (e.target === mask) close(); };
    $('#bpClose', mask).onclick = close;
    $('#bpCancel', mask).onclick = close;

    let items = [];
    const picked = {}; // lid -> cand_id

    const updateFoot = () => {
      const n = Object.keys(picked).length;
      $('#bpFootSum', mask).textContent = `已选 ${n} / ${lineIds.length} 句`;
      const ap = $('#bpApply', mask);
      ap.disabled = n === 0;
      ap.textContent = n ? `应用已选素材（${n} 句）` : '应用已选素材';
    };

    const renderRows = () => {
      const body = $('#bpBody', mask);
      if (!items.length) { body.innerHTML = '<div class="bpick-empty">没有可展示的句子</div>'; updateFoot(); return; }
      body.innerHTML = items.map((it) => {
        const selId = picked[it.id] || '';
        const cands = Array.isArray(it.cands) ? it.cands : [];
        return `<div class="bpick-row" data-bprow="${esc(it.id)}">
          <div class="bpick-row-hd">
            <b>${esc(it.id)}</b>
            <span class="bpick-txt" title="${esc(it.text || '')}">${esc(it.text || '（无文案）')}</span>
            ${it.query ? `<span class="bpick-q">词：${esc(it.query)}</span>` : ''}
            <span class="bpick-st">${selId ? '✓ 已选' : (it.error ? esc(it.error) : '未选')}</span>
          </div>
          ${cands.length ? `<div class="bpick-grid">${cands.map((c) => `
            <div class="bpick-card ${selId === c.id ? 'on' : ''}" data-bplid="${esc(it.id)}" data-bpcid="${esc(c.id)}" data-bpurl="${esc(c.url || '')}" title="点击选中 · 悬停预览">
              ${c.thumb ? `<img src="${esc(c.thumb)}" loading="lazy" alt="">` : ''}
              <div class="bpick-meta"><span>${esc(c.site || '')}</span><span>${c.dur ? Math.round(c.dur) + 's' : ''}</span></div>
            </div>`).join('')}</div>` : `<div class="bpick-empty">${esc(it.error || '未搜到候选素材，可调整上方关键词重试')}</div>`}
        </div>`;
      }).join('');

      $$('.bpick-card', body).forEach((card) => {
        card.onclick = () => {
          const lid = card.dataset.bplid, cid = card.dataset.bpcid;
          if (picked[lid] === cid) delete picked[lid];
          else picked[lid] = cid;
          const row = card.closest('.bpick-row');
          if (row) {
            $$('.bpick-card', row).forEach((c) => c.classList.toggle('on', c.dataset.bpcid === picked[lid]));
            const st = $('.bpick-st', row);
            if (st) st.textContent = picked[lid] ? '✓ 已选' : '未选';
          }
          updateFoot();
        };
        card.onmouseenter = () => {
          const u = card.dataset.bpurl;
          if (!u || card.querySelector('video')) return;
          const v = document.createElement('video');
          v.src = u; v.muted = true; v.loop = true; v.playsInline = true; v.autoplay = true;
          v.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;object-fit:cover;pointer-events:none';
          card.appendChild(v);
          v.play().catch(() => {});
        };
        card.onmouseleave = () => {
          const v = card.querySelector('video');
          if (v) { try { v.pause(); v.removeAttribute('src'); v.load(); } catch (_) {} v.remove(); }
        };
      });
      updateFoot();
    };

    const runSearch = async () => {
      const sbtn = $('#bpSearch', mask);
      sbtn.disabled = true; sbtn.textContent = '搜索中…';
      $('#bpBody', mask).innerHTML = `<div class="bpick-empty">正在为 ${lineIds.length} 句并发搜索候选素材…</div>`;
      try {
        const r = await api(`/api/projects/${encodeURIComponent(ctx.pid)}/timeline-batch`, {
          blocks: list,
          action: 'broll_batch_search',
          prompt: ($('#bpQuery', mask).value || '').trim(),
          override_query: $('#bpOverride', mask).checked,
          limit: 6
        });
        items = r.items || [];
        items.forEach((it) => {
          if (it.current_id && (it.cands || []).some((c) => c.id === it.current_id) && !picked[it.id]) {
            picked[it.id] = it.current_id;
          }
        });
        renderRows();
      } catch (ex) {
        $('#bpBody', mask).innerHTML = `<div class="bpick-empty" style="color:var(--err)">搜索失败：${esc(ex.message)}</div>`;
      }
      sbtn.disabled = false; sbtn.textContent = '重新搜索';
    };

    $('#bpSearch', mask).onclick = runSearch;
    $('#bpQuery', mask).onkeydown = (e) => { if (e.key === 'Enter') runSearch(); };
    $('#bpAutoPick', mask).onclick = () => {
      const used = new Set();
      items.forEach((it) => {
        const cands = it.cands || [];
        if (!cands.length) return;
        const chosen = cands.find((c) => !used.has(c.id)) || cands[0];
        used.add(chosen.id);
        picked[it.id] = chosen.id;
      });
      renderRows();
      toast('已自动为各句选好不重复候选，确认后点「应用已选素材」');
    };
    $('#bpApply', mask).onclick = async () => {
      const picks = Object.entries(picked).map(([id, cand]) => ({ id, cand }));
      if (!picks.length) return;
      const ap = $('#bpApply', mask);
      ap.disabled = true; ap.textContent = '应用中…';
      try {
        const r = await api(`/api/projects/${encodeURIComponent(ctx.pid)}/timeline-batch`, {
          blocks: list, action: 'broll_batch_apply', picks
        });
        toast(r.msg || '已批量应用素材');
        close();
        LAST = '';
        renderProject();
      } catch (ex) {
        toast(ex.message, true);
        updateFoot();
      }
    };
    runSearch();
  }

  function openBatchPromptModal(opts) {
    return new Promise((resolve) => {
      const old = document.getElementById('odBatchPromptMask');
      if (old) old.remove();
      const mask = document.createElement('div');
      mask.id = 'odBatchPromptMask';
      mask.className = 'bprompt-mask';
      const ids = Array.isArray(opts.lineIds) ? opts.lineIds : [];
      const presets = Array.isArray(opts.presets) ? opts.presets : [];
      const chipsHtml = ids.slice(0, 16).map((id) => `<span class="chip">${esc(id)}</span>`).join('') +
        (ids.length > 16 ? `<span class="chip">…等 ${ids.length} 句</span>` : '');
      mask.innerHTML = `
        <div class="bprompt-modal" role="dialog" aria-modal="true">
          <div class="bprompt-hd">
            <div>
              <h3>${esc(opts.title || '批量 AI 编辑')}</h3>
              ${opts.subtitle ? `<p>${esc(opts.subtitle)}</p>` : ''}
            </div>
            <button type="button" class="bprompt-close" id="bpClose" title="关闭 (Esc)">×</button>
          </div>
          <div class="bprompt-body">
            ${ids.length ? `<div class="bprompt-scope"><span class="bprompt-scope-lab">已选范围（${ids.length} 句）</span>${chipsHtml}</div>` : ''}
            <div class="bprompt-field">
              <label for="bpPromptTa">${esc(opts.label || '输入你的批量编辑指令')}</label>
              <textarea id="bpPromptTa" class="bprompt-ta" rows="5" placeholder="${esc(opts.placeholder || '')}"></textarea>
            </div>
            ${presets.length ? `
              <div class="bprompt-presets">
                <span class="bprompt-presets-lab">快捷风格灵感（点一下直接填入，可继续补充）：</span>
                <div class="bprompt-presets-row">
                  ${presets.map((p, idx) => `<button type="button" class="bprompt-pill" data-pidx="${idx}">${esc(p.label)}</button>`).join('')}
                </div>
              </div>` : ''}
          </div>
          <div class="bprompt-ft">
            <span class="bprompt-hint">⌘/Ctrl + Enter 快速执行 · 留空则由 AI 自由发挥</span>
            <div class="bprompt-acts">
              <button type="button" class="btn sm ghost" id="bpCancel">取消</button>
              <button type="button" class="btn sm primary" id="bpSubmit">${esc(opts.submitText || '开始执行')}</button>
            </div>
          </div>
        </div>`;
      document.body.appendChild(mask);
      const ta = $('#bpPromptTa', mask);
      const finish = (val) => {
        document.removeEventListener('keydown', onKey, true);
        mask.remove();
        resolve(val);
      };
      const onKey = (e) => {
        if (e.key === 'Escape' && !e.isComposing) {
          e.preventDefault();
          e.stopPropagation();
          finish(null);
        } else if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
          e.preventDefault();
          e.stopPropagation();
          finish(ta.value);
        }
      };
      document.addEventListener('keydown', onKey, true);
      mask.addEventListener('pointerdown', (e) => { if (e.target === mask) finish(null); });
      $('#bpClose', mask).onclick = () => finish(null);
      $('#bpCancel', mask).onclick = () => finish(null);
      $('#bpSubmit', mask).onclick = () => finish(ta.value);
      $$('.bprompt-pill', mask).forEach((pill) => {
        pill.onclick = () => {
          const item = presets[Number(pill.dataset.pidx)];
          if (!item) return;
          const cur = ta.value.trim();
          ta.value = cur ? (cur.includes(item.text) ? cur : `${cur}；${item.text}`) : item.text;
          ta.focus();
          ta.setSelectionRange(ta.value.length, ta.value.length);
        };
      });
      setTimeout(() => ta.focus(), 20);
    });
  }

  function renderBatchInspector() {
    const insp = document.getElementById('tlInsp');
    const ctx = window.TLXP;
    if (!insp || !ctx) return;
    const list = Array.isArray(state.selBlocks) ? state.selBlocks : [];
    if (list.length < 2) return;
    const lib = window.LIB || {};
    const sfxList = (lib.audio || []).filter((a) => a.sub === 'sound_effect' && a.name).slice(0, 60);
    const lineIds = [...new Set(list.map((b) => b.id).filter(Boolean))];
    const kinds = new Set(list.map((b) => b.kind));
    const byKind = {};
    const KLAB = { line: '导演稿', fx: '素材/动效', pfx: '人物特效', camfx: '运镜', sfx: '音效', kw: '关键词', screen: '录屏位', cap: '字幕', cap2: '译文' };
    list.forEach((b) => { const k = KLAB[b.kind] || b.kind; byKind[k] = (byKind[k] || 0) + 1; });
    const summary = Object.entries(byKind).map(([k, n]) => `${k} ${n}`).join(' · ');
    const hasLineIds = lineIds.length > 0;
    const hasMediaTarget = hasLineIds && (kinds.has('fx') || kinds.has('line'));
    const hasCamTarget = hasLineIds && (kinds.has('camfx') || kinds.has('line'));
    const hasSfxTarget = hasLineIds && (kinds.has('sfx') || kinds.has('line'));
    const hasRemovableFx = list.some((b) => ['pfx', 'camfx', 'sfx', 'kw', 'fx'].includes(b.kind));

    insp.innerHTML = `
      <div class="tl-batch-bar">
        <div class="tl-batch-hd">
          <b>已多选 ${list.length} 个模块</b>
          <span class="tl-batch-sum">${esc(summary)}</span>
          <span style="flex:1"></span>
          <button type="button" class="btn sm primary" id="tlBatchAgent">✨ 发给 Agent 批量处理</button>
          <button type="button" class="btn sm ghost" id="tlBatchClear">✕ 清空选择 (Esc)</button>
        </div>
        <div class="tl-batch-chips">${list.slice(0, 14).map((b) => `<span class="chip">${esc(KLAB[b.kind] || b.kind)} ${esc(b.id || b.key || (b.i !== undefined ? '#' + (b.i + 1) : ''))}</span>`).join('')}${list.length > 14 ? `<span class="chip">…等 ${list.length} 个</span>` : ''}</div>
        <div class="tl-batch-acts">
          ${hasMediaTarget ? `
            <button type="button" class="btn sm primary" id="tlBatchBrollPick" ${ctx.running ? 'disabled' : ''}>🔍 批量搜素材</button>
            <button type="button" class="btn sm" data-tbatch="broll_auto_batch" ${ctx.running ? 'disabled' : ''} title="按各句内容并发搜素材并自动选不重复候选替换">⚡ 一键自动配素材</button>
            <button type="button" class="btn sm" data-tbatch="broll_motion" ${ctx.running ? 'disabled' : ''}>🎞 批量默认动效</button>
            <button type="button" class="btn sm" data-tbatch="broll_custom_html" ${ctx.running ? 'disabled' : ''}>✨ 批量 AI 动效</button>
            <button type="button" class="btn sm ghost" data-tbatch="broll_off" ${ctx.running ? 'disabled' : ''}>批量关闭素材</button>
            <button type="button" class="btn sm ghost" data-tbatch="broll_on" ${ctx.running ? 'disabled' : ''}>批量恢复素材</button>
          ` : ''}
          ${hasCamTarget ? `
            <button type="button" class="btn sm" data-tbatch="set_camera" data-val="punch_in" ${ctx.running ? 'disabled' : ''}>🎥 批量加放大运镜</button>
            <button type="button" class="btn sm" data-tbatch="clear_camera" ${ctx.running ? 'disabled' : ''}>取消运镜</button>
          ` : ''}
          ${(hasSfxTarget && sfxList.length) ? `<span class="tl-batch-inline"><select id="tlBatchSfxSel">${sfxList.map((a) => `<option value="${esc(a.name)}">${esc(a.name)}</option>`).join('')}</select><button type="button" class="btn sm" data-tbatch="add_sfx" ${ctx.running ? 'disabled' : ''}>🔊 批量加音效</button></span>` : ''}
          ${hasRemovableFx ? `<button type="button" class="btn sm danger" data-tbatch="delete_blocks" ${ctx.running ? 'disabled' : ''}>🗑 批量移除选中特效</button>` : ''}
        </div>
        <div class="tl-insp-note">提示：空白处拖动可框选 · Cmd/Ctrl+点击可加减选 · Shift+点击可区间连选 · Esc 清空</div>
      </div>`;

    $('#tlBatchClear', insp).onclick = () => window.tlSetMultiSel([], true);
    $('#tlBatchBrollPick', insp) && ($('#tlBatchBrollPick', insp).onclick = () => openBatchBrollModal(ctx, list, lineIds));
    $('#tlBatchAgent', insp).onclick = () => {
      if (window.OD_AGENT && window.OD_AGENT.openWithPrompt) {
        window.OD_AGENT.openWithPrompt(`请帮我批量处理当前选中的这 ${list.length} 个模块：`);
      } else {
        toast('未检测到右侧 Agent 助手面板', true);
      }
    };
    function createBatchProgressDock(opts) {
      const oldEl = document.getElementById('batchProgDock');
      if (oldEl) {
        if (oldEl._timer) clearInterval(oldEl._timer);
        if (oldEl._autoHide) clearTimeout(oldEl._autoHide);
        oldEl.remove();
      }
      const ids = Array.isArray(opts.lineIds) ? opts.lineIds : [];
      const total = ids.length;
      const baseTitle = opts.title || '批量处理中';
      const indet = !!opts.indeterminate;
      const cancellable = opts.cancellable !== false;
      const startMs = Date.now();
      let aborted = false;
      let doneCount = 0;
      const errs = [];

      const fmtDur = (ms) => {
        const s = Math.max(0, Math.floor(ms / 1000));
        const m = Math.floor(s / 60);
        return `${String(m).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
      };

      const dock = document.createElement('div');
      dock.id = 'batchProgDock';
      dock.className = 'bprog-dock';
      dock.innerHTML = `
        <div class="bprog-hd">
          <div class="bprog-title-wrap">
            <span class="bprog-spin" data-role="spin"></span>
            <span class="bprog-title" data-role="title">${esc(baseTitle)}${total ? `（0 / ${total}）` : ''}</span>
          </div>
          <span class="bprog-timer" data-role="timer">已耗时 00:00</span>
        </div>
        <div class="bprog-body">
          <div class="bprog-bar"><div class="bprog-fill${indet ? ' indet' : ''}" data-role="fill"></div></div>
          <div class="bprog-sub" data-role="sub">${esc(typeof opts.stepText === 'function' ? opts.stepText(ids[0] || '') : (opts.stepText || '后台正在处理，请稍候…'))}</div>
          ${ids.length ? `<div class="bprog-chips" data-role="chips">${ids.map((lid, i) => `<span class="bprog-chip" data-idx="${i}">${esc(lid)}</span>`).join('')}</div>` : ''}
          <div class="bprog-err" data-role="err" style="display:none"></div>
        </div>
        <div class="bprog-ft">
          <span class="bprog-hint" data-role="hint">${cancellable ? '每句完成后自动保存，可随时停止剩余' : '后台正在运行，请勿关闭页面'}</span>
          <div class="bprog-acts">
            ${cancellable ? `<button type="button" class="btn sm ghost" data-role="stop">停止剩余</button>` : ''}
            <button type="button" class="btn sm" data-role="close" style="display:none">关闭</button>
          </div>
        </div>
      `;
      document.body.appendChild(dock);

      const spinEl = dock.querySelector('[data-role="spin"]');
      const titleEl = dock.querySelector('[data-role="title"]');
      const timerEl = dock.querySelector('[data-role="timer"]');
      const fillEl = dock.querySelector('[data-role="fill"]');
      const subEl = dock.querySelector('[data-role="sub"]');
      const errEl = dock.querySelector('[data-role="err"]');
      const hintEl = dock.querySelector('[data-role="hint"]');
      const stopBtn = dock.querySelector('[data-role="stop"]');
      const closeBtn = dock.querySelector('[data-role="close"]');

      dock._timer = setInterval(() => {
        timerEl.textContent = `已耗时 ${fmtDur(Date.now() - startMs)}`;
      }, 1000);

      if (stopBtn) {
        stopBtn.onclick = () => {
          aborted = true;
          stopBtn.disabled = true;
          stopBtn.textContent = '正在停止…';
          hintEl.textContent = '当前这一句完成后将停止剩余任务';
        };
      }
      closeBtn.onclick = () => {
        if (dock._timer) clearInterval(dock._timer);
        if (dock._autoHide) clearTimeout(dock._autoHide);
        dock.remove();
      };

      const chipOf = (idx) => dock.querySelector(`.bprog-chip[data-idx="${idx}"]`);

      return {
        setRunning(idx) {
          const lid = ids[idx] || '';
          titleEl.textContent = `${baseTitle}（${idx + 1} / ${total}）`;
          if (!indet && total > 0) {
            fillEl.style.width = `${Math.max(4, Math.round((doneCount / total) * 100))}%`;
          }
          if (typeof opts.stepText === 'function') {
            subEl.textContent = opts.stepText(lid, idx, total);
          }
          const ch = chipOf(idx);
          if (ch) {
            ch.className = 'bprog-chip run';
            ch.textContent = `⏳ ${lid}`;
            ch.scrollIntoView({ block: 'nearest', inline: 'nearest' });
          }
        },
        setDone(idx, ok, errMsg) {
          const lid = ids[idx] || '';
          doneCount++;
          if (!indet && total > 0) {
            fillEl.style.width = `${Math.round((doneCount / total) * 100)}%`;
          }
          const ch = chipOf(idx);
          if (ch) {
            ch.className = `bprog-chip ${ok ? 'ok' : 'fail'}`;
            ch.textContent = `${ok ? '✓' : '✕'} ${lid}`;
            if (!ok && errMsg) ch.title = errMsg;
          }
          if (!ok && errMsg) {
            errs.push(`${lid}：${errMsg}`);
            errEl.style.display = '';
            errEl.textContent = errs.join('；');
          }
        },
        markAll(ok, errMsg) {
          ids.forEach((lid, idx) => {
            const ch = chipOf(idx);
            if (ch) {
              ch.className = `bprog-chip ${ok ? 'ok' : 'fail'}`;
              ch.textContent = `${ok ? '✓' : '✕'} ${lid}`;
            }
          });
          if (!ok && errMsg) {
            errEl.style.display = '';
            errEl.textContent = errMsg;
          }
        },
        isAborted() { return aborted; },
        finish({ okCount = 0, failCount = 0, aborted: wasAborted = false, summaryMsg = '' } = {}) {
          if (dock._timer) { clearInterval(dock._timer); dock._timer = null; }
          timerEl.textContent = `总耗时 ${fmtDur(Date.now() - startMs)}`;
          const hasWarn = failCount > 0 || wasAborted;
          spinEl.className = `bprog-ico ${hasWarn ? 'warn' : 'ok'}`;
          spinEl.textContent = hasWarn ? '!' : '✓';
          fillEl.classList.remove('indet');
          fillEl.classList.add(hasWarn ? 'warn' : 'ok');
          fillEl.style.width = total > 0 && wasAborted ? `${Math.round((doneCount / total) * 100)}%` : '100%';
          titleEl.textContent = wasAborted
            ? `${baseTitle}已停止`
            : (failCount > 0 ? `${baseTitle}完成（${failCount} 句失败）` : `${baseTitle}完成`);
          subEl.textContent = summaryMsg || `已完成 ${okCount} / ${total} 句${failCount ? `，失败 ${failCount} 句` : ''}`;
          hintEl.textContent = hasWarn ? '可查看失败原因后关闭' : '时间轴已自动刷新';
          if (stopBtn) stopBtn.style.display = 'none';
          closeBtn.style.display = '';
          if (!hasWarn) {
            dock._autoHide = setTimeout(() => { if (dock.isConnected) dock.remove(); }, 8000);
          }
        }
      };
    }

    $$('[data-tbatch]', insp).forEach((btn) => btn.onclick = async () => {
      if (window.__odBatchRunning) return toast('已有批量任务正在后台运行中，请先等待完成或停止', true);
      const action = btn.dataset.tbatch;
      let val = btn.dataset.val || '';
      let promptTxt = '';
      if (action === 'add_sfx') {
        val = ($('#tlBatchSfxSel', insp) || {}).value || '';
        if (!val) return toast('先选择一个音效', true);
      } else if (action === 'broll_custom_html') {
        const p0 = await openBatchPromptModal({
          title: '✨ 批量 AI 动效（自由 HTML 动画）',
          subtitle: `将为选中的 ${lineIds.length} 个素材句统一生成定制 HTML 动效，保持整体视觉风格一致。`,
          lineIds,
          label: '告诉 AI 你想要的视觉风格、动效节奏或排版要求',
          placeholder: '例如：统一采用暖米色纸感卡片 + 墨绿强调色，节奏轻快有弹性，关键词和数字放大弹出，整体干净有杂志感…（留空则由 AI 根据各句内容自由设计）',
          presets: [
            { label: '纸感手绘 · 轻快弹入', text: '暖米色纸感卡片风格，搭配手绘感线条与轻快弹性入场动效' },
            { label: '暗夜科技 · 霓虹数据感', text: '深色科技感界面，霓虹渐变高亮与流畅数据流转动画' },
            { label: '极简杂志 · 大字排版', text: '极简杂志排版风，留白克制，大字号标题与清晰层级递进' },
            { label: '高对比强调 · 核心数字', text: '高对比色块与醒目数字放大强调，节奏干脆利落' },
            { label: '柔和扁平 · 流畅缓动', text: '柔和扁平插画风，丝滑缓动过渡，视觉舒适耐看' }
          ],
          submitText: `✨ 开始批量生成（${lineIds.length} 句）`
        });
        if (p0 === null) return;
        promptTxt = p0.trim();
      } else if (action === 'broll_auto_batch') {
        const p0 = await openBatchPromptModal({
          title: '⚡ 一键自动配素材',
          subtitle: `将为选中的 ${lineIds.length} 句并发检索素材库，并自动挑选互不重复的候选片段。`,
          lineIds,
          label: '统一画面风格或主题偏好（可选）',
          placeholder: '例如：电影感冷色调、极简办公桌面、自然光生活记录…（留空则按各句口播原意精准匹配）',
          presets: [
            { label: '电影感冷色调', text: '电影感冷色调，景深柔和' },
            { label: '极简办公桌面', text: '极简现代办公桌面与效率工具特写' },
            { label: '自然阳光生活感', text: '温暖自然光，真实生活感镜头' },
            { label: '科技未来感暗调', text: '暗调科技感、光影与数字元素' }
          ],
          submitText: `⚡ 开始自动匹配（${lineIds.length} 句）`
        });
        if (p0 === null) return;
        promptTxt = p0.trim();
      } else if (action === 'delete_blocks') {
        if (!await odConfirm('批量移除片段？', `将从时间线移除选中的 ${list.length} 个特效或素材模块。`, '批量移除', {danger:true})) return;
      }

      const old = btn.textContent;
      const allBatchBtns = $$('[data-tbatch]', insp);
      const setBtnsBusy = (busy) => allBatchBtns.forEach((b) => { b.disabled = busy; });

      // 逐句执行的耗时动效任务：展示右下角实时进度浮窗 + 支持中途停止剩余
      if (action === 'broll_custom_html' || action === 'broll_motion') {
        const isHtml = action === 'broll_custom_html';
        const prog = createBatchProgressDock({
          title: isHtml ? '✨ 批量生成 AI 动效' : '🎞 批量生成默认动效',
          lineIds,
          cancellable: true,
          stepText: (lid) => isHtml
            ? `正在为 ${lid} 编写 HTML 动画并渲染预览，通常需 15~45 秒…`
            : `正在为 ${lid} 匹配动效版式并渲染预览…`
        });
        window.__odBatchRunning = true;
        setBtnsBusy(true);
        let okCount = 0;
        const failList = [];
        try {
          for (let i = 0; i < lineIds.length; i++) {
            if (prog.isAborted()) break;
            const lid = lineIds[i];
            prog.setRunning(i);
            btn.textContent = `${isHtml ? 'AI 动效生成中' : '默认动效生成中'}（${i + 1}/${lineIds.length}）…`;
            try {
              await api(`/api/projects/${encodeURIComponent(ctx.pid)}/timeline-batch`, {
                blocks: [{ kind: 'fx', id: lid }],
                action,
                value: val,
                prompt: promptTxt
              });
              okCount++;
              prog.setDone(i, true);
            } catch (ex) {
              const msg = (ex && ex.message) ? ex.message : String(ex || '生成失败');
              failList.push(`${lid}：${msg}`);
              prog.setDone(i, false, msg);
            }
          }
          const wasAborted = prog.isAborted();
          const summaryMsg = wasAborted
            ? `已停止剩余任务，成功生成 ${okCount} 句${failList.length ? `，失败 ${failList.length} 句` : ''}`
            : (failList.length
              ? `成功生成 ${okCount} / ${lineIds.length} 句，失败 ${failList.length} 句`
              : `已全部生成 ${okCount} 句${isHtml ? ' AI HTML 动效' : '默认动效'}`);
          prog.finish({ okCount, failCount: failList.length, aborted: wasAborted, summaryMsg });
          toast(summaryMsg, failList.length > 0 && okCount === 0);
          if (okCount > 0) {
            LAST = '';
            renderProject();
          } else {
            setBtnsBusy(false);
            btn.textContent = old;
          }
        } finally {
          window.__odBatchRunning = false;
        }
        return;
      }

      // 一键自动配素材：保留后端整批去重，同时展示实时耗时进度浮窗
      if (action === 'broll_auto_batch') {
        const prog = createBatchProgressDock({
          title: '⚡ 批量自动配素材',
          lineIds,
          indeterminate: true,
          cancellable: false,
          stepText: () => `正在为 ${lineIds.length} 句并发检索素材库并智能去重匹配…`
        });
        window.__odBatchRunning = true;
        setBtnsBusy(true);
        btn.textContent = `自动匹配中（${lineIds.length} 句）…`;
        try {
          const r = await api(`/api/projects/${encodeURIComponent(ctx.pid)}/timeline-batch`, {
            blocks: list, action, value: val, prompt: promptTxt
          });
          prog.markAll(true);
          prog.finish({ okCount: lineIds.length, failCount: 0, summaryMsg: r.msg || `已完成 ${lineIds.length} 句素材自动匹配` });
          toast(r.msg || '批量自动配素材完成');
          LAST = '';
          renderProject();
        } catch (ex) {
          const msg = (ex && ex.message) ? ex.message : String(ex || '匹配失败');
          prog.markAll(false, msg);
          prog.finish({ okCount: 0, failCount: lineIds.length, summaryMsg: `匹配失败：${msg}` });
          toast(msg, true);
          setBtnsBusy(false);
          btn.textContent = old;
        } finally {
          window.__odBatchRunning = false;
        }
        return;
      }

      btn.disabled = true;
      btn.textContent = '批量处理中…';
      try {
        const r = await api(`/api/projects/${encodeURIComponent(ctx.pid)}/timeline-batch`, {
          blocks: list, action, value: val, prompt: promptTxt
        });
        toast(r.msg || '批量处理完成');
        if (action === 'delete_blocks') state.selBlocks = [];
        LAST = '';
        renderProject();
      } catch (ex) {
        toast(ex.message, true);
        btn.disabled = false;
        btn.textContent = old;
      }
    });
  }

  window.tlApplyMultiSelUI = function () {
    const list = Array.isArray(state.selBlocks) ? state.selBlocks : [];
    const keys = new Set(list.map(blockKey));
    const root = document.getElementById('projectDetail');
    if (root) {
      root.querySelectorAll(SEL_SELECTOR).forEach((el) => {
        const b = blockFromEl(el);
        el.classList.toggle('msel', !!(b && keys.has(blockKey(b))));
      });
    }
    window.OD_SEL_BLOCKS = list;
    if (list.length >= 2) {
      renderBatchInspector();
    } else if (list.length === 1) {
      state.selBlock = list[0];
    }
    if (window.OD_AGENT && window.OD_AGENT.sync) {
      setTimeout(() => window.OD_AGENT.sync(), 20);
    }
  };

  window.tlSetMultiSel = function (arr, rerenderIfSingle) {
    state.selBlocks = uniqueBlocks(arr);
    const studio = $('#projectDetail .script-studio');
    if (studio && state.selBlocks.length) TimelineUI.scriptPanel(studio, 'clip');
    if (state.selBlocks.length === 1) state.selBlock = state.selBlocks[0];
    else if (state.selBlocks.length >= 2) state.selBlock = state.selBlocks[0];
    window.tlApplyMultiSelUI();
    if (rerenderIfSingle && state.selBlocks.length < 2 && typeof renderProject === 'function') {
      LAST = '';
      renderProject();
    }
  };

  window.tlBindMultiSelect = function () {
    const inner = document.querySelector('#projectDetail .tl-inner');
    if (!inner || inner.dataset.msBound) return;
    inner.dataset.msBound = '1';

    // Cmd/Ctrl+Click 切换多选，Shift+Click 同轨区间连选，普通点击清空多选
    inner.addEventListener('click', (e) => {
      const el = e.target.closest && e.target.closest(SEL_SELECTOR);
      if (!el || e.target.closest('button,input,select,a')) return;
      const b = blockFromEl(el);
      if (!b) return;
      if (e.metaKey || e.ctrlKey) {
        e.preventDefault();
        e.stopImmediatePropagation();
        const cur = Array.isArray(state.selBlocks) && state.selBlocks.length
          ? [...state.selBlocks]
          : (state.selBlock ? [state.selBlock] : []);
        const k = blockKey(b);
        const idx = cur.findIndex((x) => blockKey(x) === k);
        if (idx >= 0) cur.splice(idx, 1);
        else cur.push(b);
        window.tlSetMultiSel(cur, cur.length < 2);
        return;
      }
      if (e.shiftKey) {
        e.preventDefault();
        e.stopImmediatePropagation();
        const lane = el.closest('.tl-lane');
        const siblings = lane ? [...lane.querySelectorAll(SEL_SELECTOR)].map(blockFromEl).filter(Boolean) : [];
        const anchor = (state.selBlocks && state.selBlocks.length ? state.selBlocks[state.selBlocks.length - 1] : state.selBlock) || b;
        const i1 = siblings.findIndex((x) => blockKey(x) === blockKey(anchor));
        const i2 = siblings.findIndex((x) => blockKey(x) === blockKey(b));
        if (i1 >= 0 && i2 >= 0) {
          const [a, z] = i1 <= i2 ? [i1, i2] : [i2, i1];
          window.tlSetMultiSel([...(state.selBlocks || []), ...siblings.slice(a, z + 1)]);
        } else {
          window.tlSetMultiSel([...(state.selBlocks || []), b]);
        }
        return;
      }
      if (Array.isArray(state.selBlocks) && state.selBlocks.length) {
        state.selBlocks = [];
        window.OD_SEL_BLOCKS = [];
        inner.querySelectorAll('.msel').forEach((x) => x.classList.remove('msel'));
      }
    }, true);

    TimelineUI.bindMarquee(inner, SEL_SELECTOR, append => {
      const initial = state.selBlocks || [];
      return (hits, commit) => {
        const blocks = hits ? uniqueBlocks([...(append ? initial : []), ...hits.map(blockFromEl).filter(Boolean)]) : initial;
        if (commit) {
          window.__tlSkipClick = Date.now() + 180;
          window.tlSetMultiSel(blocks, blocks.length < 2);
          return;
        }
        const keys = new Set(blocks.map(blockKey));
        $$(SEL_SELECTOR, inner).forEach(el => {
          const b = blockFromEl(el);
          el.classList.toggle('msel', !!b && keys.has(blockKey(b)));
        });
      };
    });
    window.tlApplyMultiSelUI();
  };

  // 全局快捷键：Esc 取消多选
  if (!window.__tlMsKeyBound) {
    window.__tlMsKeyBound = true;
    document.addEventListener('keydown', (e) => {
      if (state.tab !== 'projects' || !state.pid || Footage.showing(state.pid)) return;
      const tag = (e.target && e.target.tagName) || '';
      if (['INPUT', 'TEXTAREA', 'SELECT'].includes(tag) || (e.target && e.target.isContentEditable)) return;
      if (document.querySelector('#modal:not([hidden])')) return;
      if (e.key === 'Escape' && Array.isArray(state.selBlocks) && state.selBlocks.length) {
        e.preventDefault();
        window.tlSetMultiSel([], true);
      }
    });
  }
})();
