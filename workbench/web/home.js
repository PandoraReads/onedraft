// OneDraft 首页：创作发射台 + 总控 Agent 合一。后端在 workbench/flows.py 与 workbench/project_agent.py
// ---------------- 通用自定义快捷指令存储与弹窗（首页 + 全站浮窗共用） ----------------
window.OD_CUSTOM_QUICK = (function () {
  const KEY = 'od-custom-quick-cmds';
  function readAll() {
    try {
      const v = JSON.parse(localStorage.getItem(KEY) || '{}');
      return (v && typeof v === 'object') ? v : {};
    } catch (e) { return {}; }
  }
  function writeAll(obj) {
    try { localStorage.setItem(KEY, JSON.stringify(obj)); } catch (e) {}
  }
  function list(scope) {
    const all = readAll();
    return Array.isArray(all[scope]) ? all[scope] : [];
  }
  function add(scope, item) {
    const all = readAll();
    const arr = Array.isArray(all[scope]) ? all[scope] : [];
    arr.push({
      id: 'cq_' + Date.now() + '_' + Math.random().toString(36).slice(2, 6),
      label: String(item.label || '').trim(),
      prompt: String(item.prompt || '').trim(),
      mode: item.mode === 'send' ? 'send' : 'fill',
    });
    all[scope] = arr;
    writeAll(all);
    return arr;
  }
  function remove(scope, id) {
    const all = readAll();
    const arr = Array.isArray(all[scope]) ? all[scope] : [];
    all[scope] = arr.filter((x) => x.id !== id);
    writeAll(all);
    return all[scope];
  }
  function openAddModal(scope, scopeName, onSaved) {
    let mask = document.getElementById('odQuickModal');
    if (mask) mask.remove();
    mask = document.createElement('div');
    mask.id = 'odQuickModal';
    mask.className = 'od-qm-mask';
    mask.innerHTML = `
      <div class="od-qm-box" role="dialog" aria-modal="true">
        <div class="od-qm-h">
          <span>添加快捷指令 · ${esc(scopeName || scope)}</span>
          <button type="button" class="od-qm-x" data-qm-close>×</button>
        </div>
        <div class="od-qm-body">
          <label class="od-qm-field">
            <span>按钮名称</span>
            <input type="text" id="odQmLabel" maxlength="24" placeholder="例如：改成小红书口吻">
          </label>
          <label class="od-qm-field">
            <span>指令内容</span>
            <textarea id="odQmPrompt" rows="3" placeholder="点击快捷指令后要填入输入框或直接发给 Agent 的内容…"></textarea>
          </label>
          <div class="od-qm-mode">
            <span>点击行为</span>
            <label><input type="radio" name="odQmMode" value="fill" checked> 填入输入框（可补充再发）</label>
            <label><input type="radio" name="odQmMode" value="send"> 直接发送</label>
          </div>
        </div>
        <div class="od-qm-foot">
          <button type="button" class="btn sm ghost" data-qm-close>取消</button>
          <button type="button" class="btn sm primary" id="odQmSave">保存快捷指令</button>
        </div>
      </div>`;
    document.body.appendChild(mask);
    const lblEl = mask.querySelector('#odQmLabel');
    const prmEl = mask.querySelector('#odQmPrompt');
    const close = () => mask.remove();
    const save = () => {
      const label = (lblEl.value || '').trim();
      const prompt = (prmEl.value || '').trim();
      if (!label) { toast('请先输入快捷指令名称', true); lblEl.focus(); return; }
      if (!prompt) { toast('请先输入指令内容', true); prmEl.focus(); return; }
      const modeEl = mask.querySelector('input[name="odQmMode"]:checked');
      const mode = modeEl ? modeEl.value : 'fill';
      add(scope, { label, prompt, mode });
      close();
      if (typeof onSaved === 'function') onSaved();
    };
    mask.addEventListener('click', (e) => {
      if (e.target === mask || e.target.closest('[data-qm-close]')) close();
      else if (e.target.closest('#odQmSave')) save();
    });
    mask.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { e.stopPropagation(); close(); }
      else if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); save(); }
    });
    lblEl.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); prmEl.focus(); }
    });
    setTimeout(() => lblEl.focus(), 20);
  }
  return { list, add, remove, openAddModal };
})();

