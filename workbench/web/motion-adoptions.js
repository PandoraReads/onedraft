'use strict';

const status = document.getElementById('status');
const list = document.getElementById('records');
const projects = document.getElementById('projects');
const layouts = document.getElementById('layouts');
const filters = document.querySelector('.filters');
const params = new URLSearchParams(location.search);
const date = new Intl.DateTimeFormat('zh-CN', {dateStyle:'medium', timeStyle:'short'});

function node(tag, content, className) {
  const el = document.createElement(tag);
  el.textContent = content;
  if (className) el.className = className;
  return el;
}

function fill(select, key, options) {
  const selected = params.get(key);
  if (selected && !options.has(selected)) options.set(selected, selected);
  for (const [value,label] of options) select.add(new Option(label,value));
  select.value = selected || '';
}

function record(item) {
  const row = document.createElement('li');
  const info = document.createElement('div');
  const stamp = node('time', date.format(new Date(item.adopted_at)));
  stamp.dateTime = item.adopted_at;
  const version = node('code', item.version.slice(0,12), 'muted');
  version.title = item.version;
  info.append(
    node('h2', item.label),
    node('p', item.project_title + ' · ' + item.line + ' · ' + item.style + ' · ' + item.aspect.replace('x',':')),
    stamp, document.createTextNode(' · '), version
  );
  row.append(info);
  if (item.source?.url?.startsWith('/api/motion-export?')) {
    const download = node('a','导出源码','motion-link');
    download.href = item.source.url;
    download.target = '_blank';
    download.rel = 'noopener';
    row.append(download);
  } else if (item.source?.unavailable) {
    row.append(node('span','源码不可用','muted'));
  }
  return row;
}

async function load() {
  const response = await fetch('/api/motion-adoptions',{cache:'no-store'});
  const result = await response.json();
  if (!response.ok) throw Error(result.error || '采用记录加载失败');
  const items = result.items;
  if (!items.length && !params.size) {
    status.textContent = '还没有采用记录。确认应用一次动效后，记录会显示在这里。';
    return;
  }
  fill(projects,'project',new Map(items.map(item => [item.project,item.project_title])));
  fill(layouts,'layout',new Map(items.map(item => [item.layout,item.label])));
  filters.hidden = false;

  function render() {
    const active = new URLSearchParams();
    if (projects.value) active.set('project', projects.value);
    if (layouts.value) active.set('layout', layouts.value);
    const query = active.toString();
    history.replaceState(null,'',location.pathname + (query ? '?' + query : ''));
    const rows = items.filter(item =>
      (!projects.value || item.project === projects.value) && (!layouts.value || item.layout === layouts.value));
    list.replaceChildren(...rows.map(record));
    list.hidden = !rows.length;
    status.textContent = rows.length ? '共 ' + rows.length + ' 条记录' : '当前筛选没有采用记录。';
  }
  projects.onchange = layouts.onchange = render;
  render();
}

load().catch(error => {status.textContent = error.message;});
