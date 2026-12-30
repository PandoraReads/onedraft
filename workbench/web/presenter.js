// The preview shares its keyframe points and parameter ranges with the exporter.
const Presenter = (() => {
  const enter = {rise:'轻盈上浮', slide:'侧向滑入', drop:'轻落回弹', zoom:'渐近放大', pop:'弹性入场', fade:'渐显', none:'无'};
  const exit = {sink:'轻轻下沉', slide:'侧向滑出', shrink:'缩小离场', fade:'渐隐', none:'无'};
  const shapes = {roundrect:'圆角矩形',circle:'圆形'};
  const canvas = p => ({'9x16':[1080,1920],'3x4':[1080,1440],'1x1':[1080,1080]})[p.aspect] || [1920,1080];
  const auto = p => ['talking','rework'].includes(p.mode);
  const modified = p => !!p.pkg_over?.pip || (auto(p) && !!p.pip_on_broll_forced);
  function defaults(p,pk) {
    const [w,h] = canvas(p), preset = pk.pip || {};
    const cfg = {...LIB.presenter.defaults,...preset};
    return {...cfg,corner:h>w ? preset.portrait_corner || cfg.corner : cfg.corner,
      size_px:preset.size_px ?? (h>w ? 420 : 360)};
  }
  function launcher(p,pk) {
    if (!LIB.presenter || p.mode === 'footage') return '';
    const cfg = {...defaults(p,pk),...p.pkg_over?.pip};
    const off = auto(p) && (p.pip_on_broll===false || (!p.pip_on_broll_forced && cfg.on_broll===false));
    const text = off ? '自动显示已关' : shapes[cfg.shape]+' · '+(cfg.anim_in==='none'?'无入场':enter[cfg.anim_in]);
    return `<button type="button" class="pip-launch${modified(p)?' modified':''}" data-presenter>
      <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="3"/><rect x="12" y="10" width="7" height="7" rx="2" fill="currentColor" stroke="none"/></svg>
      <b>口播小窗</b><span>${esc(text)}</span><strong>${modified(p)?'已调整':'调整'} ›</strong></button>`;
  }
  function select(name,label,map) {
    return `<label><span>${label}</span><select name="${name}">${Object.entries(map).map(([v,t])=>`<option value="${v}">${t}</option>`).join('')}</select></label>`;
  }
  function slider(name,label,unit='px',color='') {
    const [lo,hi] = LIB.presenter.limits[name];
    const swatch = color ? `<input type="color" name="${color}" aria-label="${label}颜色">` : '';
    return `<div class="pip-slider"><label for="pip-${name}">${label}<output data-unit="${unit}"></output></label>
      <div>${swatch}<input type="range" name="${name}" id="pip-${name}" min="${lo}" max="${hi}" step="1"></div></div>`;
  }
  function markup(p,pk,cfg) {
    const [w,h] = canvas(p);
    const anchors = {tl:'左上',tc:'上方居中',tr:'右上',bl:'左下',bc:'下方居中',...(h<=w || cfg.corner==='br'?{br:'右下'}:{})};
    const visibility = auto(p) ? select('visibility','动效与素材上的小窗',{
      inherit:`跟随包装（${pk.pip?.on_broll===false?'隐藏':'显示'}）`,show:'自动显示',hide:'关闭自动显示'
    }) : `<small>${p.mode==='tts'?'为口播画面轨道指定出镜视频后生效':'绑定摄像头视频后生效'}</small>`;
    return `<section id="pipEditor" aria-labelledby="pipHeading">
      <header><h2 id="pipHeading">口播小窗</h2><span>${esc(pk.name || '当前包装')}</span>
        <button type="button" class="btn ghost sm" id="pipReset">恢复包装默认</button></header>
      <div class="pip-grid">
        <div class="pip-sample">
          <div class="pip-cap"><b>效果示例</b><span>${w} × ${h}</span></div>
          <div class="pip-screen"><div id="pipStage" style="aspect-ratio:${w}/${h};max-width:${Math.round(350*w/h)}px">
            <div class="pip-paper"><small>01　/　讲解</small><b>把重点<br>讲清楚</b><i></i></div>
            <div id="pipHost"></div>
          </div></div>
          <button type="button" class="btn sm" id="pipReplay"><svg viewBox="0 0 20 20" width="15" height="15" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true"><path d="M4 7a7 7 0 1 1-.6 5M4 2v5h5"/></svg>重播动画</button>
          <div class="pip-auto">${visibility}</div>
        </div>
        <div class="pip-options">
          <div class="pip-set">${select('corner','默认位置',anchors)}${select('shape','形状',shapes)}
            ${slider('size_px','小窗高度')}${slider('round_corner','圆角','%')}</div>
          <div class="pip-set">${slider('border_px','边框','px','border_color')}${slider('shadow_opacity','阴影','%','shadow_color')}
            ${slider('shadow_blur','阴影模糊')}${slider('shadow_y','阴影偏移')}</div>
          <div class="pip-set">${select('anim_in','入场动画',enter)}${slider('in_ms','入场时长','ms')}
            ${select('anim_out','退场动画',exit)}${slider('out_ms','退场时长','ms')}</div>
        </div>
      </div>
      <footer><small>仅应用到当前项目，单独指定的位置优先。</small>
        <button type="button" id="pipCancel" class="btn">取消</button>
        <button type="button" id="pipSave" class="btn primary">保存设置</button></footer>
    </section>`;
  }

  function preview(host,p,cfg,play) {
    host.getAnimations().forEach(a=>a.cancel());
    const [w,h] = canvas(p);
    host.toggleAttribute('data-left',cfg.corner.endsWith('l'));
    host.toggleAttribute('data-tall',h>w);
    const circle = cfg.shape==='circle', ratio = circle ? 1 : cfg.ratio || .75;
    const height = cfg.size_px, width = height*ratio, m = cfg.margin_px;
    const top = cfg.corner.startsWith('t'), left = cfg.corner.endsWith('l');
    const gap = h>w ? Math.max(m,h*(top ? .09 : .16)) : m;
    const x = cfg.corner.endsWith('c') ? (w-width)/2 : left ? m : w-m-width;
    const y = top ? gap : h-gap-height;
    const viewport = host.classList.contains('pip-portrait') ? 540 : w;
    const px = n=>`${100*n/viewport}cqw`;
    const alpha = Math.round(cfg.shadow_opacity*2.55).toString(16).padStart(2,'0');
    const edge = px(cfg.border_px);
    Object.assign(host.style,{
      left:px(x),top:px(y),width:px(width),height:px(height),
      borderRadius:circle?'50%':px(Math.min(width,height)*cfg.round_corner/200),
      boxShadow:`0 0 0 ${edge} ${cfg.border_color},0 ${px(cfg.shadow_y)} ${px(cfg.shadow_blur)} ${edge} ${cfg.shadow_color}${alpha}`
    });
    if (!play || (cfg.anim_in==='none' && cfg.anim_out==='none')) return;
    const intro = cfg.anim_in==='none'?0:cfg.in_ms, outro = cfg.anim_out==='none'?0:cfg.out_ms;
    const hold = 1150, duration = intro + hold + outro;
    const phase = (points,time,len,reverse) => points.map(([u,dx,dy,s])=>({
      offset:(time+len*u)/duration, opacity:!len ? 1 : reverse ? 1-u : u,
      transform:`translate(${(left?-1:1)*dx*100/ratio}%,${dy*100}%) scale(${s})`
    }));
    host.animate([...phase(LIB.presenter.enter[cfg.anim_in],0,intro,false),
                  ...phase(LIB.presenter.exit[cfg.anim_out],intro+hold,outro,true)],{duration});
  }

  function edit(pid,p,pk,rerender) {
    const base = defaults(p,pk), initial = {...base,...p.pkg_over?.pip};
    const box = modal(markup(p,pk,initial));
    box.classList.add('pip-modal');
    const controls = $$('#pipEditor [name]',box);
    const values = () => Object.fromEntries(controls.map(el=>[el.name,el.type==='range'? Number(el.value):el.value]));
    const refresh = play => {
      const cfg = {...base,...values()};
      const disabled = {round_corner:cfg.shape==='circle',in_ms:cfg.anim_in==='none',out_ms:cfg.anim_out==='none'};
      for (const el of controls.filter(el=>el.type==='range')) {
        el.disabled = !!disabled[el.name];
        const output = $('output',el.closest('.pip-slider'));
        output.textContent = el.disabled ? '—' : el.value+' '+output.dataset.unit;
      }
      preview($('#pipHost',box),p,cfg,play);
    };
    function load(cfg,visibility) {
      for (const el of controls) el.value = el.name==='visibility'?visibility:cfg[el.name];
      refresh(!matchMedia('(prefers-reduced-motion: reduce)').matches);
    }
    controls.forEach(el=>el.oninput = ()=>refresh(el.name.startsWith('anim_')));
    for (const el of controls.filter(e=>['in_ms','out_ms'].includes(e.name))) el.onchange = ()=>refresh(true);
    $('#pipReplay',box).onclick = ()=>refresh(true);
    $('#pipCancel',box).onclick = closeModal;
    $('#pipReset',box).onclick = ()=>load(base,'inherit');
    const save = $('#pipSave',box);
    save.onclick = async () => {
      const {visibility,...style} = values();
      const {pip,...other} = p.pkg_over || {};
      const diff = Object.entries(style).filter(([k,v])=>String(v).toLowerCase()!==String(base[k]).toLowerCase());
      const patch = visibility ? {pip_on_broll:visibility!=='hide',pip_on_broll_forced:visibility!=='inherit'} : {};
      save.disabled = true;
      try {
        await api(`/api/projects/${encodeURIComponent(pid)}/update`,{
          pkg_over:diff.length ? {...other,pip:Object.fromEntries(diff)} : other,...patch
        });
        if (save.isConnected) closeModal();
        rerender();
        toast('已保存小窗设置，重新生成预览后生效');
      } catch(e) { save.disabled = false; toast(e.message,true); }
    };
    load(initial, p.pip_on_broll===false ? 'hide' : p.pip_on_broll_forced ? 'show' : 'inherit');
  }
  function example(pk) {
    if (!LIB.presenter || !pk.pip) return '';
    const c = defaults({aspect:'16x9'},pk);
    return `<button type="button" class="pip-demo" data-pip-example="${esc(pk.id)}">
      <span class="pip-mini"><span class="pip-portrait"></span></span>
      <span><b>小窗试播</b> · ${shapes[c.shape]}${c.on_broll===false?'（默认关闭）':''}
      <br>${enter[c.anim_in]} ${c.in_ms} ms<br>${exit[c.anim_out]} ${c.out_ms} ms</span></button>`;
  }

  function bindExamples(body) {
    $$('[data-pip-example]',body).forEach(button=>{
      const p = {aspect:'16x9'};
      const pk = LIB.packaging.find(pack=>pack.id===button.dataset.pipExample);
      const cfg = {...defaults(p,pk),corner:'tc',margin_px:24};
      const host = $('.pip-portrait',button);
      const details = button.closest('details');
      button.onclick = ()=>preview(host,p,cfg,true);
      details.ontoggle = ()=>preview(host,p,cfg,details.open&&!matchMedia('(prefers-reduced-motion: reduce)').matches);
    });
  }

  function bind(pid,p,pk,rerender) {
    $$('[data-presenter]').forEach(b=>b.onclick=()=>edit(pid,p,pk,rerender));
  }
  return {launcher,bind,modified,example,bindExamples};
})();
