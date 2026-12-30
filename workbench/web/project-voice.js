const ProjectVoice = (() => {
  function controls(p, config, voices, running) {
    const name=id=>voices.find(v=>v.id===id)?.name||id;
    const defaults=config.default_voice?'（'+esc(name(config.default_voice))+'）':'';
    const bound=!!p.voice_audio;
    const own=bound?'<option value="__bound_file__" disabled selected>音频文件 · '+esc(p.voice_audio)+'</option>':'';
    const choices=p.voice&&!voices.some(v=>v.id===p.voice)?[{id:p.voice},...voices]:voices;
    const options=choices.map(v=>'<option value="'+esc(v.id)+'" '+(!bound&&v.id===p.voice?'selected':'')+'>'+esc(v.name||v.id)+'</option>');
    const rate=Number(p.voice_speed||1);
    const rates=[...new Set([0.9,1,1.1,1.2,rate])].sort((a,b)=>a-b);
    const speeds=rates.map(x=>'<option value="'+x+'" '+(rate===x?'selected':'')+'>'+(x===1?'正常':x+' 倍')+'</option>');
    const note=p.voice_note?'<small class="psdef">'+esc(p.voice_note)+'</small>':'';
    return '<label class="f">配音音色<select data-k="voice" '+(running?'disabled':'')+'>'+own+
      '<option value="">用设置里的默认音色'+defaults+'</option>'+options.join('')+'</select></label>'+
      '<label class="f">语速<select data-k="voice_speed" '+(bound||running?'disabled':'')+'>'+
      (bound?'<option>跟随音频</option>':speeds.join(''))+'</select></label>'+note;
  }

  async function change(pid,p,select,provider) {
    const key=select.dataset.k, value=select.value;
    const unbind=!!p.voice_audio&&(key==='voice'||(key==='voice_audio'&&!value));
    const controls=$$('select[data-k="voice"],select[data-k="voice_audio"],select[data-k="voice_speed"],#trBuild,#runAll').filter(el=>!el.disabled);
    controls.forEach(el=>el.disabled=true);
    try {
      if (unbind) {
        const label=key==='voice'?select.selectedOptions[0].textContent:(p.voice||'默认音色');
        if(!await odConfirm('切换到配音服务？','下一次生成预览或一键剪辑将使用 '+provider+' 的「'+label+
          '」，可能产生费用。原音频「'+p.voice_audio+'」会保留在素材池。','切换音色')) return;
      }
      const payload={ [key]:key==='voice_speed'?Number(value):value,...(unbind?{voice_audio:''}:{}) };
      await api('/api/projects/'+encodeURIComponent(pid)+'/update',payload);
      toast('配音已更新，点击「生成预览」重新对齐字幕和画面');
    } catch(e) {
      toast(e.message,true);
    } finally {
      if(state.pid===pid) {
        LAST='';
        await renderProject();
      }
      controls.forEach(el=>el.disabled=false);
    }
  }
  return {controls,change};
})();
