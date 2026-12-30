// OneDraft 工作台 · 草稿页：选题 → 创作中 → 待发布 → 已发布
const DSTATE = { stage: '全部', open: {}, view: (() => { try { return localStorage.getItem('od-drafts-view') || 'card'; } catch (e) { return 'card'; } })() };
let DRAFTS = null;
const ASPECT_TXT = { '9x16': '竖版 9:16', '16x9': '横版 16:9', '3x4': '竖版 3:4', '1x1': '方版 1:1' };
const STAGE_CLS = { '选题': 's0', '创作中': 's1', '待发布': 's2', '已发布': 's3' };

function closeDraftStage(except) {
  const cover = document.querySelector('.dcov.stage-open');
  if (!cover || (except && cover.contains(except) && except.closest('[data-stage], .draft-stage-options'))) return;
  cover.classList.remove('stage-open');
  cover.querySelector('.draft-stage-options').hidden = true;
  cover.querySelector('[data-stage]').setAttribute('aria-expanded', 'false');
}

document.addEventListener('pointerdown', event => closeDraftStage(event.target));
document.addEventListener('focusin', event => closeDraftStage(event.target));

// 按卡片实际高度分配网格行，保留草稿顺序和键盘焦点。
const draftCardSizes = new ResizeObserver(entries => {
  for (const entry of entries) {
    const card = entry.target;
    const height = entry.borderBoxSize?.[0]?.blockSize ?? card.getBoundingClientRect().height;
    if (!height || !card.isConnected) continue;
    card.style.gridRowEnd = 'span ' + Math.ceil((height + 16) / 2);
    card.parentElement.classList.add('measured');
  }
});

