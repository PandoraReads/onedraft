// OneDraft 复盘页（12-10 改版）：创作数据 / 视频数据 / 账号数据
const RV2 = { view: 'create', range: 90, acc: null };
try { RV2.view = localStorage.getItem('od-rv-view') || 'create'; } catch (e) {}
// 平台颜色跟着平台走，不随排序变（已用 dataviz 校验过的分类色）
const PLAT_COLOR = { '小红书': 'var(--s1)', '抖音': 'var(--s2)', 'B站': 'var(--s3)', '视频号': 'var(--s4)', 'YouTube': 'var(--s5)', '快手': 'var(--s6)' };
const rvN = (v) => v == null ? '—' : v >= 1e4 ? (v / 1e4).toFixed(v >= 1e5 ? 0 : 1) + '万' : String(Math.round(v));
const rvY = (v) => '¥' + Number(v || 0).toLocaleString('zh-CN');

async function renderReview() {
  const body = $('#reviewBody');
  body.innerHTML = `<div class="rv-top"><div class="seg rv-seg">${[['create', '创作数据'], ['video', '视频数据'], ['account', '账号数据']].map(([k, t]) => `<button data-v="${k}" class="${RV2.view === k ? 'on' : ''}">${t}</button>`).join('')}</div></div><div id="rvPane"></div>`;
  $$('.rv-seg button', body).forEach((b) => b.onclick = () => { RV2.view = b.dataset.v; try { localStorage.setItem('od-rv-view', RV2.view); } catch (e) {} renderReview(); });
  if (RV2.view === 'video') return renderReviewVideo();
  if (RV2.view === 'account') return rvAccount();
  return rvCreate();
}

// ---------------- 创作数据 ----------------
async function rvCreate() {
  const pane = $('#rvPane');
  let C; try { C = await api('/api/review/creation'); } catch (e) { pane.innerHTML = `<div class="banner err big">创作数据读不出来：${esc(e.message)}（重启一次「启动 OneDraft」）</div>`; return; }
  const T = C.totals;
  const tiles = ['collect', 'teardown', 'draft', 'director', 'cut', 'publish'].map((k) => {
    const t = T[k], d = t.week - t.last_week;
    return `<div class="rv-kpi"><span>${esc(t.name)}</span><b>${t.week}</b><i>本周 · 上周 ${t.last_week}${d ? `<em class="${d > 0 ? 'up' : 'dn'}">${d > 0 ? '▲' : '▼'} ${Math.abs(d)}</em>` : ''}</i><small>累计 ${t.all}</small></div>`;
  }).join('');
  const funnelKeys = ['collect', 'teardown', 'draft', 'voice', 'director', 'project', 'cut', 'push', 'publish'];
  const fmax = Math.max(1, ...funnelKeys.map((k) => T[k].all));
  const funnel = funnelKeys.map((k) => `<div class="rv-fr"><span>${esc(T[k].name)}</span><div class="rv-fb"><i class="c" style="--cc:${RV_STAGE_C[k]};width:${Math.max(T[k].all ? 1.5 : 0, T[k].all / fmax * 100)}%"></i></div><b>${T[k].all}</b></div>`).join('');
  const smalls = C.keys.map((k) => rvBars(C.dates, C.series[k.key], k.name, RV_STAGE_C[k.key])).join('');
  const U = C.usage;
  pane.innerHTML = `<div class="rv-kpis">${tiles}</div>
    <h2 class="rv-h">近 30 天每天做了多少</h2>
    <div class="rv-smalls">${smalls}</div>
    <div class="rv-two">
      <div class="rv-card"><h3>累计：从对标到发布</h3><div class="rv-funnel">${funnel}</div></div>
      <div class="rv-card"><h3>AI 用量（近 30 天）</h3>
        <div class="rv-ai"><div><b>${U.calls}</b><span>次调用</span></div><div><b>${rvN(U.in + U.out)}</b><span>tokens</span></div><div class="${U.fail ? 'bad' : ''}"><b>${U.fail}</b><span>次失败</span></div></div>
        ${Object.keys(U.by_task).length ? `<div class="rv-tasks">${Object.entries(U.by_task).sort((a, b) => b[1] - a[1]).map(([k, n]) => `<span>${esc(k)} <b>${n}</b></span>`).join('')}</div>` : '<div class="k" style="margin-top:10px">还没有通过工作台调用过模型。</div>'}
      </div>
    </div>`;
  rvHover(pane);
}

