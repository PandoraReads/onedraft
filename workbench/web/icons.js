// OneDraft 图标（12-10）：界面里不用 emoji。页面上出现的 emoji 图标自动换成统一的线性图标（1.8 线宽、圆角端点），
// 跟着文字颜色走，浅色 / 深色都合适。小红书预览（.xphone）里的手机界面符号不动。
(function () {
  // 扁平几何图标（12-11 三版）：实心几何形状，一个颜色 + 同色半透明第二层（class="t"），线条类部件用 class="s"
  const P = {
    pen: '<path d="M15.2 3.4l5.4 5.4L9.4 20H4v-5.4Z"/><path class="t" d="M4 20h16v-2.4H6.4Z"/>',
    bot: '<path fill-rule="evenodd" d="M7 7.5h10a4 4 0 0 1 4 4V16a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4v-4.5a4 4 0 0 1 4-4Zm2.2 4.3a1.6 1.6 0 1 0 0 3.2 1.6 1.6 0 0 0 0-3.2Zm5.6 0a1.6 1.6 0 1 0 0 3.2 1.6 1.6 0 0 0 0-3.2Z"/><rect class="t" x="11" y="3.5" width="2" height="4"/><circle cx="12" cy="3.2" r="1.8"/>',
    spark: '<path d="M10.5 2.5c.6 4.4 2.6 6.4 7 7-4.4.6-6.4 2.6-7 7-.6-4.4-2.6-6.4-7-7 4.4-.6 6.4-2.6 7-7Z"/><path class="t" d="M18 14.5c.3 2.2 1.3 3.2 3.5 3.5-2.2.3-3.2 1.3-3.5 3.5-.3-2.2-1.3-3.2-3.5-3.5 2.2-.3 3.2-1.3 3.5-3.5Z"/>',
    archive: '<rect x="2.5" y="3.5" width="19" height="5" rx="1.5"/><path class="t" fill-rule="evenodd" d="M4 10h16v8.5a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2Zm5.5 2.5v2h5v-2Z"/>',
    trash: '<rect x="3" y="5" width="18" height="2.6" rx="1.3"/><rect x="9" y="2.5" width="6" height="3" rx="1"/><path class="t" d="M5 9h14l-1.2 11a1.6 1.6 0 0 1-1.6 1.5H7.8A1.6 1.6 0 0 1 6.2 20Z"/>',
    file: '<path class="t" d="M5 4a2 2 0 0 1 2-2h7.5L20 7.5V20a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2Z"/><path d="M14.5 2 20 7.5h-4a1.5 1.5 0 0 1-1.5-1.5Z"/><rect x="8" y="11.5" width="8" height="2" rx="1"/><rect x="8" y="15.5" width="5" height="2" rx="1"/>',
    download: '<path d="M10.5 3h3v8.5h3.8L12 17l-5.3-5.5h3.8Z"/><rect class="t" x="3.5" y="18.5" width="17" height="3" rx="1.5"/>',
    play: '<path d="M7 4.6a1 1 0 0 1 1.5-.86l11 7.4a1 1 0 0 1 0 1.72l-11 7.4A1 1 0 0 1 7 19.4Z"/>',
    search: '<path fill-rule="evenodd" d="M10.5 3a7.5 7.5 0 1 1 0 15 7.5 7.5 0 0 1 0-15Zm0 3a4.5 4.5 0 1 0 0 9 4.5 4.5 0 0 0 0-9Z"/><rect class="t" x="15.2" y="14.2" width="3.2" height="8" rx="1.6" transform="rotate(-45 16.8 18.2)"/>',
    user: '<circle cx="12" cy="7.5" r="4.5"/><path class="t" d="M3.5 21a8.5 8.5 0 0 1 17 0Z"/>',
    link: '<path class="s" d="M10 14a4.2 4.2 0 0 0 6 0l3-3a4.2 4.2 0 0 0-6-6l-1 1"/><path class="s t" d="M14 10a4.2 4.2 0 0 0-6 0l-3 3a4.2 4.2 0 0 0 6 6l1-1"/>',
    chat: '<path d="M5 3.5h14a2 2 0 0 1 2 2V15a2 2 0 0 1-2 2H10l-5 4.5V17a2 2 0 0 1-2-2V5.5a2 2 0 0 1 2-2Z"/>',
    heart: '<path d="M12 21C4.5 16.3 2.5 12.6 2.5 9.3A4.8 4.8 0 0 1 12 6.6a4.8 4.8 0 0 1 9.5 2.7c0 3.3-2 7-9.5 11.7Z"/>',
    star: '<path class="t" d="M12 2.8l2.8 6 6.6.7-4.9 4.5 1.4 6.5L12 17.2 6.1 20.5l1.4-6.5-4.9-4.5 6.6-.7Z"/>',
    starf: '<path d="M12 2.8l2.8 6 6.6.7-4.9 4.5 1.4 6.5L12 17.2 6.1 20.5l1.4-6.5-4.9-4.5 6.6-.7Z"/>',
    film: '<path fill-rule="evenodd" d="M4 4h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1Zm1 2v2h2V6Zm0 5v2h2v-2Zm0 5v2h2v-2Zm12-10v2h2V6Zm0 5v2h2v-2Zm0 5v2h2v-2Z"/><rect class="t" x="9" y="6" width="6" height="12" rx="1"/>',
    phone: '<path fill-rule="evenodd" d="M8 2h8a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2Zm0 3v12h8V5Z"/><rect class="t" x="8" y="5" width="8" height="12"/>',
    clip: '<rect class="t" x="4" y="4" width="16" height="18" rx="2.5"/><rect x="8" y="2" width="8" height="5" rx="1.5"/><rect x="7.5" y="11" width="9" height="2" rx="1"/><rect x="7.5" y="15" width="6" height="2" rx="1"/>',
    tag: '<path fill-rule="evenodd" d="M3 4a1 1 0 0 1 1-1h8l9 9a1.4 1.4 0 0 1 0 2l-7 7a1.4 1.4 0 0 1-2 0l-9-9Zm4.5 2a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3Z"/>',
    sound: '<path d="M3 9h3.5L11 4.5v15L6.5 15H3Z"/><path class="s t" d="M14.5 9a4 4 0 0 1 0 6M17.5 6a8 8 0 0 1 0 12"/>',
    image: '<rect class="t" x="2.5" y="4" width="19" height="16" rx="2.5"/><circle cx="8" cy="9" r="2"/><path d="M2.5 17l6-6 4 4 3-3 6 6V18a2 2 0 0 1-2 2h-15a2 2 0 0 1-2-2Z"/>',
    refresh: '<path class="s" d="M19 12.5A7 7 0 1 1 15.5 6"/><path d="M14 2.5l6 2.6-4 5Z"/>',
    undo: '<path class="s" d="M5.5 10H15a5 5 0 0 1 0 10h-3"/><path d="M8.5 5v10l-5-5Z"/>',
    moon: '<path d="M20.5 14.6A8.5 8.5 0 1 1 9.4 3.5a7 7 0 0 0 11.1 11.1Z"/>',
    sun: '<circle cx="12" cy="12" r="4.5"/><g class="t"><rect x="11" y="1.5" width="2" height="3.5" rx="1"/><rect x="11" y="19" width="2" height="3.5" rx="1"/><rect x="1.5" y="11" width="3.5" height="2" rx="1"/><rect x="19" y="11" width="3.5" height="2" rx="1"/><rect x="11" y="1.5" width="2" height="3.5" rx="1" transform="rotate(45 12 12)"/><rect x="11" y="19" width="2" height="3.5" rx="1" transform="rotate(45 12 12)"/><rect x="1.5" y="11" width="3.5" height="2" rx="1" transform="rotate(45 12 12)"/><rect x="19" y="11" width="3.5" height="2" rx="1" transform="rotate(45 12 12)"/></g>',
    grid: '<rect x="3" y="3" width="8" height="8" rx="2"/><rect class="t" x="13" y="3" width="8" height="8" rx="2"/><rect class="t" x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/>',
    list: '<circle cx="4.5" cy="6" r="2"/><circle cx="4.5" cy="12" r="2"/><circle cx="4.5" cy="18" r="2"/><g class="t"><rect x="9" y="5" width="12" height="2" rx="1"/><rect x="9" y="11" width="12" height="2" rx="1"/><rect x="9" y="17" width="12" height="2" rx="1"/></g>',
    inbox: '<path class="t" d="M6 4h12l3.5 9H3.5Z"/><path d="M2.5 13h5.5a4 4 0 0 0 8 0h5.5v5.5a2 2 0 0 1-2 2h-15a2 2 0 0 1-2-2Z"/>',
    turn: '<path class="s" d="M5 19v-5a5 5 0 0 1 5-5h6"/><path d="M15 4l6 5-6 5Z"/>',
    pause: '<rect x="6" y="4.5" width="4" height="15" rx="1.5"/><rect x="14" y="4.5" width="4" height="15" rx="1.5"/>',
    folder: '<path class="t" d="M2.5 6a2 2 0 0 1 2-2h5l2 2.5h8a2 2 0 0 1 2 2V9h-19Z"/><path d="M2.5 9h19v9a2 2 0 0 1-2 2h-15a2 2 0 0 1-2-2Z"/>',
    music: '<rect x="15.5" y="3" width="2.5" height="13" rx="1"/><circle cx="14" cy="17" r="3.5"/><path class="t" d="M18 3l3.5 2v3.5L18 7Z"/><circle class="t" cx="6.5" cy="19" r="2.5"/>',
    bulb: '<circle cx="12" cy="10" r="6.5"/><rect class="t" x="9" y="17" width="6" height="2.2" rx="1.1"/><rect class="t" x="10" y="20" width="4" height="2" rx="1"/>',
    pin: '<path fill-rule="evenodd" d="M12 22s-7-5.8-7-12a7 7 0 0 1 14 0c0 6.2-7 12-7 12Zm0-14.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5Z"/>',
    chart: '<rect class="t" x="3.5" y="11" width="4" height="9" rx="1.2"/><rect x="10" y="4" width="4" height="16" rx="1.2"/><rect class="t" x="16.5" y="8" width="4" height="12" rx="1.2"/>',
    gear: '<path fill-rule="evenodd" d="M10.5 2h3l.6 2.6 2.2 1 2.3-1.4 2.1 2.1-1.4 2.3 1 2.2 2.6.6v3l-2.6.6-1 2.2 1.4 2.3-2.1 2.1-2.3-1.4-2.2 1-.6 2.6h-3l-.6-2.6-2.2-1-2.3 1.4-2.1-2.1 1.4-2.3-1-2.2L1.5 13.5v-3l2.6-.6 1-2.2L3.7 5.4l2.1-2.1 2.3 1.4 2.2-1Zm1.5 6.5a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7Z"/>',
    check: '<path class="s" d="M4.5 12.5l5 5L20 7"/>',
    warn: '<path fill-rule="evenodd" d="M10.3 3.6a2 2 0 0 1 3.4 0l8 14A2 2 0 0 1 20 20.5H4a2 2 0 0 1-1.7-2.9Zm.4 5.4v5.5h2.6V9Zm0 7v2.6h2.6V16Z"/>',
    rocket: '<path d="M14 3.5c3-1.3 6.5-1 6.5-1s.3 3.5-1 6.5L12.5 16 8 11.5Z"/><path class="t" d="M8 11.5H4l3-4h5Zm4.5 4.5V20l4-3v-5Z"/>',
  };
  const MAP = {
    '✍️': 'pen', '✍': 'pen', '✎': 'pen', '📝': 'pen', '🤖': 'bot', '🧠': 'spark', '✨': 'spark', '🆕': 'spark', '🗂️': 'archive', '🗂': 'archive', '🗄️': 'archive', '🗄': 'archive',
    '🗑️': 'trash', '🗑': 'trash', '📄': 'file', '🧾': 'file', '📃': 'file', '📥': 'inbox', '⬇️': 'download', '⬇': 'download', '▶️': 'play', '▶': 'play', '🔍': 'search', '🔎': 'search',
    '👤': 'user', '🙂': 'user', '🔗': 'link', '💬': 'chat', '♥': 'heart', '♡': 'heart', '❤️': 'heart', '★': 'starf', '☆': 'star', '⭐': 'starf', '🎬': 'film', '🎞️': 'film', '🎞': 'film',
    '📱': 'phone', '📋': 'clip', '🏷️': 'tag', '🏷': 'tag', '🔊': 'sound', '🔈': 'sound', '🖼️': 'image', '🖼': 'image', '↻': 'refresh', '🔄': 'refresh', '↺': 'undo', '↩︎': 'undo', '↩️': 'undo', '↩': 'undo',
    '☾': 'moon', '🌙': 'moon', '☀︎': 'sun', '☀️': 'sun', '☀': 'sun', '▦': 'grid', '☰': 'list', '↪': 'turn', '❚❚': 'pause', '📁': 'folder', '📂': 'folder', '🎵': 'music', '🎶': 'music',
    '💡': 'bulb', '📌': 'pin', '📍': 'pin', '📊': 'chart', '📈': 'chart', '⚙️': 'gear', '⚙': 'gear', '✅': 'check', '⚠️': 'warn', '⚠': 'warn', '🚀': 'rocket',
  };
  const NUM = { '①': 1, '②': 2, '③': 3, '④': 4, '⑤': 5, '⑥': 6, '⑦': 7, '⑧': 8, '⑨': 9 };
  const keys = [...Object.keys(MAP), ...Object.keys(NUM)].sort((a, b) => b.length - a.length).map((k) => k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'));
  const RE = new RegExp('(' + keys.join('|') + ')\\uFE0F?( ?)', 'g');
  const svg = (n) => `<span class="ict ic-${n}"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true">${P[n]}</svg></span>`;
  window.odIcon = svg;
  const SKIP = 'script,style,textarea,option,select,.xphone,.xfc,[contenteditable],.ic,.ict';
  function fixNode(t) {
    const s = t.nodeValue; RE.lastIndex = 0;
    if (!s || !RE.test(s)) return;
    const el = t.parentElement; if (!el || el.closest(SKIP)) return;
    RE.lastIndex = 0;
    const html = s.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c])).replace(RE, (m, k) => NUM[k] ? `<span class="ic-n">${NUM[k]}</span>` : svg(MAP[k] || MAP[k + '️'] || 'spark'));
    const span = document.createElement('span'); span.className = 'ic-wrap'; span.innerHTML = html;
    t.replaceWith(...span.childNodes);
  }
  function scan(root) {
    if (root.nodeType === 3) return fixNode(root);
    if (root.nodeType !== 1 || root.closest?.(SKIP)) return;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); const list = [];
    while (w.nextNode()) list.push(w.currentNode);
    list.forEach(fixNode);
  }
  // Logo（方案 C · 刻度）：三根由矮到高的刻度线，最高那根是渐变色、顶上一颗红点
  const LOGO = '<svg class="od-logo" viewBox="0 0 64 64" aria-hidden="true"><defs><linearGradient id="odgL" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7C9BFF"/><stop offset=".5" stop-color="#F1A3CB"/><stop offset="1" stop-color="#FFB27E"/></linearGradient><linearGradient id="odgD" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF7A2F"/><stop offset=".5" stop-color="#FF6FA4"/><stop offset="1" stop-color="#3E7BFA"/></linearGradient></defs><rect width="64" height="64" rx="18" class="lg-bg"/><rect x="15" y="37" width="6" height="13" rx="3" class="lg-t" opacity=".55"/><rect x="25" y="31" width="6" height="19" rx="3" class="lg-t" opacity=".8"/><rect x="36" y="20" width="7" height="30" rx="3.5" class="lg-hi"/><circle cx="39.5" cy="13.5" r="4" fill="#F0313E"/></svg>';
  function logo() { const d = document.querySelector('.brand .dot'); if (d && !d.querySelector('svg')) { d.innerHTML = LOGO; d.classList.add('has-logo'); } }
  function boot() {
    logo(); scan(document.body);
    new MutationObserver((ms) => { for (const m of ms) { if (m.type === 'characterData') fixNode(m.target); else m.addedNodes.forEach(scan); } })
      .observe(document.body, { childList: true, subtree: true, characterData: true });
  }
  if (document.body) boot(); else document.addEventListener('DOMContentLoaded', boot);
})();