async function renderDrafts() {
  const body = $('#draftBody');
  try { DRAFTS = await api('/api/drafts'); } catch (e) { draftCardSizes.disconnect(); body.innerHTML = `<div class="banner err big">草稿读不出来：${esc(e.message)}。如果刚更新过工作台，请关掉「启动 OneDraft」的终端窗口再双击打开。</div>`; return; }
  const cards = DRAFTS.cards, live = cards.filter((c) => !c.archived), arch = cards.filter((c) => c.archived);
  const cnt = (s) => live.filter((c) => c.stage === s).length;
  const shown = DSTATE.stage === '已归档' ? arch.slice() : DSTATE.stage === '全部' ? live.slice() : live.filter((c) => c.stage === DSTATE.stage);
  const order = { '选题': 0, '创作中': 1, '待发布': 2, '已发布': 3 };
  if (DSTATE.stage === '全部') shown.sort((a, b) => order[a.stage] - order[b.stage] || b.updated - a.updated);

  const EDIT = {};
  const fieldRow = (f, key, cid, sec, field) => { EDIT[key] = { cid, sec, field: field || f.k, v: f.v };
    return `<div class="pf" data-pf="${esc(key)}"><div class="pfh"><b>${esc(f.k)}</b><span><button class="btn sm ghost" data-edit="${esc(key)}">✎ 改</button> <button class="btn sm cpy" data-copy="${esc(key)}">复制</button></span></div><pre class="pfv">${esc(f.v)}</pre></div>`; };
  const COPY = {};
  const pubBlock = (c) => {
    if (!c.publish.length) return `<div class="banner warn">还没有发布文案。点卡片上的「✍️ 写稿」→ ③ 发布文案，一键生成。</div>`;
    const plats = c.publish.filter((s) => s.platform), other = c.publish.filter((s) => !s.platform);
    const cur = DSTATE.open[c.id] && plats.some((s) => s.name === DSTATE.open[c.id]) ? DSTATE.open[c.id] : (plats[0] || {}).name;
    const sec = plats.find((s) => s.name === cur);
    return `${plats.length ? `<div class="seg ptabs">${plats.map((s) => `<button data-pt="${esc(c.id)}" data-pn="${esc(s.name)}" class="${s.name === cur ? 'on' : ''}">${esc(s.platform)}</button>`).join('')}</div>` : ''}
      ${sec ? sec.fields.map((f, i) => { const k = `${c.id}|${sec.name}|${i}`; COPY[k] = f.v; return fieldRow(f, k, c.id, sec.name); }).join('') : ''}
      ${other.length ? `<details class="pother"><summary>其他（${other.map((s) => esc(s.name)).join('、')}）</summary>${other.map((s) => s.fields.map((f, i) => { const k = `${c.id}|${s.name}|${i}`; COPY[k] = f.v; return fieldRow({ k: s.name + ' · ' + f.k, v: f.v }, k, c.id, s.name, f.k); }).join('')).join('')}</details>` : ''}
      ${c.pub_edits ? `<div class="banner info big pfeed">你改过 ${c.pub_edits} 处文案（口播稿 / 发布文案），已经记下来了。<div style="margin-top:8px"><button class="btn primary" data-learn="${esc(c.id)}">🧠 让 AI 现在学习这些修改</button></div></div>` : ''}`;
  };
  const videoBlock = (c) => {
    const real = c.projects.filter((p) => !p.test), ps = real.length ? real : c.projects;
    const rows = [];
    ps.forEach((p) => {
      rows.push(`<div class="vr"><span class="vk">项目</span><a href="#" data-openp="${esc(p.id)}">${esc(p.title)}</a>${p.test ? '<span class="testtag">测试</span>' : ''}</div>`);
      if (p.preview) rows.push(`<div class="vr"><span class="vk">预览视频</span><a href="${p.preview}" target="_blank">打开</a></div>`);
      if (p.draft) rows.push(`<div class="vr"><span class="vk">剪映草稿</span><b>${esc(p.draft)}</b></div>`);
      rows.push(`<div class="vr"><span class="vk">终版视频</span>${p.final ? `<a href="${p.final}" target="_blank">打开</a>` : '<span class="soft">剪映导出后，把文件名带「终版」的 mp4 放进项目文件夹，这里会自动出现</span>'}</div>`);
    });
    if (!ps.length) rows.push(`<div class="vr"><span class="soft">还没有剪辑项目。去「项目」新建项目时选这份文案，视频跑出来后链接会自动出现在这里。</span></div>`);
    const plats = c.platform.length ? c.platform : DRAFTS.platforms.slice(0, 3);
    rows.push(`<div class="links">${plats.map((pl) => `<label class="lk"><span>${esc(pl)} 发布链接</span><input type="text" data-link="${esc(c.id)}" data-pl="${esc(pl)}" value="${esc(c.links[pl] || '')}" placeholder="发布后粘贴链接"></label>`).join('')}</div>`);
    return rows.join('');
  };
  const coverBlock = (c) => {
    const ar = (c.aspect || '').startsWith('16') ? 'h' : 'v';
    const actions = `
      <button type="button" class="stg ${STAGE_CLS[c.stage]}" data-stage="${esc(c.id)}"
        aria-expanded="false" title="切换草稿状态">${esc(c.stage)}</button>
      <div class="draft-stage-options" hidden role="group" aria-label="切换草稿状态">
        ${['', ...DRAFTS.stages].map(stage => `<button type="button" data-value="${esc(stage)}"
          aria-pressed="${(c.stage_manual || '') === stage}">${stage ? esc(stage) : '自动（' + esc(c.stage_auto) + '）'}</button>`).join('')}
      </div>
      <button type="button" class="darch" data-arch="${esc(c.id)}" data-v="${c.archived ? 0 : 1}"
        title="${c.archived ? '还原草稿' : '归档草稿'}" aria-label="${c.archived ? '还原' : '归档'}">${c.archived ? '还原' : odIcon('archive')}</button>`;
    if (c.covers.length) return `<div class="dcov ${ar}"><img src="${esc(c.covers[0])}" data-zoom="${esc(c.covers[0])}">${c.covers.length > 1 ? `<span class="covn">${c.covers.length} 张</span>` : ''}${actions}</div>`;
    let t = c.cover_plan.text || c.cover_plan.lines || c.titles[0] || c.topic;
    if (t && typeof t === 'object' && !Array.isArray(t)) t = t.big || t.lines || t.title || Object.values(t).find((x) => typeof x === 'string') || c.topic;
    const lines = Array.isArray(t) ? t : String(t).split(/\n|\/|｜/);
    return `<div class="dcov ${ar} ph"><div class="phw">${lines.slice(0, 3).map((x) => `<div>${esc(x)}</div>`).join('')}</div><span class="phn">封面待生成</span>${actions}</div>`;
  };
  const steps = (c) => {
    const real = c.projects.filter((p) => !p.test);
    const st = [['选题', true], ['文案', c.has_script], ['封面', c.covers.length > 0], ['剪辑', real.some((p) => p.pushed || p.final)], ['发布文案', c.publish.length > 0], ['已发布', Object.values(c.links).some((v) => v)]];
    return `<div class="steps">${st.map(([n, ok]) => `<span class="${ok ? 'ok' : ''}">${ok ? '✓' : '○'} ${n}</span>`).join('')}</div>`;
  };
  const pickBlock = (c) => {   // 12-10 素材库「添加至草稿」的指定素材
    const P = c.picks || []; if (!P.length) return '';
    const fresh = c.has_script && P.some((x) => (x.added_at || '') > (c.script_at || ''));
    const cmd = `按指定素材改导演稿（${c.id}）`;
    return `<details class="dpicks" ${fresh ? 'open' : ''}><summary>指定素材 ${P.length} 个</summary>
      <div class="dpk">${P.map((x) => `<span class="pkchip"><i>${esc(x.kind)}</i>${esc(x.label || x.title)}<button data-unpick="${esc(c.id)}" data-kind="${esc(x.kind)}" data-id="${esc(x.id)}" title="不用这个了">×</button></span>`).join('')}</div></details>
      ${fresh ? `<div class="banner warn big">导演稿写好之后你又加了指定素材，导演稿还没用上。<div style="margin-top:8px"><button class="btn primary" data-writer="${esc(c.id)}" data-wtab="director">打开写稿，重新生成导演稿</button></div></div>` : ''}`;
  };
  const card = (c) => {
    const title = c.titles[0] || c.topic;
    const chips = [ASPECT_TXT[c.aspect] || (c.aspect ? c.aspect : '画幅未定'), ...(c.platform.length ? c.platform : ['平台未定'])];
    return `<div class="dfc ${STAGE_CLS[c.stage]}${c.archived ? ' archived' : ''}" data-card="${esc(c.id)}" draggable="true" data-od-drag-kind="draft" data-od-drag-id="${esc(c.id)}" data-od-drag-title="${esc(title)}">
      ${coverBlock(c)}
      <div class="dfb">
        <h3>${esc(title)}</h3>
        <div class="chips">${chips.map((x) => `<span class="chip">${esc(x)}</span>`).join('')}</div>
        ${steps(c)}
        ${pickBlock(c)}
        ${c.stage === '选题' ? `
          ${c.note ? `<div class="note">${esc(c.note)}</div>` : ''}
          ${(c.refs || []).length ? `<div class="drefs"><b>📥 来自采集（${({ topic: '参考写新稿', derive: '二创', replicate: '复刻' })[c.intent] || '参考'}）</b>${c.refs.map((r) => `<a href="${esc(r.url)}" target="_blank">${esc(r.title)}</a>`).join('')}</div>` : ''}
          ${c.voice_state ? `<div class="banner ${c.voice_state === 'confirmed' ? 'run' : 'warn'} big">${c.voice_state === 'confirmed' ? '口播稿已确认，下一步生成导演稿。' : '口播稿已经写好，等你读一遍、确认。'}<div style="margin-top:8px"><button class="btn primary" data-writer="${esc(c.id)}" ${c.voice_state === 'confirmed' ? 'data-wtab="director"' : 'data-wtab="voice"'}>继续写稿</button></div></div>` : `<div class="banner info big">在工作台里直接写：AI 先写口播稿，你改好、确认后，再配导演稿和发布文案。<div style="margin-top:8px"><button class="btn primary" data-writer="${esc(c.id)}">✍️ 开始写稿</button></div></div>`}` : `
          ${c.titles.length > 1 ? `<details class="alt"><summary>备选标题 ${c.titles.length - 1} 个</summary><ol>${c.titles.slice(1).map((t) => `<li>${esc(t)}</li>`).join('')}</ol></details>` : ''}
          ${c.redirect ? `<div class="banner warn big">口播稿改过（${esc(c.redirect.lines.join('、'))}），导演稿的画面还没跟着改。<div style="margin-top:8px"><button class="btn primary" data-writer="${esc(c.id)}" data-wtab="director">重新生成导演稿</button></div></div>` : ''}
          <div class="dbtns">
            <button class="btn sm primary" data-writer="${esc(c.id)}">✍️ 写稿</button>
            ${c.script ? `<button class="btn sm" data-lines="${esc(c.id)}">口播稿 ✎</button>` : c.prompter ? `<button class="btn sm" data-md="${c.prompter}" data-t="口播稿 · ${esc(title)}">口播稿</button>` : ''}
            ${c.script ? `<button class="btn sm" data-dir="${c.script}" data-t="导演稿 · ${esc(title)}">导演稿</button>` : ''}
            ${c.variants.map((v) => `<button class="btn sm ghost" data-dir="${v.url}" data-t="导演稿（${esc(v.name)}）">${esc(v.name)}</button>`).join('')}
            ${c.publish_url ? `<button class="btn sm ghost" data-md="${c.publish_url}" data-t="发布文案（原文）">发布文案原文</button>` : ''}
            ${c.publish.some((x) => x.platform === '小红书') ? `<button class="btn sm primary" data-xhs="${esc(c.id)}">📱 小红书预览</button>` : ''}
          </div>
          <details class="dsec" ${DSTATE.open['pub_' + c.id] ? 'open' : ''} data-sec="pub_${esc(c.id)}"><summary>发布文案</summary>${pubBlock(c)}</details>
          <details class="dsec" ${DSTATE.open['vid_' + c.id] ? 'open' : ''} data-sec="vid_${esc(c.id)}"><summary>视频与发布链接</summary>${videoBlock(c)}</details>`}
        <div class="k">${esc(c.dir)}</div>
      </div></div>`;
  };

  const listView = (arr) => `<div class="dlwrap"><table class="dlist"><thead><tr><th></th><th>标题</th><th>阶段</th><th>画幅</th><th>平台</th><th>进度</th><th>文件</th><th>更新</th><th></th></tr></thead><tbody>
    ${arr.map((c) => { const title = c.titles[0] || c.topic; const real = c.projects.filter((p) => !p.test);
      const st = [['文案', c.has_script], ['封面', c.covers.length > 0], ['剪辑', real.some((p) => p.pushed || p.final)], ['发布文案', c.publish.length > 0], ['已发布', Object.values(c.links).some((v) => v)]];
      return `<tr data-row="${esc(c.id)}" draggable="true" data-od-drag-kind="draft" data-od-drag-id="${esc(c.id)}" data-od-drag-title="${esc(title)}">
        <td class="dlc">${c.covers.length ? `<img src="${c.covers[0]}">` : '<span class="nocov"></span>'}</td>
        <td class="dlt"><b>${esc(title)}</b>${c.stage === '选题' && c.note ? `<div class="k">${esc(c.note.slice(0, 40))}</div>` : ''}${c.stage === '选题' ? `<div class="k">${c.claimed ? '文案 Skill 已领取' : '等文案 Skill 领取'}</div>` : ''}</td>
        <td><span class="stg ${STAGE_CLS[c.stage]}">${c.stage}</span></td>
        <td class="nw">${esc(ASPECT_TXT[c.aspect] || c.aspect || '—')}</td>
        <td>${esc(c.platform.join('、') || '—')}</td>
        <td><div class="steps">${st.map(([n, ok]) => `<span class="${ok ? 'ok' : ''}">${ok ? '✓' : '○'} ${n}</span>`).join('')}</div></td>
        <td class="nw"><button class="btn sm primary" data-writer="${esc(c.id)}">✍️ 写稿</button> ${c.script ? `<button class="btn sm" data-lines="${esc(c.id)}">口播稿 ✎</button> ` : c.prompter ? `<button class="btn sm" data-md="${c.prompter}" data-t="口播稿 · ${esc(title)}">口播稿</button> ` : ''}${c.script ? `<button class="btn sm" data-dir="${c.script}" data-t="导演稿 · ${esc(title)}">导演稿</button>` : ''}</td>
        <td class="nw k">${new Date(c.updated * 1000).toLocaleDateString('zh-CN', { month: '2-digit', day: '2-digit' })}</td>
        <td class="nw">${c.archived ? `<button class="btn sm primary" data-arch="${esc(c.id)}" data-v="0">↩ 还原</button>` : `<button class="btn sm ghost ico" data-arch="${esc(c.id)}" data-v="1" title="归档（收起来，随时能还原）" aria-label="归档">🗂</button>`}</td></tr>`; }).join('')}
    </tbody></table></div>`;

  draftCardSizes.disconnect();
  body.innerHTML = `<div class="toolbar">
      <div class="seg" id="dStage">${['全部', ...DRAFTS.stages].map((s) => `<button data-s="${s}" class="${DSTATE.stage === s ? 'on' : ''}">${s} <b>${s === '全部' ? live.length : cnt(s)}</b></button>`).join('')}</div>
      <div class="seg"><button data-s="已归档" class="${DSTATE.stage === '已归档' ? 'on' : ''}" id="dArchTab">🗂 已归档 <b>${arch.length}</b></button></div>
      <div class="seg" id="dView"><button data-v="card" class="${DSTATE.view === 'card' ? 'on' : ''}">▦ 卡片</button><button data-v="list" class="${DSTATE.view === 'list' ? 'on' : ''}">☰ 列表</button></div>
      <span style="flex:1"></span><button class="btn primary" id="newTopic">＋ 添加选题</button></div>
    ${shown.length ? (DSTATE.view === 'list' ? listView(shown) : `<div class="dgrid">${shown.map(card).join('')}</div>`) : `<div class="empty"><h2>${DSTATE.stage === '已归档' ? '没有归档的草稿' : DSTATE.stage === '选题' || !live.length ? '还没有选题，点右上角「＋ 添加选题」' : '这一栏还是空的'}</h2></div>`}`;

  $$('.dgrid > .dfc', body).forEach(card => draftCardSizes.observe(card, {box: 'border-box'}));
  $$('#dStage button, #dArchTab').forEach((b) => b.onclick = () => { DSTATE.stage = b.dataset.s; renderDrafts(); });
  $$('#dView button').forEach((b) => b.onclick = () => { DSTATE.view = b.dataset.v; try { localStorage.setItem('od-drafts-view', DSTATE.view); } catch (e) { } renderDrafts(); });
  $('#newTopic').onclick = newTopicDialog;
  const bind = (root, inModal) => {
    $$('[data-lines]', root).forEach((b) => b.onclick = (e) => { e.stopPropagation(); openLines(b.dataset.lines); });
    $$('[data-writer]', root).forEach((b) => b.onclick = (e) => { e.stopPropagation(); openWriter(b.dataset.writer, b.dataset.wtab || null); });   // 12-10 工作台内写稿
    $$('[data-learn]', root).forEach((b) => b.onclick = async (e) => { e.stopPropagation(); b.disabled = true; b.textContent = 'AI 正在学…';
      try { await aiSubmit(`/api/drafts/${encodeURIComponent(b.dataset.learn)}/ai/learn`, {});
        watchJobs('learn', () => {}, (jobs) => { const x = jobs[0]; if (x && x.status === 'done') { toast(`学到 ${x.result.rules} 条规律${x.result.summary ? '：' + x.result.summary : ''}`); renderDrafts(); } else if (x && x.status === 'error') { toast(x.error, true); b.disabled = false; b.textContent = '🧠 让 AI 现在学习这些修改'; } }); }
      catch (er) { toast(er.message, true); b.disabled = false; } });
    $$('[data-edit]', root).forEach((b) => b.onclick = () => {
      const e = EDIT[b.dataset.edit], box = root.querySelector(`[data-pf="${CSS.escape(b.dataset.edit)}"]`), pre = box.querySelector('.pfv');
      if (box.querySelector('textarea')) return;
      pre.insertAdjacentHTML('afterend', `<textarea class="pfedit" rows="${Math.min(16, Math.max(3, e.v.split('\n').length + 1))}">${esc(e.v)}</textarea>
        <div class="row" style="margin-top:6px;justify-content:flex-end"><button class="btn sm" data-x="cancel">取消</button><button class="btn sm primary" data-x="save">保存修改</button></div>`);
      pre.hidden = true; const ta = box.querySelector('textarea'); ta.focus();
      box.querySelector('[data-x=cancel]').onclick = () => { ta.nextElementSibling.remove(); ta.remove(); pre.hidden = false; };
      box.querySelector('[data-x=save]').onclick = async (ev) => { ev.target.disabled = true;
        try { const r = await api(`/api/drafts/${encodeURIComponent(e.cid)}/publish`, { section: e.sec, field: e.field, old: e.v, value: ta.value });
          toast('已保存，改动也记下来给文案 Skill 学了'); DSTATE.open['pub_' + e.cid] = true; if (inModal) closeModal(); renderDrafts(); }
        catch (er) { toast(er.message, true); ev.target.disabled = false; } };
    });
    $$('[data-feedcopy]', root).forEach((b) => b.onclick = async () => { try { await navigator.clipboard.writeText(b.dataset.feedcopy); b.textContent = '已复制 ✓'; } catch (e) { toast('复制失败', true); } });
    $$('[data-copy]', root).forEach((b) => b.onclick = async () => { try { await navigator.clipboard.writeText(COPY[b.dataset.copy]); b.textContent = '已复制 ✓'; b.classList.add('done'); setTimeout(() => { b.textContent = '复制'; b.classList.remove('done'); }, 1500); } catch (e) { toast('复制失败，请手动选中复制', true); } });
    $$('[data-pt]', root).forEach((b) => b.onclick = () => { DSTATE.open[b.dataset.pt] = b.dataset.pn; DSTATE.open['pub_' + b.dataset.pt] = true; if (inModal) openCard(b.dataset.pt); else renderDrafts(); });
    $$('details[data-sec]', root).forEach((d) => d.ontoggle = () => { DSTATE.open[d.dataset.sec] = d.open; });
    $$('[data-unpick]', root).forEach((b) => b.onclick = async (e) => { e.stopPropagation(); e.preventDefault();
      try { await api(`/api/drafts/${encodeURIComponent(b.dataset.unpick)}/picks/remove`, { kind: b.dataset.kind, id: b.dataset.id }); DRAFTS = await api('/api/drafts'); renderDrafts(); } catch (er) { toast(er.message, true); } });
    $$('[data-arch]', root).forEach((b) => b.onclick = async (e) => { e.stopPropagation(); const on = b.dataset.v === '1';
      try { await api(`/api/drafts/${encodeURIComponent(b.dataset.arch)}/meta`, { archived: on }); toast(on ? '已归档，可以在「🗂 已归档」里还原' : '已还原'); if (inModal) closeModal(); renderDrafts(); } catch (er) { toast(er.message, true); } });
    $$('button[data-stage]', root).forEach((badge) => {
      const menu = badge.nextElementSibling;
      badge.onclick = () => {
        const opening = menu.hidden;
        closeDraftStage();
        if (!opening) return;
        badge.closest('.dcov').classList.add('stage-open');
        badge.setAttribute('aria-expanded', 'true');
        menu.hidden = false;
        const rect = badge.getBoundingClientRect();
        menu.classList.toggle('above', rect.bottom + menu.offsetHeight + 14 > innerHeight && rect.top > menu.offsetHeight + 14);
        menu.querySelector('[aria-pressed="true"]')?.focus({preventScroll: true});
      };
      menu.onkeydown = (event) => {
        if (event.key !== 'Escape') return;
        event.stopPropagation();
        closeDraftStage();
        badge.focus();
      };
      menu.onclick = async (event) => {
        const choice = event.target.closest('button[data-value]');
        if (!choice) return;
        closeDraftStage();
        badge.focus({preventScroll: true});
        if (choice.getAttribute('aria-pressed') === 'true') return;
        badge.disabled = true;
        try {
          await api(`/api/drafts/${encodeURIComponent(badge.dataset.stage)}/meta`, { stage: choice.dataset.value || null });
          toast('草稿状态已更新');
          if (inModal) closeModal();
          await renderDrafts();
        } catch (error) {
          badge.disabled = false;
          toast(error.message, true);
        }
      };
    });
    $$('[data-link]', root).forEach((i) => i.onchange = async () => {
    const c = cards.find((x) => x.id === i.dataset.link); const links = { ...c.links, [i.dataset.pl]: i.value };
    await api(`/api/drafts/${encodeURIComponent(c.id)}/meta`, { links }); toast('发布链接已保存'); if (inModal) closeModal(); renderDrafts(); });
    $$('[data-openp]', root).forEach((a) => a.onclick = (e) => { e.preventDefault(); showTab('projects'); openProject(a.dataset.openp); });
    $$('[data-zoom]', root).forEach((im) => im.onclick = () => { const c = cards.find((x) => x.covers.includes(im.dataset.zoom));
    modal(`<h2>封面</h2><div class="covall">${c.covers.map((u) => `<a href="${u}" target="_blank"><img src="${u}"></a>`).join('')}</div>`); });
    $$('[data-md]', root).forEach((b) => b.onclick = async () => { const t = await (await fetch(b.dataset.md)).text(); modal(`<h2>${esc(b.dataset.t)}</h2><pre class="mdv">${esc(t)}</pre>`).style.width = 'min(860px, 94vw)'; });
    $$('[data-xhs]', root).forEach((b) => b.onclick = (e) => { e.stopPropagation(); xhsPreview(cards.find((x) => x.id === b.dataset.xhs)); });
    $$('[data-dir]', root).forEach((b) => b.onclick = async () => showDirector(await (await fetch(b.dataset.dir)).json(), b.dataset.t, b.dataset.dir));
  };
  bind(body);
  $$('[data-row]', body).forEach((tr) => tr.onclick = (e) => {
    if (e.target.closest('button,a,input,select')) return;
    openCard(tr.dataset.row);
  });
  function openCard(id) {
    const c = cards.find((x) => x.id === id); if (!c) return;
    DSTATE.open['pub_' + id] = DSTATE.open['pub_' + id] ?? true;
    const box = modal(`<div class="dmodal">${card(c)}</div>`); box.style.width = 'min(760px, 94vw)'; bind(box, true);
  }
}

