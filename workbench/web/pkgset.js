// 12-11 项目页「剪辑设置」：包装是默认值，单项微调覆盖默认值；包装可以选「无」。
// 覆盖写在 project.json：pkg_over（标题 / 贴纸 / 音效 / 章节 / 口播特效）、caption_style（字幕样式 + 花字 + 气泡）、style_custom（版式风格）。
// 美颜、背景音乐、配音这些不属于包装，放在下面「其他」里。
var STYOPT = null;
var PS_CAP_TAB = 'main';
window.psSetCapTab = (tab) => { PS_CAP_TAB = tab === 'bi' ? 'bi' : 'main'; };
const PS_DENS = { off: '不加', low: '少', mid: '适中', high: '多' };

function psCapDemo(c, txt) {
  c = c || {};
  const sh = c.shadow ? (typeof c.shadow === 'object' && !Array.isArray(c.shadow)
    ? `text-shadow:0 2px ${Math.max(3, Math.round((c.shadow.diffuse || 16) / 3))}px ${c.shadow.color || 'rgba(0,0,0,.45)'};`
    : '') : '';
  const st = `font-family:${esc(c.font && c.font !== '系统' ? c.font : 'inherit')};color:${c.color || '#2B2622'};${c.bg ? `background:${c.bg.color};padding:2px 9px;border-radius:${Math.round((c.bg.round ?? 0.3) * 16)}px;` : ''}${c.stroke ? `-webkit-text-stroke:${Math.max(0.8, (c.stroke.width || 26) / 26)}px ${c.stroke.color};paint-order:stroke fill;` : ''}${sh}`;
  return `<span class="pscap" style="${st}">${txt || '先跑通，再<b style="color:' + ((c.keywords || {}).color || 'inherit') + '">存成 Skill</b>'}</span>`;
}
function psTitleDemo(t, name) {
  t = t || {}; const bd = Array.isArray(t.border) ? t.border : null;
  return `<span class="pscap ttl" style="font-family:${esc(t.font || 'inherit')};color:${t.color || '#fff'};${t.bg ? `background:${t.bg.color};padding:2px 10px;border-radius:6px;` : ''}${bd ? `-webkit-text-stroke:${Math.max(1, bd[1] / 25)}px ${bd[0]};paint-order:stroke fill;` : ''}">${esc(name || '标题样式')}</span>`;
}
// 浅色字没底色时给一块深底，不然看不见
function psLight(c) { const m = /^#?([0-9a-f]{6})$/i.exec((c || {}).color || ''); if (!m || (c || {}).bg) return false; const n = parseInt(m[1], 16); return ((n >> 16) * .3 + ((n >> 8) & 255) * .59 + (n & 255) * .11) / 255 > .75; }

// 当前生效的值（包装默认 / 单独改过的）
function psState(p, PK) {
  const over = p.pkg_over || {}, cs = p.caption_style || {};
  const pkgs = LIB.packaging || [];
  const capV = p.caption_variant || (PK.caption_variants || [])[0]?.id;
  const basePk = cs.pkg ? pkgs.find((k) => k.id === DirectorUI.packId(cs.pkg)) || PK : PK;
  const bvs = basePk.caption_variants || [{ id: '', name: basePk.name, captions: basePk.captions || {} }];
  const baseV = bvs.find((v) => v.id === (cs.pkg ? cs.variant : capV)) || bvs[0] || { captions: {} };
  const baseCap = baseV.captions || {};
  const isLand = p.aspect === '16x9';
  const lo = isLand && baseCap.landscape ? baseCap.landscape : null;
  const defFont = (lo && lo.font) || baseCap.font || '系统';
  const rawSize = (lo && lo.size != null) ? Number(lo.size) : (baseCap.size != null ? Number(baseCap.size) : 11.5);
  const defSize = isLand && !lo ? Math.round(rawSize * (baseCap.landscape_scale ?? 0.78) * 10) / 10 : rawSize;
  const defAnimIn = baseCap.karaoke ? '卡拉OK' : (baseCap.anim_in || '');
  const defAnimOut = baseCap.anim_out || '';
  const T = { ...(PK.titles || {}), ...(over.titles || {}) };
  const get = (k, sub, dflt) => (over[k] && typeof over[k] === 'object' && sub in over[k]) ? over[k][sub] : ((PK[k] || {})[sub] ?? dflt);
  const trs = get('chapter', 'transition', '');
  return {
    over, cs, baseV, basePk, baseCap,
    defFont, defSize, defAnimIn, defAnimOut,
    capMod: !!(cs.pkg || 'huazi' in cs || 'bubble' in cs),
    capFontMod: !!cs.font,
    capSizeMod: cs.size != null && cs.size !== '',
    capAnimMod: !!(cs.anim_in || cs.anim_out || cs.anim_loop || cs.clip_fx),
    T, titleMod: !!over.titles, landscape:isLand, defaultTitles:PK.titles||{},
    stickers: get('stickers', 'density', 'off'), stickersMod: !!over.stickers,
    sfx: get('sfx', 'density', 'mid'), sfxMod: !!over.sfx,
    chBar: over.chapter?.style || 'auto', chTr: Array.isArray(trs) ? trs.join(' / ') : trs, chMod: !!over.chapter,
    fx: 'aroll_fx' in over ? over.aroll_fx : PK.aroll_fx, fxMod: 'aroll_fx' in over,
    styleMod: !!p.style_custom,
    nMod: 0,
  };
}

function pkgSettingsHTML(p, PK, o) {
  const S = psState(p, PK), SCM = p.mode === 'screencast', TTSM = p.mode === 'tts';
  const mods = [S.capMod && '字幕样式', S.capFontMod && '字幕字体', S.capSizeMod && '字幕大小', S.capAnimMod && '字幕动画',
    S.titleMod && '标题样式', S.stickersMod && '贴纸', S.sfxMod && '音效', S.chMod && '章节', S.fxMod && '口播特效', Presenter.modified(p) && '口播小窗'].filter(Boolean);
  const pkgs = (LIB.packaging || []).slice().sort((a, b) => (a.id === 'none' ? -1 : b.id === 'none' ? 1 : 0));
  const chip = (k) => { const c = ((k.caption_variants || [])[0] || {}).captions || k.captions || {};
    return `<button type="button" class="pspk ${k.id === PK.id ? 'on' : ''} ${k.id === 'none' ? 'none' : ''}" data-pk="${esc(k.id)}" style="--tone:${PackControls.tone(k)}" title="${esc(k.desc || '')}">
      <i class="${psLight(c) ? 'psdk' : ''}">${k.id === 'none' ? '∅' : psCapDemo(c, 'Aa')}</i><b>${esc(k.id === 'none' ? '无' : k.name)}</b></button>`; };
  const badge = (on, key) => on ? `<span class="psmod">已单独改</span><button type="button" class="psreset" data-reset="${key}">恢复包装默认</button>` : `<span class="psdef">用包装的</span>`;
  const row = (label, key, mod, body) => `<div class="psrow ${mod ? 'mod' : ''}"><span class="psk">${label}</span><div class="psv">${body}</div><div class="psst">${badge(mod, key)}</div></div>`;
  const sel = (key, sub, cur, opts) => `<select data-over="${key}" ${sub ? `data-sub="${sub}"` : ''}>${opts.map(([v, n]) => `<option value="${esc(v)}" ${String(v) === String(cur) ? 'selected' : ''}>${esc(n)}</option>`).join('')}</select>`;
  const cs = S.cs, T = S.T;
  const demoCap = { ...S.baseCap, ...(cs.font ? { font: cs.font } : {}) };
  const capBody = `<span class="psdemo ${psLight(demoCap) ? 'psdk' : ''}">${psCapDemo(demoCap)}</span>
    <span class="psname">${esc(S.baseV.name || '')}${cs.pkg && DirectorUI.packId(cs.pkg) !== PK.id ? `<small>（来自「${esc(S.basePk.name)}」）</small>` : ''}</span>
    ${cs.huazi ? `<span class="pstag hz">花字：${esc(cs.huazi)}</span>` : ''}${cs.bubble ? `<span class="pstag bb">气泡：${esc(cs.bubble)}</span>` : ''}
    <button type="button" class="btn sm" data-pick="caption">换一个</button>`;
  const copts = (LIB && LIB.caption_opts) || {};
  const fontList = [...(copts.fonts || ['系统', '新青年体', '抖音美好体', '得意黑', '字语叙黑体_粗体', '优设标题黑', '仓耳舒圆体W02', '思源中宋', '思源粗宋', 'LXGWWenKai_Bold'])];
  if (cs.font && !fontList.includes(cs.font)) fontList.unshift(cs.font);
  const fontBody = `<select data-cap="font"><option value="" ${cs.font ? '' : 'selected'}>跟随包装（${esc(S.defFont)}）</option>${fontList.map((f) => `<option value="${esc(f)}" ${cs.font === f ? 'selected' : ''}>${esc(f === '系统' ? '系统（剪映默认）' : f)}</option>`).join('')}</select>`;
  const sizePresets = [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20, 22];
  const curSize = S.capSizeMod ? Number(cs.size) : '';
  const sizeSelVal = S.capSizeMod && sizePresets.includes(curSize) ? String(curSize) : '';
  const sizeBody = `<select data-cap-size-sel><option value="" ${S.capSizeMod ? '' : 'selected'}>${S.capSizeMod && !sizeSelVal ? `自定义（${curSize}）` : `跟随包装（${S.defSize}）`}</option>${sizePresets.map((n) => `<option value="${n}" ${String(n) === sizeSelVal ? 'selected' : ''}>${n} 号${n === 12 ? '（推荐）' : ''}</option>`).join('')}</select>
    <input type="number" class="pssz" data-cap="size" min="3" max="40" step="0.5" placeholder="${esc(String(S.defSize))}" value="${S.capSizeMod ? esc(String(curSize)) : ''}" title="剪映字幕字号（留空则跟随包装）">
    <span class="pshint">剪映字号（可手填）</span>`;
  const inList = [...(copts.anim_in || ['卡拉OK', '弹入', '渐显', '向上滑动', '向下滑动', '打字机', '光标打字', '放大', '弹出'])];
  if (cs.anim_in && cs.anim_in !== 'none' && !inList.includes(cs.anim_in)) inList.unshift(cs.anim_in);
  const outList = [...(copts.anim_out || ['渐隐', '向上滑动', '向下滑动', '向左滑动', '向右滑动', '缩小', '弹出'])];
  if (cs.anim_out && cs.anim_out !== 'none' && !outList.includes(cs.anim_out)) outList.unshift(cs.anim_out);
  const animBody = `<span class="psan-lbl">入场</span><select data-cap="anim_in"><option value="" ${cs.anim_in ? '' : 'selected'}>跟随包装（${esc(S.defAnimIn || '无')}）</option><option value="none" ${cs.anim_in === 'none' ? 'selected' : ''}>无动画</option>${inList.map((a) => `<option value="${esc(a)}" ${cs.anim_in === a ? 'selected' : ''}>${esc(a)}</option>`).join('')}</select>
    <span class="psan-lbl">出场</span><select data-cap="anim_out"><option value="" ${cs.anim_out ? '' : 'selected'}>跟随包装（${esc(S.defAnimOut || '无')}）</option><option value="none" ${cs.anim_out === 'none' ? 'selected' : ''}>无动画</option>${outList.map((a) => `<option value="${esc(a)}" ${cs.anim_out === a ? 'selected' : ''}>${esc(a)}</option>`).join('')}</select>`;
  const ttlBody = `<span class="psname">${esc(T.preset || '—')}</span>
    ${T.huazi ? `<span class="pstag hz">花字：${esc(T.huazi)}</span>` : ''}${T.bubble ? `<span class="pstag bb">气泡：${esc(T.bubble)}</span>` : ''}
    <button type="button" class="btn sm" data-pick="title">换一个</button>`;
  const PS_TRS = LIB.transitions || ['叠化'];
  const trOpts = [['', '不加转场'], ...PS_TRS.map((x) => [x, '优先 · '+x])]; if (S.chTr && !PS_TRS.includes(S.chTr)) trOpts.splice(1, 0, [S.chTr, S.chTr]);
  if (o.part === 'pick') return DirectorUI.picker(p,PK,chip,o.paceReport);
  const bi = (p.bilingual && typeof p.bilingual === 'object') ? p.bilingual : {};
  const biOn = !!bi.enabled;
  const biTab = biOn ? PS_CAP_TAB : 'main';
  const biSt = bi.style || {};
  const mainEffSize = S.capSizeMod ? Number(cs.size) : Number(S.defSize || 9);
  const autoBiSize = Math.round(Math.max(4, mainEffSize * 0.72) * 10) / 10;
  const biBasePk = biSt.pkg ? pkgs.find((k) => k.id === DirectorUI.packId(biSt.pkg)) || S.basePk : S.basePk;
  const biBvs = biBasePk.caption_variants || [{ id: '', name: biBasePk.name, captions: biBasePk.captions || {} }];
  const biBaseV = biSt.pkg ? (biBvs.find((v) => v.id === (biSt.variant || '')) || biBvs[0] || { captions: {} }) : S.baseV;
  const demoBiCap = {
    ...(biSt.pkg ? (biBaseV.captions || {}) : demoCap),
    ...(biSt.font ? { font: biSt.font } : {}),
    ...(biSt.color ? { color: biSt.color } : {}),
  };
  const biOrder = bi.order === 'bi_top' ? 'bi_top' : 'main_top';
  const biGap = Number.isFinite(Number(bi.gap)) ? Number(bi.gap) : 72;
  const biHasStyleMod = !!(biSt.pkg || biSt.huazi || biSt.bubble || biSt.font || biSt.size || biSt.color || biSt.anim_in || biSt.anim_out || biOrder !== 'main_top' || biGap !== 72);
  const biSampleMap = {
    'English': 'Make it work first, then save it as a Skill',
    '日本語': 'まず動かして、それからSkillとして保存する',
    '한국어': '먼저 완성한 뒤 Skill로 저장하세요',
    '繁體中文': '先跑通，再存成 Skill',
    'Español': 'Hazlo funcionar primero y luego guárdalo',
  };
  const biSampleTxt = biSampleMap[bi.lang || 'English'] || 'Bilingual subtitle preview';
  const biPreviewHTML = biOn ? (() => {
    const gapPx = Math.max(2, Math.min(18, Math.round(biGap / 9)));
    const mScale = Math.max(0.85, Math.min(1.2, mainEffSize / 11));
    const bEffSize = biSt.size ? Number(biSt.size) : autoBiSize;
    const bScale = Math.max(0.65, Math.min(1.1, bEffSize / 11));
    const mainLine = `<div class="ps-bi-line main" style="transform:scale(${mScale.toFixed(2)})">${psCapDemo(demoCap)}</div>`;
    const subLine = `<div class="ps-bi-line sub" style="transform:scale(${bScale.toFixed(2)})">${psCapDemo(demoBiCap, esc(biSampleTxt))}</div>`;
    return `<div class="ps-bi-tabs-wrap">
      <div class="ps-cap-tabs">
        <button type="button" class="${biTab === 'main' ? 'on' : ''}" data-cap-tab="main">主字幕</button>
        <button type="button" class="${biTab === 'bi' ? 'on' : ''}" data-cap-tab="bi">译文字幕 · ${esc(bi.lang || 'English')}</button>
        ${biHasStyleMod && biTab === 'bi' ? '<button type="button" class="psreset" style="margin-left:auto" data-bi-reset="all">恢复译文默认</button>' : ''}
      </div>
      <div class="ps-bi-preview" style="gap:${gapPx}px">${biOrder === 'main_top' ? mainLine + subLine : subLine + mainLine}</div>
    </div>`;
  })() : '';
  const biRowsHTML = (() => {
    const biCapMod = !!(biSt.pkg || biSt.huazi || biSt.bubble);
    const biCapBody = `<span class="psdemo ${psLight(demoBiCap) ? 'psdk' : ''}">${psCapDemo(demoBiCap, 'Aa 译文')}</span>
      <span class="psname">${biSt.pkg ? esc(biBaseV.name || biBasePk.name) : '跟随主字幕样式'}</span>
      ${biSt.huazi ? `<span class="pstag hz">花字：${esc(biSt.huazi)}</span>` : ''}${biSt.bubble ? `<span class="pstag bb">气泡：${esc(biSt.bubble)}</span>` : ''}
      <button type="button" class="btn sm" data-pick="caption_bi">换一个</button>`;
    const biFontList = [...fontList];
    if (biSt.font && !biFontList.includes(biSt.font)) biFontList.unshift(biSt.font);
    const biFontBody = `<select data-bi-style="font"><option value="" ${biSt.font ? '' : 'selected'}>跟随主字幕（${esc(cs.font || S.defFont)}）</option>${biFontList.map((f) => `<option value="${esc(f)}" ${biSt.font === f ? 'selected' : ''}>${esc(f === '系统' ? '系统（剪映默认）' : f)}</option>`).join('')}</select>`;
    const biSizePresets = [5, 6, 7, 8, 9, 10, 11, 12, 14];
    const biCurSize = biSt.size != null && biSt.size !== '' ? Number(biSt.size) : '';
    const biSizeSelVal = biCurSize && biSizePresets.includes(biCurSize) ? String(biCurSize) : '';
    const biSizeBody = `<select data-bi-size-sel><option value="" ${biCurSize ? '' : 'selected'}>${biCurSize && !biSizeSelVal ? `自定义（${biCurSize}）` : `自动 72%（${autoBiSize}）`}</option>${biSizePresets.map((n) => `<option value="${n}" ${String(n) === biSizeSelVal ? 'selected' : ''}>${n} 号</option>`).join('')}</select>
      <input type="number" class="pssz" data-bi-style="size" min="3" max="30" step="0.5" placeholder="${esc(String(autoBiSize))}" value="${biCurSize ? esc(String(biCurSize)) : ''}" title="译文字号（留空则自动为主字幕 72%）">`;
    const biColVal = biSt.color || demoCap.color || '#FFFFFF';
    const biColBody = `<input type="color" class="pscol" data-bi-color value="${esc(/^#[0-9a-fA-F]{6}$/.test(biColVal) ? biColVal : '#FFFFFF')}">
      <span class="psname">${biSt.color ? esc(biSt.color) : '跟随主字幕颜色'}</span>
      ${biSt.color ? '<button type="button" class="psreset" data-bi-reset="color">跟随主字幕</button>' : ''}`;
    const biInList = inList.filter((a) => a !== '卡拉OK');
    const biAnimBody = `<span class="psan-lbl">入场</span><select data-bi-style="anim_in"><option value="" ${biSt.anim_in ? '' : 'selected'}>默认无</option><option value="none" ${biSt.anim_in === 'none' ? 'selected' : ''}>无动画</option>${biInList.map((a) => `<option value="${esc(a)}" ${biSt.anim_in === a ? 'selected' : ''}>${esc(a)}</option>`).join('')}</select>
      <span class="psan-lbl">出场</span><select data-bi-style="anim_out"><option value="" ${biSt.anim_out ? '' : 'selected'}>默认无</option><option value="none" ${biSt.anim_out === 'none' ? 'selected' : ''}>无动画</option>${outList.map((a) => `<option value="${esc(a)}" ${biSt.anim_out === a ? 'selected' : ''}>${esc(a)}</option>`).join('')}</select>`;
    const biPosBody = `<select data-bi-cfg="order"><option value="main_top" ${biOrder === 'main_top' ? 'selected' : ''}>主上译下</option><option value="bi_top" ${biOrder === 'bi_top' ? 'selected' : ''}>译上主下</option></select>
      <span class="psan-lbl">间距</span><input type="range" class="psrng" data-bi-cfg="gap" min="24" max="160" step="4" value="${biGap}"><span class="pshint" id="psBiGapVal">${biGap}</span>`;
    const biRow = (label, mod, rkey, body) => `<div class="psrow ${mod ? 'mod' : ''}"><span class="psk">${label}</span><div class="psv">${body}</div><div class="psst">${mod ? `<span class="psmod">已单独改</span>${rkey ? `<button type="button" class="psreset" data-bi-reset="${rkey}">恢复默认</button>` : ''}` : '<span class="psdef">自动匹配</span>'}</div></div>`;
    return biRow('译文样式', biCapMod, 'style_base', biCapBody)
      + biRow('译文字体', !!biSt.font, 'font', biFontBody)
      + biRow('译文字号', !!biCurSize, 'size', biSizeBody)
      + biRow('译文颜色', !!biSt.color, 'color', biColBody)
      + biRow('译文动画', !!(biSt.anim_in || biSt.anim_out), 'anim', biAnimBody)
      + biRow('双行排版', biOrder !== 'main_top' || biGap !== 72, 'pos', biPosBody);
  })();
  const mainCapRowsHTML = row('字幕样式', 'caption', S.capMod, capBody)
    + row('字幕字体', 'cap_font', S.capFontMod, fontBody)
    + row('字幕大小', 'cap_size', S.capSizeMod, sizeBody)
    + row('字幕动画', 'cap_anim', S.capAnimMod, animBody);
  return `
    <div class="psbody"><div class="pslist">
      <div class="pscap-h pslist-h"><span>${PK.id === 'none' ? '不用预设包装，下面每一项自己选' : `「${esc(PK.name)}」包含这些，点哪项改哪项`}</span>${mods.length ? `<button type="button" class="psreset all" data-reset="all">全部恢复包装默认（${mods.length} 项）</button>` : ''}</div>
      ${biPreviewHTML}
      ${biTab === 'bi' ? biRowsHTML : mainCapRowsHTML}
      ${row('标题样式', 'titles', S.titleMod, ttlBody + PackControls.title(S))}
    </div>
    <div class="psother">
      <div class="pslist pslist-right">
        <div class="ps-pair">
        ${row('贴纸', 'stickers', S.stickersMod, sel('stickers', 'density', S.stickers, Object.entries(PS_DENS)))}
        ${row('音效', 'sfx', S.sfxMod, sel('sfx', 'density', S.sfx, Object.entries(PS_DENS).filter(([k]) => k !== 'off')))}
        </div>
        ${row('章节', 'chapter', S.chMod, `${sel('chapter', 'style', S.chBar, [['auto','自动 · 教程超过 3 分钟'],['top-bar', '全片显示章节条'], ['none', '不显示章节条']])}${sel('chapter', 'transition', S.chTr, trOpts)}`)}
        ${SCM || TTSM ? '' : row('口播特效', 'aroll_fx', S.fxMod, sel('aroll_fx', '', S.fx?.varied ? 'varied' : S.fx && S.fx !== 'off' ? 'on' : 'off', [['on', '按包装自动补充'], ['varied', '多样搭配 · 最多补 4 种'], ['off', '不自动补充']]))}
        ${Presenter.launcher(p,PK)}
      </div>
      <div class="pscap-h" style="margin-top:12px">其他（不属于包装）</div>
      <div class="row">${o.other}</div>
    </div></div>`;
}

function pkgSettingsBind(pid, p, PK, rerender) {
  Presenter.bind(pid,p,PK,rerender);
  const up = async (patch) => { await api(`/api/projects/${encodeURIComponent(pid)}/update`, patch); rerender(); };
  PackControls.bind(p,up);
  const over = () => JSON.parse(JSON.stringify(p.pkg_over || {}));
  const capStyle = () => ({ ...(p.caption_style || {}) });
  $$('.pspk').forEach((b) => b.onclick = async () => {
    const id = b.dataset.pk; if (id === PK.id) return;
    const S = psState(p, PK);
    const n = [S.capMod, S.capFontMod, S.capSizeMod, S.capAnimMod, S.titleMod, S.stickersMod, S.sfxMod, S.chMod, S.fxMod, Presenter.modified(p)].filter(Boolean).length;
    if (!n) return up({ packaging: id, caption_variant: '' });
    const nm = (LIB.packaging.find((k) => k.id === id) || {}).name || id;
    const m = modal(`<h2>换成「${esc(id === 'none' ? '无' : nm)}」</h2>
      <p>你在这个项目里单独改过 ${n} 项。换包装之后这几项怎么办？</p>
      <div class="row" style="gap:10px;margin-top:14px"><button class="btn primary" id="psKeep">保留我改的</button><button class="btn" id="psDrop">全部用新包装的</button><button class="btn ghost" id="psCancel">先不换</button></div>`, true);
    m.querySelector('#psKeep').onclick = () => { closeModal(); up({ packaging: id, caption_variant: '' }); };
    m.querySelector('#psDrop').onclick = () => { closeModal(); up({ packaging: id, caption_variant: '', pkg_over: {}, caption_style: {}, ...(['talking','rework'].includes(p.mode) ? {pip_on_broll:p.mode==='talking',pip_on_broll_forced:false} : {}) }); };
    m.querySelector('#psCancel').onclick = closeModal;
  });
  $$('select[data-over]').forEach((s) => s.onchange = () => {
    const k = s.dataset.over, sub = s.dataset.sub, O = over();
    if (k === 'aroll_fx') O.aroll_fx = s.value === 'off' ? 'off' : s.value === 'varied' ? { max: 4, varied: true } : (PK.aroll_fx && PK.aroll_fx !== 'off' && typeof PK.aroll_fx === 'object' && !Array.isArray(PK.aroll_fx) ? PK.aroll_fx : { max: 3 });
    else {
      let val = s.value;
      if (k === 'chapter' && sub === 'transition' && val.includes(' / ')) val = val.split(' / ').map((x) => x.trim()).filter(Boolean);
      O[k] = { ...(O[k] || {}), [sub]: val };
    }
    up({ pkg_over: O });
  });
  $$('select[data-cap]').forEach((s) => s.onchange = () => {
    const k = s.dataset.cap, cs = capStyle();
    if (s.value) cs[k] = s.value; else delete cs[k];
    up({ caption_style: cs });
  });
  $$('select[data-cap-size-sel]').forEach((s) => s.onchange = () => {
    const cs = capStyle();
    if (s.value) cs.size = Number(s.value); else delete cs.size;
    up({ caption_style: cs });
  });
  $$('input[data-cap="size"]').forEach((inp) => inp.onchange = () => {
    const cs = capStyle(), raw = inp.value.trim();
    if (!raw) { delete cs.size; return up({ caption_style: cs }); }
    const v = Number(raw);
    if (!Number.isFinite(v) || v < 3 || v > 40) { toast('字幕字号请填 3–40 之间的数字', true); inp.value = cs.size ?? ''; return; }
    cs.size = Math.round(v * 10) / 10;
    up({ caption_style: cs });
  });
  $$('[data-reset]').forEach((b) => b.onclick = () => {
    const k = b.dataset.reset;
    if (k === 'all') return up({ pkg_over: {}, caption_style: {}, ...(p.mode==='talking'?{pip_on_broll:true,pip_on_broll_forced:false}:{}) });
    if (k === 'caption') {
      const cs = capStyle(); delete cs.pkg; delete cs.variant; delete cs.huazi; delete cs.bubble;
      return up({ caption_style: cs });
    }
    if (k === 'cap_font') { const cs = capStyle(); delete cs.font; return up({ caption_style: cs }); }
    if (k === 'cap_size') { const cs = capStyle(); delete cs.size; return up({ caption_style: cs }); }
    if (k === 'cap_anim') { const cs = capStyle(); delete cs.anim_in; delete cs.anim_out; delete cs.anim_loop; return up({ caption_style: cs }); }
    if (k === 'style') return up({ style_custom: false });
    const O = over(); delete O[k]; up({ pkg_over: O });
  });
  $$('[data-cap-tab]').forEach((b) => b.onclick = () => { PS_CAP_TAB = b.dataset.capTab === 'bi' ? 'bi' : 'main'; rerender(); });
  const biUp = async (payload) => {
    await api(`/api/projects/${encodeURIComponent(pid)}/captions-bilingual`, { act: 'config', ...payload });
    rerender();
  };
  $$('select[data-bi-style]').forEach((s) => s.onchange = () => biUp({ style: { [s.dataset.biStyle]: s.value || '' } }));
  $$('select[data-bi-size-sel]').forEach((s) => s.onchange = () => biUp({ style: { size: s.value ? Number(s.value) : '' } }));
  $$('input[data-bi-style="size"]').forEach((inp) => inp.onchange = () => {
    const raw = inp.value.trim();
    if (!raw) return biUp({ style: { size: '' } });
    const v = Number(raw);
    if (!Number.isFinite(v) || v < 3 || v > 30) { toast('译文字号请填 3–30 之间的数字', true); return; }
    biUp({ style: { size: Math.round(v * 10) / 10 } });
  });
  $$('input[data-bi-color]').forEach((inp) => inp.onchange = () => biUp({ style: { color: inp.value } }));
  $$('select[data-bi-cfg]').forEach((s) => s.onchange = () => biUp({ [s.dataset.biCfg]: s.value }));
  $$('input[data-bi-cfg="gap"]').forEach((inp) => {
    inp.oninput = () => { const v = $('#psBiGapVal'); if (v) v.textContent = inp.value; };
    inp.onchange = () => biUp({ gap: Number(inp.value) });
  });
  $$('[data-bi-reset]').forEach((b) => b.onclick = () => {
    const k = b.dataset.biReset;
    if (k === 'all') return biUp({ reset_style: true, order: 'main_top', gap: 72 });
    if (k === 'style_base') return biUp({ style: { pkg: '', variant: '', huazi: '', bubble: '' } });
    if (k === 'font') return biUp({ style: { font: '' } });
    if (k === 'size') return biUp({ style: { size: '' } });
    if (k === 'color') return biUp({ style: { color: '' } });
    if (k === 'anim') return biUp({ style: { anim_in: '', anim_out: '', anim_loop: '' } });
    if (k === 'pos') return biUp({ order: 'main_top', gap: 72 });
  });
  $$('[data-pick]').forEach((b) => b.onclick = () => psPicker(b.dataset.pick, pid, p, PK, b.dataset.pick === 'caption_bi' ? biUp : up));
}

// ---------- 选样式的大面板：字幕 = 包装里的字幕样式 + 花字 + 气泡；标题 = 标题预设 + 花字 + 气泡 ----------
async function psPicker(what, pid, p, PK, up) {
  const isCap = what === 'caption' || what === 'caption_bi';
  const isBi = what === 'caption_bi';
  const titleText = isBi ? '译文字幕样式' : (what === 'caption' ? '字幕样式' : '标题样式');
  const m = modal(`<h2>${titleText}</h2><div class="banner info big">正在读剪映里的花字和气泡……</div>`);
  try { STYOPT ||= await api('/api/style-options'); } catch (e) { m.innerHTML = `<h2>读不到样式</h2><div class="banner err big">${esc(e.message)}</div>`; return; }
  const S = psState(p, PK), cs = isBi ? { ...((p.bilingual && p.bilingual.style) || {}) } : { ...(p.caption_style || {}) }, T = S.T;
  const st = { tab: 'base', q: '', n: 240 };
  const favs = () => STYOPT.favs || {};
  const isFav = (kind, name) => (favs()[kind] || []).includes(name);
  const star = (kind, name) => `<span class="psstar ${isFav(kind, name) ? 'on' : ''}" data-star="${esc(name)}" data-kind="${kind}" title="收藏"><svg viewBox="0 0 24 24" width="15" height="15"><path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 16.9 6.8 19.6l1-5.8L3.5 9.7l5.9-.9z" fill="${isFav(kind, name) ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg></span>`;
  const curHz = isCap ? cs.huazi : T.huazi, curBb = isCap ? cs.bubble : T.bubble;
  const tabs = [['base', isCap ? `包装里的字幕样式（${STYOPT.captions.length}）` : `标题样式（${STYOPT.titles.length}）`], ['huazi', `花字（${STYOPT.huazi.length}）`], ['bubble', `气泡底框（${STYOPT.bubble.length}）`]];
  const paint = () => {
    const q = st.q.trim();
    let body = '';
    if (st.tab === 'base') {
      if (isCap) {
        const isCur = (c) => (cs.pkg ? DirectorUI.packId(cs.pkg) === c.pkg && (cs.variant || '') === c.variant : (!isBi && c.pkg === PK.id && c.variant === (S.baseV.id || '')));
        const xs = STYOPT.captions.filter((c) => !q || (c.name + c.pkg_name).includes(q));
        body = `<div class="psgrid base">${xs.map((c, i) => `<button type="button" class="psit ${isCur(c) ? 'on' : ''}" data-cap="${STYOPT.captions.indexOf(c)}">
          <span class="psdemo ${psLight(c.captions) ? 'psdk' : ''}">${psCapDemo(c.captions)}</span><b>${esc(c.name)}</b><small>${esc(c.pkg_name || '')}</small></button>`).join('')}</div>`;
      } else {
        const xs = STYOPT.titles.filter((t) => !q || t.name.includes(q));
        body = `<div class="psgrid base">${xs.map((t) => `<button type="button" class="psit ${t.name === T.preset ? 'on' : ''}" data-ttl="${esc(t.name)}">
          <span class="psdemo ${psLight(t) ? 'psdk' : ''}">${psTitleDemo(t, t.name)}</span><b>${esc(t.name)}</b></button>`).join('')}</div>`;
      }
    } else {
      const kind = st.tab, cur = kind === 'huazi' ? curHz : curBb;
      let xs = STYOPT[kind].filter((x) => !q || x.name.includes(q));
      const fv = favs()[kind] || []; xs = [...xs.filter((x) => fv.includes(x.name)), ...xs.filter((x) => !fv.includes(x.name))];
      const more = xs.length > st.n;
      body = `<div class="psnone"><button type="button" class="btn ${cur ? '' : 'primary'}" data-clear="${kind}">${kind === 'huazi' ? '不用花字' : '不用气泡'}</button>
          <span>${kind === 'huazi' ? '花字盖在字幕样式上：字体颜色描边换成花字的效果。' : '气泡底框垫在文字后面。'}${cur ? `　现在用的：<b>${esc(cur)}</b>` : ''}</span></div>
        <div class="psgrid img">${xs.slice(0, st.n).map((x) => `<button type="button" class="psit ${x.name === cur ? 'on' : ''}" data-asset="${esc(x.name)}" data-kind="${kind}">
          ${x.img ? `<img loading="lazy" src="${x.img}" alt="">` : `<span class="noimg">${esc(x.name.slice(0, 4))}</span>`}
          ${x.vip ? '<span class="vip">会员</span>' : ''}${star(kind, x.name)}<b>${esc(x.name)}</b></button>`).join('')}</div>
        ${more ? `<div style="text-align:center;margin-top:12px"><button type="button" class="btn" id="psMore">再显示 ${Math.min(240, xs.length - st.n)} 个（共 ${xs.length} 个）</button></div>` : ''}`;
    }
    m.innerHTML = `<div class="pspick">
      <div class="pspick-h"><h2>${titleText}</h2><span style="flex:1"></span><button class="btn" id="psClose">完成</button></div>
      <div class="pspick-now">现在：${isBi ? `<b>${esc(cs.pkg ? (STYOPT.captions.find((x) => x.pkg === DirectorUI.packId(cs.pkg) && (x.variant || '') === (cs.variant || ''))?.name || DirectorUI.packId(cs.pkg)) : '跟随主字幕')}</b>` : (what === 'caption' ? `<b>${esc(S.baseV.name || '')}</b>` : `<b>${esc(T.preset || '—')}</b>`)}${curHz ? `　+ 花字 <b>${esc(curHz)}</b>` : ''}${curBb ? `　+ 气泡 <b>${esc(curBb)}</b>` : ''}</div>
      <div class="pspick-bar"><div class="pstabs">${tabs.map(([k, n]) => `<button type="button" class="${k === st.tab ? 'on' : ''}" data-tab="${k}">${n}</button>`).join('')}</div>
        <input type="search" id="psQ" placeholder="搜名字" value="${esc(st.q)}"></div>
      ${body}</div>`;
    m.querySelector('#psClose').onclick = closeModal;
    m.querySelectorAll('[data-tab]').forEach((b) => b.onclick = () => { st.tab = b.dataset.tab; st.n = 240; paint(); });
    const qi = m.querySelector('#psQ'); qi.oninput = () => { st.q = qi.value; st.n = 240; const pos = qi.selectionStart; paint(); const q2 = m.querySelector('#psQ'); q2.focus(); q2.setSelectionRange(pos, pos); };
    const mo = m.querySelector('#psMore'); if (mo) mo.onclick = () => { st.n += 240; paint(); };
    m.querySelectorAll('[data-star]').forEach((s) => s.onclick = async (e) => {
      e.stopPropagation(); const on = !s.classList.contains('on');
      try { const r = await api('/api/director/fav', { kind: s.dataset.kind, name: s.dataset.star, on }); STYOPT.favs = r.favs; paint(); } catch (er) { toast(er.message, true); }
    });
    // 选中：字幕
    m.querySelectorAll('[data-cap]').forEach((b) => b.onclick = async () => {
      const c = STYOPT.captions[+b.dataset.cap];
      if (isBi) {
        await up({ style: { pkg: c.pkg, variant: c.variant || '' } });
        closeModal(); return;
      }
      const ncs = { ...cs }; delete ncs.pkg; delete ncs.variant;
      if (c.pkg === PK.id) await up({ caption_variant: c.variant, caption_style: ncs });
      else await up({ caption_style: { ...ncs, pkg: c.pkg, variant: c.variant } });
      closeModal();
    });
    m.querySelectorAll('[data-ttl]').forEach((b) => b.onclick = async () => { await setTitle({ preset: b.dataset.ttl }); closeModal(); });
    m.querySelectorAll('[data-asset]').forEach((b) => b.onclick = async () => { await setAsset(b.dataset.kind, b.dataset.asset); closeModal(); });
    m.querySelectorAll('[data-clear]').forEach((b) => b.onclick = async () => { await setAsset(b.dataset.clear, ''); closeModal(); });
  };
  const setTitle = (patch) => {
    const O = JSON.parse(JSON.stringify(p.pkg_over || {})); O.titles = { ...(O.titles || {}), ...patch };
    for (const k of Object.keys(O.titles)) if (!O.titles[k] && !(PK.titles || {})[k]) delete O.titles[k];   // 包装本来就没有的「不用」不算改动
    if (!Object.keys(O.titles).length) delete O.titles;
    return up({ pkg_over: O });
  };
  const setAsset = (kind, name) => {
    if (isBi) return up({ style: { [kind]: name || '' } });
    if (what !== 'caption') return setTitle({ [kind]: name });
    const n = { ...cs, [kind]: name }; if (!name && !(S.baseV.captions || {})[kind]) delete n[kind];
    return up({ caption_style: n });
  };
  paint();
}
