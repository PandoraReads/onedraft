const MotionStorage=(()=>{
  const size=n=>n<1024?n+' B':n<1048576?Math.ceil(n/1024)+' KiB':(n/1048576).toFixed(1)+' MiB';
  const total=list=>size(list.reduce((s,r)=>s+r.size,0));
  const warn='部分旧剪映草稿无法核对引用。请先确认旧草稿不再依赖这些文件。';
  const jump=()=>{
    state.sub='motion-storage';
    $$('#libNav button').forEach(x=>x.classList.toggle('on',x.dataset.sub===state.sub));
    $('#libBody').scrollTop=0;
    showTab('library');
  };

  async function library(body){
    body.innerHTML='<section class="card ms-panel"><header><h3>动效清理</h3><select aria-label="选择项目" hidden></select></header><div class="ms-body">正在读取项目…</div></section>';
    LayoutGrid.storage(body);
    const select=$('select',body), box=$('.ms-body',body);
    let tab='unused', token=0;
    const error=e=>{
      box.innerHTML=`<p>${esc(e.message)}</p><button class="btn sm">重新读取</button>`;
      $('button',box).onclick=()=>library(body);
    };
    function draw(view){
      const trash=tab==='trash';
      const list=view.items.filter(r=>r.recycled===trash);
      const tabs=[['unused','未使用'],['trash','回收站']].map(([k,title])=>{
        const items=view.items.filter(r=>r.recycled===(k==='trash'));
        return `<button class="btn sm${tab===k?' primary':''}" data-ms-tab="${k}" aria-pressed="${tab===k}">${title} · ${items.length} 个 / ${total(items)}</button>`;
      });
      const rows=list.map(r=>`<label class="ms-item">
        <input type="checkbox" data-ms-id="${esc(r.id)}">
        <span>${esc(layoutLabel(r.layout)||r.layout||'历史动效')} <small>${r.cut?'素材剪辑':'分镜'} · ${esc(r.shot)}${r.locked?' · 被引用，仅可恢复':''}</small></span>
        <b>V${esc(r.number)}</b><small>${r.at?new Date(r.at*1000).toLocaleString():''}</small><strong>${size(r.size)}</strong>
      </label>`);
      box.innerHTML=`<div class="ms-bar">${tabs.join('')}<button class="btn sm" data-ms-act="cache" ${view.cache?'':'disabled'}>清空预览缓存 · ${size(view.cache)}</button></div>
        <p>${trash?'恢复后可重新用于剪辑。永久删除才会释放空间。':'保留每个分镜的最新版本、已选版本及已识别的时间线与草稿引用。已保护 '+view.protected+' 个版本。'}</p>
        ${view.unknown?'<p class="ms-warn">'+warn+'</p>':''}
        ${rows.length?`<div class="ms-bar ms-actions"><label><input type="checkbox" data-ms-all> 全选</label><small data-ms-count></small>
        ${trash?'<button class="btn sm" data-ms-act="restore">恢复</button><button class="btn sm danger" data-ms-act="purge">永久删除</button>':'<button class="btn sm primary" data-ms-act="recycle">移入回收站</button>'}</div>
        <div class="ms-list">${rows.join('')}</div>`:`<div class="ms-empty">${trash?'回收站为空':'没有可清理的历史版本'}</div>`}`;
      const all=$('[data-ms-all]',box), checks=$$('[data-ms-id]',box);
      const selected=()=>list.filter((r,i)=>checks[i].checked);
      function sync(){
        const items=selected();
        all.checked=items.length===checks.length;
        all.indeterminate=!!items.length&&!all.checked;
        $('[data-ms-count]',box).textContent=`已选 ${items.length} 个 · ${total(items)}`;
        $$('.ms-actions button',box).forEach(b=>b.disabled=!items.length||(b.dataset.msAct==='purge'&&items.some(i=>i.locked)));
      }
      if(all){
        all.onchange=()=>{checks.forEach(c=>c.checked=all.checked);sync();};
        checks.forEach(c=>c.onchange=sync);
        sync();
      }
      $$('[data-ms-tab]',box).forEach(b=>b.onclick=()=>{tab=b.dataset.msTab;draw(view);});
      $$('[data-ms-act]',box).forEach(b=>b.onclick=async()=>{
        const act=b.dataset.msAct, items=selected(), id=select.value;
        const msg={cache:'只删除可重新生成的预览缓存。',recycle:'将从动效预览中移除，可在回收站恢复。',purge:'删除后无法恢复。'};
        const info=act==='cache'?size(view.cache):items.length+' 个版本，共 '+total(items);
        if(act!=='restore'&&!await odConfirm(b.textContent,info+'。'+msg[act]+(view.unknown&&act!=='cache'?warn:''),'确认'))return;
        if(b.isConnected&&id===select.value)load({act,revision:view.revision,ids:items.map(i=>i.id)});
      });
    }
    async function load(data={act:'scan'}){
      const seq=++token;
      box.textContent=data.act==='scan'?'正在核对引用…':'处理中…';
      select.disabled=true;
      try{
        const view=await api('/api/projects/'+encodeURIComponent(select.value)+'/motion-cleanup',data);
        if(seq===token&&box.isConnected)draw(view);
      }catch(e){if(seq===token)error(e);}
      finally{if(seq===token)select.disabled=false;}
    }
    try{
      const projects=await api('/api/motion-storage');
      if(!projects.length){box.textContent='还没有生成动效的项目';return;}
      if(!body.contains(box))return;
      select.replaceChildren(...projects.map(p=>new Option(p.title,p.id,false,p.id===state.pid)));
      select.hidden=false;
      select.onchange=()=>{tab='unused';load();};
      await load();
    }catch(e){error(e);}
  }
  return {library,jump};
})();
