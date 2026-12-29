// 12-11 素材站 B-roll + MiniMax 配音：设置页「素材与配音」+ 动效工坊抽屉。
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
  const M = C[tab] || {}, mine = M.voices || [], ids = new Set(mine.map((v) => v.id));
  const preList = (C.provider_presets && C.provider_presets[tab]) || (tab === 'minimax' ? (C.presets || []) : []);
  const all = [...mine.map((v) => ({ ...v, mine: true })), ...preList.filter((v) => !ids.has(v.id))];
  const sampleKey = (vid) => (tab === 'minimax' ? '' : tab + '_') + vid.replace(/[^\w.\-()]+/g, '_');
  const keyRow = (site, k, url, has, opts = {}) => `<div class="mdkey"><div class="mdkey-h">${opts.chkKey ? `<label class="mdsite-chk" title="勾选后在项目中搜索视频素材时会调用 ${site}"><input type="checkbox" data-msite="${opts.chkKey}" ${opts.checked ? 'checked' : ''}><b>${site}</b></label>` : `<b>${site}</b>`}${opts.tag ? `<span class="mdkey-tag">${esc(opts.tag)}</span>` : ''}<span class="aikey ${has ? 'ok' : 'no'}">${has ? `✓ 有 Key（${esc(has)}）` : '✗ 还没有 Key'}</span>
      <a href="${url}" target="_blank">去申请 Key</a><span style="flex:1"></span><button class="btn sm" data-mdtest="${site}">测试连接</button></div>
    <input type="password" data-mk="${k}" placeholder="${has ? '已有，留空不改；填 - 清掉' : '粘贴 ' + site + ' API Key'}"><div class="mdres" id="mdt-${site}"></div></div>`;
  const hasAnyKey = (id) => id === 'edge' || !!((C[id] || {}).key);
  sec.innerHTML = `<header><h2>素材与配音</h2></header>
    <div class="mdgrid">
      <div class="mdcard"><h3>素材站</h3>
        ${keyRow('Pexels', 'pexels_key', 'https://www.pexels.com/api/', C.pexels, { chkKey: 'pexels_enabled', checked: C.pexels_enabled !== false, tag: '视频' })}
        ${keyRow('Pixabay', 'pixabay_key', 'https://pixabay.com/api/docs/', C.pixabay, { chkKey: 'pixabay_enabled', checked: C.pixabay_enabled !== false, tag: '视频' })}
        ${keyRow('Pexafy', 'pexafy_key', 'https://pexafy.com/', C.pexafy, { tag: '免费图片' })}
        <div class="row" style="gap:12px;margin-top:10px">
          <label class="f">素材密度（写导演稿时配几句）<select id="mdDensity">${(C.densities || ['少', '中', '多']).map((d) => `<option ${d === C.density ? 'selected' : ''}>${d}</option>`).join('')}</select></label>
          <label class="f">素材站挑片方式<select id="mdPick"><option value="1" ${C.ai_pick ? 'selected' : ''}>AI 看预览帧挑最贴合的</option><option value="0" ${C.ai_pick ? '' : 'selected'}>用素材站排第一的</option></select></label>
        </div>
        <p class="k">看帧挑片需在 AI 模型中开启，四轨还需在项目中勾选。勾选 Pexels / Pixabay 决定项目里「搜一批」调用哪家视频站（都勾选则两家合并交替展示）；Pexafy 用于项目里的「搜免费图片」。搜索结果缓存 24 小时。</p>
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
        })()}
        ${(() => {
          const AI = C.ai_image || {};
          const hasDirect = !!AI.key;
          const hasEnv = !hasDirect && !!AI.env_key;
          const stTxt = hasDirect ? `✓ 有 Key（${esc(AI.key)}）` : hasEnv ? `✓ 复用 openai.env（${esc(AI.env_key)}）` : '✗ 还没有 Key';
          return `<div class="aiv-box" style="margin-top:12px">
            <div class="mdkey-h" style="margin-bottom:8px"><b>AI 图片生成（B-roll 配图）</b><span class="aikey ${hasDirect || hasEnv ? 'ok' : 'no'}">${stTxt}</span><span style="flex:1"></span><button class="btn sm" data-mdtest="AI 生图">测试连接</button></div>
            <div class="mdkey" style="margin-bottom:8px"><input type="password" id="aiImgKey" placeholder="${hasDirect ? '已有，留空不改；填 - 清掉并回退 openai.env' : hasEnv ? '已自动复用 ~/.opencut/openai.env；填新 Key 可覆盖' : '粘贴生图 API Key（兼容 OpenAI /images/generations）'}"></div>
            <div class="row" style="gap:10px">
              <label class="f" style="flex:1.2">Base URL<input type="text" id="aiImgUrl" value="${esc(AI.base_url || 'https://oraapi.ai/v1')}" placeholder="https://oraapi.ai/v1"></label>
              <label class="f" style="flex:1">模型（Model）<input type="text" id="aiImgModel" value="${esc(AI.model || 'gpt-image-2.5')}" placeholder="如 gpt-image-2.5"></label>
            </div>
            <div class="mdres" id="mdt-AI 生图"></div>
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
      pexafy_key: ($('[data-mk="pexafy_key"]', sec) || {}).value?.trim() || '',
      pexels_enabled: !!($('[data-msite="pexels_enabled"]', sec) || {}).checked,
      pixabay_enabled: !!($('[data-msite="pixabay_enabled"]', sec) || {}).checked,
      density: $('#mdDensity', sec).value,
      ai_pick: $('#mdPick', sec).value === '1',
      tts_provider: nextDef || curDef,
      [tab]: provCfg,
      ai_video: {
        protocol: ($('#avProto', sec) || {}).value || 'openai',
        key: ($('#avKey', sec) || {}).value?.trim() || '',
        base_url: ($('#avUrl', sec) || {}).value?.trim() || '',
        model: ($('#avModel', sec) || {}).value?.trim() || '',
        duration: Number(($('#avDur', sec) || {}).value || 5),
      },
      ai_image: {
        key: ($('#aiImgKey', sec) || {}).value?.trim() || '',
        base_url: ($('#aiImgUrl', sec) || {}).value?.trim() || '',
        model: ($('#aiImgModel', sec) || {}).value?.trim() || '',
      },
    };
  };
  const save = async (msg, nextDef) => { await api('/api/media/config', collect(nextDef)); if (msg) toast(msg); };
  $$('[data-ttstab]', sec).forEach((b) => b.onclick = () => renderMediaSettings(sec, b.dataset.ttstab));
  $('#ttsSetDef', sec).onclick = async () => { try { await save(`已将「${meta.name}」设为默认配音平台`, tab); renderMediaSettings(sec, tab); } catch (e) { toast(e.message, true); } };
  $('#mdSave', sec).onclick = async () => { try { await save('素材与配音设置已保存'); renderMediaSettings(sec, tab); } catch (e) { toast(e.message, true); } };
  $$('[data-msite]', sec).forEach((chk) => chk.onchange = async () => { try { await save('视频素材站选择已保存'); } catch (e) { toast(e.message, true); } });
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
      const okMsg = (site === 'AI 视频' || site === 'AI 生图' || site === 'Pexafy') ? (r.msg || `连通了，找到 ${r.n ?? 0} 条素材`) : `连通了，试搜「city night」找到 ${r.n} 段能用的竖版素材`;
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
    try { await save('音色已删掉'); renderMediaSettings(sec, tab); } catch (e) { toast(e.message, true); }
  });
}

