// 常用设置 → 创作者与目录（称呼、账号定位、剪映草稿目录、数据在哪）、交流群（进群文档）、关于（作者与联系方式）；首页第一次用的引导
// 这些值写进用户配置目录的 config.json，覆盖包内 workbench/config.json 的默认值。

function odGoCreator(which) {   // which：'creator'（默认，创作者与目录）| 'ai'（AI 模型，填 Key 的地方）
  showTab('presets');
  const host = document.getElementById('presetBody'); if (!host) return;
  const id = which === 'ai' ? 'ps-ai' : 'ps-creator';
  // 切到常用设置后，这一页不是一次画完的：先等素材库读回来才整页重画（并把滚动位置恢复成上一次离开时的），
  // 重画出来的各节（AI 模型、创作者与目录…）又是各自读完数据才填进来。所以滚早了都不行：
  //   · 重画前滚：滚的是上一回留下的旧节点，重画时节点被换掉，滚动也被打回原处，人就停在上次看的地方；
  //   · 重画后马上滚：落点是按各节还空着时的高度算的，内容一填进来目标就被挤到下面去了。
  // 这里的顺序：等重画完 → 先回到顶部 → 等这一页的高度不再变（各节都填完了）→ 再平滑滚到目标 → 之后高度又变了就补对一次。
  const old = host.firstElementChild, t0 = Date.now();
  let h = -1, same = 0, reset = false, posed = 0, done = 0;   // h / same：这一页的高度和它连续几次没变；posed：上一次对位置时的高度；done：滚到位的时刻
  const tick = () => {
    if (Date.now() - t0 > 6000 || (done && Date.now() - done > 1500)) return;   // 滚到位以后再盯 1.5 秒，没别的事就收工
    const s = document.getElementById(id), drawn = host.firstElementChild !== old;
    if (!s || !(drawn || Date.now() - t0 > 1500)) { setTimeout(tick, 60); return; }   // 等了 1.5 秒还没重画（比如素材库读出错）：有目标节就直接滚
    const hh = host.scrollHeight; same = hh === h ? same + 1 : 0; h = hh;
    if (!posed) {
      if (drawn && !reset) { reset = true; if (host.scrollTop) host.scrollTop = 0; }   // 重画完先回到顶部，别停在上一次看到的地方
      if (same < 3 && Date.now() - t0 < 2500) { setTimeout(tick, 60); return; }   // 高度还在变：等各节都填完
      s.scrollIntoView({ behavior: 'smooth', block: 'start' }); posed = hh; done = Date.now();
    } else if (hh !== posed) {   // 滚到位以后这一页的高度又变了（某一节这时才画完）：目标被挤走了就再对一次，直接到位
      const gap = parseFloat(getComputedStyle(s).scrollMarginTop) || 0;   // 每一节自带 10px 的 scroll-margin-top：滚到位时节顶边比这一页的顶边低这么多，不算偏
      if (Math.abs(s.getBoundingClientRect().top - host.getBoundingClientRect().top - gap) > 2) s.scrollIntoView({ block: 'start' });
      posed = hh;
    }
    setTimeout(tick, 60);
  };
  tick();
}

(function () {
  const host = document.getElementById('presetBody'); if (!host) return;
  new MutationObserver(() => {
    const nav = host.querySelector('.pnav'), bar = host.querySelector('#saveBar');
    if (!nav || host.querySelector('#ps-creator')) return;
    nav.insertAdjacentHTML('afterbegin', '<a href="#ps-creator">创作者与目录</a>');
    const sec = document.createElement('section'); sec.className = 'psec'; sec.id = 'ps-creator';
    const first = host.querySelector('.psec');
    if (first) first.parentNode.insertBefore(sec, first); else if (bar) bar.parentNode.insertBefore(sec, bar); else nav.nextElementSibling.appendChild(sec);
    renderCreator(sec);
    // 「交流群」排在「关于」前面：进群文档的入口
    nav.insertAdjacentHTML('beforeend', '<a href="#ps-community">交流群</a>');
    const cm = document.createElement('section'); cm.className = 'psec'; cm.id = 'ps-community';
    const cur = host.querySelectorAll('.psec'); cur[cur.length - 1].after(cm);
    renderCommunity(cm);
    // 「关于」排在最后一节：标语、作者、联系方式（内容来自包内 workbench/config.json 的 about）
    nav.insertAdjacentHTML('beforeend', '<a href="#ps-about">关于</a>');
    const about = document.createElement('section'); about.className = 'psec'; about.id = 'ps-about';
    const secs = host.querySelectorAll('.psec'); secs[secs.length - 1].after(about);
    renderAbout(about);
  }).observe(host, { childList: true, subtree: true });
})();

