// OneDraft 首页（12-10）：一句话开工 + 视频进度 + AI 任务。后端在 workbench/flows.py
// nokey：null 还没读到 | true 一个大模型的 API Key 都没配 | false 配了（首页「开始」靠它决定点了是开工还是提示去配置）
const HOME = { parse: null, sel: '', deep: false, timer: null, ptimer: null, rendered: false, boardAll: false, nokey: null };
const HOME_SAY = {
  morning: ['开工了', '早，先做最难的那条', '今天也写一条好片子'],
  day: ['执行大于选择', '先完成，再完美', '做出来，比想清楚更重要', '一次只做一件事'],
  evening: ['收个尾，明天更轻松', '今天的最后一条，冲'],
  night: ['夜深了', '夜深了，剩下的交给工作台', '写完这条就睡'],
};
function homeHello() {
  const el = $('#homeHello'); if (!el) return;
  const h = new Date().getHours();
  const k = h >= 23 || h < 5 ? 'night' : h < 10 ? 'morning' : h < 18 ? 'day' : 'evening';
  const pool = [...HOME_SAY[k], ...HOME_SAY.day]; let t;
  const who = (window.APP_CFG && APP_CFG.user_name) ? APP_CFG.user_name + '，' : '';   // 设置页「创作者」里填的称呼，没填就不带称呼
  do { t = who + pool[Math.floor(Math.random() * pool.length)]; } while (t === el.textContent && pool.length > 1);
  el.textContent = t;
}

function homeMsg(kind, text) {   // 12-11 首页的提示直接显示在输入框下面，不用底部弹出的小提示
  const el = $('#hmMsg'); if (!el) return;
  el.innerHTML = text ? `<div class="banner ${kind} big hm-msg">${text}</div>` : '';
}

function renderHome() {
  const body = $('#homeBody'); if (!body) return;
  if (!HOME.rendered) {
    HOME.rendered = true;
    body.innerHTML = `<div class="hm-hero">
      <h1 class="hm-hello" id="homeHello" title="点一下换一句"></h1>
      <div class="hm-box">
        <div id="hmConv"></div>
        <textarea id="hmInp" placeholder="例如：
https://www.xiaohongshu.com/explore/…  复刻这条，但换成讲 Claude Code
或：用 AI 做一人公司，第一年最该避开的 5 个坑，60 秒竖版"></textarea>
        <div class="hm-foot">
          <span class="hm-opt">画幅 <select id="hmAspect"><option value="9x16">竖版 9:16</option><option value="16x9">横版 16:9</option></select></span>
          <span class="hm-opt">时长 <select id="hmDur"><option value="60–90">60–90 秒</option><option value="30–60">30–60 秒</option><option value="120–180">2–3 分钟</option></select></span>
          <span class="hm-opt">录制 <select id="hmRec"><option value="talking">口播（+ 录屏）</option><option value="screencast">纯录屏</option><option value="tts">配音 + 素材</option></select></span>
          <button class="hm-toggle" id="hmDeep" title="用 GLM 看封面和开头逐帧，复刻出来的画面和动效更像，多几分钟"><i></i>深度拆解（看画面）</button>
          <button class="btn ghost hm-cbtn" id="hmBack">返回修改</button><span class="hm-sp"></span>
          <button class="btn hm-cbtn" id="hmSend">发送</button>
          <button class="hm-go" id="hmGo" disabled>开始</button>
        </div>
      </div>
      <div id="hmMsg"></div><div id="hmDetect"></div><div class="hm-acts" id="hmActs"></div><div id="hmPlan"></div>
    </div>
    <div id="hmBoard"></div><div id="hmFlows"></div>`;
    homeHello(); $('#homeHello').onclick = homeHello; $('#hmInp').dataset.ph = $('#hmInp').placeholder;
    const t = $('#hmInp');
    t.addEventListener('input', () => {
      t.style.height = 'auto'; t.style.height = Math.min(320, t.scrollHeight) + 'px'; t.style.overflowY = t.scrollHeight > 320 ? 'auto' : 'hidden';
      if (HOME.u) return;   // 对话中：输入框是回复框，不重新识别
      clearTimeout(HOME.timer); HOME.timer = setTimeout(homeParse, 250); if ($('#hmMsg .err, #hmMsg .ok')) homeMsg('');
    });
    t.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); return HOME.u ? homeStart() : homeGo(); }
      if (HOME.u && e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); homeReply(); }
    });
    // 文稿文件直接拖进输入框：txt / md / html / docx 读出内容追加（后端 /api/home/file 解析）
    t.addEventListener('dragover', (e) => { e.preventDefault(); t.classList.add('drag'); });
    t.addEventListener('dragleave', () => t.classList.remove('drag'));
    t.addEventListener('drop', async (e) => {
      e.preventDefault(); t.classList.remove('drag');
      const fs = [...(e.dataTransfer.files || [])]; if (!fs.length) return;
      for (const f of fs) {
        try {
          const r = await fetch(`/api/home/file?name=${encodeURIComponent(f.name)}`, { method: 'POST', body: f });
          const j = await r.json().catch(() => ({}));
          if (!r.ok || j.error) { toast(j.error || `「${f.name}」读不出来`, true); continue; }
          if (t.value && !t.value.endsWith('\n')) t.value += '\n';
          t.value += `\n【文件：${f.name}】\n${j.text}\n`;
        } catch (err) { toast(`「${f.name}」读不出来：${err.message}`, true); }
      }
      t.dispatchEvent(new Event('input')); t.focus();
    });
    $('#hmSend').onclick = homeReply; $('#hmBack').onclick = homeEndChat;
    $('#hmDeep').onclick = () => { HOME.deep = !HOME.deep; $('#hmDeep').classList.toggle('on', HOME.deep); homeDrawActs(); };
    $('#hmGo').onclick = () => (HOME.u ? homeStart() : homeGo());
  }
  homeRefresh(); homeCheckKey();   // 每次回到首页都重读一次 Key 的状态：去设置里填完回来，「开始」就能直接开工
  clearInterval(HOME.ptimer);
  HOME.ptimer = setInterval(() => { if (state.tab === 'home' && !document.hidden) homeRefresh(); }, 3000);
}