// ---------- 动效工坊抽屉（素材库版式 + AI 自由写 HTML 动画 + 存为素材库版式） ----------
window.openCraft = function (pid, row, running) {
  if (!row || !row.id) return;
  const lid = row.id;
  let mode = (row.m_mode === 'custom_html' || row.m_layout === 'custom-html') ? 'custom_html' : 'template';
  let lastDraft = null;
  const layouts = ((window.LIB && window.LIB.layouts) || []).filter((x) => x && x.name);
  const layoutOpts = '<option value="">让 AI 自动挑选最合适的版式</option>' + layouts.map((l) =>
    `<option value="${esc(l.name)}" ${l.name === row.m_layout ? 'selected' : ''}>${esc(l.label || l.name)}（${esc(l.name)}）${l.custom ? ' · 自定义' : ''}</option>`
  ).join('');

  const box = modal(`
    <div class="craft-hd">
      <div>
        <h2>✨ 动效工坊 · ${esc(lid)}</h2>
        <p class="craft-sub">既可调用素材库版式，也可让 AI 自由编写独立 HTML + GSAP 动画并实时预览</p>
      </div>
      <button type="button" class="btn sm ghost" id="crClose">✕</button>
    </div>
    ${row.text ? `<div class="craft-line"><span class="od-mark">本句口播</span><span>${esc(row.text)}</span></div>` : ''}
    <div class="craft-mode" id="crMode">
      <button type="button" data-cm="template" class="${mode === 'template' ? 'on' : ''}">📚 素材库版式</button>
      <button type="button" data-cm="custom_html" class="${mode === 'custom_html' ? 'on' : ''}">✨ AI 自由写 HTML 动画</button>
    </div>
    <div class="craft-tpl-row" id="crTplRow" ${mode === 'custom_html' ? 'hidden' : ''}>
      <label class="f">指定版式（可选）<select id="crLayout">${layoutOpts}</select></label>
    </div>
    <label class="f" style="margin-top:10px">
      <span id="crPromptLbl">${mode === 'custom_html' ? '描述想要的 HTML 动效、图形结构、节奏或配色' : '动效提示词 / 画面要求（可选）'}</span>
      <textarea id="crPrompt" rows="3" placeholder="${mode === 'custom_html' ? '例如：做成科技感数据爆发卡片，中间大号数字从 0 弹跳滚到 300%，四周带 SVG 发光圆环与底部三枚标签依次滑入' : '例如：突出核心数字对比，简洁明了'}">${esc(row.m_prompt || '')}</textarea>
    </label>
    <div class="craft-acts">
      <button type="button" class="btn primary" id="crGen" ${running ? 'disabled' : ''}>${mode === 'custom_html' ? '✨ AI 编写 HTML 并渲染预览' : '▶ 生成预览'}</button>
      <button type="button" class="btn" id="crApply" disabled>✓ 采纳这版动效</button>
      <button type="button" class="btn ghost" id="crSaveLib" hidden>📦 存为素材库版式</button>
      <span class="craft-status" id="crStatus"></span>
    </div>
    <div class="craft-prev" id="crPrev">
      ${row.clip && row.motion ? `<div class="craft-prev-lbl">当前已生效的动效（${esc(row.m_layout === 'custom-html' ? 'AI 自由 HTML 动效' : (row.m_layout || '动效'))}）</div><video src="${esc(row.clip)}" controls loop muted playsinline></video>` : '<div class="craft-prev-empty">点击上方「生成预览」查看渲染效果，满意后再采纳</div>'}
    </div>
    <details class="craft-code" id="crCodeWrap" hidden><summary>查看 AI 生成的 HTML 源码</summary><pre id="crCode"></pre></details>
  `);
  box.style.width = 'min(740px, 95vw)';

  const setStatus = (msg, isErr) => {
    const el = $('#crStatus', box);
    if (!el) return;
    el.textContent = msg || '';
    el.className = 'craft-status' + (isErr ? ' err' : '');
  };
  const syncModeUI = () => {
    $$('#crMode button', box).forEach((b) => b.classList.toggle('on', b.dataset.cm === mode));
    $('#crTplRow', box).hidden = mode === 'custom_html';
    $('#crPromptLbl', box).textContent = mode === 'custom_html' ? '描述想要的 HTML 动效、图形结构、节奏或配色' : '动效提示词 / 画面要求（可选）';
    $('#crGen', box).textContent = mode === 'custom_html' ? '✨ AI 编写 HTML 并渲染预览' : '▶ 生成预览';
    if ($('#crSaveLib', box)) $('#crSaveLib', box).hidden = !(lastDraft && lastDraft.mode === 'custom_html');
  };
  $('#crClose', box).onclick = closeModal;
  $$('#crMode button', box).forEach((b) => b.onclick = () => { mode = b.dataset.cm; syncModeUI(); });

  $('#crGen', box).onclick = async () => {
    const btn = $('#crGen', box);
    const promptTxt = ($('#crPrompt', box).value || '').trim();
    const layoutVal = ($('#crLayout', box)?.value || '').trim();
    btn.disabled = true;
    $('#crApply', box).disabled = true;
    setStatus(mode === 'custom_html' ? 'AI 正在写 HTML 动画并渲染预览（按设置执行三帧自检）…' : '正在渲染动效预览…');
    try {
      const payload = mode === 'custom_html'
        ? { id: lid, mode: 'custom_html', prompt: promptTxt }
        : { id: lid, mode: 'template', layout: layoutVal, prompt: promptTxt };
      const r = await api(`/api/projects/${encodeURIComponent(pid)}/motion-craft`, payload);
      lastDraft = r;
      const chk = r.check;
      const chkBadge = chk
        ? (chk.ok == null ? `<span class="craft-chk">${esc((chk.issues || []).join(' · ') || '未检查')}</span>` : chk.ok ? '<span class="craft-chk ok">✓ 3 帧视觉自检通过</span>' : `<span class="craft-chk warn">⚠ 自检提示：${esc((chk.issues || []).join('；') || '建议微调提示词重试')}</span>`)
        : '';
      const vUrl = r.preview + (r.preview.includes('?') ? '&' : '?') + 't=' + Date.now();
      $('#crPrev', box).innerHTML = `
        <div class="craft-prev-lbl"><span>预览：${esc(r.mode === 'custom_html' ? (r.summary || 'AI 自由 HTML 动效') : r.layout)}（${r.need || ''}s）</span>${chkBadge}</div>
        <video src="${esc(vUrl)}" controls autoplay loop muted playsinline></video>`;
      if (r.mode === 'custom_html' && r.html) {
        $('#crCodeWrap', box).hidden = false;
        $('#crCode', box).textContent = r.html;
        $('#crSaveLib', box).hidden = false;
      } else {
        $('#crCodeWrap', box).hidden = true;
        $('#crSaveLib', box).hidden = true;
      }
      $('#crApply', box).disabled = false;
      setStatus('预览已就绪，满意请点「采纳这版动效」');
    } catch (ex) {
      setStatus('生成失败：' + ex.message, true);
      toast('动效生成失败：' + ex.message, true);
    } finally {
      btn.disabled = false;
    }
  };

  $('#crApply', box).onclick = async () => {
    const btn = $('#crApply', box);
    btn.disabled = true;
    setStatus('正在采纳并写入时间线…');
    try {
      await api(`/api/projects/${encodeURIComponent(pid)}/motion-craft`, { id: lid, apply: true });
      toast(`${lid} 已采纳新动效，点「按现在的选择重新剪」合成进预览`);
      closeModal();
      if (typeof LAST !== 'undefined') LAST = '';
      if (typeof renderProject === 'function') renderProject();
    } catch (ex) {
      setStatus('采纳失败：' + ex.message, true);
      toast(ex.message, true);
      btn.disabled = false;
    }
  };

  $('#crSaveLib', box).onclick = async () => {
    if (!lastDraft || !lastDraft.html) return;
    const fields = await odForm('存为动效版式', '保存后，其他项目也能从素材库选用这个版式。', '存入素材库', [
      {key:'label', label:'中文名称', value:`AI 动效·${lid}`},
      {key:'slug', label:'英文 ID（可选）', placeholder:'小写字母、数字或连字符，留空自动生成'}
    ]);
    if (!fields) return;
    const {label, slug} = fields;
    const btn = $('#crSaveLib', box);
    btn.disabled = true;
    try {
      const r = await api(`/api/projects/${encodeURIComponent(pid)}/motion-craft`, {
        id: lid, act: 'save_to_library', label: label.trim() || `AI 动效·${lid}`, name: slug.trim(), html: lastDraft.html
      });
      toast(r.msg || '已存入素材库版式');
      if (typeof refreshLib === 'function') refreshLib(false).catch(() => {});
    } catch (ex) {
      toast('入库失败：' + ex.message, true);
    } finally {
      btn.disabled = false;
    }
  };
};