function showDirector(sc, title, src) {
  const vis = (v) => { if (!v) return '口播'; if (v.type === 'layout') return `版式 <b>${esc(v.layout)}</b>${(v.data || {}).bg === 'green' ? '（叠加）' : ''}`; if (v.type === 'screen') return /^录屏/.test(v.need || '') ? esc(v.need) : `录屏 ${esc(v.need || '')}`; return v.title ? `口播 + 大字「${esc(v.title.text)}」` : '口播'; };
  const st = (x) => x ? (typeof x === 'string' ? x : x.name) : '';
  const rows = (sc.lines || []).map((l) => `<tr><td>${esc(l.id)}${l.chapter ? `<div class="chp">第${l.chapter}章</div>` : ''}</td><td>${esc(l.text)}</td><td>${vis(l.visual)}</td><td>${esc(st(l.aroll_fx))}${l.sticker ? `<div>贴纸 ${esc(st(l.sticker))}</div>` : ''}${(l.sfx || []).length ? `<div>音效 ${esc(l.sfx.join('、'))}</div>` : ''}</td></tr>`).join('');
  const box = modal(`<h2>${esc(title)}</h2>
    <div class="chips" style="margin:6px 0 12px">${[({ new: '新写', write: '新写', replicate: '复刻', copy: '复刻', remix: '二创', rewrite: '二创', rebuild: '重构' })[sc.mode] || sc.mode, ASPECT_TXT[sc.aspect] || sc.aspect, sc.platform, sc.packaging_preset, sc.target_duration ? `约 ${sc.target_duration} 秒` : ''].filter(Boolean).map((x) => `<span class="chip">${esc(Array.isArray(x) ? x.join('、') : x)}</span>`).join('')}
      <a class="btn sm ghost" href="${src}" target="_blank">原始 JSON</a></div>
    ${sc.chapters ? `<div class="k" style="margin-bottom:8px">章节：${esc(sc.chapters.join(' → '))}</div>` : ''}
    <div class="dirwrap"><table class="dir"><thead><tr><th>#</th><th>口播</th><th>画面</th><th>特效 / 贴纸 / 音效</th></tr></thead><tbody>${rows}</tbody></table></div>
    ${(sc.materials_needed || []).length ? `<h3 style="margin-top:14px">素材清单</h3><ul>${sc.materials_needed.map((m) => `<li>${esc(typeof m === 'string' ? m : JSON.stringify(m))}</li>`).join('')}</ul>` : ''}`);
  box.style.width = 'min(1100px, 96vw)';
}

