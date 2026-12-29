// 12-11 写稿改成全屏：顶栏三步切换；口播稿是一整张稿纸（像 Hemingway 一样整篇编辑 + 高亮），左边大纲和标题，右边检查和「让 AI 改」
const WRS = { cid: null, tab: 'voice', st: null, jobs: [], sel: new Set(), cur: null, dirty: new Set(), timer: null, saving: false, hl: { long: true, fact: true, kw: true, mk: true } };
const ROLE_CN = { hook: '钩子', pain: '痛点', concept: '讲概念', point: '观点', demo: '举例', pitfall: '避坑', summary: '总结', cta: '引导互动', outro: '片尾' };
const WR_CC = ['#F2733A', '#E0559A', '#7A5CF5', '#4C8DFF', '#16B57E', '#C9A227', '#5D6475', '#2BB3C0'];
const WR_LONG = 26;

async function openWriter(cid, tab) {
  WRS.cid = cid; WRS.tab = tab || 'voice'; WRS.sel = new Set(); WRS.dirty = new Set(); WRS.cur = null;
  let el = $('#wrFull');
  if (!el) { document.body.insertAdjacentHTML('beforeend', '<div id="wrFull" class="wrfull"></div>'); el = $('#wrFull'); }
  el.innerHTML = '<div id="wrBody"><div class="wf-loading"><div class="banner run big">读取中…</div></div></div>';
  document.body.classList.add('wr-open'); closeModal();
  if (!LIB) await refreshLib(false);
  await wrLoad();
  let hadRun = !!wrRunning();
  watchJobs(cid, (jobs) => {
    WRS.jobs = jobs;
    if (jobs.some((j) => j.status === 'queued' || j.status === 'running')) hadRun = true;
    wrDrawJobs();
  }, async () => { if (hadRun) { hadRun = false; await wrLoad(); } });
}

async function wrClose() {
  if (!await wrSave()) return;
  stopWatch(WRS.cid); const el = $('#wrFull'); if (el) el.remove(); document.body.classList.remove('wr-open');
  WRS.cid = null; WRS.sel = new Set();
  if (window.OD_AGENT && typeof window.OD_AGENT.sync === 'function') window.OD_AGENT.sync();
  if (state.tab === 'drafts' && typeof renderDrafts === 'function') renderDrafts();
  if (state.tab === 'home' && typeof homeRefresh === 'function') homeRefresh();
}
document.addEventListener('keydown', (e) => {
  if (!$('#wrFull')) return;
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); if (window.OD_AGENT && typeof window.OD_AGENT.focusInput === 'function') window.OD_AGENT.focusInput(); }
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 's') { e.preventDefault(); wrSave(); }
});

async function wrLoad() {
  if (!await wrSave() || !WRS.cid) return;
  const cid = WRS.cid;
  let incoming;
  try { incoming = await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai`); }
  catch (e) { $('#wrBody').innerHTML = `<div class="wf-loading"><div class="banner err big">${esc(e.message)}。如果刚更新过工作台，关掉终端窗口重新双击「启动 OneDraft」。</div><button class="btn" onclick="wrClose()">返回</button></div>`; return; }
  try { WRS.jobs = (await api('/api/jobs?target=' + encodeURIComponent(WRS.cid))).jobs || []; } catch (e) { WRS.jobs = []; }
  if (cid !== WRS.cid || WRS.dirty.size || WRS.saving) return;
  WRS.st = incoming;
  wrDraw();
}

const wrRunning = () => WRS.jobs.find((j) => j.status === 'queued' || j.status === 'running');
const wrLast = (kind) => WRS.jobs.filter((j) => j.kind === kind).sort((a, b) => (a.created < b.created ? 1 : -1))[0];

function wrNote(kind, text) {   // 写稿页的提示：顶栏下方的大横幅，不用底部小提示
  const el = $('#wrNote'); if (!el) return;
  el.innerHTML = text ? `<div class="banner ${kind} big">${text}</div>` : '';
  clearTimeout(WRS.noteT); if (text && kind === 'ok') WRS.noteT = setTimeout(() => { el.innerHTML = ''; }, 4000);
}

function wrDrawJobs() {   // 12-11 任务横幅只占一行；AI 正在写的内容默认收起，点开才看
  const el = $('#wrJobs'); if (!el) return;
  const run = wrRunning();
  const err = run ? null : WRS.jobs.filter((j) => j.status === 'error' && j.id !== WRS.hideErr)[0];
  const j = run || err;
  if (!j) el.innerHTML = '';
  else {
    if (WRS.liveId !== j.id) { WRS.liveId = j.id; WRS.live = false; }
    el.innerHTML = `<div class="wf-job">${jobBanner(j, { live: false })}<div class="wf-job-b">${run && j.text ? `<button data-live>${WRS.live ? '收起' : '看 AI 在写什么'}</button>` : ''}${!run ? '<button data-hide>知道了</button>' : ''}</div>
      ${run && WRS.live && j.text ? `<pre class="ailive">${esc(j.text.slice(-3000))}</pre>` : ''}</div>`;
    const lv = $('[data-live]', el); if (lv) lv.onclick = () => { WRS.live = !WRS.live; wrDrawJobs(); };
    const hd = $('[data-hide]', el); if (hd) hd.onclick = () => { WRS.hideErr = j.id; wrDrawJobs(); };
  }
  const pre = $('.ailive', el); if (pre) pre.scrollTop = pre.scrollHeight;
  $$('#wrBody [data-act]').forEach((b) => { if (b.dataset.busy !== '0') b.disabled = !!run; });
}

function wrTitle() {
  const S = WRS.st || {}, V = S.voice, M = S.meta || {};
  return (V && V.title_options && V.title_options[0] && (V.title_options[0].text || V.title_options[0])) || M.topic || WRS.cid;
}

function wrTitleCheck(V) {   // 12-17 标题自检（workbench/titlecheck.py，程序查的）：bad 必须改，warn 是提醒；没有就不显示
  const c = (V && V.title_check) || {}; const rows = [...(c.bad || []).map((m) => `<div class="bad"><b>✗</b><span>${esc(m)}</span></div>`),
    ...(c.warn || []).map((m) => `<div class="warn"><b>⚠</b><span>${esc(m)}</span></div>`)];
  if (c.error) rows.push(`<div class="warn"><b>⚠</b><span>${esc(c.error)}</span></div>`);
  return rows.length ? `<div class="wf-tcheck" id="wfTCheck"><p class="wf-h" style="margin-top:14px">标题自检</p>${rows.join('')}</div>` : '';
}

function wrDraw() {
  const S = WRS.st || {}, V = S.voice, Dd = S.director, M = S.meta || {};
  const steps = [['voice', '口播稿', V ? (V.confirmed_at ? 'ok' : 'todo') : ''], ['director', S.director_stale ? '导演稿待更新' : '导演稿', Dd && !S.director_stale ? 'ok' : ''], ['publish', '发布文案 · 封面', S.has_publish ? 'ok' : '']];
  const plat = Array.isArray(M.platform) ? M.platform.join(' / ') : M.platform || '';
  const meta = [M.aspect === '16x9' ? '横版 16:9' : M.aspect ? '竖版 9:16' : '', plat, (S.picks || []).length ? `指定素材 ${S.picks.length} 个` : ''].filter(Boolean).join(' · ');
  let go = '';
  if (WRS.tab === 'voice' && V) {
    if (!V.confirmed_at && Dd) go = `<button class="wf-go" data-act="confirm-rewrite" data-busy="0">↻ 确认并重写导演稿</button>`;
    else if (!V.confirmed_at) go = `<button class="wf-go" data-act="confirm" data-busy="0">确认口播稿</button>`;
    else go = `${Dd ? `<button class="btn sm ghost" data-act="rewrite-director" style="margin-right:6px">↻ 重写导演稿</button>` : ''}<button class="wf-go" data-go="director">下一步：导演稿</button>`;
  }
  if (WRS.tab === 'director' && Dd) go = `<button class="btn sm ghost" data-act="rewrite-director" style="margin-right:6px">↻ 重写导演稿</button><button class="wf-go" data-go="publish">下一步：发布文案</button>`;
  $('#wrBody').innerHTML = `<header class="wf-top">
      <button class="wf-back" onclick="wrClose()">‹ 草稿</button>
      <div class="wf-ttl"><b id="wfTitle">${esc(wrTitle())}</b><small>${esc(meta || WRS.cid)}</small></div>
      <nav class="wf-steps">${steps.map(([k, n, s]) => `<button class="${WRS.tab === k ? 'on' : ''}" data-wtab="${k}"><i class="${s}"></i>${n}</button>`).join('')}</nav>
      <span class="wf-saved" id="wfSaved">${WRS.tab === 'voice' && V ? '已自动保存' : ''}</span>${go}
    </header>
    ${WRS.tab==='publish'?'':DirectorUI.draft(M,Dd,V)}
    <div class="wf-strip"><div id="wrNote"></div><div id="wrJobs"></div></div>
    <div id="wrPane" class="wf-pane"></div>`;
  if (WRS.tab!=='publish') DirectorUI.bindDraft(M,Dd,V);
  $$('[data-wtab]').forEach((b) => b.onclick = async () => { if (!await wrSave()) return; WRS.tab = b.dataset.wtab; WRS.sel = new Set(); wrDraw(); });
  $$('[data-go]').forEach((b) => b.onclick = async () => { if (!await wrSave()) return; WRS.tab = b.dataset.go; WRS.sel = new Set(); wrDraw(); });
  const cf = $('.wf-top [data-act="confirm"]');
  if (cf) cf.onclick = wrConfirmVoice;
  const cfr = $('.wf-top [data-act="confirm-rewrite"]');
  if (cfr) cfr.onclick = () => wrConfirmAndRewriteDirector(false);
  const rwd = $('.wf-top [data-act="rewrite-director"]');
  if (rwd) rwd.onclick = () => wrConfirmAndRewriteDirector(true);
  try {
    const fn = ({ voice: wrVoice, director: wrDirector, publish: wrPublish })[WRS.tab] || wrVoice;
    fn();
  } catch (e) {
    console.error('[OneDraft writer]', e);
    const pane = $('#wrPane');
    if (pane) { pane.className = 'wf-pane wf-one'; pane.innerHTML = `<div class="wf-loading"><div class="banner err big">页面渲染出错：${esc(e.message)}</div></div>`; }
  }
  if (WRS.tab !== 'voice') { const pane = $('#wrPane'); pane.className = 'wf-pane wf-one'; const w = document.createElement('div'); w.className = 'wf-wide'; while (pane.firstChild) w.appendChild(pane.firstChild); pane.appendChild(w); }
  wrDrawJobs();
}

async function wrDo(act, body, okMsg, onDone) {   // onDone：任务结束（成功或出错都算）并重新读完以后再调
  try {
    const j = await aiSubmit(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/${act}`, body);
    if (j && j.id) { WRS.jobs = [j, ...WRS.jobs.filter((x) => x.id !== j.id)]; wrDrawJobs(); watchJobs(WRS.cid, (jobs) => { WRS.jobs = jobs; wrDrawJobs(); }, async () => { await wrLoad(); if (onDone) onDone(); }); }
    else { if (okMsg) wrNote('ok', esc(okMsg)); await wrLoad(); }
    return j;
  } catch (e) { wrNote('err', esc(e.message)); }
}