async function homeParse() {
  const v = $('#hmInp').value;
  if (!v.trim()) { HOME.parse = null; HOME.sel = ''; return homeDrawActs(); }
  try { const p = await api('/api/home/parse', { text: v }); if (!HOME.parse || HOME.parse.rec !== p.rec) HOME.sel = p.rec; if (!p.actions.some((a) => a.key === HOME.sel)) HOME.sel = p.rec; HOME.parse = p; }
  catch (e) { HOME.parse = null; }
  homeDrawActs();
}

// 做法由 AI 读懂后自己选，不再显示「识别到」和做法卡片；想换做法点对话里的做法标签
function homeDrawActs() {
  const P = HOME.parse, g = $('#hmGo'), ready = !!(P && P.kind);
  $('#hmDetect').innerHTML = ''; $('#hmActs').innerHTML = ''; $('#hmPlan').innerHTML = '';
  // 没配 API Key、还没写内容：按钮不锁死——样子还是灰的，但点得动，点了提示去配置（homeNeedKey）
  const nokey = HOME.nokey === true && !ready && !HOME.u;
  g.disabled = !ready && !nokey;
  g.classList.toggle('nokey', nokey);
  g.title = nokey ? '还没配置大模型的 API Key：点一下告诉你去哪填' : '';
}

// 没配大模型的 API Key：「开始」照样能点，点了弹提示、带去配置的入口。读不到状态（比如后台是旧版本）就按原来的来，不拦
async function homeCheckKey() {
  try { const A = await api('/api/ai/config'); HOME.nokey = !Object.values(A.providers || {}).some((p) => p.has_key); }
  catch (e) { HOME.nokey = null; }
  if ($('#hmGo')) homeDrawActs();
}