const RV_STAGE_C = { collect: 'var(--c-collect, var(--s2))', teardown: 'var(--c-director)', deep: 'var(--c-director)', draft: 'var(--c-voice)', voice: 'var(--c-voice)', director: 'var(--c-director)', project: 'var(--c-material)', cut: 'var(--c-periwinkle, var(--c-cut))', push: 'var(--c-cover)', publish: 'var(--c-publish)' };
function rvBars(dates, vals, name, color) {   // 小多图：每个指标一张 30 天柱图，同一种颜色，hover 看当天数字
  const W = 260, H = 70, n = vals.length, mx = Math.max(1, ...vals), bw = W / n;
  const sum = vals.reduce((a, b) => a + b, 0);
  const bars = vals.map((v, i) => {
    const h = v ? Math.max(3, v / mx * (H - 6)) : 0;
    return `<g class="rv-hit" data-tip="${dates[i].slice(5)}：${v}"><rect x="${i * bw}" y="0" width="${bw}" height="${H}" fill="transparent"/>${v ? `<rect x="${i * bw + 1}" y="${H - h}" width="${Math.max(1, bw - 2)}" height="${h}" rx="2" class="rv-bar c" style="--cc:${color || 'var(--c-cut)'}"/>` : ''}</g>`;
  }).join('');
  return `<div class="rv-sm"><div class="rv-smh"><span>${esc(name)}</span><b>${sum}</b></div>
    <svg viewBox="0 0 ${W} ${H + 14}" preserveAspectRatio="none" class="rv-svg"><line x1="0" x2="${W}" y1="${H}" y2="${H}" class="rv-base"/>${bars}
    <text x="0" y="${H + 12}" class="rv-ax">${dates[0].slice(5)}</text><text x="${W}" y="${H + 12}" text-anchor="end" class="rv-ax">今天</text></svg></div>`;
}

function rvHover(root) {
  let tip = $('#rvTip'); if (!tip) { tip = document.createElement('div'); tip.id = 'rvTip'; tip.className = 'rv-tip'; document.body.appendChild(tip); }
  $$('.rv-hit', root).forEach((g) => {
    g.onmousemove = (e) => { tip.innerHTML = g.dataset.tip; tip.style.display = 'block'; tip.style.left = e.clientX + 12 + 'px'; tip.style.top = e.clientY - 34 + 'px'; };
    g.onmouseleave = () => { tip.style.display = 'none'; };
  });
}

// ---------------- 账号数据 ----------------
let rvAccountTimer, rvAccountRequest = 0;
const rvAccountVisible = () => state.tab === 'review' && RV2.view === 'account' && !document.hidden;
function refreshAccountOnReturn() {
  if (rvAccountVisible()) rvAccount();
}
window.addEventListener('focus', refreshAccountOnReturn);
document.addEventListener('visibilitychange', refreshAccountOnReturn);