// ---------- ① 口播稿：一整张稿纸 ----------
function wrChapOf(V) {   // 每句归到哪一章：没写章节的句子跟上一句；12-15 章节统一是序号，显示成章名
  const chList = Array.isArray(V.chapters) ? V.chapters : [];
  let cur = chList[0] || '开场'; const out = {};
  (Array.isArray(V.lines) ? V.lines : []).forEach((l) => { if (l.chapter) cur = typeof l.chapter === 'number' ? chList[l.chapter - 1] || ('第' + l.chapter + '章') : String(l.chapter); out[l.id] = cur; });
  return out;
}
const wrPlain = (t) => String(t ?? '').replace(/[\s，。：；、！？「」『』“”‘’（）()…—,.!?:;-]/g, '');
function wrFacts(V) {   // 「需要核实」→ 按句子编号归类，取出引号里的说法
  const by = {};
  (Array.isArray(V.facts_to_check) ? V.facts_to_check : []).forEach((f) => { const m = String(f).match(/L\d+/g) || ['?'];
    const terms = [...String(f).matchAll(/「([^」]+)」/g)].map((x) => x[1]);
    m.forEach((id) => { (by[id] = by[id] || []).push({ text: String(f), terms }); }); });
  return by;
}
function wrMark(l, facts) {   // 按位置标高亮：要核实的说法、重点词；整句太长再套一层
  const t = String(l.text ?? ''), marks = [];
  const add = (w, c) => { w = String(w || ''); if (!w) return; const i = t.indexOf(w); if (i < 0 || marks.some((m) => i < m[1] && i + w.length > m[0])) return; marks.push([i, i + w.length, c]); };
  (facts[l.id] || []).forEach((f) => f.terms.forEach((w) => add(w, 'fact'))); (Array.isArray(l.marks) ? l.marks : []).forEach((w) => add(w, 'mk')); (Array.isArray(l.keywords) ? l.keywords : []).forEach((w) => add(w, 'kw'));
  marks.sort((x, y) => x[0] - y[0]); let h = '', p = 0;
  marks.forEach(([st, en, c]) => { h += esc(t.slice(p, st)) + `<span class="${c}">${esc(t.slice(st, en))}</span>`; p = en; }); h += esc(t.slice(p));
  return wrPlain(t).length > WR_LONG ? `<span class="long">${h}</span>` : h;
}
function wrLineHTML(l, facts) {
  return `<span class="g" contenteditable="false">${esc(String(l.id || '').replace(/^L/, ''))}<em>${esc(ROLE_CN[l.role] || l.role || '')}</em></span>${wrMark(l, facts)}${l.screen_need ? `<span class="need" contenteditable="false">▣ ${esc(l.screen_need)}</span>` : ''}`;
}
function wrLineText(p) { const c = p.cloneNode(true); $$('[contenteditable="false"]', c).forEach((x) => x.remove()); return c.textContent.replace(/ /g, ' ').replace(/\n/g, '').trim(); }
function wrCaret(p) {
  const s = getSelection(); if (!s.rangeCount) return 0; const r = s.getRangeAt(0);
  const pre = document.createRange(); pre.selectNodeContents(p); pre.setEnd(r.startContainer, r.startOffset);
  const c = pre.cloneContents(); $$('[contenteditable="false"]', c).forEach((x) => x.remove()); return c.textContent.length;
}
function wrStats() {
  const V = WRS.st.voice || {}, lines = Array.isArray(V.lines) ? V.lines : [], real = lines.filter((l) => wrPlain(l.text));
  const chars = real.reduce((a, l) => a + wrPlain(l.text).length, 0);
  return { chars, sec: Math.round(chars / 4.3), n: real.length, long: real.filter((l) => wrPlain(l.text).length > WR_LONG).length,
    facts: (Array.isArray(V.facts_to_check) ? V.facts_to_check : []).length, kw: lines.reduce((a, l) => a + (Array.isArray(l.keywords) ? l.keywords.length : 0), 0), mk: lines.reduce((a, l) => a + (Array.isArray(l.marks) ? l.marks.length : 0), 0) };
}