const HOME = {
  parse: null, sel: '', timer: null, ptimer: null, rendered: false, boardAll: false,
  provider: '', providers: [], agentMsgs: [], agentBusy: false, agentApplyingId: '', agentLoaded: false,
  nokey: null,   // null 还没读到 | true 一个可用的模型都没配（本地 Agent CLI 也没检测到）| false 有
};

const HOME_SAY = {
  morning: ['开工了', '早，先做最难的那条', '今天也写一条好片子'],
  day: ['执行大于选择', '先完成，再完美', '做出来，比想清楚更重要', '一次只做一件事'],
  evening: ['收个尾，明天更轻松', '今天的最后一条，冲'],
  night: ['夜深了', '夜深了，剩下的交给工作台', '写完这条就睡'],
};

const HOME_OP_TAG = {
  create_project: ['新建项目', ''],
  create_draft: ['新建草稿', ''],
  home_start_flow: ['启动流水线', 'img'],
};

const HOME_QUICK = [
  { label: '➕ 新建选题草稿', fill: '帮我新建一条竖版选题草稿，选题叫：' },
  { label: '🎬 新建剪辑项目', fill: '帮我新建一个竖版项目，标题叫：' },
  { label: '✨ 启动 AI 写稿流水线', fill: '帮我启动一条 AI 写稿流水线，选题是：' },
  { label: '🔗 复刻对标链接', fill: 'https://  复刻这条，但换成讲：' },
];

function homeHello() {
  const el = $('#homeHello'); if (!el) return;
  const h = new Date().getHours();
  const k = h >= 23 || h < 5 ? 'night' : h < 10 ? 'morning' : h < 18 ? 'day' : 'evening';
  const pool = [...HOME_SAY[k], ...HOME_SAY.day]; let t;
  const who = (window.APP_CFG && window.APP_CFG.user_name) ? window.APP_CFG.user_name + '，' : '';   // 设置页「创作者」里填的称呼，没填就不带称呼
  do { t = who + pool[Math.floor(Math.random() * pool.length)]; } while (t === el.textContent && pool.length > 1);
  el.textContent = t;
}

function homeMsg(kind, text) {   // 12-11 首页的提示直接显示在输入框下面，不用底部弹出的小提示
  const el = $('#hmMsg'); if (!el) return;
  el.innerHTML = text ? `<div class="banner ${kind} big hm-msg">${text}</div>` : '';
}

