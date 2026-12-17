// OneDraft 工作台 · 数据复盘
const RSTATE = { plat: '全部', sort: '播放', desc: true };
let REVIEW = null;
const fmtN = (v) => v == null || v === '' ? '—' : typeof v === 'number' ? (v >= 1e4 ? (v / 1e4).toFixed(v >= 1e5 ? 0 : 1) + '万' : String(v)) : esc(v);

async function renderReviewVideo() {
  const body = $('#rvPane') || $('#reviewBody');
  try { REVIEW = await api('/api/review'); } catch (e) { body.innerHTML = `<div class="banner err big">复盘数据读不出来：${esc(e.message)}。如果刚更新过工作台，请关掉「启动 OneDraft」的终端窗口再双击打开。</div>`; return; }
  const all = REVIEW.rows;
  const plats = [...new Set(all.map((r) => r.platform))];
  const rows = (RSTATE.plat === '全部' ? all : all.filter((r) => r.platform === RSTATE.plat)).slice();
  const val = (r, k) => k === '互动率' ? r.engage : k === '第1天' ? (r.d1 || {})['播放'] : k === '第7天' ? (r.d7 || {})['播放'] : k === '发布' ? (r.published_at || '') : (r.last || {})[k];
  rows.sort((a, b) => { const x = val(a, RSTATE.sort), y = val(b, RSTATE.sort); const nx = typeof x === 'number', ny = typeof y === 'number';
    if (nx && ny) return RSTATE.desc ? y - x : x - y; if (nx !== ny) return nx ? -1 : 1; return RSTATE.desc ? String(y ?? '').localeCompare(String(x ?? '')) : String(x ?? '').localeCompare(String(y ?? '')); });
  const sum = (k) => rows.reduce((s, r) => s + (typeof (r.last || {})[k] === 'number' ? r.last[k] : 0), 0);
  const engs = rows.map((r) => r.engage).filter((x) => x != null);
  const best = rows.filter((r) => typeof (r.last || {})['播放'] === 'number').sort((a, b) => b.last['播放'] - a.last['播放'])[0];
  const missing = rows.filter((r) => !r.n_snaps);
  const COLS = ['播放', '点赞', '收藏', '评论', '分享', '涨粉', '互动率', '第1天', '第7天'];
  const th = (k) => `<th class="srt ${RSTATE.sort === k ? 'on' : ''}" data-sort="${k}">${k}${RSTATE.sort === k ? (RSTATE.desc ? ' ↓' : ' ↑') : ''}</th>`;

  body.innerHTML = `${REVIEW.mock ? `<div class="banner warn big rv-mock">示例数据：还没有已发布视频的数据，下面是假数据，只用来看页面效果。草稿卡片填上发布链接后，这里会换成真实数据。</div>` : ''}<div class="toolbar">
      <div class="seg" id="rPlat">${['全部', ...plats].map((p) => `<button data-p="${p}" class="${RSTATE.plat === p ? 'on' : ''}">${p}</button>`).join('')}</div>
      <span style="flex:1"></span>
      <button class="btn" id="rRefresh">↻ 刷新 B站数据</button></div>
    ${all.length ? '' : `<div class="empty"><h2>还没有已发布的视频</h2><p>在「草稿」页的卡片里填上发布链接，视频就会出现在这里。B站链接会自动拉数据，小红书、抖音先在这里手动录入。</p></div>`}
    ${missing.length ? `<div class="banner warn big">有 ${missing.length} 条还没有数据：${missing.map((r) => `${esc(r.platform)}「${esc(r.title.slice(0, 14))}」`).join('、')}。点该行右边的「录入」填一下；B站的点「刷新 B站数据」。</div>` : ''}
    ${all.length ? `
    <div class="rtiles">
      <div class="rt"><span>已发布</span><b>${new Set(rows.map((r) => r.card)).size} 条视频</b><i>${rows.length} 个平台版本</i></div>
      <div class="rt"><span>总播放</span><b>${fmtN(sum('播放'))}</b><i>点赞 ${fmtN(sum('点赞'))} · 收藏 ${fmtN(sum('收藏'))}</i></div>
      <div class="rt"><span>平均互动率</span><b>${engs.length ? (engs.reduce((a, b) => a + b, 0) / engs.length).toFixed(2) + '%' : '—'}</b><i>(赞+藏+评+转+币) ÷ 播放</i></div>
      <div class="rt"><span>播放最高</span><b>${best ? fmtN(best.last['播放']) : '—'}</b><i>${best ? esc(best.platform + ' · ' + best.title.slice(0, 16)) : ''}</i></div>
    </div>
    <div class="rtwrap"><table class="rtab"><thead><tr><th>视频</th><th>平台</th>${th('发布')}${COLS.map(th).join('')}<th>更新</th><th></th></tr></thead><tbody>
      ${rows.map((r, i) => `<tr>
        <td class="rv">${r.cover ? `<img src="${r.cover}">` : '<span class="nocov"></span>'}<div><b>${esc(r.title)}</b><div class="rtags">${Object.entries(r.tags).filter(([k, v]) => v && !['画幅', '时长'].includes(k)).map(([k, v]) => `<span title="${k}">${esc(String(v).slice(0, 18))}</span>`).join('')}</div></div></td>
        <td>${r.link ? `<a href="${esc(r.link)}" target="_blank">${esc(r.platform)}</a>` : esc(r.platform)}</td>
        <td class="nw">${r.published_at ? esc(r.published_at.slice(5, 10)) + `<div class="k">${r.days != null ? r.days + ' 天' : ''}</div>` : '—'}</td>
        ${COLS.map((k) => `<td class="num">${k === '互动率' ? (r.engage != null ? r.engage + '%' : '—') : fmtN(val(r, k))}</td>`).join('')}
        <td class="nw k">${r.last.at ? esc(r.last.at.slice(5)) + (r.last.src === 'auto' ? ' 自动' : r.last.src === 'browser' ? ' 后台' : ' 手填') : '—'}</td>
        <td class="nw"><button class="btn sm" data-rec="${i}" ${r.mock ? "disabled" : ""}>录入</button> <button class="btn sm" data-airv="${esc(r.card)}" ${r.mock ? "disabled" : ""} title="AI 看数据找原因，提炼的规律写进修改记录，以后写稿照做">🧠 AI 复盘</button></td></tr>
        ${r.ai_review ? `<tr class="rvai"><td colspan="${COLS.length + 5}"><div class="banner info"><b>AI 复盘（${esc((r.ai_review.at || '').slice(5, 16))}）：</b>${esc(r.ai_review.summary || '')}${(r.ai_review.rules || []).length ? `<div class="k" style="margin-top:4px">已写进修改记录：${r.ai_review.rules.map((x) => esc(x.rule)).join('；')}</div>` : ''}</div></td></tr>` : ''}`).join('')}
    </tbody></table></div>
    <h2 class="sec" style="margin-top:26px">哪些做法更好</h2>
    <div class="banner info big">按平台分别比较：同一个包装 / 开头 / 结构 / 标题公式 / 题材的视频平均播放和互动率。每组少于 2 条时只是参考（灰色），不算规律。</div>
    <div class="rcmp">${REVIEW.compare.filter((g) => RSTATE.plat === '全部' || g.platform === RSTATE.plat).map((g) => { const mx = Math.max(...g.items.map((x) => x.avg_play), 1);
      return `<div class="rcg" data-plat="${esc(g.platform)}"><h4>${esc(g.platform)} · ${esc(g.factor)}</h4>${g.items.map((x) => `<div class="rci ${x.n < 2 ? 'weak' : ''}"><div class="rcl"><span>${esc(x.value)}</span><i>${x.n} 条</i></div>
        <div class="rcb"><i style="width:${Math.max(4, x.avg_play / mx * 100)}%"></i></div><div class="rcn">${fmtN(x.avg_play)}<small>${x.avg_engage != null ? ' · ' + x.avg_engage + '%' : ''}</small></div></div>`).join('')}</div>`; }).join('') || '<p style="color:var(--soft)">有播放数据之后这里会出现对比。</p>'}</div>` : ''}`;

  $$('#rPlat button').forEach((b) => b.onclick = () => { RSTATE.plat = b.dataset.p; renderReview(); });
  $$('[data-sort]', body).forEach((h) => h.onclick = () => { if (RSTATE.sort === h.dataset.sort) RSTATE.desc = !RSTATE.desc; else { RSTATE.sort = h.dataset.sort; RSTATE.desc = true; } renderReview(); });
  $('#rRefresh').onclick = async (e) => {
    const b = e.target; b.disabled = true; b.textContent = '正在拉取…';
    try { const r = await api('/api/review/refresh', {}); toast(r.errors.length ? `拉到 ${r.done} 条，${r.errors.length} 条失败：${r.errors[0]}` : `B站数据已更新 ${r.done} 条（1 小时内拉过的跳过）`, r.errors.length > 0); renderReview(); }
    catch (er) { toast(er.message, true); b.disabled = false; b.textContent = '↻ 刷新 B站数据'; } };
  $$('[data-rec]', body).forEach((b) => b.onclick = () => recordDialog(rows[+b.dataset.rec]));
  $$('[data-airv]', body).forEach((b) => b.onclick = async () => { b.disabled = true; b.textContent = 'AI 复盘中…';   // 12-10
    try { await aiSubmit(`/api/drafts/${encodeURIComponent(b.dataset.airv)}/ai/review`, {});
      watchJobs(b.dataset.airv, () => {}, (jobs) => { const x = jobs.find((j) => j.kind === 'review'); if (x && x.status === 'error') toast(x.error, true); else toast('AI 复盘完成'); renderReview(); }); }
    catch (er) { toast(er.message, true); b.disabled = false; b.textContent = '🧠 AI 复盘'; } });
}