function wrVoice() {
  const S = WRS.st, V = S.voice, pane = $('#wrPane');
  if (!V) {
    const M = S.meta || {};
    pane.className = 'wf-pane wf-one';
    pane.innerHTML = `<article class="wf-paper wf-empty">
      <h1>${esc(M.topic || WRS.cid)}</h1>
      ${M.note ? `<p class="wf-sub">${esc(M.note)}</p>` : ''}
      ${(M.refs || []).length ? `<p class="wf-sub">参考 ${M.refs.length} 条：${M.refs.map((r) => esc(r.title)).join('、')}</p>` : ''}
      <label class="f">这次有什么额外要求（可空）<textarea id="wrExtra" rows="3" placeholder="比如：开头用反常识；控制在 60 秒；多举我自己的例子"></textarea></label>
      <button class="wf-go" data-act="voice">AI 写口播稿</button></article>`;
    $('[data-act="voice"]', pane).onclick = () => wrDo('voice', { extra: $('#wrExtra').value.trim() });
    return;
  }
  V.lines = (Array.isArray(V.lines) ? V.lines : []).map((l, i) => (l && typeof l === 'object' ? { ...l, id: String(l.id || ('L' + (i + 1))), text: String(l.text ?? '') } : { id: 'L' + (i + 1), text: String(l ?? '') }));
  if (!V.lines.length) {
    pane.className = 'wf-pane wf-one';
    pane.innerHTML = `<article class="wf-paper wf-empty"><h1>${esc(wrTitle())}</h1><div class="banner warn big">口播稿里暂时没有句子（AI 返回的格式可能不完整）。点下面重新生成一份口播稿。</div><button class="wf-go" data-act="voice">↻ 重新生成口播稿</button></article>`;
    $('[data-act="voice"]', pane).onclick = () => wrDo('voice', {});
    return;
  }
  const facts = wrFacts(V), chOf = wrChapOf(V);
  const chList = Array.isArray(V.chapters) ? V.chapters : [];
  const chs = [...new Set([...chList, ...Object.values(chOf)])].filter((c) => V.lines.some((l) => chOf[l.id] === c));
  const col = (c) => WR_CC[Math.max(0, chs.indexOf(c)) % WR_CC.length];
  const cnt = (c) => V.lines.filter((l) => chOf[l.id] === c && wrPlain(l.text)).length;
  const st = wrStats(), sel = (V.title_options || [])[0];
  let doc = ''; let last = null;
  V.lines.forEach((l) => {
    const c = chOf[l.id];
    if (c !== last) { doc += `<div class="chap" contenteditable="false" id="wch-${chs.indexOf(c)}" style="--c:${col(c)}">${esc(c)}</div>`; last = c; }
    doc += `<p class="ln" data-id="${esc(l.id)}">${wrLineHTML(l, facts)}</p>`;
  });
  pane.className = 'wf-pane wf-three';
  pane.innerHTML = `
    <aside class="wf-rail">
      <p class="wf-h">大纲 · ${chs.length} 段</p>
      <div class="wf-tl">${chs.map((c) => `<span style="--c:${col(c)};flex:${Math.max(1, cnt(c))}"></span>`).join('')}</div>
      <ul class="wf-ol">${chs.map((c, i) => `<li data-ch="${i}" style="--c:${col(c)}">${esc(c)}<span>${cnt(c)} 句</span></li>`).join('')}</ul>
      <p class="wf-h">标题（选一个）</p>
      <div class="wf-titles">${(Array.isArray(V.title_options) ? V.title_options : []).map((t, i) => `<label class="${i ? '' : 'on'}"><input type="radio" name="wrT" value="${i}" ${i ? '' : 'checked'}><span>${esc(t.text || t)}${t.formula ? `<small>${esc(String(t.formula).replace(/^T\d+\s*/, ''))}</small>` : ''}</span></label>`).join('')}</div>
      <button class="wf-tagain" data-act="titles" title="按标题规则换一批标题和封面大字，口播句子不动；换完自动再查一遍">↻ 重起标题</button>
      ${wrTitleCheck(V)}
      ${(V.opening || {}).technique || V.structure ? `<p class="wf-h" style="margin-top:22px">这篇的写法</p>
      <div class="wf-how">${(V.opening || {}).technique ? `<div><b>开头</b>${esc(V.opening.technique)}</div>` : ''}${V.structure ? `<div><b>结构</b>${esc(V.structure)}</div>` : ''}</div>` : ''}
    </aside>
    <section class="wf-desk" id="wfDesk"><article class="wf-paper">
      ${V.confirmed_at ? '' : (S.director ? `<div class="banner warn big wf-cfm" style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap"><span>口播稿已修改，原导演稿尚未同步。</span><button class="btn sm primary" data-act="confirm-rewrite-inline">↻ 确认并重写导演稿</button></div>` : `<div class="banner warn big wf-cfm">口播稿还没确认。读一遍、直接在稿纸上改，改好点右上角「确认口播稿」。</div>`)}
      <h1 id="wfH1">${esc(wrTitle())}</h1><div class="wf-sub">${esc(V.topic || '')}</div>
      <div class="wf-doc ${Object.entries(WRS.hl).filter(([, v]) => !v).map(([k]) => 'no-' + k).join(' ')}" id="wfDoc" contenteditable="true" spellcheck="false">${doc}</div>
      <div class="wf-pop" id="wfPop" hidden><button data-mark class="wf-mk">划重点</button><button data-q="">让 AI 改这段</button><button data-q="这几句换一个更具体的例子">换个例子</button><button data-q="这几句改得更口语、更像聊天">更口语</button><button data-q="这几句压短一点，意思不变">压短</button></div>
    </article></section>
    <aside class="wf-side">
      <div class="wf-card"><p class="wf-h">读起来怎么样</p>
        <div class="wf-meters"><div><b id="wsC">${st.chars}</b><span>字</span></div><div><b id="wsS">${st.sec}″</b><span>预计时长</span></div><div><b id="wsN">${st.n}</b><span>句</span></div></div>
        <div class="wf-hl">
          <button data-hl="long" class="${WRS.hl.long ? 'on' : ''}"><i class="i-long"></i>太长，念起来喘<b id="wsL">${st.long}</b></button>
          <button data-hl="fact" class="${WRS.hl.fact ? 'on' : ''}"><i class="i-fact"></i>要你核实<b>${st.facts}</b></button>
          <button data-hl="mk" class="${WRS.hl.mk !== false ? 'on' : ''}"><i class="i-mk"></i>你划的重点（会放上屏幕）<b id="wsM">${st.mk}</b></button>
          <button data-hl="kw" class="${WRS.hl.kw ? 'on' : ''}"><i class="i-kw"></i>重点词（字幕会高亮）<b>${st.kw}</b></button></div></div>
      ${(Array.isArray(V.facts_to_check) ? V.facts_to_check : []).length ? `<div class="wf-card"><p class="wf-h">要你核实</p>${V.facts_to_check.map((f) => { const id = (String(f).match(/L\d+/) || [''])[0];
        return `<div class="wf-issue">${id ? `<span class="tag">${esc(id)}</span>` : ''}<div>${esc(String(f).replace(/^L\d+\s*中?/, ''))}${id ? `<br><button data-jump="${esc(id)}">跳到这句</button>` : ''}</div></div>`; }).join('')}</div>` : ''}
      ${(Array.isArray(V.materials_needed) ? V.materials_needed : []).length ? `<div class="wf-card"><p class="wf-h">要准备的素材</p><ul class="wf-mat">${V.materials_needed.map((x) => `<li>${esc(x)}</li>`).join('')}</ul></div>` : ''}
    </aside>
    <footer class="wf-foot"><span><b id="wfC">${st.chars}</b> 字</span><span>约 <b id="wfS">${st.sec}</b> 秒</span><span>长句 <b id="wfL">${st.long}</b></span><span>要核实 <b>${st.facts}</b></span><span class="sp"></span><span>回车分句 · 句首退格合并 · ⌘K 唤起底部 Agent 改稿</span></footer>`;
  wrVoiceBind(facts);
}

function wrVoiceBind(facts) {
  const V = WRS.st.voice, doc = $('#wfDoc'), desk = $('#wfDesk'), pane = $('#wrPane');   // pane：标题区的「重起标题」按钮和自检结果在这一层里找
  const lineOf = (n) => { while (n && n !== doc) { if (n.classList && n.classList.contains('ln')) return n; n = n.parentNode; } return null; };
  const byId = (id) => V.lines.find((l) => l.id === id);
  const rerender = (p) => { if (!p) return; const l = byId(p.dataset.id); if (!l) return; if (WRS.dirty.has(l.id) || WRS.saving) return; p.innerHTML = wrLineHTML(l, facts); };
  const touched = (p) => { const l = byId(p.dataset.id); if (!l) return; if (wrLineText(p) !== l.text) { WRS.dirty.add(l.id); wrSavedState('dirty'); clearTimeout(WRS.timer); WRS.timer = setTimeout(wrSave, 1200); } };
  doc.addEventListener('input', () => { const p = lineOf(getSelection().anchorNode); if (p) touched(p); wrLiveStats(); });
  doc.addEventListener('beforeinput', (e) => {
    const s = getSelection(); if (!s.rangeCount) return;
    const a = lineOf(s.anchorNode), f = lineOf(s.focusNode);
    if (a !== f && /^(insert|delete)/.test(e.inputType)) { e.preventDefault(); wrNote('warn', '一次只能改一句里的字；要删整句，把那句的字删空再按退格'); }
  });
  doc.addEventListener('paste', (e) => { e.preventDefault(); const t = (e.clipboardData.getData('text/plain') || '').replace(/\s*\n+\s*/g, ''); document.execCommand('insertText', false, t); });
  doc.addEventListener('keydown', async (e) => {
    const p = lineOf(getSelection().anchorNode); if (!p) return;
    if (e.key === 'Enter' && !e.isComposing) {
      e.preventDefault(); const t = wrLineText(p), k = wrCaret(p), before = t.slice(0, k).trim(), after = t.slice(k).trim();
      if (!await wrSave()) return; WRS.focusAfter = p.dataset.id;
      await wrStruct({ changes: before && before !== byId(p.dataset.id).text ? [{ id: p.dataset.id, after: before }] : [], insert_after: p.dataset.id, text: before ? (after || '（新句子）') : '（新句子）', role: byId(p.dataset.id).role });
    } else if (e.key === 'Backspace' && getSelection().isCollapsed && wrCaret(p) === 0) {
      e.preventDefault(); const t = wrLineText(p), prev = p.previousElementSibling && p.previousElementSibling.classList.contains('ln') ? p.previousElementSibling : (p.previousElementSibling && p.previousElementSibling.previousElementSibling);
      if (!prev || !prev.classList.contains('ln')) return;
      if (!t) WRS.dirty.delete(p.dataset.id);
      if (!await wrSave()) return; WRS.focusEnd = prev.dataset.id;
      await wrStruct({ changes: t ? [{ id: prev.dataset.id, after: wrLineText(prev) + t }] : [], delete: [p.dataset.id] });
    } else if (e.key === 'Delete' && getSelection().isCollapsed && wrCaret(p) >= wrLineText(p).length) e.preventDefault();
  });
  document.onselectionchange = () => {
    if (!$('#wfDoc')) { document.onselectionchange = null; return; }
    const s = getSelection(); if (!s.rangeCount || !doc.contains(s.anchorNode)) return;
    const p = lineOf(s.anchorNode);
    if (WRS.cur && WRS.cur !== p && WRS.cur.isConnected) rerender(WRS.cur);
    WRS.cur = p;
    const pop = $('#wfPop');
    $$('.ln.sel', doc).forEach((x) => x.classList.remove('sel'));
    if (s.isCollapsed) { WRS.sel = new Set(); pop.hidden = true; }
    else {
      const r = s.getRangeAt(0); WRS.sel = new Set($$('.ln', doc).filter((x) => r.intersectsNode(x)).map((x) => x.dataset.id));
      $$('.ln', doc).forEach((x) => { if (WRS.sel.has(x.dataset.id)) x.classList.add('sel'); });
      const rc = r.getBoundingClientRect(), pc = doc.parentNode.getBoundingClientRect();
      pop.hidden = false; pop.style.top = (rc.top - pc.top - 52) + 'px'; pop.style.left = Math.max(0, Math.min(rc.left - pc.left, pc.width - 380)) + 'px';
    }
    const mb = $('#wfPop [data-mark]'); WRS.markSel = null;
    if (mb) {
      const t = s.toString().replace(/\s+/g, ' ').trim(), only = WRS.sel.size === 1 ? byId([...WRS.sel][0]) : null;
      if (only && t && t.length <= 16 && only.text.includes(t)) { WRS.markSel = { id: only.id, t }; mb.hidden = false; mb.textContent = (only.marks || []).includes(t) ? '取消重点' : '划重点'; }
      else mb.hidden = true;
    }
    if (window.OD_AGENT && typeof window.OD_AGENT.sync === 'function') window.OD_AGENT.sync();
  };
  $('#wfPop [data-mark]').onmousedown = async (e) => {   // 12-11 划重点：选中的词变成重点词（字幕高亮，导演稿放上屏幕）
    e.preventDefault(); e.stopPropagation(); const m = WRS.markSel; if (!m) return;
    if (!await wrSave()) return; const l = byId(m.id); const has = (l.marks || []).includes(m.t);
    const next = has ? (l.marks || []).filter((x) => x !== m.t) : [...(l.marks || []), m.t];
    try {
      const r = await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/voice-save`, { marks: { [m.id]: next } });
      const nl = r.voice.lines.find((x) => x.id === m.id); l.marks = nl.marks || []; l.keywords = nl.keywords || [];
      const p = $(`.ln[data-id="${m.id}"]`, doc); if (p) p.innerHTML = wrLineHTML(l, facts);
      getSelection().removeAllRanges(); $('#wfPop').hidden = true; wrLiveStats();
      wrNote('ok', has ? `「${esc(m.t)}」不再是重点` : `「${esc(m.t)}」划成重点了：字幕里会高亮${WRS.st.director ? '；导演稿要在「导演稿」里勾这句「重配选中句子」才会把它放上屏幕' : '，写导演稿时会把它做成屏幕上的文字'}`);
    } catch (er) { wrNote('err', esc(er.message)); }
  };
  $$('#wfPop button[data-q]').forEach((b) => b.onmousedown = async (e) => { e.preventDefault();
    $('#wfPop').hidden = true;
    if (!b.dataset.q) {
      if (window.OD_AGENT && typeof window.OD_AGENT.focusInput === 'function') window.OD_AGENT.focusInput();
      return;
    }
    if (!await wrSave()) return;
    if (window.OD_AGENT && typeof window.OD_AGENT.send === 'function') {
      window.OD_AGENT.sync();
      window.OD_AGENT.send(b.dataset.q);
    }
  });
  $$('.wf-ol li').forEach((li) => li.onclick = () => { const h = $('#wch-' + li.dataset.ch); if (h) desk.scrollTo({ top: h.offsetTop - 40, behavior: 'smooth' }); $$('.wf-ol li').forEach((x) => x.classList.toggle('on', x === li)); });
  $$('[name="wrT"]').forEach((r) => r.onchange = async () => {
    const opts = [...V.title_options]; const [t] = opts.splice(+r.value, 1); opts.unshift(t);
    try { const res = await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/voice-save`, { title_options: opts }); WRS.st.voice.title_options = res.voice.title_options; WRS.st.voice.title_check = res.voice.title_check;
      const tc = $('#wfTCheck', pane), tcHtml = wrTitleCheck(V); if (tc) tc.outerHTML = tcHtml; else if (tcHtml) $('.wf-rail [data-act="titles"]', pane).insertAdjacentHTML('afterend', tcHtml);   // 以前没有问题、现在有了：补上那一块
      $$('.wf-titles label').forEach((l) => l.classList.toggle('on', l.contains(r))); $('#wfTitle').textContent = $('#wfH1').textContent = wrTitle(); wrSavedState('ok'); } catch (e) { wrNote('err', esc(e.message)); } });
  $('.wf-rail [data-act="titles"]', pane).onclick = async () => {   // 12-17 重起标题：先存稿纸上的改动（标题要按最新的口播稿起），再让模型只换标题和封面大字
    if (!await wrSave()) return;
    await wrDo('titles', {}, null, () => {
      const j = wrLast('titles'), c = (WRS.st.voice || {}).title_check || {};
      if (j && j.status === 'error') return;   // 出错：横幅已经在说
      if (c.ok) wrNote('ok', `标题已重起${c.rounds > 1 ? '（自检没过，又重起了 ' + (c.rounds - 1) + ' 次）' : ''}，自检通过${WRS.st.has_publish ? '。发布文案里还是旧标题的话，到第 ③ 步重新生成' : ''}`);
      else wrNote('warn', `重起了 ${c.rounds} 次，还有必须改的：看左栏「标题自检」。可以再点一次「重起标题」，或者用「让 AI 改」说清楚要怎么换`);
    });
  };
  $$('[data-hl]').forEach((b) => b.onclick = () => { const k = b.dataset.hl; WRS.hl[k] = !WRS.hl[k]; b.classList.toggle('on', WRS.hl[k]); doc.classList.toggle('no-' + k, !WRS.hl[k]); });
  $$('[data-jump]').forEach((b) => b.onclick = () => { const p = $(`.ln[data-id="${b.dataset.jump}"]`, doc); if (!p) return; desk.scrollTo({ top: p.offsetTop - 160, behavior: 'smooth' }); p.classList.add('flash'); setTimeout(() => p.classList.remove('flash'), 1600); });
  const caretAt = (p, end) => { if (!p) return; const r = document.createRange(), txt = [...p.childNodes].filter((n) => !(n.nodeType === 1 && n.getAttribute('contenteditable') === 'false'));
    const n = end ? txt[txt.length - 1] : txt[0]; if (!n) return; r.selectNodeContents(n); r.collapse(!end); doc.focus(); const s = getSelection(); s.removeAllRanges(); s.addRange(r); };
  if (WRS.focusAfter) { const p = $(`.ln[data-id="${WRS.focusAfter}"]`, doc); let n = p && p.nextElementSibling; while (n && !n.classList.contains('ln')) n = n.nextElementSibling; caretAt(n, false); WRS.focusAfter = null; }
  if (WRS.focusEnd) { caretAt($(`.ln[data-id="${WRS.focusEnd}"]`, doc), true); WRS.focusEnd = null; }
  const cfi = $('[data-act="confirm-rewrite-inline"]', pane);
  if (cfi) cfi.onclick = () => wrConfirmAndRewriteDirector(false);
}

async function wrConfirmVoice() {
  if (!await wrSave()) return;
  try {
    await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/confirm`, {});
    WRS.tab = 'director';
    await wrLoad();
    wrNote('ok', '口播稿已确认，接下来生成导演稿配画面');
  } catch (e) { wrNote('err', esc(e.message)); }
}