function newTopicDialog() {
  const box = modal(`<h2>添加选题</h2>
    <label class="f">选题（一句话）<input type="text" id="ntT" placeholder="比如：Grok Bot 怎么实现自动化工作流"></label>
    <label class="f" style="margin-top:12px">补充说明（想讲的点、参考的对标、手上有的素材，可不填）<textarea id="ntN" rows="4"></textarea></label>
    <div class="f" style="margin-top:12px">平台<div class="row" id="ntP">${DRAFTS.platforms.map((p) => `<label class="ck"><input type="checkbox" value="${p}" ${['小红书', '抖音', 'B站'].includes(p) ? 'checked' : ''}> ${p}</label>`).join('')}</div></div>
    <div class="f" style="margin-top:12px">画幅<div class="seg" id="ntA"><button data-a="9x16" class="on">竖版 9:16</button><button data-a="16x9">横版 16:9</button></div></div>
    <label class="f">视频类型<select id="ntKind">${DirectorUI.types('auto')}</select></label>
    <div id="ntE"></div>
    <div class="row" style="margin-top:18px;justify-content:flex-end"><button class="btn" onclick="closeModal()">取消</button><button class="btn primary" id="ntOk">添加</button></div>`, true);
  let asp = '9x16';
  $$('#ntA button', box).forEach((b) => b.onclick = () => { asp = b.dataset.a; $$('#ntA button', box).forEach((x) => x.classList.toggle('on', x === b)); });
  $('#ntT', box).focus();
  $('#ntOk', box).onclick = async () => {
    const topic = $('#ntT', box).value.trim();
    if (!topic) { $('#ntE', box).innerHTML = '<div class="banner err big">请先写一句选题</div>'; return; }
    try {
      await api('/api/drafts', { topic, video_type: $('#ntKind', box).value, note: $('#ntN', box).value, aspect: asp, platform: $$('#ntP input:checked', box).map((i) => i.value) });
      closeModal(); DSTATE.stage = '选题'; renderDrafts(); toast('选题已添加，等文案 Skill 领取');
    } catch (e) { $('#ntE', box).innerHTML = `<div class="banner err big">${esc(e.message)}</div>`; }
  };
}


