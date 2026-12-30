// The clip inspector works with one authored range, including when a legacy script is first opened.
const ClipMedia = (() => {
  const tools = {
    local: ['素材池', ''],
    search_image: ['搜图片', 'Pexafy'],
    search_video: ['搜视频', 'Pexels / Pixabay'],
    ai_image: ['AI 生图', '描述主体、构图和画面风格'],
    ai_video: ['AI 生视频', '描述主体、运动和运镜'],
    ai_motion: ['AI 生动效', '按整段口播生成动效视频，可补充创意要求'],
  };
  const glyphs = {
    local:'<path d="M3 8V5h7l2 3h9v11H3z"/><path d="M3 11h18"/>',
    search_image:'<rect x="3" y="4" width="15" height="14" rx="2"/><path d="m4 15 5-5 3 3M7 8h.1"/><circle cx="16" cy="15" r="4"/><path d="m19 18 3 3"/>',
    search_video:'<rect x="2" y="4" width="16" height="14" rx="3"/><path d="m8 8 4 3-4 3z"/><circle cx="17" cy="16" r="4"/><path d="m20 19 2 2"/>',
    ai_image:'<path d="M11 4H5Q3 4 3 6v12q0 2 2 2h13q2 0 2-2v-6M3 17l6-6 5 5 3-3 3 3"/><path d="m17 2 1.5 4L22 7l-3.5 1.5L17 12l-1.5-3.5L12 7l3.5-1z"/>',
    ai_video:'<rect x="2" y="7" width="13" height="12" rx="3"/><path d="m15 12 6-3v9l-6-3M15 2v4m-2-2h4M7 11l3 2-3 2z"/>',
    ai_motion:'<path d="m12 2 2.5 7.5L22 12l-7.5 2.5L12 22l-2.5-7.5L2 12l7.5-2.5zM4 3v4M2 5h4m13 12v4m-2-2h4"/>',
  };
  const cache = new Map();
  function remember(key, job) {
    cache.delete(key);
    cache.set(key,job);
    if(cache.size>48) cache.delete(cache.keys().next().value);
  }
  const select = (id, title, items, value) => `<label>${title}<select id="${id}">${items.map(([key, label]) =>
    `<option value="${esc(key)}" ${key===value?'selected':''}>${esc(label)}</option>`).join('')}</select></label>`;
  const picture = /\.(jpe?g|png|webp)$/i;
  const film = /\.(mov|mp4|mkv|webm|m4v)$/i;
  const string = (key, title, text = '') => `<label>${title}<input id="${key}" value="${esc(text)}"></label>`;

  function clear() {
    const form = $('#tlInsp .clip-editor');
    if (!form) return;
    form.parentElement.innerHTML = '<div class="tl-insp-empty">点选时间线上的片段，查看或调整内容。</div>';
    $$('.tr-clip.editing').forEach(el => el.classList.remove('editing'));
  }

  function open({D, path, lane, title, current, initial, options, save, remove}) {
    const studio = $('#projectDetail .script-studio'), host = $('#tlInsp', studio);
    const material = lane === 'materials', speaker = lane === 'aroll_shots';
    const cid = current?.id || ({materials:'M', screen_shots:'R', aroll_shots:'A'}[lane] + Date.now().toString(36));
    const files = $$('#drop .file',studio).map(card=>card.dataset.df);
    const pool = files.filter(f => film.test(f) || (material && picture.test(f)));
    const blank = material ? '自动匹配视频（填写搜索词）' : speaker ?
      (D.project.mode==='tts' ? '请选择出镜视频' : '沿用主录像') : '使用项目录屏位';
    const order = options.map(([key])=>key);
    const actions = speaker ? select('trMode','出镜方式', [
      ['pip','出镜小窗'],['base','替换底图'], ...(D.project.mode==='tts'?[]:[['hidden','隐藏画面，保留声音']])
    ], initial.mode || 'pip') + select('trCorner','小窗位置',
      [['','跟随包装'],['tr','右上'],['tl','左上'],...(!['9x16','3x4'].includes(D.project.aspect)||initial.corner==='br'?[['br','右下']]:[]),['bl','左下'],['bc','下方居中']],initial.corner||'') : '';
    state.selBlocks = [];
    state.selBlock = null;
    state.selScroll = 0;
    $$('.tl-inner .msel,.tl-inner .sel').forEach(el=>el.classList.remove('msel','sel'));
    TimelineUI.scriptPanel(studio,'clip');
    host.innerHTML = `<form class="clip-editor" data-selection="${esc(current?.id)}" data-lane="${esc(lane)}" data-start="${esc(initial.from)}" data-end="${esc(initial.to)}" autocomplete="off">
      <div class="clip-top"><b>${current?'编辑':'新增'}${esc(title)}</b><span id="clipCaption"></span>
        <button type="button" class="btn sm ghost" id="trClose">收起</button></div>
      <div class="clip-grid clip-range">
        ${select('trStart','起始句',options,initial.from)}${select('trEnd','结束句',options,initial.to)}
        ${select('trFit','适配',[['contain','完整显示'],['cover','铺满裁切']],initial.fit)}
      </div>
      ${material?`<div class="clip-tools" role="group" aria-label="素材来源">${Object.entries(tools).map(([key,[name]])=>
        `<button type="button" data-media-tool="${key}" title="${name}" aria-label="${name}"><svg aria-hidden="true" viewBox="0 0 24 24">${glyphs[key]}</svg><span>${name.startsWith('AI ')?'<i>AI </i>'+name.slice(3):name}</span></button>`).join('')}</div>`:''}
      ${speaker?`<div class="clip-grid">${actions}</div>`:''}
      <div id="clipLocal">
        ${select('trSource',material?'素材池文件':speaker?'出镜视频':'录屏文件',[['',blank],...pool.map(f=>[f,f])],initial.source)}
        ${speaker?'':material?string('trQuery','视频搜索词（生成预览时匹配）',initial.query):string('trNeed','录屏位和说明',initial.need)}
        <small id="clipHint"></small>
      </div>
      ${material?`<div id="clipOnline" hidden>
        <textarea id="clipPrompt" maxlength="4000" rows="2" aria-label="搜索词或生成要求"></textarea>
        <div class="clip-run">
          <div class="clip-run-info">
            <label hidden><input type="number" id="clipDuration" min="2" max="15" step="1" value="5">时长（秒）</label>
            <small id="clipProvider"></small>
          </div>
          <div class="clip-run-actions">
            <button class="btn sm" type="button" id="clipSuggest" title="将选中口播和当前输入交给文本模型，生成可编辑的搜索词或描述">AI 提示词</button>
            <button class="btn sm" type="button" id="clipRun"></button>
          </div>
        </div>
        <div id="clipResults" aria-live="polite"></div>
      </div>`:''}
      ${speaker?'':select('trLens','镜头',[['hold','保持'],['push_in','推近'],['pull_out','拉远'],['pan_left','向左'],['pan_right','向右'],['pan_up','向上'],['pan_down','向下'],['reveal','淡入'],['rack_focus','焦点显现']],initial.camera?.motion||'hold')}
      ${speaker?'':`<details id="trLensDetails"><summary>镜头焦点与时间</summary>
        <div class="od-lens">
        <label>横向焦点 %<input id="lensX" type="number" min="0" max="100" step="any" value="${100*(initial.camera?.focus?.[0]??.5)}"></label>
        <label>纵向焦点 %<input id="lensY" type="number" min="0" max="100" step="any" value="${100*(initial.camera?.focus?.[1]??.5)}"></label>
        <label>倍率<input id="lensScale" type="number" min="1" max="2.2" step="any" value="${esc(initial.camera?.scale??1.13)}"></label>
        <label>运动秒数<input id="lensTime" type="number" min=".15" max="600" step="any" value="${esc(initial.camera?.duration??3.4)}"></label>
        <label>停留秒数<input id="lensHold" type="number" min="0" max="600" step="any" value="${esc(initial.camera?.hold_after??0)}"></label>
        <label>触发词<input id="lensTrigger" maxlength="200" placeholder="默认片头" value="${esc(initial.camera?.trigger_word||'')}"></label>
        </div></details>`}
      <label>视频起点（秒）<input type="number" step=".01" min="0" max="86400" id="trOffset" value="${esc(initial.offset||0)}"></label>
      ${D.tracks.active?'':'<small>首次保存会备份导演稿并启用独立轨道。</small>'}
      <div id="trError" role="alert"></div>
      <div class="clip-actions">${current?'<button type="button" class="btn sm" id="trDelete">删除片段</button>':''}
        <button class="btn sm primary" type="submit" id="trSave">保存片段</button></div>
    </form>`;
    const form = $('.clip-editor',host);
    const by = id => $('#'+id,form), val = id => by(id)?.value || '';
    const bounds = () => ({id:cid, from:val('trStart'), to:val('trEnd')});
    const text = () => D.tracks.lines.slice(order.indexOf(val('trStart')), order.indexOf(val('trEnd'))+1)
      .map(line=>line.text).join(' ');
    const key = () => JSON.stringify([path,D.tracks.revision,cid,val('trStart'),val('trEnd'),tool]);
    const show = (id, flag) => {
      const field=by(id);
      if (!field) return;
      field.parentElement.hidden=!flag;
      field.disabled=!flag;
    };
    const error = msg => { by('trError').textContent=msg; };
    const resetOffset = () => { by('trOffset').value='0'; };
    if(!speaker){
      const lensFields=()=>{by('trLensDetails').hidden=val('trLens')==='hold'};
      by('trLens').addEventListener('change',lensFields);
      lensFields();
    }
    const movement=()=>speaker||val('trLens')==='hold'?{}:{camera:{...(initial.camera||{}),
      focus:[Number(val('lensX'))/100,Number(val('lensY'))/100],motion:val('trLens'),
      scale:Number(val('lensScale')),duration:Number(val('lensTime')),hold_after:Number(val('lensHold')),
      trigger_word:val('lensTrigger').trim()}};
    const fromPool = () => {
      const source = val('trSource'), fit=val('trFit'), mode=val('trMode');
      const base = {...movement(),fit,...(source?{source,offset:picture.test(source)?0:Number(val('trOffset'))}:{})};
      if (speaker) {
        if (mode==='hidden') return {mode};
        if (!source && (D.project.mode==='tts'||mode==='base' && initial.mode!=='base')) throw Error('请选择出镜视频，主录像默认已全屏显示');
        return {...base,mode,...(mode==='pip'&&val('trCorner')?{corner:val('trCorner')}:{})};
      }
      if (!material) return source ? base : {...base,need:val('trNeed').trim()};
      if (source) return {...base,type:picture.test(source)?'image':'video'};
      const query=val('trQuery').trim();
      if (!query && !initial.legacy) throw Error('请选择素材池文件，或切换到搜索和生成');
      const previous = query===(initial.query||'') && !initial.source;
      return {...base,query,type:'video',...(previous?{alt:initial.alt||[],zh:initial.zh||'',
        ...(initial.legacy?{legacy:initial.legacy}:{})}:{})};
    };

    let tool='local', selected=null, saving=false, poolOffset=val('trOffset');
    function refresh() {
      const local=tool==='local', hidden=speaker && val('trMode')==='hidden';
      const source=val('trSource');
      by('clipLocal').hidden=!local||hidden;
      show('trFit',!hidden && (!speaker||!!source));
      show('trCorner',val('trMode')==='pip');
      show('trQuery', !source);
      show('trNeed', !source);
      show('trOffset', local ? !hidden && film.test(source) : selected?.type==='video' && tool!=='ai_motion');
      by('clipHint').textContent = speaker ? '仅改变这段画面，声音继续沿用原轨。' : '';
      const spoken=text();
      by('clipCaption').textContent=spoken;
      by('clipCaption').title=spoken;
      by('trSave').disabled=saving||(!local&&!selected);
      if (material) {
        by('clipOnline').hidden=local;
        show('clipDuration',tool==='ai_video');
        $$('[data-media-tool]',form).forEach(b=>b.setAttribute('aria-pressed', String(b.dataset.mediaTool===tool)));
      }
    }
    function results(items, picked) {
      selected=picked||null;
      const box=by('clipResults');
      box.innerHTML=`<div class="clip-options">${items.map((item,index)=>{
        const info=[item.site,item.dur && item.dur+' 秒',item.author].filter(Boolean).join(' · ');
        return `<button type="button" title="${esc(info)}" data-media-index="${index}" aria-pressed="${item===selected}">
          ${item.thumb?`<img src="${esc(item.thumb)}" alt="" loading="lazy" referrerpolicy="no-referrer">`:''}<span>${esc(info)}</span></button>`;
      }).join('')}</div><div class="clip-choice"></div>`;
      const choose = item => {
        selected=item;
        resetOffset();
        $$('[data-media-index]',box).forEach(b=>b.setAttribute('aria-pressed',String(items[Number(b.dataset.mediaIndex)]===item)));
        $('.clip-choice',box).innerHTML= !item.preview ? '' : item.type==='image' ?
          `<img src="${esc(item.preview)}" alt="候选图片" referrerpolicy="no-referrer">` :
          `<video src="${esc(item.preview)}" muted playsinline controls preload="metadata"></video>`;
        refresh();
      };
      $$('[data-media-index]',box).forEach(b=>b.onclick=()=>choose(items[Number(b.dataset.mediaIndex)]));
      if(selected) choose(selected);
      refresh();
    }
    const ai = () => tool.startsWith('ai_');
    function display() {
      selected=null;
      refresh();
      error('');
      if (!material) return;
      by('clipResults').replaceChildren();
      if(tool==='local') return;
      const job=cache.get(key());
      showInput(job);
      if (job?.items) results(job.items,ai()?job.items[0]:null);
    }
    function showInput(job) {
      const input=by('clipPrompt');
      input.rows=2;
      input.maxLength=ai()?4000:200;
      input.placeholder=ai()?tools[tool][1]:'输入搜索词，建议使用英文';
      input.value=job?.input??(ai()?(tool==='ai_motion'?'根据这段口播制作讲解动效':initial.zh||text()):initial.query||'').slice(0,input.maxLength);
      by('clipProvider').textContent=ai()?(tool==='ai_motion'?'按所选范围生成动效视频':'按项目画幅生成'):tools[tool][1];
      input.readOnly=!!job?.busy;
      by('clipDuration').readOnly=!!job?.busy;
      by('clipSuggest').disabled=!!job?.busy;
      by('clipSuggest').textContent=job?.busy==='prompt'?'编写中…':'AI 提示词';
      by('clipRun').disabled=!!job?.busy;
      by('clipRun').textContent=job?.busy===true?(ai()?'生成中…':'搜索中…'):ai()?'生成预览':'搜索';
      error(job?.error||'');
    }
    function validLength() {
      const duration=Number(val('clipDuration'));
      return tool!=='ai_video'||(Number.isInteger(duration)&&duration>=2&&duration<=15);
    }
    async function suggest() {
      const request=key(), previous=cache.get(request), input=val('clipPrompt');
      if (tool==='local'||previous?.busy) return;
      if (!validLength()) return error('视频时长应为 2 到 15 秒');
      const payload={...bounds(),act:'prompt',mode:tool,revision:D.tracks.revision,input,
        ...(tool==='ai_video'?{duration:Number(val('clipDuration'))}:{})};
      const job={...previous,input,busy:'prompt',error:''};
      remember(request,job);
      showInput(job);
      try {
        const data=await api(path+'/clip-media',payload);
        remember(request,{...previous,input:data.prompt,error:''});
      } catch(err) {remember(request,{...previous,input,error:err.message});}
      $('#tlInsp .clip-editor')?.dispatchEvent(new CustomEvent('clip-prompt-ready',{detail:request}));
    }
    async function run() {
      const input=val('clipPrompt').trim(), request=key(), action=tool;
      if(!input) return error(ai()?'请填写生成要求':'请填写搜索词');
      if(cache.get(request)?.busy) return;
      const job={input,busy:true};
      const payload={...bounds(),act:action,revision:D.tracks.revision};
      if (ai()) {
        if(!validLength())return error('视频时长应为 2 到 15 秒');
        if(!await odConfirm('确认'+tools[action][0]+'？',
              action==='ai_motion'?'将发送所选范围的口播和生成要求。动效视频将保存到素材池。':'将使用设置中的生成服务，生成结果将保存到素材池。',
              '开始生成',{note:'可能消耗模型额度或产生费用。保存片段后才会替换素材。'})) return;
        if(!form.isConnected||key()!==request) return;
      }
      const params=ai()?{prompt:input,confirmed:true,...(action==='ai_video'?{duration:Number(val('clipDuration'))}:{})}:{query:input};
      remember(request,job);
      display();
      try {
        const data=await api(path+'/clip-media',{...payload,...params});
        if(studio.isConnected && data.items[0]?.file){
          studio.dispatchEvent(new CustomEvent('project-asset',{detail:data.items[0]}));
        }
        remember(request,{input,items:data.items,error:data.items.length?'':'没有合适的结果，请换个关键词'});
      } catch(err) {remember(request,{input,error:err.message});}
      const event=new CustomEvent('clip-media-ready',{detail:request,cancelable:true});
      $('#tlInsp .clip-editor')?.dispatchEvent(event);
      if(!event.defaultPrevented && action.startsWith('ai_')) toast(cache.get(request)?.error||'生成结束，回到原片段查看候选');
    }
    if(material){
      form.addEventListener('clip-media-ready',event=>{
        if(event.detail!==key()) return;
        event.preventDefault();
        display();
      });
      $$('[data-media-tool]',form).forEach(b=>b.onclick=()=>{
        if(b.dataset.mediaTool===tool) return;
        if(tool!=='local') remember(key(),{...cache.get(key()),input:val('clipPrompt')});
        else poolOffset=val('trOffset');
        tool=b.dataset.mediaTool;
        by('trOffset').value=tool==='local'?poolOffset:'0';
        display();
      });
      form.addEventListener('clip-prompt-ready',event=>{
        if(event.detail===key()) showInput(cache.get(key()));
      });
      by('clipSuggest').onclick=suggest;
      by('clipRun').onclick=run;
      by('clipPrompt').onkeydown=e=>{
        if(e.key==='Enter'&&!ai()&&!e.isComposing){e.preventDefault();run();}
      };
      api('/api/media/config').then(cfg=>{
        if(form.isConnected && !by('clipDuration').dataset.edited) by('clipDuration').value=cfg.ai_video?.duration||5;
      }).catch(()=>{});
      by('clipDuration').oninput=()=>{by('clipDuration').dataset.edited='1';};
    }
    by('trSource').onchange=()=>{resetOffset();refresh();};
    if(speaker) by('trMode').onchange=refresh;
    by('trStart').onchange=()=>{
      if(by('trEnd').selectedIndex<by('trStart').selectedIndex)by('trEnd').value=val('trStart');
      display();
    };
    by('trEnd').onchange=()=>{
      if(by('trEnd').selectedIndex<by('trStart').selectedIndex)by('trStart').value=val('trEnd');
      display();
    };
    by('trClose').onclick=clear;
    if(current)by('trDelete').onclick=remove;
    form.onsubmit=async e=>{
      e.preventDefault();
      if(saving||(!selected&&tool!=='local'))return;
      try {
        saving=true; refresh(); error('');
        const action=selected ? {...bounds(),...movement(),act:'apply',token:selected.token,fit:val('trFit'),offset:tool==='ai_motion'?0:Number(val('trOffset'))} :
          {act:'save',track:lane,clip:{...bounds(),...fromPool()}};
        await save(action);
      } catch(err) {error(err.message);}
      finally {saving=false;refresh();}
    };
    display();
    host.scrollTop=0;
    host.closest('.cut-side').scrollIntoView({block:'nearest'});
  }
  return {open,clear};
})();