async function wrConfirmAndRewriteDirector(askConfirm) {
  if (askConfirm && !await odConfirm('重写整篇导演稿？', '将按当前口播稿重新生成完整导演稿。旧稿会自动备份。', '重写导演稿')) return;
  if (!await wrSave()) return;
  try {
    if (WRS.st && WRS.st.voice && !WRS.st.voice.confirmed_at) {
      await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/confirm`, {});
    }
    WRS.tab = 'director';
    await wrLoad();
    wrNote('ok', '口播稿已确认，正在按最新口播稿重写导演稿…');
    wrDo('director', {});
  } catch (e) { wrNote('err', esc(e.message)); }
}

async function wrRevise(q) {
  const ins = (q || '').trim();
  if (!ins) {
    if (window.OD_AGENT && typeof window.OD_AGENT.focusInput === 'function') window.OD_AGENT.focusInput();
    return;
  }
  if (!await wrSave()) return; const pop = $('#wfPop'); if (pop) pop.hidden = true;
  if (window.OD_AGENT && typeof window.OD_AGENT.send === 'function') {
    window.OD_AGENT.sync();
    window.OD_AGENT.send(ins);
  }
}

function wrSavedState(s) {
  const el = $('#wfSaved'); if (!el) return;
  el.className = 'wf-saved ' + s;
  el.textContent = { ok: '已自动保存', dirty: '有改动，马上保存', saving: '保存中…', err: '保存失败，再按 ⌘S 试一次' }[s] || '';
}
async function wrSave() {
  clearTimeout(WRS.timer);
  if (WRS.saving) return WRS.saving;
  if (!WRS.dirty.size) return true;
  WRS.saving = wrFlush();
  try { return await WRS.saving; }
  finally { WRS.saving = false; }
}

async function wrFlush() {
  const doc = $('#wfDoc'), cid = WRS.cid, voice = WRS.st.voice;
  if (!doc || !cid) return false;
  try {
    while (WRS.dirty.size) {
      const edits = [...WRS.dirty].map(id => {
        const node = $(`.ln[data-id="${CSS.escape(id)}"]`, doc);
        const row = voice.lines.find(item => item.id === id);
        if (!node || !row) throw Error('无法定位修改的句子，请保留原文再重试');
        const after = wrLineText(node);
        if (!after) throw Error('空行请按退格键合并，或填入文字后再保存');
        return {id, before: row.text, after};
      }).filter(edit => edit.before !== edit.after);
      if (!edits.length) { WRS.dirty.clear(); break; }
      wrSavedState('saving');
      const result = await api(`/api/drafts/${encodeURIComponent(cid)}/ai/voice-save`, {changes: edits});
      if (cid !== WRS.cid) return false;
      const committed = new Map(edits.map(e => [e.id, e.after]));
      voice.lines = voice.lines.map(row => committed.has(row.id) ? {...row, text: committed.get(row.id)} : row);
      voice.confirmed_at = result.voice.confirmed_at;
      WRS.st.director_stale = !!WRS.st.director;
      for (const edit of edits) {
        const node = $(`.ln[data-id="${CSS.escape(edit.id)}"]`, doc);
        if (node && wrLineText(node) === edit.after) WRS.dirty.delete(edit.id);
      }
    }
    wrSavedState('ok');
    const go = $('.wf-top [data-go="director"]');
    if (go && !voice.confirmed_at) {
      go.textContent = WRS.st.director ? '确认并重写导演稿' : '确认口播稿';
      go.onclick = WRS.st.director ? () => wrConfirmAndRewriteDirector(false) : wrConfirmVoice;
    }
    return true;
  } catch (err) {
    wrSavedState('err');
    wrNote('err', esc(err.message));
    return false;
  }
}

async function wrStruct(b) {   // 分句 / 合并：结构改动直接存，然后整页重画
  try { await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/voice-save`, b); const keep = $('#wfDesk') ? $('#wfDesk').scrollTop : 0; await wrLoad(); if ($('#wfDesk')) $('#wfDesk').scrollTop = keep; }
  catch (e) { wrNote('err', esc(e.message)); }
}
function wrLiveStats() {
  const doc = $('#wfDoc'); if (!doc) return;
  const ts = $$('.ln', doc).map(wrLineText).filter((t) => wrPlain(t));
  const chars = ts.reduce((a, t) => a + wrPlain(t).length, 0), long = ts.filter((t) => wrPlain(t).length > WR_LONG).length, sec = Math.round(chars / 4.3);
  const mk = WRS.st.voice.lines.reduce((a, l) => a + (l.marks || []).length, 0);
  [['wsM', mk], ['wsC', chars], ['wfC', chars], ['wsS', sec + '″'], ['wfS', sec], ['wsL', long], ['wfL', long], ['wsN', ts.length]].forEach(([id, v]) => { const e = $('#' + id); if (e) e.textContent = v; });
}

