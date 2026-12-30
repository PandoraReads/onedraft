const DirectorUI = (() => {
  const profiles = () => LIB?.video_profiles || {vlog:{name:'Vlog'},tutorial:{name:'教程'},explainer:{name:'解说'},general:{name:'通用 / 其他'},portrait:{name:'人物纪实'},learning:{name:'语言启蒙'},social:{name:'社交短片'}};
  const types = (value, auto='自动判断') => [
    ...((auto || !value) ? [['auto', auto || '未指定']] : []),
    ...Object.entries(profiles()).map(([id,p])=>[id,p.name])
  ].map(([id,name])=>`<option value="${esc(id)}" ${value===id?'selected':''}>${esc(name)}</option>`).join('');
  const paceLabels={natural:'自然叙事',light:'轻度卡点',strong:'强节奏',music:'音乐驱动',auto:'智能判断'};
  const paces=value=>Object.entries(paceLabels).map(([id,name])=>
    `<option value="${id}" ${value===id?'selected':''}>${name}</option>`).join('');
  function packId(id) {
    const redirects = LIB?.packaging_redirects || {};
    return Object.hasOwn(redirects,id) ? redirects[id] : id;
  }
  function currentPack(id) {
    const packs = LIB?.packaging || [];
    const key = packId(id);
    return packs.find(k=>k.id===key) || packs.find(k=>k.id==='od-explain') || {};
  }
  function groups() {
    const all = LIB?.packaging || [], types = Object.values(profiles());
    const ids = [...types.map(p=>p.pack), ...types.flatMap(p=>Object.keys(p.alternatives||{}))];
    const main = all.filter(k=>!k.custom && ids.includes(k.id)).sort((a,b)=>a.order-b.order);
    return [main, all.filter(k=>k.custom), all.filter(k=>k.id==='none')];
  }
  function coast(index) {
    const [sky, sun, hill, sea, shore] = [
      ['#93cddd','#fff3b8','#86afb4','#82cccc','#25495f'],
      ['#f8ac8c','#ffebae','#d77c71','#f78b72','#522e57'],
      ['#343761','#f5eddb','#596189','#394c88','#141d36']
    ][index];
    const x = [43,76,114][index];
    return `<svg viewBox="0 0 160 100" aria-hidden="true">
      <path fill="${sky}" d="M0 0h160v100H0z"/><circle fill="${sun}" cx="${x}" cy="${[32,47,22][index]}" r="16"/>
      <path fill="${hill}" d="M0 34l32 12 22 12 28-6 14-6 15 1 49-14v48H0Z"/>
      <path fill="${sea}" d="M0 63h160v37H0z"/>
      <path stroke="${sun}" stroke-width="2" d="M${x-10} 65h20m-16 5h10m-15 6h12m-4 6h13"/>
      <path fill="${shore}" d="M0 53l39 12 12 11L0 84ZM160 54l-32 5-24 18h56ZM0 78l46 10 27 12H0Zm160 1-39 14-31 7h70Z"/>
      <path fill="#fff6e0" d="M125 60l4-24h6l4 24Z"/><path fill="#c84941" d="M125 35l7-7 7 7ZM127 45h10l1 6h-12Z"/>
      <path fill="${shore}" d="M128 35h8v5h-8z"/><path stroke="${shore}" fill="none" stroke-width="1.5" d="M21 18q3-1 5 2 2-3 5-3m2-5q2 0 4 2 2-3 5-2"/>
    </svg>`;
  }
  function featured(k) {
    const p = Object.values(profiles()).find(p=>p.pack===k.id || p.alternatives?.[k.id]);
    const transition = [k.chapter?.transition].flat().filter(Boolean).join(' / ');
    const density = {off:'关闭',low:'少',mid:'适中',high:'多'};
    const sample = {
      "od-glass":`<small>新品预告</small>
        <div class="od-frost"><strong>OneDraft</strong>
          <div class="od-strip" aria-hidden="true">${coast(0)}${coast(1)}${coast(2)}<i></i></div>
        </div>
        <em>先排镜头，再补<b>旁白</b></em>`,
      "od-variety":`<small>反差实测</small>
        <div class="od-postcard" aria-hidden="true">${coast(1)}</div>
        <strong>没写稿？</strong><span class="od-comeback">先剪！</span>
        <em>让<b>画面</b>讲故事</em>`,
      "od-typewriter":`<small>独白　/　01</small>
        <div class="od-typing"><span>拍了一天。</span><span>一行稿也没写。</span>
          <strong>故事，就在素材里<i></i></strong></div><em>从素材开始</em>`,
      "od-story":`<svg viewBox="0 0 400 225" aria-hidden="true">
        <path d="M28 123Q87 115 151 121" stroke="#a74923" fill="none" stroke-width="2"/>
        <g transform="rotate(7 287 104)">
          <g class="od-memory">
            <path fill="#905826" opacity=".18" d="M212 27h153v156H212z"/>
            <path fill="#fffdf4" d="M208 23h153v156H208z"/>
            <path fill="#f1ca8a" d="M216 31h137v125H216z"/>
            <circle cx="302" cy="81" r="32" fill="#fff8d6"/>
            <path d="M216 95l32-15 48 24 57-20v72H216" fill="#cc7947"/>
            <path d="M216 108q44-15 89 1l48-15v62H216" fill="#854631"/>
            <path d="M216 115h137v41H216" fill="#412e25"/>
            <path stroke="#e6be7e" d="M292 115l-32 41m39-41 29 41m-60-10h52m-44-9h37m-30-9h23m-17-6h14"/>
            <path stroke="#513927" fill="none" stroke-width="3" d="M235 115V58h36v57M225 65h19"/>
            <circle cx="254" cy="77" r="10" fill="#fff5d7" stroke="#513927" stroke-width="2"/>
            <path d="M254 59v8m0 4v6l5 2" stroke="#513927" stroke-width="2" fill="none"/>
            <path fill="#513927" d="M216 50h77l-13 12h-64z"/>
            <path stroke="#513927" fill="none" d="M307 61l5 4 7-7m-1 14 5 3 5-5"/>
          </g>
          <path class="od-tape" fill="#d69e56" opacity=".68" d="M250 13h67v21h-67z"/>
        </g>
      </svg><small>回忆录　/　九月</small><strong>离家那天</strong><em>我记得<b>车站的晚霞</b></em>`,
      "od-peach":`<svg viewBox="0 0 400 225" aria-hidden="true">
        <circle cx="284" cy="112" r="84" fill="#fff7da"/>
        <ellipse cx="288" cy="159" rx="83" ry="10" fill="#bb643c" opacity=".17"/>
        <g class="od-mug">
          <path d="M309 87c51-21 61 45 2 44" fill="none" stroke="#c55f3a" stroke-width="14"/>
          <path d="M224 79h96l-4 58q-2 20-45 20t-44-20Z" fill="#e88054"/>
          <path d="M229 84h73l-5 51q-1 15-36 15t-31-19Z" fill="#ffad7a"/>
          <ellipse cx="272" cy="80" rx="48" ry="14" fill="#fff5e0"/>
          <ellipse cx="272" cy="81" rx="42" ry="10" fill="#9b4e34"/>
          <path d="M263 119c-26-14 0-27 0-12 9-15 27 0 0 12" fill="#fff5df"/>
        </g>
        <g class="od-steam" stroke="#cf7653" stroke-width="3" stroke-linecap="round" fill="none">
          <path d="M258 55q-9-7-1-14t-1-12M279 57q-8-6 0-13t0-10"/>
        </g>
        <path class="od-glint" d="M332 37q1 16 15 17-14 1-15 17-2-16-15-17 14-2 15-17Z" fill="#c86437"/>
      </svg><small>日常好物　/　01</small><strong>我的早餐杯</strong><em>最喜欢它的<b>大杯耳</b></em>`,
      "od-watercolor":`<svg viewBox="0 0 400 225" aria-hidden="true">
        <circle class="od-sun" cx="305" cy="64" r="31" fill="#e19b7f" opacity=".85"/>
        <g class="od-hills">
          <path fill="#a5bbc0" d="M0 137l44-12 18-7 31 8 28-13 44 12 50-17 22-16 20-9 21 14 9-3 29 13 32-30 52 16v132H0Z"/>
          <path fill="#5b8993" opacity=".76" d="M0 150l59-18 64 9 17-6 62 2 33-19 37-20 21 9 12-2 26 14 39-32 30-12v150H0Z"/>
          <path fill="#306270" opacity=".75" d="M0 150l64-5 64 15 53-5 32-11 36-9 28 2 45-20 12 1 31-21 35-11v139H0Z"/>
          <path fill="#1d434f" opacity=".63" d="M0 159l71-2 65 13 42-3 75-13 40-3 28-16 49-11 30-19v120H0Z"/>
        </g>
        <path d="M234 62q8 0 11 6 1-6 9-8m3-11q6 1 8 5 2-5 8-6" fill="none" stroke="#26475b" stroke-width="1.5"/>
        <path d="M32 104h116" stroke="#b8503c" stroke-width="2" opacity=".6"/>
      </svg><small>读到第 37 页</small><strong>山静，水长</strong><em>读到这里，<b>停一停</b></em>`,
      "od-swiss":`<svg viewBox="0 0 400 225" aria-hidden="true">
        <path d="M27 51H373M27 158H373M214 51V158" stroke="#101010" fill="none" stroke-width="1.5"/>
        <g class="od-rank" fill="#161616">
          <path d="M232 67h141v18H232Z" fill="#e63a2e"/>
          <path d="M232 96h94v18h-94Z"/>
          <path d="M232 125h47v18h-47Z"/>
        </g>
      </svg><small>01　/　任务清单</small><strong>优先级排序</strong><em>先做<b>最重要</b>的一件</em>`,
      "od-sandbox":`<small>01　/　稿件流转</small>
        <div class="od-stages"><span>写作</span><span>校对<b>周刊初稿</b></span><span>发布</span></div>
        <em>先送到<b>校对</b>区</em>`,
      "od-console":`<small>02　/　实操课</small><div class="od-rail"><span>01　导入</span><b>02　核对</b><span>03　导出</span></div>
        <div class="od-console-box"><i></i><i></i><i></i><strong>检查时间线</strong><span>00:04:21</span></div>
        <em>回到<b>第二步</b>检查</em>`,
      "od-verdict":`<small>03　/　练习用时</small><div class="od-data"><i></i><i></i><i></i></div>
        <strong>12 分钟</strong><em>第二次<b>用时更短</b></em>`,
      "od-dispatch":`<small>04　/　协作分工</small>
        <svg viewBox="0 0 400 225"><path fill="none" stroke="#a34028" stroke-width="2" d="M100 111H175V84H256M175 111V138H256"/></svg>
        <strong>主编</strong><div class="od-roles"><b>编辑　改稿</b><b>美术　配图</b></div>
        <em>分别指派<b>两项任务</b></em>`,
      "od-vlog":`<div class="od-land"><i></i><i></i><i></i></div><small>07:16　·　清晨</small><strong>去海边的路上</strong><em>风从<b>海面</b>吹过来</em>`,
      "od-tutorial":`<small>02　/　导出设置</small><div class="od-panel"><i></i><i></i><i></i><div>画面比例　　<b>16 : 9</b></div><div>分辨率　　 1080 P</div></div><em>先选好<b>画面比例</b></em>`,
      "od-explain":`<small>01　/　阅读方法</small><strong>看懂每个词<br>还差 <b>语境</b></strong><div class="od-arrow">↗</div><em>把它放回<b>原句</b>里</em>`,
      "od-night":`<svg viewBox="0 0 400 225" aria-hidden="true">
        <circle cx="307" cy="85" r="50" fill="#ed5249"/>
        <path fill="#303033" d="M0 121H51V99H89V133H133V111H181V88H208V102H233V73H263V97H280V115H304V84H325V62H339V46H343V62H350V124H400V225H0Z"/>
        <path fill="#17171a" d="M0 99H30V146H76V124H108V152H148V135H200V112H249V131H290V104H330V126H367V90H400V225H0Z"/>
        <path stroke="#ffe0b8" stroke-width="3" stroke-dasharray="5 4 3 9 5 5 2 7" d="M241 85h18m-18 7h18m70-19h17m-17 9h17M80 135h19m63 11h25m26-21h26m61-12h23m53-11h22"/>
        <path stroke="#0a0a0b" stroke-width="3" d="M0 164H400M39 119v57m-7-52h16m287-39v93m-11-86h22M217 135v43"/>
        <path stroke="#101013" fill="none" d="M0 104Q103 181 217 136Q269 146 335 92L400 56M0 123Q147 206 335 96L400 70"/>
        <path stroke="#c24840" d="M0 169h400"/>
      </svg><small>22:48　 /　 末班车</small><strong>城市入夜</strong><em>过了桥就是<b>老城区</b></em>`,
      "od-focus":`<small>03　/　屏幕录制</small>
        <div class="od-window"><i></i><i></i><i></i><div></div></div>
        <strong>录制选定窗口</strong>
        <svg viewBox="0 0 400 225" aria-hidden="true">
          <path d="M284 111l7 38 9-10 10 16 7-4-10-16 14-3Z" fill="#fff" stroke="#101b32" stroke-width="2"/>
        </svg><em>点一下<b>要录的窗口</b></em>`,
      "od-column":`<svg viewBox="0 0 400 225" fill="none" stroke="#d8b568" aria-hidden="true">
        <path d="M244 162V82a58 58 0 0 1 116 0v80Z" fill="#203e32"/>
        <path d="M250 162V82a52 52 0 0 1 104 0v80M302 72V36m-8 34-12-24m5 31-22-18m17 26-21-7m49-8 12-24m-5 31 22-18m-17 26 21-7" opacity=".65"/>
        <path d="M302 68q1 11 9 12-8 1-9 12-1-11-9-12 8-1 9-12Z" fill="#f4c45a"/>
        <path d="M302 144q-21-16-54-10v-31q32-5 54 12 22-17 54-12v31q-33-6-54 10Z" fill="#13261e"/>
        <path d="M302 144q-14-19-44-20V94q27 3 44 21 17-18 44-21v30q-30 1-44 20ZM302 115v29M28 55h65"/>
      </svg><small>卷一　 /　 阅读札记</small><strong>重读一本书</strong><em>第二遍，读的是<b>细节</b></em>`,
      "od-weekend":`<svg viewBox="0 0 400 225" aria-hidden="true">
        <path d="M-8 158l54 5 12-4 53 12 31-1 63 6 27-8 46 2 68-22 55 4v80H-8Z" fill="#e8432e"/>
        <g transform="rotate(8 294 105)">
          <rect x="219" y="21" width="151" height="166" fill="#161616"/>
          <rect x="215" y="17" width="151" height="166" fill="#fff"/>
          <rect x="223" y="25" width="135" height="135" fill="#99d1e4"/>
          <circle cx="330" cy="50" r="15" fill="#fff0b6"/>
          <path fill="#ffe8bf" d="M223 90h135v70H223z"/>
          <path fill="#265645" d="M228 102h125v58H228z"/>
          <path fill="#fff" d="M237 62h106l15 24v9q-7 14-19 0-10 13-19 0-10 13-20 0-10 13-19 0-10 13-20 0-10 13-19 0-9 13-19 0v-9z"/>
          <path fill="#e8432e" d="M237 62h15l-10 24v9q-10 13-19 0v-9zm30 0h15l-1 24v9q-10 13-20 0v-9zm30 0h15l8 24v9q-10 13-20 0v-9zm30 0h16l15 24v9q-7 14-19 0v-9z"/>
          <path stroke="#ffdb76" stroke-width="2" d="M249 104v15m42-15v15m42-15v15"/>
          <g fill="#ffda79"><circle cx="249" cy="118" r="4"/><circle cx="291" cy="118" r="4"/><circle cx="333" cy="118" r="4"/></g>
          <path fill="#eda764" d="M223 139h135v21H223z"/>
          <path stroke="#933318" stroke-width="3" d="M223 145h135m-135 7h135"/>
        </g>
        <path d="M267 2l74 15-4 17-74-15z" fill="#ffde58" opacity=".85"/>
        <path d="M35 148q35-18 86-10l-11-13m11 13-12 9" stroke="#161616" fill="none" stroke-width="3"/>
      </svg><small>SAT.　/　11:30</small><strong>周末赶集</strong><em>今天只逛<b>这条街</b></em>`,
      "od-practice":`<small>02　/　跟读练习</small><strong>跟我读一遍</strong>
        <div class="od-exercise">Take <b>your time.</b><i></i></div>
        <svg viewBox="0 0 400 225" aria-hidden="true">
          <path d="M314 88l37-37 13 13-37 37-19 6z" fill="#f59d52" stroke="#814626" stroke-width="1.6"/>
          <path d="M314 88l13 13-19 6z" fill="#fff0cc"/><path d="M311 98l6 6-9 3z" fill="#174337"/>
          <path d="M345 57l13 13" stroke="#fff6ce" stroke-width="6"/>
          <path d="M296 145l7 7 15-18" fill="none" stroke="#128768" stroke-width="4" stroke-linecap="round"/>
        </svg><em>把后两个词<b>连起来</b></em>`,
      "od-shapes":`<svg viewBox="0 0 400 225" aria-hidden="true">
        <path d="M26 60h176m-176 85h176" stroke="#141312" stroke-width="2"/>
        <g stroke="#141312" stroke-width="2.5">
          <rect x="236" y="27" width="126" height="126" fill="#fffcf4"/>
          <path d="M236 27h63v63h-63z" fill="#1e4fa3"/>
          <circle cx="330.5" cy="58.5" r="31.5" fill="#e03c31"/>
          <path d="M236 153l63-63v63z" fill="#f2b705"/>
          <path d="M299 90h63v63h-63z" fill="#111"/>
          <path d="M299 90a63 63 0 0 1 63 63h-63z" fill="#fffdf7"/>
          <path d="M299 90H236m63 0h63M299 27v126" fill="none"/>
        </g>
        <path fill="#e03c31" d="M0 225v-55a55 55 0 0 1 55 55z"/>
      </svg><small>模型　/　03</small><strong>拆开看结构</strong><em>先找到<b>三个要素</b></em>`
    };
    return `<article class="pkc od-feature">
      <div class="od-scene ${esc(k.id)}">${sample[k.id]||esc(k.name)}${PackagePreview.button(k)}</div>
      <div class="od-line"><h3>${esc(k.name)}</h3><b>${esc(p.name)}</b></div>
      <p>${esc(k.desc.split(' · ').at(-1))}</p>
      <div class="od-arc">${esc(p.alternatives?.[k.id]?.arc||p.arc)}</div>
      <details><summary>包装参数</summary>
        ${k.caption_variants.map(v=>`<p>字幕　${esc(v.captions.font)} · ${esc(v.name)}</p>`).join('')}
        <p>标题　${esc(k.titles.preset)}</p>
        ${Presenter.example(k)}
        ${transition?`<p>转场　${esc(transition)}</p>`:''}
        <p>配乐音量　${Math.round(k.bgm.volume*100)}%　音效　${esc(density[k.sfx?.density]||'少')}</p>
        <p>推荐动效主题　${esc(styleLabel(k.style_pack))}</p>
      </details></article>`;
  }
  function packages(card) {
    const [main,mine] = groups();
    return `<div class="od-packages">
      <div id="pkPreset" role="tabpanel" aria-labelledby="pkPresetTab" class="pkgrid od-main-packs">
        ${main.map(featured).join('')}
      </div>
      <div id="pkMine" role="tabpanel" aria-labelledby="pkMineTab" hidden>
        ${mine.length?`<div class="pkgrid">${mine.map(card).join('')}</div>`:'<p class="od-pack-empty">暂无自定义包装</p>'}
      </div>
    </div>`;
  }
  function bindPackageTabs(body, selected) {
    Presenter.bindExamples(body);
    const tabs = $$('.od-pack-head [role="tab"]',body);
    function activate(tab) {
      if (tab.getAttribute('aria-selected') === 'true') return;
      PackagePreview.stop();
      for (const item of tabs) {
        const active = item === tab;
        item.classList.toggle('on',active);
        item.setAttribute('aria-selected',String(active));
        item.tabIndex = active ? 0 : -1;
        $('#'+item.getAttribute('aria-controls'),body).hidden = !active;
      }
    }
    for (const [index,tab] of tabs.entries()) {
      tab.onclick = () => activate(tab);
      tab.onkeydown = e => {
        const next = {ArrowLeft:tabs.at(index-1),ArrowRight:tabs[(index+1)%tabs.length],Home:tabs[0],End:tabs.at(-1)};
        if (!Object.hasOwn(next,e.key)) return;
        e.preventDefault();
        activate(next[e.key]);
        next[e.key].focus();
      };
    }
    activate(selected === 'mine' ? tabs[1] : tabs[0]);
  }
  function paceReport(info){
    if(!info)return '';
    const counts=Object.entries(info.changes||{}).filter(([,n])=>n).map(([k,n])=>k+' '+n+' 处');
    return [paceLabels[info.mode],info.basis,counts.join('、')||'保留原切点'].join(' · ');
  }
  function picker(p,pk,chip,report) {
    const [main,mine,none] = groups();
    const chips = a=>`<div class="pspks">${a.map(chip).join('')}</div>`;
    return `<div class="od-pick"><div class="od-line"><label>视频类型 <select title="影响导演规则、默认包装和转场。切换保留已选包装及分镜，未归类可选通用。" id="odKind">${types(p.video_type,'重新自动判断')}</select></label><label>剪辑节奏<select id="odPace" title="根据配乐和口播微调画面，保留原声与字幕。转场单独设置。">${paces(p.pace||(p.beat_cut?'light':'natural'))}</select></label></div>
      ${report?`<small class="od-pace-note">${esc(report)}</small>`:''}
      ${chips([...main,...none])}
      ${mine.length?`<div class="od-line">我的包装${chips(mine)}</div>`:''}
      <p>${esc(pk.desc||'')}</p></div>`;
  }
  function plan(direction,issues=[],board=[],checks={}) {
    const d=direction||{};
    return `<div class="od-plan">${d.arc?`<b>${esc(d.arc)}</b><p>${esc([d.question,d.answer].filter(Boolean).join('　'))}</p>
      <p>${esc(d.continuity||'')}</p><small>${esc((d.skills||[]).map(k=>{const row=(d.skill_versions||[]).find(x=>x.title===k);return row?k+' v'+row.version:k;}).join(' · '))}</small>
      ${d.cases?.length?`<p>参考结构　${esc(d.cases.join(' / '))}</p>`:''}
      ${d.shots?.length?`<details><summary>初始分镜规划 · ${d.shots.length} 镜</summary>${d.shots.map(s=>`<div class="od-shot"><b>${esc(s.from)}${s.to!==s.from?' – '+esc(s.to):''}</b><span>${esc(s.subject)}</span><span>${esc(s.purpose)}${(s.beats||[]).map(b=>`<br><small>${esc(b.at)}　${esc(b.action)}</small>`).join('')}</span></div>`).join('')}</details>`:'<p>未获得独立分镜规划，按导演稿查看画面。</p>'}`:''}
      ${board.length?`<details open><summary>当前轨道 · ${board.length} 个片段</summary>${board.map(c=>`<div class="od-shot"><b>${esc(c.from)}${c.to!==c.from?' – '+esc(c.to):''}</b><span>${esc(c.lane)} · ${esc(c.id)}<br>${esc(c.name)}</span><span>${c.beats.map(esc).join('<br>')||'保持画面'}</span></div>`).join('')}</details>`:''}
      ${Object.keys(checks).length?`<details><summary>技能验收清单 · ${Object.keys(checks).length} 项待人工核对</summary>${Object.entries(checks).map(([k,v])=>`<p><b>${esc(k)}</b>　${esc(v)}</p>`).join('')}</details>`:''}
      ${issues.length?issues.map(x=>`<p>${esc(x)}</p>`).join(''):'<p>本轮未发现需提示的问题。</p>'}</div>`;
  }
  function draft(meta,doc,voice) {
    const [main,mine,none]=groups();
    const chosen = packId(meta.packaging_choice ?? (!voice?.video_type && (!meta.video_type||meta.video_type==='auto') ? voice?.packaging_preset : ''));
    const opts = [...main,...none,...mine];
    return `<div class="od-line od-draft"><label>视频类型 <select id="odDraftType">${types(meta.video_type)}</select></label>
      <label>整片包装 <select id="odDraftPack"><option value="">随类型推荐</option>${opts.map(k=>`<option value="${esc(k.id)}" ${chosen===k.id?'selected':''}>${esc(k.name)}</option>`).join('')}</select></label>
      <button class="btn sm" id="odSave" disabled>保存选择</button><span id="odGuide"></span>
      ${doc?`<button class="btn sm" id="odRead">查看分镜 · ${doc.audit?.length||0} 条提醒</button>`:''}</div>`;
  }
  function bindDraft(meta,doc,voice) {
    const kind=$('#odDraftType'), pack=$('#odDraftPack'), save=$('#odSave'), cid=WRS.cid;
    function refresh() {
      const profile=profiles()[kind.value] || profiles()[doc?.video_type||voice?.video_type];
      const chosen=LIB?.packaging?.find(k=>k.id===(pack.value||profile?.pack));
      $('#odGuide').textContent = profile ? profile.name+' · '+(profile.alternatives?.[chosen?.id]?.arc || profile.arc)+'　'+(chosen?.name||'') : '根据文稿判断，保存后用于下次生成';
    }
    refresh();
    kind.onchange=pack.onchange=()=>{save.disabled=false;refresh();};
    save.onclick=async()=>{
      const data={video_type:kind.value,packaging_choice:pack.value};
      save.disabled=kind.disabled=pack.disabled=true;
      try {
        await api(`/api/drafts/${encodeURIComponent(cid)}/meta`,data);
        if (WRS.cid===cid) WRS.st={...WRS.st,meta:{...meta,...data}};
        toast('已保存，下次生成时生效。现有稿件保持原样。');
      } catch(e){save.disabled=false;toast(e.message);}
      finally {kind.disabled=pack.disabled=false;}
    };
    if ($('#odRead')) $('#odRead').onclick=()=>show('导演规划',plan(doc.direction,doc.audit,doc.board));
  }
  function show(title,html) {
    const box=modal(`<div class="od-reader"><div class="od-line"><h2>${esc(title)}</h2><button class="btn sm" id="odClose">关闭</button></div>${html}</div>`);
    box.querySelector('#odClose').onclick=closeModal;
    return box;
  }
  function tools(D) {
    if (!D.script?.lines?.length && !D.artifacts?.preview) return '';
    return '<button type="button" class="btn sm" data-od="audit" title="本机自检、预览关键帧与 AI 审分镜">审片</button>';
  }
  function auditView(r) {
    const hint = r.frames_ready ? '' : '请先生成最新预览，才能查看关键帧。';
    return `<div class="od-line od-review"><span>本机自检 · ${esc(r.timing)}</span>
      <button type="button" class="btn sm" data-od="frames" ${r.frames_ready?'':'disabled'}>预览关键帧</button>
      ${r.has_script?'<button type="button" class="btn sm" data-od="review">AI 审分镜</button>':''}</div>
      ${hint?`<p>${hint}</p>`:''}${r.has_script?plan(r.direction,r.issues,r.board,r.checks):'<p>当前项目暂无导演稿。</p>'}`;
  }
  function bind(pid) {
    const send=body=>api('/api/projects/'+encodeURIComponent(pid)+'/direction',body);
    const pace=$('#odPace');
    if(pace) pace.onchange=async()=>{
      pace.disabled=true;
      try {
        await api('/api/projects/'+encodeURIComponent(pid)+'/update',{pace:pace.value});
        for(const item of pace.options)item.defaultSelected=item.selected;
        $('.od-pace-note')?.remove();
        toast('节奏已保存，重新生成预览后生效');
      } catch(e){pace.value=pace.querySelector('[selected]')?.value||'natural';toast(e.message,true)}
      finally{pace.disabled=false}
    };
    const kind=$('#odKind');
    if(kind) kind.onchange=async()=>{
      try {await send({action:'type',video_type:kind.value});toast('已更新类型推荐，当前包装和分镜保留');}
      catch(e){toast(e.message);}
      if(state.pid===pid) await renderProject();
    };
    async function run(action,page=0,more={}) {
      const paid=['review','vision'].includes(action);
      if (paid && !await odConfirm(action==='vision'?'审阅本页画面？':'审阅分镜？',
        `将把导演稿摘要${action==='vision'?'和本页关键帧':''}发送给设置中指定的审片模型。`,
        '开始审阅', {note:'本次调用可能产生按量费用。'})) return;
      try {
        const r=await send({action,page,confirmed:paid,...more});
        if(state.pid!==pid) return;
        if(action==='usage') {
          const rows = r.recent.map(row=>{
            const tokens=row.in==null||row.out==null?'用量未知':`输入 ${row.in} / 输出 ${row.out}`;
            const items=[row.at,'#'+row.operation,row.provider,row.model,row.source,row.reason,
              row.batch && '第 '+row.batch+' 批',row.skipped?'未发送':row.ok?'成功':'失败',tokens];
            return `<p><b>${esc(r.names[row.task]||row.task)}</b>　${esc(items.filter(Boolean).join(' · '))}</p>`;
          });
          show('项目与来源草稿的模型用量','<p>最近 100 条，编号相同的请求属于同一次操作。</p>'+(rows.join('')||'暂无可归属的调用记录'));
        } else if(action==='frames') {
          const box=show('预览关键帧',`<div class="od-frames">${r.frames.map(f=>`<figure><img src="${esc(f.image)}"><figcaption>${f.time}s　${esc(f.label)}</figcaption></figure>`).join('')}</div>
            <div class="od-line"><button class="btn sm" id="odPrev" ${page?'':'disabled'}>上一页</button>${page+1} / ${r.pages}
            <button class="btn sm" id="odNext" ${page+1<r.pages?'':'disabled'}>下一页</button><button class="btn sm" id="odVision">AI 审本页画面</button></div>`);
          box.querySelector('#odPrev').onclick=()=>run(action,page-1);
          box.querySelector('#odNext').onclick=()=>run(action,page+1);
          box.querySelector('#odVision').onclick=()=>run('vision',page);
        } else if(action==='preferences') {
          const rows=Object.entries({...r.suggested,...r.active});
          const box=show(r.type+' · 剪辑偏好',`<p>根据本项目第一次轨道备份与当前稿的差异提出建议。仅在确认后用于今后同类型的导演稿。</p>${rows.map(([k,v])=>`<div class="od-line"><span>${esc(v)}</span><button class="btn sm" data-pref="${esc(k)}">${r.active[k]?'撤销偏好':'确认采用'}</button></div>`).join('')||'暂无建议' }`);
          box.querySelectorAll('[data-pref]').forEach(b=>b.onclick=()=>run(action,0,{key:b.dataset.pref,enabled:!r.active[b.dataset.pref]}));
        } else if(action==='audit') {
          const box=show('分镜自检',auditView(r));
          bindActions(box);
        } else show('AI 审阅建议',plan(r.direction,r.issues,r.board,r.checks));
      } catch(e){toast(e.message);}
    }
    function bindActions(root) {
      $$('[data-od]',root).forEach(b=>b.onclick=()=>run(b.dataset.od));
    }
    bindActions($('#projectDetail'));
  }
  return {profiles,types,paces,paceLabels,paceReport,packages,bindPackageTabs,picker,draft,bindDraft,tools,bind,packId,currentPack};
})();

