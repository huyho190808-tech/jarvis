// Reads the chat list. It opens a chat or focuses the text box only when JARVIS asks.
// It never presses send: JARVIS presses Enter after the user confirms.
const SITES = {
  "web.whatsapp.com": ["whatsapp", '#pane-side [role="row"], #pane-side [role="listitem"]'],
  "www.facebook.com": ["messenger", 'a[href*="/messages/t/"], a[href*="/messages/e2ee/t/"]'],
  "www.instagram.com": ["instagram", '[role="listitem"]'],
  "chat.zalo.me": ["zalo", '#conversationList .msg-item, .msg-item, [class*="conv-item"]'],
  "mail.google.com": ["gmail", null],
};
const BOXES = {
  messenger: '[role="main"] [contenteditable="true"][role="textbox"]',
  instagram: '[contenteditable="true"][role="textbox"]',
  zalo: '#richInput, [id^="input_line"], #chatInput [contenteditable="true"]',
  gmail: 'div[contenteditable="true"][role="textbox"][g_editable="true"], div[contenteditable="true"][aria-label="Message Body"]',
};
const MESSAGES = {
  messenger: '[role="main"] [role="row"]',
  instagram: '[role="main"] [role="row"], [role="grid"] [role="row"]',
  zalo: '.chat-message, [class*="chat-item"], [id^="bb_msg_id"]',
};
const TIME = /^(\d+\s*(giây|phút|giờ|ngày|tuần|s|m|h|d|w)( trước)?|vài giây|hôm qua|yesterday|\d{1,2}[:\/]\d{2}(\/\d+)?|·)$/i;
// Online status and unread labels are not the person's name or message.
const STATUS = /^(đang hoạt động|hoạt động .{1,30}trước|đang online|online|active( now| .{1,20}ago)?|tin nhắn chưa đọc:?|chưa đọc|unread( message)?:?)$/i;
const norm = s => (s || "").normalize("NFC").toLowerCase().replace(/\s+/g, " ").trim();
const textOf = e => e.innerText || e.textContent || "";
const chatLines = e => { const l = linesOf(e); return l.length > 2 && /^\d{1,2}\+?$/.test(l[l.length - 1]) ? l.slice(0, -1) : l; };  // unread badge
const linesOf = e => textOf(e).split("\n")
  .map(s => s.trim().replace(/\s*·\s*\d+\s*(giây|phút|giờ|ngày|tuần|s|m|h|d|w)( trước)?$/i, "").trim()).filter(s => s && !TIME.test(s) && !STATUS.test(s.normalize("NFC")));

// One element per chat: the selectors can also match parts inside a row, which looked like several people.
function rowsOf(doc, host) {
  const [site, selector] = SITES[host];
  let all = site === "zalo" ? [...doc.querySelectorAll(".msg-item")] : [];
  if (!all.length) all = [...doc.querySelectorAll(selector)];
  return all.filter(e => !all.some(o => o !== e && o.contains && o.contains(e)));
}

function readChats(doc, host, path) {
  const [site, selector] = SITES[host] || [];
  if (!selector || (site === "messenger" && !path.startsWith("/messages")) || (site === "instagram" && !path.startsWith("/direct"))) return null;
  const found = rowsOf(doc, host).slice(0, 20);
  const rows = found.map(e => textOf(e).replace(/\s+/g, " ").trim().slice(0, 200)).filter(Boolean);
  const items = found.map(chatLines).filter(l => l.length).map(l => [l[0], l.slice(1).join(" ").slice(0, 160)]);
  const count = /^\((\d+)\+?\)/.exec(doc.title);
  return {site, rows, items, unread: count ? Number(count[1]) : 0};
}

// "group", "person" or "unknown". Only Zalo has an id to go by (group ids start with g).
// Elsewhere a "Name: message" preview marks a group; no mark does not prove it is one person.
function kindOf(row, site) {
  if (site === "zalo") {
    const e = row.getAttribute?.("anim-data-id") ? row : row.querySelector?.("[anim-data-id]") || row.closest?.("[anim-data-id]");
    const id = e?.getAttribute("anim-data-id") || "";
    if (/^g\d+/.test(id)) return "group";
    if (/^\d+$/.test(id)) return "person";
  }
  const preview = linesOf(row).slice(1).join(" ").normalize("NFC");
  return /^(?!(?:Bạn|You)[ :])\p{Lu}[\p{L}\p{M}]*( [\p{L}\p{M}]+){0,2}: /u.test(preview) ? "group" : "unknown";
}

// Signs of a group in the chat that is open now.
function groupOpen(doc, site, selector) {
  if (site === "zalo" && doc.querySelector("#header .threadChat.group")) return true;
  return [...doc.querySelectorAll("h1, h2, h3, span, div")].some(e => {
    const s = norm(e.textContent);
    if (e.closest(selector)) return false;
    if (/^(thành viên trong đoạn chat|chat members)$/.test(s)) return true;
    const top = e.getBoundingClientRect().top;
    return /^\d+ (thành viên|members)$/.test(s) && top >= 0 && top < 180;
  });
}