// ---------- 口播稿：逐句修改（改的是导演稿里每句的 text，保存后自动重新生成提词稿） ----------
async function openLines(cid) {
  const c = (DRAFTS.cards || []).find((x) => x.id === cid); if (!c || !c.script) return;
  let sc; try { sc = await (await fetch(c.script + (c.script.includes('?') ? '&' : '?') + 't=' + Date.now())).json(); } catch (e) { return toast('导演稿读不出来', true); }
  const ch = sc.chapters || [], ROLE = { hook: '钩子', pain: '痛点', concept: '概念', point: '要点', demo: '演示', pitfall: '避坑', summary: '总结', cta: '引导', outro: '片尾' };
  const real = (c.projects || []).filter((p) => !p.test);
  const rows = (sc.lines || []).filter((l) => l.text && l.text !== '—').map((l) => `${l.chapter ? `<div class="lch">第 ${l.chapter} 章 · ${esc(ch[l.chapter - 1] || '')}</div>` : ''}
    <div class="lrow"><span class="lid">${esc(l.id)}<i>${esc(ROLE[l.role] || l.role || '')}</i></span><textarea data-lid="${esc(l.id)}" rows="${Math.max(1, Math.ceil((l.text || '').length / 34))}">${esc(l.text)}</textarea></div>`).join('');
  const box = modal(`<h2>口播稿 · ${esc((c.titles || [])[0] || c.topic)}</h2>
    <div class="banner info big">直接改每句的口播，保存后导演稿和提词稿一起更新（画面、版式不变）；你的改动会记下来，文案 Skill 下次写稿前会先学。</div>
    ${real.length ? `<div class="banner warn big">这份稿已经建了剪辑项目（${real.map((p) => esc(p.title)).join('、')}）。项目里用的是建项目时那份导演稿；改完要重新录口播的话，记得在项目里换上新稿再剪。</div>` : ''}
    <div class="lwrap">${rows || '<div class="banner warn big">这份导演稿里暂时没有可显示的口播句子。</div>'}</div><div id="lE"></div>
    <div class="row lfoot"><span class="k" id="lCnt">还没改</span><span style="flex:1"></span><button class="btn" id="lCopy" title="只复制口播句子，不带编号和章节，每句一行">📋 复制口播</button>${c.prompter ? `<button class="btn" id="lView">看提词稿</button>` : ''}<button class="btn" onclick="closeModal()">关闭</button><button class="btn primary big" id="lSave" disabled>保存修改</button></div>`);
  box.style.width = 'min(860px, 96vw)';
  const orig = {}; (sc.lines || []).forEach((l) => orig[l.id] = l.text || '');
  const dirty = () => $$('[data-lid]', box).filter((t) => t.value.trim() !== orig[t.dataset.lid]);
  $$('[data-lid]', box).forEach((t) => t.oninput = () => { t.classList.toggle('chg', t.value.trim() !== orig[t.dataset.lid]); t.style.height = 'auto'; t.style.height = t.scrollHeight + 'px';
    const n = dirty().length; $('#lCnt', box).textContent = n ? `改了 ${n} 句` : '还没改'; $('#lSave', box).disabled = !n; });
  $('#lCopy', box).onclick = async (e) => {
    const txt = $$('[data-lid]', box).map((t) => t.value.trim()).filter(Boolean).join('\n');
    try { await navigator.clipboard.writeText(txt); e.target.textContent = '已复制 ✓'; setTimeout(() => { e.target.textContent = '📋 复制口播'; }, 1500); } catch (er) { toast('复制失败，请手动选中复制', true); }
  };
  $('#lView', box) && ($('#lView', box).onclick = async (e) => {
    const wrap = $('.lwrap', box); let pv = $('.lprev', box);
    if (pv) { pv.remove(); wrap.hidden = false; e.target.textContent = '看提词稿'; return; }
    const t = await (await fetch(c.prompter + (c.prompter.includes('?') ? '&' : '?') + 't=' + Date.now())).text();
    wrap.hidden = true; wrap.insertAdjacentHTML('afterend', `<pre class="mdv lprev">${esc(t)}</pre>`);
    e.target.textContent = '← 回到改口播稿';
  });
  $('#lSave', box).onclick = async (e) => {
    const changes = dirty().map((t) => ({ id: t.dataset.lid, before: orig[t.dataset.lid], after: t.value.trim() }));
    e.target.disabled = true; e.target.textContent = '保存中…';
    try {
      const r = await api(`/api/drafts/${encodeURIComponent(cid)}/lines`, { changes });
      if (r.errors && r.errors.length) { $('#lE', box).innerHTML = `<div class="banner err big">已保存 ${r.changed} 句，但检查脚本报错，提词稿没更新：<br>${r.errors.map(esc).join('<br>')}</div>`; e.target.textContent = '保存修改'; return; }
      toast(`已保存 ${r.changed} 句，提词稿已更新${r.skipped && r.skipped.length ? `；${r.skipped.join('、')} 文件里已经变了，没改` : ''}`); closeModal(); DSTATE.open['pub_' + cid] = true; renderDrafts();
    } catch (er) { $('#lE', box).innerHTML = `<div class="banner err big">${esc(er.message)}</div>`; e.target.disabled = false; e.target.textContent = '保存修改'; }
  };
}


