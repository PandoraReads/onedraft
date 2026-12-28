// 12-10 工作台内置 AI：模型设置（常用设置里的「AI 模型」一节）+ 后台任务的公共工具

// ---------- 后台任务 ----------
// 提交一个任务，返回 job；watchJobs(target, onUpdate) 每 1.5 秒拉一次进度，直到没有在跑的任务
async function aiSubmit(url, body) {
  const j = await api(url, body || {});
  if (j.error) throw new Error(j.error);
  return j;
}
const _watch = {};
function watchJobs(target, onUpdate, onDone) {
  if (_watch[target]) clearTimeout(_watch[target]);
  const tick = async () => {
    let r; try { r = await api('/api/jobs?target=' + encodeURIComponent(target)); } catch (e) { _watch[target] = setTimeout(tick, 3000); return; }
    const jobs = r.jobs || [], running = jobs.filter((j) => j.status === 'queued' || j.status === 'running');
    onUpdate && onUpdate(jobs, running);
    if (running.length) _watch[target] = setTimeout(tick, 1500);
    else { delete _watch[target]; onDone && onDone(jobs); }
  };
  tick();
}
function stopWatch(target) { if (_watch[target]) { clearTimeout(_watch[target]); delete _watch[target]; } }
// 醒目的任务横幅：运行中（带进度和 AI 正在写的内容）/ 出错（红）/ 完成（绿）
function jobBanner(j, opts = {}) {
  if (!j) return '';
  if (j.status === 'queued' || j.status === 'running') {
    const live = opts.live !== false && j.text ? `<pre class="ailive">${esc(j.text.slice(-3000))}</pre>` : '';
    return `<div class="banner run big aijob"><div class="row" style="gap:10px;align-items:center"><span class="spin"></span><b>${esc(j.name)}</b><span>${esc(j.progress || '')}</span></div>${live}</div>`;
  }
  if (j.status === 'error') return `<div class="banner err big aijob"><b>${esc(j.name)}没成功：</b>${esc(j.error)}</div>`;
  if (j.status === 'done' && opts.showDone) return `<div class="banner ok big aijob">✓ ${esc(j.name)}完成${opts.doneText ? '：' + esc(opts.doneText) : ''}</div>`;
  return '';
}

// ---------- 常用设置 → AI 模型 ----------
(function () {
  const host = document.getElementById('presetBody'); if (!host) return;
  new MutationObserver(() => {
    const nav = host.querySelector('.pnav'), bar = host.querySelector('#saveBar');
    if (!nav || host.querySelector('#ps-ai')) return;
    nav.insertAdjacentHTML('afterbegin', '<a href="#ps-ai">AI 模型</a>');
    const sec = document.createElement('section'); sec.className = 'psec'; sec.id = 'ps-ai';
    const first = host.querySelector('.psec');
    if (first) first.parentNode.insertBefore(sec, first); else if (bar) bar.parentNode.insertBefore(sec, bar); else nav.nextElementSibling.appendChild(sec);
    renderAISettings(sec);
  }).observe(host, { childList: true, subtree: true });
})();