function recordDialog(r) {
  const last = r.last || {};
  const ms = REVIEW.metrics.filter((m) => r.platform === 'B站' || !['投币', '弹幕'].includes(m));
  const box = modal(`<h2>录入数据：${esc(r.platform)} ·「${esc(r.title)}」</h2>
    <p style="color:var(--soft);margin-top:0">照创作者中心里看到的填，填多少算多少。数字可以写「1.2万」。每次录入都会另存一条，方便看增长。</p>
    <div class="recg">${ms.map((m) => `<label class="f">${m}<input type="text" data-m="${m}" placeholder="${last[m] != null ? '上次 ' + last[m] : ''}"></label>`).join('')}</div>
    <label class="f" style="margin-top:12px">数据截至<input type="text" id="recAt" value="${new Date().toLocaleString('sv-SE').slice(0, 16)}"></label>
    ${r.published_at ? '' : `<label class="f" style="margin-top:12px">发布时间（第一次录入时填，用来算第 1 天 / 第 7 天）<input type="text" id="recPub" placeholder="2026-12-05 20:00"></label>`}
    <div id="recE"></div>
    <div class="row" style="margin-top:18px;justify-content:flex-end"><button class="btn" onclick="closeModal()">取消</button><button class="btn primary" id="recOk">保存</button></div>`);
  box.style.width = 'min(720px, 94vw)';
  $('#recOk', box).onclick = async () => {
    const vals = {}; $$('[data-m]', box).forEach((i) => { if (i.value.trim()) vals[i.dataset.m] = i.value.trim(); });
    if (!Object.keys(vals).length) { $('#recE', box).innerHTML = '<div class="banner err big">至少填一项数据</div>'; return; }
    try {
      await api(`/api/drafts/${encodeURIComponent(r.card)}/stats`, { platform: r.platform, values: vals, at: $('#recAt', box).value.trim(), published_at: $('#recPub', box)?.value.trim() || undefined });
      closeModal(); toast('数据已保存'); renderReview();
    } catch (e) { $('#recE', box).innerHTML = `<div class="banner err big">${esc(e.message)}</div>`; }
  };
}