function homeNeedKey() {
  const box = modal(`<h2>开始之前，先配一个大模型的 API Key</h2>
    <p style="margin:8px 0 4px;line-height:1.7">写口播稿、导演稿和 AI 拆解要用到大模型。到「常用设置 → AI 模型」里填一个 API Key（DeepSeek 或智谱 GLM 都可以），保存后回到这里就能开始。</p>
    <p style="margin:0;color:var(--soft);font-size:13px">转写、版式和剪辑都在本机跑，不需要 Key。</p>
    <div class="row" style="margin-top:16px;justify-content:flex-end"><button class="btn ghost" onclick="closeModal()">稍后再说</button><button class="btn primary" id="hmKeyGo">去配置</button></div>`, true);
  $('#hmKeyGo', box).onclick = () => { closeModal(); odGoCreator('ai'); };
}

async function homeGo() {
  if (HOME.nokey) return homeNeedKey();   // 没配 Key：不发请求（发了也只会报错），直接提示去配置
  if (!HOME.parse || !HOME.sel || $('#hmGo').disabled) return;
  const b = $('#hmGo'); b.disabled = true; b.textContent = '理解中…';
  homeMsg('run', 'AI 正在读你写的内容……通常几秒到十几秒');
  const text = $('#hmInp').value;
  try {
    const u = await api('/api/home/understand', { text, action: HOME.sel });
    homeMsg(''); HOME.orig = text; HOME.u = u; HOME.sel = u.action || HOME.sel;
    HOME.chat = [{ who: 'me', text }, { who: 'ai', say: u.say, ask: u.ask }];
    const t = $('#hmInp'); t.value = ''; t.style.height = ''; t.placeholder = '还有要补充或纠正的吗？直接说，比如「再短一点，多用录屏」。回车发送';
    $('.hm-hero').classList.add('chatting'); homeConfirm(); t.focus();
  } catch (e) { homeMsg('err', esc(e.message)); }
  b.disabled = false; b.textContent = HOME.u ? '就这样，开始' : '开始';
}

// 12-11 对话式确认，直接发生在首页输入框里：上面是对话和要点标签，输入框变成回复框
function homeEndChat(keepText) {
  const t = $('#hmInp'); $('.hm-hero').classList.remove('chatting'); $('#hmConv').innerHTML = '';
  t.placeholder = t.dataset.ph || t.placeholder; if (keepText !== false) t.value = HOME.orig || '';
  HOME.u = null; HOME.chat = []; $('#hmGo').textContent = '开始';
  t.dispatchEvent(new Event('input')); homeParse(); t.focus();
}
async function homeReply(say) {
  const t = $('#hmInp'), r = (typeof say === 'string' ? say : t.value).trim(); if (!HOME.u || !r || $('#hmSend').disabled) return;
  const s = $('#hmSend'); s.disabled = true; s.textContent = '理解中…'; t.disabled = true;
  HOME.chat.push({ who: 'me', text: r }); HOME.chat.push({ who: 'ai', wait: true }); homeConfirm();
  try {
    const nu = await api('/api/home/understand', { text: HOME.orig, action: HOME.sel, prev: HOME.u, reply: r });
    HOME.chat.pop(); HOME.u = nu; HOME.sel = nu.action || HOME.sel; HOME.chat.push({ who: 'ai', say: nu.say, ask: nu.ask }); if (typeof say !== 'string') { t.value = ''; t.style.height = ''; }
  } catch (e) { HOME.chat.splice(-2, 2); homeMsg('err', esc(e.message)); }
  s.disabled = false; s.textContent = '发送'; t.disabled = false; homeConfirm(); t.focus();
}
async function homeStart() {
  const g = $('#hmGo'); if (!HOME.u || g.disabled) return;
  if (HOME.nokey) return homeNeedKey();   // 对话到一半 Key 被删了：同样提示，不去建任务
  const left = $('#hmInp').value.trim(); if (left) { await homeReply(); if (!HOME.u) return; }   // 输入框里还有没发出的话，先发
  g.disabled = true; g.textContent = '启动中…';
  const own = HOME.sel === 'own', asp = HOME.u.aspect || $('#hmAspect').value, rec = HOME.u.record_mode || $('#hmRec').value;
  const plan = { ...HOME.u, aspect: asp, record_mode: rec }; if (own) plan.outline = []; delete plan.say; delete plan.ask;
  try {
    await api('/api/flows', { text: HOME.orig, action: HOME.sel, aspect: asp, duration: plan.duration ? String(plan.duration) : $('#hmDur').value, record_mode: rec, deep: HOME.deep, plan });
    HOME.orig = ''; homeEndChat(false); g.disabled = false;
    HOME.parse = null; HOME.sel = ''; homeDrawActs();
    await homeRefresh(); const f = $('#hmFlows .hm-flow'); if (f) f.scrollIntoView({ behavior: 'smooth', block: 'center' });
    homeMsg('ok', '已经开始了，进度看下面的「AI 任务」');
  } catch (e) { homeMsg('err', esc(e.message)); g.disabled = false; g.textContent = '就这样，开始'; }
}

