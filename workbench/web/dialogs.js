// 独立于 #modal，二次确认不重建正在编辑的面板。
function odForm(title, message, action, fields = [], { danger = false, note = '' } = {}) {
  // 重复点击不能叠加授权，也不能让等待中的操作自动继续。
  if (document.getElementById('odDialog')) return Promise.resolve(null);
  const dialog = document.createElement('dialog');
  dialog.id = 'odDialog';
  dialog.className = 'mbox';
  dialog.setAttribute('aria-labelledby', 'odTitle');
  dialog.dataset.tone = danger ? 'danger' : note ? 'notice' : 'default';
  const icon = danger ? 'warn' : note ? 'spark' : fields.length ? 'pen' : 'check';
  dialog.innerHTML = `<form novalidate>
    <div class="od-dialog-heading"><span class="od-dialog-mark" aria-hidden="true">${odIcon(icon)}</span><h2 id="odTitle"></h2></div>
    <p id="odMessage"></p>
    <div class="od-dialog-fields"></div>
    <p id="odNote"></p>
    <div class="od-dialog-actions">
      <button class="btn" id="odCancel" type="button">取消</button>
      <button class="btn primary" id="odAccept" type="submit"></button>
    </div>
  </form>`;

  const get = selector => dialog.querySelector(selector);
  const cancel = get('#odCancel');
  get('#odTitle').textContent = title;
  get('#odMessage').textContent = message;
  get('#odNote').textContent = note;
  get('#odAccept').textContent = action;
  const describedBy = [message && 'odMessage', note && 'odNote'].filter(Boolean).join(' ');
  if (describedBy) dialog.setAttribute('aria-describedby', describedBy);

  const inputs = fields.map(({ key, label, type = 'text', value = '', placeholder = '' }) => {
    const row = document.createElement('label');
    row.textContent = label;
    const field = document.createElement(type === 'textarea' ? 'textarea' : 'input');
    if (type !== 'textarea') field.type = type;
    field.name = key;
    field.value = value;
    field.placeholder = placeholder;
    field.autocomplete = 'off';
    if (type === 'password') field.spellcheck = false;
    row.append(field);
    get('.od-dialog-fields').append(row);
    return field;
  });
  (inputs[0] || cancel).autofocus = true;

  return new Promise(resolve => {
    const previous = document.activeElement;
    const finish = result => {
      if (!dialog.open) return;
      window.removeEventListener('keydown', escape, true);
      dialog.close();
      dialog.remove();
      if (previous?.isConnected && previous !== document.body) previous.focus({ preventScroll: true });
      resolve(result);
    };
    function escape(event) {
      if (event.key !== 'Escape' || event.isComposing) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      finish(null);
    }
    window.addEventListener('keydown', escape, true);
    dialog.onkeydown = event => event.stopPropagation();
    dialog.oncancel = event => { event.preventDefault(); finish(null); };
    cancel.onclick = () => finish(null);
    const outside = event => {
      const r = dialog.getBoundingClientRect();
      return event.target === dialog && (event.clientX < r.left || event.clientX > r.right ||
        event.clientY < r.top || event.clientY > r.bottom);
    };
    let downOutside = false;
    dialog.onpointerdown = event => { downOutside = outside(event); };
    dialog.onclick = event => {
      event.stopPropagation();
      if (downOutside && outside(event)) finish(null);
    };
    get('form').onsubmit = event => {
      event.preventDefault();
      finish(Object.fromEntries(inputs.map(input => [input.name, input.value])));
    };
    document.body.append(dialog);
    dialog.showModal();
    if (inputs.length && inputs[0].type === 'text') inputs[0].select();
  });
}

async function odConfirm(title, message, action, options) {
  return (await odForm(title, message, action, [], options)) !== null;
}

async function odInput(title, label, value = '', { type, message = '', action = '保存', note } = {}) {
  const result = await odForm(title, message, action, [{ key: 'value', label, value, type }], { note });
  return result?.value ?? null;
}

// 轨道表单仍由浏览器校验，错误放到当前编辑器里，保留输入值和焦点。
document.addEventListener('invalid', event => {
  const input = event.target;
  const form = input.closest('#trForm');
  const message = form?.querySelector('#cutError, #trError');
  if (!message) return;
  event.preventDefault();
  if (form.querySelector(':invalid') !== input) return;
  const name = input.labels?.[0]?.firstChild?.textContent.trim() || '此项';
  const problem = input.validity.valueMissing ? '请填写' + name :
    input.validity.rangeUnderflow ? name + '不能小于 ' + input.min :
    input.validity.rangeOverflow ? name + '不能大于 ' + input.max :
    '请检查' + name + '的数值';
  message.textContent = problem;
  input.setAttribute('aria-invalid', 'true');
  input.setAttribute('aria-errormessage', message.id);
  input.focus();
  input.addEventListener('input', () => {
    input.removeAttribute('aria-invalid');
    input.removeAttribute('aria-errormessage');
    if (message.textContent === problem) message.textContent = '';
  }, { once: true });
}, true);
