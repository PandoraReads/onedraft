// 12-11 素材站 B-roll + 配音：设置页「素材与配音」（12-24 起配音支持多个平台）+ 动效工坊抽屉。
// 12-21：项目页那块「获取更多素材（B-roll）」面板撤掉了——逐句搜素材、挑候选、换 AI 动效都在时间线画布里做（app.js 尾部的 tlFx*）；
// 这里只留设置页和工坊抽屉（画布详情栏的「重新生成动效」经 window.openCraft 打开）。

// ---------- 常用设置 → 素材与配音 ----------
(function () {
  const host = document.getElementById('presetBody'); if (!host) return;
  new MutationObserver(() => {
    const nav = host.querySelector('.pnav'); if (!nav || host.querySelector('#ps-media')) return;
    const ai = nav.querySelector('a[href="#ps-ai"]'); const link = '<a href="#ps-media">素材与配音</a>';
    if (ai) ai.insertAdjacentHTML('afterend', link); else nav.insertAdjacentHTML('afterbegin', link);
    const sec = document.createElement('section'); sec.className = 'psec'; sec.id = 'ps-media';
    const after = host.querySelector('#ps-ai') || host.querySelector('.psec');
    if (after) after.parentNode.insertBefore(sec, after.nextSibling); else nav.parentNode.appendChild(sec);
    renderMediaSettings(sec);
  }).observe(host, { childList: true, subtree: true });
})();

