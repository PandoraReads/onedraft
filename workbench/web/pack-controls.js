const PackControls = (() => {
  const tones = {
    vlog:'#32785d',tutorial:'#295fbb',explain:'#99552b',night:'#65589e',focus:'#126e96',
    column:'#216052',weekend:'#b45136',practice:'#167158',shapes:'#394b9c',sandbox:'#37748b',
    console:'#066b70',verdict:'#8c5708',dispatch:'#b34339',story:'#985926',peach:'#b14e50',
    watercolor:'#44669e',swiss:'#c23129',glass:'#7856a8',variety:'#a7550b',typewriter:'#755627',
    none:'#596277'
  };
  function tone(k) {
    const key = k.id.replace(/^od-/,'');
    return Object.hasOwn(tones,key)?tones[key]:'#4b6377';
  }
  function title(state) {
    const opts=LIB.title_opts||{}, preset=opts.presets?.[state.T.preset] || {};
    const change=state.over.titles||{};
    const size = state.landscape ? Math.round((preset.size||16)*7.5)/10 : preset.size||16;
    const anim = (key,name) => {
      const current=change[key] || '';
      const base=state.defaultTitles[key] || (key==='anim_in'?preset.intro:'') || '无';
      const options=[...new Set([...(opts[key]||[]),current])].filter(v=>v && v!=='none');
      const entries=[['','默认 · '+base],['none','无动画'],...options.map(v=>[v,v])];
      return `<label>${name}<select data-title="${key}">${entries.map(([v,t])=>`<option value="${esc(v)}" ${v===current?'selected':''}>${esc(t)}</option>`).join('')}</select></label>`;
    };
    return `<div class="ps-title-fields">
      <label>字号<input type="number" min="3" max="40" step="0.5" placeholder="${esc(state.defaultTitles.size||size)}" data-title="size" value="${esc(change.size??'')}"></label>
      ${anim('anim_in','入场')}${anim('anim_loop','循环')}${anim('anim_out','出场')}
    </div>`;
  }
  function bind(p,up) {
    $$('[data-title]').forEach(field=>field.onchange=async()=>{
      const key=field.dataset.title, value=field.value;
      const {titles={},...rest}=p.pkg_over||{};
      if (!field.checkValidity()) {
        field.value=titles[key]??'';
        return toast('标题字号可设为 3 到 40，支持半号',true);
      }
      const {[key]:before,...keep}=titles;
      const result=value ? {...keep,[key]:key==='size'?Number(value):value} : keep;
      try { await up({pkg_over:Object.keys(result).length?{...rest,titles:result}:rest}); }
      catch(error) {field.value=before??'';toast(error.message,true);}
    });
  }
  return {tone,title,bind};
})();
