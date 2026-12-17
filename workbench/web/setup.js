// 常用设置 → 创作者与目录（称呼、账号定位、剪映草稿目录、数据在哪）、关于（作者与联系方式）；首页第一次用的引导
// 这些值写进用户配置目录的 config.json，覆盖包内 workbench/config.json 的默认值。

function odGoCreator(which) {   // which：'creator'（默认，创作者与目录）| 'ai'（AI 模型，填 Key 的地方）
  showTab('presets');
  const id = which === 'ai' ? 'ps-ai' : 'ps-creator';
  const go = () => { const s = document.getElementById(id); if (!s) return false; s.scrollIntoView({ behavior: 'smooth', block: 'start' }); return true; };
  if (!go()) setTimeout(go, 400);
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
    // 「关于」排在最后一节：作者、联系方式、版本、许可（内容来自包内 workbench/config.json 的 about）
    nav.insertAdjacentHTML('beforeend', '<a href="#ps-about">关于</a>');
    const about = document.createElement('section'); about.className = 'psec'; about.id = 'ps-about';
    const secs = host.querySelectorAll('.psec'); secs[secs.length - 1].after(about);
    renderAbout(about);
  }).observe(host, { childList: true, subtree: true });
})();

async function renderCreator(sec) {
  let C;
  try { C = await api('/api/config'); window.APP_CFG = Object.assign({}, window.APP_CFG || {}, C); }
  catch (e) { sec.innerHTML = `<header><h2>创作者与目录</h2></header><div class="banner err big">读不到配置：${esc(e.message)}</div>`; return; }
  const ex = C.examples_installed || {}, exN = (ex.projects || []).length;
  const row = (k, label, hint) => `<div class="od-dir"><div><b>${label}</b><span class="k">${esc(odTilde(C[k] || ''))}${hint ? `<br>${hint}` : ''}</span></div>
    <button class="btn sm" data-odopen="${k === 'data_root' ? 'data' : k === 'conf_dir' ? 'conf' : ''}" ${k === 'models_dir' ? 'disabled' : ''}>在访达里打开</button></div>`;
  sec.innerHTML = `<header><h2>创作者与目录</h2><p>称呼和账号定位会写进所有写稿提示词；下面能找到你的文件都存在哪。</p></header>
    <div class="aigrid" style="grid-template-columns:1fr 1fr">
      <label>称呼<input id="odName" value="${esc(C.user_name || '')}" placeholder="留空时提示词里叫「作者」"></label>
      <label>装饰框署名<input id="odHandle" value="${esc(C.brand_handle || '')}" placeholder="@你的账号名（竖版装饰框底部，可空）"></label>
    </div>
    <label class="f" style="margin-top:10px">账号定位与口味（写进提示词：内容方向、受众、喜欢 / 不喜欢的写法）
      <textarea id="odPersona" rows="6" placeholder="例如：一位讲 AI 工具和效率的创作者，受众是想把 AI 用进日常工作的职场人。喜欢：具体痛点、真实场景、能直接照做的步骤；不喜欢：空话、硬广、像教科书的讲法。">${esc(C.persona || '')}</textarea></label>
    <label class="f" style="margin-top:10px">剪映专业版草稿目录（「推送剪映」把草稿写到这里）
      <input id="odDrafts" value="${esc(C.drafts_dir || '')}" placeholder="留空 = 自动探测">
      <span class="k">自动探测会先找标准位置（~/Movies/JianyingPro/…/com.lveditor.draft），再找常用的自定义位置，选真正装着草稿的那个。${C.jianying_installed ? '' : '⚠️ 这台电脑上没找到剪映专业版（/Applications/JianyingPro.app）：剪辑和预览不受影响，「推送剪映」要等装好剪映再用。'}</span></label>
    <div class="row" style="margin-top:12px"><button class="btn primary" id="odSave">保存</button><span class="k" id="odMsg"></span></div>

    <h3 style="margin:22px 0 8px">文件在哪</h3>
    ${row('data_root', '数据目录', 'projects/（项目素材与成片）· scripts/（草稿）· breakdown/（对标库）· _work/（缓存）')}
    ${row('conf_dir', '配置目录', 'API Key、登录态、你改过的预设都在这里，不跟项目走')}
    ${row('models_dir', '转写模型', 'SenseVoice 本机离线模型（约 300 MB）')}

    <h3 style="margin:22px 0 8px">示例</h3>
    <div class="row" style="gap:10px;flex-wrap:wrap"><button class="btn" id="odExamples">载入示例</button>
      <span class="k">${exN ? `已载入 ${exN} 个示例项目${(ex.scripts || []).length ? `、${ex.scripts.length} 张草稿` : ''}${(ex.breakdown || []).length ? `、${ex.breakdown.length} 条对标` : ''}；再点只会补缺的，不覆盖你改过的。` : '示范用的项目、草稿和对标条目，打开就能看到完整流程的样子。'}</span></div>
    ${C.legacy_config_available ? `<div class="row" style="gap:10px;margin-top:10px;flex-wrap:wrap"><button class="btn" id="odLegacy">从旧版 OneDraft 导入 API 配置</button><span class="k">旧版把 Key 存在 ~/.opencut/，这里把 ai_config.json 和 media_config.json 复制过来（已有的不覆盖）。</span></div>` : ''}`;
  $('#odSave', sec).onclick = async (e) => {
    e.target.disabled = true;
    try {
      await api('/api/config', { user_name: $('#odName', sec).value.trim(), brand_handle: $('#odHandle', sec).value.trim(), persona: $('#odPersona', sec).value.trim(), drafts_dir: $('#odDrafts', sec).value.trim() });
      window.APP_CFG = await api('/api/config'); toast('已保存'); renderCreator(sec);
    } catch (er) { $('#odMsg', sec).textContent = er.message; }
    e.target.disabled = false;
  };
  $$('[data-odopen]', sec).forEach((b) => b.onclick = async () => { try { await api('/api/open-folder', { which: b.dataset.odopen }); } catch (er) { toast(er.message, true); } });
  $('#odExamples', sec).onclick = async (e) => {
    e.target.disabled = true;
    try { const r = await api('/api/examples/import', {}); const n = (r.projects || []).length, s = (r.scripts || []).length, b = (r.breakdown || []).length;
      toast(n + s + b ? `已载入：${n} 个项目、${s} 张草稿、${b} 条对标` : '示例都已经在了'); await loadProjects(); renderCreator(sec); }
    catch (er) { toast(er.message, true); }
    e.target.disabled = false;
  };
  const lg = $('#odLegacy', sec); if (lg) lg.onclick = async () => { try { const r = await api('/api/config/import-legacy', {}); toast(r.copied.length ? `已导入：${r.copied.join('、')}` : '没有需要导入的'); } catch (er) { toast(er.message, true); } };
}

