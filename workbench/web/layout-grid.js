// Only the active grid owns players. A detached card can never claim a late response.
const LayoutGrid = (() => {
  const pages = new Map();
  let current;
  const dispose = () => { current?.dispose(); current = undefined; };
  const suspend = () => current?.suspend();
  const resume = () => current?.schedule();
  const invalidate = () => pages.clear();

  function pageFor(query) {
    const key = JSON.stringify(query);
    if (!pages.has(key)) {
      const request = api('/api/preview-layout', query).catch(error => {
        if (pages.get(key) === request) pages.delete(key);
        throw error;
      });
      pages.set(key, request);
      if (pages.size > 300) pages.delete(pages.keys().next().value);
    }
    return pages.get(key);
  }

  function mount(body, items, style, aspect) {
    dispose();
    const lib = new Map(items.map(item => [item.name, item]));
    const cards = $$('.lcard', body);
    const active = new Map(), visible = new Set(), nearby = new Set(), failed = new Set();
    const listeners = new AbortController();
    const signal = listeners.signal;
    const toggle = $('#libAutoplay', body);
    let timer, scrollTimer, scrolling = false, covers = 0, preferred;
    const eligible = () => !signal.aborted && state.tab === 'library' && state.sub === 'layouts'
      && !document.hidden && $('#modal').hidden && body.isConnected;
    const query = card => ({name:card.dataset.name, style, aspect:aspect === '9x16' ? '3x4' : '16x9'});
    const slot = card => $('.ot-art',card) || $('.frame',card);
    const inside = card => {
      const rect = card.getBoundingClientRect(), box = body.getBoundingClientRect();
      return rect.height > 0 && rect.bottom > Math.max(0, box.top) &&
        rect.top < Math.min(innerHeight, box.bottom);
    };
    const score = card => {
      if (preferred === card) return -Infinity;
      const rect = card.getBoundingClientRect(), box = body.getBoundingClientRect();
      return Math.hypot(rect.top + rect.bottom - box.top - box.bottom,
                        rect.left + rect.right - box.left - box.right) - (active.has(card) ? 48 : 0);
    };
    function remove(card) {
      clearTimeout(active.get(card)?.timeout);
      active.delete(card);
      $('iframe',card)?.remove();
      card.classList.remove('od-playing');
    }
    function suspend() {
      clearTimeout(timer);
      [...active.keys()].forEach(remove);
    }
    function start(card, retry = true) {
      const entry = {};
      const valid = () => active.get(card) === entry && eligible() && inside(card);
      active.set(card,entry);
      const fail = () => {
        if (active.get(card) !== entry) return;
        remove(card);
        pages.delete(JSON.stringify(query(card)));
        if (retry && eligible() && inside(card) && !scrolling) return start(card,false);
        failed.add(card);
        const button = document.createElement('button');
        button.className = 'btn sm od-retry';
        button.textContent = '重试预览';
        button.onclick = event => {
          event.stopPropagation();
          button.remove();
          failed.delete(card);
          preferred = card;
          schedule();
        };
        $('.frame',card).append(button);
        schedule();
      };
      entry.timeout = setTimeout(fail, 10000);
      pageFor(query(card)).then(({url}) => {
        if (!valid() || scrolling) {
          if (active.get(card) === entry) remove(card);
          return;
        }
        const frame = TalkPreview.thumbnail($('.frame',card),url,lib.get(card.dataset.name),aspect);
        frame.addEventListener('error',fail,{once:true});
        frame.addEventListener('load',async () => {
          try {
            await frame.contentDocument.fonts.ready;
            if (!valid()) return;
            if (!frame.contentWindow.__timelines?.root) return fail();
            clearTimeout(entry.timeout);
            card.classList.add('od-playing');
          } catch { fail(); }
        },{once:true});
      }).catch(fail);
    }
    function fillCovers() {
      if (!eligible() || scrolling) return;
      const pending = [...nearby].filter(c => !c.dataset.cover).sort((a,b)=>score(a)-score(b));
      for (const card of pending.slice(0, Math.max(0,2-covers))) {
        covers++;
        card.dataset.cover = 'loading';
        const image = new Image();
        image.alt = '';
        image.className = 'od-cover';
        image.decoding = 'async';
        const done = success => {
          covers--;
          if (signal.aborted) return;
          card.dataset.cover = success ? 'ready' : 'failed';
          if (success && nearby.has(card)) slot(card).prepend(image);
          else if (success) delete card.dataset.cover;
          else if (nearby.has(card) && !card.dataset.retried) {
            card.dataset.retried = '1';
            setTimeout(() => {
              if (!signal.aborted) { delete card.dataset.cover; fillCovers(); }
            }, 3000);
          }
          fillCovers();
        };
        image.onload = () => done(true);
        image.onerror = () => done(false);
        image.src = '/api/layout-cover?' + new URLSearchParams(query(card));
      }
    }
    function update() {
      if (!eligible()) return suspend();
      if (scrolling) return;
      const next = toggle.checked ? [...visible].filter(c => !failed.has(c) && inside(c))
        .sort((a,b)=>score(a)-score(b)).slice(0,3) : [];
      for (const card of active.keys()) if (!next.includes(card)) remove(card);
      for (const card of next) if (!active.has(card)) start(card);
      fillCovers();
    }
    function schedule() {
      clearTimeout(timer);
      timer = setTimeout(update, 45);
    }
    toggle.checked = !matchMedia('(prefers-reduced-motion: reduce)').matches;
    try {
      const saved = localStorage.getItem('od-layout-play');
      if (saved !== null) toggle.checked = saved === '1';
    } catch {}
    toggle.onchange = () => {
      try { localStorage.setItem('od-layout-play', toggle.checked ? '1' : '0'); } catch {}
      update();
    };
    const near = new IntersectionObserver(entries => {
      for (const entry of entries) {
        const card = entry.target;
        if (entry.isIntersecting) nearby.add(card);
        else {
          nearby.delete(card);
          $('.od-cover',card)?.remove();
          if (card.dataset.cover !== 'loading') delete card.dataset.cover;
        }
      }
      schedule();
    },{root:body, rootMargin:'200px'});
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        const card = entry.target;
        if (entry.isIntersecting && entry.intersectionRatio > 0) visible.add(card);
        else { visible.delete(card); remove(card); }
      }
      schedule();
    },{root:body,threshold:[0,0.001]});
    for (const card of cards) {
      const item = lib.get(card.dataset.name);
      card.tabIndex = 0;
      card.onclick = () => openLayout(item.name);
      card.onkeydown = e => { if(e.key === 'Enter' && e.target === card) card.click(); };
      card.onmouseenter = card.onfocusin = () => { preferred = card; schedule(); };
      card.onmouseleave = card.onfocusout = () => {
        if (preferred === card) { preferred = null; schedule(); }
      };
      const target = TalkPreview.prepare($('.frame',card),item,aspect);
      const placeholder = document.createElement('span');
      placeholder.className = 'od-placeholder';
      placeholder.textContent = item.label;
      target.append(placeholder);
      near.observe(card);
      observer.observe(card);
    }
    body.addEventListener('scroll', () => {
      scrolling = true;
      for (const card of active.keys()) if (!inside(card)) remove(card);
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(() => { scrolling = false; update(); },150);
    },{passive:true,signal});
    document.addEventListener('visibilitychange', () => document.hidden ? suspend() : schedule(), {signal});
    window.addEventListener('resize',schedule,{signal});
    window.addEventListener('pagehide',suspend,{signal});
    window.addEventListener('pageshow',schedule,{signal});
    current = {schedule,suspend,dispose(){
      listeners.abort();
      clearTimeout(scrollTimer);
      near.disconnect();
      observer.disconnect();
      suspend();
    }};
  }

  async function storage(body) {
    const panel = document.createElement('section');
    panel.className = 'card ms-panel';
    panel.innerHTML = '<header><h3>素材库预览缓存</h3><button class="btn sm" disabled>清空新版缓存</button></header><div class="ms-status">读取中…</div><p>只清理可重新生成的版式封面和页面。旧版目录、项目动效和原素材均保留。</p>';
    body.prepend(panel);
    const info = $('.ms-status',panel), button = $('button',panel);
    try {
      const summary = await api('/api/layout-cache?legacy=1');
      function draw(data) {
        const mb = bytes => (bytes/1048576).toFixed(1);
        info.textContent = data.count+' 组 · '+mb(data.bytes)+' / '+mb(data.limit)+' MiB · 本次启动命中 '+data.hits+' 次 · 构建 '+data.builds+' 次 · 旧版 '+summary.legacy+' 组';
        button.disabled = !data.count;
      }
      draw(summary);
      button.onclick = async () => {
        if (!await odConfirm('清空新版预览缓存？','保留旧版目录和项目文件。下次浏览将按需重新生成。','清空')) return;
        button.disabled = true;
        try {
          const data = await api('/api/layout-cache',{act:'clear'});
          invalidate();
          draw(data);
          toast(data.count ? '已保留正在生成或包含未知文件的目录' : '新版预览缓存已清空');
        } catch(e) { button.disabled = false; toast(e.message,true); }
      };
    } catch { info.textContent = '无法读取，请检查工作台服务是否已更新。'; }
  }
  return {mount,dispose,suspend,resume,invalidate,storage};
})();