function homeIsFlowInput(text) {
  const v = (text || '').trim();
  if (!v) return false;
  if (/https?:\/\//i.test(v)) return true;
  if (v.includes('【文件：')) return true;
  if (HOME.parse && (HOME.parse.kind === 'link' || HOME.parse.kind === 'script')) return true;
  if (v.length > 180) return true;
  return false;
}

function homeUpdateButtons() {
  const go = $('#hmGo'), inp = $('#hmInp');
  if (!go || !inp) return;
  const v = inp.value.trim();
  if (HOME.u) {
    go.disabled = !!HOME.replying;
    go.textContent = '就这样，开始';
    return;
  }
  const isFlow = homeIsFlowInput(v);
  const nokey = HOME.nokey === true && !v;   // 没配模型、还没写内容：样子还是灰的，但点得动（点了提示去配置）
  go.disabled = (!v || HOME.agentBusy) && !nokey;
  go.classList.toggle('nokey', nokey);
  go.title = nokey ? '还没配置大模型：点一下告诉你去哪填' : '';
  go.textContent = HOME.agentBusy ? '思考中…' : (isFlow ? '开始写稿' : '发送');
}

function renderHome() {
  const body = $('#homeBody'); if (!body) return;
  if (!HOME.rendered) {
    HOME.rendered = true;
    body.innerHTML = `<div class="hm-hero">
      <h1 class="hm-hello" id="homeHello" title="点一下换一句"></h1>
      <div class="hm-box">
        <div id="hmConv"></div>
        <textarea id="hmInp" placeholder="贴对标链接、拖入文稿，或直接输入想法与指令…"></textarea>
        <div class="hm-foot">
          <span class="hm-opt hm-choice"><select id="hmAspect" aria-label="画幅"><option value="9x16">竖版 9:16</option><option value="16x9">横版 16:9</option></select></span>
          <span class="hm-opt hm-choice">时长 <select id="hmDur" aria-label="时长"><option value="auto" selected>不限</option><option value="60–90">60–90 秒</option><option value="30–60">30–60 秒</option><option value="120–180">2–3 分钟</option><option value="custom">自定义</option></select><span id="hmDurCustomWrap" class="hm-dur-custom" hidden><input id="hmDurCustom" type="number" min="10" max="1800" step="10" value="90" placeholder="秒"> 秒</span></span>
          <span class="hm-opt hm-choice">类型 <select id="hmType" aria-label="类型">${DirectorUI.types('auto')}</select></span>
          <span class="hm-opt hm-choice"><select id="hmRec" aria-label="录制"><option value="talking">口播（+ 录屏）</option><option value="screencast">纯录屏</option><option value="tts">配音 + 素材</option></select></span>
          <button class="btn ghost hm-cbtn" id="hmBack">返回修改</button>
          <div class="hm-foot-r">
            <span class="hm-choice hm-model"><select class="hm-model-sel" id="hmModelSel" aria-label="首页模型" title="切换首页 Agent 使用的模型"></select></span>
            <button class="hm-go" id="hmGo" disabled>发送</button>
          </div>
        </div>
      </div>
      <div class="hm-quick" id="hmQuick"></div>
      <div id="hmMsg"></div><div id="hmDetect"></div><div class="hm-acts" id="hmActs"></div><div id="hmPlan"></div>
    </div>
    <div id="hmBoard"></div><div id="hmFlows"></div>`;
    homeHello(); $('#homeHello').onclick = homeHello; $('#hmInp').dataset.ph = $('#hmInp').placeholder;
    const t = $('#hmInp');
    t.addEventListener('input', () => {
      t.style.height = 'auto'; t.style.height = Math.min(320, t.scrollHeight) + 'px'; t.style.overflowY = t.scrollHeight > 320 ? 'auto' : 'hidden';
      if (HOME.u) return;
      homeUpdateButtons();
      clearTimeout(HOME.timer); HOME.timer = setTimeout(homeParse, 250);
      if ($('#hmMsg .err, #hmMsg .ok')) homeMsg('');
    });
    t.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); return HOME.u ? homeStart() : homeSubmit(false); }
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        if (HOME.u) return homeReply();
        return homeSubmit(false);
      }
    });
    // 文稿文件直接拖进输入框：txt / md / html / docx 读出内容追加（后端 /api/home/file 解析）
    const box = $('.hm-box');
    t.addEventListener('dragover', (e) => { e.preventDefault(); if (box) box.classList.add('drag'); });
    t.addEventListener('dragleave', () => { if (box) box.classList.remove('drag'); });
    t.addEventListener('drop', async (e) => {
      e.preventDefault(); if (box) box.classList.remove('drag');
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
    $('#hmDur').onchange = () => {
      const custom = $('#hmDur').value === 'custom';
      $('#hmDurCustomWrap').hidden = !custom;
      if (custom) { const inp = $('#hmDurCustom'); inp.focus(); inp.select(); }
    };
    $('#hmBack').onclick = homeEndChat;
    $('#hmGo').onclick = () => (HOME.u ? homeStart() : homeSubmit(false));
    $('#hmModelSel').onchange = (e) => {
      HOME.provider = e.target.value;
      e.target.classList.toggle('unset', !HOME.provider && HOME.defaultModel==='未配置');
    };
    const renderHomeQuick = () => {
      const boxQ = $('#hmQuick'); if (!boxQ) return;
      const customs = window.OD_CUSTOM_QUICK ? window.OD_CUSTOM_QUICK.list('home') : [];
      boxQ.innerHTML =
        `<button type="button" class="hm-qchip hm-qadd" id="hmAddQuick" title="添加首页自定义快捷指令">+ 快捷指令</button>` +
        `<button type="button" class="hm-qchip" id="hmFootage" title="直接剪视频、图片或录屏，也可稍后配音">从素材开始</button>` +
        `<button type="button" class="hm-qchip" id="hmMake">制作视频</button>` +
        HOME_QUICK.map((q, i) => `<button type="button" class="hm-qchip" data-hq="${i}">${esc(q.label)}</button>`).join('') +
        customs.map((c) => `<span class="hm-qchip custom" data-hcq="${esc(c.id)}" title="${esc(c.prompt)}"><span class="hm-qtxt">${esc(c.label)}</span><button type="button" class="hm-qdel" data-hcq-del="${esc(c.id)}" title="删除这条快捷指令">×</button></span>`).join('');
    };
    renderHomeQuick();
    $('#hmQuick').addEventListener('click', (e) => {
      if (e.target.closest('#hmMake')) return Studio.prepare($('#hmInp').value,'home','');
      if (e.target.closest('#hmFootage')) return openNewProjectDialog('footage');
      if (e.target.closest('#hmAddQuick')) {
        window.OD_CUSTOM_QUICK.openAddModal('home', '首页', renderHomeQuick);
        return;
      }
      const del = e.target.closest('[data-hcq-del]');
      if (del) {
        e.stopPropagation();
        window.OD_CUSTOM_QUICK.remove('home', del.dataset.hcqDel);
        renderHomeQuick();
        return;
      }
      const cq = e.target.closest('[data-hcq]');
      if (cq) {
        const item = window.OD_CUSTOM_QUICK.list('home').find((x) => x.id === cq.dataset.hcq);
        if (!item) return;
        if (HOME.u) homeEndChat(false);
        if (item.mode === 'send') {
          homeAgentSend(item.prompt);
        } else {
          t.value = item.prompt;
          t.dispatchEvent(new Event('input'));
          t.focus();
          t.setSelectionRange(t.value.length, t.value.length);
        }
        return;
      }
      const btn = e.target.closest('[data-hq]');
      if (btn) {
        const q = HOME_QUICK[Number(btn.dataset.hq)];
        if (!q) return;
        if (HOME.u) homeEndChat(false);
        if (q.send) {
          homeAgentSend(q.send);
        } else if (q.fill) {
          t.value = q.fill;
          t.dispatchEvent(new Event('input'));
          t.focus();
          t.setSelectionRange(t.value.length, t.value.length);
        }
      }
    });
    $('#hmConv').addEventListener('click', (e) => {
      if (e.target.closest('[data-hm-clear]')) { homeAgentClear(); return; }
      const ap = e.target.closest('[data-hm-apply]');
      if (ap) { homeAgentApply(ap.dataset.hmApply); return; }
      const un = e.target.closest('[data-hm-undo]');
      if (un) { homeAgentUndo(un.dataset.hmUndo); return; }
      const op = e.target.closest('[data-hm-open-id]');
      if (op) {
        const kind = op.dataset.hmOpenKind, oid = op.dataset.hmOpenId;
        if (kind === 'project' && oid) {
          (async () => {
            showTab('projects');
            try { PLIST = await api('/api/projects'); await loadProjects(); } catch (err) {}
            openProject(oid);
          })();
        } else if (kind === 'draft' && oid) {
          showTab('drafts');
          openWriter(oid);
        }
      }
    });
  }
  homeLoadProviders();
  if (!HOME.agentLoaded) homeAgentLoadHistory();
  homeRefresh();
  clearInterval(HOME.ptimer);
  HOME.ptimer = setInterval(() => { if (state.tab === 'home' && !document.hidden) homeRefresh(); }, 3000);
}