// ---------- ② 导演稿 ----------
function wrDirector() {
  const S = WRS.st, V = S.voice, Dd = S.director, pane = $('#wrPane');
  if (!V) { pane.innerHTML = `<div class="banner warn big">先在「① 口播稿」里写好口播稿，再生成导演稿。</div>`; return; }
  if (!V.confirmed_at) {
    pane.innerHTML = `<div class="banner warn big" style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap"><span>口播稿已修改但还没确认，确认后即可按最新口播稿${Dd ? '重写' : '生成'}导演稿。</span><button class="btn primary" data-act="confirm-rewrite-dir">↻ 确认口播稿并${Dd ? '重写' : '生成'}导演稿</button></div>`;
    $('[data-act="confirm-rewrite-dir"]', pane).onclick = () => wrConfirmAndRewriteDirector(false);
    return;
  }
  const last = (S.log || []).filter((x) => x.task === 'director').slice(-1)[0];
  const errs = (last && last.errors) || [], warns = (last && last.warnings) || [];
  const picks = S.picks || [];
  if (!Dd || S.director_stale) {
    pane.innerHTML = `${picks.length ? `<div class="banner info big">会用上你指定的 ${picks.length} 个素材：${picks.map((x) => esc(x.kind + '「' + (x.label || x.title) + '」')).join('、')}</div>` : ''}
      <button class="btn primary big" data-act="director">🎬 AI 生成导演稿</button><p class="k">按确认的口播稿配画面、版式、转场、人物特效；生成后自动检查，有错自动返修。大约 1–3 分钟。</p>`;
    $('[data-act="director"]', pane).onclick = () => wrDo('director', {});
    return;
  }
  const nm = (x) => (typeof x === 'string' ? x : (x || {}).name || '');
  const chs = V.chapters || Dd.chapters || [];   // 老稿子的章节记的是序号：显示成「第 2 章 · 章节名」
  const firstMarked = Dd.lines.findIndex((l) => /^\d+$/.test(String(l.chapter || '')));
  const off = firstMarked > 0 && /开场|开头|引子|钩子/.test(chs[0] || '') ? 0 : 1;   // 章节表第一个是没编号的「开场」时，1 号章对应第二个名字
  const chName = (c) => (/^\d+$/.test(String(c)) ? `第 ${c} 章${chs[Number(c) - off] ? ' · ' + chs[Number(c) - off] : ''}` : `章节 · ${c}`);
  const vis = (l) => {
    if (l.type === 'layout') return `<b>${esc(l.layout || '')}</b>${l.style ? ` <span class="k">${esc(l.style)}</span>` : ''}<div class="k wrdata">${esc(JSON.stringify(l.data || {})).slice(0, 220)}</div>`;
    if (l.type === 'screen') return `🎬 录屏<div class="k">${esc(l.need || '')}</div>`;
    if (l.type === 'broll') return `<b class="wd-broll">素材空镜</b><div class="k">${esc(l.query || (l.data || {}).query || '')}</div><button class="wd-unb" data-unbroll="${esc(l.id)}">改回出镜</button>`;
    return `🙂 出镜${l.title ? `<div class="k">大字：${esc(typeof l.title === 'string' ? l.title : l.title.text || '')}</div>` : ''}`;
  };
  const chipX = (lid, kind, name, lab) => `<span class="chip wd-chip k-${kind}"><i>${lab}</i>${esc(name)}<button data-rm="${kind}" data-lid="${esc(lid)}" data-name="${esc(name)}" title="去掉">×</button></span>`;
  const camLab = (c) => ({ punch_in: '放大 1.15x', push_in: '缓推 1.12x', pull_out: '缓拉 1.0x' }[typeof c === 'string' ? c : (c && c.mode) || ''] || nm(c));
  const extra = (l) => [l.transition ? chipX(l.id, 'transition', nm(l.transition), '转场') : '', l.aroll_fx ? chipX(l.id, 'fx', nm(l.aroll_fx), '特效') : '', l.camera ? chipX(l.id, 'camera', camLab(l.camera), '运镜') : '',
    l.sticker ? chipX(l.id, 'sticker', nm(l.sticker), '贴纸') : '', ...(l.sfx || []).map((x) => chipX(l.id, 'sfx', x, '音效'))].join('');
  const kwcell = (l) => {   // 12-11 重点词：你划的（实心）+ AI 标的（浅色）；拖花字 / 文字动画到词上，说到这个词时屏幕弹出大字
    const ws = [...new Set([...(l.marks || []), ...(l.keywords || [])])];
    if (!ws.length) return '<span class="wd-hint">没有重点词</span>';
    const FX = l.kw_fx || {};
    return ws.map((w) => { const f = FX[w] || {}; const on = f.huazi || f.anim_in || f.anim_loop || f.anim_out;
      return `<div class="wd-kwc ${(l.marks || []).includes(w) ? 'mark' : ''} ${on ? 'on' : ''}" data-lid="${esc(l.id)}" data-word="${esc(w)}"><b>${esc(w)}</b>${on ? `<button class="wd-kwx" data-kwclear="${esc(l.id)}" data-word="${esc(w)}" title="去掉这个词的动效">×</button>` : ''}
        ${on ? `<small>${[f.huazi && '花字·' + f.huazi, f.anim_in && '入场·' + f.anim_in, f.anim_loop && '循环·' + f.anim_loop, f.anim_out && '出场·' + f.anim_out].filter(Boolean).map(esc).join('　')}</small>` : ''}</div>`; }).join('');
  };
  const nLayouts = new Set(Dd.lines.filter((l) => l.type === 'layout').map((l) => l.layout)).size;
  pane.innerHTML = `<div class="wd-grid"><div class="wd-main">
    ${errs.length ? `<div class="banner err big"><b>检查还有 ${errs.length} 个错误</b>（AI 已自动返修过，没改完）：<ul style="margin:6px 0 0 18px">${errs.map((x) => `<li>${esc(x.replace(/^✗ 错误：/, ''))}</li>`).join('')}</ul>勾选出错的句子点「重配选中句子」，或点 ✎ 手动改。</div>` : `<div class="banner ok big">✓ 导演稿检查通过 · ${Dd.lines.length} 句 · ${nLayouts} 种版式 · 包装 ${esc(Dd.packaging || '')}${Dd.style ? ' · 风格 ' + esc(Dd.style) : ''}</div>`}
    ${warns.length ? `<details class="pother"><summary>提醒 ${warns.length} 条</summary><ul>${warns.map((x) => `<li>${esc(x.replace(/^△ 提醒：/, ''))}</li>`).join('')}</ul></details>` : ''}
    <table class="wrtab"><thead><tr><th></th><th>口播</th><th>画面</th><th>重点词</th><th>转场 / 特效 / 运镜 / 贴纸 / 音效</th><th></th></tr></thead><tbody>
    ${Dd.lines.map((l) => `<tr class="${WRS.sel.has(l.id) ? 'sel' : ''}" data-lid="${esc(l.id)}"><td><label class="wrck"><input type="checkbox" data-sel="${l.id}" ${WRS.sel.has(l.id) ? 'checked' : ''}><b>${l.id}</b></label>${l.chapter ? `<div class="k wd-ch" title="这一章从这句开始">${esc(chName(l.chapter))}</div>` : ''}</td>
      <td class="wrtxt">${esc(l.text)}</td><td>${vis(l)}</td><td class="wd-kwcell">${kwcell(l)}</td><td class="wd-drop">${extra(l) || '<span class="wd-hint">拖素材到这一行</span>'}</td><td><button class="ib" data-edit="${l.id}" title="手动改这句的画面">✎</button></td></tr>`).join('')}</tbody></table>
    <div class="wrbar">
      <input type="text" id="wrIns2" placeholder="重配要求（可空）：比如「换成更有趣的版式」「这里用录屏」">
      <button class="btn" data-act="regen">重配选中句子</button>
      <button class="btn ghost" data-act="director">整篇重新生成</button>
      <button class="btn ghost" data-act="linked" ${S.has_linked ? '' : 'hidden'}>核对关联项目</button>
      <span style="flex:1"></span>
      <button class="btn primary" data-wtab2="publish">下一步：发布文案 →</button>
    </div></div>
    <aside class="wd-lib" id="wdLib"><div class="banner run big">读取素材库…</div></aside></div>`;
  $$('[data-sel]', pane).forEach((c) => c.onchange = () => { c.checked ? WRS.sel.add(c.dataset.sel) : WRS.sel.delete(c.dataset.sel); c.closest('tr').classList.toggle('sel', c.checked); wdHint(); });
  $('[data-act="linked"]', pane).onclick = async () => {
    const cid = WRS.cid;
    const base = `/api/drafts/${encodeURIComponent(cid)}/ai/linked`;
    try {
      const {rows} = await api(base, {});
      if (!rows.length) return wrNote('warn', '没有关联的独立轨道项目');
      for (const row of rows) {
        if (cid !== WRS.cid) return;
        const skipped = row.skipped.length ? `保留项目中已有修改或素材不匹配的部分，${row.skipped.join('、')}。` : '';
        const description = row.changes.length ? `将更新以下轨道或句子的关键词动画，${row.changes.join('、')}。` : '没有可直接同步的改动。';
        const ok = await odConfirm(row.title, description, row.changes.length ? '应用更新' : '知道了', {note:skipped});
        if (!ok || !row.changes.length || cid !== WRS.cid) continue;
        const receipt = await api(base + '-apply', {pid:row.pid, revision:row.revision});
        if (await odConfirm('已更新关联项目', '重新生成预览后生效，可立即撤销这次更新。', '撤销本次更新'))
          await api(base + '-undo', receipt);
      }
    } catch (err) { wrNote('err',esc(err.message)); }
  };
  $('[data-act="regen"]', pane).onclick = () => { if (!WRS.sel.size) return wrNote('warn', '先勾选要重配的句子'); wrDo('regen-lines', { ids: [...WRS.sel], instruction: $('#wrIns2').value.trim() }); };
  $('[data-act="director"]', pane).onclick = async () => { if (await odConfirm('重新生成导演稿？', '当前导演稿会先备份，再整篇替换。', '重新生成')) wrDo('director', {}); };
  $('[data-wtab2]', pane).onclick = () => { WRS.tab = 'publish'; wrDraw(); };
  $$('[data-edit]', pane).forEach((b) => b.onclick = () => wrEditLine(b.dataset.edit));
  $$('[data-rm]', pane).forEach((b) => b.onclick = () => wdRemove(b.dataset.lid, b.dataset.rm, b.dataset.name));
  $$('[data-unbroll]', pane).forEach((b) => b.onclick = async () => {
    try { const r = await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/line-visual`, { id: b.dataset.unbroll, visual: { type: 'aroll' } }); await wrLoad(); wrNote('ok', `${esc(b.dataset.unbroll)} 改回出镜了${r.synced ? '，已同步到项目' : ''}`); }
    catch (e) { wrNote('err', esc(e.message)); }
  });
  $$('.wd-kwc', pane).forEach((c) => {
    c.title = '点击配置花字/文字动画，也可从右侧直接拖入';
    c.ondragover = (e) => { if (!WRS.drag || !['huazi', 'textanim'].includes(WRS.drag.kind)) return; e.preventDefault(); e.stopPropagation(); c.classList.add('wd-over'); };
    c.ondragleave = () => c.classList.remove('wd-over');
    c.ondrop = (e) => { if (!WRS.drag || !['huazi', 'textanim'].includes(WRS.drag.kind)) return; e.preventDefault(); e.stopPropagation(); c.classList.remove('wd-over'); const it = WRS.drag; WRS.drag = null; wdApply([c.dataset.lid], { ...it, word: c.dataset.word }); };
    c.onclick = async (e) => {
      if (e.target.closest('[data-kwclear]')) return;
      const lid = c.dataset.lid, word = c.dataset.word;
      const l = Dd.lines.find((x) => x.id === lid); if (!l) return;
      if (!window.LIB || !window.LIB.kw_opts) { try { window.LIB = await api('/api/library'); } catch {} }
      const ko = (window.LIB || {}).kw_opts || {};
      const val = (l.kw_fx || {})[word] || {};
      const mkSel = (id, label, curVal, list) => {
        const items = Array.isArray(list) ? list : [];
        const has = curVal && items.some((x) => (x.name || x) === curVal);
        const opts = `<option value="">无</option>`
          + (curVal && !has ? `<option value="${esc(curVal)}" selected>${esc(curVal)}（当前）</option>` : '')
          + items.map((x) => { const nm = x.name || x; return `<option value="${esc(nm)}" ${nm === curVal ? 'selected' : ''}>${esc(nm)}${x.vip ? '（VIP）' : ''}</option>`; }).join('');
        return `<label class="f">${label}<select id="${id}">${opts}</select></label>`;
      };
      const b = modal(`<h2>关键词动画 · ${esc(lid)}「${esc(word)}」</h2>
        <p class="k" style="margin:0 0 10px">说到这个词时显示花字或文字动画。已有项目的独立轨道保留原剪辑。</p>
        <div class="row" style="gap:10px;flex-wrap:wrap">
          ${mkSel('wdkHz', '花字', val.huazi || '', ko.huazi)}
          ${mkSel('wdkIn', '入场动画', val.anim_in || '', ko.anim_in)}
          ${mkSel('wdkLoop', '循环动画', val.anim_loop || '', ko.anim_loop)}
          ${mkSel('wdkOut', '出场动画', val.anim_out || '', ko.anim_out)}
        </div>
        <div class="row" style="margin-top:14px;justify-content:flex-end;gap:8px">
          <button class="btn" onclick="closeModal()">取消</button>
          <button class="btn primary" id="wdkSave">保存动画</button>
        </div>`);
      $('#wdkSave', b).onclick = async () => {
        const nv = {};
        const hz = $('#wdkHz', b).value.trim(), ai = $('#wdkIn', b).value.trim(), al = $('#wdkLoop', b).value.trim(), ao = $('#wdkOut', b).value.trim();
        if (hz) nv.huazi = hz; if (ai) nv.anim_in = ai; if (al) nv.anim_loop = al; if (ao) nv.anim_out = ao;
        const fx = { ...(l.kw_fx || {}) };
        if (Object.keys(nv).length) fx[word] = nv; else delete fx[word];
        try {
          const r = await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/line-visual`, { id: lid, kw_fx: Object.keys(fx).length ? fx : null });
          closeModal(); await wrLoad();
          wrNote('ok', `已更新 ${esc(lid)}「${esc(word)}」的关键词动画${r.synced ? '并同步到项目' : ''}`);
        } catch (err) { toast(err.message, true); }
      };
    };
  });
  $$('[data-kwclear]', pane).forEach((b) => b.onclick = async () => {
    const l = Dd.lines.find((x) => x.id === b.dataset.kwclear) || {}; const fx = { ...(l.kw_fx || {}) }; delete fx[b.dataset.word];
    try { await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/line-visual`, { id: l.id, kw_fx: Object.keys(fx).length ? fx : null }); await wrLoad(); wrNote('ok', `「${esc(b.dataset.word)}」的动效去掉了`); } catch (e) { wrNote('err', esc(e.message)); }
  });
  $$('tr[data-lid]', pane).forEach((tr) => {
    tr.ondragover = (e) => { if (!WRS.drag) return; e.preventDefault(); tr.classList.add('wd-over'); };
    tr.ondragleave = () => tr.classList.remove('wd-over');
    tr.ondrop = (e) => { e.preventDefault(); tr.classList.remove('wd-over'); const it = WRS.drag; WRS.drag = null; if (it) wdApply([tr.dataset.lid], it); };
  });
  wdLib();
}

// 12-11 导演稿页右边的素材库：拖到句子上（或先勾句子再点）就写进导演稿；顶部小窗预览；收藏的排最前
const WD_TABS = [['sfx', '音效'], ['transition', '转场'], ['fx', '特效'], ['sticker', '贴纸'], ['huazi', '花字'], ['textanim', '动画'], ['layout', '版式']];
async function wdLib() {
  const el = $('#wdLib'); if (!el) return;
  if (!WRS.lib) { try { WRS.lib = await api('/api/director/library'); } catch (e) { el.innerHTML = `<div class="banner err big">素材库读不出来：${esc(e.message)}（重启一次「启动 OneDraft」）</div>`; return; } }
  if (!window.LIB) { try { window.LIB = await api('/api/library'); } catch (e) {} }
  WRS.sfxSrc = {}; ((window.LIB || {}).audio || []).filter((a) => a.sub === 'sound_effect' && a.cache_file).forEach((a) => { WRS.sfxSrc[a.name] = '/music/' + encodeURIComponent(a.cache_file); });
  if (WRS.libTab === 'broll') WRS.libTab = 'layout';
  const tab = WRS.libTab || 'sfx', q = (WRS.libQ || '').trim().toLowerCase(), favs = (WRS.lib.favs || {})[tab] || [];
  let items = (WRS.lib[tab] || []).map((x) => (typeof x === 'string' ? { name: x, label: x } : { label: x.label || x.name, ...x }));
  if (tab === 'layout') items.unshift({ name: '素材空镜', label: '素材空镜（素材站真实视频）', use: '按这句话自动写英文搜索词，剪辑时去 Pexels / Pixabay 找片铺满画面', kind: 'broll' });   // 12-11 空镜也是一种画面，放在版式最前面
  if (q) items = items.filter((x) => (x.name + ' ' + (x.label || '') + ' ' + (x.use || '')).toLowerCase().includes(q));
  const fav = favs.map((n) => items.find((x) => x.name === n)).filter(Boolean), rest = items.filter((x) => !favs.includes(x.name));
  const card = (x) => `<div class="wd-item ${tab === 'layout' ? 'wide' : ''} ${favs.includes(x.name) ? 'fav' : ''}" draggable="true" data-name="${esc(x.name)}" data-label="${esc(x.label)}" title="${esc(x.use || x.name)}">
      <button class="wd-star" data-star="${esc(x.name)}" title="${favs.includes(x.name) ? '取消收藏' : '收藏（排到最前）'}">${favs.includes(x.name) ? '<svg viewBox="0 0 24 24" width="14" height="14"><path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9 6.8 19.6l1-5.8L3.5 9.7l5.9-.9z" fill="currentColor"/></svg>' : '<svg viewBox="0 0 24 24" width="14" height="14"><path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9 6.8 19.6l1-5.8L3.5 9.7l5.9-.9z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>'}</button>
      <span class="wd-item-t">${x.sub ? `<em class="wd-sub">${esc(x.sub)}</em>` : ''}${x.vip ? '<em class="wd-vip">会员</em>' : ''}<b>${esc(x.label)}</b>${tab === 'layout' ? `<small>${esc(x.name)}${x.use ? ' · ' + esc(x.use) : ''}</small>` : ''}</span></div>`;
  el.innerHTML = `<div class="wd-prev" id="wdPrev">${wdPrevHTML(WRS.prev)}</div>
    <div class="wd-tabs">${WD_TABS.map(([k, n]) => `<button class="${k === tab ? 'on' : ''}" data-wdtab="${k}">${n}<sup>${(WRS.lib[k] || []).length}</sup></button>`).join('')}</div>
    <input type="search" id="wdQ" value="${esc(WRS.libQ || '')}" placeholder="搜${esc((WD_TABS.find((x) => x[0] === tab) || [])[1] || '')}">
    <div class="wd-tip" id="wdTip"></div>
    <div class="wd-items">${fav.length ? `<div class="wd-sec">收藏</div>${fav.map(card).join('')}<div class="wd-sec">全部</div>` : ''}${rest.slice(0, 300).map(card).join('') || (fav.length ? '' : '<div class="wd-tip">没有匹配的</div>')}</div>`;
  wdHint(); wdPrevBind();
  $$('[data-wdtab]', el).forEach((b) => b.onclick = () => { WRS.libTab = b.dataset.wdtab; WRS.libQ = ''; wdLib(); });
  const qi = $('#wdQ', el); qi.oninput = () => { WRS.libQ = qi.value; clearTimeout(WRS.libT); WRS.libT = setTimeout(() => { wdLib().then(() => { const n = $('#wdQ'); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } }); }, 200); };
  $$('.wd-item', el).forEach((it) => {
    const x = items.find((y) => y.name === it.dataset.name) || { name: it.dataset.name, label: it.dataset.label };
    const data = { kind: x.kind || tab, name: x.name, label: x.label, sub: x.sub };
    it.ondragstart = (e) => { WRS.drag = data; e.dataTransfer.setData('text/plain', data.name); e.dataTransfer.effectAllowed = 'copy'; document.body.classList.add('wd-dragging'); };
    it.ondragend = () => { document.body.classList.remove('wd-dragging'); setTimeout(() => { WRS.drag = null; }, 50); };
    it.onmouseenter = () => { clearTimeout(WRS.prevT); WRS.prevT = setTimeout(() => wdPreview({ ...x, kind: x.kind || tab }), 160); };
    it.onclick = (e) => {
      if (e.target.closest('.wd-star')) return;
      wdPreview({ ...x, kind: x.kind || tab }, true);
      if (WRS.sel.size) wdApply([...WRS.sel], data);
    };
  });
  $$('.wd-star', el).forEach((b) => b.onclick = async (e) => {
    e.stopPropagation(); const on = !favs.includes(b.dataset.star);
    try { const r = await api('/api/director/fav', { kind: tab, name: b.dataset.star, on }); WRS.lib.favs = r.favs; wdLib(); } catch (er) { wrNote('err', esc(er.message)); }
  });
}
function wdPrevHTML(x) {
  if (!x) return `<div class="wd-prev-empty">鼠标移到素材上，这里预览</div>`;
  const cap = `<div class="wd-prev-cap"><b>${esc(x.label || x.name)}</b><span>${esc({ sfx: '音效', transition: '转场', fx: '人物特效', sticker: '贴纸', layout: '版式', broll: '素材空镜', huazi: '花字 · 拖到重点词上', textanim: (x.sub || '文字动画') + ' · 拖到重点词上' }[x.kind])}</span></div>`;
  if (x.kind === 'sfx') return `<div class="wd-prev-sfx"><button class="wd-prev-play" data-psrc="${esc((WRS.sfxSrc || {})[x.name] || '')}">${WRS.playing === x.name ? '❚❚' : '▶'}</button><div class="wd-wave">${Array.from({ length: 28 }, (_, i) => `<i style="height:${20 + Math.round(Math.abs(Math.sin(i * 1.7 + x.name.length)) * 70)}%"></i>`).join('')}</div></div>${cap}`;
  if (x.kind === 'broll') return `<div class="wd-prev-empty">拖到句子上：按这句话写英文搜索词，剪辑时去 Pexels / Pixabay 找真实拍摄的视频铺满画面，口播变小窗</div>${cap}`;
  if (x.kind === 'layout') return `<div class="wd-prev-frame">${x.url ? `<iframe src="${esc(x.url)}" loading="lazy" tabindex="-1"></iframe>` : '<div class="wd-prev-empty">版式动画生成中…</div>'}</div>${cap}`;
  return `<div class="wd-prev-img ${x.kind === 'sticker' ? 'chk' : ''}">${x.img ? `<img src="${esc(x.img)}" alt="">` : `<div class="wd-prev-empty">${WRS.lib && !('favs' in WRS.lib) ? '后台还是旧版本，重启一次「启动 OneDraft」就能看到预览' : '剪映里还没缓存这个的预览图'}</div>`}</div>${cap}`;
}
async function wdPreview(x, click) {
  WRS.prev = x; const box = $('#wdPrev'); if (!box) return;
  if (x.kind === 'layout' && !x.url) {
    box.innerHTML = wdPrevHTML(x);
    try {
      const asp = ((WRS.st || {}).meta || {}).aspect || '9x16', sty = (((WRS.st || {}).director) || {}).style || 'handdrawn-notes';
      const r = await api('/api/preview-layout', { name: x.name, style: sty, aspect: asp }); if (WRS.prev !== x) return; x.url = r.url;
    } catch (e) { if (WRS.prev === x) box.innerHTML = `<div class="wd-prev-empty">这个版式预览不了：${esc(e.message)}</div>`; return; }
  }
  if (WRS.prev !== x) return;
  box.innerHTML = wdPrevHTML(x); wdPrevBind();
  if (x.kind === 'sfx' && click) wdPlay(x.name);
}
function wdPlay(name) {
  const src = (WRS.sfxSrc || {})[name]; if (!src) return wrNote('warn', '这个音效本机没有试听文件，剪映里能用');
  if (!WRS.au) { WRS.au = new Audio(); WRS.au.onended = () => { WRS.playing = null; const b = $('.wd-prev-play'); if (b) b.textContent = '▶'; }; }
  if (WRS.playing === name && !WRS.au.paused) { WRS.au.pause(); WRS.playing = null; }
  else { WRS.au.src = src; WRS.au.play().catch(() => wrNote('warn', '这个音效播放不了')); WRS.playing = name; }
  const b = $('.wd-prev-play'); if (b) b.textContent = WRS.playing === name ? '❚❚' : '▶';
}
function wdPrevBind() { const b = $('.wd-prev-play'); if (b && WRS.prev) b.onclick = () => wdPlay(WRS.prev.name); }
function wdHint() {
  const t = $('#wdTip'); if (!t) return;
  t.textContent = WRS.sel.size ? `已勾选 ${[...WRS.sel].join('、')}：点素材就加到这几句` : '拖到左边的句子上；或先勾选句子，再点素材 · 点星标收藏，常用的排最前';
}

async function wdApply(ids, it) {
  const lines = WRS.st.director.lines; const KN = { sfx: '音效', transition: '转场', fx: '人物特效', sticker: '贴纸', layout: '版式', broll: '素材空镜', huazi: '花字', textanim: '文字动画' };
  if (it.kind === 'huazi' || it.kind === 'textanim') {   // 12-11 重点词动效：写进这句的 kw_fx
    const slot = it.kind === 'huazi' ? 'huazi' : ({ 入场: 'anim_in', 循环: 'anim_loop', 出场: 'anim_out' })[it.sub] || 'anim_in';
    const done = [];
    for (const lid of ids) {
      const l = lines.find((x) => x.id === lid) || {}; const w = it.word || (l.marks || [])[0] || (l.keywords || [])[0];
      if (!w) continue;
      const fx = { ...(l.kw_fx || {}) }; fx[w] = { ...(fx[w] || {}), [slot]: it.name };
      try { await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/line-visual`, { id: lid, kw_fx: fx }); done.push(`${lid}「${w}」`); } catch (e) { return wrNote('err', esc(e.message)); }
    }
    await wrLoad();
    return wrNote(done.length ? 'ok' : 'warn', done.length ? `${KN[it.kind]}「${esc(it.label)}」用在了 ${esc(done.join('、'))}：成片里说到这个词时弹出大字` : '这几句没有重点词。先在口播稿里选中词语点「划重点」');
  }
  if (it.kind === 'broll') {   // 12-11 改成素材空镜：搜索词按这句话（或上面写的画面）自动改写成英文；用这份导演稿建的项目会同步
    let syn = 0, qs = [];
    for (const lid of ids) {
      try { const r = await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/line-broll`, { id: lid }); syn += r.synced || 0; qs.push(`${lid}「${r.query}」`); }
      catch (e) { return wrNote('err', esc(e.message)); }
    }
    await wrLoad();
    return wrNote('ok', `改成素材空镜：${esc(qs.join('、'))}${syn ? '，已同步到用这份导演稿建的项目' : ''}。到项目页的时间线里点这些句子的素材块，就能搜片、换片`);
  }
  if (it.kind === 'layout') return wrDo('regen-lines', { ids, instruction: `这几句的画面改用版式「${it.name}」（${it.label}），按这个版式的变量用这句的真实内容把 data 填好，其他字段不变` });
  let errs = 0;
  for (const lid of ids) {
    const l = lines.find((x) => x.id === lid) || {}; const b = { id: lid };
    if (it.kind === 'sfx') { const cur = l.sfx || []; if (cur.includes(it.name)) continue; b.sfx = [...cur, it.name]; b.sfx_reason = l.sfx_reason || `手动添加：${it.name}`; }
    else if (it.kind === 'transition') b.transition = it.name;
    else if (it.kind === 'fx') b.aroll_fx = it.name;
    else if (it.kind === 'sticker') b.sticker = it.name;
    try { const r = await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/line-visual`, b); errs = r.errors.length; }
    catch (e) { return wrNote('err', esc(e.message)); }
  }
  await wrLoad();
  wrNote(errs ? 'warn' : 'ok', `${KN[it.kind]}「${esc(it.label)}」加到了 ${ids.join('、')}${errs ? `；整篇检查还有 ${errs} 个错误，看上面的红色横幅` : ''}`);
}
async function wdRemove(lid, kind, name) {
  const l = WRS.st.director.lines.find((x) => x.id === lid) || {}; const b = { id: lid };
  if (kind === 'sfx') { b.sfx = (l.sfx || []).filter((x) => x !== name); if (!b.sfx.length) b.sfx_reason = null; }
  else b[{ transition: 'transition', fx: 'aroll_fx', camera: 'camera', sticker: 'sticker' }[kind]] = null;
  try { await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/line-visual`, b); await wrLoad(); wrNote('ok', `${esc(lid)} 去掉了「${esc(name)}」`); } catch (e) { wrNote('err', esc(e.message)); }
}

async function wrEditLine(id) {
  const sc = await fetch(`/files/scripts/${encodeURIComponent(WRS.cid)}/script.json?t=${Date.now()}`).then((r) => r.json());
  const l = sc.lines.find((x) => x.id === id); const pick = (k) => l[k] === undefined ? '' : JSON.stringify(l[k], null, 1);
  const box = modal(`<h2>✎ ${esc(id)} 的画面</h2><p class="k">${esc(l.text)}</p>
    ${['visual', 'camera', 'transition', 'aroll_fx', 'sticker', 'sfx'].map((k) => `<label class="f">${({ visual: '画面 visual（JSON）', camera: '出镜运镜（punch_in / push_in / pull_out）', transition: '转场', aroll_fx: '人物特效', sticker: '贴纸', sfx: '音效（JSON 数组）' })[k]}<textarea data-k="${k}" rows="${k === 'visual' ? 10 : 2}">${esc(pick(k))}</textarea></label>`).join('')}
    <div class="row" style="justify-content:flex-end;gap:8px"><button class="btn" id="wrBack">返回</button><button class="btn primary" id="wrSaveL">保存并检查</button></div>`);
  box.style.width = 'min(760px, 94vw)';
  $('#wrBack').onclick = () => openWriter(WRS.cid, 'director');
  $('#wrSaveL').onclick = async () => {
    const b = { id };
    for (const t of $$('[data-k]', box)) { const v = t.value.trim(); if (!v) { b[t.dataset.k] = null; continue; } try { b[t.dataset.k] = JSON.parse(v); } catch { b[t.dataset.k] = v.replace(/^"|"$/g, ''); } }
    try { const r = await api(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/line-visual`, b); toast(r.errors.length ? `保存了，但还有 ${r.errors.length} 个错误` : '保存了，检查通过', !!r.errors.length); openWriter(WRS.cid, 'director'); } catch (e) { toast(e.message, true); }
  };
}