// Which chats the spoken name means. One person is the default; a group only when "nhóm ..." is said.
function pick(rows, asked, anyKind) {
  const raw = norm(asked), bare = raw.replace(/^(nhóm chat|nhóm|group chat|group) /, "");
  const exact = rows.filter(r => norm(r.name) === raw);
  if (anyKind || (bare !== raw && exact.length)) return {hits: exact, any: true};  // the chat's own full name
  const wantGroup = bare !== raw;
  const named = rows.filter(r => norm(r.name).includes(bare));
  const best = list => { const e = list.filter(r => norm(r.name) === bare); return e.length ? e : list; };
  if (wantGroup) {
    const known = named.filter(r => r.kind === "group");
    return {hits: best(known.length ? known : named.filter(r => r.kind === "unknown")), wantGroup};
  }
  const single = named.filter(r => r.kind !== "group"), groups = named.filter(r => r.kind === "group");
  // A group with exactly this name beats a longer name that only contains it: ask instead of guessing.
  const clash = groups.some(r => norm(r.name) === bare) && !single.some(r => norm(r.name) === bare);
  return clash || !single.length ? {hits: [], groups: groups.map(r => r.name)} : {hits: best(single)};
}

// The open chat is this person's only if their exact name is shown at the top, outside the chat list.
function headerIs(doc, rowSelector, name) {
  const listRight = Math.max(0, ...[...doc.querySelectorAll(rowSelector)].map(e => e.getBoundingClientRect?.().right || 0));
  return [...doc.querySelectorAll("h1, h2, h3, span, div")].some(e => {
    if (norm(e.textContent) !== norm(name) || e.closest(rowSelector)) return false;
    const r = e.getBoundingClientRect();
    return r.width > 0 && r.top >= 0 && r.top < 180 && r.left >= listRight;  // not a name above the list
  });
}

async function run(doc, host, task, pause = 2000) {
  const [site, selector] = SITES[host];
  const box = () => BOXES[site] && doc.querySelector(BOXES[site]);
  // Some sites draw typed emoji as pictures; their alt text is the emoji.
  const typed = n => n.nodeType === 3 ? n.data : n.tagName === "IMG" ? n.alt || "" : [...n.childNodes].map(typed).join("");
  const boxText = () => norm(!box() ? "" : box().querySelector?.("img[alt]") ? typed(box()) : textOf(box()));
  const squash = s => s.replace(/\s/g, "");
  const same = () => site === "gmail" ? squash(boxText()).startsWith(squash(norm(task.text)))  // a signature may follow
    : squash(boxText()) === squash(norm(task.text));
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const rightChat = () => site === "gmail" || (headerIs(doc, selector, task.name)
    && !(task.single && groupOpen(doc, site, selector)));  // a group with the same name was opened

  if (task.kind === "ping") return {ok: true};
  if (task.kind === "open") {
    let rows = [];
    for (let i = 0; i < 10 && !rows.length; i++) {
      rows = rowsOf(doc, host).map(e => ({row: e, name: linesOf(e)[0] || "", kind: kindOf(e, site)})).filter(r => r.name);
      if (!rows.length) await wait(pause / 2);
    }
    if (!rows.length) return {ok: false, error: "Could not find the chat list on this page"};
    const {hits, groups, wantGroup, any} = pick(rows, task.name, task.anyKind);
    if (groups?.length) return {ok: false, groups: groups.slice(0, 5)};
    if (!hits.length) return {ok: false, error: "No chat with that name in the list"};
    if (hits.length > 1) return {ok: false, choices: hits.slice(0, 5).map(r => r.name)};
    const {row, name, kind} = hits[0];
    for (const type of ["mousedown", "mouseup"]) row.dispatchEvent(new (doc.defaultView.MouseEvent)(type, {bubbles: true}));
    row.click();
    await wait(pause);
    if (!headerIs(doc, selector, name)) return {ok: false, error: "Could not make sure the right chat opened"};
    const found = groupOpen(doc, site, selector) ? "group" : kind;
    if (found === "group" && !wantGroup && !any) return {ok: false, groups: [name]};
    return {ok: true, name, chat: found};
  }
  if (task.kind === "read") {
    if (!rightChat()) return {ok: false, error: "A different chat is open"};
    let messages = [];
    for (let i = 0; i < 8 && !messages.length; i++) {  // the history may still be loading
      const all = [...doc.querySelectorAll(MESSAGES[site])];
      messages = all.filter(e => !all.some(o => o !== e && o.contains?.(e)))  // one element per message
        .map(e => linesOf(e).join(": ").slice(0, 300)).filter(Boolean).slice(-8);
      if (!messages.length) await wait(pause / 2);
    }
    return messages.length ? {ok: true, messages} : {ok: false, error: "Could not find the messages on this page"};
  }
  if (task.kind === "focus") {
    if (!rightChat() || !box()) return {ok: false, error: "Chat or text box not found"};
    if (boxText()) return {ok: false, error: "The text box already has text in it"};
    box().focus();
    return {ok: true};
  }
  if (task.kind === "check") {
    for (let i = 0; i < 10 && !same(); i++) await wait(pause / 2);
    if (!rightChat() || !box() || !same()) return {ok: false, error: "The chat or the text changed, so nothing was sent"};
    box().focus();
    return doc.hasFocus() ? {ok: true} : {ok: false, error: "Click inside the chat page first, then try again"};
  }
  if (task.kind === "sent") return {ok: site === "gmail" ? !box() : !!box() && !boxText()};
  return {ok: false, error: "Unknown task"};
}

if (typeof module !== "undefined") module.exports = {readChats, headerIs, kindOf, pick, run};
else {
  const [site] = SITES[location.host] || [];
  const tell = data => new Promise(r => chrome.runtime.sendMessage(data, r));
  setInterval(() => {
    const data = readChats(document, location.host, location.pathname);
    if (data) tell(data);
  }, 10000);
  let working = false;
  setInterval(async () => {
    if (!site || working || document.visibilityState !== "visible") return;
    working = true;
    try {
      const task = (await tell({poll: true, site}))?.task;
      if (task) await tell({id: task.id, result: await run(document, location.host, task)});
    } finally {
      working = false;
    }
  }, 1000);
}