// ---------------- 首页 Agent 模型与对话 ----------------
function homeProviderReady(p) {
  return !!(p && (p.kind === 'cli' ? p.cli_found : p.has_key));
}

async function homeLoadProviders() {
  try {
    const r = await api('/api/ai/config');
    const map = (r && r.providers) || {};
    HOME.providers = Object.keys(map).map((k) => ({ id: k, ...map[k] }));
    HOME.defaultModel = map[r.tasks?.project_agent]?.name || r.tasks?.project_agent || '未配置';
    HOME.provider = '';
    homeRenderModels();
  } catch (e) {
    homeRenderModels();
  }
  HOME.nokey = !HOME.providers.some(homeProviderReady);
  homeUpdateButtons();
}

function homeRenderModels() {
  const sel = $('#hmModelSel'); if (!sel) return;
  if (!HOME.providers.length) {
    sel.innerHTML = '<option value="" selected>未设置模型</option>';
    sel.classList.add('unset');
    return;
  }
  const groups = [
    ['cli', '🖥️ 本地 Agent 订阅', (p) => p.kind === 'cli'],
    ['coding_plan', '🎟️ Coding / Token 套餐', (p) => p.kind !== 'cli' && p.group === 'coding_plan'],
    ['api', '🔌 API 模型', (p) => p.kind !== 'cli' && p.group !== 'coding_plan'],
  ];
  const mkOpt = (p) => {
    const flag = p.kind === 'cli'
      ? (p.cli_found ? '' : '（未检测到命令）')
      : (p.has_key ? '' : '（未配 Key）');
    const label = `仅本次 · ${p.name || p.id}${p.model ? ' · ' + p.model : ''}${flag}`;
    return `<option value="${esc(p.id)}" ${p.id === HOME.provider ? 'selected' : ''}>${esc(label)}</option>`;
  };
  const unsetOpt = `<option value="">跟随助手 · ${esc(HOME.defaultModel)}</option>`;
  sel.innerHTML = unsetOpt + groups.map(([, title, fn]) => {
    const arr = HOME.providers.filter(fn);
    return arr.length ? `<optgroup label="${esc(title)}">${arr.map(mkOpt).join('')}</optgroup>` : '';
  }).join('');
  sel.classList.toggle('unset', !HOME.provider && HOME.defaultModel==='未配置');
}

