// Material-first workspace. The ruler, zoom, switches and clip formats are shared with the script editor.
const CutStudio = (() => {
  const tabs = [['rough','粗剪'],['clip','片段'],['pack','包装']];
  function workspace({p,pack,current,timeline,pool,rows,inspector,tools,button,files}) {
    const count=current.plan.clips.length;
    return `<div class="tl-top cut-studio">
      <section class="card pool-card">
        <header class="cut-head"><h3>素材池</h3><span class="cut-count">${files.length}</span>${TimelineUI.folderButton}
          <span class="tl-tools">${button('Upload','导入素材','primary')}</span>
        </header>
        ${pool}
      </section>
      <section class="card cut-monitor">
        <header class="cut-head"><div class="cut-tabs" aria-label="预览来源">
          <button type="button" id="cutRawMode">原片</button>
          <button type="button" id="cutFinalMode" ${current.ready?'':'disabled title="请先生成预览"'}>成片</button>
        </div><span id="cutPlaying"></span></header>
        <div class="tl-preview-frame" id="cutMonitor"></div>
        <div class="tl-preview-meta"><span id="tlCurTime">00:00</span> / ${TimelineUI.time(timeline.total)}
          <span id="cutPreviewHint" class="tl-preview-hint"></span>
        </div>
      </section>
      <section class="card cut-side">
        <div class="cut-tabs" aria-label="剪辑工具">${tabs.map(([k,label])=>`<button type="button" data-panel="${k}">${label}</button>`).join('')}</div>
        <div class="cut-pane flow cut-controls" data-pane="rough">
          <div class="cut-selection"><span id="cutScope" role="status"></span><button type="button" id="cutDeselect">取消选择</button></div><small id="cutScopeHint"></small>
          <label for="cutTarget"><b id="cutDurationLabel">目标时长（秒）</b>
            <input id="cutTarget" type="number" min="0" max="21600" step="any" placeholder="不限"></label>
          <button class="cut-option" id="cutLocal" type="button"><b>本地粗剪</b><span>本机分析</span>
            <small>默认顺排。音乐驱动时按节奏选取无声镜头。</small></button>
          <label for="cutMusic">初剪配乐<select id="cutMusic"><option value="">按节奏匹配本地配乐</option>
            <option value="off">不添加</option>${Object.values(current.files).filter(f=>f.kind==='audio').map(f=>`<option value="${esc(f.name)}">${esc(f.name)}</option>`).join('')}</select></label>
          <label for="cutBrief">AI 剪辑要求<span>选填</span></label>
          <input type="text" id="cutBrief" maxlength="2000" placeholder="例如，先展示成品，再演示关键步骤">
          <button class="cut-option" id="cutStory" type="button"><b>AI 粗剪</b><span>全片规划模型</span>
            <small>按要求、画面描述、转写和参考稿选片排序。</small></button>
        </div>
        <div class="cut-pane" data-pane="clip" hidden><div id="cutProperties"></div>
          <div id="cutClipList">${inspector||'<p>在时间线点选片段，调整起止点、速度和音量。</p>'}</div>
        </div>
        <div class="cut-pane ps-pick" data-pane="pack" hidden>${pkgSettingsHTML(p,pack,{part:'pick',paceReport:DirectorUI.paceReport(current.timeline.rhythm)})}</div>
      </section>
      <section class="card tl-card">
        <header class="cut-head"><h3>时间线</h3>
          <span class="cut-count">${count} 个片段 · ${timeline.total.toFixed(2)} 秒</span>
          <div class="tl-tools" id="tlTools">${button('Pair','口播配录屏')}${tools} ${TimelineUI.zoomTools(timeline)}</div>
        </header>
        ${[...current.warnings,...current.issues||[]].map(t=>`<div class="tl-note">${esc(t)}</div>`).join('')}
        ${TimelineUI.stage(timeline,rows)}
        ${current.draft?`<small>剪映草稿　${esc(current.draft)}</small>`:''}
      </section>
    </div>`;
  }

  function panel(root, key) {
    const name = tabs.some(([id])=>id===key) ? key : 'rough';
    root.dataset.panelName=name;
    for(const b of $$('[data-panel]',root)) b.setAttribute('aria-pressed',String(b.dataset.panel===name));
    for(const section of $$('[data-pane]',root)) section.hidden=section.dataset.pane!==name;
  }

  function guidance(root, current) {
    const files=$$('#cutAssets input:checked',root).map(el=>current.files[el.value]);
    const selected=$$('.cut-row input:checked',root).map(el=>el.value);
    const pending=files.filter(f=>!f).length;
    const available=files.flatMap(f=>f?.shots||[]).filter(s=>s.tag!=='skip');
    const doc=current.plan;
    const scoped=selected.length>0;
    const protectedPlan=doc.motions?.length||doc.sounds?.length||doc.clips.some(c=>c.locks?.length);
    const locked=doc.clips.some(c=>selected.includes(c.id)&&c.locks?.some(k=>k==='video'||k==='audio'));
    const noFiles=!$('#cutAssets input',root);
    const guide=noFiles?'导入视频、图片或录屏，也可以拖到这里。':
      !files.length?'勾选要参与粗剪的素材。':
      pending?`还有 ${pending} 个待分析。本机按画面变化分段，原文件保留。`:
      !available.length?'请勾选视频或图片，并保留至少一个候选片段。':
      '勾选素材参与粗剪。也可直接拖到画面轨。';
    $('#cutGuide',root).textContent=guide;
    const scan=$('#cutScan',root);
    scan.disabled=!pending;
    scan.hidden=!pending;
    const block=locked?'选中画面或原声已锁定，请先解锁。':
      !scoped&&protectedPlan?'已有声音、动效或锁定项。请在画面轨框选要替换的片段。':
      selected.length>available.length?'可用片段不足，请多选素材或缩小替换范围。':'';
    $('#cutDeselect',root).hidden=!scoped;
    $('#cutScope',root).textContent=scoped?`局部替换 · 已选 ${selected.length} 个片段`:
      pending?'请先分析勾选的素材':!available.length?'等待可用画面':protectedPlan?'选择要替换的画面':
      `${doc.clips.length?'重剪全片':'生成初剪'} · ${available.length} 个候选片段`;
    const fixed=scoped&&(doc.sounds?.length||doc.motions?.length);
    $('#cutDurationLabel',root).textContent=scoped?'替换目标时长（秒）':'目标时长（秒）';
    const duration=$('#cutTarget',root);
    if(!!fixed!==duration.disabled){
      if(fixed){duration.dataset.last=duration.value;duration.value=''}
      else duration.value=duration.dataset.last||'';
      duration.disabled=!!fixed;
    }
    $('#cutTarget',root).placeholder=fixed?'保持原长':'不限';
    $('#cutScopeHint',root).textContent=block||(noFiles?'先在左侧导入素材，再选择一种粗剪方式。':fixed?'为保持声画对齐，替换片段沿用原时长。':
      '时长仅供选片参考。两种方式都先看提案，采纳后才更新。');
    for(const b of $$('.cut-option',root)) b.disabled=!!(pending||!available.length||block);
    $('#cutStory',root).disabled ||= available.length>400;
    $('#cutStory',root).title=available.length>400?'一次最多规划 400 个片段，请减少勾选的素材':'查看 AI 选片提案';
    $('#cutLocal',root).title='按拍摄时间排序，缺少拍摄时间时按文件名。目标时长留空或填 0 会保留所有未标记跳过的候选。';
    $('#cutPair',root).title='选择一条录屏和一条带声音的讲解，将画面对齐到讲解的时间点';
    const sources=Object.values(current.files);
    const voice=sources.filter(f=>f.audio);
    $('#cutPair',root).disabled=!sources.some(f=>f.kind==='video'&&(voice.length>1||voice.length===1&&voice[0].name!==f.name));
  }

  function monitor(root,current,focus,url,base,sourceMode){
    const output=$('#cutMonitor',root);
    const show=(final,name=focus,at=0)=>{
      const f=current.files[name];
      const ready=final&&current.ready;
      const tag=({image:'img',audio:'audio'})[f?.kind]||'video';
      $('#cutRawMode',root).setAttribute('aria-pressed',String(!ready));
      $('#cutFinalMode',root).setAttribute('aria-pressed',String(ready));
      $('#cutPlaying',root).textContent=ready?'成片预览':name||'预览';
      $('#cutPreviewHint',root).textContent=ready?'成片':current.timeline.duration?'原片 · 生成预览可查看合成效果':'时间线为空';
      if(ready){
        output.innerHTML=`<video controls playsinline id="cutPlayer" src="${base}preview.mp4?v=${current.revision}"></video><span id="cutSub"></span>`;
        const v=$('#cutPlayer',root);
        v.ontimeupdate=()=>{
          if(!v.isConnected)return;
          TimelineUI.setTime(root,v.currentTime,current.timeline.duration);
          $('#cutSub',root).textContent=current.captions.find(c=>c.start<=v.currentTime&&c.end>v.currentTime)?.text||'';
        };
      }else if(f){
        if(output.dataset.source!==name||!$('#cutRaw',root))
          output.innerHTML=`<${tag} id="cutRaw" controls playsinline src="${esc(url(name))}"></${tag}>`;
        output.dataset.source=name;
        if(tag!=='img'){
          const v=$('#cutRaw',root);
          v.dataset.name=name;
          v.pause();
          v.currentTime=at;
        }
      }else output.innerHTML='<div class="tl-preview-empty">点选素材查看原片</div>';
    };
    const seek=seconds=>{
      TimelineUI.setTime(root,seconds,current.timeline.duration);
      const player=$('#cutPlayer',root);
      if(player)player.currentTime=seconds;
      else {
        const rows=current.timeline.clips;
        const c=rows.find(c=>c.start<=seconds&&seconds<c.end)||rows.at(-1);
        if(c)show(false,c.source,Math.min(c.out,c.in+(seconds-c.start)*c.speed));
      }
    };
    $('#cutRawMode',root).onclick=()=>show(false);
    $('#cutFinalMode',root).onclick=()=>show(true);
    show(!sourceMode);
    TimelineUI.bindRuler(root,current.timeline.duration,seek);
    return {show,seek};
  }

  function drag(root, insert, move){
    const lane=$('.cut-lane .tl-lane',root);
    const mime='application/x-od-source';
    for(const el of $$('[data-asset],[data-shot],[data-video]',root)){
      el.draggable=true;
      el.ondragstart=e=>{
        const video=el.hasAttribute('data-video');
        e.dataTransfer.effectAllowed=video?'move':'copy';
        const data=video?{video:+el.dataset.video}:el.hasAttribute('data-asset')?{asset:+el.dataset.asset}:{shot:+el.dataset.shot};
        e.dataTransfer.setData(mime,JSON.stringify(data));
      };
      el.ondragend=()=>lane.classList.remove('drag-hi');
    }
    lane.ondragover=e=>{
      if(e.dataTransfer.types.includes(mime)){
        e.preventDefault();
        lane.classList.add('drag-hi');
      }
    };
    lane.ondragleave=e=>{if(!lane.contains(e.relatedTarget))lane.classList.remove('drag-hi')};
    lane.ondrop=e=>{
      e.preventDefault();
      lane.classList.remove('drag-hi');
      let data;
      try{data=JSON.parse(e.dataTransfer.getData(mime))}catch{return}
      const bars=$$('[data-video]',lane);
      const next=bars.findIndex(el=>{const box=el.getBoundingClientRect();return e.clientX<box.x+box.width/2});
      const pos=next<0?bars.length:next;
      if(Number.isInteger(data?.video))move(data.video,pos>data.video?pos-1:pos);
      else if(Number.isInteger(data?.asset)||Number.isInteger(data?.shot))insert(data,pos);
    };
  }
  return {workspace,panel,guidance,monitor,drag};
})();