// Local, silent card previews. Only the active card owns a set of animations.
const PackagePreview = (() => {
  let active = null;
  const duration = 5000;
  const actions = {idle:'播放', playing:'暂停', paused:'继续播放'};
  const button = pack => `<button type="button" class="od-pack-play" data-pack="${esc(pack.id)}"
      data-name="${esc(pack.name)}" aria-label="播放${esc(pack.name)}包装示例" data-playback="idle">
      <span class="od-pack-state" aria-hidden="true">${odIcon('play')}${odIcon('pause')}</span>
      <span class="od-pack-progress" aria-hidden="true"></span>
    </button>`;

  function stateOf(control, state) {
    control.dataset.playback = state;
    control.setAttribute('aria-label', actions[state] + control.dataset.name + '包装示例');
  }
  function stop() {
    if (!active) return;
    const {control, animations, observer} = active;
    active = null;
    observer.disconnect();
    animations.forEach(a => a.cancel());
    stateOf(control, 'idle');
  }

  function sceneAnimations(control) {
    const scene = control.parentElement;
    const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const ease = 'cubic-bezier(.18,.74,.22,1)';
    const fade = [{opacity:0}, {opacity:1}];
    const rise = [{opacity:0, translate:'0 12px'}, {opacity:1, translate:'0 0'}];
    const slide = [{opacity:0, translate:'-12px 0'}, {opacity:1, translate:'0 0'}];
    const pop = [{opacity:0, scale:'.76'}, {opacity:1, scale:'1.05', offset:.7}, {opacity:1, scale:'1'}];
    const ink = [{clipPath:'inset(0 100% 0 0)'}, {clipPath:'inset(0 0% 0 0)'}];
    const pulse = [{scale:'1'}, {scale:'1.11'}, {scale:'1'}];
    const cue = (selector, frames, start, length, stagger = 0, easing = ease) => {
      if (reduced && frames === pulse) return [];
      return $$(selector, scene).filter(el => !control.contains(el)).map((el, i) => el.animate(reduced ? fade : frames, {
        delay:start + i * stagger, duration:reduced ? Math.min(320,length) : length,
        fill:'both', easing
      }));
    };
    const scenes = {
      'od-glass': () => [
        ...cue('.od-frost',[{opacity:0,scale:'.9',filter:'blur(8px)'},{opacity:1,scale:'1',filter:'blur(0)'}],40,770),
        ...cue('strong',rise,280,530), ...cue('.od-strip svg',rise,870,540,290),
        ...cue('.od-strip i', [{left:'1%',opacity:0},{left:'2%',opacity:1,offset:.05},{left:'98%',opacity:1}],1890,2430,0,'linear')
      ],
      'od-variety': () => [
        ...cue('strong',pop,100,420), ...cue('.od-postcard',slide,780,390),
        ...cue('.od-comeback',[{opacity:0,scale:'1.8'},{opacity:1,scale:'.92',offset:.7},{opacity:1,scale:'1'}],1540,310),
        ...cue('.od-postcard svg',[{scale:'1'},{scale:'1.12'}],900,3560,0,'linear')
      ],
      'od-typewriter': () => [
        ...cue('.od-typing span:first-child',ink,100,460,0,'steps(5,end)'),
        ...cue('.od-typing span:nth-child(2)',ink,740,510,0,'steps(7,end)'),
        ...cue('strong',ink,1420,710,0,'steps(8,end)'),
        ...cue('.od-typing i',[{opacity:0},{opacity:1},{opacity:0},{opacity:1},{opacity:0}],2080,2320,0,'steps(1,end)')
      ],
      'od-story': () => [
        ...cue('.od-memory',rise,90,820), ...cue('.od-tape',ink,740,385),
        ...cue('strong',ink,920,900), ...cue('svg>path',ink,1700,450)
      ],
      'od-peach': () => [
        ...cue('svg>circle,svg>ellipse',pop,20,520), ...cue('.od-mug',rise,300,660),
        ...cue('strong',rise,800,450), ...cue('.od-steam',rise,920,1150),
        ...cue('.od-glint',pop,1500,420), ...cue('.od-glint',pulse,3150,540)
      ],
      'od-watercolor': () => [
        ...cue('.od-hills path',rise,10,1240,240), ...cue('.od-sun',fade,290,1430),
        ...cue('svg>path',ink,1200,970,260), ...cue('strong',ink,800,1140)
      ],
      'od-swiss': () => [
        ...cue('svg>path',ink,50,430), ...cue('strong',slide,350,330),
        ...cue('.od-rank path',ink,810,520,290), ...cue('.od-rank path:first-child',pulse,2740,540)
      ],
      'od-vlog': () => [
        ...cue('.od-land i:first-child', [{opacity:0,translate:'0 60%'},{opacity:1,translate:'0 0'}],0,2450),
        ...cue('.od-land i:not(:first-child)', [{scale:'1.15',translate:'-4% 5%'},{scale:'1',translate:'0 0'}],0,4200,240),
        ...cue('strong', rise,650,980)
      ],
      'od-tutorial': () => [
        ...cue('.od-panel',rise,150,490), ...cue('.od-panel div',slide,600,410,550),
        ...cue('.od-panel b',pop,1750,420), ...cue('.od-panel b',pulse,3160,610)
      ],
      'od-explain': () => [
        ...cue('strong',slide,320,650), ...cue('strong b',ink,1360,610),
        ...cue('.od-arrow',[{scale:'.3',opacity:0,rotate:'-40deg'},{scale:'1',opacity:1,rotate:'0deg'}],2020,460),
        ...cue('.od-arrow',pulse,2950,700)
      ],
      'od-night': () => [
        ...cue('svg circle', [{opacity:.1,translate:'0 46px'},{opacity:1,translate:'0 0'}],0,3500),
        ...cue('svg path:nth-of-type(3)',[{opacity:0},{opacity:1},{opacity:.35},{opacity:1}],1050,1500),
        ...cue('svg path:nth-of-type(n+4)',[{translate:'18px 0'},{translate:'0 0'}],0,4400,0,'linear'),
        ...cue('strong',fade,750,1200)
      ],
      'od-focus': () => [
        ...cue('.od-window',rise,100,580),
        ...cue('svg',[{opacity:0,translate:'15% 22%'},{opacity:1,translate:'10% 9%'},{translate:'0 0'}],610,1160),
        ...cue('svg path',[{scale:'1'},{scale:'.74'},{scale:'1'}],1800,280),
        ...cue('strong',pop,1880,420)
      ],
      'od-column': () => [
        ...cue('svg path',fade,240,720,310),
        ...cue('strong',ink,730,1180), ...cue('svg path:nth-child(3)',pulse,2400,920)
      ],
      'od-weekend': () => [
        ...cue('svg>path:first-child',rise,0,400),
        ...cue('svg>g',[{opacity:0,translate:'25px -14px',rotate:'-12deg'},{opacity:1,translate:'0 0',rotate:'0deg'}],270,600),
        ...cue('svg>path:nth-child(3)',pop,920,310), ...cue('strong',pop,1120,470),
        ...cue('svg>path:last-child',ink,1820,520)
      ],
      'od-practice': () => [
        ...cue('strong',slide,60,310), ...cue('.od-exercise',rise,330,520),
        ...cue('.od-exercise b',ink,1080,880),
        ...cue('svg path:not(:last-child)',slide,1400,650),
        ...cue('svg path:last-child',ink,2750,470)
      ],
      'od-shapes': () => [
        ...cue('svg>path',slide,80,470,270), ...cue('strong',slide,380,410),
        ...cue('svg g>*',pop,660,490,245)
      ],
      'od-sandbox': () => [
        ...cue('.od-stages span',rise,300,430,300),
        ...cue('.od-stages b',[{opacity:0,translate:'-125% 0'},{opacity:1,translate:'-125% 0'},{opacity:1,translate:'0 0'}],1430,1350),
        ...cue('.od-stages b',pulse,3100,430)
      ],
      'od-console': () => [
        ...cue('.od-rail>*',slide,100,320,210), ...cue('.od-console-box',rise,590,530),
        ...cue('.od-console-box strong',ink,1250,720), ...cue('.od-console-box span',fade,2010,390),
        ...cue('.od-rail b',pulse,2500,510)
      ],
      'od-verdict': () => [
        ...cue('.od-data i',ink,240,820,440), ...cue('strong',pop,2020,510),
        ...cue('strong',pulse,3300,450)
      ],
      'od-dispatch': () => [
        ...cue('strong',pop,230,490), ...cue('svg',ink,800,980),
        ...cue('.od-roles b',slide,1480,430,490)
      ]
    };
    const custom = () => [
      ...cue('.pkm .ttl,.pkm .scr',slide,150,450), ...cue('.pkm .crd,.pkm .pipw',rise,650,420),
      ...cue('.pkm em',ink,1000,490,310), ...cue('.pkcapr',rise,1550,500,370),
      ...cue('.pkcap b',pop,2650,430)
    ];
    const play = Object.hasOwn(scenes,control.dataset.pack) ? scenes[control.dataset.pack] : custom;
    return [
      ...cue(':scope > small',fade,40,420), ...play(),
      ...cue(':scope > em',rise,2180,450), ...cue(':scope > em b',pulse,3020,610)
    ];
  }

  function toggle(control) {
    if (active?.control === control) {
      const pause = control.dataset.playback === 'playing';
      active.animations.forEach(a => {
        if (pause && a.playState === 'running') a.pause();
        if (!pause && a.playState === 'paused') a.play();
      });
      stateOf(control, pause ? 'paused' : 'playing');
      return;
    }
    stop();
    const clock = $('.od-pack-progress',control).animate([{scale:'0 1'},{scale:'1 1'}],duration);
    const animations = [...sceneAnimations(control), clock];
    const observer = new IntersectionObserver(entries => {
      if (active?.control === control && !entries.at(-1).isIntersecting) stop();
    });
    active = {control, animations, observer};
    observer.observe(control);
    stateOf(control,'playing');
    clock.onfinish = () => { if (active?.animations === animations) stop(); };
  }
  function bind(body) {
    for (const control of $$('.od-pack-play',body)) {
      control.onclick = () => toggle(control);
      control.onkeydown = event => { if (event.key === 'Escape') stop(); };
    }
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
  return {button,bind,stop};
})();