async function homeAgentLoadHistory() {
  try {
    const r = await api('/api/agent/history?scope=home&id=');
    HOME.agentMsgs = (r && r.messages) || [];
    HOME.agentLoaded = true;
    if (!HOME.u) homeRenderAgentConv();
  } catch (e) { HOME.agentLoaded = true; }
}

function homeRenderAgentConv() {
  const conv = $('#hmConv');
  if (!conv || HOME.u) return;
  const studio = conv.querySelector('#odStudio');
  if (!studio && !HOME.agentMsgs?.length && !HOME.agentBusy) {
    conv.innerHTML = '';
    return;
  }
  let html = (HOME.agentMsgs || []).map((m) => {
    if (m.role === 'user') {
      return `<div class="hm-ag-msg user">${esc(m.text)}</div>`;
    }
    const ops = Array.isArray(m.ops) ? m.ops : [];
    let diffHtml = '';
    if (ops.length) {
      const isApplying = HOME.agentApplyingId === m.id;
      const rows = ops.map((o) => {
        const tag = HOME_OP_TAG[o.op] || [o.op || '操作', ''];
        return `<div class="hm-ag-diff-row"><span class="hm-ag-tag ${tag[1]}">${esc(tag[0])}</span><span>${esc(o.summary || o.op)}</span></div>`;
      }).join('');
      const status = m.applied ? '✓ 已生效' : m.undone ? '↩ 已撤销' : '待确认';
      const linkBtns = (Array.isArray(m.links) ? m.links : []).map((lk) =>
        `<button class="hm-ag-btn" data-hm-open-kind="${esc(lk.kind || '')}" data-hm-open-id="${esc(lk.id || '')}">↗ ${esc(lk.label || '打开')}</button>`
      ).join('');
      const undoBtn = m.undo_id
        ? `<button class="hm-ag-btn" data-hm-undo="${esc(m.id)}" ${isApplying ? 'disabled' : ''}>↩ 撤销</button>`
        : '';
      const foot = m.applied
        ? `${linkBtns}${undoBtn}<span class="hm-ag-btn done">✓ 已执行</span>`
        : `<button class="hm-ag-btn apply" data-hm-apply="${esc(m.id)}" ${isApplying ? 'disabled' : ''}>${isApplying ? '执行中…' : '✓ 确认执行'}</button>`;
      const resNote = (m.results && m.results.length) || (m.errors && m.errors.length)
        ? `<div class="hm-ag-res">${esc((m.results || []).join('；'))}${m.errors && m.errors.length ? ' <span style="color:var(--err)">⚠ ' + esc(m.errors.join('；')) + '</span>' : ''}</div>`
        : '';
      diffHtml = `<div class="hm-ag-diff">
        <div class="hm-ag-diff-h"><span>拟执行操作 (${ops.length} 项)</span><span>${status}</span></div>
        <div class="hm-ag-diff-list">${rows}</div>
        ${resNote}
        <div class="hm-ag-diff-f">${foot}</div>
      </div>`;
    }
    return `<div class="hm-ag-msg agent"><div>${esc(m.text).replace(/\n/g, '<br>')}</div>${diffHtml}</div>`;
  }).join('');
  if (HOME.agentBusy) {
    html += `<div class="hm-ag-msg thinking">✦ 正在思考…</div>`;
  }
  const clrBar = (HOME.agentMsgs && HOME.agentMsgs.length)
    ? `<div class="hm-ag-bar"><button class="hm-ag-clr" data-hm-clear title="清空首页对话记录">清空对话</button></div>`
    : '';
  conv.innerHTML = `<div class="hm-ag-conv" id="hmAgConvScroll">${clrBar}${html}</div>`;
  const sc = $('#hmAgConvScroll');
  if (studio) sc.append(studio);
  sc.scrollTop = sc.scrollHeight;
}

