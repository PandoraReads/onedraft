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

async function renderMediaSettings(sec) {
  let C;
  try { C = await api('/api/media/config'); window.MEDIA = C; }
  catch (e) { sec.innerHTML = `<header><h2>素材与配音</h2></header><div class="banner err big">读不到素材与配音设置：${esc(e.message)}。关掉终端窗口重新双击「启动 OneDraft」。</div>`; return; }
  const M = C.minimax || {}, mine = M.voices || [], ids = new Set(mine.map((v) => v.id)), I = C.image || {};
  const all = [...mine.map((v) => ({ ...v, mine: true })), ...(C.presets || []).filter((v) => !ids.has(v.id))];
  const keyRow = (site, k, url, has) => `<div class="mdkey"><div class="mdkey-h"><b>${site}</b><span class="aikey ${has ? 'ok' : 'no'}">${has ? `✓ 有 Key（${esc(has)}）` : '✗ 还没有 Key'}</span>
      <a href="${url}" target="_blank">去申请 Key</a><span style="flex:1"></span><button class="btn sm" data-mdtest="${site}">测试连接</button></div>
    <input type="password" data-mk="${k}" placeholder="${has ? '已有，留空不改；填 - 清掉' : '粘贴 ' + site + ' API Key'}"><div class="mdres" id="mdt-${site}"></div></div>`;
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
        <p class="k">免费额度：Pexels 每小时 200 次、每月 2 万次；Pixabay 每分钟 100 次，搜索结果缓存 24 小时。一条视频大约搜 10 次。</p></div>
      <div class="mdcard"><h3>MiniMax 配音</h3>
        <div class="mdkey"><div class="mdkey-h"><b>API Key</b><span class="aikey ${M.key ? 'ok' : 'no'}">${M.key ? `✓ 有 Key（${esc(M.key)}）` : '✗ 还没有 Key'}</span><a href="https://platform.minimaxi.com/user-center/basic-information/interface-key" target="_blank">去开放平台拿 Key</a></div>
          <input type="password" id="mmKey" placeholder="${M.key ? '已有，留空不改；填 - 清掉' : '粘贴 MiniMax API Key'}"></div>
        <div class="row" style="gap:12px"><label class="f">模型<input type="text" id="mmModel" value="${esc(M.model || 'speech-2.8-hd')}"></label>
          <label class="f">接口地址<input type="text" id="mmUrl" value="${esc(M.base_url || '')}"></label></div>
        <p class="k" style="margin:10px 0 6px">先试听，再选一个默认音色。只调用 MiniMax 的语音合成接口，按你的套餐计费；试听一次约 40 字。</p>
        <div class="mdvoices">${all.map((v) => `<div class="mdv ${v.id === M.default_voice ? 'on' : ''}" data-v="${esc(v.id)}">
            <label class="mdv-def" title="设为默认音色"><input type="radio" name="mdDef" value="${esc(v.id)}" ${v.id === M.default_voice ? 'checked' : ''}></label>
            <div class="mdv-t"><b>${esc(v.name || v.id)}</b><small>${esc(v.note || '')}${v.mine ? ' · 我加的' : ''} · ${esc(v.id)}</small></div>
            ${C.samples && C.samples[v.id.replace(/[^\w.\-()]+/g, '_')] ? `<audio src="${C.samples[v.id.replace(/[^\w.\-()]+/g, '_')]}" preload="none"></audio>` : ''}
            <button class="btn sm" data-sample="${esc(v.id)}">${C.samples && C.samples[v.id.replace(/[^\w.\-()]+/g, '_')] ? '▶ 播放' : '生成试听'}</button>
            ${v.mine ? `<button class="btn sm ghost" data-delv="${esc(v.id)}">删掉</button>` : ''}</div>`).join('')}</div>
        <div class="mdadd"><input type="text" id="mdNewId" placeholder="自己的复刻音色 ID"><input type="text" id="mdNewName" placeholder="叫法，比如「我自己」"><button class="btn sm" id="mdAddV">加进来</button></div>
        <div class="mdres" id="mdVoiceMsg"></div></div>
      <div class="mdcard"><h3>AI 封面（生图接口）</h3>
        <div class="mdkey"><div class="mdkey-h"><b>API Key</b><span class="aikey ${I.key ? 'ok' : 'no'}">${I.key ? `✓ 有 Key（${esc(I.key)}）` : '✗ 还没有 Key'}</span></div>
          <input type="password" id="imKey" placeholder="${I.key ? '已有，留空不改；填 - 清掉' : '粘贴生图接口的 API Key'}"></div>
        <div class="row" style="gap:12px"><label class="f">模型<input type="text" id="imModel" value="${esc(I.model || 'gpt-image-1')}"></label>
          <label class="f">接口地址<input type="text" id="imUrl" value="${esc(I.base_url || '')}"></label></div>
        <p class="k" style="margin:10px 0 6px">草稿页「生成封面」用：OpenAI 兼容的 /images/generations（OpenAI 官方，或任何兼容的服务）。每张封面调用一次，按你的接口计费；不配不影响其余功能，HTML 模板封面也不需要它。</p></div>
    </div>
    <div class="row" style="margin-top:12px"><button class="btn primary" id="mdSave">保存素材与配音设置</button></div>`;
  const collect = () => ({
    pexels_key: $('[data-mk="pexels_key"]', sec).value.trim(), pixabay_key: $('[data-mk="pixabay_key"]', sec).value.trim(),
    density: $('#mdDensity', sec).value, ai_pick: $('#mdPick', sec).value === '1',
    minimax: { key: $('#mmKey', sec).value.trim(), model: $('#mmModel', sec).value.trim(), base_url: $('#mmUrl', sec).value.trim(),
      default_voice: ($('[name="mdDef"]:checked', sec) || {}).value || '', voices: mine },
    image: { key: $('#imKey', sec).value.trim(), model: $('#imModel', sec).value.trim(), base_url: $('#imUrl', sec).value.trim() },
  });
  const save = async (msg) => { await api('/api/media/config', collect()); if (msg) toast(msg); };
  $('#mdSave', sec).onclick = async () => { try { await save('素材与配音设置已保存'); renderMediaSettings(sec); } catch (e) { toast(e.message, true); } };
  $$('[data-mdtest]', sec).forEach((b) => b.onclick = async () => {
    const box = $('#mdt-' + b.dataset.mdtest, sec); b.disabled = true; b.textContent = '测试中…';
    try { await save(); const r = await api('/api/media/test', { site: b.dataset.mdtest }); box.innerHTML = `<div class="banner ok big">连通了，试搜「city night」找到 ${r.n} 段能用的竖版素材</div>`; }
    catch (e) { box.innerHTML = `<div class="banner err big">${esc(e.message)}</div>`; }
    b.disabled = false; b.textContent = '测试连接';
  });
  $$('[name="mdDef"]', sec).forEach((r) => r.onchange = async () => { $$('.mdv', sec).forEach((x) => x.classList.toggle('on', x.dataset.v === r.value)); try { await save(); $('#mdVoiceMsg', sec).innerHTML = `<div class="banner ok big">默认音色改成了「${esc((all.find((v) => v.id === r.value) || {}).name || r.value)}」</div>`; } catch (e) { toast(e.message, true); } });
  $$('[data-sample]', sec).forEach((b) => b.onclick = async () => {
    const row = b.closest('.mdv'), au = $('audio', row);
    if (au && b.textContent.includes('播放')) { $$('audio', sec).forEach((x) => x !== au && x.pause()); au.currentTime = 0; au.play(); return; }
    b.disabled = true; b.textContent = '生成中…';
    try {
      await save(); const r = await api('/api/media/voice-sample', { voice: b.dataset.sample });
      const a = document.createElement('audio'); a.src = r.url; row.insertBefore(a, b); b.textContent = '▶ 播放'; $$('audio', sec).forEach((x) => x !== a && x.pause()); a.play();
    } catch (e) { $('#mdVoiceMsg', sec).innerHTML = `<div class="banner err big">试听没生成：${esc(e.message)}</div>`; b.textContent = '生成试听'; }
    b.disabled = false;
  });
  $$('[data-delv]', sec).forEach((b) => b.onclick = async () => { mine.splice(mine.findIndex((v) => v.id === b.dataset.delv), 1); try { await save(); renderMediaSettings(sec); } catch (e) { toast(e.message, true); } });
  $('#mdAddV', sec).onclick = async () => {
    const id = $('#mdNewId', sec).value.trim(); if (!id) return;
    mine.push({ id, name: $('#mdNewName', sec).value.trim() || id, note: '' }); try { await save(); renderMediaSettings(sec); } catch (e) { toast(e.message, true); }
  };
}

function closeCraft() { const m = document.getElementById('craftMask'); if (m) m.remove(); }

async function openCraft(pid, r, running) {
  closeCraft();
  const layouts = (typeof LIB !== 'undefined' && LIB && LIB.layouts || []).map((x) => x.name);
  const mask = document.createElement('div');
  mask.id = 'craftMask'; mask.className = 'craft-mask';
  mask.innerHTML = `<div class="craft-sheet">
    <div class="craft-head"><b>动效工坊 · ${esc(r.id)}</b><span>${esc((r.text || '').slice(0, 40))}${(r.text || '').length > 40 ? '…' : ''} · 约 ${r.need || '?'} 秒</span><button class="btn sm ghost" id="cClose">✕</button></div>
    <label class="f">想要什么画面（提示词，留给 AI 的要求；留空 = 只按这句内容配）<textarea id="cPrompt" rows="2" placeholder="例如：大字金句居中，突出「确定性」三个字；或：三步流程，第一步高亮">${esc(r.m_prompt || '')}</textarea></label>
    <label class="f">版式（留空 = 让 AI 从 180 个里挑）<select id="cLayout"><option value="">让 AI 选</option>${layouts.map((n) => `<option ${n === r.m_layout ? 'selected' : ''}>${esc(n)}</option>`).join('')}</select></label>
    <div class="craft-btns"><button class="btn primary" id="cGo">渲染预览</button><button class="btn" id="cApply" disabled title="满意这版再采纳；采纳后自动重新剪进成片">采纳这版</button><span class="k" id="cMsg"></span></div>
    <div class="craft-prev" id="cPrev"><div class="craft-empty">点「渲染预览」看效果——预览不影响成片，满意才采纳。</div></div>
  </div>`;
  document.body.appendChild(mask);
  mask.onclick = (e) => { if (e.target === mask) closeCraft(); };
  $('#cClose').onclick = closeCraft;
  const msg = (t, bad) => { const el = $('#cMsg'); el.style.color = bad ? 'var(--err, #e5484d)' : 'var(--soft)'; el.textContent = t; };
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
