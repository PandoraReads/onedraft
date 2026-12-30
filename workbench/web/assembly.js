// A project-local edit plan. No changes to the confirmed script or its aligned tracks.
const Footage=(()=>{
  const showing=pid=>document.querySelector('#cutDesk')?.dataset.pid===pid;
  const active=pid=>sessionStorage.getItem('od-footage')===pid;
  const fmt=v=>Number(v||0).toFixed(2);
  const id=()=> 'c'+crypto.randomUUID().replaceAll('-','').slice(0,12);
  const compactLabels = {Back:'返回', Script:'原稿', New:'新建', Preview:'预览', Push:'推送'};
  function button(key, title, cls='', disabled=false) {
    const short = compactLabels[key];
    const label = short
      ? `<span class="cut-full-label">${esc(title)}</span><span class="cut-short-label">${short}</span>`
      : esc(title);
    const hint = short ? `title="${esc(title)}" aria-label="${esc(title)}"` : '';
    return `<button type="button" class="btn sm ${cls}" id="cut${key}" ${hint} ${disabled?'disabled':''}>${label}</button>`;
  }
  const opts=(list,value)=>list.map(([v,label])=>`<option value="${esc(v)}" ${v===value?'selected':''}>${esc(label)}</option>`).join('');
  const input=(k,label,v,type='number')=>`<label>${esc(label)}<input type="${type}" id="cut${k}" value="${esc(v)}" ${type==='number'?'step="any" required':''}></label>`;
  const select=(k,label,list,v)=>`<label>${esc(label)}<select id="cut${k}">${opts(list,v)}</select></label>`;
  const choice=(k,label)=>`<label class="cut-check"><input type="checkbox" value="${esc(k)}">${esc(label)}</label>`;
  const roles=[['ambient','环境声'],['voice','旁白'],['effect','音效'],['music','配乐']];
  const bases=[['scene','现场画面'],['voice','口播'],['screen','实际操作']];
  const locks=[['video','画面'],['audio','原声与关联声音'],['order','顺序'],['motion','动效']];
  const tags=[['keep','可用'],['star','优先'],['check','待核对'],['skip','跳过']];
  const name=(list,k)=>list.find(v=>v[0]===k)?.[1]||'';
  const sec=(c)=>fmt(c.start)+'–'+fmt(c.end)+' 秒';
  const seek=(el,time)=>{if(el){el.currentTime=time;el.pause()}};
  const optMap=list=>list.map(k=>[k,k]);
  let request=0;
  function agent(pid,action,data={}){
    const root=$('#cutDesk');
    if(!root||root.dataset.pid!==pid||!root.askAgent)throw Error('请重新打开素材剪辑项目');
    return root.askAgent(action,data);
  }
  function selection(){
    return $$('#cutDesk .cut-row input:checked').map(el=>el.value);
  }

  function viewState(root){
    if(!root?.querySelector('#cutBrief'))return null;
    const checked=selector=>$$(selector+' input:checked',root).map(e=>e.value);
    return {
      music:$('#cutMusic',root)?.value,panel:root.dataset.panelName, brief:$('#cutBrief',root).value, target:$('#cutTarget',root).disabled?$('#cutTarget',root).dataset.last:$('#cutTarget',root).value,
      excluded:$$('#cutAssets input:not(:checked)',root).map(el=>el.value),
      clips:checked('.cut-row'), focus:$('.cut-file button[aria-pressed=true]',root)?.previousElementSibling?.value,
      scroll:$('.tl',root).scrollLeft, zoom:Number(root.dataset.zoom)||1
    };
  }

  function bindSelection(root,changed){
    const checks=$$('.cut-row input',root),bars=$$('.cut-bar[data-video]',root);
    const selected=()=>checks.flatMap((el,i)=>el.checked?[i]:[]);
    const show=indices=>{
      const keys=new Set(indices);
      checks.forEach((el,i)=>{el.checked=keys.has(i)});
      bars.forEach((el,i)=>el.classList.toggle('msel',keys.has(i)));
      changed();
    };
    let anchor=null;
    root.selectClip=i=>{anchor=i;show([i])};
    $('#cutDeselect',root).onclick=()=>{anchor=null;show([])};
    checks.forEach((el,i)=>el.onchange=()=>{anchor=i;show(selected())});
    bars.forEach((bar,i)=>bar.addEventListener('click',event=>{
      if(!event.metaKey&&!event.ctrlKey&&!event.shiftKey){anchor=i;return}
      event.stopImmediatePropagation();
      event.preventDefault();
      if(event.shiftKey&&anchor!==null){
        const start=Math.min(i,anchor),end=Math.max(i,anchor);
        show([...selected(),...Array.from({length:end-start+1},(_,n)=>start+n)]);
      }else{
        anchor=i;
        show(checks[i].checked?selected().filter(n=>n!==i):[...selected(),i]);
      }
    },true));
    const inner=$('.tl-inner',root);
    TimelineUI.bindMarquee(inner,'.cut-bar[data-video]',append=>{
      const initial=selected();
      inner.focus({preventScroll:true});
      return hits=>{
        const indices=hits?.map(el=>Number(el.dataset.video))||[];
        show(!indices.length?initial:[...(append?initial:[]),...indices]);
        anchor=indices.at(-1)??null;
      };
    });
    inner.tabIndex=-1;
    root.onkeydown=event=>{
      if(event.key==='Escape'&&!event.target.closest('input:not([type=checkbox]),select,textarea')){
        anchor=null;show([]);
      }
    };
    show(selected());
  }

  async function open(pid,D){
    const token=++request;
    const path='/api/projects/'+encodeURIComponent(pid), media='/files/projects/'+encodeURIComponent(pid);
    const url=f=>media+'/raw/'+encodeURIComponent(f);
    const base=media+'/work/footage/';
    const p=D.project;
    const call=b=>api(path+'/assembly',b);
    let state0;
    try{state0=await call({act:'view'})}
    catch(err){
      if(state.pid===pid&&token===request){
        $('#projectDetail').innerHTML=`<div class="banner err">${esc(err.message)}<br>刚更新过工作台时，请关闭旧服务并重新启动 OneDraft。</div>`;
      }
      return;
    }
    if(state.pid!==pid||token!==request)return;
    if(p.mode!=='footage')sessionStorage.setItem('od-footage',pid);
    const previousView=showing(pid)?viewState($('#cutDesk')):null;
    const wrap=$('#projectDetail');
    wrap.innerHTML=`<div id="cutDesk" data-pid="${esc(pid)}"></div>`;
    const root=$('#cutDesk');
    const pack=DirectorUI.currentPack(p.packaging);
    let current=state0,focus=previousView?.focus,busy=false,zoom=previousView?.zoom||1;
    let monitor,sourceMode=false;
    function clearEditor(){
      $('.tr-dock',root)?.remove();
      $('#cutProperties',root).replaceChildren();
      $('#cutClipList',root).hidden=false;
      for(const bar of $$('[data-video].editing',root))bar.classList.remove('editing');
    }
    const on=(k,fn)=>{const e=$('#cut'+k);if(e)e.onclick=fn};
    const val=k=>$('#cut'+k).value;
    const num=k=>$('#cut'+k).valueAsNumber;
    const chosen=selector=>$$(selector+' input:checked').map(e=>e.value);
    const act=(action,body={})=>call({act:action,revision:current.revision,...body});
    const set=v=>{
      const phase=current.ready!==v.ready||v.draft!==current.draft;
      if(v.ready)sourceMode=false;
      current=v;draw();
      if(phase&&root.isConnected)loadProjects();
    };
    async function run(title,fn){
      if(busy)return;
      busy=true;
      const error=$('#modal:not([hidden]) #cutError')||$('.tr-dock #cutError,#cutProperties #cutError',root);
      if(error)error.textContent='';
      const msg=$('#cutStatus');
      if(msg)msg.textContent=title;
      root.inert=true;
      const box=$('#mbox');
      const visible=!$('#modal').hidden;
      if(visible)box.inert=true;
      try{await fn()}
      catch(e){
        if(error?.isConnected&&!error.closest('[hidden]'))error.textContent=e.message;
        else toast(e.message,true);
      }finally{
        root.inert=false;box.inert=false;busy=false;
        if(msg)msg.textContent='';
      }
    }
    const commit=(doc,dialog=true)=>run('保存中',async()=>{
      const v=await act('save',{plan:doc});
      if(!root.isConnected)return;
      if(dialog)closeModal();
      set(v);
    });
    function form(title,html,submit,label='保存',extras='',inline=false,docked=false){
      clearEditor();
      const content=`<form class="cut-form" id="trForm"><header><h2>${esc(title)}</h2>${button('Close',inline?'返回列表':'取消')}</header>${html}
        <p role="alert" id="cutError"></p><footer>${extras}<button id="cutSave" class="btn primary">${esc(label)}</button></footer></form>`;
      const box=docked?TrackEditor.openDock(root,content):inline?$('#cutProperties',root):modal(content);
      if(inline){
        CutStudio.panel(root,'clip');
        $('#cutClipList',root).hidden=true;
        box.innerHTML=content;
        box.parentElement.scrollTop=0;
      }else if(!docked)box.classList.add('tr-box');
      on('Close',inline||docked?clearEditor:closeModal);
      $('form',box).onsubmit=e=>{e.preventDefault();try{submit()}catch(err){$('#cutError',box).textContent=err.message}};
    }
    const fileItems=()=>Object.values(current.files);
    const available=audio=>fileItems().filter(f=>audio?f.audio:f.kind!=='audio').map(f=>f.name);
    const hostOptions=()=>current.plan.clips.map((c,i)=>[c.id,(i+1)+' · '+c.source]);
    function editClip(audio,i=-1,initial={}){
      const group=audio?'sounds':'clips',doc=current.plan,list=doc[group]||[];
      const sources=available(audio);
      if(!sources.length||audio&&!doc.clips.length)return toast(audio?'请先添加画面并分析带声音的素材':'请先分析素材',true);
      const c=list[i]||initial;
      const source=c.source||sources[0],asset=current.files[source];
      const lockItems=locks.map(([k,v])=>choice(k,v)).join('');
      const fields=audio?select('Role','种类',roles,c.role)+select('Anchor','关联画面',hostOptions(),c.anchor)+
        input('Offset','相对画面起点（负数提前）',c.offset??0):
        select('Basis','本段以什么为准',bases,c.basis)+input('Speed','倍速',c.speed??1)+input('Caption','画面文字',c.caption||'','text')+
        input('Voice','待录旁白建议',c.voice||'','text')+`<div class="tr-wide cut-flex" id="cutLocks">锁定${lockItems}</div>`;
      const inline=!audio&&i>=0;
      form(inline?'画面 '+(i+1):(i<0?'添加':'编辑')+(audio?'声音':'画面'),`<div id="cutSourcePreview"></div><div class="tr-grid">
        ${select('Source','原始素材',optMap(sources),source)}
        ${input('Volume',audio?'音量（0–2）':'原声音量（0 静音）',c.volume??(asset?.audio?1:0))}
        ${input('In','原片起点（秒）',c.in??0)}${input('Out','原片终点（秒）',c.out??(asset?.kind==='image'?3:asset?.duration))}
        ${fields}${input('Note','剪辑说明',c.note||'','text')}</div>`,()=>{
          const edit={...c,id:c.id||id(),source:val('Source'),in:num('In'),out:num('Out'),volume:num('Volume'),note:val('Note'),
            ...(audio?{role:val('Role'),anchor:val('Anchor'),offset:num('Offset')}:
             {basis:val('Basis'),speed:num('Speed'),caption:val('Caption'),voice:val('Voice'),locks:chosen('#cutLocks')})};
          commit({...doc,[group]:i<0?[...list,edit]:list.map((r,j)=>i===j?edit:r)},!inline);
        },'保存片段',i>=0?button('Remove','删除片段'):'',inline);
      const show=()=>{
        const src=val('Source'),kind=audio?'audio':current.files[src]?.kind==='image'?'img':'video';
        if(inline){
          $('[data-video="'+i+'"]',root)?.classList.add('editing');
          root.selectClip(i);
          const t=current.timeline.clips[i];
          if(t)TimelineUI.setTime(root,t.start,current.timeline.duration);
          window.OD_AGENT?.sync();
          monitor.show(false,src,num('In'));
          $('#cutSourcePreview').innerHTML=kind==='img'?'':`<div class="cut-flex">${button('SetIn','设为起点')}${button('SetOut','设为终点')}<small>使用预览中的原片位置</small></div>`;
          for(const k of ['In','Out'])on('Set'+k,()=>{
            const raw=$('#cutRaw',root);
            if(!raw||raw.dataset.name!==val('Source'))return toast('请先查看当前片段的原片',true);
            $('#cut'+k).value=raw.currentTime.toFixed(4);
          });
          return;
        }
        $('#cutSourcePreview').innerHTML=`<${kind} controls preload="metadata" src="${esc(url(src))}"></${kind}>`+
          (kind==='img'?'':`<div class="cut-flex">${button('SetIn','当前帧设为起点')}${button('SetOut','当前帧设为终点')}</div>`);
        const v=$('#cutSourcePreview '+kind);
        if(kind!=='img'){
          v.onloadedmetadata=()=>seek(v,num('In'));
          on('SetIn',()=>$('#cutIn').value=v.currentTime.toFixed(4));
          on('SetOut',()=>$('#cutOut').value=v.currentTime.toFixed(4));
        }
      };
      $('#cutSource').onchange=()=>{
        const f=current.files[val('Source')];
        $('#cutIn').value=0; $('#cutOut').value=f.kind==='image'?3:f.duration; $('#cutVolume').value=f.audio?1:0;
        show();
      };
      show();
      for(const e of $$('#cutLocks input'))e.checked=(c.locks||[]).includes(e.value);
      on('Remove',()=>commit({...doc,[group]:list.filter((_,j)=>j!==i)},!inline));
    }
    function editMotion(i=-1,layer=1,at=0){
      const doc=current.plan,shots=doc.motions||[];
      const lines=doc.clips.map(c=>({id:c.id,text:c.source}));
      if(!lines.length)return toast('请先添加画面',true);
      const c=shots[i]||{from:lines[at].id,to:lines[at].id,layout:'lesson-board',layer};
      form('动效分镜',`<div class="tr-grid"><label>起始片段<select id="trStart">${opts(hostOptions(),c.from)}</select></label>
        <label>结束片段<select id="trEnd">${opts(hostOptions(),c.to)}</select></label></div><div class="tr-grid" id="trBody"></div>`,()=>{
        const {target,...content}=TrackEditor.getMotion();
        const next={...content,id:c.id||id(),from:$('#trStart').value,to:$('#trEnd').value};
        commit({...doc,motions:i<0?[...shots,next]:shots.map((r,j)=>j===i?next:r)},false);
      },'保存动效',i>=0?button('Remove','删除动效'):'',false,true);
      TrackEditor.motionForm({project:p,assembly:true,tracks:{lines,motion_shots:shots,materials:[],screen_shots:[],aroll_shots:[]}},c);
      $('#trAuto').textContent='按片段分配';
      on('Remove',()=>commit({...doc,motions:shots.filter((_,j)=>j!==i)},false));
    }
    function mark(f,i){
      const s=f.shots[i],image=f.kind==='image';
      form('核对原片',`<${image?'img':'video'} controls id="cutReview" src="${esc(url(f.name))}"></${image?'img':'video'}>
        <div class="tr-grid">${input('Mark','操作、结果或场景',s.label,'text')}${select('Tag','取舍',tags,s.tag)}
        ${input('In','起点',s.start)}${input('Out','终点',s.end)}</div>`,
        ()=>save([{...s,start:num('In'),end:num('Out'),label:val('Mark'),tag:val('Tag')}]),'保存标注',
        image?'':button('Split','在播放头拆分'));
      const save=parts=>run('保存候选',async()=>{
        const v=await act('mark',{name:f.name,shots:f.shots.flatMap((r,j)=>j===i?parts:[r])});
        closeModal();set(v);
      });
      const v=$('#cutReview');
      if(!image)v.onloadedmetadata=()=>seek(v,s.start);
      on('Split',()=>{
        const at=Number(v.currentTime.toFixed(4));
        if(at<=s.start+.04||at>=s.end-.04)return toast('请将播放头移到这个区间之内',true);
        save([{...s,end:at,fingerprint:''},{...s,start:at,fingerprint:''}]);
      });
    }
    function review(candidate){
      if(!root.isConnected)return;
      clearEditor();
      const {proposal,timeline,gaps,changes=[]}=candidate;
      modal(`<div class="cut-form"><h2>${changes.length?'片段调整':'剪辑提案'} · ${fmt(timeline.duration)} 秒</h2>
        ${changes.map(t=>`<p>${esc(t)}</p>`).join('')}
        ${gaps.map(t=>`<p class="cut-alert">待核对 · ${esc(t)}</p>`).join('')}
        ${timeline.clips.map((c,i)=>`<div class="cut-review"><strong>${i+1}　${esc(c.source)}</strong>　${fmt(c.in)}–${fmt(c.out)} 秒　×${fmt(c.speed)}
          <p>${esc(c.note)}${c.voice?'　建议旁白　'+esc(c.voice):''}</p></div>`).join('')}
        ${(proposal.motions||[]).map(s=>`<p>${esc(layoutLabel(s.layout)||s.layout)}　片段 ${proposal.clips.findIndex(c=>c.id===s.from)+1}　${s.resume?'接续前页':esc(s.data?.title)}　${s.mode==='overlay'?'叠加':'全屏或卡片'}　${esc((s.events||[]).map(e=>e.index?'第 '+e.index+' 项':e.action).join('、'))}</p>`).join('')}
        <p>采纳会更新本项目的素材剪辑方案，可撤销。口播稿和原文件保留。</p>
        <p id="cutError" role="alert"></p><div class="cut-flex">${button('Reject','返回')}${button('Accept','采纳这版','primary')}</div></div>`);
      on('Reject',closeModal);
      on('Accept',()=>commit(proposal));
    }
    function pair(){
      const videos=fileItems().filter(f=>f.kind==='video').map(f=>f.name);
      const voices=available(true);
      const rows=current.timeline.clips, audio=current.timeline.sounds;
      const paired=audio.length===1&&audio[0].role==='voice'&&rows.length&&rows.every(c=>c.basis==='screen'&&c.source===rows[0].source);
      const first=paired?rows[0].source:videos.find(v=>!current.files[v].audio)||videos[0];
      if(!videos.length||!voices.length)return toast('请分析一条录屏和一条带声音的讲解',true);
      form('口播与录屏配对',`<div class="tr-grid">
        ${select('Screen','录屏素材',optMap(videos),first)}
        ${select('VoiceFile','讲解音轨',optMap(voices),paired?audio[0].source:voices.find(v=>v!==first)||voices[0])}</div>
        <p>在原片中把确认无用的等待标为「跳过」。一行一个对齐点，先写录屏秒数，再写口播秒数，用空格隔开。起点和终点自动对齐。</p>
        <textarea rows="4" id="cutPoints" placeholder="26 6"></textarea>
        ${button('Match','按转写和标注找对齐点')}<div id="cutDiff"></div>`,()=>{
          const anchors=val('Points').split(/\n/).filter(x=>x.trim()).map(line=>{
            const bits=line.trim().split(/[，,\s]+/).map(Number);
            if(bits.length!==2||!bits.every(Number.isFinite))throw Error('每行请填写两个秒数');
            return {source:bits[0],target:bits[1]};
          });
          run('对齐中',async()=>review(await act('pair',{...files(),anchors})));
        },'查看配对方案');
      if(paired)$('#cutPoints').value=rows.slice(1).map(r=>r.in+' '+r.start).join('\n');
      const files=()=>({screen:val('Screen'),voice:val('VoiceFile')});
      on('Match',()=>run('查找',async()=>{
        const {anchors,changes}=await act('match',files());
        $('#cutPoints').value=anchors.map(a=>a.source+' '+a.target).join('\n');
        $('#cutDiff').innerHTML=(anchors.length?'请核对建议秒数。':'没有可靠匹配。可先对讲解做本地转写，再标注录屏。')+
          changes.map(c=>`<p>${fmt(c.time)} 秒　原稿「${esc(c.script)}」　实录「${esc(c.heard)}」</p>`).join('');
      }));
      for(const k of ['Screen','VoiceFile'])$('#cut'+k).onchange=()=>{$('#cutPoints').value='';$('#cutDiff').textContent=''};
    }
    function library(){
      const raw=D.files.raw,f=current.files[focus];
      const thumbnail=n=>{
        const asset=current.files[n],frame=asset?.shots.find(s=>s.frame)?.frame;
        if(frame)return `<img loading="lazy" alt="" src="${base+encodeURIComponent(frame)}">`;
        if(asset?.kind==='audio'||/\.(wav|mp3|m4a|aac|flac|ogg)$/i.test(n))return '<span class="audmark">音频</span>';
        if(asset?.kind==='image'||/\.(png|jpe?g|webp)$/i.test(n))return `<img loading="lazy" alt="" src="${esc(url(n))}">`;
        return `<video muted preload="metadata" src="${esc(url(n))}"></video>`;
      };
      const pool=`<div class="cut-pool ${raw.length?'has':''}">
          <div class="cut-help"><span id="cutGuide" role="status"></span>${button('Scan','本地分析')}</div>
          <div class="files" id="cutAssets">${raw.map((n,i)=>`<div class="file cut-file">
            <input type="checkbox" title="纳入粗剪候选" aria-label="纳入粗剪候选 ${esc(n)}" value="${esc(n)}" checked>
            <button data-asset="${i}" aria-pressed="${n===focus}" title="${esc(n)} · ${current.files[n]?'查看原片':'在本机分析并查看'}">
              ${thumbnail(n)}<span class="nm">${esc(n)}<small>${current.files[n]?(current.files[n].kind==='image'?'图片':fmt(current.files[n].duration)+' 秒'):'待分析'}</small></span>
            </button></div>`).join('')}</div>
        </div>`;
      return `<input hidden id="cutPick" type="file" multiple accept="video/*,audio/*,image/*">
        ${TimelineUI.poolZone(pool)}
        ${f?`<div class="cut-asset-tools"><strong>${esc(f.name)}</strong>
          <div class="cut-flex">${f.audio?button('Speech',f.transcribed?'已转写':'本地转写','',f.transcribed):''}
          ${f.words.length&&current.lines.length?button('Compare','对照原稿'):''}
          ${f.shots.length?button('Vision','AI 描述画面'):''}
          ${button('Whole',f.kind==='audio'?'添加声音':f.kind==='image'?'加入时间线':'整段追加','',f.kind==='audio'&&!current.plan.clips.length)}</div>
          <small>${f.kind==='audio'?'先添加画面，再将声音放到对应片段。':
            f.kind==='image'?'图片默认展示 3 秒，可在片段面板调整。':
            '整段追加到片尾，或只添加下方选段。点击选段可拆分、标记。'}</small></div>
          ${f.words.length?`<details><summary>实录文字</summary>${esc(f.words.map(t=>t.t).join(''))}</details>`:''}
          <div class="cut-shots">${f.shots.map((s,i)=>`<div class="cut-shot" data-tag="${esc(s.tag)}">
            <button data-shot="${i}" title="查看、拆分或标记">${s.frame?`<img loading="lazy" alt="" src="${base+encodeURIComponent(s.frame)}">`:''}
            <span>${esc(s.label)}<small>${sec(s)} · ${name(tags,s.tag)}</small></span></button>
            <button class="btn sm" data-insert="${i}" title="仅追加这段画面到片尾">加此段</button></div>`).join('')}</div>`:''}`;
    }
    function composition(){
      const {timeline:t,plan:doc}=current;
      const motions=doc.motions||[];
      const at=k=>t.clips.find(c=>c.id===k)||{};
      const bar=(lane,start,end,i,label)=>`<button class="tl-block cut-bar" data-${lane}="${i}" title="${esc(label)}"
        style="left:${100*start/t.duration}%;width:${100*(end-start)/t.duration}%"><span>${esc(label)}</span></button>`;
      const add=(id,label,disabled=false)=>`<button class="tl-add" type="button" id="cut${id}" title="新增${label}" aria-label="新增${label}" ${disabled?'disabled':''}>+</button>`;
      const lane=(key,title,items,control='',empty='',track=key)=>{
        const off=current.mutes?.includes(track);
        const groupOff=track.startsWith('sound:')&&current.mutes?.includes('aud');
        const hint=groupOff?'请先开启附加音频':key==='aud'?'控制所有额外声音，原声单独控制':key==='video'?'控制画面，原声单独控制':'';
        const toggle=TimelineUI.toggle(track,title,!off&&!groupOff,groupOff,hint);
        return `<div class="tl-row tl-layer-row cut-lane ${off||groupOff?'tl-layer-off':''}">
          ${TimelineUI.label(key,title,control+toggle)}<div class="tl-lane">${items||`<div class="tl-empty">${empty}</div>`}</div></div>`;
      };
      const layers=t.duration&&motions.length?[...new Set(motions.map(s=>s.layer||1))].sort((a,b)=>a-b):[1];
      const rows=[
        lane('video','画面',t.clips.map((c,i)=>bar('video',c.start,c.end,i,(i+1)+' '+c.source)).join(''),add('Add','画面'),'添加画面或生成粗剪提案'),
        ...layers.map((layer,n)=>lane('motion_shots','动效分镜'+(layer>1?' '+layer:''),
          t.duration?motions.map((s,i)=>(s.layer||1)===layer?bar('motion',at(s.from).start,at(s.to).end,i,layoutLabel(s.layout)||s.layout):'').join(''):'',
          add(n===0?'Motion':'Motion'+layer,'动效分镜',!t.duration),'添加跨片段动效','motion:'+layer)),
        ...(t.captions?.length||current.mutes?.includes('cap')?[lane('cap','字幕',(t.captions||[]).map((c,i)=>bar('caption',c.start,c.end,i,c.text)).join(''))]:[]),
        lane('original','原声',t.clips.map((c,i)=>c.volume?bar('original',c.start,c.end,i,'×'+c.volume):'').join(''),'','当前画面没有原声'),
        ...t.sounds.map((s,i)=>lane(s.role,name(roles,s.role),bar('sound',s.start,s.end,i,s.source),'','','sound:'+s.id)),
        lane('aud','附加音频','',add('Sound','声音',!t.duration),'添加旁白、环境声、音效或配乐')
      ];
      return rows.join('');
    }
    function inspector(){
      const {plan:doc}=current;
      return `${current.plan_issue?`<p class="cut-alert">${esc(current.plan_issue)}</p>`:''}
        ${doc.clips.length?'<div class="tl-insp-empty">点击片段编辑 · 点击轨道空白处新增，满轨时悬停轨道名 · 拖框选择画面可局部替换</div>':''}
        <div class="cut-list">${doc.clips.map((c,i)=>`<div class="cut-row" draggable="true" data-row="${i}">
          ${choice(c.id,i+1)}<button data-edit="${i}"><strong>${esc(c.source)}</strong>
          <small>${fmt(c.in)}–${fmt(c.out)} s　×${fmt(c.speed??1)}　${name(bases,c.basis||'scene')}　${(c.locks||[]).map(k=>name(locks,k)+'已锁').join(' ')}</small>
          ${c.note?`<small>${esc(c.note)}</small>`:''}${c.voice?`<small>待录　${esc(c.voice)}</small>`:''}</button>
          <button class="btn sm" data-move="-1" ${i?'':'disabled'} aria-label="前移">↑</button><button class="btn sm" data-move="1" ${i+1===doc.clips.length?'disabled':''} aria-label="后移">↓</button></div>`).join('')}</div>
        ${current.plan_issue?[...(doc.motions||[]).map((s,i)=>`<button class="btn sm" data-motion="${i}">编辑动效 ${i+1}</button>`),
          ...(doc.sounds||[]).map((s,i)=>`<button class="btn sm" data-sound="${i}">编辑声音 ${i+1}</button>`)].join(''):''}`;
    }
    function draw(previous=viewState(root)){
      if(!root.isConnected)return;
      const {plan:doc,ready,timeline:t}=current;
      if(!current.files[focus])focus=Object.keys(current.files)[0];
      const timeline={count:doc.clips.length,...TimelineUI.scale(doc.clips.length,zoom),total:t.duration,base:t.duration?'aligned':'none'};
      root.dataset.version=current.version;
      root.dataset.zoom=zoom;
      root.dataset.revision=current.revision;
      root.dataset.agent=String(!!current.agent_enabled);
      root.innerHTML=`<div class="ph project-bar cut-title">${TimelineUI.projectTitle(p.title)}
        <select id="cutAspect" class="chip chip-sel" aria-label="屏幕比例">${opts([['9x16','竖版 9:16'],['16x9','横版 16:9']],p.aspect)}</select>
        ${p.mode!=='footage'?button('Back','返回原时间线'):''}
        ${current.lines.length?button('Script','参考原稿 · '+current.lines.length+' 句'):''}
        <span id="cutStatus" role="status"></span>
        ${button('New','新建项目')}${button('Archive',p.archived?'恢复':'归档')}
        ${button('Preview','生成预览','primary',!doc.clips.length)}${button('Push','推送剪映','',!ready)}</div>
        ${CutStudio.workspace({
          p,pack,current,timeline,pool:library(),files:D.files.raw,button,
          tools:`${button('Undo','撤销','',!current.undo)}${button('Redo','重做','',!current.redo)}
            ${button('Arrange','AI 分镜','',!doc.clips.length)}`,
          rows:composition()+MusicUI.row(t.sounds.some(s=>s.role==='music')),inspector:inspector()
        })}${MotionVersions.html(current.motion_versions)}`;
      MotionVersions.bind(root,current.motion_versions,async choice=>{
        if(busy)throw Error('项目正在处理，请稍后切换');
        const next=await act('motion-choice',{choice});
        if(root.isConnected)set(next);
      });
      CutStudio.panel(root,previous?.panel);
      if(previous){
        $('#cutBrief').value=previous.brief;
        $('#cutTarget').value=previous.target;
        for(const check of $$('#cutAssets input'))check.checked=!previous.excluded.includes(check.value);
        for(const check of $$('.cut-row input'))check.checked=previous.clips.includes(check.value);
        $('.tl',root).scrollLeft=previous.scroll;
      }
      if(previous?.music && [...$('#cutMusic',root).options].some(o=>o.value===previous.music))$('#cutMusic',root).value=previous.music;
      bind(timeline);
      window.OD_AGENT?.sync();
    }
    function bind(timeline){
      const doc=current.plan;
      const f=current.files[focus];
      for(const b of $$('[data-panel]',root))b.onclick=()=>{
        if(b.dataset.panel!=='clip')clearEditor();
        CutStudio.panel(root,b.dataset.panel);
      };
      MusicUI.bind(root,pid,timeline.total,true);
      monitor=CutStudio.monitor(root,current,focus,url,base,sourceMode);
      $('#cutAssets',root).onchange=()=>CutStudio.guidance(root,current);
      const mutate=(action,title,data={})=>run(title,async()=>set(await act(action,data)));
      const refresh=async body=>{
        await api(path+'/update',body);LAST='';
        if(root.isConnected){await loadProjects();await renderProject()}
      };
      on('Back',()=>{sessionStorage.removeItem('od-footage');LAST='';renderProject()});
      on('New',()=>openNewProjectDialog('footage'));
      on('Archive',event=>archiveProject(pid,p.archived,event.currentTarget));
      on('Script',()=>modal(`<div class="cut-form"><h2>原稿 · 仅供参考</h2>${current.lines.map(l=>`<p>${esc(l.id)}　${esc(l.text)}</p>`).join('')}<button class="btn" onclick="closeModal()">关闭</button></div>`));
      $('#odKind',root).onchange=e=>refresh({video_type:e.target.value});
      $('#odPace',root).onchange=e=>run('正在保存节奏',()=>refresh({pace:e.target.value}));
      $('#cutAspect',root).onchange=()=>refresh({aspect:val('Aspect')});
      pkgSettingsBind(pid,p,pack,()=>{if(root.isConnected){LAST='';renderProject()}});
      const pick=$('#cutPick');
      const upload=files=>run('正在导入',async()=>{
        for(const file of files){
          const r=await fetch(path+'/upload?new=1&name='+encodeURIComponent(file.name),{method:'POST',body:file});
          if(!r.ok)throw Error(file.name+' 未导入，请检查是否重名');
        }
        if(root.isConnected)await renderProject();
      });
      on('Upload',()=>pick.click());
      TimelineUI.bindPool(root,pid,pick,upload);
      on('Scan',()=>mutate('scan','正在本机分析镜头与声音',{names:chosen('#cutAssets')}));
      if($('#cutSpeech',root))$('#cutSpeech',root).title='在本机将这条素材的语音转成文字，供字幕和 AI 选片使用';
      if($('#cutVision',root))$('#cutVision',root).title='用看图模型为各片段生成画面说明，需确认发送采样帧';
      on('Speech',()=>mutate('speech','正在本机转写',{name:focus}));
      on('Compare',()=>run('对照实录',async()=>{
        const r=await act('compare',{name:focus});
        if(!root.isConnected)return;
        modal(`<div class="cut-form"><h2>实录与原稿　${esc(focus)}</h2>
          ${r.changes.map(c=>`<p>${fmt(c.time)} 秒　${c.script?'原稿「'+esc(c.script)+'」':'临场补充'}　${c.heard?'实录「'+esc(c.heard)+'」':'未录到'}</p>`).join('')||'<p>未发现文字差异。</p>'}
          <button type="button" class="btn" onclick="closeModal()">关闭</button></div>`);
      }));
      const modelNotice={note:'会消耗所选模型的额度，按量计费时可能产生费用。'};
      on('Vision',async()=>{
        if(f.shots.length>48)return toast('每次最多识别 48 段，请先缩小候选范围',true);
        const frames=f.shots.length*(f.kind==='image'?1:3);
        if(await odConfirm('识别素材画面？',`将把「${f.name}」的采样帧发送给素材理解模型，最多 ${frames} 张。识别结果将替换本素材的片段说明，供 AI 粗剪参考。`,
            '发送并识别',modelNotice))
          mutate('vision','正在识别画面',{name:f.name,confirmed:true});
      });
      function insert(data,pos=doc.clips.length){
        const asset=data.asset===undefined?focus:D.files.raw[data.asset];
        if(!asset)return;
        const shot=data.shot===undefined?null:current.files[asset]?.shots[data.shot];
        if(data.shot!==undefined&&!shot)return;
        return run('正在加入时间线',async()=>{
          const next=current.files[asset]?current:await act('scan',{names:[asset]});
          const file=next.files[asset];
          if(!file)throw Error('无法分析这条素材，请检查文件格式');
          if(file.kind==='audio'){
            if(next!==current)set(next);
            editClip(true,-1,{source:asset});
            return;
          }
          const clip={id:id(),source:asset,in:shot?.start??0,out:shot?.end??(file.kind==='image'?3:file.duration),
            note:shot?.label||'',volume:Number(file.audio),basis:'scene'};
          const clips=MusicUI.snapClips([...doc.clips.slice(0,pos),clip,...doc.clips.slice(pos)],pos,doc,current.files);
          focus=asset;
          const result=await call({act:'save',revision:next.revision,plan:{...doc,clips}});
          if(root.isConnected){set(result);monitor.seek(result.timeline.clips[pos].start)}
        });
      }
      on('Whole',()=>insert({}));
      $$('[data-asset]',root).forEach(e=>e.onclick=()=>{
        const name=D.files.raw[+e.dataset.asset];
        focus=name;sourceMode=true;
        if(!current.files[name])return mutate('scan','分析中',{names:[name]});
        draw();
      });
      $$('[data-shot]',root).forEach(e=>e.onclick=()=>mark(f,+e.dataset.shot));
      $$('[data-insert]',root).forEach(e=>e.onclick=()=>insert({shot:+e.dataset.insert}));
      for(const a of ['Local','Story'])on(a,async()=>{
        const selection=chosen('.cut-row'),names=chosen('#cutAssets');
        const duration=$('#cutTarget',root);
        if(!duration.reportValidity())return;
        const target=duration.disabled?0:(duration.valueAsNumber||0);
        if(!names.length)return toast('请勾选素材',true);
        if(names.some(n=>!current.files[n]))return toast('请先本地分析勾选的素材',true);
        if(a==='Story'&&!await odConfirm('生成 AI 粗剪提案？',
          '将向全片规划模型发送所选素材的文件名、候选描述、转写摘录、剪辑要求和参考文稿。采纳后才会更新当前时间线。',
          '生成提案',modelNotice))return;
        run('整理提案',async()=>review(await act(a.toLowerCase(),{selection,names,target,brief:val('Brief'),music:val('Music'),...(a==='Story'?{confirmed:true}:{})})));
      });
      on('Arrange',async()=>{
        if(!await odConfirm('生成 AI 分镜？',
          '将向导演稿编排模型发送当前片段说明、文件名与区间、转写摘录和参考文稿。采纳后才会更新当前时间线。',
          '生成分镜',modelNotice))return;
        run('修订分镜',async()=>review(await act('arrange',{confirmed:true,brief:val('Brief'),selection:chosen('.cut-row')})));
      });
      on('Pair',pair);
      on('Undo',()=>mutate('undo','撤销中'));
      on('Redo',()=>mutate('redo','重做中'));
      TimelineUI.bindSwitches(root,async(track,enabled)=>{
        if(!Array.isArray(current.mutes))throw Error('轨道开关需要新版后台，请重启 OneDraft 后刷新页面');
        root.inert=true;
        try {
          const updated=await act('switch',{track,enabled});
          if(!root.isConnected)return;
          set(updated);
          if(!updated.ready)toast('轨道设置已保存，重新生成预览后生效');
        } finally {root.inert=false}
      });
      $$('.cut-lane',root).forEach(row=>{
        const track=$('[data-tl-layer]',row).dataset.tlLayer;
        TimelineUI.bindAdd(row,x=>{
          if(track==='video')return editClip(false);
          const rect=$('.tl-lane',row).getBoundingClientRect();
          const t=x===undefined?0:(x-rect.left)*current.timeline.duration/rect.width;
          const index=Math.max(0,current.timeline.clips.findLastIndex(c=>c.start<=t));
          if(track==='aud')return editClip(true,-1,{anchor:doc.clips[index]?.id});
          const slot=TimelineUI.freeSlot(doc.clips.map(c=>c.id),doc.motions||[],Number(track.split(':')[1]),
            x===undefined?undefined:doc.clips[index].id);
          if(!slot)return toast('四层动效都已排满，请调整已有片段的范围');
          editMotion(-1,slot.layer,slot.index);
        });
      });
      on('Preview',()=>mutate('preview','合成预览中'));
      on('Push',async()=>{
        if(await odConfirm('推送到剪映？',`将「${p.title}」的当前预览写入本机剪映草稿箱。`,'推送剪映'))
          mutate('push','正在写入剪映草稿');
      });
      TimelineUI.bindZoom(root,timeline,factor=>{zoom=factor;root.dataset.zoom=zoom});
      bindSelection(root,()=>{CutStudio.guidance(root,current);window.OD_AGENT?.sync()});
      $$('[data-caption]',root).forEach(b=>b.onclick=()=>monitor.seek(current.timeline.captions[+b.dataset.caption].start));
      for(const k of ['video','original','edit','sound','motion']){
        $$('[data-'+k+']',root).forEach(b=>b.onclick=()=>k==='motion'?editMotion(+b.dataset[k]):editClip(k==='sound',+b.dataset[k]));
      }
      const move=(i,to)=>{
        if(i===to||!doc.clips[i]||!doc.clips[to])return;
        const rest=doc.clips.filter((_,j)=>i!==j);
        commit({...doc,clips:MusicUI.snapClips([...rest.slice(0,to),doc.clips[i],...rest.slice(to)],to,doc,current.files)},false);
      };
      CutStudio.drag(root,insert,move);
      $$('[data-row]',root).forEach(row=>{
        const i=+row.dataset.row;
        for(const b of $$('[data-move]',row))b.onclick=()=>move(i,i+Number(b.dataset.move));
        row.ondragstart=e=>e.dataTransfer.setData('application/x-onedraft',String(i));
        row.ondragover=e=>e.preventDefault();
        row.ondrop=e=>{e.preventDefault();const n=e.dataTransfer.getData('application/x-onedraft');if(n!=='')move(+n,i)};
      });
    }
    root.askAgent=async(action,data)=>{
      if(!current.agent_enabled)throw Error('请重启 OneDraft 后台，启用素材剪辑助手');
      if(action==='chat'){
        const names=chosen('#cutAssets').filter(n=>current.files[n]);
        const target=$('#cutTarget').disabled?0:(num('Target')||0);
        return act('agent_chat',{...data,selection:selection(),names,target,brief:val('Brief'),confirmed:true});
      }
      if(action==='review'){
        const proposal=await act('agent_review',data);
        if(root.isConnected&&state.pid===pid&&state.tab==='projects')review(proposal);
        return;
      }
      return act('agent_'+action);
    };
    draw(previousView);
  }
  return {showing,active,open,agent,selection};
})();
