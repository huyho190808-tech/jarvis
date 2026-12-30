const api = globalThis.browser || chrome;
function act(c) {
  const seen = e => e.offsetParent !== null;
  const links = () => {
    const main = [...document.querySelectorAll('a h3')].map(h => h.closest('a'));
    return (main.length ? main : [...document.links]).filter(a => seen(a) && a.innerText.trim());
  };
  if (c.action === 'read') return {ok: true, title: document.title, text: document.body.innerText.slice(0, 6000),
    links: links().slice(0, 30).map((a, i) => `${i + 1}. ${a.innerText.trim().slice(0, 80)}`)};
  if (c.action === 'open') {
    const a = links()[c.number - 1];
    if (!a) return {ok: false, error: 'No such result'};
    location.href = a.href; return {ok: true};
  }
  const t = c.target.toLowerCase();
  const has = e => [e.innerText, e.value, e.placeholder, e.name, e.ariaLabel, e.labels?.[0]?.innerText]
    .some(s => String(s || '').toLowerCase().includes(t));
  const q = c.action === 'fill' ? 'input:not([type=password]):not([type=hidden]),textarea' : 'button,a,[role=button],input[type=submit]';
  const el = [...document.querySelectorAll(q)].find(e => seen(e) && has(e));
  if (!el) return {ok: false, error: 'Not found'};
  if (c.action === 'click') el.click();
  else {
    el.focus();
    // React pages ignore a plain "el.value =", so use the browser's own setter.
    const set = Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), 'value')?.set;
    if (set) set.call(el, c.value); else el.value = c.value;
    for (const type of ['input', 'change']) el.dispatchEvent(new Event(type, {bubbles: true}));
  }
  return {ok: true};
}
let result = null, busy = false;
async function tick() {
  if (busy) return;
  busy = true;
  try {
    api.runtime.getPlatformInfo(() => {});
    const r = await fetch('http://127.0.0.1:5056/', {method: 'POST', body: JSON.stringify({result})});
    result = null;
    const c = await r.json();
    if (c) {
      try {
        const [tab] = await api.tabs.query({active: true, lastFocusedWindow: true});
        const [out] = await api.scripting.executeScript({target: {tabId: tab.id}, func: act, args: [c]});
        result = out.result;
      } catch (e) { result = {ok: false, error: String(e)}; }
    }
  } catch (e) { result = null; }
  busy = false;
}
setInterval(tick, 800);
api.alarms.create('wake', {periodInMinutes: 1});
api.alarms.onAlarm.addListener(tick);
api.runtime.onStartup.addListener(tick);