// ---------- ③ 发布文案 · 封面 ----------
function wrPublish() {
  const S = WRS.st, pane = $('#wrPane');
  if (!S.voice) { pane.innerHTML = `<div class="banner warn big">先写口播稿。</div>`; return; }
  const lastCover = wrLast('cover');
  pane.innerHTML = `
    <div class="wrcols">
      <div class="wrcol"><h3>发布文案</h3>
        ${S.has_publish ? `<div class="banner ok big">✓ 发布文案已生成。关掉这个窗口，在草稿卡片上就能看到各平台的标题、正文、话题，每块都能改、能复制。</div>` : `<p class="k">按小红书 / 抖音 / B站各写一版：标题、正文、话题、置顶评论。</p>`}
        <button class="btn ${S.has_publish ? 'ghost' : 'primary big'}" data-act="publish">${S.has_publish ? '重新生成发布文案' : '✨ AI 写发布文案'}</button></div>
      <div class="wrcol"><h3>封面</h3>
        <p class="k">每种画幅生成 3 款。可直接导入自己的图片。</p>
        ${lastCover && lastCover.status === 'done' ? `<div class="banner ok big">✓ 出了 ${lastCover.result.images} 张图（${esc(lastCover.result.job)}），关掉窗口在卡片上看。</div>` : ''}
        <button class="btn primary" data-act="cover">AI 生成封面</button>
        <button class="btn" data-act="cover-import">导入封面</button>
        <input type="file" accept="image/png,image/jpeg,image/webp" hidden id="wrCoverFile"></div>
    </div>
    <div class="wrcol" style="margin-top:12px"><h3>让 AI 学你的修改</h3>
      <p class="k">你在工作台里改过的口播稿、发布文案都记下来了。点一下，AI 会总结成规律写进「修改记录」，以后每次写稿都会照做。</p>
      <button class="btn" data-act="learn">🧠 学习我的修改</button></div>`;
  $('[data-act="publish"]', pane).onclick = () => wrDo('publish', {});
  const cid = WRS.cid;
  const endpoint = `/api/drafts/${encodeURIComponent(cid)}/ai/cover`;
  const fileInput = $('#wrCoverFile', pane);
  $('[data-act="cover-import"]', pane).onclick = () => fileInput.click();
  fileInput.onchange = async () => {
    const file = fileInput.files[0];
    if (!file || cid !== WRS.cid) return;
    try {
      const res = await fetch(endpoint + '-upload', {method: 'POST', body: file});
      const info = await res.json();
      if (!res.ok || !info.ok) throw Error(info.error || '导入失败');
      toast('封面已导入草稿卡片');
    } catch (err) { wrNote('err',esc(err.message)); }
    finally { fileInput.value = ''; }
  };
  $('[data-act="cover"]', pane).onclick = async () => {
    if (!await wrSave() || cid !== WRS.cid) return;
    try {
      const info = await api(endpoint + '-info', {});
      if (cid !== WRS.cid) return;
      const detail = `${info.connection} · ${info.model}\n${info.sizes.join('、')}，每种画幅 3 张，共 ${info.count} 张。\n将发送封面文案并调用提示词模型和生图服务，可能产生费用。`;
      if (await odConfirm('确认生成封面？', detail, '确认生成') && cid === WRS.cid)
        await wrDo('cover', {confirmed:true,approved:info});
    } catch (err) { wrNote('err',esc(err.message)); }
  };
  $('[data-act="learn"]', pane).onclick = async () => {
    try { const j = await aiSubmit(`/api/drafts/${encodeURIComponent(WRS.cid)}/ai/learn`, {});
      toast('AI 正在学你的修改…'); watchJobs('learn', () => {}, (jobs) => { const x = jobs[0]; if (x && x.status === 'done') toast(`学到 ${x.result.rules} 条：${x.result.summary || ''}`); else if (x && x.status === 'error') toast(x.error, true); }); } catch (e) { toast(e.message, true); } };
}