async function homeAgentSend(rawText) {
  const text = (rawText || '').trim();
  if (!text || HOME.agentBusy) return;
  if (Studio.wants(text)) return Studio.prepare(text,'home','');
  HOME.agentBusy = true;
  const tempId = 'tmp_' + Date.now();
  HOME.agentMsgs.push({ id: tempId, role: 'user', text });
  homeRenderAgentConv();
  homeUpdateButtons();
  try {
    const r = await api('/api/agent/chat', {
      scope: 'home',
      id: '',
      message: text,
      provider: HOME.provider || '',
      sel_block: null,
      page_meta: {},
    });
    HOME.agentMsgs = HOME.agentMsgs.filter((m) => m.id !== tempId);
    if (r.user_msg) HOME.agentMsgs.push(r.user_msg);
    if (r.agent_msg) HOME.agentMsgs.push(r.agent_msg);
  } catch (ex) {
    HOME.agentMsgs = HOME.agentMsgs.filter((m) => m.id !== tempId);
    homeMsg('err', esc(ex.message || 'Agent 调用失败'));
  } finally {
    HOME.agentBusy = false;
    HOME.provider = ''; homeRenderModels();
    homeRenderAgentConv();
    homeUpdateButtons();
  }
}

async function homeAgentApply(msgId) {
  if (HOME.agentApplyingId) return;
  HOME.agentApplyingId = msgId;
  homeRenderAgentConv();
  try {
    const r = await api('/api/agent/apply', { scope: 'home', id: '', msg_id: msgId });
    if (r.messages) HOME.agentMsgs = r.messages;
    if (r && r.has_bg_job && typeof jobDock === 'function') jobDock();
    homeRefresh();
  } catch (ex) {
    toast(ex.message || '执行失败', true);
  } finally {
    HOME.agentApplyingId = '';
    homeRenderAgentConv();
  }
}

async function homeAgentUndo(msgId) {
  if (HOME.agentApplyingId) return;
  HOME.agentApplyingId = msgId;
  homeRenderAgentConv();
  try {
    const r = await api('/api/agent/undo', { scope: 'home', id: '', msg_id: msgId });
    if (r.messages) HOME.agentMsgs = r.messages;
    homeRefresh();
  } catch (ex) {
    toast(ex.message || '撤销失败', true);
  } finally {
    HOME.agentApplyingId = '';
    homeRenderAgentConv();
  }
}

async function homeAgentClear() {
  try {
    await api('/api/agent/clear', { scope: 'home', id: '' });
    $('#hmConv #odStudio [data-op=close]')?.click();
    HOME.agentMsgs = [];
    homeRenderAgentConv();
  } catch (ex) {
    toast(ex.message || '清空失败', true);
  }
}

// ---------------- 智能分流：写稿流水线 vs 总控 Agent ----------------
async function homeSubmit(forceFlow) {
  const t = $('#hmInp'); if (!t) return;
  const v = t.value.trim(); if (!v || HOME.agentBusy) return;
  if (!forceFlow && Studio.wants(v)) return Studio.prepare(v,'home','');
  if (HOME.nokey) return homeNeedKey();
  if (forceFlow || homeIsFlowInput(v)) {
    if (!HOME.parse) await homeParse();
    return homeGo();
  }
  t.value = ''; t.style.height = '';
  HOME.parse = null; HOME.sel = '';
  homeUpdateButtons();
  await homeAgentSend(v);
  t.focus();
}

