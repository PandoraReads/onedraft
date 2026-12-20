// 12-11 素材站 B-roll + MiniMax 配音：设置页「素材与配音」、项目页「获取更多素材（B-roll）」面板
const BRS = { pid: null, all: false, data: null, busy: '' };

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

// ---------- 项目页 → 获取更多素材（B-roll）面板 ----------
async function brollMount(pid, D, running) {
  const host = $('#brollHost'); if (!host) return;
  if (!D.script) { host.innerHTML = ''; return; }
  BRS.aspect = (D.project || {}).aspect || '9x16';
  if (BRS.pid !== pid) { BRS.pid = pid; BRS.data = null; BRS.all = false; BRS.msg = null; }
  window.PRAW = ((D.files || {}).raw || []).map((f) => (typeof f === 'string' ? f : f.name)).filter((f) => /\.(mp4|mov|m4v|webm)$/i.test(f || ''));
  if (BRS.data) brollDraw(pid, running);
  try { BRS.data = await api(`/api/projects/${encodeURIComponent(pid)}/broll`); window.BRSX = BRS.data; if (window.tlFxDraw) window.tlFxDraw(pid, BRS.data); } catch (e) { host.innerHTML = `<div class="card"><div class="banner err big">素材面板读不出来：${esc(e.message)}（工作台后台可能是旧版本，重启一次「启动 OneDraft」）</div></div>`; return; }
  if ($('#brollHost')) brollDraw(pid, running);
}

