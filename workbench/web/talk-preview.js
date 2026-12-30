// 素材库的试排仅在当前页面中生效，不写入项目或模板。
const TalkPreview = (() => {
  let active = null;
  const enabled = () => state.libTalk === true;
  const selection = () => Array.from(state.picks?.values() || [])
    .filter(x => x.kind === '版式')
    .map(x => LIB.layouts.find(l => l.name === x.id && l.previewable))
    .filter(Boolean);

  function dispose() {
    active?.dispose();
    active = null;
  }

  function grid(body) {
    const bar = $('.ot-bar', body);
    bar.insertAdjacentHTML('afterbegin', `<div class="seg" id="libTalk" role="group" aria-label="预览模式">
      <button data-mode="plain" aria-pressed="${!enabled()}" class="${enabled() ? '' : 'on'}">纯动效</button>
      <button data-mode="talk" aria-pressed="${enabled()}" class="${enabled() ? 'on' : ''}" title="卡片静音，点开可听例句或换成自己的视频">口播讲解</button></div>`);
    bar.insertAdjacentHTML('beforeend', `<button class="btn sm" id="otSequence" title="选中多个版式，可用当前风格按选择顺序连播">${odIcon('play')}连播已选</button>`);
    $$('[data-mode]',bar).forEach(button => {
      button.onclick = () => {
        const talk = button.dataset.mode === 'talk';
        if (talk === enabled()) return;
        state.libTalk = talk;
        renderLayouts(body);
      };
    });
    $('#otSequence',bar).onclick = playlist;
  }
  function playlist() {
    const queue = selection();
    if (queue.length < 2) return toast('请先按播放顺序选中至少两个能独立预览的版式。');
    open(queue);
  }
  const host = '<div class="ot-host"></div>';
  function tint(stage, iframe) {
    const doc = iframe.contentDocument;
    const paper = iframe.contentWindow.getComputedStyle(doc.documentElement).getPropertyValue('--paper');
    if (!CSS.supports('color', paper)) return;
    stage.style.background = paper.trim();
    doc.documentElement.style.background = 'transparent';
    doc.body.style.background = 'transparent';
    const root = doc.querySelector('#root.bg-paper');
    if (!root) return;
    const bg = iframe.contentWindow.getComputedStyle(root);
    if (bg.backgroundImage.includes('gradient(') && !bg.backgroundImage.includes('url(')) {
      stage.style.backgroundImage = bg.backgroundImage;
      stage.style.backgroundSize = bg.backgroundSize;
      stage.style.backgroundPosition = bg.backgroundPosition;
      root.style.background = 'transparent';
    }
  }
  function fitPartition(iframe) {
    const root = iframe.contentDocument.querySelector('#root[data-core-height]');
    if (!root) return;
    const height = Number(root.dataset.height);
    const core = Number(root.dataset.coreHeight);
    const top = parseFloat(iframe.contentWindow.getComputedStyle(root).getPropertyValue('--od-core-top'));
    if (!(height > core && core > 0 && top >= 0 && top + core <= height)) return;
    iframe.style.setProperty('--ot-frame-height', (100 * height / core) + '%');
    iframe.style.setProperty('--ot-frame-offset', (-100 * top / height) + '%');
  }
  function prepare(target,item,aspect) {
    if (!enabled()) return target;
    target.classList.add('ot-stage');
    target.classList.toggle('ot-tall',aspect === '9x16');
    target.innerHTML = `${host}<div class="ot-art"></div><div class="ot-sub"></div>`;
    $('.ot-sub',target).textContent = TalkPlayer.captions(item.example || '')[0] || '';
    return $('.ot-art',target);
  }
  function thumbnail(target, url, item, aspect) {
    const iframe = document.createElement('iframe');
    iframe.title = item.label;
    if (enabled()) iframe.onload = () => { if (iframe.isConnected) tint(target, iframe); };
    iframe.src = url;
    ($('.ot-art',target) || target).append(iframe);
    return iframe;
  }
  function markup(items) {
    const multiple = items.length > 1;
    const options = LIB.styles.map(s => `<option value="${esc(s.name)}">${esc(s.label)}</option>`).join('');
    const shots = items.map((l,i) => `<button class="ot-shot" data-index="${i}"><span>${String(i+1).padStart(2,'0')}</span>${esc(l.label)}</button>`).join('');
    return `<div class="ot-title"><h2>${multiple ? '连播已选' : '口播讲解'} <span id="otName"></span></h2>
      <button class="btn sm" id="otClose">关闭</button></div>
      <div class="ot-tools">
        <div class="seg" id="otAspect"><button data-value="16x9">横版</button><button data-value="9x16">竖版</button></div>
        <label>风格 <select id="otStyle">${options}</select></label>
        <label>人物试排 <select id="otPosition" title="仅供预览，项目出镜方式在口播轨设置"></select></label>
        <button class="btn sm" id="otEdit">纯动效与字段</button>
      </div>
      <div class="ot-body"><div class="ot-left">
        <div class="ot-view"><div class="ot-stage" id="otStage"><div class="ot-art"></div>
          <div class="ot-host"><video playsinline preload="metadata"></video></div><div class="ot-sub"></div>
        </div></div>
        <div class="ot-controls"><button class="btn sm primary" id="otPlay" disabled>播放</button>
          <button class="btn sm" id="otReplay" disabled>重播</button>
          <input id="otSeek" type="range" min="0" max="1" step=".001" value="0" aria-label="当前镜头进度" disabled>
          <output id="otTime"></output><button class="btn sm" id="otMute">静音</button></div>
      </div><aside>
        ${multiple ? `<div class="ot-label">播放顺序 · ${items.length} 个镜头</div><div class="ot-queue">${shots}</div>` : '<div id="otWhen"></div>'}
        <label class="ot-label" for="otLine">示例口播</label>
        <textarea id="otLine" maxlength="180" rows="3" placeholder="输入一句讲解词"></textarea>
        <p>人物位置和例句仅供预览。画面内容可在「纯动效与字段」里调整。</p>
        <input type="file" id="otVideoFile" accept="video/*" hidden>
        <button class="btn sm" id="otChoose">换成我的口播视频</button>
        <button class="btn sm" id="otReset" hidden>恢复示例</button>
        <p id="otStatus" role="status">使用本地语音朗读。视频仅在当前页面试排。</p>
        ${multiple ? '' : '<button class="btn" id="otPick"></button>'}
      </aside></div>`;
  }

  function open(items, initialData, preferences = {}) {
    const box = modal(markup(items));
    box.classList.add('ot-modal');
    const get = s => $(s,box);
    const stage = get('#otStage'), art = get('.ot-art'), style = get('#otStyle');
    let aspect = ['9x16','3x4'].includes(preferences.aspect || state.aspect) ? '9x16' : '16x9';
    let current = 0, request = 0;
    const lines = new Map(items.map(l => [l.name,l.example || '']));
    const player = TalkPlayer.create(box, offset => {
      if (current + 1 < items.length && player.remaining(offset)) load(current+1,true,offset);
    });
    const session = {dispose() { request++; player.dispose(); }};
    active = session;
    style.value = preferences.style || state.style;
    if (!style.value) style.selectedIndex = 0;
    get('#otLine').addEventListener('input',e => lines.set(items[current].name,e.target.value));
    get('#otChoose').onclick = () => get('#otVideoFile').click();
    const position = get('#otPosition');
    position.onchange = () => { stage.dataset.position = position.value; };
    function setAspect(value) {
      aspect = value;
      const tall = value === '9x16';
      const selected = position.value || 'auto';
      position.replaceChildren(
        new Option(tall ? '上方分区' : '左侧分区', 'auto'),
        new Option(tall ? '右上分区' : '右侧分区', 'right'),
        new Option('右上小窗', 'tr'),
        tall ? new Option('下方小窗', 'bc') : new Option('右下小窗', 'br')
      );
      const bottom = selected === 'bc' || selected === 'br';
      position.value = bottom ? (tall ? 'bc' : 'br') : selected;
      stage.dataset.position = position.value;
      stage.classList.toggle('ot-tall', tall);
      $$('#otAspect button', box).forEach(b => b.classList.toggle('on', b.dataset.value === value));
    }
    setAspect(aspect);
    get('#otClose').onclick = closeModal;
    get('#otEdit').onclick = () => {
      openLayout(items[current].name,true,initialData,{aspect,style:style.value});
    };
    let sessionPlayback = null;
    function reframe() {
      sessionPlayback = player.snapshot() || sessionPlayback;
      load(current, sessionPlayback?.running, sessionPlayback?.offset, sessionPlayback?.time);
    }
    style.onchange = reframe;
    $$('#otAspect button',box).forEach(b => {
      b.onclick = () => {
        if (aspect !== b.dataset.value) { setAspect(b.dataset.value); reframe(); }
      };
    });
    const shots = $$('.ot-shot',box);
    shots.forEach((button,i) => { button.onclick = () => load(i,true); });
    if (items.length === 1) {
      const item = items[0];
      get('#otWhen').textContent = item.when || item.label;
      const key = '版式|' + item.name;
      const refresh = () => {
        const picked = state.picks?.has(key);
        get('#otPick').textContent = picked ? '取消选中' : '选中这个版式';
        get('#otPick').classList.toggle('primary',!!picked);
      };
      get('#otPick').onclick = () => {
        const button = document.querySelector('[data-lpick="' + CSS.escape(item.name) + '"]');
        if (button) button.click();
        refresh();
      };
      refresh();
    }
    async function load(index, autoplay = false, offset = 0, atTime) {
      const token = ++request;
      const item = items[index];
      current = index;
      player.prepare();
      window.__odOpenLayout = item.name;
      get('#otName').textContent = item.label;
      get('#otLine').value = lines.get(item.name);
      shots.forEach((button,i) => button.setAttribute('aria-current',String(i===index)));
      shots[index]?.scrollIntoView({block:'nearest'});
      stage.setAttribute('aria-busy','true');
      function fail() {
        if (token !== request) return;
        stage.removeAttribute('aria-busy');
        art.replaceChildren();
        get('#otStatus').textContent = '无法加载此动效，请切换风格重试或查看纯动效。';
      }
      try {
        const r = await api('/api/preview-layout',{name:item.name,style:style.value,aspect,data:initialData});
        if (token !== request) return;
        const iframe = document.createElement('iframe');
        iframe.title = item.label;
        iframe.onload = async () => {
          try {
            if (token !== request) return;
            await iframe.contentDocument.fonts.ready;
            if (token !== request) return;
            const timeline = iframe.contentWindow.__timelines?.root;
            if (!timeline) return fail();
            tint(stage,iframe);
            if (aspect === '9x16') fitPartition(iframe);
            stage.removeAttribute('aria-busy');
            player.bind(timeline,offset,autoplay,r.duration,atTime);
            sessionPlayback = null;
          } catch { fail(); }
        };
        iframe.onerror = fail;
        iframe.src = r.url;
        art.replaceChildren(iframe);
      } catch { fail(); }
    }
    load(0);
  }
  window.addEventListener('pagehide',dispose);
  return {open, grid, enabled, prepare, thumbnail, playlist, selection, dispose};
})();