async function rvAccount() {
  if (!rvAccountVisible()) return;
  clearTimeout(rvAccountTimer);
  const request = ++rvAccountRequest;
  const pane = $('#rvPane');
  const current = () => request === rvAccountRequest && pane?.isConnected && rvAccountVisible();
  let A, S;
  try {
    A = await api('/api/review/accounts');
    S = A.binding || await api('/api/accounts/status');
  } catch (e) {
    if (!current()) return;
    pane.innerHTML = `<div class="banner err big">账号数据暂时无法读取，正在重试。${esc(e.message)}</div>`;
    rvAccountTimer = setTimeout(rvAccount, 3000);
    return;
  }
  if (!current()) return;
  if (S.platforms.some(p => p.busy)) rvAccountTimer = setTimeout(rvAccount, 1000);
  const accs = A.mock ? [] : A.accounts, withF = accs.filter((a) => (a.followers || []).length);
  const sumInc = (m) => m.items.reduce((s, x) => s + (x.amount || 0), 0);
  const days = RV2.range;
  const bindCards = S.platforms.map((p) => {
    const st = p.busy ? ['run', p.bound && p.busy === '读取中' ? '已绑定 · 读取中' : p.busy] : !p.bound ? ['', '未绑定'] : p.status === 'expired' ? ['err', '登录过期'] : p.status === 'error' ? ['err', '读取出错'] : p.status === 'partial' ? ['warn', '已登录，粉丝数待对接'] : ['ok', '已绑定'];
    return `<div class="rv-bind ${st[0]}"><div class="rv-bindh"><i style="background:${PLAT_COLOR[p.name] || 'var(--soft)'}"></i><b>${esc(p.name)}</b><span class="rv-bst ${st[0]}">${esc(st[1])}</span></div>
      <div class="rv-bindm">${p.bound ? `${[p.nick, p.fans != null ? '粉丝 ' + rvN(p.fans) : ''].filter(Boolean).map(esc).join(' · ') || '已登录'}<br><span class="k">${p.last_fetch ? '上次读取 ' + esc(p.last_fetch.slice(5, 16)) : '还没读取'}</span>` : '<span class="k">扫码登录创作者后台后，每天自动读粉丝和收入</span>'}</div>
      ${p.msg ? `<div class="rv-bmsg">${esc(p.msg)}</div>` : ''}
      <div class="rv-bindb">${p.busy ? '' : !p.bound || p.status === 'expired' ? `<button class="btn ${p.bound ? '' : 'primary'}" data-acc="bind" data-p="${p.key}" ${S.browser ? '' : 'disabled'}>${p.bound ? '重新绑定' : '扫码绑定'}</button>` : `<button class="btn" data-acc="fetch" data-p="${p.key}">立即读取</button><button class="btn ghost" data-acc="unbind" data-p="${p.key}">解绑</button>`}</div></div>`;
  }).join('');
  const lastMonth = (a) => a.income[a.income.length - 1];
  const kpis = withF.map((a) => {
    const f = a.followers, cur = f[f.length - 1].n, p30 = (f[f.length - 31] || f[0]).n, inc = lastMonth(a);
    return `<div class="rv-acc"><div class="rv-acch"><i style="background:${PLAT_COLOR[a.platform] || 'var(--soft)'}"></i><b>${esc(a.platform)}</b><span>${esc(a.name)}</span></div>
      <div class="rv-accn"><b>${rvN(cur)}</b><span>粉丝</span></div>
      <div class="rv-accs"><span>${f.length > 1 ? `近 ${Math.min(30, f.length - 1)} 天 <em class="${cur - p30 >= 0 ? 'up' : 'dn'}">${cur - p30 >= 0 ? '+' : ''}${rvN(cur - p30)}</em>` : '从今天开始记录'}</span>${inc ? `<span>${esc(inc.month.slice(5))} 月收入 <b>${rvY(sumInc(inc))}</b></span>` : ''}</div></div>`;
  }).join('');
  const incAccs = accs.filter((a) => a.income.length);
  const months = [...new Set(incAccs.flatMap((a) => a.income.map((m) => m.month)))].sort();
  const incRows = incAccs.map((a) => `<tr><td><i class="rv-dot" style="background:${PLAT_COLOR[a.platform] || 'var(--soft)'}"></i>${esc(a.platform)}</td>${months.map((mo) => { const m = a.income.find((x) => x.month === mo); return `<td class="num" title="${m ? esc(m.items.map((x) => `${x.src} ${rvY(x.amount)}${x.manual ? '（手动）' : ''}`).join('\n')) : ''}">${m ? rvY(sumInc(m)) : '—'}</td>`; }).join('')}</tr>`).join('');
  const lm = months[months.length - 1];
  const srcs = [...new Set(incAccs.flatMap((a) => a.income.flatMap((m) => m.items.map((x) => x.src))))];
  const srcRows = srcs.map((s) => `<tr><td>${esc(s)}</td>${incAccs.map((a) => { const m = a.income.find((x) => x.month === lm); const v = m ? m.items.filter((x) => x.src === s).reduce((t, x) => t + (x.amount || 0), 0) : 0; return `<td class="num">${v ? rvY(v) : '—'}</td>`; }).join('')}</tr>`).join('');
  const manual = A.manual || [];
  pane.innerHTML = `${!S.browser ? `<div class="banner warn big rv-inst">绑定账号要先装一次浏览器组件（Playwright + Chromium，约 150MB，只装一次）。<button class="btn primary" id="rvInstall">安装浏览器组件</button></div>` : ''}
    <div class="rv-binds">${bindCards}</div>
    ${kpis ? `<div class="rv-accs-grid">${kpis}</div>` : ''}
    ${withF.length ? `<div class="rv-card"><div class="rv-cardh"><h3>粉丝数</h3><div class="seg rv-range">${[30, 90].map((d) => `<button data-d="${d}" class="${days === d ? 'on' : ''}">${d} 天</button>`).join('')}</div></div>
      ${withF.length > 1 ? `<div class="rv-legend">${withF.map((a) => `<span><i style="background:${PLAT_COLOR[a.platform] || 'var(--soft)'}"></i>${esc(a.platform)}</span>`).join('')}</div>` : ''}
      ${withF.every((a) => a.followers.length < 2) ? '<div class="banner info big">每天读一次，攒到第二天就能看到曲线。</div>' : '<div id="rvLine"></div>'}</div>` : ''}
    <div class="rv-two">
      <div class="rv-card"><div class="rv-cardh"><h3>每月收入</h3><button class="btn primary" id="rvAddInc">＋ 录入平台外收入</button></div>
        ${months.length ? `<table class="rv-tab" style="margin-top:10px"><thead><tr><th>账号</th>${months.map((m) => `<th class="num">${esc(m)}</th>`).join('')}</tr></thead><tbody>${incRows}
        <tr class="tot"><td>合计</td>${months.map((mo) => `<td class="num">${rvY(incAccs.reduce((s, a) => { const m = a.income.find((x) => x.month === mo); return s + (m ? sumInc(m) : 0); }, 0))}</td>`).join('')}</tr></tbody></table>` : '<div class="k" style="margin-top:10px">还没有收入数据。平台内收入绑定后自动读；私单、课程这类点右上角录入。</div>'}</div>
      <div class="rv-card"><h3>${lm ? esc(lm) + ' 收入来源' : '收入来源'}</h3>${srcRows ? `<table class="rv-tab"><thead><tr><th>来源</th>${incAccs.map((a) => `<th class="num">${esc(a.platform)}</th>`).join('')}</tr></thead><tbody>${srcRows}</tbody></table>` : '<div class="k">—</div>'}</div>
    </div>
    ${manual.length ? `<div class="rv-card"><h3>手动录入的收入</h3><table class="rv-tab"><thead><tr><th>月份</th><th>账号</th><th>来源</th><th class="num">金额</th><th>备注</th><th></th></tr></thead><tbody>
      ${manual.slice().reverse().map((x) => `<tr><td>${esc(x.month)}</td><td>${esc(x.platform)}</td><td>${esc(x.src)}</td><td class="num">${rvY(x.amount)}</td><td class="k">${esc(x.note || '')}</td><td><button class="btn sm ghost" data-delinc="${esc(x.id)}">删除</button></td></tr>`).join('')}</tbody></table></div>` : ''}`;
  $$('.rv-range button', pane).forEach((b) => b.onclick = () => { RV2.range = +b.dataset.d; rvAccount(); });
  if ($('#rvLine')) rvLine($('#rvLine'), withF.filter((a) => a.followers.length > 1), days);
  const ins = $('#rvInstall'); if (ins) ins.onclick = async () => { ins.disabled = true; ins.textContent = '安装中…（几分钟，进度看右下角）'; try { const job = await aiSubmit('/api/accounts/install', {}); jobDock(); rvWatchAcc(job); } catch (e) { toast(e.message, true); ins.disabled = false; } };
  $$('[data-acc]', pane).forEach((b) => b.onclick = async () => {
    const act = b.dataset.acc, pl = b.dataset.p, nm = (S.platforms.find((x) => x.key === pl) || {}).name;
    if (act === 'unbind') { if (!await odConfirm('解绑账号？', `将清除${nm}在本机的登录状态。已记录的粉丝数据会保留。`, '解绑账号', {danger:true})) return; await api(`/api/accounts/${pl}/unbind`, {}); return rvAccount(); }
    b.disabled = true;
    try {
      const job = await aiSubmit(`/api/accounts/${pl}/${act}`, {});
      toast(job.status === 'queued' ? `${nm}任务已排队` : act === 'bind' ? `请在登录窗口完成${nm}绑定` : `正在读取${nm}数据`);
      jobDock();
      rvWatchAcc(job);
      if (current()) rvAccountTimer = setTimeout(rvAccount, 500);
    }
    catch (e) { toast(e.message, true); b.disabled = false; }
  });
  $('#rvAddInc').onclick = () => rvIncomeModal(S.platforms.map((p) => p.name));
  $$('[data-delinc]', pane).forEach((b) => b.onclick = async () => { if (!await odConfirm('删除收入记录？', '这条记录将从收入明细中移除。', '删除记录', {danger:true})) return; await api('/api/accounts/income/delete', { id: b.dataset.delinc }); rvAccount(); });
}