function odTilde(p) {
  return String(p || '').replace(/^\/Users\/[^/]+/, '~').replace(/^[A-Za-z]:\\Users\\[^\\]+/, '~');
}

async function renderCreator(sec) {
  let C;
  try { C = await api('/api/config'); window.APP_CFG = Object.assign({}, window.APP_CFG || {}, C); }
  catch (e) { sec.innerHTML = `<header><h2>创作者与目录</h2></header><div class="banner err big">读不到配置：${esc(e.message)}</div>`; return; }
  const WIN = C.platform === 'win32', openLabel = WIN ? '在资源管理器里打开' : '在访达里打开';
  const row = (k, label, hint) => `<div class="od-dir"><div><b>${label}</b><span class="k">${esc(odTilde(C[k] || ''))}${hint ? `<br>${hint}` : ''}</span></div>
    <button class="btn sm" data-odopen="${k === 'data_root' ? 'data' : k === 'conf_dir' ? 'conf' : ''}" ${k === 'models_dir' ? 'disabled' : ''}>${openLabel}</button></div>`;
  sec.innerHTML = `<header><h2>创作者与目录</h2><p>称呼和账号定位会写进所有写稿提示词；下面能找到你的文件都存在哪。</p></header>
    <div class="aigrid" style="grid-template-columns:1fr 1fr">
      <label>称呼<input id="odName" value="${esc(C.user_name || '')}" placeholder="留空时提示词里叫「作者」"></label>
      <label>装饰框署名<input id="odHandle" value="${esc(C.brand_handle || '')}" placeholder="@你的账号名（竖版装饰框底部，可空）"></label>
    </div>
    <label class="f" style="margin-top:10px">账号定位与口味
      <textarea id="odPersona" rows="3" placeholder="例如：一位讲 AI 工具和效率的创作者，受众是想把 AI 用进日常工作的职场人。喜欢：具体痛点、真实场景、能直接照做的步骤；不喜欢：空话、硬广、像教科书的讲法。">${esc(C.persona || '')}</textarea></label>
    <label class="f" style="margin-top:10px">剪映专业版草稿目录（「推送剪映」把草稿写到这里）
      <input id="odDrafts" value="${esc(C.drafts_dir || '')}" placeholder="留空 = 自动探测">
      <span class="k">自动探测会先找标准位置（${WIN ? '%LOCALAPPDATA%\\JianyingPro\\…\\com.lveditor.draft' : '~/Movies/JianyingPro/…/com.lveditor.draft'}），再找常用的自定义位置，选真正装着草稿的那个。${C.jianying_installed ? '' : `⚠️ 这台电脑上没找到剪映专业版（${WIN ? '%LOCALAPPDATA%\\JianyingPro\\Applications\\JianyingPro.exe' : '/Applications/JianyingPro.app'}）：剪辑和预览不受影响，「推送剪映」要等装好剪映再用。`}</span></label>
    <div class="row" style="margin-top:12px"><button class="btn primary" id="odSave">保存</button><span class="k" id="odMsg"></span></div>

    <h3 style="margin:22px 0 8px">文件在哪</h3>
    ${row('data_root', '数据目录', 'projects/（项目素材与成片）· scripts/（草稿）· breakdown/（对标库）· _work/（缓存）')}
    ${row('conf_dir', '配置目录', 'API Key、登录态、你改过的预设都在这里，不跟项目走')}
    ${row('models_dir', '转写模型', 'SenseVoice 本机离线模型（约 300 MB）')}
    ${C.legacy_config_available ? `<div class="row" style="margin-top:14px;gap:10px;flex-wrap:wrap"><button class="btn" id="odLegacy">从旧版 OneDraft 导入 API 配置</button><span class="k">旧版把 Key 存在 ~/.opencut/，这里把 ai_config.json 和 media_config.json 复制过来（已有的不覆盖）。</span></div>` : ''}`;
  $('#odSave', sec).onclick = async (e) => {
    e.target.disabled = true;
    try {
      await api('/api/config', { user_name: $('#odName', sec).value.trim(), brand_handle: $('#odHandle', sec).value.trim(), persona: $('#odPersona', sec).value.trim(), drafts_dir: $('#odDrafts', sec).value.trim() });
      window.APP_CFG = await api('/api/config'); toast('已保存'); renderCreator(sec);
    } catch (er) { $('#odMsg', sec).textContent = er.message; }
    e.target.disabled = false;
  };
  $$('[data-odopen]', sec).forEach((b) => b.onclick = async () => { try { await api('/api/open-folder', { which: b.dataset.odopen }); } catch (er) { toast(er.message, true); } });
  const lg = $('#odLegacy', sec); if (lg) lg.onclick = async () => { try { const r = await api('/api/config/import-legacy', {}); toast(r.copied.length ? `已导入：${r.copied.join('、')}` : '没有需要导入的'); } catch (er) { toast(er.message, true); } };
}