async function homeParse() {
  const v = $('#hmInp').value;
  if (!v.trim()) { HOME.parse = null; HOME.sel = ''; return homeDrawActs(); }
  try { const p = await api('/api/home/parse', { text: v }); if (!HOME.parse || HOME.parse.rec !== p.rec) HOME.sel = p.rec; if (!p.actions.some((a) => a.key === HOME.sel)) HOME.sel = p.rec; HOME.parse = p; }
  catch (e) { HOME.parse = null; }
  homeDrawActs();
}

function homeDrawActs() {
  $('#hmDetect').innerHTML = ''; $('#hmActs').innerHTML = ''; $('#hmPlan').innerHTML = '';
  homeUpdateButtons();
}

// 没配大模型：点「开始 / 发送」弹提示，带去配置的入口（转写、版式、剪辑不需要 Key）
function homeNeedKey() {
  const box = modal(`<h2>开始之前，先配一个模型</h2>
    <p style="margin:8px 0 4px;line-height:1.7">写口播稿、导演稿和 AI 拆解要用模型。可以填一个大模型的 API Key（DeepSeek 或智谱 GLM 都可以），也可以直接用本机已装的 Agent CLI（Claude Code、Codex、Gemini CLI 等，走你自己的订阅，不用 Key）。</p>
    <p style="margin:0;color:var(--soft);font-size:13px">转写、版式和剪辑都在本机跑，不需要模型。</p>
    <div class="row" style="margin-top:16px;justify-content:flex-end"><button class="btn ghost" onclick="closeModal()">稍后再说</button><button class="btn primary" id="hmKeyGo">去配置</button></div>`, true);
  $('#hmKeyGo', box).onclick = () => { closeModal(); odGoCreator('ai'); };
}

async function homeGo() {
  if (HOME.nokey) return homeNeedKey();   // 没配模型：不发请求（发了也只会报错），直接提示去配置
  if (!HOME.parse || !HOME.sel) return;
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
  homeUpdateButtons();
}

// 对话式确认，直接发生在首页输入框里：上面是对话和要点标签，输入框变成回复框
function homeEndChat(keepText) {
  const t = $('#hmInp'); $('.hm-hero').classList.remove('chatting'); $('#hmConv').innerHTML = '';
  t.placeholder = t.dataset.ph || t.placeholder; if (keepText !== false) t.value = HOME.orig || '';
  HOME.u = null; HOME.chat = [];
  homeRenderAgentConv();
  t.dispatchEvent(new Event('input')); homeParse(); t.focus();
}
async function homeReply(say) {
  const t = $('#hmInp'), r = (typeof say === 'string' ? say : t.value).trim(); if (!HOME.u || !r || HOME.replying) return;
  const g = $('#hmGo'); HOME.replying = true; t.disabled = true; if (g) { g.disabled = true; g.textContent = '理解中…'; }
  HOME.chat.push({ who: 'me', text: r }); HOME.chat.push({ who: 'ai', wait: true }); homeConfirm();
  try {
    const nu = await api('/api/home/understand', { text: HOME.orig, action: HOME.sel, prev: HOME.u, reply: r });
    HOME.chat.pop(); HOME.u = nu; HOME.sel = nu.action || HOME.sel; HOME.chat.push({ who: 'ai', say: nu.say, ask: nu.ask }); if (typeof say !== 'string') { t.value = ''; t.style.height = ''; }
  } catch (e) { HOME.chat.splice(-2, 2); homeMsg('err', esc(e.message)); }
  HOME.replying = false; t.disabled = false; if (g) g.disabled = false; homeConfirm(); t.focus();
}
async function homeStart() {
  const g = $('#hmGo'); if (!HOME.u || g.disabled) return;
  const left = $('#hmInp').value.trim(); if (left) { await homeReply(); if (!HOME.u) return; }
  g.disabled = true; g.textContent = '启动中…';
  const own = HOME.sel === 'own', asp = HOME.u.aspect || $('#hmAspect').value, rec = HOME.u.record_mode || $('#hmRec').value;
  const plan = { ...HOME.u, aspect: asp, record_mode: rec }; if (own) plan.outline = []; delete plan.say; delete plan.ask;
  try {
    await api('/api/flows', { text: HOME.orig, video_type: $('#hmType').value, action: HOME.sel, aspect: asp, duration: plan.duration ? String(plan.duration) : homeDurValue(), record_mode: rec, plan });
    HOME.orig = ''; homeEndChat(false);
    HOME.parse = null; HOME.sel = ''; homeDrawActs();
    await homeRefresh(); const f = $('#hmFlows .hm-flow'); if (f) f.scrollIntoView({ behavior: 'smooth', block: 'center' });
    homeMsg('ok', '已经开始了，进度看下面的「AI 任务」');
  } catch (e) { homeMsg('err', esc(e.message)); g.disabled = false; g.textContent = '就这样，开始'; }
}

