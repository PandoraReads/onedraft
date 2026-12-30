const SkillShelf = (() => {
  const endpoint='/api/director-skills';
  const kinds={all:'所有类型',vlog:'Vlog',tutorial:'教程',explainer:'解说',general:'通用 / 其他',learning:'语言启蒙',portrait:'人物纪实',social:'社交短片'};
  const triggers={...kinds,footage:'素材剪辑',sync:'实录与讲解配对',talking:'真人口播',language:'外语与阅读',product:'教程或产品演示',screen:'教程或录屏操作',
    knowledge:'解说或概念讲解',media:'Vlog、配音或实拍素材',data:'数据、趋势或比较',brand:'相关选题'};
  const shell=()=>`<section class="psec" id="ps-skills">
    <header><h2>导演技能库</h2><p id="skCount"></p>
      <button type="button" class="btn sm" id="skPreview">试选技能</button>
      <input hidden id="skFile" type="file" accept=".md,text/markdown">
      <button type="button" class="btn sm" id="skImport">导入 SKILL.md</button>
      <button type="button" class="btn sm primary" id="skNew">新建技能</button>
    </header>
    <div class="sk-shell">
      <aside><div class="sk-find"><input id="skSearch" type="search" aria-label="搜索技能" placeholder="搜索技能或场景">
      <select id="skFilter" aria-label="按组筛选"></select></div><div id="skList"></div></aside>
      <div id="skDetail">读取本地技能…</div>
    </div>
    <p class="sk-note">按类型、录制方式和文稿内容组合使用。修改会影响下次生成，已有导演稿保持原样。自定义技能按添加顺序最多匹配 5 项。</p>
    </section>`;
  function display(row) {
    if(row.custom) return `<div class="sk-text">${esc(row.body)}</div>`;
    return row.body.split(/^## /gm).filter(t=>t.trim()).map(s=>{
      const [heading,...lines]=s.trim().split('\n');
      return `<div class="sk-part ${['示例','误区'].includes(heading)?'sk-example':''}"><b>${esc(heading)}</b>
        <span>${esc(lines.join('\n').trim())}</span></div>`;
    }).join('');
  }
  function preview() {
    const box=modal(`<div class="sk-form"><h2>试选导演技能</h2>
      <p>仅在本机按文稿、类型和录制方式匹配，不生成导演稿，不调用模型，不保存输入。</p>
      <div class="sk-fields"><label>视频类型<select id="skTryType"><option value="auto">自动判断</option>
        <option value="vlog">Vlog</option><option value="tutorial">教程</option><option value="explainer">解说</option><option value="general">通用 / 其他</option><option value="learning">语言启蒙</option><option value="portrait">人物纪实</option><option value="social">社交短片</option></select></label>
        <label>录制方式<select id="skTryMode"><option value="talking">口播 + 录屏</option><option value="footage">素材剪辑</option><option value="screencast">纯录屏</option><option value="tts">配音 + 素材</option></select></label></div>
      <label>文稿或选题<textarea id="skSample" rows="4" maxlength="16000" placeholder="例如，如何在阅读英文原文时标记一个短语"></textarea></label>
      <div class="sk-foot"><button class="btn" id="skDone">关闭</button>
        <button class="btn primary" id="skRun">查看匹配</button></div>
      <div id="skResult" aria-live="polite"></div></div>`);
    const field=id=>box.querySelector(id);
    field('#skDone').onclick=closeModal;
    const output=field('#skResult');
    field('#skRun').onclick=async()=>{
      const text=field('#skSample').value.trim();
      if(!text){output.textContent='先写一段文稿或选题';return;}
      try {
        const result=await api(endpoint,{action:'preview',kind:field('#skTryType').value,mode:field('#skTryMode').value,text});
        output.innerHTML=`<h3>${esc(kinds[result.kind])} · 匹配 ${result.items.length} 项</h3>
          <div class="sk-chips">${result.items.map(i=>`<span class="sk-pill" data-used title="${esc(i.description)}">${esc(i.title)} v${i.version}</span>`).join('')}</div>
          ${[['plan','全片规划'],['compose','镜头编排'],['repair','返修'],['review','审片']].map(([k,name])=>
            `<details><summary>${name} · 技能摘录</summary><p class="sk-text">${esc(result.prompts[k])}</p></details>`).join('')}`;
      }catch(e){output.textContent=e.message;}
    };
  }

  function bind(root) {
    const find=selector=>root.querySelector(selector);
    const search=find('#skSearch'), filter=find('#skFilter'), detail=find('#skDetail'), list=find('#skList');
    let book,current,busy=false;
    const rows=()=>book.items.filter(x=>(!filter.value||x.group===filter.value)
      &&[x.title,x.description,x.keywords,x.id].join(' ').toLowerCase().includes(search.value.trim().toLowerCase()));
    function drawList() {
      const previous=list.scrollTop;
      const visible=rows();
      if(!visible.some(x=>x.id===current)) current=visible[0]?.id;
      const groups=[...new Set(visible.map(x=>x.group))];
      list.innerHTML=groups.map(g=>`<h4>${esc(g)}<span>${visible.filter(x=>x.group===g).length}</span></h4>`+
        visible.filter(x=>x.group===g).map(x=>`<button type="button" data-skill-id="${esc(x.id)}" aria-pressed="${x.id===current}">
          <i class="${x.enabled?'sk-lit':''}" title="${x.enabled?'已启用':'已停用'}"></i>${esc(x.title)}${x.version>1?`<small>v${x.version}</small>`:''}</button>`).join('')
      ).join('')||'<p class="sk-note">没有匹配的技能</p>';
      list.scrollTop=previous;
      drawDetail();
    }
    function drawDetail() {
      const r=book.items.find(x=>x.id===current);
      if(!r){detail.textContent='请更换关键词或选择其他分类。';return;}
      const condition=r.custom?[kinds[r.kind],r.keywords].filter(Boolean).join(' · '):triggers[r.rule];
      detail.innerHTML=`<div class="sk-tools">
        <span>${esc(r.group)}　/　v${r.version}</span>
        <button class="btn sm" id="skEdit">编辑</button>
        <button id="skToggle" role="switch" aria-checked="${r.enabled}"><i></i>${r.enabled?'已启用':'已停用'}</button></div>
        <h3>${esc(r.title)}</h3><p class="sk-summary">${esc(r.description)}</p>
        <span class="sk-pill">适用　${esc(condition||'按内容匹配')}</span>
        ${r.custom?'<p class="sk-note">仅将正文作为剪辑参考发送给生成时选定的模型。只取开头最多 600 字符，受总长度限制。不会执行脚本或读取附件。</p>':''}
        <div class="sk-parts">${display(r)}</div>
        <div class="sk-foot">${r.history.length>1?`<select id="skHistory" aria-label="选择历史版本">${r.history.slice(0,-1).reverse().map(h=>`<option value="${h.version}">v${h.version}　${esc(h.time)}</option>`).join('')}</select>
        <button id="skRestore" class="btn sm">恢复此版</button>`:''}
        ${r.custom?'<button class="btn sm" id="skRemove">删除技能</button>':r.version>1?'<button class="btn sm" id="skReset">恢复内置</button>':''}</div>`;
      detail.scrollTop=0;
      find('#skToggle').onclick=async()=>{
        const allowed=!r.custom||r.enabled||await odConfirm('启用自定义技能？',
          `今后匹配到「${r.title}」时，AI 生成与审片会使用这段正文。请确认已移除隐私信息和无关指令。`,'确认并启用');
        if(allowed) save({action:'toggle',id:r.id,enabled:!r.enabled,approved:allowed});
      };
      find('#skEdit').onclick=()=>edit(r);
      if(find('#skRestore')) find('#skRestore').onclick=async()=>{
        const version=Number(find('#skHistory').value);
        if(await odConfirm('恢复历史版本？',`「${r.title}」将恢复为 v${version}，当前版本仍保留在历史记录里。`,'恢复此版'))
          save({action:'restore',id:r.id,version});
      };
      if(find('#skReset')) find('#skReset').onclick=async()=>{
        if(await odConfirm('恢复内置技能？',`将恢复并启用「${r.title}」的内置内容。`,'恢复并启用')) save({action:'reset',id:r.id});
      };
      if(find('#skRemove')) find('#skRemove').onclick=async()=>{
        if(await odConfirm('删除自定义技能？',`将删除「${r.title}」及其所有本地版本。`,'删除技能',{danger:true})) save({action:'remove',id:r.id});
      };
    }
    function load(next) {
      book=next;
      const group=filter.value;
      filter.innerHTML='<option value="">全部分组</option>'+[...new Set(book.items.map(x=>x.group))]
        .map(g=>`<option value="${esc(g)}">${esc(g)}</option>`).join('');
      filter.value=book.items.some(x=>x.group===group)?group:'';
      if(book.focus) current=book.focus;
      if(!current) current='continuity';
      find('#skCount').textContent=`${book.items.filter(x=>x.enabled).length} / ${book.items.length} 已启用`;
      drawList();
      const active=list.querySelector('[aria-pressed="true"]');
      if(active&&(active.offsetTop<list.scrollTop||active.offsetTop+active.offsetHeight>list.scrollTop+list.clientHeight))
        list.scrollTop=active.offsetTop-50;
    }
    async function save(data,box) {
      if(busy||!book) return;
      busy=true;
      try {
        const result=await api(endpoint,{...data,revision:book.revision});
        if(data.action==='import'){filter.value=''; search.value='';}
        if(box&&box.querySelector('#skApply'))closeModal();
        load(result);
        toast(['edit','import','restore'].includes(data.action)&&book.items.find(x=>x.id===current)?.custom?
          '已存入本地，检查内容后再启用':'技能库已更新');
      }catch(e){
        if(box?.querySelector('#skError'))box.querySelector('#skError').textContent=e.message;
        else toast(e.message,true);
      }finally{busy=false;}
    }
    function edit(row,file='') {
      if(!book)return;
      const custom=!row||row.custom;
      const inferred=file.match(/^name:\s*([^\n]+)/m)?.[1]||'';
      const box=modal(`<div class="sk-form"><h2>${row?'编辑技能':file?'导入技能':'新建技能'}</h2>
        ${custom?`<div class="sk-fields"><label>名称<input id="skTitle" maxlength="60" value="${esc(row?.title||inferred)}"></label>
          <label>视频类型<select id="skKind">${Object.entries(kinds).map(([id,name])=>`<option value="${id}" ${row?.kind===id?'selected':''}>${name}</option>`).join('')}</select></label></div>
          <label>关键词<input type="text" id="skWords" maxlength="200" value="${esc(row?.keywords||'')}" placeholder="匹配任意一个，用逗号隔开。留空时按类型匹配"></label>
          <p>保存后默认停用。仅导入 Markdown 正文，不读取外部资源。前 600 字符内写清最重要的剪辑要求。</p>`:
          `<p>${esc(row.title)} · 保留六个小节标题。修改单独保存在本机，可恢复原版。</p>`}
        <label>剪辑方法<textarea id="skBody" rows="14" maxlength="48000" spellcheck="false">${esc(row?.body||file)}</textarea></label>
        <div id="skError" role="alert"></div><div class="sk-foot"><button id="skCancel" class="btn">取消</button>
        <button id="skApply" class="btn primary">保存到本机</button></div></div>`);
      const val=id=>box.querySelector(id).value.trim();
      box.querySelector('#skCancel').onclick=closeModal;
      box.querySelector('#skApply').onclick=()=>{
        if(custom&&!val('#skTitle')){box.querySelector('#skError').textContent='请填写技能名称';return;}
        const data=custom?{title:val('#skTitle'),kind:val('#skKind'),keywords:val('#skWords')}:{};
        save({...data,action:row?'edit':'import',id:row?.id,body:val('#skBody')},box);
      };
    }
    search.oninput=filter.onchange=()=>{if(book){list.scrollTop=0;drawList();}};
    list.onclick=e=>{
      const b=e.target.closest('[data-skill-id]');
      if(b){current=b.dataset.skillId;drawList();}
    };
    find('#skPreview').onclick=preview;
    find('#skNew').onclick=()=>edit();
    find('#skImport').onclick=()=>find('#skFile').click();
    find('#skFile').onchange=async e=>{
      const file=e.target.files[0];e.target.value='';
      if(!file)return;
      try {
        if(!/\.md$/i.test(file.name)||file.size>200000)throw Error('请选择有效的 Markdown 文件');
        const text=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer());
        if(text.length>48000)throw Error('技能文件仅支持 48000 字符以内');
        edit(null,text);
      }catch(err){toast(err.message,true);}
    };
    api(endpoint).then(load).catch(e=>{detail.textContent=e.message;});
  }
  return {shell,bind};
})();