function rvWatchAcc(job) {
  let progress = null;
  watchJobs(job.target, (jobs) => {
    const latest = jobs.find(j => j.id === job.id);
    if (latest?.status === 'running' && progress !== latest.progress) {
      progress = latest.progress;
      refreshAccountOnReturn();
    }
  }, (jobs) => {
    const latest = jobs.find(j => j.id === job.id);
    if (latest?.status === 'error') toast(latest.error, true);
    if (latest?.status === 'done') toast(job.kind === 'acc-bind' ? '账号绑定成功' : '已完成');
    jobDock();
    refreshAccountOnReturn();
  });
}

function rvIncomeModal(plats) {
  const m = new Date().toISOString().slice(0, 7);
  const box = modal(`<h2 style="margin-top:0">录入平台外收入</h2>
    <div class="recg">
      <label class="f">月份<input type="text" id="riM" value="${m}" placeholder="2026-12"></label>
      <label class="f">算在哪个账号<select id="riP">${[...plats, '平台外'].map((p) => `<option>${esc(p)}</option>`).join('')}</select></label>
      <label class="f">来源<input type="text" id="riS" placeholder="私单商单 / 课程 / 咨询…" list="riSL"><datalist id="riSL"><option>私单商单</option><option>课程</option><option>咨询</option><option>带货</option></datalist></label>
      <label class="f">金额（元）<input type="text" id="riA" placeholder="3000"></label>
    </div>
    <label class="f" style="margin-top:12px">备注（选填）<input type="text" id="riN" placeholder="哪个品牌 / 哪条视频"></label>
    <div id="riE"></div>
    <div class="row" style="margin-top:18px;justify-content:flex-end"><button class="btn" onclick="closeModal()">取消</button><button class="btn primary" id="riOk">保存</button></div>`);
  box.style.width = 'min(640px, 94vw)';
  $('#riOk', box).onclick = async () => {
    try { await api('/api/accounts/income', { month: $('#riM').value, platform: $('#riP').value, src: $('#riS').value, amount: $('#riA').value, note: $('#riN').value }); closeModal(); toast('已记下'); rvAccount(); }
    catch (e) { $('#riE', box).innerHTML = `<div class="banner err big">${esc(e.message)}</div>`; }
  };
}