const HM_DUR = { '60–90': '60–90 秒', '30–60': '30–60 秒', '120–180': '2–3 分钟' };
function homeConfirm() {
  const u = HOME.u, P = HOME.parse, a = P.actions.find((x) => x.key === HOME.sel) || {};
  const isLink = P.kind === 'link', own = HOME.sel === 'own', writes = (a.steps || []).includes('写导演稿');
  const asp = u.aspect || $('#hmAspect').value, rec = u.record_mode || $('#hmRec').value;
  const durTxt = u.duration ? `${u.duration} 秒` : HM_DUR[$('#hmDur').value] || $('#hmDur').value + ' 秒';
  const chip = (k, lab, val, opt = {}) => `<button class="hm-chip ${opt.def ? 'def' : ''} ${opt.cls || ''}" data-k="${k}" title="点一下修改"><i>${lab}</i>${esc(val)}${opt.def ? '<em>默认</em>' : ''}</button>`;
  const cut = (s, n = 18) => (s.length > n ? s.slice(0, n) + '…' : s);
  const chips = !writes ? '' : [
    own ? '' : chip('topic', '选题', u.topic || (isLink ? '沿用对标的选题' : '还没定'), { def: !u.topic && isLink, cls: !u.topic && !isLink ? 'miss' : '' }),
    chip('aspect', '画幅', asp === '16x9' ? '横版 16:9' : '竖版 9:16', { def: !u.aspect }),
    chip('duration', '时长', durTxt, { def: !u.duration }),
    chip('record_mode', '录制', rec === 'screencast' ? '纯录屏' : rec === 'tts' ? '配音 + 素材' : '口播 + 录屏', { def: !u.record_mode }),
    !isLink && !own && (u.outline || []).length ? chip('outline', '大纲', `${u.outline.length} 点`) : '',
    u.content_req ? chip('content_req', '内容', cut(u.content_req)) : '',
    u.visual_req ? chip('visual_req', '画面', cut(u.visual_req)) : '',
    isLink && u.ref_use ? chip('ref_use', '借鉴', cut(u.ref_use)) : '',
  ].join('');
  const adds = !writes ? '' : [
    !u.content_req && ['content_req', '内容要求'], !u.visual_req && ['visual_req', '画面要求'],
    isLink && !u.ref_use && ['ref_use', '借鉴什么'], !isLink && !own && !(u.outline || []).length && ['outline', '大纲'],
  ].filter(Boolean).map(([k, l]) => `<button class="hm-add" data-k="${k}">＋ ${l}</button>`).join('');
  const msgs = (HOME.chat || []).map((m) => m.who === 'me'
    ? `<div class="hm-bub me">${esc(m.text)}</div>`
    : m.wait ? `<div class="hm-bub ai wait"><span></span><span></span><span></span></div>`
    : `<div class="hm-bub ai">${esc(m.say || '')}${m.ask ? `<div class="hm-ask">${esc(m.ask)}</div>` : ''}</div>`).join('');
  $('#hmConv').innerHTML = `<div class="hm-chat">
    <div class="hm-und-h"><span class="hm-und-tag">${u.by === 'ai' ? 'AI 理解' : '按原话'}</span><button class="hm-mode" id="uMode" title="换一种做法">${esc(a.name || '')}<i>换做法</i></button><span class="k">${(a.steps || []).map(esc).join(' → ')}</span></div>
    <div class="hm-msgs">${msgs}</div>
    <div class="hm-modes" id="uModes" hidden>${P.actions.map((x) => `<button class="hm-modeopt ${x.key === HOME.sel ? 'on' : ''}" data-k="${x.key}"><b>${esc(x.name)}</b><span>${esc(x.desc)}</span></button>`).join('')}</div>
    ${chips ? `<div class="hm-chips">${chips}</div>` : ''}
    ${adds ? `<div class="hm-adds">${adds}</div>` : ''}
    <div class="hm-edit" id="uEdit" hidden></div>
  </div>`;
  const ms = $('#hmConv .hm-msgs'); ms.scrollTop = ms.scrollHeight;
  $$('#hmConv .hm-chip, #hmConv .hm-add').forEach((c) => c.onclick = () => homeChipEdit(c.dataset.k));
  $('#uMode').onclick = () => { const m = $('#uModes'); m.hidden = !m.hidden; };
  $$('#hmConv .hm-modeopt').forEach((o) => o.onclick = () => {
    if (o.dataset.k === HOME.sel) { $('#uModes').hidden = true; return; }
    const x = P.actions.find((y) => y.key === o.dataset.k); HOME.sel = x.key; homeReply(`换成「${x.name}」的做法`);
  });
  $('#hmGo').textContent = '就这样，开始';
}

