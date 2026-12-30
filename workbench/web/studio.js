/* Production stays attached to the global dock across tab changes. */
const Studio = (() => {
  const post = (act, values={}) => api('/api/agent/studio',{...values,act});
  const wants = text => !/能否|能不能|怎么|如何|为什么|建议|先别|暂时不|不要.{0,4}(制作|剪|生成)|只.{0,2}(文案|导演稿)|[？?]$/.test(text)
    && /(?:做|制作|生成|创建|新建).{0,80}(?:视频|片子|成片|短片|宣传片|纪录片|项目|一条片)|剪(?:成|一条|一个|一下).{0,60}(?:风格|视频|短片|片子|卡点)|(?:生成|合成|制作|重跑)(?:一下|当前|这个|项目的|全片|成片|视频)*预览/.test(text);
  const options = rows => rows.map(([id,name])=>`<option value="${esc(id)}">${esc(name)}</option>`).join('');
  const button=(key,name)=>`<button type="button" class="btn sm" data-op="${key}">${name}</button>`;
  const modes=[['tts','配音与素材'],['talking','口播原片'],['screencast','讲解录屏'],['footage','素材剪辑']];
  const tasks=new Map();
  let timer,serial=0;

  async function prepare(text,scope,id) {
    const home=scope==='home' && state.tab==='home';
    const container=document.getElementById(home?'hmConv':'odAgBody');
    if(!container) return;
    const prior=document.getElementById('odStudio');
    if(prior?.querySelector('form').inert || (prior && container.contains(prior) && !text.trim())){
      prior.scrollIntoView({block:'nearest'});
      return;
    }
    prior?.querySelector('[data-op=close]').click();
    const composer=document.getElementById(home?'hmInp':'odAgInput');
    if(composer && composer.value.trim()===text.trim()){
      composer.value='';
      composer.dispatchEvent(new Event('input',{bubbles:true}));
    }
    if(home && !container.querySelector('#hmAgConvScroll')){
      container.insertAdjacentHTML('beforeend','<div class="hm-ag-conv" id="hmAgConvScroll"></div>');
    }
    const host=home?container.querySelector('#hmAgConvScroll'):container;
    const pid=['project','footage'].includes(scope) ? id : '';
    const existing=pid && /生成.*预览|合成.*预览|重跑/.test(text);
    const card=document.createElement('section');
    card.id='odStudio';
    card.dataset.scopeKey=`${scope}:${id||''}`;
    card.innerHTML=`<div class="${home?'hm':'od'}-ag-msg user" hidden></div>
    <form aria-label="视频制作方案">
      <header><strong>制作方案</strong>${button('edit','修改要求')}${button('close','取消')}</header>
      <textarea name="text" aria-label="制作要求" required maxlength="2000" rows="2" placeholder="例如，用免费素材做一个 60 秒挖掘机英语启蒙视频。"></textarea>
      <div class="od-st-grid">
        <label>制作方式<select name="mode">${options([['','根据要求判断'],...(pid?[['current','重新生成当前项目预览']]:[]),...modes])}</select></label>
        <label>视频类型<select name="kind">${DirectorUI.types('auto')}</select></label>
        <label>剪辑节奏<select name="pace"><option value="">根据要求判断</option>${DirectorUI.paces('')}</select></label>
        <label>模型使用<select name="policy">${options([['subscription','已确认订阅的本机 CLI'],['local','仅本地 · 无模型写稿'],['metered','允许所列按量模型']])}</select></label>
        <label data-cli hidden>本次文字模型<select name="text_cli"><option value="">沿用各任务设置</option></select></label>
        <label data-tts hidden>配音<select name="voice"></select></label>
        <label data-source hidden>原片<select name="source"></select></label>
        <label data-upload hidden>添加到独立素材项目<input type="file" name="video" accept="video/*"></label>
      </div>
      ${scope==='draft' && id ? '<label><input type="checkbox" name="draft">使用当前已完成的导演稿</label>':''}
      <textarea hidden name="script" maxlength="16000" rows="4" placeholder="粘贴要朗读的原稿"></textarea>
      <div class="od-st-summary" aria-live="polite"></div>
      <label hidden><input type="checkbox" name="visual">允许把候选素材帧交给看图模型筛选</label>
      <label hidden><input type="checkbox" name="charge">授权本轮使用上列按量模型，可能产生费用</label>
      <label hidden><input type="checkbox" name="speech">授权本轮调用所选配音服务，可能产生费用</label>
      <div role="alert"></div>
      <footer>${button('plan','核对方案')}<button class="btn primary" disabled type="submit">确认制作到预览</button></footer>
    </form>`;
    host.append(card);
    const bubble=card.querySelector('.user');
    const reveal=()=>{
      const scroll=card.parentElement;
      if(!scroll) return;
      scroll.scrollTop=scroll.scrollHeight;
      if(home && card.getBoundingClientRect().bottom>window.innerHeight){
        card.scrollIntoView({block:'nearest'});
      }
    };
    function remove(){
      const scroll=card.parentElement;
      card.remove();
      if(home && scroll && !scroll.childElementCount) scroll.remove();
    }
    const form=card.querySelector('form'),field=k=>form.elements.namedItem(k);
    const display=(sel,show)=>{card.querySelector(sel).hidden=!show};
    const summary=card.querySelector('.od-st-summary'),err=card.querySelector('[role=alert]');
    const submit=form.querySelector('[type=submit]');
    const close=card.querySelector('[data-op=close]');
    field('text').value=text.trim();
    function editing(on){
      field('text').hidden=!on;
      display('[data-op=edit]',!on);
      display('[data-op=plan]',on);
      display('[type=submit]',!on);
      bubble.hidden=on;
      if(!on) bubble.textContent=field('text').value.trim();
    }
    editing(!text.trim());
    if(existing) field('mode').value='current';
    const offline=/仅本地|只用本地|离线|不联网/.test(text);
    function setTextModels(choices,selected) {
      field('text_cli').innerHTML=options([['','沿用各任务设置'],...choices.map(i=>[i.id,i.name])]);
      field('text_cli').value=choices.some(i=>i.id===selected)?selected:'';
    }
    function showTextModels(){
      display('[data-cli]',field('policy').value==='subscription' && field('text_cli').options.length>1);
    }
    let ready=null,revision=0,upload=null,busy=false,preferLocal=false;
    const body=()=>({text:field('text').value.trim(),mode:field('mode').value,kind:field('kind').value,
      pace:field('pace').value,policy:field('policy').value,text_cli:field('policy').value==='subscription'?field('text_cli').value:'',pid:pid||'',cid:field('draft')?.checked?id:''});
    function invalidate(){
      revision++;ready=null;submit.disabled=true;summary.textContent='修改后请核对方案';err.textContent='';
      for(const k of ['speech','charge','visual']) field(k).checked=false;
    }
    async function preview(){
      invalidate();
      const rev=revision;
      if (!body().text) {
        summary.textContent='请写下视频主题、时长和风格。';
        editing(true);
        field('text').focus();
        return;
      }
      summary.textContent='正在核对方案…';
      try {
        const p=await post('plan',body());
        if(rev!==revision || !card.isConnected) return;
        const tt=p.mode==='tts',local=p.policy==='local',record=['talking','screencast'].includes(p.mode);
        field('policy').value=p.policy;
        if(p.policy==='subscription') setTextModels(p.cli_options,p.text_cli);
        showTextModels();
        field('kind').disabled=p.current;
        field('pace').disabled=p.current;
        field('pace').options[0].textContent=p.current?'沿用当前项目':'根据要求判断';
        const service=tt && p.voice_default===p.tts && !!p.voice_stamp;
        field('voice').innerHTML=options([...(service?[['service',p.voice_label]]:[]),['local',p.voice_file?p.voice_label:'本机朗读']]);
        field('voice').value=service&&!preferLocal?'service':'local';
        display('[data-tts]',tt&&!local&&service);
        display('[data-source]',!p.current&&record&&!!p.choices.length);
        display('[data-upload]',!p.current&&!tt);
        const prior=field('source').value;
        field('source').innerHTML=options([['',p.mode==='footage'?'全部素材':'选择视频'],...p.choices.map(s=>[s,s])]);
        field('source').value=p.choices.includes(prior)?prior:p.default;
        field('script').hidden=!(local&&tt&&!p.current&&!p.cid);
        field('charge').parentNode.hidden=p.policy!=='metered';
        field('speech').parentNode.hidden=field('voice').value==='local';
        field('visual').parentNode.hidden=local||p.current||p.mode==='footage'||!p.models.asset_pick||
          (p.policy==='subscription'&&p.models.asset_pick?.kind!=='cli');
        const models=[...new Set(Object.values(p.models).filter(v=>p.policy!=='subscription'||v.kind==='cli').map(v=>[v.name,v.model].filter(Boolean).join(' · ')))];
        const caption=[p.current?'沿用当前项目':'新建项目',modes.find(([k])=>k===p.mode)[1],DirectorUI.profiles()[p.kind]?.name,
          p.aspect.replace('x',':'),p.duration?`目标 ${p.duration} 秒`:'',DirectorUI.paceLabels[p.pace]||(p.beats?'卡点':''),p.auto_music?'本地自动选曲':'',p.bilingual?'双语字幕':''].filter(Boolean);
        const source=field('voice').value==='service'?p.voice_label+'，合成失败后改用本机朗读':
          p.voice_file?p.voice_label:p.voice_reason?p.voice_reason+' · 本机朗读':'本机朗读';
        const localNote=tt?'按原稿分页，本地朗读':'保留原片，不自动生成外部素材';
        const note=p.current?'沿用原时间线与项目设置':local?localNote:p.kind==='portrait'?'档案照片须核对人物、年代和许可':'优先使用可用素材，缺项列入制作记录';
        summary.innerHTML=`<b>${esc(caption.join(' · '))}</b><div>${esc(p.steps.join(' → '))}</div><div>${esc(note)}</div>
          <div>${esc(local?'仅使用本机素材与工具':(models.join('、')||'未配置可用连接')+' · 可能发送文稿、素材描述与检索词')}${tt?' · '+esc(source):''}</div>`;
        if(!p.current&&!p.cid&&p.policy==='subscription'&&tt&&p.models.voice?.kind!=='cli'){
          err.textContent='口播稿当前没有使用订阅 CLI。可选本次文字模型，原有设置会保留。';
        }
        editing(false);
        ready=p;submit.disabled=false;
        reveal();
      }catch(e){
        if(rev!==revision) return;
        summary.textContent='';
        err.textContent=e.message;
        editing(true);
        reveal();
      }
    }
    form.addEventListener('input',e=>{
      if(e.target.name==='text') invalidate();
      if(e.target.name==='video') upload=null;
    });
    form.addEventListener('change',e=>{
      if(e.target.name==='policy') showTextModels();
      if(e.target.name==='voice') preferLocal=field('voice').value==='local';
      if(['mode','kind','pace','policy','voice','draft','text_cli'].includes(e.target.name)){
        if(field('text').hidden) preview();
        else invalidate();
      }
    });
    close.onclick=()=>{
      if(busy) return;
      remove();
      composer?.focus({preventScroll:true});
    };
    card.querySelector('[data-op=edit]').onclick=()=>{
      invalidate();
      editing(true);
      field('text').focus();
    };
    card.querySelector('[data-op=plan]').onclick=preview;
    form.onsubmit=async e=>{
      e.preventDefault();
      if(!ready||busy)return;
      const p=ready;
      const file=!p.current && p.mode!=='tts' && field('video').files[0];
      const req={...body(),model_stamp:p.model_stamp,confirmed:true,script:field('script').hidden?'':field('script').value,
        voice:field('voice').value==='local'?'local':p.tts,voice_stamp:p.voice_stamp,voice_confirm:field('speech').checked,
        source:!p.current&&['talking','screencast'].includes(p.mode)?field('source').value:'',
        visual:field('visual').checked,allow_cost:field('charge').checked};
      if((req.policy==='metered'&&!req.allow_cost)||(req.voice!=='local'&&!req.voice_confirm)){
        err.textContent='请先确认本轮付费范围';return;
      }
      busy=true;form.inert=true;err.textContent='';
      try{
        if(file){
          summary.textContent='正在保存原片…';
          if(!upload) upload=await api('/api/projects',{title:'原片 · '+file.name.slice(0,36),mode:'footage',aspect:p.aspect});
          if(!upload.saved){
            const resp=await fetch('/api/projects/'+encodeURIComponent(upload.id)+'/upload?new=1&name='+encodeURIComponent(file.name),{method:'POST',body:file});
            const result=await resp.json();
            if(!resp.ok||result.error) throw Error(result.error||'原片上传失败');
            upload.saved=result.name||file.name;
          }
          req.pid=upload.id;req.source=upload.saved;
        }
        const row=await post('start',req);
        remove();tasks.set(row.id,row);paint();resume();
      } catch(e){err.textContent=e.message}
      finally{form.inert=false;busy=false}
    };
    form.inert=true;
    try {
      const saved=await post('preferences');
      if(!card.isConnected) return;
      field('policy').value=saved.policy;
      setTextModels(saved.cli_options,saved.text_cli);
      preferLocal=saved.voice==='local';
    } catch (error) {
      if(!card.isConnected) return;
      field('policy').value='subscription';
      toast('上次的模型选择读取失败，请核对本次设置',true);
    } finally {
      form.inert=false;
    }
    if(offline) field('policy').value='local';
    showTextModels();
    reveal();
    await preview();
  }

  // Closing a notification never stops a job or changes project data.
  const dismissedKey='od-completed-notices';
  function dismissed(){
    try{
      const ids=JSON.parse(localStorage.getItem(dismissedKey)||'[]');
      return Array.isArray(ids)?ids:[];
    }catch{return []}
  }
  function dismiss(id){
    if(tasks.get(id)?.status!=='done')return;
    localStorage.setItem(dismissedKey,JSON.stringify([...dismissed(),id].slice(-100)));
    tasks.delete(id);
    paint();
  }
  function expire(card,root,id){
    if(card.expiry)return;
    let remaining=8000;
    card.expiry=setInterval(()=>{
      if(!card.isConnected||tasks.get(id)?.status!=='done'){
        clearInterval(card.expiry);
        card.expiry=null;
        return;
      }
      if(document.hidden||root.matches(':hover')||root.querySelector(':focus-visible')||
         (!root.classList.contains('folded')&&card.querySelector('details[open]')))return;
      remaining-=250;
      if(remaining<=0)dismiss(id);
    },250);
  }
  function mount(){
    const existing=document.getElementById('odProduction');
    if(existing)return existing;
    const corner=document.createElement('div');
    corner.id='odTaskCorner';
    corner.innerHTML=`<aside id="odProduction" hidden aria-label="视频制作任务">
      <button type="button" data-op="fold" aria-controls="odTaskList">
        <b></b><progress aria-label="任务进度"></progress><span></span>
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="M3 6l5 5 5-5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
      </button><div id="odTaskList"></div></aside>`;
    document.body.append(corner);
    const other=document.getElementById('jobDock');
    if(other)corner.append(other);
    const root=corner.querySelector('aside');
    const button=root.querySelector('[data-op=fold]');
    function fold(on){
      root.classList.toggle('folded',on);
      button.setAttribute('aria-expanded',String(!on));
      button.title=on?'展开制作任务':'折叠制作任务';
      button.setAttribute('aria-label',button.title);
    }
    fold(localStorage.getItem('od-task-folded')==='1');
    button.onclick=()=>{
      const next=!root.classList.contains('folded');
      fold(next);
      localStorage.setItem('od-task-folded',next?'1':'0');
    };
    return root;
  }
  function paint(){
    const root=mount(),list=root.querySelector('#odTaskList');
    root.hidden=!tasks.size;
    for(const el of [...list.children]) if(!tasks.has(el.dataset.id)){
      clearInterval(el.expiry);
      el.remove();
    }
    if(!tasks.size)return;
    const rows=[...tasks.values()].sort((a,b)=>Number(b.status==='running')-Number(a.status==='running')||b.updated.localeCompare(a.updated));
    const active=rows.filter(r=>r.status==='running');
    const current=active.length?active:[rows[0]];
    const steps=current.flatMap(r=>r.steps);
    const completed=steps.filter(s=>s.status==='done').length;
    const bar=root.querySelector('[data-op=fold]');
    const progress=bar.querySelector('progress');
    progress.max=steps.length||1;
    progress.value=completed;
    bar.querySelector('b').textContent=(active.length||tasks.size)+' 个任务';
    bar.classList.toggle('single-done',tasks.size===1 && rows[0].status==='done');
    bar.querySelector('span').textContent=active.length?Math.floor(100*completed/progress.max)+'%':
      rows[0].stale?'待更新':rows[0].status==='done'?'已完成 \u{1F389}':rows[0].end_requested?'已终止':'待处理';
    for(const [index,row] of rows.entries()){
      const key=JSON.stringify(row);
      let card=[...list.children].find(c=>c.dataset.id===row.id);
      if(!card){card=document.createElement('article');card.dataset.id=row.id}
      if(list.children[index]!==card)list.insertBefore(card,list.children[index]||null);
      if(card.snapshot===key)continue;
      const expanded=card.querySelector('details')?.open;
      const done=row.status==='done',running=row.status==='running',failed=row.steps.find(s=>s.status==='err');
      const state=row.stale?'项目已更新，请重新预览':done?'已完成 \u{1F389}':row.pausing?'本步完成后暂停':row.end_requested?'已终止':
        running?(row.step||'准备中'):failed?'需要处理':'已暂停';
      const n=row.steps.filter(s=>s.status==='done').length;
      card.snapshot=key;
      card.innerHTML=`<div class="od-st-title"><b>${esc(row.title)}</b><span>${done?'':n+'/'+row.steps.length+' · '}${esc(state)}</span>${done?`<button type="button" data-op="dismiss" title="关闭完成提示" aria-label="关闭完成提示"><svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true"><path d="m4 4 8 8m0-8-8 8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>`:''}</div>
        ${done?'':`<progress max="${row.steps.length}" value="${n}"></progress>`}
        ${failed?`<div role="alert">${esc(failed.msg)}</div>`:''}
        <div>${row.pid?button('open','打开项目'):''}
        ${done?'':running?button('pause','暂停')+button('stop','终止'):(!row.end_requested?button('retry',row.cost?'授权并重试':'继续 / 重试'):'')+button('hide','移出列表')}</div>
        <details ${expanded?'open':''}><summary>制作记录 · ${row.warn.length} 条提醒</summary>
          ${[...row.warn,...row.steps.map(s=>s.name+' '+s.msg),...(row.sources||[]).map(s=>[s.title||s.file,s.author,s.license,s.page].filter(Boolean).join(' · '))].map(t=>`<div>${esc(t)}</div>`).join('')}
        </details>`;
      if(done)expire(card,root,row.id);
      card.onclick=async e=>{
        const action=e.target.closest('[data-op]')?.dataset.op;
        if(!action)return;
        try{
          if(action==='dismiss'){dismiss(row.id);return}
          if(action==='open'){
            showTab('projects');
            await loadProjects(true);
            await openProject(row.pid);
            if(done)dismiss(row.id);
            return;
          }
          if(action==='retry'&&row.cost&&!await odConfirm('继续制作','继续将重新调用已授权服务，可能再次计费。','授权并继续'))return;
          await post(action,{id:row.id,allow_cost:action==='retry'&&row.cost});resume();
        }catch(error){toast(error.message,true)}
      };
    }
  }
  async function resume(){
    clearTimeout(timer);
    const token=++serial;
    try{
      const result=await post('list');
      if(token!==serial||!result.tasks)return;
      const hidden=new Set(dismissed());
      tasks.clear();
      for(const t of result.tasks)if(t.status!=='done'||!hidden.has(t.id))tasks.set(t.id,t);
      paint();
      if(result.tasks.some(t=>t.status==='running'))timer=setTimeout(resume,1800);
    }catch(e){if(token===serial)timer=setTimeout(resume,8000)}
  }
  return {prepare,wants,resume};
})();
