// Independent visual tracks. Ranges use narration IDs, never stored screen coordinates.
const TrackEditor = (() => {
  const names = {materials:'素材', screen_shots:'录屏', aroll_shots:'口播画面', motion_shots:'动效分镜'};
  const modes = {full:'全屏', overlay:'透明叠加', inset:'画中卡片', base:'全屏底图', pip:'出镜小窗', hidden:'隐藏画面，保留原声'};
  const actions = {reveal:'逐项出现',focus:'强调条目',circle:'画圈',box:'方框',highlight:'高亮',underline:'下划线',arrow:'箭头',label:'文字',spotlight:'聚光'};
  const image = /\.(jpe?g|png|webp)$/i, video = /\.(mov|mkv|mp4|m4v|webm)$/i;
  const choices = (rows, value) => rows.map(([id,label]) =>
    `<option value="${esc(id)}" ${String(id) === String(value) ? 'selected' : ''}>${esc(label)}</option>`).join('');
  const select = (id,label,rows,value) => `<label>${label}<select id="${id}">${choices(rows,value)}</select></label>`;
  const field = (id,label,v='',attrs='') => `<label>${label}<input id="${id}" value="${esc(v)}" ${attrs}></label>`;
  const corner = v => select('trCorner','位置',[['tr','右上'],['tl','左上'],['br','右下'],['bl','左下'],['bc','下方居中']],v || 'br');
  const label = c => c.legacy&&c.layout?'旧版自定义动效':c.layout ? layoutLabel(c.layout) || c.layout : c.source || c.need || modes[c.mode] || c.zh || c.query || c.id;
  const lineOptions = lines => lines.map(l=>[l.id,l.id+'   '+l.text.slice(0,42)]);
  const enabled = D => !!D.tracks?.lines?.length;
  function picker(D,running) {
    if (!enabled(D) || !D.tracks.active) return '';
    return `<label class="tr-picker" title="只挑选素材站搜索结果，手动指定的本地文件不变">
      <input type="checkbox" id="trAiPick" ${D.project?.track_ai_pick===true?'checked':''} ${running?'disabled':''}>看帧挑素材</label>`;
  }
  function preview(D,running) {
    if (!D.tracks?.active && !(D.status?.switch_dirty && D.artifacts?.roughcut)) return '';
    return `<button type="button" class="btn sm" id="trBuild" ${running?'disabled':''} title="按当前轨道重新对齐、渲染并生成预览">生成预览</button>`;
  }
  function positions(tr,TL) {
    return tr.lines.map(({id},i) => {
      const a=TL.al[id];
      return {id, start:a ? TL.pct(a.start) : i*100/tr.lines.length,
        end:a ? TL.pct(a.span_end) : (i+1)*100/tr.lines.length};
    });
  }
  function rows(D,TL,running) {
    if (!enabled(D)) return '';
    const tr=D.tracks;
    const axis=positions(tr,TL);
    const lookup=Object.fromEntries(axis.map(a=>[a.id,a]));
    const motionLayers=Array.from(new Set([1,...tr.motion_shots.map(c=>c.layer||1)])).sort();
    const row=(lane,layer=1) => {
      const m=lane==='motion_shots', title=names[lane]+(layer>1?' '+layer:'');
      const key=m?'motion:'+layer:lane;
      const on=!(D.project.track_mutes||[]).includes(key);
      const clips=tr[lane].filter(c=>(c.layer||1)===layer).map(c=>{
        const start=lookup[c.from]?.start, width=lookup[c.to]?.end-start;
        if (!(width>0)) return '';
        const range=c.from===c.to ? c.from : c.from+'–'+c.to+(m?' 同页':'');
        const blocked=on&&tr.muted_clips?.includes(c.id);
        const detail=[blocked&&'绑定画面已关闭',c.resume&&'接续 '+c.resume,label(c),m&&modes[c.mode],c.target&&'绑定 '+c.target].filter(Boolean).join(' · ');
        const marks=(c.events||[]).map(e=>`<i style="left:${(lookup[e.at]?.start-start)*100/width}%" title="${esc(e.at+' '+actions[e.action])}"></i>`).join('');
        return `<button class="tl-sline tr-clip${blocked?' tr-muted':''}" data-clipid="${esc(c.id)}" style="left:${start}%;width:${width}%" title="${esc(c.id+' '+range+' '+detail)}" ${running?'disabled':''}><b>${esc(range)}</b><span>${esc(detail)}</span>${marks}<em data-edge="from"></em><em data-edge="to"></em></button>`;
      }).join('');
      const empty={materials:'添加图片或视频',aroll_shots:'默认沿用基准画面，原声全程保留',screen_shots:'添加录屏片段',motion_shots:'添加跨句动效或圈注'};
      const add=`<button type="button" class="tl-add" data-tr-add="${lane}" title="新增${title}" aria-label="新增${title}" ${running?'disabled':''}>+</button>`;
      const hint=lane==='aroll_shots'?'控制额外的口播画面和小窗，不影响基准轨':'';
      return `<div class="tl-row tl-layer-row tr-row ${on?'':'tl-layer-off'} ${m?'tl-pages':''}" data-tr-lane="${lane}" data-depth="${layer}">
        ${TimelineUI.label(lane,title,add+TimelineUI.toggle(key,title,on,running,hint),title+' · 右键新增片段')}
        <div class="tl-lane">${clips||'<div class="tl-empty">'+empty[lane]+'</div>'}</div></div>`;
    };
    return motionLayers.map(n=>row('motion_shots',n)).join('')+row('materials')+row('screen_shots')+row('aroll_shots');
  }
  function mediaForm(D,lane,c) {
    const mat=lane==='materials', talk=lane==='aroll_shots';
    const files=D.files.raw.filter(f=>video.test(f)||(mat&&image.test(f)));
    const source=select('trSource','素材池',[['',mat?'用搜索词匹配视频':talk?'沿用主录像':'使用项目录屏位'],...files.map(f=>[f,f])],c.source);
    const spec=mat ? field('trQuery','搜索词',c.query,'placeholder="英文关键词"') : talk ?
      select('trMode','出镜方式',['base','pip','hidden'].map(k=>[k,modes[k]]),c.mode) : field('trNeed','录屏位和说明',c.need,'placeholder="录屏 A：演示查词"');
    return source+spec+field('trOffset','文件起点（秒）',c.offset||0,'type="number" min="0" step=".01"')+
      select('trFit','适配方式',[['contain','完整显示'],['cover','铺满裁切']],c.fit)+(talk?corner(c.corner):'');
  }
  function getMedia(lane,c) {
    const source=$('#trSource').value;
    const base=source ? {source,offset:Number($('#trOffset').value),fit:$('#trFit').value} : {fit:$('#trFit').value};
    if (lane==='aroll_shots') {
      const mode=$('#trMode').value;
      return mode==='hidden'?{mode}:{...base,mode,corner:$('#trCorner').value};
    }
    if (lane==='screen_shots') return source?base:{...base,need:$('#trNeed').value.trim()};
    if (source) return {...base,type:image.test(source)?'image':'video'};
    return {...base,query:$('#trQuery').value.trim(),type:'video',alt:c.alt||[],zh:c.zh||'',...(c.legacy?{legacy:c.legacy}:{})};
  }
  function values(layout) {
    if(layout.name==='screen-annotate') return {};
    return Object.fromEntries((layout.vars||[]).filter(v=>v.id!=='bg'&&!v.id.startsWith('_')).map(v=>{
      try { return [v.id, typeof v.default==='string' && /^[\[{]/.test(v.default.trim())?JSON.parse(v.default):v.default]; }
      catch { return [v.id,v.default]; }
    }));
  }
  function readData() {
    try {return JSON.parse($('#trData').value);}
    catch {throw Error('请检查版式内容 JSON 的括号、双引号和逗号');}
  }
  function easyFields(l) {
    const host=$('#trEasy'), source=readData(), key=l.capabilities.items;
    const type=v=>['number','string'].includes(typeof v);
    const fieldNames=Object.fromEntries((l.vars||[]).map(v=>[v.id,(v.label||v.id).split(/[（，： ]/)[0]]));
    const captions={label:'标签',text:'文字',sub:'说明',value:'数值',time:'时间',name:'名称',original:'原文',gloss:'释义',why:'理由',points:'要点'};
    host.replaceChildren();
    if (l.name==='screen-annotate') return;
    const update=(obj,[k,...rest],val)=>{
      const value=rest.length?update(obj[k],rest,val):val;
      return Array.isArray(obj)?obj.map((v,i)=>i===k?value:v):{...obj,[k]:value};
    };
    function draw(v,path,name) {
      if(type(v)) {
        const label=document.createElement('label'), input=document.createElement('input');
        label.textContent=name;
        if(path.length===1 && path[0]==='title') label.className='tr-wide';
        input.value=v;
        if(typeof v==='number') {input.type='number';input.step='any';}
        input.oninput=()=>{
          try {
            const doc=update(readData(),path,input.type==='number'?Number(input.value):input.value);
            $('#trData').value=JSON.stringify(doc,null,2);
          } catch(e) {toast(e.message,true);}
        };
        label.append(input);
        host.append(label);
      } else if(Array.isArray(v)){
        v.forEach((val,i)=>draw(val,[...path,i],name+' '+(i+1)));
      } else if(v&&typeof v==='object'){
        Object.entries(v).forEach(([k,val])=>draw(val,[...path,k],name+' '+(captions[k]||k)));
      }
    }
    Object.entries(source).forEach(([k,v])=>{
      if(k!=='bg' && (type(v)||l.capabilities.events.length)) draw(v,[k],fieldNames[k]||k);
    });
    if(key && Array.isArray(source[key])) {
      const actions=document.createElement('div');
      actions.className='tr-wide tr-tools';
      const change=add=>{
        try {
          const doc=readData(), items=doc[key];
          const empty=v=>Array.isArray(v)?v.map(empty):v&&typeof v==='object'?Object.fromEntries(Object.entries(v).map(([k,x])=>[k,empty(x)])):typeof v==='number'?0:'';
          const next=add?[...items,empty(items.at(-1)??values(l)[key]?.[0]??'')]:items.slice(0,-1);
          $('#trData').value=JSON.stringify({...doc,[key]:next},null,2);
          easyFields(l);
          $('#trNote').textContent='条目数量已变，请检查下方事件序号或重新按句分配。';
        } catch(e) {toast(e.message,true);}
      };
      [true,false].forEach(add=>{
        const b=document.createElement('button');
        b.type='button';b.className='btn sm';b.disabled=!add && source[key].length<=1;
        b.textContent=add?'添加条目':'移除末项';b.onclick=()=>change(add);
        actions.append(b);
      });
      host.append(actions);
    }
  }

  function motionForm(D,c) {
    const tr=D.tracks;
    const layouts=LIB.layouts.filter(l=>l.capabilities && (l.name!=='vertical-frame'||l.name===c.layout));
    const catalog=layouts.map(l=>[l.name,(l.capabilities.events.length?'随讲解 · ':'')+l.label+'  /  '+l.name]);
    const first=c.layout||'boil-list';
    const order=new Map(tr.lines.map((row,i)=>[row.id,i]));
    const pages=tr.motion_shots.filter(s=>!s.resume&&!s.legacy&&s.id!==c.id&&layouts.find(l=>l.name===s.layout)?.capabilities.resume);
    const resume=()=>pages.find(s=>s.id===$('#trResume').value);
    const earlier=()=>tr.motion_shots.filter(s=>resume() && (s.id===resume().id||s.resume===resume().id)
       && s.id!==c.id && order.get(s.to)<$('#trStart').selectedIndex).sort((a,b)=>order.get(a.from)-order.get(b.from));
    const previousCount=()=>Math.max(0,...earlier().flatMap(s=>(s.events||[]).filter(e=>e.action==='reveal').map(e=>e.index)));
    const targets=[['','不绑定'],...(D.project.mode==='tts'?[]:D.project.mode==='screencast'?[['screen','主录屏']]:[['aroll','主口播录像']]),
      ...['materials','screen_shots','aroll_shots'].flatMap(k=>tr[k].filter(x=>x.mode!=='hidden').map(x=>[x.id,x.id+' '+label(x)+' '+x.from+'–'+x.to]))];
    const body=$('#trBody'), range=$('#trStart').closest('.tr-grid');
    const workspace=document.createElement('div');
    workspace.className='tr-workspace';
    workspace.innerHTML=`<section class="tr-card tr-settings"><h3>范围与版式</h3></section>
      <div class="tr-content">
        <section class="tr-card tr-copy"><h3>版式内容</h3>
          <div id="trEasy" class="tr-grid"></div>
          <details><summary>高级编辑 · 版式内容 JSON</summary><textarea rows="6" aria-label="版式内容 JSON" id="trData" spellcheck="false"></textarea></details>
        </section>
        <section class="tr-card" id="trCueBox"><div class="tr-tools"><h3>页内事件</h3>
          <button class="btn sm" type="button" id="trAuto">按句分配</button><button class="btn sm" type="button" id="trEventAdd">添加事件</button>
        </div><p id="trNote"></p><div id="trEvents"></div></section>
      </div>`;
    body.closest('.mbox').classList.add('tr-motion');
    range.before(workspace);
    const settings=$('.tr-settings',workspace);
    settings.append(range,body);
    const notice=$('.tr-notice',workspace.closest('form'));
    if(notice) settings.append(notice);
    body.innerHTML='<div class="tr-wide">'+select('trResume','讲解页面',[],'')+'</div>'+field('trSearch','筛选版式','','placeholder="输入名称或随讲解"')+select('trLayout','动效版式',catalog,first)+
      select('trLayer','动效层',[1,2,3,4].map(n=>[n,'第 '+n+' 层']),c.layer)+select('trStyle','风格',[['','沿用全片风格'],...LIB.styles.map(s=>[s.name,s.label])],c.style)+
      '<label>合成方式<select id="trMode"></select></label>'+select('trTarget','绑定画面',targets,c.target)+
      corner(c.corner)+'<p class="tr-wide" id="trPageInfo"></p>';
    const meta=()=>layouts.find(l=>l.name===$('#trLayout').value);
    function rowsFor(cap, data) {
      const rows=data?.[cap.items]||cap.parts;
      if(typeof rows!=='string') return rows;
      try {return JSON.parse(rows)}
      catch {return []}
    }
    function append(e={}) {
      const cap=meta().capabilities, anno=meta().name==='screen-annotate';
      const prev=$$('.tr-event').length;
      const timing=D.assembly?'触发片段':'触发句';
      const ids=tr.lines.map(l=>l.id);
      const past=earlier().flatMap(s=>s.events||[]);
      const current=$$('.tr-event').map(row=>({
        action:$('[name=action]',row).value,index:Number($('[name=index]',row)?.value)
      }));
      const shown=Math.max(previousCount(),...current.filter(x=>x.action==='reveal').map(x=>x.index));
      const count=rowsFor(cap,resume()?.data).length;
      const focus=resume()&&cap.events.includes('focus')&&(!shown||shown>=count);
      const last=current.at(-1)||past.at(-1);
      const index=focus?(last?.index||0)%count+1:shown+1;
      const at=e.at||ids[Math.min(ids.indexOf($('#trStart').value)+prev,ids.indexOf($('#trEnd').value))];
      const opt=(key,label,value,attrs='')=>`<label>${label}<input name="${key}" value="${esc(value)}" ${attrs}></label>`;
      const numeric=(key,label,v)=>opt(key,label,v,'type="number" min="0" step="any"');
      const extra=anno?opt('label','标注',e.label||'')+['x','y','w','h'].map((k,i)=>numeric(k,['左 %','上 %','宽 %','高 %'][i],e[k]??[30,36,40,18][i])).join('')+numeric('duration','秒数',e.duration??''):
        numeric('index','条目序号',e.index??index);
      const el=document.createElement('div');
      el.className='tr-event';
      el.innerHTML=`<label>${timing}<select name="at">${choices(D.assembly?tr.lines.map((r,i)=>[r.id,(i+1)+' · '+r.text]):lineOptions(tr.lines),at)}</select></label><label>动作<select name="action">${choices(cap.events.map(a=>[a,a==='focus'?({'lesson-board':'切换正文','transfer-board':'移动对象','evidence-focus':'提取数据'}[meta().name]||actions[a]):actions[a]]),e.action||(focus?'focus':cap.events[0]))}</select></label>${opt('word','触发词（可选）',e.word||'')}${D.assembly?numeric('offset','片内秒数',e.offset??0):''}${extra}<button type="button" class="btn sm" aria-label="移除事件">×</button>`;
      $('button',el).onclick=()=>el.remove();
      $('#trEvents').append(el);
    }
    let cornerChosen=!!c.corner;
    $('#trCorner').onchange=()=>{cornerChosen=true};
    function mode() {
      const m=$('#trMode').value;
      $('#trTarget').disabled=m==='full'||D.assembly===true;
      $('#trTarget').parentElement.hidden=D.assembly===true;
      const rail=m==='overlay'&&meta().name==='lesson-board';
      $('#trCorner').parentElement.hidden=m!=='inset'&&!rail;
      $('#trCorner').querySelector('[value="bc"]').disabled=rail;
      if(rail&&(!cornerChosen||$('#trCorner').value==='bc')) $('#trCorner').value='tl';
      $('#trPageInfo').textContent=[resume()?'接续 '+resume().id+'，内容和风格在首镜头修改。'+(previousCount()?'此前已展开 '+previousCount()+' 项。':'沿用原页进度。'):'',
        rail?'录屏上显示步骤导航，竖屏只显示当前步骤。':''].join('');
    }
    function reset(initial) {
      const parent=resume();
      if(parent){
        $('#trLayout').innerHTML=choices(catalog,parent.layout);
        $('#trSearch').value='';
      }
      const l=meta(), cap=l.capabilities;
      for(const id of ['#trLayout','#trSearch','#trStyle']) $(id).disabled=!!parent;
      $('#trStyle').value=parent?.style||(!parent?c.style:'')||'';
      $('#trMode').innerHTML=choices(cap.modes.map(k=>[k,modes[k]]),initial?c.mode:'');
      $('#trData').value=JSON.stringify(parent?.data||(initial&&c.data?c.data:values(l)),null,2);
      $('.tr-copy',workspace).hidden=!!parent||l.name==='screen-annotate';
      $('#trEasy').hidden=!!parent;
      easyFields(l);
      $('#trEvents').replaceChildren();
      $('#trCueBox').hidden=!cap.events.length;
      const count=rowsFor(cap,parent?.data).length;
      const hold=parent&&!cap.events.includes('focus')&&(!previousCount()||previousCount()>=count);
      $('#trAuto').hidden=!cap.events.includes('reveal')||hold;
      $('#trEventAdd').hidden=!!hold;
      $('#trNote').textContent=(cap.parts.length?cap.parts.join(' → '):cap.items?'条目取自 '+cap.items+'，序号从 1 开始':'坐标相对于成片画布，未填秒数时保持至下一个事件或片段结尾')+'。触发词留空或未匹配时从句首开始。';
      if(['lesson-board','transfer-board','evidence-focus'].includes(l.name)){
        $('#trNote').textContent='逐项出现会同步移焦。只用聚焦类动作会从一开始显示全部条目。序号从 1 开始，填 0 取消聚焦。';
      }
      if(D.assembly) $('#trNote').textContent+=' 从片段开头计算秒数，填触发词时请设为 0。';
      if(hold) $('#trNote').textContent='当前镜头沿用原页进度。可在首镜头调整逐项出现的范围。';
      if(initial) (c.events||[]).forEach(append);
      mode();
    }
    $('#trData').onchange=()=>{ try {easyFields(meta());} catch(e) {toast(e.message,true);} };
    function available(ref){
      const prior=pages.filter(s=>order.get(s.to)<$('#trStart').selectedIndex||s.id===ref);
      $('#trResume').innerHTML=choices([['','独立页面'],...prior.map(s=>[s.id,'接续前页 · '+(s.data?.title||label(s))+' · '+s.from+'–'+s.to+' · '+s.id])],ref);
      $('#trResume').closest('div').hidden=!prior.length;
    }
    available(c.resume);
    $('#trStart').addEventListener('change',()=>{available($('#trResume').value);mode()});
    $('#trResume').onchange=()=>{
      const snapshot=readData();
      reset(false);
      if(!resume()){
        $('#trData').value=JSON.stringify(snapshot,null,2);
        easyFields(meta());
      }
    };
    $('#trLayout').onchange=()=>reset(false);
    $('#trSearch').oninput=e=>{
      const query=e.target.value.toLowerCase().trim();
      const found=catalog.filter(([,v])=>v.toLowerCase().includes(query));
      const current=$('#trLayout').value;
      $('#trLayout').innerHTML=choices(found.some(([k])=>k===current)?found:[...catalog.filter(([k])=>k===current),...found],current);
    };
    $('#trMode').onchange=mode;
    $('#trEventAdd').onclick=()=>append();
    $('#trAuto').onclick=()=>{
      try {
        const cap=meta().capabilities, items=rowsFor(cap,readData());
        if(!Array.isArray(items)||!items.length) throw Error('请先填写 '+cap.items+' 数组');
        const ids=tr.lines.map(l=>l.id), a=ids.indexOf($('#trStart').value), b=ids.indexOf($('#trEnd').value);
        if(b<a) throw Error('请先调整片段范围');
        $('#trEvents').replaceChildren();
        const shown=previousCount();
        const focusOnly=resume()&&cap.events.includes('focus')&&(shown===0||shown===items.length);
        const rest=focusOnly?items:items.slice(shown);
        rest.forEach((_,i)=>append({at:ids[a+Math.round(i*(b-a)/Math.max(1,rest.length-1))],
          action:focusOnly?'focus':'reveal',index:(focusOnly?0:shown)+i+1}));
      } catch(e) {toast(e.message,true);}
    };
    reset(true);
  }
  function getMotion() {
    const events=$$('.tr-event').map(el=>Object.fromEntries($$('[name]',el).filter(n=>n.value!=='').map(n=>[n.name,n.type==='number'?Number(n.value):n.value.trim()])));
    const mode=$('#trMode').value;
    const resume=$('#trResume').value,layout=$('#trLayout').value;
    const placed=mode==='inset'||(layout==='lesson-board'&&mode==='overlay');
    return {layout,layer:Number($('#trLayer').value),mode,events,
      ...(resume?{resume}:{data:readData(),style:$('#trStyle').value}),
      ...(placed?{corner:$('#trCorner').value}:{}),...(mode==='full'?{}:{target:$('#trTarget').value})};
  }
  function bind(pid,D,TL,running) {
    const tr=D.tracks, path='/api/projects/'+encodeURIComponent(pid);
    if (running) return;
    if ($('#trAiPick')) $('#trAiPick').onchange=async e=>{
      const box=e.target, enabled=box.checked;
      box.disabled=true;
      try {
        if(enabled) {
          const route=(await api('/api/ai/config')).routes.asset_pick;
          if(route.issue||!route.provider)throw Error('请先到常用设置的看图与审片中配置看候选帧挑素材');
          if(!(await api('/api/media/config')).ai_pick)throw Error('请先在素材站设置中选择 AI 看预览帧');
          if(!await odConfirm('启用看帧挑素材？','生成时将向看图模型发送素材站的预览帧和相关口播文字。','启用挑选',
              {note:'可能消耗所选连接的额度，按量 API 可能产生费用。'})){
            box.checked=false;return;
          }
        }
        await api(path+'/update',{track_ai_pick:enabled});
        await renderProject();
      } catch(err){box.checked=!enabled;toast(err.message,true);}
      finally{box.disabled=false;}
    };
    if ($('#trBuild')) $('#trBuild').onclick=async()=>{
      try {
        const r=await api(path+'/run',{stages:['align','layouts','broll','timeline','preview']});
        if (!r.ok) throw Error(r.msg);
        await renderProject();
      } catch(e) {toast(e.message,true);}
    };
    if (!enabled(D)) return;
    const axis=positions(tr,TL), opts=lineOptions(tr.lines);
    async function submit(body,dialog) {
      try {
        await api(path+'/tracks',{...body,revision:tr.revision});
        const form=dialog && $('#trForm');
        LAST='';
        await renderProject();
        if(form && form.isConnected) closeModal();
        toast('已保存。点击「生成预览」查看新画面');
      } catch(e) {
        if(dialog && $('#trError')) $('#trError').textContent=e.message;
        else {toast(e.message,true); await renderProject();}
      }
    }
    function editor(lane,c,layer,source,at) {
      const m=lane==='motion_shots';
      const slot=c?null:TimelineUI.freeSlot(axis.map(a=>a.id),tr[lane],layer,at,m);
      if(!c&&!slot) return toast(m?'四层动效都已排满，请调整已有片段的范围':'此处已有片段，请点击片段编辑或调整范围');
      const start=slot?axis[slot.index].id:c.from;
      const initial=c||{source,layer:slot.layer,from:start,to:start};
      const box=modal(`<form id="trForm"><header><h2>${c?'编辑':'新增'}${names[lane]}</h2><span>${esc(c?.id)}</span><button type="button" class="btn sm" id="trClose">关闭</button></header>
        <div class="tr-grid">${select('trStart','起始句',opts,initial.from)}${select('trEnd','结束句（含）',opts,initial.to)}</div>
        <div class="tr-grid" id="trBody"></div>
        <p class="tr-notice">${tr.active?'只更新当前项目。':D.script?'首次保存将备份本项目导演稿并启用独立轨道。':'首次保存将用粗剪后的转写创建项目导演稿。'}${c?.legacy&&m?'保存会用所选版式替换原自定义动效。':''}</p>
        <p id="trError" role="alert"></p><footer>${c?'<button type="button" class="btn sm" id="trDelete">删除片段</button>':''}<button class="btn primary" id="trSave">保存片段</button></footer></form>`);
      box.classList.add('tr-box');
      if (m) motionForm(D,initial);
      else {
        $('#trBody').innerHTML=mediaForm(D,lane,initial);
        const refresh=()=>{
          const src=$('#trSource').value;
          for(const el of $$('#trQuery,#trNeed')) el.parentElement.hidden=!!src;
          $('#trOffset').parentElement.hidden=!src||image.test(src);
          if ($('#trCorner')) $('#trCorner').parentElement.hidden=$('#trMode').value!=='pip';
        };
        $('#trBody').onchange=refresh;
        refresh();
      }
      $('#trStart').onchange=()=>{if($('#trEnd').selectedIndex<$('#trStart').selectedIndex) $('#trEnd').value=$('#trStart').value;};
      $('#trClose').onclick=closeModal;
      if(c) $('#trDelete').onclick=async()=>{
        if(!await odConfirm(`删除${names[lane]}片段？`,`将从时间线移除「${label(c)}」（${c.from} 至 ${c.to}）。原始素材会保留。`,
          '删除片段',{danger:true}))return;
        submit({act:'delete',id:c.id},true);
      };
      $('#trForm').onsubmit=async e=>{
        e.preventDefault();
        try {
          const data=m?getMotion():getMedia(lane,initial);
          const id=c?.id||({motion_shots:'S',materials:'M',aroll_shots:'A',screen_shots:'R'}[lane]+Date.now().toString(36));
          const clip={...data,id,from:$('#trStart').value,to:$('#trEnd').value};
          $('#trSave').disabled=true;
          await submit({act:'save',track:lane,clip},true);
        } catch(err) {$('#trError').textContent=err.message;}
        finally { if ($('#trSave')) $('#trSave').disabled=false; }
      };
    }
    $$('.tr-row').forEach(row=>{
      const lane=row.dataset.trLane, depth=Number(row.dataset.depth), strip=$('.tl-lane',row);
      const at=x=>{
        const rect=strip.getBoundingClientRect();
        const p=(x-rect.left)*100/rect.width;
        return Math.max(0,axis.findLastIndex(a=>a.start<=p));
      };
      TimelineUI.bindAdd(row,x=>editor(lane,null,depth,'',x===undefined?undefined:axis[at(x)].id));
      if(lane!=='motion_shots'){
        strip.ondragover=e=>e.preventDefault();
        strip.ondrop=e=>{
          e.preventDefault();e.stopPropagation();
          const file=e.dataTransfer.getData('text/plain');
          if(!D.files.raw.includes(file)||!(video.test(file)||lane==='materials'&&image.test(file))) return toast('请选择可用的素材池文件',true);
          const c=tr[lane].find(x=>x.id===e.target.closest('.tr-clip')?.dataset.clipid);
          editor(lane,c ? {...c,source:file} : null,depth,file,axis[at(e.clientX)].id);
        };
      }
      $$('.tr-clip',row).forEach(el=>{
        const c=tr[lane].find(x=>x.id===el.dataset.clipid);
        let moved=false;
        el.onclick=e=>{ e.stopPropagation(); if(!moved||!e.detail) editor(lane,c,depth); moved=false; };
        el.onpointerdown=e=>{
          if(e.button!==0) return;
          moved=false;
          const edge=e.target.dataset.edge, start=e.clientX, a=axis.findIndex(x=>x.id===c.from), b=axis.findIndex(x=>x.id===c.to), origin=at(start);
          let left=a,right=b;
          el.setPointerCapture(e.pointerId);
          el.onpointermove=ev=>{
            if(!moved&&Math.abs(ev.clientX-start)<5) return;
            moved=true;
            const i=at(ev.clientX);
            if(edge==='from') left=Math.min(b,i);
            else if(edge==='to') right=Math.max(a,i);
            else {left=Math.min(axis.length-1-b+a,Math.max(0,a+i-origin));right=left+b-a;}
            el.style.left=axis[left].start+'%';
            el.style.width=axis[right].end-axis[left].start+'%';
            $('b',el).textContent=axis[left].id+'–'+axis[right].id;
          };
          el.onpointercancel=()=>renderProject();
          el.onpointerup=()=>{
            el.onpointermove=null;
            if(!moved) return;
            if(left===a&&right===b) {renderProject();return;}
            const from=axis[left].id, to=axis[right].id;
            submit(edge?{act:'save',track:lane,clip:{...c,from,to}}:{act:'move',id:c.id,from});
          };
        };
      });
    });
  }
  return {rows,bind,enabled,picker,preview,motionForm,getMotion};
})();