// 点标签：画幅 / 录制直接切换；其余在标签下方展开一个小编辑框
function homeChipEdit(k) {
  const u = HOME.u;
  if (k === 'aspect') { u.aspect = (u.aspect || $('#hmAspect').value) === '16x9' ? '9x16' : '16x9'; return homeConfirm(); }
  if (k === 'record_mode') { const R = ['talking', 'screencast', 'tts'], cur = u.record_mode || $('#hmRec').value; u.record_mode = R[(R.indexOf(cur) + 1) % R.length]; return homeConfirm(); }
  const LAB = { topic: '选题', duration: '时长（秒）', outline: '大纲（一行一点）', content_req: '内容要求 · 交给写口播稿', visual_req: '画面要求 · 交给写导演稿', ref_use: '从对标借鉴什么' };
  const val = k === 'outline' ? (u.outline || []).join('\n') : u[k] == null ? '' : String(u[k]);
  const multi = ['outline', 'content_req', 'visual_req'].includes(k);
  const ed = $('#uEdit'); ed.hidden = false;
  ed.innerHTML = `<label class="f"><span>${LAB[k]}</span>${multi ? `<textarea id="uEv" rows="${Math.max(2, val.split('\n').length)}">${esc(val)}</textarea>` : `<input type="${k === 'duration' ? 'number' : 'text'}" id="uEv" value="${esc(val)}">`}</label>
    <div class="hm-edit-b"><button class="btn sm ghost" id="uEx">取消</button><button class="btn sm" id="uEok">好</button></div>`;
  const inp = $('#uEv'); inp.focus();
  $('#uEx').onclick = () => { ed.hidden = true; };
  $('#uEok').onclick = () => {
    const v = inp.value.trim();
    if (k === 'outline') u.outline = v.split('\n').map((x) => x.trim()).filter(Boolean);
    else if (k === 'duration') u.duration = +v || null;
    else u[k] = v;
    homeConfirm();
  };
  if (!multi) inp.onkeydown = (e) => { if (e.key === 'Enter' && !e.isComposing) $('#uEok').click(); };
}

async function homeRefresh() {
  try {
    const [bd, fl] = await Promise.all([api('/api/home/board?limit=' + (HOME.boardAll ? 100 : 12)), api('/api/flows')]);
    homeDrawBoard(bd); homeDrawFlows(fl.flows);
  } catch (e) { const el = $('#hmBoard'); if (el) el.innerHTML = `<div class="banner err big">首页数据读不出来：${esc(e.message)}（工作台后台可能是旧版本，重启一次「启动 OneDraft」）</div>`; }
}

