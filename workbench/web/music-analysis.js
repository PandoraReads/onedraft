// Source analysis stays on the local server. UI coordinates use the current edit clock.
const MusicUI=(()=>{
  const send=(act,data={})=>api('/api/music-analysis',{act,...data});
  const pref=(key,fallback)=>{try{return localStorage.getItem('od-music-'+key)??fallback}catch{return fallback}};
  const save=(key,v)=>{try{localStorage.setItem('od-music-'+key,v)}catch{}};
  const maps=new WeakMap();
  const active=()=>maps.get(document.querySelector('#projectDetail .od-beat-row'));
  const enabled=()=>pref('snap','0')==='1';
  const closest=(values,t,limit)=>values.reduce((best,v)=>Math.abs(t-v)<Math.abs(t-best)?v:best,t+limit+.00001);
  const mb=bytes=>(bytes/1048576).toFixed(2)+' MB';

  async function settings(box,act='status'){
    try{
      const info=await send(act);
      if(!box.isConnected)return;
      box.innerHTML=`<div><small>本地音乐分析</small><b>Beat This! <span>small0 · ${mb(info.bytes)}</span></b>
          <small>${info.enabled?'本机识别节拍和小节首拍':info.available?'使用基础节拍分析':'本地模型不可用，使用基础节拍分析'} · 缓存 ${mb(info.cache)}</small></div>
        <button class="btn sm" type="button" data-mode ${info.available?'':'disabled'}>${info.enabled?'停用模型':'启用模型'}</button>
        <button class="btn sm" type="button" data-clear ${info.cache?'':'disabled'}>清理缓存</button>`;
      $('[data-mode]',box).onclick=()=>settings(box,info.enabled?'disable':'enable');
      $('[data-clear]',box).onclick=()=>settings(box,'clear');
    }catch(e){box.textContent=e.message}
  }

  function row(show){
    if(!show)return '';
    return `<div class="tl-row od-beat-row">
      ${TimelineUI.label('music','节拍','<button type="button" class="od-beat-toggle" aria-label="显示或隐藏节拍"></button>')}
      <div class="tl-lane"><div class="od-beat-map"></div></div></div>`;
  }

  function paint(box,data,total){
    const bar=$('.od-beat-map',box);
    const pct=t=>Math.max(0,Math.min(100,t/total*100));
    const shown=pref('show','1')==='1';
    const toggle=$('.od-beat-toggle',box);
    toggle.textContent=shown?'隐藏':'显示';
    toggle.setAttribute('aria-pressed',String(shown));
    const levels={'高能':3,'推进':2,'铺垫':1,'收束':1};
    const down=new Set(data.downbeats||[]);
    const sections=(data.sections||[]).slice(0,500).map(s=>
      `<span class="od-energy e${levels[s.label]||0}" title="${esc(s.role||s.label)} · ${s.start.toFixed(2)}–${s.end.toFixed(2)} 秒"
       style="left:${pct(s.start)}%;width:${pct(s.end)-pct(s.start)}%">${esc(s.label)}</span>`).join('');
    // One scalable path per class keeps long tracks responsive.
    function marks(bars){
      const points=(data.beats||[]).filter(t=>down.has(t)===bars);
      const stride=Math.ceil(points.length/3000)||1;
      const d=points.filter((_,i)=>i%stride===0).map(t=>'M'+(pct(t)*100).toFixed(2)+' 30v-'+(bars?20:8)).join('');
      return `<path vector-effect="non-scaling-stroke" d="${d}" stroke="${bars?'#ea8037':'#469796'}" stroke-width="${bars?1.8:1}"/>`;
    }
    const title=data.bpm?data.bpm+' BPM':data.beats?.length?'实测节拍':data.sections?.length?'无稳定拍点':'无可用配乐';
    bar.innerHTML=`${shown?sections+'<svg preserveAspectRatio="none" viewBox="0 0 10000 30">'+marks(false)+marks(true)+'</svg>':''}
      <div class="od-beat-controls">
        <span title="${esc(data.engine||'本地分析')} · 橙色长线为小节首拍">${esc(title)}</span>
        <button type="button" data-snap aria-pressed="${enabled()}" title="拖动时仅吸附附近可编辑的剪点，口播与字幕不变">吸附${enabled()?'开':'关'}</button>
        <button type="button" data-retry>重新分析</button>
      </div>`;
    $('[data-snap]',box).onclick=()=>{save('snap',enabled()?'0':'1');paint(box,data,total)};
    toggle.onclick=()=>{save('show',shown?'0':'1');paint(box,data,total)};
  }

  function bind(root,pid,duration,footage){
    const box=$('.od-beat-row',root);
    const pick=$('#odPickMusic',root);
    if(pick)pick.onclick=async()=>{
      pick.disabled=true;
      const old=pick.textContent;
      pick.textContent='选曲中';
      try{
        const res=await send('pick',{pid,duration});
        if(!pick.isConnected)return;
        const select=$('select[data-k="bgm"]',root);
        if(![...select.options].some(o=>o.value===res.name))throw Error('请刷新素材库后再选曲');
        select.value=res.name;
        select.dispatchEvent(new Event('change',{bubbles:true}));
      }catch(e){toast(e.message,true)}
      finally{pick.disabled=false;pick.textContent=old}
    };
    if(!box||duration<=0)return;
    const load=async force=>{
      const bar=$('.od-beat-map',box);
      bar.textContent='正在本地分析配乐…';
      maps.delete(box);
      try{
        const data=await send(force?'reanalyze':'map',{pid,duration,footage});
        if(!box.isConnected)return;
        maps.set(box,data);
        paint(box,data,duration);
      }catch(e){
        if(!box.isConnected)return;
        paint(box,{},duration);
        $('.od-beat-controls span',box).title=e.message;
        if(force)toast(e.message,true);
      }

    };
    box.addEventListener('click',e=>{if(e.target.closest('[data-retry]'))load(true)});
    load(false);
  }

  function library(root){
    $$('[data-music-info]',root).forEach(el=>el.onclick=async()=>{
      el.disabled=true;
      el.textContent='分析中';
      try{
        const data=await send('library',{id:el.dataset.musicInfo});
        el.textContent=(data.bpm?data.bpm+' BPM':'无稳定拍点')+' · '+data.sections.length+' 段';
        el.title=data.engine+' · '+data.sections.map(s=>s.label).join(' → ');
      }catch(e){el.textContent='分析节奏';toast(e.message,true)}
      finally{el.disabled=false}
    });
  }

  function nearest(t,limit){
    const data=active();
    if(!enabled()||!data?.beats?.length)return t;
    const point=closest(data.beats,t,limit);
    return Math.abs(t-point)<=limit?point:t;
  }
  function line(p,axis,total){
    if(!enabled()||!total)return p;
    const time=p*total/100,hit=nearest(time,.16);
    if(hit===time&&!active()?.beats?.includes(time))return p;
    const at=closest(axis.map(a=>a.start*total/100),hit,.16);
    return Math.abs(at-hit)<=.16?at/total*100+.000001:p;
  }
  function snapClips(clips,index,doc,files){
    if(!enabled()||!active()?.beats?.length||index<1||doc.motions?.length)return clips;
    const pair=clips.slice(index-1,index+1);
    const protectedClip=c=>c.locks?.length||c.caption||c.voice||c.lines?.length||c.transition||
      c.basis!=='scene'||(files[c.source]?.audio&&c.volume!==0);
    if(pair.length!==2||pair.some(protectedClip)||doc.sounds?.some(s=>s.anchor===pair[1].id))return clips;
    const frames=c=>Math.round((c.out-c.in)*30/(c.speed||1));
    const cut=clips.slice(0,index).reduce((n,c)=>n+frames(c),0);
    const delta=Math.round(nearest(cut/30,.16)*30)-cut;
    if(!delta||pair.some(c=>frames(c)<Math.max(26,Math.abs(delta)*10)))return clips;
    const speeds=pair.map((c,i)=>(c.out-c.in)*30/(frames(c)+(i?-delta:delta)));
    if(speeds.some(s=>s<.25||s>5))return clips;
    return clips.map((c,i)=>i===index||i===index-1?{...c,speed:speeds[i-index+1]}:c);
  }
  return {settings,row,bind,library,line,snapClips};
})();