function brollDraw(pid, running) {
  const host = $('#brollHost'), B = BRS.data; if (!host || !B) return;
  const rows = B.rows.filter((r) => BRS.all || r.broll), nB = B.rows.filter((r) => r.broll && !r.off).length;
  const picked = B.rows.filter((r) => r.broll && !r.off && (r.clip || r.pick || r.local || r.motion)).length;
  const thumb = (c) => c && c.thumb ? `<img src="${esc(c.thumb)}" alt="" loading="lazy" onerror="this.remove()">` : '';
  const moreBtn = (items) => `<details class="br-more"><summary title="更多操作">⋯</summary><div class="br-menu">${items}</div></details>`;
  const row = (r) => {
    if (!r.broll) return `<div class="br-row br-plain"><div class="br-id">${esc(r.id)}</div><div class="br-txt">${esc(r.text)}<small>现在是${r.type === 'layout' ? '版式' : r.type === 'screen' ? '录屏' : '出镜'}画面</small></div>
      <div class="br-addq"><input type="text" placeholder="想要什么画面（中英文都行）" data-addq="${esc(r.id)}"><button class="btn sm" data-bract="add" data-id="${esc(r.id)}" ${running ? 'disabled' : ''}>改成素材</button></div></div>`;
    const cur = r.local ? `<div class="br-cur br-local"><span>本地文件</span><b>${esc(r.local)}</b></div>`
      : r.clip ? `<div class="br-cur"><video src="${esc(r.clip)}" muted loop playsinline preload="metadata"></video>${r.motion ? '<span class="br-src">AI 动效</span>' : r.pick ? `<span class="br-src">${esc(r.pick.site)} · ${esc(r.pick.author || '')}</span>` : ''}</div>`
      : r.motion ? `<div class="br-cur br-local"><span>AI 动效</span><b>${esc(r.m_layout || '还没渲染，点「按现在的选择重新剪」')}</b></div>`
      : r.pick ? `<div class="br-cur">${thumb(r.pick)}<span class="br-src">${esc(r.pick.site)} · ${esc(r.pick.author || '')}</span><span class="br-tag">还没剪进去</span></div>`
      : `<div class="br-cur br-empty"><span>还没配</span></div>`;
    return `<div class="br-row ${r.off ? 'off' : ''}" data-row="${esc(r.id)}">
      <div class="br-id">${esc(r.id)}${r.need ? `<small>${r.need} 秒</small>` : ''}</div>
      ${cur}
      <div class="br-main">
        <div class="br-txt">${esc(r.text)}${r.m_why && !r.off ? `<small>${esc(r.m_why)}</small>` : r.why && !r.off ? `<small>挑选理由：${esc(r.why)}</small>` : ''}</div>
        ${r.err && !r.off ? `<div class="banner warn big">${esc(r.err)}</div>` : ''}
        ${r.off ? `<div class="banner info big">这句先不用素材，显示口播画面</div>` : ''}
        <div class="br-q"><input type="text" value="${esc(r.query)}" data-q="${esc(r.id)}" placeholder="英文搜索词，比如 person typing laptop night"><button class="btn sm" data-bract="search" data-id="${esc(r.id)}">搜一批</button></div>
        ${(r.cands || []).length ? `<div class="br-cands">${r.cands.map((c) => `<button class="br-cand ${r.pick && r.pick.id === c.id ? 'on' : ''}" data-cand="${esc(c.id)}" data-id="${esc(r.id)}" data-url="${esc(c.url)}" title="${esc(c.site)} · ${esc(c.author || '')} · ${Math.round(c.dur)} 秒">${thumb(c)}<span>${Math.round(c.dur)}″</span></button>`).join('')}</div>` : ''}
        <div class="br-acts">
          ${r.off ? `<button class="btn sm" data-bract="on" data-id="${esc(r.id)}">恢复素材</button>`
            : (r.motion || r.m_layout ? `<button class="btn sm primary" data-craft="${esc(r.id)}" title="改提示词 / 指定版式，渲染预览，满意再采纳">重新生成动效</button><button class="btn sm ghost" data-bract="auto" data-id="${esc(r.id)}">换回素材</button>`
              : `<button class="btn sm ghost" data-bract="motion" data-id="${esc(r.id)}" title="AI 选一个版式，把这句的内容做成动态图文画面">用动效</button><button class="btn sm ghost" data-bract="auto" data-id="${esc(r.id)}">重新挑</button>`)}
          ${r.off ? '' : moreBtn(`<button class="btn sm ghost" data-bract="off" data-id="${esc(r.id)}">这句不要素材</button><label class="br-morefile">用本地文件<select class="br-localsel" data-id="${esc(r.id)}"><option value="">选文件…</option>${(window.PRAW || []).map((f) => `<option ${f === r.local ? 'selected' : ''}>${esc(f)}</option>`).join('')}</select></label><button class="btn sm ghost" data-bract="remove" data-id="${esc(r.id)}">改回原来的画面</button>`)}
        </div>
      </div></div>`;
  };
  host.innerHTML = `<div class="card brcard" data-aspect="${BRS.aspect}">
    <div class="flowhead"><h3><span class="n">✦</span>获取更多素材（B-roll）</h3>
      <span class="k">${nB ? `${nB} 句配素材，已选好 ${picked} 句` : '导演稿里还没有配素材的句子'}${B.tts ? ' · 配音模式下出镜句会自动补素材' : ''}</span><span style="flex:1"></span>
      <label class="br-all"><input type="checkbox" id="brAll" ${BRS.all ? 'checked' : ''}> 显示全部句子</label>
      <button class="btn" id="brAi" ${running ? 'disabled' : ''} title="AI 读一遍导演稿，从出镜句里挑适合配空镜的几句，写好搜索词">AI 帮我挑句子</button>
      <button class="btn primary" id="brRun" ${running || !nB ? 'disabled' : ''}>${picked < nB ? '搜素材并剪进去' : '按现在的选择重新剪'}</button></div>
    ${!B.ready ? `<div class="banner warn big">还没填素材站 Key：到「常用设置 → 素材与配音」里填 Pexels 或 Pixabay 的 Key，填好就能搜。</div>` : ''}
    ${BRS.msg ? `<div class="banner ${BRS.msg[0]} big">${BRS.msg[1]}</div>` : ''}
    ${rows.length ? `<div class="br-list">${rows.map(row).join('')}</div>` : `<div class="br-none">这份导演稿还没有素材句。点右上角「AI 帮我挑句子」，或勾上「显示全部句子」自己点「改成素材」。改动会同步回草稿的导演稿。</div>`}
    ${B.credits.length ? `<details class="br-cred"><summary>素材来源（${B.credits.length}）</summary><ul>${B.credits.map((c) => `<li>${esc(c.site)} · ${esc(c.author)} · <a href="${esc(c.page)}" target="_blank">${esc(c.page)}</a></li>`).join('')}</ul>
      <button class="btn sm" id="brCopy">复制来源清单</button></details>` : ''}
  </div>`;
  const act = async (b, btn) => {
    if (btn && btn.tagName === 'BUTTON') { btn.disabled = true; btn.textContent = b.act === 'ai_pick' ? 'AI 在读导演稿…' : b.act === 'search' || b.act === 'add' ? '搜索中…' : '处理中…'; }
    try {
      const r = await api(`/api/projects/${encodeURIComponent(pid)}/broll`, b); BRS.data = r;
      const sync = r.synced ? '，也同步到了草稿的导演稿' : r.synced_err ? `（同步草稿没成功：${esc(r.synced_err)}）` : '';
      BRS.msg = b.act === 'pick' || b.act === 'local' ? ['ok', `${esc(b.id)} 换好了，点右上角「按现在的选择重新剪」生效`]
        : b.act === 'motion' ? ['ok', `${esc(b.id)} 改成 AI 动效了，点右上角「按现在的选择重新剪」生效`]
        : b.act === 'ai_pick' ? ['ok', `AI 挑了 ${esc((r.changed || []).join('、'))}，搜索词写好了${sync}。看一眼候选，没问题就点「搜素材并剪进去」`]
        : b.act === 'add' ? ['ok', `${esc(b.id)} 改成素材了${sync}`] : b.act === 'remove' ? ['ok', `${esc(b.id)} 改回原来的画面了${sync}`] : null;
    }
    catch (e) { BRS.msg = ['err', esc(e.message)]; }
    brollDraw(pid, running);
  };
  $$('[data-bract]', host).forEach((b) => b.onclick = () => {
    const id = b.dataset.id, a = b.dataset.bract;
    if (a === 'search') return act({ id, act: 'search', query: $(`[data-q="${id}"]`, host).value.trim() }, b);
    if (a === 'add') return act({ id, act: 'add', query: $(`[data-addq="${id}"]`, host).value.trim() }, b);
    act({ id, act: a }, b);
  });
  $$('.br-cand', host).forEach((c) => {
    c.onclick = () => act({ id: c.dataset.id, act: 'pick', cand: c.dataset.cand }, c);
    c.onmouseenter = () => { if ($('video', c)) return; const v = document.createElement('video'); v.src = c.dataset.url; v.muted = true; v.loop = true; v.playsInline = true; v.autoplay = true; c.appendChild(v); };
    c.onmouseleave = () => { const v = $('video', c); if (v) v.remove(); };
  });
  $$('.br-cur video', host).forEach((v) => { v.onmouseenter = () => v.play(); v.onmouseleave = () => v.pause(); });
  $$('.br-localsel', host).forEach((s) => s.onchange = () => s.value && act({ id: s.dataset.id, act: 'local', file: s.value }));
  $$('.br-more', host).forEach((d) => d.addEventListener('toggle', () => { if (d.open) $$('.br-more', host).forEach((o) => { if (o !== d) o.open = false; }); }));
  const ab = $('#brAi', host); if (ab) ab.onclick = () => act({ act: 'ai_pick' }, ab);
  $('#brAll', host).onchange = (e) => { BRS.all = e.target.checked; brollDraw(pid, running); };
  const run = $('#brRun', host);
  if (run) run.onclick = async () => { run.disabled = true; const r = await api(`/api/projects/${encodeURIComponent(pid)}/run`, { stages: ['broll', 'timeline', 'preview'] }); if (!r.ok) toast(r.msg, true); BRS.msg = null; LAST = ''; renderProject(); };
  const cp = $('#brCopy', host);
  if (cp) cp.onclick = () => { navigator.clipboard.writeText('视频素材来源：\n' + B.credits.map((c) => `${c.site} · ${c.author} · ${c.page}`).join('\n')); cp.textContent = '已复制'; };
  if (window.tlFxDraw) window.tlFxDraw(pid, BRS.data);   // 12-20 面板变化联动时间线画布
  // 12-18 动效工坊：单句精修——改提示词 / 指定版式 → 渲染预览 → 满意再采纳
  $$('[data-craft]', host).forEach((btn) => btn.onclick = () => {
    const r = B.rows.find((x) => x.id === btn.dataset.craft); if (!r) return;
    openCraft(pid, r, running);
  });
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
    <div class="craft-btns"><button class="btn primary" id="cGo">渲染预览</button><button class="btn" id="cApply" disabled title="满意这版再采纳；采纳后点面板右上角「按现在的选择重新剪」生效">采纳这版</button><span class="k" id="cMsg"></span></div>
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
      const runBtn = $('#brRun'); if (runBtn && !runBtn.disabled) runBtn.click();   // 采纳后自动重跑 时间线→预览
    } catch (e) { msg(e.message, true); $('#cApply').disabled = false; }
  };
}

window.openCraft = openCraft;   // 12-20 时间线详情栏也要开工坊抽屉