const HM_DUR = { auto: '不限', '60–90': '60–90 秒', '30–60': '30–60 秒', '120–180': '2–3 分钟' };
function homeDurValue() {
  const sel = $('#hmDur');
  if (!sel) return 'auto';
  if (sel.value === 'custom') {
    const n = Math.round(Number(($('#hmDurCustom') || {}).value));
    return n > 0 ? String(n) : 'auto';
  }
  return sel.value;
}
function homeConfirm() {
  const u = HOME.u, P = HOME.parse, a = P.actions.find((x) => x.key === HOME.sel) || {};
  const isLink = P.kind === 'link', own = HOME.sel === 'own', writes = (a.steps || []).includes('写导演稿');
  const asp = u.aspect || $('#hmAspect').value, rec = u.record_mode || $('#hmRec').value;
  const selDur = homeDurValue();
  const durTxt = u.duration ? `${u.duration} 秒` : HM_DUR[selDur] || `${selDur} 秒`;
  const chip = (k, lab, val, opt = {}) => `<button class="hm-chip ${opt.def ? 'def' : ''} ${opt.cls || ''}" data-k="${k}" title="点一下修改"><i>${lab}</i>${esc(val)}${opt.def ? '<em>默认</em>' : ''}</button>`;
  const cut = (s, n = 18) => (s.length > n ? s.slice(0, n) + '…' : s);
  const chips = !writes ? '' : [
    own ? '' : chip('topic', '选题', u.topic || (isLink ? '沿用对标的选题' : '还没定'), { def: !u.topic && isLink, cls: !u.topic && !isLink ? 'miss' : '' }),
    chip('aspect', '画幅', asp === '16x9' ? '横版 16:9' : '竖版 9:16', { def: !u.aspect }),
    chip('duration', '时长', durTxt, { def: !u.duration && ($('#hmDur') || {}).value !== 'custom' }),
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
  homeUpdateButtons();
}

// 点标签：画幅 / 录制直接切换；其余在标签下方展开一个小编辑框
function homeChipEdit(k) {
  const u = HOME.u;
  if (k === 'aspect') { u.aspect = (u.aspect || $('#hmAspect').value) === '16x9' ? '9x16' : '16x9'; return homeConfirm(); }
  if (k === 'record_mode') { const R = ['talking', 'screencast', 'tts'], cur = u.record_mode || $('#hmRec').value; u.record_mode = R[(R.indexOf(cur) + 1) % R.length]; return homeConfirm(); }
  const LAB = { topic: '选题', duration: '时长（秒，留空表示不限）', outline: '大纲（一行一点）', content_req: '内容要求 · 交给写口播稿', visual_req: '画面要求 · 交给写导演稿', ref_use: '从对标借鉴什么' };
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
    homeDrawBoard(bd); homeDrawFlows(fl.flows.filter(f=>!f.studio));
  } catch (e) { const el = $('#hmBoard'); if (el) el.innerHTML = `<div class="banner err big">首页数据读不出来：${esc(e.message)}（工作台后台可能是旧版本，重启一次「启动 OneDraft」）</div>`; }
}

const HM_DOT = (s, title) => s === 'na' ? '<span title="此流程不需要这一步">—</span>' : `<i class="hm-dot ${s}" ${title ? `title="${esc(title)}"` : ''}></i>`;
function homeDrawBoard(bd) {
  const el = $('#hmBoard'); if (!el) return;
  const bsig = JSON.stringify(bd);
  if (bsig === HOME._lastBoardSig && el.childElementCount) return;
  HOME._lastBoardSig = bsig;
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
  const fsig = JSON.stringify(fs);
  if (fsig === HOME._lastFlowsSig && el.childElementCount) return;
  HOME._lastFlowsSig = fsig;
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
