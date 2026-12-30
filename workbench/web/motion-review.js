'use strict';

const get = id => document.getElementById(id);
const receipt = new URLSearchParams(location.search).get('receipt') || '';
const status = get('status');
const apply = get('apply');

async function request(path, payload) {
  const response = await fetch(path, payload === undefined ? {cache:'no-store'} : {
    method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload)
  });
  const result = await response.json();
  if (!response.ok) throw Error(result.error || '工作台请求失败');
  return result;
}

function addDetail(label,value) {
  const term = document.createElement('dt');
  term.textContent = label;
  const text = document.createElement('dd');
  text.textContent = value;
  get('details').append(term,text);
}

async function review() {
  if (!/^[A-Za-z0-9_-]{32}$/.test(receipt)) throw Error('请打开 OneDraft 返回的试配确认链接。');
  const trial = await request('/api/motion-review?' + new URLSearchParams({receipt}));
  get('summary').textContent = trial.project_title + ' · ' + trial.line + ' · ' + trial.label;
  get('line').textContent = trial.text;
  get('adoptions').href = '/web/motion-adoptions.html?' + new URLSearchParams({project:trial.project});
  if (trial.source?.url?.startsWith('/api/motion-export?')) {
    get('source').href = trial.source.url;
    get('source').hidden = false;
  }
  addDetail('主题',trial.style);
  addDetail('画幅与时长',trial.aspect.replace('x',':') + ' · ' + trial.duration.toFixed(2) + ' 秒');
  for (const cue of trial.cues) {
    const actions = {focus:'点亮',hide:'隐藏释义',recall:'显示释义',reveal:'出现'};
    addDetail(cue.at.toFixed(2) + ' 秒', (actions[cue.action] || cue.action) +
      ' · 第 ' + cue.index + ' 项' + (cue.word ? ' · “' + cue.word + '”' : ''));
  }
  get('config').textContent = JSON.stringify(trial.change,null,2);
  for (const warning of trial.check.warnings) {
    const li = document.createElement('li');
    li.textContent = warning;
    get('warnings').append(li);
  }
  const stage = get('stage');
  stage.classList.toggle('portrait',trial.aspect === '9x16');
  const frame = document.createElement('iframe');
  frame.title = trial.label + '试播';
  let timer;
  frame.onload = async () => {
    try {
      await frame.contentDocument.fonts.ready;
      if (!frame.contentWindow.__timelines?.root) throw Error('试播页面无法运行。请重新试配。');
      clearTimeout(timer);
      status.textContent = trial.check.summary + '。此处预览动效层。';
      apply.disabled = false;
    } catch (error) { status.textContent = error.message; }
  };
  frame.onerror = () => {status.textContent = '试播加载失败，请重新试配。';};
  if (!/^\/files\/_work\/preview\/v2\/[a-f0-9]{64}\/index\.html$/.test(trial.preview))
    throw Error('试播地址无效。');
  frame.src = trial.preview;
  stage.replaceChildren(frame);
  get('review').hidden = false;
  status.textContent = '正在载入动效试播…';
  timer = setTimeout(() => {status.textContent = '试播还没有加载完成，请稍候或重新试配。';},12000);
  apply.onclick = async () => {
    apply.disabled = true;
    status.textContent = '正在核对版本并应用…';
    try {
      const result = await request('/api/motion-apply',{receipt,confirm:true});
      status.textContent = '已应用到 ' + result.line + '，已保存采用记录并备份旧导演稿。';
      apply.textContent = '已应用';
    } catch (error) {
      status.textContent = error.message;
      apply.disabled = false;
    }
  };
}
review().catch(error => {status.textContent = error.message;});