async function renderMediaSettings(sec, activeTab) {
  let C;
  try { C = await api('/api/media/config'); window.MEDIA = C; }
  catch (e) { sec.innerHTML = `<header><h2>素材与配音</h2></header><div class="banner err big">读不到素材与配音设置：${esc(e.message)}。关掉终端窗口重新双击「启动 OneDraft」。</div>`; return; }
  const PROVS = C.tts_providers || [
    { id: 'minimax', name: 'MiniMax', key_url: 'https://platform.minimaxi.com/user-center/basic-information/interface-key', default_model: 'speech-2.8-hd', default_url: 'https://api.minimaxi.com/v1/t2a_v2', needs_key: true },
    { id: 'openai', name: 'OpenAI 兼容', key_url: 'https://platform.openai.com/api-keys', default_model: 'gpt-4o-mini-tts', default_url: 'https://api.openai.com/v1/audio/speech', needs_key: true },
    { id: 'fish', name: 'Fish Audio', key_url: 'https://fish.audio/go-api/api-keys/', default_model: 's1', default_url: 'https://api.fish.audio/v1/tts', needs_key: true },
    { id: 'volc', name: '火山引擎', key_url: 'https://console.volcengine.com/speech/service/8', default_model: '', default_url: 'https://openspeech.bytedance.com/api/v1/tts', needs_key: true, needs_appid: true },
    { id: 'elevenlabs', name: 'ElevenLabs', key_url: 'https://elevenlabs.io/app/settings/api-keys', default_model: 'eleven_multilingual_v2', default_url: 'https://api.elevenlabs.io/v1/text-to-speech', needs_key: true },
    { id: 'edge', name: 'Edge TTS', key_url: '', default_model: '', default_url: '', needs_key: false },
  ];
  const curDef = C.tts_provider || 'minimax';
  const tab = activeTab || window.__TTS_TAB || curDef;
  window.__TTS_TAB = tab;
  const meta = PROVS.find((x) => x.id === tab) || PROVS[0];
  const M = C[tab] || {}, mine = M.voices || [], ids = new Set(mine.map((v) => v.id)), I = C.image || {};
  const preList = (C.provider_presets && C.provider_presets[tab]) || (tab === 'minimax' ? (C.presets || []) : []);
  const all = [...mine.map((v) => ({ ...v, mine: true })), ...preList.filter((v) => !ids.has(v.id))];
  const sampleKey = (vid) => (tab === 'minimax' ? '' : tab + '_') + vid.replace(/[^\w.\-()]+/g, '_');
  const keyRow = (site, k, url, has) => `<div class="mdkey"><div class="mdkey-h"><b>${site}</b><span class="aikey ${has ? 'ok' : 'no'}">${has ? `✓ 有 Key（${esc(has)}）` : '✗ 还没有 Key'}</span>
      <a href="${url}" target="_blank">去申请 Key</a><span style="flex:1"></span><button class="btn sm" data-mdtest="${site}">测试连接</button></div>
    <input type="password" data-mk="${k}" placeholder="${has ? '已有，留空不改；填 - 清掉' : '粘贴 ' + site + ' API Key'}"><div class="mdres" id="mdt-${site}"></div></div>`;
  const hasAnyKey = (id) => id === 'edge' || !!((C[id] || {}).key);
  sec.innerHTML = `<header><h2>素材与配音</h2></header>
    <p class="k">导演稿里标了「素材」的句子，剪辑时会去 Pexels / Pixabay 搜真实拍摄的空镜铺满画面，口播自动变小窗。Key 只存在这台电脑的配置目录（${esc(odTilde(((window.APP_CFG || {}).conf_dir || '') + '/media_config.json'))}）。</p>
    <div class="mdgrid">
      <div class="mdcard"><h3>素材站</h3>
        ${keyRow('Pexels', 'pexels_key', 'https://www.pexels.com/api/', C.pexels)}
        ${keyRow('Pixabay', 'pixabay_key', 'https://pixabay.com/api/docs/', C.pixabay)}
        <div class="row" style="gap:12px;margin-top:10px">
          <label class="f">素材密度（写导演稿时配几句）<select id="mdDensity">${(C.densities || ['少', '中', '多']).map((d) => `<option ${d === C.density ? 'selected' : ''}>${d}</option>`).join('')}</select></label>
          <label class="f">挑片方式<select id="mdPick"><option value="1" ${C.ai_pick ? 'selected' : ''}>AI 看预览帧挑最贴合的</option><option value="0" ${C.ai_pick ? '' : 'selected'}>用素材站排第一的</option></select></label>
        </div>
        <p class="k">免费额度：Pexels 每小时 200 次、每月 2 万次；Pixabay 每分钟 100 次，搜索结果缓存 24 小时。一条视频大约搜 10 次。</p>
        ${(() => {
          const AVP = C.ai_video_providers || [
            { id: 'openai', name: 'OpenAI 兼容', default_url: 'https://api.openai.com/v1', default_model: 'sora-2', key_url: 'https://platform.openai.com/api-keys' },
            { id: 'volc', name: '火山方舟 Seedance', default_url: 'https://ark.cn-beijing.volces.com/api/v3', default_model: 'doubao-seedance-1-0-pro-250528', key_url: 'https://console.volcengine.com/ark' },
            { id: 'minimax', name: 'MiniMax 海螺', default_url: 'https://api.minimaxi.com/v1', default_model: 'MiniMax-Hailuo-02', key_url: 'https://platform.minimaxi.com/user-center/basic-information/interface-key' },
            { id: 'custom', name: '自定义接口', default_url: '', default_model: '', key_url: '' },
          ];
          const AV = C.ai_video || {};
          const ap = AV.protocol || 'openai';
          const ameta = AVP.find((x) => x.id === ap) || AVP[0];
          return `<div class="aiv-box">
            <div class="mdkey-h" style="margin-bottom:8px"><b>AI 视频生成（付费）</b><span class="aikey ${AV.key ? 'ok' : 'no'}">${AV.key ? `✓ 有 Key（${esc(AV.key)}）` : '✗ 还没有 Key'}</span>${ameta.key_url ? `<a id="avKeyUrl" href="${ameta.key_url}" target="_blank">去申请 Key</a>` : '<a id="avKeyUrl" target="_blank" style="display:none">去申请 Key</a>'}<span style="flex:1"></span><button class="btn sm" data-mdtest="AI 视频">测试连接</button></div>
            <div class="row" style="gap:10px;margin-bottom:8px">
              <label class="f" style="min-width:150px">接口协议<select id="avProto">${AVP.map((x) => `<option value="${esc(x.id)}" data-url="${esc(x.default_url || '')}" data-model="${esc(x.default_model || '')}" data-kurl="${esc(x.key_url || '')}" ${x.id === ap ? 'selected' : ''}>${esc(x.name)}</option>`).join('')}</select></label>
              <label class="f" style="width:96px">默认时长<select id="avDur">${[4, 5, 6, 8, 10].map((d) => `<option value="${d}" ${Number(AV.duration || 5) === d ? 'selected' : ''}>${d} 秒</option>`).join('')}</select></label>
            </div>
            <div class="mdkey" style="margin-bottom:8px"><input type="password" id="avKey" placeholder="${AV.key ? '已有，留空不改；填 - 清掉' : '粘贴 AI 视频 API Key'}"></div>
            <div class="row" style="gap:10px">
              <label class="f" style="flex:1.2">Base URL<input type="text" id="avUrl" value="${esc(AV.base_url || ameta.default_url || '')}" placeholder="https://api.openai.com/v1"></label>
              <label class="f" style="flex:1">模型（Model）<input type="text" id="avModel" value="${esc(AV.model || ameta.default_model || '')}" placeholder="如 sora-2"></label>
            </div>
            <div class="mdres" id="mdt-AI 视频"></div>
          </div>`;
        })()}</div>
      <div class="mdcard">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:8px">
          <h3 style="margin:0">配音服务（多平台）</h3>
          <button type="button" class="btn sm ${curDef === tab ? 'primary' : ''}" id="ttsSetDef" ${curDef === tab ? 'disabled' : ''}>${curDef === tab ? '✓ 当前默认平台' : `设为默认（${esc(meta.name)}）`}</button>
        </div>
        <div class="tts-tabs" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px">
          ${PROVS.map((x) => `<button type="button" class="btn sm ${x.id === tab ? 'primary' : ''}" data-ttstab="${esc(x.id)}">${esc(x.name)}${x.id === curDef ? ' · 默认' : ''}${hasAnyKey(x.id) ? ' ✓' : ''}</button>`).join('')}
        </div>
        ${meta.needs_key ? `<div class="mdkey"><div class="mdkey-h"><b>${esc(meta.name)} API Key</b><span class="aikey ${M.key ? 'ok' : 'no'}">${M.key ? `✓ 有 Key（${esc(M.key)}）` : '✗ 还没有 Key'}</span>${meta.key_url ? `<a href="${meta.key_url}" target="_blank">去申请 Key</a>` : ''}</div>
          <input type="password" id="ttsKey" placeholder="${M.key ? '已有，留空不改；填 - 清掉' : '粘贴 ' + esc(meta.name) + (meta.needs_appid ? ' Access Token / API Key' : ' API Key')}"></div>` : `<div class="banner info big" style="margin:6px 0 10px">Edge TTS 为免费方案，无需 API Key（本机需安装 <code>pip install edge-tts</code>）。</div>`}
        ${meta.needs_appid ? `<div class="row" style="gap:12px"><label class="f">App ID<input type="text" id="ttsAppId" value="${esc(M.app_id || '')}" placeholder="火山引擎 App ID"></label>
          <label class="f">Cluster<input type="text" id="ttsCluster" value="${esc(M.cluster || 'volcano_tts')}"></label></div>` : ''}
        ${(meta.default_model || meta.default_url) ? `<div class="row" style="gap:12px">
          ${meta.default_model ? `<label class="f">模型<input type="text" id="ttsModel" value="${esc(M.model || meta.default_model)}"></label>` : ''}
          ${meta.default_url ? `<label class="f">接口地址<input type="text" id="ttsUrl" value="${esc(M.base_url || meta.default_url)}"></label>` : ''}
        </div>` : ''}
        <p class="k" style="margin:10px 0 6px">先试听，再选一个默认音色（试听一次约 40 字）。${tab === 'openai' ? '兼容 OpenAI、硅基流动等所有 <code>/v1/audio/speech</code> 接口。' : ''}</p>
        <div class="mdvoices">${all.map((v) => { const sk = sampleKey(v.id), surl = C.samples && C.samples[sk]; return `<div class="mdv ${v.id === M.default_voice ? 'on' : ''}" data-v="${esc(v.id)}">
            <label class="mdv-def" title="设为默认音色"><input type="radio" name="mdDef" value="${esc(v.id)}" ${v.id === M.default_voice ? 'checked' : ''}></label>
            <div class="mdv-t"><b>${esc(v.name || v.id)}</b><small>${esc(v.note || '')}${v.mine ? ' · 我加的' : ''} · ${esc(v.id)}</small></div>
            ${surl ? `<audio src="${surl}" preload="none"></audio>` : ''}
            <button class="btn sm" data-sample="${esc(v.id)}">${surl ? '▶ 播放' : '生成试听'}</button>
            ${v.mine ? `<button class="btn sm ghost" data-delv="${esc(v.id)}">删掉</button>` : ''}</div>`; }).join('')}</div>
        <div class="mdadd"><input type="text" id="mdNewId" placeholder="自定义 / 复刻音色 ID"><input type="text" id="mdNewName" placeholder="叫法，比如「我自己」"><button class="btn sm" id="mdAddV">加进来</button></div>
        <div class="mdres" id="mdVoiceMsg"></div></div>
      <div class="mdcard"><h3>AI 封面（生图接口）</h3>
        <div class="mdkey"><div class="mdkey-h"><b>API Key</b><span class="aikey ${I.key ? 'ok' : 'no'}">${I.key ? `✓ 有 Key（${esc(I.key)}）` : '✗ 还没有 Key'}</span></div>
          <input type="password" id="imKey" placeholder="${I.key ? '已有，留空不改；填 - 清掉' : '粘贴生图接口的 API Key'}"></div>
        <div class="row" style="gap:12px"><label class="f">模型<input type="text" id="imModel" value="${esc(I.model || 'gpt-image-1')}"></label>
          <label class="f">接口地址<input type="text" id="imUrl" value="${esc(I.base_url || '')}"></label></div>
        <p class="k" style="margin:10px 0 6px">草稿页「生成封面」用：OpenAI 兼容的 /images/generations（OpenAI 官方，或任何兼容的服务）。每张封面调用一次，按你的接口计费；不配不影响其余功能，HTML 模板封面也不需要它。</p></div>
    </div>
    <div class="row" style="margin-top:12px"><button class="btn primary" id="mdSave">保存素材与配音设置</button></div>`;
  const collect = (nextDef) => {
    const provCfg = {
      key: ($('#ttsKey', sec) || {}).value?.trim() || '',
      model: ($('#ttsModel', sec) || {}).value?.trim() || '',
      base_url: ($('#ttsUrl', sec) || {}).value?.trim() || '',
      default_voice: ($('[name="mdDef"]:checked', sec) || {}).value || '',
      voices: mine,
    };
    if ($('#ttsAppId', sec)) provCfg.app_id = $('#ttsAppId', sec).value.trim();
    if ($('#ttsCluster', sec)) provCfg.cluster = $('#ttsCluster', sec).value.trim();
    return {
      pexels_key: $('[data-mk="pexels_key"]', sec).value.trim(),
      pixabay_key: $('[data-mk="pixabay_key"]', sec).value.trim(),
      density: $('#mdDensity', sec).value,
      ai_pick: $('#mdPick', sec).value === '1',
      tts_provider: nextDef || curDef,
      [tab]: provCfg,
      image: { key: $('#imKey', sec).value.trim(), model: $('#imModel', sec).value.trim(), base_url: $('#imUrl', sec).value.trim() },
      ai_video: {
        protocol: ($('#avProto', sec) || {}).value || 'openai',
        key: ($('#avKey', sec) || {}).value?.trim() || '',
        base_url: ($('#avUrl', sec) || {}).value?.trim() || '',
        model: ($('#avModel', sec) || {}).value?.trim() || '',
        duration: Number(($('#avDur', sec) || {}).value || 5),
      },
    };
  };
  const save = async (msg, nextDef) => { await api('/api/media/config', collect(nextDef)); if (msg) toast(msg); };
  $$('[data-ttstab]', sec).forEach((b) => b.onclick = () => renderMediaSettings(sec, b.dataset.ttstab));
  $('#ttsSetDef', sec).onclick = async () => { try { await save(`已将「${meta.name}」设为默认配音平台`, tab); renderMediaSettings(sec, tab); } catch (e) { toast(e.message, true); } };
  $('#mdSave', sec).onclick = async () => { try { await save('素材与配音设置已保存'); renderMediaSettings(sec, tab); } catch (e) { toast(e.message, true); } };
  $('#avProto', sec) && ($('#avProto', sec).onchange = (e) => {
    const opt = e.target.selectedOptions[0]; if (!opt) return;
    if (opt.dataset.url) $('#avUrl', sec).value = opt.dataset.url;
    if (opt.dataset.model) $('#avModel', sec).value = opt.dataset.model;
    const a = $('#avKeyUrl', sec);
    if (a) { if (opt.dataset.kurl) { a.href = opt.dataset.kurl; a.style.display = ''; } else { a.style.display = 'none'; } }
  });
  $$('[data-mdtest]', sec).forEach((b) => b.onclick = async () => {
    const site = b.dataset.mdtest, box = document.getElementById('mdt-' + site); b.disabled = true; b.textContent = '测试中…';
    try {
      await save();
      const r = await api('/api/media/test', { site });
      const okMsg = site === 'AI 视频' ? (r.msg || '连通正常') : `连通了，试搜「city night」找到 ${r.n} 段能用的竖版素材`;
      if (box) box.innerHTML = `<div class="banner ok big">${esc(okMsg)}</div>`;
    } catch (e) { if (box) box.innerHTML = `<div class="banner err big">${esc(e.message)}</div>`; }
    b.disabled = false; b.textContent = '测试连接';
  });
  $$('[name="mdDef"]', sec).forEach((r) => r.onchange = async () => { $$('.mdv', sec).forEach((x) => x.classList.toggle('on', x.dataset.v === r.value)); try { await save(); $('#mdVoiceMsg', sec).innerHTML = `<div class="banner ok big">默认音色改成了「${esc((all.find((v) => v.id === r.value) || {}).name || r.value)}」</div>`; } catch (e) { toast(e.message, true); } });
  const bindVoiceAudio = (a, b) => {
    if (!a || a.dataset.bound) return;
    a.dataset.bound = '1';
    const row = b.closest('.mdv');
    const setPlaying = (on) => {
      b.classList.toggle('playing', on);
      if (row) row.classList.toggle('is-playing', on);
      b.textContent = on ? '■ 停止' : '▶ 播放';
    };
    a.addEventListener('play', () => setPlaying(true));
    a.addEventListener('pause', () => setPlaying(false));
    a.addEventListener('ended', () => { a.currentTime = 0; setPlaying(false); });
  };
  $$('[data-sample]', sec).forEach((b) => {
    const row = b.closest('.mdv'), au0 = $('audio', row);
    if (au0) bindVoiceAudio(au0, b);
    b.onclick = async () => {
      const au = $('audio', row);
      if (au && !au.paused) { au.pause(); au.currentTime = 0; return; }
      if (au && au.getAttribute('src') && b.dataset.hasSample !== '0' && (b.textContent.includes('播放') || b.classList.contains('playing'))) {
        $$('audio', sec).forEach((x) => { if (x !== au) { x.pause(); x.currentTime = 0; } });
        au.currentTime = 0;
        au.play().catch((e) => toast(e.message || '播放失败', true));
        return;
      }
      b.disabled = true; b.textContent = '生成中…';
      try {
        await save(); const r = await api('/api/media/voice-sample', { voice: b.dataset.sample, provider: tab });
        let a = $('audio', row); if (!a) { a = document.createElement('audio'); a.preload = 'none'; row.insertBefore(a, b); }
        bindVoiceAudio(a, b);
        a.src = r.url; b.textContent = '▶ 播放';
        $$('audio', sec).forEach((x) => { if (x !== a) { x.pause(); x.currentTime = 0; } });
        a.play().catch(() => {});
      } catch (e) { $('#mdVoiceMsg', sec).innerHTML = `<div class="banner err big">${esc(e.message)}</div>`; b.textContent = '生成试听'; }
      b.disabled = false;
    };
  });
  $('#mdAddV', sec).onclick = async () => {
    const id = $('#mdNewId', sec).value.trim(), name = $('#mdNewName', sec).value.trim();
    if (!id) return toast('先填音色 ID', true);
    if (mine.some((v) => v.id === id)) return toast('这个音色已经在列表里了', true);
    mine.push({ id, name: name || id, note: '' });
    try { await save('音色已加入'); renderMediaSettings(sec, tab); } catch (e) { toast(e.message, true); }
  };
  $$('[data-delv]', sec).forEach((b) => b.onclick = async () => {
    const id = b.dataset.delv, idx = mine.findIndex((v) => v.id === id);
    if (idx < 0) return;
    mine.splice(idx, 1);
    const r0 = $('[name="mdDef"]:checked', sec); if (r0 && r0.value === id) r0.checked = false;   // 删掉的正好是默认音色：默认音色一并取消，不留一个列表里没有的
    try { await save('音色已删掉'); renderMediaSettings(sec, tab); } catch (e) { toast(e.message, true); }
  });
}