// 交流群：进群方式写在一份飞书文档里，这里只放入口
const OD_COMMUNITY_URL = 'https://ecn9ttbxaoyk.feishu.cn/docx/BL9OdRY81oGqSpxCSt8cQHFwnvd';
function renderCommunity(sec) {
  sec.innerHTML = `<header><h2>交流群</h2><p>一个人剪片子容易卡住，进来一起聊。</p></header>
    <div class="cmCard"><div>
      <h3>OneDraft AI 剪辑交流群</h3>
      <p>欢迎加入 OneDraft AI 剪辑交流群。用的时候卡在哪、觉得哪里不顺手、想要什么功能，都可以在群里直接说；剪出了满意的片子、摸出了好用的 AI 剪辑玩法，也欢迎拿来一起交流。新版本和新教程会第一时间在群里发。</p>
      <div class="cmTags"><span>提交使用反馈</span><span>交流 AI 剪辑玩法</span><span>晒片 · 找灵感</span></div></div>
      <a class="btn primary" href="${OD_COMMUNITY_URL}" target="_blank" rel="noopener">加群 ↗</a></div>`;
}

async function renderAbout(sec) {
  let C = {};
  try { C = await api('/api/config'); } catch (e) {}
  const A = C.about || {}, cs = A.contacts || [];
  const gh = (A.repo && !/OWNER/.test(A.repo)) ? { label: 'GitHub', value: 'onedraft', url: A.repo } : null;
  const contacts = gh ? [...cs, gh] : [...cs];
  const ICONS = { '微信': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M9.5 4.5c-3.3 0-6 2.2-6 5 0 1.6.9 3 2.3 3.9l-.6 1.9 2.1-1.1c.7.2 1.4.3 2.2.3h.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M12 20.5c3.6 0 6.5-2.1 6.5-4.8s-2.9-4.8-6.5-4.8-6.5 2.1-6.5 4.8c0 1.5.8 2.8 2.1 3.7l-.5 1.7 1.9-1c.9.3 1.9.4 3 .4z" stroke-linejoin="round"/></svg>',
    'B 站': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M7.5 5.5 5 3M16.5 5.5 19 3" stroke-linecap="round"/><rect x="3.5" y="5.5" width="17" height="13" rx="3.5"/><path d="M9 10.5v3M15 10.5v3" stroke-linecap="round"/></svg>',
    'B站': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M7.5 5.5 5 3M16.5 5.5 19 3" stroke-linecap="round"/><rect x="3.5" y="5.5" width="17" height="13" rx="3.5"/><path d="M9 10.5v3M15 10.5v3" stroke-linecap="round"/></svg>',
    'X（推特）': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M4.5 4.5 19.5 19.5M19.5 4.5l-15 15" stroke-linecap="round"/></svg>',
    'GitHub': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M12 3.5a8.5 8.5 0 0 0-2.7 16.6c.4.1.6-.2.6-.4v-1.6c-2.4.5-3-1-3-1-.4-1-1-1.3-1-1.3-.8-.5 0-.5 0-.5.9 0 1.4.9 1.4.9.8 1.4 2.2 1 2.7.8 0-.6.3-1 .6-1.3-2-.2-4-1-4-4.4 0-1 .3-1.8.9-2.4-.1-.3-.4-1.2.1-2.4 0 0 .7-.2 2.4.9a8.3 8.3 0 0 1 4.4 0c1.7-1.1 2.4-.9 2.4-.9.5 1.2.2 2.1.1 2.4.6.6.9 1.4.9 2.4 0 3.4-2 4.2-4 4.4.4.4.7 1 .7 2v2.6c0 .2.2.5.6.4A8.5 8.5 0 0 0 12 3.5z" stroke-linejoin="round"/></svg>' };
  const icon = (c) => ICONS[c.label] || '';
  sec.innerHTML = `<header><h2>关于 OneDraft</h2></header>
    <div class="abA">
      <div class="abA-banner"></div>
      <div class="abA-logo"><span class="dot"></span></div>
      <h3>${esc(C.brand_en || 'OneDraft')}</h3>
      <p class="abA-meta">${esc(A.tagline || '')}</p>
      <div class="abA-ver"><span class="abA-vtag">当前版本：v${esc(C.version || 'dev')}</span><button type="button" class="btn sm ghost" id="abCheckUpd">检查更新</button><span class="abA-updres" id="abUpdRes"></span></div>
      ${A.author ? `<div class="abA-author"><i>${esc(A.author[0] || '')}</i><div><b>${esc(A.author)}</b><span>独立开发 · ${esc(A.author)}的数字花园</span></div></div>` : ''}
      <div class="abA-cs">${contacts.map((c) => c.url
        ? `<a class="abA-c" href="${esc(c.url)}" target="_blank" rel="noopener">${icon(c)}<span><b>${esc(c.label)}</b>${esc(c.value)}</span></a>`
        : `<button type="button" class="abA-c" data-copy="${esc(c.value)}" title="点击复制微信号">${icon(c)}<span><b>${esc(c.label)}</b>${esc(c.value)}<em>点击复制</em></span></button>`).join('')}</div>
      <p class="abA-legal">${esc(A.copyright || '')}</p>
    </div>`;
  const dot = sec.querySelector('.abA-logo .dot');
  if (dot) { const svg = document.querySelector('.brand .dot svg'); if (svg) dot.innerHTML = svg.outerHTML; }
  sec.querySelectorAll('[data-copy]').forEach((b) => b.onclick = async () => { try { await navigator.clipboard.writeText(b.dataset.copy); toast('已复制微信号：' + b.dataset.copy); } catch { toast('微信号：' + b.dataset.copy); } });
  const chk = $('#abCheckUpd', sec), res = $('#abUpdRes', sec);
  if (chk && res) {
    chk.onclick = async () => {
      chk.disabled = true; chk.textContent = '检查中…'; res.innerHTML = '';
      const info = window.odCheckUpdate ? await window.odCheckUpdate(true) : { error: '不可用' };
      chk.disabled = false; chk.textContent = '检查更新';
      if (info.error) res.innerHTML = `<span class="err">检查失败：${esc(info.error)}</span>`;
      else if (info.has_update) {
        res.innerHTML = `<span class="new">发现新版本 v${esc(info.latest)}</span> <button type="button" class="btn sm primary" id="abDlUpd">查看并下载</button>`;
        $('#abDlUpd', res).onclick = () => window.odShowUpdateModal && window.odShowUpdateModal(info);
      } else {
        res.innerHTML = `<span class="ok">${info.is_dev ? `开发版（最新公开发布 v${esc(info.latest || '?')}）` : '已是最新版本'}</span>`;
      }
    };
  }
}

// 首页：还没配 AI 模型时给一条引导（剪映没装也顺带提一句）
(function () {
  const home = document.getElementById('homeBody'); if (!home) return;
  let dismissed = sessionStorage.getItem('od_setup_dismissed') === '1', busy = false;
  const check = async () => {
    if (dismissed || busy || home.querySelector('.od-setup') || !home.querySelector('.hm-hero')) return;
    busy = true;
    try {
      const [A, C] = [await api('/api/ai/config'), window.APP_CFG || await api('/api/config')];
      const hasKey = Object.values(A.providers || {}).some((p) => p.has_key);
      if (hasKey || dismissed || !document.getElementById('homeBody') || home.querySelector('.od-setup')) return;
      home.querySelector('.hm-hero').insertAdjacentHTML('beforebegin', `<div class="banner info big od-setup" style="margin-top:8px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
        <span style="flex:1;min-width:260px"><b>开始之前：</b>写稿和 AI 拆解要先填一个大模型的 API Key（转写、版式、剪辑都在本机跑，不需要）。${C.jianying_installed ? '' : ' 这台电脑还没找到剪映专业版，装好后才能用「推送剪映」。'}</span>
        <button class="btn primary" data-odsetup="go">去设置</button><button class="btn ghost" data-odsetup="x">先随便看看</button></div>`);
      $$('[data-odsetup]', home).forEach((b) => b.onclick = () => { if (b.dataset.odsetup === 'x') { dismissed = true; sessionStorage.setItem('od_setup_dismissed', '1'); } const n = home.querySelector('.od-setup'); if (n) n.remove(); if (b.dataset.odsetup === 'go') odGoCreator('ai'); });
    } catch (e) { } finally { busy = false; }
  };
  new MutationObserver(check).observe(home, { childList: true });
  check();   // home.js 排在本文件前面，首页多半已经渲染完，不会再有变动通知
})();