function rvLine(el, accs, days) {   // 多条折线：一根 y 轴（都是粉丝数），线尾直接标平台名，hover 竖线 + 各平台当天数值
  const W = Math.max(600, el.clientWidth || 1000), H = 280, L = 56, R = 70, TP = 12, B = 26;
  const ser = accs.map((a) => ({ name: a.platform, color: PLAT_COLOR[a.platform] || 'var(--soft)', pts: a.followers.slice(-days) }));
  const dates = ser[0].pts.map((p) => p.date);
  const mx = Math.max(...ser.flatMap((s) => s.pts.map((p) => p.n)));
  const nice = (v) => { const e = Math.pow(10, Math.floor(Math.log10(v))); return Math.ceil(v / e / (v / e > 5 ? 2 : 1)) * e * (v / e > 5 ? 2 : 1); };
  const top = nice(mx * 1.05), X = (i) => L + i / (dates.length - 1) * (W - L - R), Y = (v) => TP + (1 - v / top) * (H - TP - B);
  const grid = [0, .25, .5, .75, 1].map((f) => `<line x1="${L}" x2="${W - R}" y1="${Y(top * f)}" y2="${Y(top * f)}" class="rv-grid"/><text x="${L - 8}" y="${Y(top * f) + 4}" text-anchor="end" class="rv-ax">${rvN(top * f)}</text>`).join('');
  const xt = [0, Math.floor(dates.length / 2), dates.length - 1].map((i) => `<text x="${X(i)}" y="${H - 6}" text-anchor="${i === 0 ? 'start' : i === dates.length - 1 ? 'end' : 'middle'}" class="rv-ax">${dates[i].slice(5)}</text>`).join('');
  // 线尾标签：按 y 排开，避免重叠
  const ends = ser.map((s) => ({ s, y: Y(s.pts[s.pts.length - 1].n) })).sort((a, b) => a.y - b.y);
  for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 14) ends[i].y = ends[i - 1].y + 14;
  const lines = ser.map((s) => `<path d="${s.pts.map((p, i) => `${i ? 'L' : 'M'}${X(i).toFixed(1)},${Y(p.n).toFixed(1)}`).join('')}" fill="none" stroke="${s.color}" stroke-width="2" stroke-linejoin="round"/>`).join('');
  const labels = ends.map((e) => `<text x="${W - R + 8}" y="${e.y + 4}" class="rv-end">${esc(e.s.name)}</text>`).join('');
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" class="rv-line">${grid}${xt}${lines}${labels}<line id="rvX" class="rv-cross" y1="${TP}" y2="${H - B}" style="display:none"/><g id="rvDots"></g><rect x="${L}" y="${TP}" width="${W - L - R}" height="${H - TP - B}" fill="transparent" id="rvHit"/></svg>`;
  const svg = $('svg', el), hit = $('#rvHit', el), cross = $('#rvX', el), dots = $('#rvDots', el);
  let tip = $('#rvTip'); if (!tip) { tip = document.createElement('div'); tip.id = 'rvTip'; tip.className = 'rv-tip'; document.body.appendChild(tip); }
  hit.onmousemove = (e) => {
    const r = svg.getBoundingClientRect(), x = (e.clientX - r.left) * W / r.width;
    const i = Math.max(0, Math.min(dates.length - 1, Math.round((x - L) / (W - L - R) * (dates.length - 1))));
    cross.setAttribute('x1', X(i)); cross.setAttribute('x2', X(i)); cross.style.display = '';
    dots.innerHTML = ser.map((s) => `<circle cx="${X(i)}" cy="${Y(s.pts[i].n)}" r="4.5" fill="${s.color}" stroke="var(--panel)" stroke-width="2"/>`).join('');
    tip.innerHTML = `<b>${dates[i]}</b>` + ser.slice().sort((a, b) => b.pts[i].n - a.pts[i].n).map((s) => { const d = i ? s.pts[i].n - s.pts[i - 1].n : 0; return `<div><i style="background:${s.color}"></i>${esc(s.name)} <b>${s.pts[i].n.toLocaleString()}</b> <span>${d >= 0 ? '+' : ''}${d}</span></div>`; }).join('');
    tip.style.display = 'block'; tip.style.left = Math.min(innerWidth - 220, e.clientX + 14) + 'px'; tip.style.top = e.clientY - 20 + 'px';
  };
  hit.onmouseleave = () => { cross.style.display = 'none'; dots.innerHTML = ''; tip.style.display = 'none'; };
}
