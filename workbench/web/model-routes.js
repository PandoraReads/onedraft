// 选择值由用户编辑，实际调用和预览都由后端解析。
function modelAssignments(host, config) {
  const { providers, groups, routes, routing, usage } = config;
  const entries = Object.entries(routes);
  const groupRows = id => entries.filter(([,t]) => t.group === id);
  const label = pid => {
    const p = providers[pid];
    if (!p) return pid ? '连接不存在 · ' + pid : '未指定';
    const kind = p.kind === 'cli' ? '本地订阅' : p.group === 'coding_plan' ? '套餐' : 'API';
    return [p.name || pid, p.model, kind].filter(Boolean).join(' · ');
  };
  function selector(field, key, title, initial, first, image=false, enabled=false) {
    const list = Object.keys(providers).filter(k => !image || (providers[k].vision && providers[k].kind !== 'cli'));
    const options = [['', first], ...(enabled ? [['@default','开启 · 跟随默认'+(image?'看图':'文本')]] : []),
      ...list.map(k => [k, label(k) + (providers[k].has_key ? '' : '（未就绪）')])];
    const invalid = initial && !options.some(([k]) => k === initial);
    return `<select data-field="${field}" data-id="${key}" aria-label="${esc(title)}">
      ${invalid ? `<option selected value="${esc(initial)}">不可用 · ${esc(label(initial))}</option>` : ''}
      ${options.map(([k,v])=>`<option value="${esc(k)}" ${k===initial?'selected':''}>${esc(v)}</option>`).join('')}</select>`;
  }
  const usageText = key => {
    const u=usage[key];
    if(!u?.calls) return '还未调用';
    const tokens = u.unknown === u.calls ? 'Token 未返回' : `输入 ${u.in} / 输出 ${u.out}${u.unknown?'（部分）':''}`;
    return `${u.calls} 次 · ${tokens}${u.failed?' · 失败 '+u.failed+' 次':''}`;
  };
  const sub = ([id,t]) => {
    const opt = t.group==='optional';
    return `<div class="mr-sub"><div><b>${esc(t.label)}</b><small data-effective="${id}"></small>
      <small>${esc(usageText(id))}</small></div>${selector('tasks',id,t.label,routing.tasks[id]||'',
      opt?'关闭':'跟随'+groups[t.group][0], t.vision,opt)}</div>`;
  };
  function group([id,[name,hint]]) {
    const tasks=groupRows(id), one=tasks.length===1;
    const tag=one?'div':'summary';
    const header=`<${tag} class="mr-line"><div><b>${name}</b> <em data-badge="${id}"></em>
      <small>${hint}</small>${one?`<small>${esc(usageText(tasks[0][0]))}</small>`:''}</div>
      ${selector('groups',id,name,routing.groups[id]||'','跟随默认文本')}</${tag}>`;
    return one?header:`<details>${header}${tasks.map(sub).join('')}
      <div class="mr-unify"><button class="btn sm" data-reset="${id}">全部跟随本组</button></div></details>`;
  }
  const scenarios = {
    '生成完整导演稿':[['director_plan','全文、类型和技能指南'],['','本机筛选候选版式'],['director','规划与候选版式'],['','本机检查导演稿'],['director_repair','检查触发时才执行，最多两轮']],
    '已有原稿整理':[['own_parse','保留原文并断句'],['titles','标题自检触发时执行']],
    '创作文案与发布':[['intake','从首页理解输入时'],['voice','创作口播稿'],['titles','标题不合格或手动重起'],['revise','用户要求改稿时'],['cover','请求封面提示词时'],['publish','生成发布文案时']],
    '重配局部镜头':[['motion','预选版式'],['director_partial','选中片段和相邻镜头']],
    '自由 HTML 动效':[['motion_html','生成动画代码'],['','本机逐帧渲染'],['motion_check','项目允许时发送三帧，可能重做和复检']],
    '字幕精修与翻译':[['captions_polish','120 条待处理字幕分 2 批'],['caption_translate','120 条待翻译字幕分 3 批']],
    '重剪与空镜规划':[['rework','按原片转写与要求决定取舍'],['broll_plan','需要时选择插入空镜的位置']],
    '素材与录屏':[['source_vision','手动确认后发送选定文件的采样帧'],['director_plan','选择 AI 粗剪时发送候选描述及文稿'],['director','选择 AI 分镜时发送实录摘录和片段信息'],['material_batch','配音模式缺少搜索词时'],['material_query','为搜图片、搜视频生成或翻译英文搜索词'],['asset_pick','发送候选素材预览帧与相关文稿，Agent 制作时需单独授权'],['screen','用转写文字定位录屏'],['image_prompt','为图片、视频或动效编写提示词']],
    '分镜与成片审阅':[['','本机检查时间线'],['director_review','口播与镜头数据，每次确认'],['director_vision','预览关键帧，每次确认']],
    '对标分析与复盘':[['teardown','文字与指标'],['fit','无评论截图时'],['fit_image','有评论截图时'],['deep','封面与镜头截图'],['review','发布数据'],['learn','从改稿记录学习偏好时']],
    '工作台助手':[['project_agent','本轮对话，独立工具沿用其功能设置']]
  };
  function history() {
    const rows=config.recent || [];
    return `<details class="mr-history"><summary>最近调用记录 · ${rows.length} 条</summary>
      <small>同一操作共用一个编号。上方用量汇总最近 5000 条记录，旧记录按原任务保留。</small>
      ${rows.map(r=>`<div class="mr-log"><b>${esc(routes[r.task]?.label||r.task)}</b>
      <span>${esc([providers[r.provider]?.name||r.provider,r.model].filter(Boolean).join(' · '))}</span>
      <small>${esc([r.at,r.operation&&'#'+r.operation,r.source,r.batch&&'第 '+r.batch+' 批',r.reason,
      r.skipped?'未发送':r.ok?'成功':'失败',r.secs+' 秒',r.in==null||r.out==null?'Token 未知':'输入 '+r.in+' / 输出 '+r.out].filter(Boolean).join(' · '))}</small></div>`).join('')}</details>`;
  }
  host.innerHTML=`<h3>按功能分配模型</h3>
    ${config.legacy?'<p class="mr-notice">已按旧配置还原实际选择。首次保存会在本机备份原配置。</p>':''}
    <div class="mr-defaults"><label>默认文本模型${selector('base','text','默认文本模型',routing.text,'请选择连接')}</label>
    <label>默认看图模型 · 可选${selector('base','vision','默认看图模型',routing.vision,'暂不配置',true)}</label></div>
    <div class="mr-layout"><div class="mr-left"><div class="mr-card">${Object.entries(groups).map(group).join('')}</div>
    <details class="mr-card"><summary class="mr-line"><div><b>看图与审片</b><small>只列出支持相应输入的连接。两项审片每次都需要确认。</small></div><em data-badge="optional"></em></summary>
    ${groupRows('optional').map(sub).join('')}</details></div>
    <aside class="mr-card"><b>这次会用哪个模型？</b>
    <select id="mrScenario" aria-label="预览操作">${Object.keys(scenarios).map(k=>`<option>${k}</option>`).join('')}</select>
    <div id="mrSteps" aria-live="polite"></div><small>这里只预览调用路径。部分步骤按需执行，格式重试和截断续写可能增加请求。</small></aside></div>
    <div id="mrWarning" role="status"></div>${history()}`;
  const node = q => $(q,host);
  const field = name => Object.fromEntries($$(`[data-field="${name}"]`,host).map(x=>[x.dataset.id,x.value]));
  function value() {
    const keys = field('tasks');
    return {version:2,...field('base'),groups:field('groups'),tasks:keys};
  }
  let current=routes, revision=0;
  function show() {
    const next=value();
    for (const [id,t] of Object.entries(current)) {
      const output=node(`[data-effective="${id}"]`);
      if (!output) continue;
      output.textContent=t.source==='已关闭'?t.source:[t.source,label(t.provider),t.issue].filter(Boolean).join(' · ');
      output.classList.toggle('mr-alert',!!t.issue);
    }
    for (const badge of $$('[data-badge]',host)) {
      const id=badge.dataset.badge, rows=groupRows(id);
      const n=rows.filter(([k])=>next.tasks[k]).length;
      const bad=rows.filter(([k])=>current[k].issue).length;
      badge.textContent=[id==='optional'?(n?n+' 项已选':'全部关闭'):n?n+' 项单独指定':'',bad?bad+' 项待配置':''].filter(Boolean).join(' · ');
      badge.classList.toggle('mr-alert',bad>0);
      if(id!=='optional') {
        const selector=node(`[data-field="groups"][data-id="${id}"]`);
        selector.querySelector('option[value=""]').textContent='跟随默认 · '+(providers[next.text]?.name || label(next.text));
        selector.title=label(next.groups[id]||next.text);
      }
      const reset=node(`[data-reset="${id}"]`);
      if(reset) reset.hidden=!n;
    }
    node('#mrSteps').innerHTML=scenarios[node('#mrScenario').value].map(([k,note])=>{
      const t=current[k];
      const result=t?.issue|| (t?.provider?label(t.provider):'已关闭');
      return `<div class="mr-step ${t?'':'local'}"><b>${esc(t?.label||note)}</b>
        ${t?`<strong class="${t.issue?'mr-alert':''}">${esc(result)}</strong><small>${esc(note)}</small>`:''}</div>`;
    }).join('');
    const diff=entries.filter(([k,t])=>t.provider!==current[k].provider || t.source!==current[k].source);
    node('#mrWarning').innerHTML=diff.length?`<details><summary>保存后影响 ${diff.length} 个任务 · 查看变化</summary>${diff.map(([k,t])=>`<small>${esc(t.label)}　${esc(t.provider?label(t.provider):t.source)} → ${esc(current[k].provider?label(current[k].provider):current[k].source)}</small>`).join('')}</details>`:'';
  }
  async function refresh() {
    const request=++revision;
    try {
      const result=await api('/api/ai/preview',{routing:value()});
      if(request===revision && host.onchange===change){current=result;show();}
    } catch(e){if(request===revision && host.onchange===change)node('#mrWarning').textContent=e.message;}
  }
  const change=e=>e.target.id==='mrScenario'?show():refresh();
  host.onchange=change;
  for (const btn of $$('[data-reset]',host)) btn.onclick=async()=>{
    const chosen=groupRows(btn.dataset.reset).filter(([k])=>value().tasks[k]);
    if(!chosen.length)return toast('本组任务已全部跟随组设置');
    if(!await odConfirm('恢复跟随组设置？',`${chosen.map(([,t])=>t.label).join('、')}将改用本组的模型。`,'恢复跟随'))return;
    for(const [k] of chosen) node(`[data-field="tasks"][data-id="${k}"]`).value='';
    refresh();
  };
  show();
  return {value,refresh};
}
