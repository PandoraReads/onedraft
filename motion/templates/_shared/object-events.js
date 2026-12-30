// Replay object changes on the outer narration clock. No accumulating DOM state.
(() => {
  const map={
    'timeline':['.tx'], 'evidence-timeline':['.ev-c'], 'workflow-flow':['.node'],
    'phrase-gloss':['.gloss'], 'compare-card':['.name','.verdict']
  };
  const root=document.getElementById('root');
  const selectors=map['__OBJECT_LAYOUT__'];
  if(!selectors)return;
  const nodes=selectors.flatMap(css=>[...root.querySelectorAll(css)]);
  const timeline=window.__timelines.root;
  const cues=JSON.parse(window.__OC_VARS._object_events);
  const start=Number(window.__OC_VARS._page_start||0);
  const prior=timeline.eventCallback('onUpdate');
  const initial=nodes.map(node=>node.textContent);
  const update=()=>{
    const t=start+timeline.time();
    const hidden=new Set();
    const words=[...initial];
    let marked=[];
    for(const [at,action,index,label] of cues){
      if(at>t)break;
      if(action==='hold')continue;
      if(action==='hide')hidden.add(index);
      if(action==='recall')hidden.delete(index);
      if(action==='replace')words[index-1]=label;
      marked=action==='compare'?[index-1,index]:[index];
    }
    nodes.forEach((node,i)=>{
      if(node.textContent!==words[i] && !node.childElementCount)node.textContent=words[i];
      node.style.visibility=hidden.has(i+1)?'hidden':'';
      node.style.outline=marked.includes(i+1)?'3px solid var(--pen-blue, #5387ec)':'';
      node.style.outlineOffset='4px';
    });
  };
  timeline.eventCallback('onUpdate',function(){if(prior)prior.call(this);update()});
  update();
})();