function closeCraft() { const m = document.getElementById('craftMask'); if (m) m.remove(); }

async function openCraft(pid, r, running) {
  closeCraft();
  const layouts = ((typeof LIB !== 'undefined' && LIB && LIB.layouts) || []).filter((x) => x.previewable || x.name === r.m_layout);
  const mask = document.createElement('div');
  mask.id = 'craftMask'; mask.className = 'craft-mask';
  mask.innerHTML = `<div class="craft-sheet">
    <div class="craft-head"><b>动效工坊 · ${esc(r.id)}</b><span>${esc((r.text || '').slice(0, 48))}${(r.text || '').length > 48 ? '…' : ''} · 约 ${r.need || '?'} 秒</span><button class="btn sm ghost" id="cClose">✕</button></div>
    <div class="craft-body">
      <div class="craft-left">
        <label class="f"><span class="craft-lbl-row"><span>想要什么画面（提示词，留给 AI 的要求；留空 = 只按这句内容配）</span><button type="button" class="btn sm" id="cAnalyze" title="让 AI 根据这句口播内容生成动效提示词，并从决策库推荐最合适的动效版式">🧠 AI 分析</button></span><textarea id="cPrompt" rows="3" placeholder="例如：大字金句居中，突出「确定性」三个字；或：三步流程，第一步高亮">${esc(r.m_prompt || '')}</textarea></label>
        <div id="cAiBox" class="craft-aibox" style="display:none"></div>
        <label class="f">版式（留空 = 让 AI 按决策库自动挑）<select id="cLayout"><option value="">让 AI 选</option>${layouts.map((x) => `<option value="${esc(x.name)}" ${x.name === r.m_layout ? 'selected' : ''}>${esc(x.label)}（${esc(x.name)}）</option>`).join('')}</select></label>
        <div class="craft-btns"><button class="btn primary" id="cGo">渲染预览</button><button class="btn" id="cApply" disabled title="满意这版再采纳；采纳后自动重新剪进成片">采纳这版</button><span class="k" id="cMsg"></span></div>
      </div>
      <div class="craft-right">
        <div class="craft-prev-h">渲染预览</div>
        <div class="craft-prev" id="cPrev"><div class="craft-empty">点左侧「渲染预览」看效果<br>预览不影响成片，满意才采纳</div></div>
      </div>
    </div>
  </div>`;
  document.body.appendChild(mask);
  mask.onclick = (e) => { if (e.target === mask) closeCraft(); };
  $('#cClose').onclick = closeCraft;
  const msg = (t, bad) => { const el = $('#cMsg'); el.style.color = bad ? 'var(--err, #e5484d)' : 'var(--soft)'; el.textContent = t; };
  const syncRecActive = () => {
    const cur = $('#cLayout').value;
    $('#cAiBox').querySelectorAll('[data-crec]').forEach((x) => x.classList.toggle('on', x.dataset.crec === cur));
  };
  $('#cLayout').onchange = syncRecActive;
  $('#cAnalyze').onclick = async () => {
    const btn = $('#cAnalyze'), box = $('#cAiBox');
    btn.disabled = true; btn.textContent = 'AI 分析中…'; msg('');
    try {
      const res = await api(`/api/projects/${encodeURIComponent(pid)}/motion-analyze`, { id: r.id, prompt: $('#cPrompt').value.trim() });
      if (res.prompt) $('#cPrompt').value = res.prompt;
      const recs = res.recommendations || [];
      box.style.display = 'block';
      box.innerHTML = `<div class="craft-aihead">
          <b class="craft-intent">判定意图：${esc(res.intent_name || res.intent || '—')}</b>
          ${res.secondary_intent_name ? `<span class="tag">${esc(res.secondary_intent_name)}</span>` : ''}
        </div>
        ${res.reason ? `<div class="craft-aireason">${esc(res.reason)}</div>` : ''}
        ${recs.length ? `<div class="craft-recs">${recs.map((x) => `<button type="button" class="craft-rec" data-crec="${esc(x.name)}" title="${esc(x.when || '')}">
            <span class="craft-rec-t"><b>${esc(x.label)}</b><small>${esc(x.name)}${x.tone ? ' · ' + esc(x.tone) : ''}</small></span>
            ${x.why || x.when ? `<small class="craft-rec-d">${esc((x.why || x.when).slice(0, 36))}</small>` : ''}
          </button>`).join('')}</div>` : ''}`;
      box.querySelectorAll('[data-crec]').forEach((b) => b.onclick = () => {
        $('#cLayout').value = b.dataset.crec;
        syncRecActive();
        msg(`已选推荐版式：${b.dataset.crec}`);
      });
      if (recs[0] && !$('#cLayout').value) {
        $('#cLayout').value = recs[0].name;
      }
      syncRecActive();
      msg('已生成提示词并推荐匹配版式');
    } catch (e) { msg('AI 分析失败：' + e.message, true); }
    finally { btn.disabled = false; btn.textContent = '🧠 AI 分析'; }
  };
  const go = $('#cGo');
  go.onclick = async () => {
    go.disabled = true; go.textContent = '渲染中…（十几秒）'; msg('');
    $('#cPrev').innerHTML = '<div class="craft-empty">正在让 AI 选版式 / 填内容并渲染……</div>';
    try {
      const res = await api(`/api/projects/${encodeURIComponent(pid)}/motion-craft`, { id: r.id, prompt: $('#cPrompt').value.trim(), layout: $('#cLayout').value });
      $('#cPrev').innerHTML = `<video src="${esc(res.preview)}?t=${Date.now()}" controls autoplay muted loop playsinline></video><div class="k">版式：${esc(res.layout)} · ${res.need} 秒</div>`;
      $('#cApply').disabled = false; msg('预览好了，满意就点「采纳这版」');
    } catch (e) { $('#cPrev').innerHTML = `<div class="craft-empty">没渲染出来：${esc(e.message)}</div>`; msg('渲染失败', true); }
    go.disabled = false; go.textContent = '渲染预览';
  };
  $('#cApply').onclick = async () => {
    $('#cApply').disabled = true; msg('采纳中…');
    try {
      const res = await api(`/api/projects/${encodeURIComponent(pid)}/motion-craft`, { id: r.id, apply: true });
      msg(''); closeCraft(); toast(res.msg || '已采纳');
      LAST = ''; renderProject();
      const runBtn = $('#tlFxRun'); if (runBtn && !runBtn.disabled) runBtn.click();   // 采纳后自动重跑（时间线画布工具条上的「按现在的选择重新剪」：素材 → 时间线 → 预览）；正在跑 / 没有素材句时不点
    } catch (e) { msg(e.message, true); $('#cApply').disabled = false; }
  };
}

window.openCraft = openCraft;   // 12-20 时间线详情栏也要开工坊抽屉