// ---------- 小红书预览（12-09）：手机模拟器，看笔记页和发现页的样子 ----------
function xhsPreview(c) {
  if (!c) return;
  const sec = c.publish.find((x) => x.platform === '小红书'); if (!sec) return toast('这条还没有小红书发布文案', true);
  const F = (k) => ((sec.fields.find((f) => f.k.includes(k)) || {}).v || '').trim();
  const title = F('标题') || c.titles[0] || c.topic, body = F('正文'), tags = F('话题'), pin = F('置顶');
  const cover = c.covers[0] || '', isVideo = c.projects.some((p) => !p.test) || /9x16|16x9/.test(c.aspect || '');
  const ar = c.aspect === '16x9' ? '4 / 3' : '3 / 4';
  const tagHtml = (t) => esc(t).replace(/#([^\s#]+)/g, '<span class="xt">#$1</span>');
  const len = (t) => [...t].length;
  const warns = [];
  if (len(title) > 20) warns.push(`标题 ${len(title)} 字，小红书最多 20 字，会被截断`);
  if (len(body) + len(tags) + 1 > 1000) warns.push(`正文 + 话题 ${len(body) + len(tags) + 1} 字，超过小红书 1000 字上限`);
  if (!cover) warns.push('还没有封面图，下面用封面大字临时代替');
  const coverHtml = (cls) => cover ? `<img class="${cls}" src="${cover}">` : `<div class="${cls} xph"><b>${esc((c.cover_plan && (c.cover_plan.text || c.cover_plan.lines)) || title)}</b></div>`;
  const now = new Date(); const date = `${now.getMonth() + 1}-${now.getDate()}`;
  const accName = (window.APP_CFG && APP_CFG.user_name) || '我的账号';   // 预览里的账号名：设置页「创作者」里填的称呼
  const fakeFeed = [['一句话讲清楚 AI 五大名词', '某博主', '2.6万', '#F2D7C9'], ['AI 工作流我用了半年，最离不开这 3 个', '某博主', '1.2万', '#D9E6F2'], ['独立开发者的一天｜从 0 到上线', '某博主', '8721', '#E3EED9'], ['别再这样写提示词了', '某博主', '3.4万', '#EDE3F5'], ['我用 Claude 做了个自动剪辑', '某博主', '5532', '#F5ECD3']];
  const mine = `<div class="xfc me">${coverHtml('xfimg')}${isVideo ? '<span class="xplay">▶</span>' : ''}<div class="xft">${esc(title)}</div><div class="xfu"><i class="xav sm">${esc(accName[0] || '我')}</i><span>${esc(accName)}</span><em>♡ 0</em></div></div>`;
  const other = ([t, u, l, bg], h) => `<div class="xfc"><div class="xfimg xfake" style="background:${bg};aspect-ratio:${h}"></div><div class="xft">${esc(t)}</div><div class="xfu"><i class="xav sm" style="background:#bbb">${esc(u[0])}</i><span>${esc(u)}</span><em>♡ ${l}</em></div></div>`;
  const feed = `<div class="xfeed"><div class="xcol">${mine}${other(fakeFeed[1], '3/4')}${other(fakeFeed[3], '1/1')}</div><div class="xcol">${other(fakeFeed[0], '3/4')}${other(fakeFeed[2], '4/5')}${other(fakeFeed[4], '3/4')}</div></div>`;
  const detail = `<div class="xdet">
      <div class="xnav"><span>‹</span><i class="xav">${esc(accName[0] || '我')}</i><b>${esc(accName)}</b><span class="xfollow">关注</span><span>⤴</span></div>
      <div class="xmedia" style="aspect-ratio:${ar}">${coverHtml('xmimg')}${isVideo ? '<span class="xplay big">▶</span>' : '<span class="xdots"><i class="on"></i></span>'}</div>
      <div class="xbody"><h4>${esc(title)}</h4><div class="xtext">${tagHtml(body)}${tags ? `\n${tagHtml(tags)}` : ''}</div><div class="xdate">${date} 编辑于 四川</div></div>
      <div class="xcm"><div class="xcmh">共 1 条评论</div>${pin ? `<div class="xc"><i class="xav sm">${esc(accName[0] || '我')}</i><div><div class="xcn">${esc(accName)} <span class="xauthor">作者</span> <span class="xpin">置顶</span></div><div class="xct">${esc(pin)}</div></div></div>` : '<div class="xc soft">（还没有置顶评论）</div>'}</div>
      <div class="xbar"><span class="xin">说点什么…</span><span>♡ 赞</span><span>☆ 收藏</span><span>💬 评论</span></div></div>`;
  const box = modal(`<div class="row" style="justify-content:space-between;align-items:center;margin-bottom:12px"><h2 style="margin:0">📱 小红书预览</h2><div class="row" style="gap:8px"><div class="seg" id="xhsTab"><button data-x="d" class="on">笔记页</button><button data-x="f">发现页</button></div><button class="btn sm" onclick="closeModal()">关闭</button></div></div>
    ${warns.length ? `<div class="banner warn big" style="margin-bottom:12px">${warns.map(esc).join('<br>')}</div>` : ''}
    <div class="xphone"><div class="xnotch"></div><div class="xstatus"><b>9:41</b><span>●●● ᯤ ▮</span></div><div class="xscreen">${detail}</div><div class="xhome"></div></div>
    <div class="k" style="text-align:center;margin-top:10px">只是模拟效果，字体、换行和真机会有一点差别。点评论里的字或正文可以滚动看全文。</div>`);
  box.style.width = 'min(520px, 96vw)';
  $$('#xhsTab button', box).forEach((b) => b.onclick = () => { $$('#xhsTab button', box).forEach((x) => x.classList.toggle('on', x === b)); box.querySelector('.xscreen').innerHTML = b.dataset.x === 'f' ? `<div class="xtop"><span>关注</span><b>发现</b><span>附近</span></div>${feed}` : detail; box.querySelector('.xscreen').scrollTop = 0; });
}
