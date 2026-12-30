// The gallery previews a lightweight copy. Delivery always uses the full resolution render.
const MotionVersions=(()=>{
  const range=g=>g.from===g.to?g.from:g.from+'–'+g.to;
  function html(groups=[],busy=false) {
    if(!groups.length)return '';
    const count=groups.reduce((n,g)=>n+g.items.length,0);
    const cards=groups.map((g,i)=>g.items.map((v,j)=>{
      const title=layoutLabel(v.layout)||'历史渲染';
      const label=!v.available?'文件缺失':!v.compatible?'画幅或透明模式不同':v.selected?'使用中':'用于剪辑';
      const ratio=/^([1-9]\d{0,3})x([1-9]\d{0,3})$/.exec(v.aspect||'');
      const aspect=ratio?ratio[1]+'/'+ratio[2]:'16/9';
      return `<article class="mv-card" style="--mv-aspect:${aspect}" data-mv-group="${i}" data-version-number="${v.number}" data-active="${v.selected}">
        <div class="mv-frame"><video muted controls playsinline preload="none" aria-label="${esc(title+' 版本 '+v.number)}"
          ${v.available?'data-mv-url="'+esc(v.url)+'"':''}></video>
          <div class="mv-caption">
            <div title="${esc(g.id)} · ${esc(title)}"><strong>${esc(title)}</strong>
              <small>${esc(range(g))} · V${v.number}${v.latest?' · 最新':''}</small></div>
          <button type="button" class="btn sm" data-use-version="${j}" aria-pressed="${v.selected}"
             ${busy||v.selected||!v.available||!v.compatible?'disabled':''}>${label}</button></div>
        </div>
      </article>`;
    }).join('')).join('');
    return `<section class="card mv-gallery"><header><h3>动效预览</h3>${groups.some(g=>!g.material&&g.items.some(i=>!i.version?.startsWith('prior.')))?'<button class="btn sm" data-mv-clean>清理未使用</button>':''}<small>${groups.length} 个分镜 · ${count} 个版本</small>
      ${count>groups.length?'<label><input type="checkbox" data-mv-filter>只看多版本</label>':''}</header>
      <div class="mv-list">${cards}</div></section>`;
  }

  function bind(root,groups=[],choose){
    const gallery=$('.mv-gallery',root);
    if(!gallery)return;
    $('[data-mv-clean]',gallery)?.addEventListener('click',MotionStorage.jump);
    const cards=$$('.mv-card',gallery);
    // Keep source order across columns. One tall card never reserves an entire row.
    const list=$('.mv-list',gallery);
    const measure=new ResizeObserver(entries=>{
      for(const entry of entries){
        const height=entry.contentRect.height;
        if(height)entry.target.parentElement.style.gridRowEnd='span '+Math.ceil((height+14)/2);
      }
      list.classList.add('mv-measured');
    });
    for(const card of cards)measure.observe($('.mv-frame',card));
    const pool=$('.pool-card #drop,.pool-card .cut-pool',root);
    if(pool){
      const entries=groups.flatMap(group=>group.items.map(row=>({group,row})));
      const item=({group,row},i)=>{
        const label=layoutLabel(row.layout)||'历史渲染';
        const title=range(group)+' · '+label+' · V'+row.number;
        return `<button type="button" data-mv-link="${i}" title="${esc(title)}" aria-label="${esc(title)}">
          <video muted playsinline preload="none" data-mv-poster="${esc(row.poster||'')}" data-mv-url="${row.available?esc(row.url):''}"></video>
          <span>${esc(range(group))} · V${row.number}</span></button>`;
      };
      pool.insertAdjacentHTML('beforeend',`<details class="mv-pool"><summary>已渲染动效 · ${entries.length}</summary>
        <div>${entries.map(item).join('')}</div></details>`);
      const shelf=$('.mv-pool',pool);
      shelf.ontoggle=()=>{
        if(shelf.open)for(const video of $$('video[data-mv-url]',shelf)){
          if(video.dataset.mvUrl&&!video.getAttribute('src'))observer.observe(video);
        }
      };
      for(const jump of $$('[data-mv-link]',shelf))jump.onclick=e=>{
        e.stopPropagation();
        const card=cards[Number(jump.dataset.mvLink)];
        if(filter?.checked){filter.checked=false;toggle();}
        card.scrollIntoView({block:'center'});
        $('video',card).focus({preventScroll:true});
      };
      $('summary',shelf).onclick=e=>e.stopPropagation();
    }
    const filter=$('[data-mv-filter]',gallery);
    const toggle=()=>cards.forEach(card=>{
      card.hidden=!!filter?.checked&&groups[Number(card.dataset.mvGroup)].items.length===1;
      if(card.hidden)$('video',card).pause();
    });
    if(filter)filter.onchange=toggle;
    const observer=new IntersectionObserver(entries=>{
      for(const entry of entries){
        const video=entry.target;
        if(!video.isConnected){observer.disconnect();return;}
        if(!entry.isIntersecting)continue;
        video.preload='metadata';
        video.poster=video.dataset.mvPoster||video.dataset.mvUrl+'&poster=1';
        video.src=video.dataset.mvUrl;
        observer.unobserve(video);
      }
    },{rootMargin:'140px'});
    for(const card of cards){
      const group=groups[Number(card.dataset.mvGroup)];
      const button=$('[data-use-version]',card);
      const row=group.items[Number(button.dataset.useVersion)];
      const video=$('video',card);
      if(row.poster)video.dataset.mvPoster=row.poster;
      if(row.available)observer.observe(video);
      video.onpause=()=>card.classList.remove('is-playing');
      video.onplay=()=>{
        card.classList.add('is-playing');
        $$('.mv-card video',gallery).forEach(other=>{if(other!==video)other.pause();});
      };
      button.onclick=async()=>{
        if(gallery.inert||button.disabled)return;
        const filtered=filter?.checked;
        gallery.inert=true;
        try {
          await choose({id:group.id,version:row.version,revision:group.revision,material:!!group.material});
          const next=$('[data-mv-filter]',root);
          if(next&&filtered){next.checked=true;next.onchange();}
          toast('已选用 '+range(group)+' 的 V'+row.number+'，请重新生成预览');
        } catch(e){toast(e.message,true);}
        finally{gallery.inert=false;}
      };
    }
  }
  return {html,bind};
})();
