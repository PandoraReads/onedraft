// Both workflows share the workspace and ruler. Each supplies its own editable clips.
const TimelineUI = (() => {
  const titleSegments = typeof Intl.Segmenter === 'function'
    ? new Intl.Segmenter(undefined, {granularity: 'grapheme'}) : null;

  function captionStyle(D, sel) {
    const bi = sel.kind === 'cap2';
    const p = D.project;
    const row = bi ? D.bilingual?.items?.[sel.i] : D.captions[sel.i];
    const style = (bi ? D.bilingual?.style : p.caption_style) || {};
    const key = row && `${Math.round(row.start*1e6)}:${Math.round(row.end*1e6)}:${row.text}`;
    if (key && style.clip_fx?.[key]) return style.clip_fx[key];
    const pack = DirectorUI.currentPack(p.packaging || D.script?.packaging_preset);
    const base = (bi && !style.pkg) || !LIB ? {} : psState({...p,caption_style:style},pack).baseCap;
    const defaults = p.aspect==='16x9' ? {...base,...base.landscape} : base;
    return {...defaults, anim_in:defaults.karaoke ? '卡拉OK' : defaults.anim_in, ...style};
  }

  function textEffects(D,sel,running,wordStyle) {
    const keyword = sel.kind==='kw';
    const style = keyword ? wordStyle : captionStyle(D,sel);
    const track = {kw:'关键词',cap:'主字幕',cap2:'译文字幕'}[sel.kind];
    const attrs = keyword ? `data-kind="kw_fx" data-id="${esc(sel.id)}" data-word="${esc(sel.word)}"`
                          : `data-kind="${sel.kind}" data-i="${sel.i}"`;
    const disabled = running || (!LIB?.kw_opts) || (sel.kind==='cap2' && !D.bilingual?.items?.[sel.i]?.text);
    const field = (name,id,label) => {
      const selected = style[name] === 'none' ? '' : style[name] || '';
      const options = LIB?.kw_opts?.[name] || [];
      const current = selected && !options.some(x=>(x.name || x)===selected)
        ? `<option selected value="${esc(selected)}">${esc(selected)}（当前）</option>` : '';
      const list = options.map(x=>{
        const value = x.name || x;
        return `<option value="${esc(value)}" ${selected===value?'selected':''}>${esc(value)}${x.vip?'（VIP）':''}</option>`;
      }).join('');
      return `<label class="tl-kw-field"><span>${label}</span><select id="${id}" data-text-effect="${name}">
        <option value="">无</option>${current}${list}</select></label>`;
    };
    return `<div class="tl-insp-sel tl-kw-bar">
      ${field('huazi','kwHuazi','花字')}${field('anim_in','kwIn','入场动画')}
      ${field('anim_loop','kwLoop','循环动画')}${field('anim_out','kwOut','出场动画')}
      <div class="tl-fx-actions">
        <button type="button" class="btn sm primary" data-lfx="save" ${attrs} ${disabled?'disabled':''}>保存动画</button>
        <button type="button" class="btn sm tl-fx-all" data-lfx="apply-all" ${attrs} ${disabled?'disabled':''}
          title="将这四项设置应用到当前${track}轨的所有片段">全局应用</button>
        ${keyword?`<button type="button" class="btn sm danger" data-lfx="delete" ${attrs} ${running?'disabled':''}>删除</button>`:''}
      </div>
      ${keyword && D.draft_id?'<button type="button" class="btn sm ghost" data-lfx="jump-dir">打开导演稿</button>':''}
    </div>`;
  }

  function projectTitle(name) {
    const full = String(name ?? '');
    const parts = titleSegments ? Array.from(titleSegments.segment(full), part => part.segment) : Array.from(full);
    const label = parts.length > 30 ? parts.slice(0, 30).join('') + '…' : full;
    return `<h1 title="${esc(full)}" aria-label="${esc(full)}">${esc(label)}</h1>`;
  }

  const icons = {
    script: ['#B89B5E', '<path d="M3.5 2.5h9v11h-9z"/><path d="M5.5 5.5h5M5.5 8h5M5.5 10.5h3"/>'],
    pfx: ['#9B7CFF', '<path d="M8 2l1.6 3.7L13.5 7l-3.9 1.3L8 12l-1.6-3.7L2.5 7l3.9-1.3z"/>'],
    camfx: ['#2B8AEE', '<path d="M2.5 5.5V2.5h3M13.5 5.5V2.5h-3M2.5 10.5v3h3M13.5 10.5v3h-3"/><circle cx="8" cy="8" r="2.2"/>'],
    kw: ['#E5A910', '<path d="M2.5 8.5l5.5-5.5h4.5v4.5L7 13z"/><circle cx="10.2" cy="5.8" r="1" fill="currentColor" stroke="none"/>'],
    scr: ['#4B83F2', '<rect x="2" y="3" width="12" height="8.5" rx="1.5"/><path d="M5.5 13.5h5M8 11.5v2"/>'],
    cam: ['#18B8AD', '<rect x="2" y="4.5" width="8.5" height="7" rx="1.5"/><path d="M10.5 7l3.5-2v6l-3.5-2z"/>'],
    cap: ['#1EB980', '<rect x="2" y="3.5" width="12" height="9" rx="1.5"/><path d="M5 7h6M5.8 9.8h4.4"/>'],
    cap2: ['#0EA5E9', '<circle cx="8" cy="8" r="5.8"/><path d="M2.4 8h11.2M8 2.2c1.7 1.8 1.7 9.8 0 11.6M8 2.2c-1.7 1.8-1.7 9.8 0 11.6"/>'],
    sfx: ['#EE6C4D', '<path d="M2.5 6.5h2.5l3.5-2.8v8.6L5 9.5H2.5z"/><path d="M11 6a2.8 2.8 0 0 1 0 4M12.8 4.4a5 5 0 0 1 0 7.2"/>'],
    main: ['#4A9E5B', '<rect x="5.5" y="2.2" width="5" height="7.5" rx="2.5"/><path d="M3.5 8a4.5 4.5 0 0 0 9 0M8 12.5v1.8"/>'],
    bgcard: ['#EC4899', '<rect x="1.8" y="2.2" width="12.4" height="11.6" rx="2"/><rect x="4.5" y="4.8" width="7" height="6.4" rx="1"/>'],
    aud: ['#D99B26', '<path d="M6.5 11.2V4l6-1.4v7.2"/><circle cx="4.8" cy="11.2" r="1.7"/><circle cx="10.8" cy="9.8" r="1.7"/>'],
    materials: ['#D99B26', '<rect x="2" y="3" width="12" height="10" rx="1.5"/><circle cx="6" cy="6.5" r="1"/><path d="M3 12l3-3 2.2 2 2.3-2.5 3 3"/>'],
    motion_shots: ['#A855F7', '<path d="M6 2.5 11.5 8 6 13.5.8 8zM10 2.5 15 8l-5 5.5"/>'],
    aroll_shots: ['#18B8AD', '<rect x="1.5" y="2.5" width="13" height="11" rx="2"/><circle cx="8" cy="6.5" r="1.9"/><path d="M4.5 13c0-4.5 7-4.5 7 0"/>'],
    video: ['#4B83F2', '<rect x="1.5" y="2.5" width="13" height="11" rx="2"/><path d="M6.5 5.5v5L10.5 8z"/>'],
    original: ['#4A9E5B', '<path d="M2 7v2m3-5v8m3-10v12m3-10v8m3-5v2"/>'],
    ambient: ['#18B8AD', '<path d="M2 5h5a1.5 1.5 0 1 0-1.5-1.5M2 8h10a2 2 0 1 0-2-2M3 11h6a1.5 1.5 0 1 1-1.5 1.5"/>']
  };
  const aliases = {screen_shots:'scr', voice:'main', music:'aud', effect:'sfx'};
  function label(kind, text, control = '', title = text) {
    const key = Object.hasOwn(aliases, kind) ? aliases[kind] : kind;
    const [color, shape] = Object.hasOwn(icons, key) ? icons[key] : icons.video;
    return `<div class="tl-lab tl-lab-sw" style="--sw-c:${color}" title="${esc(title)}">
      <span class="tl-lab-name"><i class="tl-ico" aria-hidden="true"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">${shape}</svg></i><span>${esc(text)}</span></span>
      ${control}</div>`;
  }

  function toggle(key, title, enabled, disabled = false, hint = '') {
    const description = hint || (enabled ? '关闭后不参与预览和推送' : '开启后参与预览和推送');
    return `<label class="tl-sw" title="${esc(description)}"><input type="checkbox" role="switch"
      data-tl-layer="${esc(key)}" aria-label="${esc(title)}" ${enabled?'checked':''} ${disabled?'disabled':''}><span></span></label>`;
  }

  function bindSwitches(root, save) {
    const switches = $$('input[data-tl-layer]', root);
    for (const input of switches) {
      input.onchange = async () => {
        const enabled = input.checked;
        const active = switches.filter(el => !el.disabled);
        active.forEach(el => { el.disabled = true; });
        try {
          await save(input.dataset.tlLayer, enabled);
          if (input.isConnected) input.closest('.tl-row').classList.toggle('tl-layer-off', !enabled);
        } catch (error) {
          input.checked = !enabled;
          toast(error.message, true);
        } finally {
          active.forEach(el => { el.disabled = false; });
        }
      };
    }
  }

  function freeSlot(ids, clips, layer, at, motion = true) {
    const indexes = new Map(ids.map((id,i) => [id,i]));
    const layers = motion ? [layer,...[1,2,3,4].filter(n => n !== layer)] : [layer];
    for (const n of layers) {
      const spans = clips.filter(c => (c.layer || 1) === n);
      const index = ids.findIndex((id,i) => (!at || at === id) &&
        !spans.some(c => indexes.get(c.from) <= i && i <= indexes.get(c.to)));
      if (index >= 0) return {layer:n, index};
    }
    return null;
  }

  function bindAdd(row, open) {
    const label = $('.tl-lab', row);
    const add = $('.tl-add', label);
    if (!add || add.disabled) return;
    const strip = $('.tl-lane', row);
    add.onclick = () => open();
    label.oncontextmenu = e => {
      if (e.target.closest('.tl-sw')) return;
      e.preventDefault();
      open();
    };
    strip.onclick = e => {
      if (e.target.closest('button,.tl-block,.tr-clip') || e.defaultPrevented) return;
      open(e.clientX);
    };
  }


  const time = sec => {
    const s = Math.max(0, Math.floor(sec || 0));
    return String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  };
  function scale(count, factor) {
    const zoom = Math.max(1, Math.min(6, Number(factor) || 1));
    const base = count > 8 ? count * 140 : 0;
    const lanePx = zoom > 1 ? Math.round(Math.max(base, 760) * zoom) : base;
    return {zoom, lanePx, ticks: Math.max(6, Math.round((lanePx || 760) / 110))};
  }
  // The two editors map the same drag rectangle to different kinds of selections.
  function bindMarquee(inner, selector, begin) {
    inner.onpointerdown = event => {
      if (event.button !== 0 || !event.target.closest('.tl-lane')) return;
      if (event.target.closest(selector + ', button, input, select, a, .tl-chip, .tl-ov')) return;
      const update = begin(event.ctrlKey || event.metaKey || event.shiftKey);
      const x = event.clientX, y = event.clientY;
      let box, hits = [];
      const move = ev => {
        if (ev.pointerId !== event.pointerId) return;
        if (!box) {
          if (Math.hypot(ev.clientX - x, ev.clientY - y) < 6) return;
          box = document.createElement('div');
          box.className = 'tl-marquee';
          inner.appendChild(box);
        }
        const rect = inner.getBoundingClientRect();
        const left = Math.min(x, ev.clientX), right = Math.max(x, ev.clientX);
        const top = Math.min(y, ev.clientY), bottom = Math.max(y, ev.clientY);
        box.style.left = left - rect.left + 'px';
        box.style.top = top - rect.top + 'px';
        box.style.width = right - left + 'px';
        box.style.height = bottom - top + 'px';
        hits = $$(selector, inner).filter(el => {
          if (el.closest('.tl-layer-off')) return false;
          const r = el.getBoundingClientRect();
          return r.right >= left && r.left <= right && r.bottom >= top && r.top <= bottom;
        });
        update(hits, false);
      };
      const finish = ev => {
        if (ev.pointerId !== event.pointerId) return;
        window.removeEventListener('pointermove', move);
        window.removeEventListener('pointerup', finish);
        window.removeEventListener('pointercancel', finish);
        if (!box) return;
        box.remove();
        // A drag ending in blank space must not open the new-clip form.
        const suppress = e => { e.preventDefault(); e.stopImmediatePropagation(); };
        inner.addEventListener('click', suppress, {once:true, capture:true});
        setTimeout(() => inner.removeEventListener('click', suppress, true), 0);
        if (inner.isConnected) update(ev.type === 'pointercancel' ? null : hits, true);
      };
      window.addEventListener('pointermove', move);
      window.addEventListener('pointerup', finish);
      window.addEventListener('pointercancel', finish);
    };
  }


  const rulerMarks = ({total, ticks, base, est}) => Array.from({length:ticks}, (_, i) =>
    `<span>${base === 'none' ? '' : (est ? '≈' : '') + time(total * i / ticks)}</span>`).join('');

  function bindZoom(root, timeline, apply) {
    const tools = $('.tl-zoom', root);
    const inner = $('.tl-inner', root);
    const ruler = $('.tl-ruler-track', inner);
    let zoom = timeline.zoom;
    tools.onclick = event => {
      const action = event.target.closest('[data-tl-zoom]')?.dataset.tlZoom;
      if (!action) return;
      const next = scale(timeline.count, action === 'fit' ? 1 : zoom + (action === 'in' ? 0.5 : -0.5));
      if (next.zoom === zoom) return;
      zoom = next.zoom;
      apply(zoom);
      $('.tl', root).classList.toggle('tl-wide', !!next.lanePx);
      inner.style.width = next.lanePx ? (next.lanePx + 124) + 'px' : '';
      inner.style.setProperty('--tl-ticks', next.ticks);
      $$('span', ruler).forEach(el => el.remove());
      ruler.insertAdjacentHTML('afterbegin', rulerMarks({...timeline, ...next}));
      $('span', tools).textContent = Math.round(zoom * 100) + '%';
      $('[data-tl-zoom="fit"]', tools).hidden = zoom <= 1;
    };
  }

  function bindRuler(root, total, seek) {
    const track = $('.tl-ruler-track', root);
    if (!total || !track) return;
    const moveAt = ev => {
      const rect = track.getBoundingClientRect();
      const frac = Math.max(0, Math.min(1, (ev.clientX - rect.left) / Math.max(1, rect.width)));
      seek(frac * total);
    };
    track.onpointerdown = ev => {
      if (ev.button !== 0) return;
      track.setPointerCapture(ev.pointerId);
      moveAt(ev);
    };
    track.onpointermove = ev => { if (track.hasPointerCapture(ev.pointerId)) moveAt(ev); };
  }
  function setTime(root, seconds, total) {
    const pct = total > 0 ? Math.max(0, Math.min(100, seconds / total * 100)) : 0;
    const inner = $('.tl-inner', root);
    if (!inner) return;
    $('.tl-playhead', inner).style.left = pct + '%';
    $('.tl-playhead-line', inner).style.left = `calc(${pct}% + ${124 * (1 - pct / 100)}px)`;
    $('#tlCurTime', root).textContent = time(seconds);
  }

  function zoomTools({zoom}) {
    return `<span class="tl-zoom"><button type="button" data-tl-zoom="out" title="缩小时间轴">−</button><span>${Math.round(zoom * 100)}%</span><button type="button" data-tl-zoom="in" title="放大时间轴">＋</button><button type="button" data-tl-zoom="fit" title="重置自适应" ${zoom > 1 ? '' : 'hidden'}>适应</button></span>`;
  }
  function stage(timeline, rows) {
    const {ticks, lanePx} = timeline;
    const ruler = rulerMarks(timeline);
    return `<div class="tl-stage">
            <div class="tl${lanePx ? ' tl-wide' : ''}"><div class="tl-inner" style="${lanePx ? `width:${lanePx + 124}px;` : ''}--tl-ticks:${ticks}">
              <div class="tl-ruler" id="tlRuler"><span class="tl-lab tl-lab-sw"><span class="tl-lab-name">图层</span></span><div class="tl-ruler-track" id="tlRulerTrack">${ruler}<div class="tl-playhead" id="tlPlayhead" style="left:0%"><i></i></div></div></div>
              ${rows}
              <div class="tl-playhead-line" id="tlPlayheadLine" style="left:124px"></div>
            </div></div>
          </div>`;
  }

  function cameraLabel(camera) {
    const mode = typeof camera === 'string' ? camera : camera?.mode;
    const label = {punch_in:'放大', push_in:'缓推', pull_out:'缓拉'}[mode];
    if (!label) return mode || '';
    const scale = mode === 'punch_in' ? camera.scale || 1.15 : camera.to || (mode === 'push_in' ? 1.12 : 1);
    return label+' '+scale+'x';
  }

  const folderButton = `<button type="button" id="openRaw" title="打开项目文件夹" aria-label="打开项目文件夹">
    <svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round">
      <path d="M3 18V6a2 2 0 0 1 2-2h5l2.5 3H19a2 2 0 0 1 2 2v2"/>
      <path d="M3 18l2.5-7H22l-2.5 7.5A2 2 0 0 1 17.6 20H5a2 2 0 0 1-2-2Z" fill="currentColor" fill-opacity=".14"/>
    </svg><span>打开项目文件夹</span></button>`;

  function poolZone(content) {
    return `<div class="pool-zone">${content}
      <button type="button" class="pool-add" title="拖入素材或点击导入"><span id="dropHint" role="status"></span><span>拖入<b>+</b>素材</span></button>
    </div>`;
  }

  function bindPool(root, pid, pick, upload) {
    const zone = $('.pool-zone', root);
    const hint = $('#dropHint', zone);
    $('#openRaw', root).onclick = async () => {
      try {
        const result = await api(`/api/projects/${encodeURIComponent(pid)}/open`, {});
        toast('已打开：' + result.path);
      } catch (err) { toast(err.message, true); }
    };
    const importFiles = async files => {
      if (!files.length) return;
      try { await upload(Array.from(files)); }
      catch (err) { toast(err.message, true); }
      finally { hint.textContent = ''; }
    };
    pick.onchange = () => { importFiles(pick.files); pick.value = ''; };
    zone.onclick = e => {
      if (!e.target.closest('.file, .mv-pool, a, button:not(.pool-add), input, label, .cut-help')) pick.click();
    };
    zone.ondragover = e => {
      if (!e.dataTransfer.types.includes('Files')) return;
      e.preventDefault();
      zone.classList.add('over');
    };
    zone.ondragleave = e => {
      if (!zone.contains(e.relatedTarget)) zone.classList.remove('over');
    };
    zone.ondrop = e => {
      e.preventDefault();
      zone.classList.remove('over');
      importFiles(e.dataTransfer.files);
    };
  }

  function workspace({p, pack, paceReport='', previewWarning = '', pool, count, timeline, tools, captionTools = '', notes = '',
                      rows, inspector}) {
    const {total, base} = timeline;
    return `<div class="tl-top script-studio">
      <section class="card pool-card">
        <header class="cut-head"><h3><span class="n">1</span>素材池</h3><span class="cut-count">${count}</span>${folderButton}
          <button type="button" id="openFootage" class="btn sm">素材剪辑</button>
          <button type="button" id="tlImport" class="btn sm primary">导入素材</button>
        </header>
        ${poolZone(pool)}
      </section>
      <section class="card cut-monitor" aria-label="播放预览">
        <header class="cut-head"><div class="cut-tabs" aria-label="预览来源">
          <button type="button" id="tlRawMode">原片</button>
          <button type="button" id="tlFinalMode">成片</button>
        </div><span id="tlPlaying" class="cut-count"></span></header>
        <div class="tl-preview-frame">
          <video id="tlPreviewVideo" controls controlsList="nofullscreen" preload="metadata" playsinline hidden></video>
          <img id="tlPreviewImage" hidden alt="">
          <span id="tlPreviewEmpty" class="tl-preview-empty">${p.mode === 'tts' ? '生成预览后，在这里查看配音与画面' : '导入素材后，点击缩略图预览'}</span>
          <button type="button" class="tl-pv-expand" id="tlPvExpand" title="放大预览" hidden>
            <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M9.5 2.5h4v4M6.5 13.5h-4v-4M13.5 2.5L9.2 6.8M2.5 13.5l4.3-4.3"/></svg>
          </button>
        </div>
        <div class="tl-preview-meta"><span id="tlMediaTime"></span><span class="tl-preview-hint" id="tlMediaHint"></span></div>
        ${previewWarning ? `<small role="status" class="tl-preview-warning">${esc(previewWarning)}</small>` : ''}
      </section>
      <section class="card cut-side">
        <header class="cut-head"><h3 aria-label="视频类型、整片包装与片段"><span class="n">2</span></h3>
          <div class="cut-tabs" aria-label="剪辑工具">
            <button type="button" data-script-panel="pack">包装</button>
            <button type="button" data-script-panel="clip">片段</button>
          </div>
        </header>
        <div class="cut-pane ps-pick">${pkgSettingsHTML(p, pack, {part:'pick',paceReport})}</div>
        <div class="cut-pane" id="tlInsp" hidden>${inspector}</div>
      </section>
      <section class="card tl-card">
        <h3>时间线 <span class="cut-count"><span id="tlCurTime">00:00</span> / ${base === 'none' ? '--:--' : time(total)}</span>
          <span class="tl-cap-tools" id="tlCapTools">${captionTools}</span>
          <span class="tl-tools" id="tlTools">${tools}
            ${zoomTools(timeline)}
          </span>
        </h3>
        ${notes}
        ${stage(timeline, rows)}
      </section>
    </div>`;
  }

  function scriptPanel(root, name) {
    for (const button of $$('[data-script-panel]', root)) {
      button.setAttribute('aria-pressed', String(button.dataset.scriptPanel === name));
    }
    $('.ps-pick', root).hidden = name !== 'pack';
    $('#tlInsp', root).hidden = name !== 'clip';
  }

  // Project updates replace the whole view, including the media element.
  function snapshot(root) {
    if (!root) return {};
    const track = $('.tl', root);
    const video = $('#tlPreviewVideo', root);
    return {
      left:track.scrollLeft, pool:$('#drop', root).scrollTop,
      pack:$('.ps-pick', root).scrollTop, clip:$('#tlInsp', root).scrollTop,
      panel:$('#tlInsp', root).hidden ? 'pack' : 'clip',
      file:root.dataset.raw, main:root.dataset.main, final:root.dataset.final, mode:root.dataset.mode,
      seconds:video.currentTime, src:video.getAttribute('src'), at:Number(root.dataset.at) || 0
    };
  }

  function bindWorkspace(root, {saved, selectClip, pick, ...monitor}) {
    const track = $('.tl', root);
    $('.tl-ruler .tl-lab-name', track).textContent = '图层 · ' + $$('.tl-row', track).length;
    track.scrollLeft = saved.left || 0;
    $('#drop', root).scrollTop = saved.pool || 0;
    scriptPanel(root, selectClip ? 'clip' : saved.panel || 'pack');
    if (!selectClip) $('#tlInsp', root).scrollTop = saved.clip || 0;
    $('.ps-pick', root).scrollTop = saved.pack || 0;
    for (const button of $$('[data-script-panel]', root)) {
      button.onclick = () => scriptPanel(root, button.dataset.scriptPanel);
    }
    $('#tlImport', root).onclick = () => pick.click();

    return bindMonitor(root, {...monitor, saved});
  }

  function bindMonitor(root, {pid, timeline, main, final, dirty, saved}) {
    const cards = () => $$('#drop .file', root);
    const byName = name => cards().find(el => el.dataset.df === name);
    const raw = $('#tlRawMode', root), output = $('#tlFinalMode', root);
    const video = $('#tlPreviewVideo', root), image = $('#tlPreviewImage', root);
    const title = $('#tlPlaying', root), clock = $('#tlMediaTime', root), hint = $('#tlMediaHint', root);
    const expand = $('#tlPvExpand', root);
    raw.disabled = !cards().length;
    output.disabled = !final;
    if (!final) output.title = '生成预览后可查看成片';
    root.dataset.final = final;
    const previous = saved.file === saved.main ? byName(main) : byName(saved.file);
    const initial = previous || byName(main) || cards()[0];
    root.dataset.main = main;
    root.dataset.raw = initial?.dataset.df || '';

    const mark = seconds => {
      const at = Math.max(0, Math.min(timeline.total || 0, seconds || 0));
      root.dataset.at = String(at);
      setTime(root, at, timeline.total);
      return at;
    };
    const linked = () => root.dataset.mode === 'final' || (!final && !!main && root.dataset.raw === main);
    const updateClock = () => {
      if (!root.isConnected || video.hidden || !video.readyState) return;
      clock.textContent = time(video.currentTime) + ' / ' + time(video.duration);
      if (linked()) mark(video.currentTime);
    };
    video.ontimeupdate = updateClock;
    video.onerror = () => {
      if (!video.hidden) hint.textContent = '无法播放，请检查文件格式';
    };
    function show(card, restore = false) {
      const file = card?.dataset.df;
      const isImage = card?.dataset.daud === '2';
      const src = file ? `/files/projects/${encodeURIComponent(pid)}/raw/${encodeURIComponent(file)}` : final;
      if (!src || (!restore && video.getAttribute('src') === src && !video.hidden && !video.error)) return;
      if (file) root.dataset.raw = file;
      root.dataset.mode = file ? 'raw' : 'final';
      title.textContent = title.title = file || (dirty ? '旧预览 · 待重新生成' : '成片预览');
      raw.setAttribute('aria-pressed', String(!!file));
      output.setAttribute('aria-pressed', String(!file));
      for (const item of cards()) item.setAttribute('aria-pressed', String(item === card));
      video.pause();
      $('#tlPreviewEmpty', root).hidden = true;
      expand.hidden = false;
      image.hidden = !isImage;
      video.hidden = isImage;
      hint.textContent = !file ? '低清预览，以剪映为准' : isImage ? '点击图片放大' :
        card.dataset.daud === '1' ? '音频试听' : linked() ? '原片预览' : '素材预览';
      clock.textContent = '';
      if (isImage) {
        video.removeAttribute('src');
        image.src = image.dataset.imgZoom = src;
        image.alt = file;
        return;
      }
      const start = restore && saved.src === src ? saved.seconds : 0;
      video.onloadedmetadata = () => {
        const target = linked() ? Number(root.dataset.at) : start;
        if (target && Number.isFinite(video.duration)) video.currentTime = Math.min(target, video.duration);
        updateClock();
      };
      video.src = src;
    }
    const pool = $('#drop',root);
    pool.addEventListener('click',e=>{
      const card=e.target.closest('.file');
      if(card) show(card);
    });
    pool.addEventListener('keydown',e=>{
      const card=e.target.closest('.file');
      if(card && (e.key==='Enter'||e.key===' ')){e.preventDefault();card.click();}
    });
    raw.onclick = () => show(byName(root.dataset.raw));
    output.onclick = () => show(null);
    mark(saved.at);
    const preferFinal = final && (saved.mode !== 'raw' || saved.final !== final);
    show(preferFinal ? null : initial, true);

    // Auditioning a pool item must not move the project playhead.
    const seek = sec => {
      const at = mark(sec);
      if (!linked() && (final || byName(main))) show(final ? null : byName(main));
      if (linked() && !video.hidden && video.readyState && Number.isFinite(video.duration)) {
        video.currentTime = Math.min(at, video.duration);
      }
    };
    bindRuler(root, timeline.total, seek);
    return seek;
  }
  return {textEffects, projectTitle, cameraLabel, folderButton, poolZone, bindPool, label, toggle, freeSlot, bindSwitches, bindAdd, time, scale, bindZoom, bindMarquee, bindRuler, setTime, workspace, stage, zoomTools, snapshot, scriptPanel, bindWorkspace};
})();