async function renderAbout(sec) {
  let C = {};
  try { C = await api('/api/config'); } catch (e) {}
  const A = C.about || {}, cs = A.contacts || [];
  const chip = (c) => c.url
    ? `<a class="od-c" href="${esc(c.url)}" target="_blank" rel="noopener"><b>${esc(c.label)}</b>${esc(c.value)}</a>`
    : `<button type="button" class="od-c" data-copy="${esc(c.value)}" title="点击复制"><b>${esc(c.label)}</b>${esc(c.value)}</button>`;
  sec.innerHTML = `<header><h2>关于 OneDraft</h2><p>${esc(A.tagline || '')}</p></header>
    <div class="od-about"><span class="dot"></span><div><b>${esc(C.brand_en || 'OneDraft')}</b><span class="k">版本 ${esc(C.version || '—')} · ${C.is_desktop ? '应用版' : '源码运行'} · ${esc(A.license || 'MIT')} 许可</span></div></div>
    ${A.author ? `<div class="od-ab-author"><b>作者</b>${esc(A.author)}</div>` : ''}
    <div class="od-cs">${cs.map(chip).join('')}${A.repo && !/OWNER/.test(A.repo) ? `<a class="od-c" href="${esc(A.repo)}" target="_blank" rel="noopener"><b>GitHub</b>onedraft</a>` : ''}</div>
    ${A.note ? `<p class="k" style="margin-top:10px">${esc(A.note)}</p>` : ''}
    <p class="k">${esc(A.copyright || '')} · 第三方来源与署名见 THIRD_PARTY.md · 剪映、CapCut 是字节跳动的产品，OneDraft 与它没有关联。</p>`;
  const svg = document.querySelector('.brand .dot svg'), dot = sec.querySelector('.od-about .dot');   // 用顶栏那个 Logo
  if (svg && dot) dot.innerHTML = svg.outerHTML;
  sec.querySelectorAll('[data-copy]').forEach((b) => b.onclick = async () => { try { await navigator.clipboard.writeText(b.dataset.copy); toast('已复制微信号：' + b.dataset.copy); } catch { toast('微信号：' + b.dataset.copy); } });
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