const HM_DOT = (s, title) => `<i class="hm-dot ${s}" ${title ? `title="${esc(title)}"` : ''}></i>`;
function homeDrawBoard(bd) {
  const el = $('#hmBoard'); if (!el) return;
  if (!bd.rows.length) { el.innerHTML = `<h2 class="hm-h">视频进度 <span class="n">0</span></h2><div class="hm-empty">还没有进行中的视频。在上面写一句选题或贴一条对标链接开始。</div>`; return; }
  const cut = (r) => {
    if (!r.cut) return '<i class="hm-bar"></i>';
    const c = r.cut, segs = Array.from({ length: c.total }, (_, i) => `<span class="${i < c.done ? 'd' : i === c.done && c.phase === 'running' ? 'r' : i === c.done && c.phase === 'error' ? 'e' : ''}"></span>`).join('');
    return `<div class="hm-cut"><div class="hm-cutbar">${segs}</div><small>${c.phase === 'running' || c.phase === 'queued' ? `剪辑 ${c.done}/${c.total} · ${esc(c.cur || '排队中')}` : c.phase === 'error' ? `出错：${esc(c.err)}` : c.done ? `剪辑 ${c.done}/${c.total}` : '还没开始'}</small></div>`;
  };
  el.innerHTML = `<h2 class="hm-h">视频进度 <span class="n">${bd.total}</span></h2>
    <div class="hm-board">
      <div class="hm-bhead"><span>视频</span><span>口播稿</span><span>导演稿</span><span>素材</span><span>剪辑</span><span>封面</span><span>发布</span><span></span></div>
      ${bd.rows.map((r) => `<div class="hm-brow ${r.tone === 'hot' ? 'hot' : r.tone === 'err' ? 'err' : ''}" data-cid="${esc(r.cid)}" data-pid="${esc(r.pid)}">
        <div class="hm-bt"><b>${esc(r.title)}</b><small>${esc(r.sub || '')}</small></div>
        ${HM_DOT(r.voice)}${HM_DOT(r.director)}${HM_DOT(r.material === 'wait' ? 'w' : r.material, r.need.length ? '缺：' + r.need.join('、') : '')}
        ${cut(r)}
        ${r.cover ? `<a class="hm-cov" href="${esc(r.cover)}" target="_blank" title="点开看大图" style="background-image:url('${esc(r.cover)}')" onclick="event.stopPropagation()"></a>` : HM_DOT(r.cover_st)}
        ${HM_DOT(r.publish === 'wait' ? 'w' : r.publish)}
        <span class="hm-bs ${r.tone}">${esc(r.label)}</span>
      </div>`).join('')}
    </div>${bd.total > bd.rows.length || HOME.boardAll ? `<button class="btn sm ghost hm-more" id="hmMore">${HOME.boardAll ? '收起' : `显示全部 ${bd.total} 条`}</button>` : ''}`;
  $$('.hm-brow', el).forEach((r) => r.onclick = async () => {
    if (r.dataset.pid) { showTab('projects'); await openProject(r.dataset.pid); }
    else { showTab('drafts'); openWriter(r.dataset.cid); }
  });
  const m = $('#hmMore'); if (m) m.onclick = () => { HOME.boardAll = !HOME.boardAll; homeRefresh(); };
}