async function renderAISettings(sec) {
  let C;
  try { C = await api('/api/ai/config'); } catch (e) { sec.innerHTML = `<header><h2>AI 模型</h2></header><div class="banner err big">读不到 AI 设置：${esc(e.message)}。工作台后台可能还是旧版本，关掉终端窗口重新双击「启动 OneDraft」。</div>`; return; }
  const P = C.providers, T = C.tasks, names = C.task_names, U = C.usage || {};
  const pids = Object.keys(P);
  const tk = Object.keys(T), half = Math.ceil(tk.length / 2), taskCols = [tk.slice(0, half), tk.slice(half)];   // 任务分两栏排：前一半在左、后一半在右
  const use = (t) => (U[t] ? `已调用 ${U[t].calls} 次 · 输入 ${U[t].in} / 输出 ${U[t].out} tokens` : '还没用过');   // 用量在每一行的第二层，只占一行；太长被省略时靠 title 看全文
  const groupOrder = [
    ['cli', '🖥️ 本地 Agent 订阅（免 API Key，直接吃会员 / Coding 订阅）'],
    ['coding_plan', '🎟️ Coding / Token 套餐（专属包月通道，不扣普通按量余额）'],
    ['api', '🔌 常规按量 API'],
  ];
  const presets = C.presets || [];
  const addGroupsHtml = groupOrder.map(([g, title]) => {
    const items = presets.filter((x) => (x.group || 'api') === g);
    if (!items.length) return '';
    return `<div style="grid-column:1/-1;font-size:12px;font-weight:700;color:var(--soft);margin:8px 0 2px">${title}</div>` +
      items.map((x) => {
        const badges = [
          x.cli_found ? '<em style="color:var(--ok);font-style:normal;margin-right:6px">✓ 本机已安装</em>' : '',
          P[x.id] ? '<em>已添加</em>' : ''
        ].filter(Boolean).join('');
        return `<button class="aiadd-it" data-add="${esc(x.id)}"><b>${esc(x.name)}</b><span>${esc(x.note || '')}</span>${badges}</button>`;
      }).join('');
  }).join('');

  sec.innerHTML = `<header><h2>AI 模型与 Agent 套餐</h2></header>
    <p class="k">支持三种接入方式：<b>本地 Agent CLI 订阅</b>（Claude Code / Codex / Gemini CLI 等，免 API Key）、<b>Coding / Token 套餐</b>（智谱/百炼/方舟/Kimi/MiniMax 专属通道）以及常规 API。配置只存在本机 ~/.opencut/ai_config.json。</p>
    ${pids.map((k) => {
      const p = P[k];
      const isCli = p.kind === 'cli';
      const isPlan = p.group === 'coding_plan';
      const badgeHtml = isCli
        ? `<span class="aikey ${p.cli_found ? 'ok' : 'no'}">${p.cli_found ? `✓ 已检测到命令（${esc(p.cli_path)}）` : `✗ 未检测到命令（${esc(p.cli_path || p.cli || '未配置')}）`}</span>`
        : `<span class="aikey ${p.has_key ? 'ok' : 'no'}">${p.has_key ? `✓ 有 Key（…${esc(p.key_tail)}，来自${esc(p.key_src)}）` : '✗ 还没有 Key'}</span>`;
      const kindTag = isCli
        ? ' <span class="chip mode-chip">本地订阅 · 免 API</span>'
        : isPlan ? ' <span class="chip mode-chip">Coding 套餐</span>' : '';
      const fieldsHtml = isCli
        ? `<div class="aigrid">
            <label>指定模型名（可选）<input type="text" data-f="model" value="${esc(p.model || '')}" placeholder="留空用 CLI 默认（如 sonnet / opus / gemini-2.5-pro）"></label>
            <label>自定义命令或路径（可选）<input type="text" data-f="cli_cmd" value="${esc(p.cli_cmd || '')}" placeholder="留空自动查找本机命令；自定义 CLI 填完整命令"></label>
          </div>`
        : `<div class="aigrid"><label>接口地址<input type="text" data-f="base_url" value="${esc(p.base_url || '')}" placeholder="https://…/chat/completions"></label>
            <label>模型名<input type="text" data-f="model" value="${esc(p.model || '')}" placeholder="填控制台里的模型名"></label>
            <label>API Key / 套餐 Key<input type="password" data-f="key" autocomplete="new-password" spellcheck="false" placeholder="${p.has_key ? '已有，留空不改；粘贴新的会替换' : '粘贴 Key，粘完自动保存'}"></label></div>`;
      return `<div class="aiprov" data-p="${k}" data-kind="${isCli ? 'cli' : 'http'}">
        <div class="row" style="justify-content:space-between;align-items:center"><h3 style="margin:0">${esc(p.name || k)}${kindTag}${p.vision ? ' <span class="chip">能看图</span>' : ''}</h3>
          <div class="row" style="gap:8px">${badgeHtml}<button class="btn sm" data-aitest="${k}">测试连接</button></div></div>
        ${p.builtin === false ? `<div class="aiextra"><label>名称<input type="text" data-f="name" value="${esc(p.name || '')}"></label>
          ${isCli ? '' : `<label class="aichk"><input type="checkbox" data-f="vision" ${p.vision ? 'checked' : ''}> 能看图（可以用在深度拆解、AI 挑片）</label>`}
          <button class="btn sm ghost" data-aidel="${k}">删掉这个项</button></div>` : ''}
        ${fieldsHtml}
        <div class="aitest" id="aitest-${k}"></div></div>`;
    }).join('')}
    <div class="aiaddbox"><button class="btn" id="aiAddBtn">＋ 添加 Agent 订阅 / Coding 套餐 / API 模型</button>
      <div class="aiadd" id="aiAdd" hidden>${addGroupsHtml}</div></div>
    <div class="aitaskcard"><h3>每个任务用哪个模型 / 订阅</h3>
    <div class="aitasks2">${taskCols.map((tasks) => {
      const defPid = C.default_provider || 'deepseek';
      const defName = (P[defPid] && P[defPid].name) || defPid;
      return `<table class="aitasks"><tbody>${tasks.map((t) => {
        const allowDefault = t === 'caption_translate' || t === 'motion_html';
        const defOpt = allowDefault ? `<option value="" ${!T[t] ? 'selected' : ''}>跟随默认模型（${esc(defName)}）</option>` : '';
        return `<tr><td>${esc(names[t] || t)}</td><td><select data-task="${t}">${defOpt}${pids.map((k) => `<option value="${k}" ${T[t] === k ? 'selected' : ''}>${esc(P[k].name || k)}</option>`).join('')}</select></td>
      <td class="k" title="${use(t)}">${use(t)}</td></tr>`;
      }).join('')}</tbody></table>`;
    }).join('')}</div></div>
    <div class="row" style="margin-top:12px;align-items:center;gap:12px"><button class="btn primary" id="aiSave">保存 AI 设置</button></div>
    <div id="aiSaveMsg"></div>`;
  const syncAgentModels = () => { if (window.OD_AGENT && typeof window.OD_AGENT.reloadModels === 'function') window.OD_AGENT.reloadModels(); if (typeof homeLoadProviders === 'function') homeLoadProviders(); };
  $('#aiSave', sec).onclick = async () => {
    const body = { providers: {}, tasks: {} };
    $$('.aiprov', sec).forEach((x) => { const o = {}; $$('[data-f]', x).forEach((i) => { o[i.dataset.f] = i.type === 'checkbox' ? i.checked : i.value.trim(); }); body.providers[x.dataset.p] = o; });
    $$('[data-task]', sec).forEach((s) => { body.tasks[s.dataset.task] = s.value; });
    try { await api('/api/ai/config', body); await renderAISettings(sec); syncAgentModels(); $('#aiSaveMsg', sec).innerHTML = '<div class="banner ok big">AI 设置已保存</div>'; }
    catch (e) { $('#aiSaveMsg', sec).innerHTML = `<div class="banner err big">没保存成功：${esc(e.message)}</div>`; }
  };
  $('#aiAddBtn', sec).onclick = () => { const a = $('#aiAdd', sec); a.hidden = !a.hidden; };
  $$('[data-add]', sec).forEach((btn) => btn.onclick = async () => {
    const x = presets.find((y) => y.id === btn.dataset.add); if (!x) return;
    let id = x.id, n = 2;
    while (P[id]) id = `${x.id}${n++}`;
    const payload = {
      name: x.name + (id !== x.id ? ` ${n - 1}` : ''),
      kind: x.kind || 'http',
      group: x.group || 'api',
      model: x.model || '',
      vision: !!x.vision,
    };
    if (x.kind === 'cli') {
      payload.cli = x.cli || 'custom';
      payload.cli_cmd = x.cli_cmd || '';
    } else {
      payload.base_url = x.base_url || '';
      payload.key_env = x.key_env || '';
    }
    try {
      await api('/api/ai/config', { providers: { [id]: payload } });
      await renderAISettings(sec);
      syncAgentModels();
      const card = $(`.aiprov[data-p="${id}"]`, sec); if (!card) return;
      card.scrollIntoView({ behavior: 'smooth', block: 'center' });
      const msg = x.kind === 'cli'
        ? `已添加「${esc(x.name)}」：免 API Key，直接走本机订阅。可直接点「测试连接」验证登录状态。`
        : `已添加「${esc(x.name)}」。${x.model ? '' : '先填模型名，'}再粘贴套餐/API Key（粘完自动保存），然后点「测试连接」。`;
      $('#aitest-' + id, sec).innerHTML = `<div class="banner ok big">${msg}</div>`;
      const f = $(x.kind === 'cli' ? '[data-f="model"]' : (x.model ? '[data-f="key"]' : '[data-f="model"]'), card); if (f) f.focus();
    } catch (e) { $('#aiSaveMsg', sec).innerHTML = `<div class="banner err big">没添加成功：${esc(e.message)}</div>`; }
  });
  $$('[data-aidel]', sec).forEach((b) => b.onclick = async () => {
    const k = b.dataset.aidel; if (!confirm(`删掉「${P[k].name || k}」？用到它的任务会改回默认模型。`)) return;
    try { await api('/api/ai/config', { remove: [k] }); await renderAISettings(sec); syncAgentModels(); $('#aiSaveMsg', sec).innerHTML = `<div class="banner ok big">删掉了「${esc(P[k].name || k)}」</div>`; }
    catch (e) { $('#aiSaveMsg', sec).innerHTML = `<div class="banner err big">${esc(e.message)}</div>`; }
  });
  $$('.aiprov [data-f="model"], .aiprov [data-f="base_url"], .aiprov [data-f="name"], .aiprov [data-f="vision"], .aiprov [data-f="cli_cmd"]', sec).forEach((i) => i.onchange = async () => {
    const k = i.closest('.aiprov').dataset.p;
    try { await aiSaveOne(sec, k); syncAgentModels(); $('#aitest-' + k, sec).innerHTML = '<div class="banner ok big">已保存</div>'; } catch (e) { $('#aitest-' + k, sec).innerHTML = `<div class="banner err big">没保存成功：${esc(e.message)}</div>`; }
  });
  $$('.aiprov [data-f="key"]', sec).forEach((i) => i.onchange = async () => {
    const k = i.closest('.aiprov').dataset.p, box = $('#aitest-' + k, sec); if (!i.value.trim()) return;
    try { await aiSaveOne(sec, k); syncAgentModels(); box.innerHTML = `<div class="banner ok big">Key 已保存，可以点「测试连接」试一下</div>`;
      const tag = $('.aikey', i.closest('.aiprov')); if (tag) { tag.className = 'aikey ok'; tag.textContent = `✓ 有 Key（…${i.value.trim().slice(-4)}，来自设置页填写）`; } i.value = ''; i.placeholder = '已有，留空不改；粘贴新的会替换'; }
    catch (e) { box.innerHTML = `<div class="banner err big">Key 没保存成功：${esc(e.message)}</div>`; }
  });
  $$('[data-aitest]', sec).forEach((b) => b.onclick = async () => {
    const box = $('#aitest-' + b.dataset.aitest, sec); b.disabled = true; b.textContent = '测试中…';
    try { await aiSaveOne(sec, b.dataset.aitest); } catch (e) { box.innerHTML = `<div class="banner err big">保存失败：${esc(e.message)}</div>`; b.disabled = false; b.textContent = '测试连接'; return; }
    try { const r = await api('/api/ai/test', { provider: b.dataset.aitest }); box.innerHTML = `<div class="banner ok big">✓ 连通了（${r.secs} 秒），模型回复：${esc(r.reply)}</div>`; }
    catch (e) { box.innerHTML = `<div class="banner err big">✗ ${esc(e.message)}</div>`; }
    b.disabled = false; b.textContent = '测试连接';
  });
}


async function aiSaveOne(sec, k) {
  const x = $(`.aiprov[data-p="${k}"]`, sec); if (!x) return;
  const o = {}; $$('[data-f]', x).forEach((i) => { o[i.dataset.f] = i.type === 'checkbox' ? i.checked : i.value.trim(); });
  if (!o.key) delete o.key;
  return api('/api/ai/config', { providers: { [k]: o } });
}