function homeDrawFlows(fs) {
  const el = $('#hmFlows'); if (!el) return;
  const DAY = 864e5, nowt = Date.now();
  const show = fs.filter((f) => ['running', 'error', 'interrupted'].includes(f.status) || nowt - new Date(f.updated.replace(' ', 'T')).getTime() < DAY);
  if (!show.length) { el.innerHTML = ''; return; }
  const LAB = { done: '完成', skip: '跳过', run: '进行中', err: '出错', todo: '' };
  el.innerHTML = `<h2 class="hm-h">AI 任务 <span class="n">${show.length}</span></h2>` + show.map((f) => {
    const n = f.steps.length, k = f.steps.findIndex((s) => ['run', 'err', 'todo'].includes(s.status));
    const pct = k < 0 ? 100 : n > 1 ? k / (n - 1) * 100 : 0;
    const err = f.steps.find((s) => s.status === 'err'), cur = f.steps.find((s) => s.status === 'run');
    const when = f.created.slice(5, 16);
    return `<div class="hm-flow ${f.status === 'error' ? 'err' : ''}" data-fid="${esc(f.id)}">
      <div class="hm-fhead"><span class="kind">${esc(f.name)}</span><span class="t">${esc(f.title)}</span><span class="time">${esc(when)}</span>${f.plan && f.plan.summary ? `<span class="hm-fsum">${esc(f.plan.summary)}</span>` : ''}
        ${['done', 'stopped', 'error', 'interrupted'].includes(f.status) ? `<button class="btn sm ghost" data-fa="hide" title="从首页收起，不删任何东西">收起</button>` : `<button class="btn sm ghost" data-fa="cancel">停下</button>`}</div>
      <div class="hm-tl" style="--p:${pct}%;--n:${n}"><div class="hm-tlbar"><span></span></div><ol>${f.steps.map((s) => `<li class="${s.status}" title="${esc(s.msg || '')}"><i></i><b>${esc(s.name)}</b><small>${LAB[s.status] || ''}</small></li>`).join('')}</ol></div>
      ${cur && (f.live || f.progress) ? `<div class="hm-live">${f.live ? esc(homeLive(f.live)) : esc(f.progress)}</div>` : ''}
      ${(f.warn || []).map((w) => `<div class="hm-fb warn">${esc(w)}</div>`).join('')}
      ${err ? `<div class="hm-fb err"><span>${esc(err.name)}出错：${esc(err.msg)}</span><span class="sp"></span><button class="btn primary" data-fa="retry">重试这一步</button>${['draft', 'project'].includes(err.key) ? '' : '<button class="btn" data-fa="skip">跳过这一步继续</button>'}${f.cid ? '<button class="btn" data-open="draft">打开草稿手动改</button>' : ''}</div>` : ''}
      ${f.status === 'interrupted' ? `<div class="hm-fb warn"><span>工作台重启过，这条停在「${esc((f.steps.find((s) => s.status === 'todo') || {}).name || '')}」</span><span class="sp"></span><button class="btn primary" data-fa="continue">接着跑</button></div>` : ''}
      ${f.status === 'stopped' ? `<div class="hm-fb warn"><span>已停下</span><span class="sp"></span><button class="btn" data-fa="continue">接着跑</button></div>` : ''}
      ${f.status === 'done' && f.pid ? `<div class="hm-fb ok"><span>项目已建好，导演稿和发布文案都在里面</span><span class="sp"></span><button class="btn primary" data-open="project">去上传素材 → 一键剪辑</button></div>` : f.status === 'done' ? `<div class="hm-fb ok"><span>已完成</span><span class="sp"></span>${f.bid ? '<button class="btn" data-open="bd">打开对标库</button>' : ''}</div>` : ''}
      ${f.status !== 'done' && (f.bid || f.cid) ? `<div class="hm-links">${f.bid ? '<button class="btn sm" data-open="bd">打开对标</button>' : ''}${f.cid ? '<button class="btn sm" data-open="draft">打开草稿</button>' : ''}</div>` : ''}
    </div>`;
  }).join('');
  $$('.hm-flow', el).forEach((card) => {
    const f = show.find((x) => x.id === card.dataset.fid);
    $$('[data-fa]', card).forEach((b) => b.onclick = async () => {
      b.disabled = true;
      try { const r = await api(`/api/flows/${encodeURIComponent(f.id)}/${b.dataset.fa}`, {}); if (r && r.msg) toast(r.msg); } catch (e) { toast(e.message, true); }
      homeRefresh();
    });
    $$('[data-open]', card).forEach((b) => b.onclick = async () => {
      const k = b.dataset.open;
      if (k === 'project' && f.pid) { showTab('projects'); try { PLIST = await api('/api/projects'); await loadProjects(); } catch (e) {} openProject(f.pid); }
      else if (k === 'draft' && f.cid) { showTab('drafts'); openWriter(f.cid); }
      else if (k === 'bd') showTab('breakdowns');
    });
  });
}
function homeLive(t) {   // 写稿时模型吐的是 JSON：尽量只显示口播句子
  const lines = [...t.matchAll(/"text"\s*:\s*"((?:[^"\\]|\\.)*)/g)].map((m) => m[1].replace(/\\n/g, ' ').replace(/\\"/g, '"'));
  return (lines.length ? lines.slice(-4).map((x, i, a) => `L${lines.length - a.length + i + 1} ${x}`).join('\n') : t.slice(-300));
}

// 页面一打开就是首页：不用等项目、素材库加载完再画
if ($('#tab-home') && $('#tab-home').classList.contains('on')) { renderHome(); }
