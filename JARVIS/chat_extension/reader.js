// Reads the chat list. It opens a chat or focuses the text box only when JARVIS asks.
// It never presses send: JARVIS presses Enter after the user confirms.
const SITES = {
  "web.whatsapp.com": ["whatsapp", '#pane-side [role="row"], #pane-side [role="listitem"]'],
  "www.facebook.com": ["messenger", 'a[href*="/messages/t/"], a[href*="/messages/e2ee/t/"]'],
  "www.instagram.com": ["instagram", 'a[href^="/direct/t/"], [role="listitem"], [role="button"]'],
  "chat.zalo.me": ["zalo", '#conversationList .msg-item, .msg-item, [class*="conv-item"]'],
  "mail.google.com": ["gmail", "tr.zA"],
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
// Used only when the selectors above find nothing: the text bubbles of the open chat.
const FALLBACK = {
  messenger: '[role="main"] div[dir="auto"]',
  instagram: '[role="main"] div[dir="auto"]',
};
// Pages outside these paths (the Facebook feed, an Instagram profile) are never read.
const PATHS = {messenger: "/messages", instagram: "/direct"};
const onPage = (site, path) => !PATHS[site] || path.startsWith(PATHS[site]);
const TIME = /^(\d+\s*(giây|phút|giờ|ngày|tuần|s|m|h|d|w)( trước)?|vài giây|hôm qua|yesterday|\d{1,2}[:\/]\d{2}(\/\d+)?|·)$/i;
// Online status and unread labels are not the person's name or message.
const STATUS = /^(đang hoạt động|hoạt động .{1,30}trước|đang online|online|active( now| .{1,20}ago)?|tin nhắn chưa đọc:?|chưa đọc|unread( message)?:?)$/i;
const norm = s => (s || "").normalize("NFKC").toLowerCase().replace(/\s+/g, " ").trim();
const textOf = e => e.innerText || e.textContent || "";
const chatLines = e => { const l = linesOf(e); return l.length > 2 && /^\d{1,2}\+?$/.test(l[l.length - 1]) ? l.slice(0, -1) : l; };  // unread badge
const linesOf = e => textOf(e).split("\n")
  .map(s => s.trim().replace(/\s*·\s*\d+\s*(giây|phút|giờ|ngày|tuần|s|m|h|d|w)( trước)?$/i, "").trim()).filter(s => s && !TIME.test(s) && !STATUS.test(s.normalize("NFC")));

const rectOf = e => { const r = e.getBoundingClientRect?.(); return r && r.width > 0 ? r : null; };
const widthOf = doc => doc.defaultView?.innerWidth || 0;
const outer = all => all.filter(e => !all.some(o => o !== e && o.contains?.(e)));

const rawLines = e => textOf(e).split("\n").filter(s => s.trim()).length;

// Instagram has no links or list roles to go by: a chat is a wide, short, left-hand row with a picture and text.
function isThread(e, doc) {
  const r = rectOf(e), width = widthOf(doc);
  return !!r && r.width >= 200 && r.height >= 40 && r.height <= 130 && (!width || r.left < width * 0.25)
    && !!e.querySelector?.('img, canvas, [style*="background-image"]') && rawLines(e) >= 2 && linesOf(e).length >= 1;
}

// One element per chat: the selectors can also match parts inside a row, which looked like several people.
function rowsOf(doc, host) {
  const [site, selector] = SITES[host];
  // Zalo: the list first, so that a message in the open chat is never taken for a chat row.
  let all = site === "zalo" ? [...doc.querySelectorAll("#conversationList .msg-item")] : [];
  if (site === "zalo" && !all.length) all = [...doc.querySelectorAll(".msg-item:not(.chat-message)")];
  if (!all.length) all = [...doc.querySelectorAll(selector)];
  if (site === "instagram") all = all.filter(e => isThread(e, doc));
  // A link to a chat inside the open conversation (its header, a shared message) is not a list row.
  if (site === "messenger") {
    const aside = all.filter(e => !e.closest?.('[role="main"]'));
    if (aside.length) all = aside;
  }
  let rows = outer(all);
  // Zalo renamed its classes, or shows search results: go by the shape of a chat row instead.
  if (site === "zalo" && !rows.some(e => rectOf(e) && rawLines(e) >= 2))
    rows = outer([...doc.querySelectorAll("div")].filter(e => isThread(e, doc)));
  return rows;
}

// Gmail: one table row per mail. Read only when asked, never on a timer.
function mailList(doc) {
  const found = [...doc.querySelectorAll("tr.zA")].filter(rectOf).slice(0, 20);
  const clean = s => (s || "").replace(/\s+/g, " ").replace(/^ ?- /, "").trim();
  const mails = found.map(tr => {
    const part = s => tr.querySelector(s);
    const from = clean(part(".yW [name]")?.getAttribute("name") || part(".yW")?.textContent);
    const about = [part(".bog"), part(".y2")].map(e => clean(e?.textContent)).filter(Boolean).join(" - ");
    return {from, about: about.slice(0, 160), unread: /(^| )zE( |$)/.test(tr.className)};
  }).filter(m => m.from || m.about);
  return {site: "gmail", items: mails.map(m => [m.from, m.about]),
    rows: mails.map(m => `${m.unread ? "Chưa đọc | " : ""}${m.from} | ${m.about}`.slice(0, 200))};
}

function chatList(doc, host) {
  const found = rowsOf(doc, host).slice(0, 20);
  const rows = found.map(e => textOf(e).replace(/\s+/g, " ").trim().slice(0, 200)).filter(Boolean);
  const items = found.map(chatLines).filter(l => l.length).map(l => [l[0], l.slice(1).join(" ").slice(0, 160)]);
  const count = /^\((\d+)\+?\)/.exec(doc.title);
  return {site: SITES[host][0], rows, items, unread: count ? Number(count[1]) : 0};
}

function readChats(doc, host, path) {
  const [site] = SITES[host] || [];
  return !site || site === "gmail" || !onPage(site, path) ? null : chatList(doc, host);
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
function groupOpen(doc, host) {
  const [site] = SITES[host], rows = rowsOf(doc, host);
  if (site === "zalo" && doc.querySelector("#header .threadChat.group")) return true;
  return [...doc.querySelectorAll("h1, h2, h3, span, div")].some(e => {
    const s = norm(e.textContent);
    const members = /^(thành viên trong đoạn chat|chat members)$/.test(s), count = /^\d+ (thành viên|members)$/.test(s);
    if (!(members || count) || rows.some(r => r.contains(e))) return false;
    const top = e.getBoundingClientRect().top;
    return members || (top >= 0 && top < 180);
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

// Right edge of the chat list. Links to chats inside the open conversation do not count.
function listRight(doc, rows) {
  const width = widthOf(doc);
  return Math.max(0, ...rows.map(rectOf).filter(r => r && (!width || r.left < width * 0.45)).map(r => r.right));
}

// The open chat is this person's only if their exact name is shown at the top, outside the chat list.
function headerIs(doc, host, name) {
  const rows = rowsOf(doc, host);
  const box = boxOf(doc, SITES[host][0]), typing = box && rectOf(box);
  // Without a list to measure, the message box shows where the open conversation is.
  const edge = listRight(doc, rows) || (typing ? Math.max(1, typing.left - 250) : Infinity);
  return [...doc.querySelectorAll("h1, h2, h3, span, div")].some(e => {
    if (norm(e.textContent) !== norm(name) || rows.some(r => r.contains(e))) return false;
    const r = e.getBoundingClientRect();
    const inHeader = SITES[host][0] === "zalo" && !!e.closest("#header");  // Zalo's own title bar
    return r.width > 0 && r.top >= 0 && r.top < 180 && (inHeader || r.left >= edge);  // not a name above the list
  });
}

const boxOf = (doc, site) => BOXES[site] && doc.querySelector(BOXES[site]);

const CALL = {voice: /gọi thoại|voice call|audio call|^gọi điện|^gọi$/i, video: /gọi video|cuộc gọi video|video (call|chat)/i};
const labelOf = e => (e.getAttribute("aria-label") || e.getAttribute("title") || e.getAttribute("alt") || "").normalize("NFC").trim();

// The call button in the title bar of the open conversation.
function callButton(doc, host, video) {
  const box = boxOf(doc, SITES[host][0]), typing = box && rectOf(box);
  return [...doc.querySelectorAll("[aria-label], [title], [alt]")].find(e => {
    const r = rectOf(e), label = labelOf(e);
    return !!r && r.top >= 0 && r.top < 180 && !!typing && r.left >= typing.left - 250
      && CALL[video ? "video" : "voice"].test(label) && (video || !/video/i.test(label));
  });
}

// Page structure for bug reports. No message text and no names, except where the asked name appears.
function diagnose(doc, host, name) {
  const [site] = SITES[host];
  const place = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round).join(","); };
  const tag = e => e.tagName.toLowerCase() + (e.id ? "#" + e.id.replace(/\d+/g, "N") : "")
    + (e.getAttribute("role") ? `[${e.getAttribute("role")}]` : "")
    + (typeof e.className === "string" && e.className ? "." + e.className.trim().split(/\s+/).slice(0, 3).join(".") : "");
  const chain = e => { const out = []; for (let n = e; n && n !== doc.body && out.length < 5; n = n.parentElement) out.push(tag(n)); return out.join(" < "); };
  const count = s => doc.querySelectorAll(s).length;
  const all = [...doc.querySelectorAll("body *")];
  const out = [`site: ${site}`, `path: ${(doc.defaultView.location.pathname || "").replace(/\d+/g, "N")}`,
    `window: ${widthOf(doc)} x ${doc.defaultView.innerHeight}`, `chat rows found: ${rowsOf(doc, host).length}`,
    `message box: ${boxOf(doc, site) ? place(boxOf(doc, site)) : "not found"}`, `messages found: ${messagesOf(doc, host).length}`];
  for (const s of ['[role="button"]', '[role="listitem"]', '[role="row"]', '[role="grid"]', '[role="main"]', '[role="navigation"]',
    'a[href*="/direct/t/"]', 'a[href*="/messages/"]', '[contenteditable="true"]', 'iframe']) out.push(`${s}: ${count(s)}`);
  out.push("-- boxes to type in");
  for (const e of [...doc.querySelectorAll('[contenteditable="true"], textarea')].slice(0, 5)) out.push(`${place(e)} ${chain(e)}`);
  out.push("-- things shaped like a chat row");
  const shaped = all.filter(e => { const r = rectOf(e); return r && r.width >= 200 && r.height >= 40 && r.height <= 130
    && r.left < widthOf(doc) * 0.45 && e.querySelector("img, canvas") && linesOf(e).length >= 2; });
  for (const e of outer(shaped).slice(0, 8)) out.push(`${place(e)} lines=${linesOf(e).length} ${chain(e)}`);
  if (name) {
    out.push("-- where the asked name appears");
    const found = all.filter(e => norm(e.textContent).includes(norm(name)));
    const inner = found.filter(e => !found.some(o => o !== e && e.contains(o)));
    out.push(...(inner.length ? inner.slice(0, 8).map(e => `${place(e)} exact=${norm(e.textContent) === norm(name)} ${chain(e)}`) : ["nowhere"]));
  }
  out.push("-- labelled things at the top");
  for (const e of [...doc.querySelectorAll("[aria-label], [title]")].filter(e => { const r = rectOf(e); return r && r.top < 180; }).slice(0, 20))
    out.push(`${place(e)} ${tag(e)} ${CALL.voice.test(labelOf(e)) || CALL.video.test(labelOf(e)) ? "label=" + labelOf(e) : "label length " + labelOf(e).length}`);
  return out.join("\n");
}

function messagesOf(doc, host) {
  const [site] = SITES[host], rows = rowsOf(doc, host), edge = listRight(doc, rows);
  const inChat = e => {
    if (rows.some(r => r.contains(e))) return false;
    const r = rectOf(e);
    return !r || !edge || r.left >= edge - 5;
  };
  let all = [...doc.querySelectorAll(MESSAGES[site])].filter(inChat);
  if (!all.length && FALLBACK[site] && edge) all = [...doc.querySelectorAll(FALLBACK[site])].filter(e => {
    const r = rectOf(e);
    return !!r && r.top >= 130 && inChat(e) && !e.closest('[contenteditable="true"]');
  });
  return outer(all).map(e => linesOf(e).join(": ").slice(0, 300)).filter(Boolean).slice(-8);  // one element per message
}

// Messenger keeps encrypted chats locked until the PIN is typed in. Only reported when reading failed.
function locked(doc) {
  const asks = [...doc.querySelectorAll('[role="dialog"]')]
    .some(e => /\bPIN\b|khôi phục (đoạn chat|lịch sử)|restore (your )?chat/i.test(textOf(e).normalize("NFC")));
  return asks ? "The page asks for your PIN to restore chats. Type it in the browser, then try again" : "";
}

// Click like a person: on what is in the middle of the row, so a handler on any level gets it.
function press(doc, row, name) {
  const r = row.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + (r.height || 0) / 2;
  let target = doc.elementFromPoint?.(x, y);
  if (!target || !row.contains(target))
    target = [...row.querySelectorAll("*")].filter(e => norm(e.textContent) === norm(name)).pop() || row;
  const win = doc.defaultView;
  for (const type of ["pointerdown", "mousedown", "pointerup", "mouseup", "click"]) {
    const Kind = (type.startsWith("pointer") && win.PointerEvent) || win.MouseEvent;
    target.dispatchEvent(new Kind(type, {bubbles: true, cancelable: true, button: 0, clientX: x, clientY: y}));
  }
}

// The site's own search field, above the chat list.
const searchField = doc => [...doc.querySelectorAll("input")].find(e => rectOf(e)
  && /tìm kiếm|search/i.test(`${e.getAttribute("placeholder")} ${e.getAttribute("aria-label")}`.normalize("NFC")));

function type(doc, field, text) {
  const win = doc.defaultView;
  field.focus();
  Object.getOwnPropertyDescriptor(win.HTMLInputElement.prototype, "value").set.call(field, text);  // React ignores "value ="
  field.dispatchEvent(new win.Event("input", {bubbles: true}));
}

async function run(doc, host, task, pause = 2000) {
  const [site] = SITES[host];
  const box = () => BOXES[site] && doc.querySelector(BOXES[site]);
  // Some sites draw typed emoji as pictures; their alt text is the emoji.
  const typed = n => n.nodeType === 3 ? n.data : n.tagName === "IMG" ? n.alt || "" : [...n.childNodes].map(typed).join("");
  const boxText = () => norm(!box() ? "" : box().querySelector?.("img[alt]") ? typed(box()) : textOf(box()));
  const squash = s => s.replace(/\s/g, "");
  const same = () => site === "gmail" ? squash(boxText()).startsWith(squash(norm(task.text)))  // a signature may follow
    : squash(boxText()) === squash(norm(task.text));
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const rightChat = () => site === "gmail" || (headerIs(doc, host, task.name)
    && !(task.single && groupOpen(doc, host)));  // a group with the same name was opened

  if (task.kind === "ping") return {ok: true};
  if (task.account) {  // never read or send from another Gmail account
    const right = () => (doc.title || "").toLowerCase().includes(task.account);
    for (let i = 0; i < 10 && !right(); i++) await wait(pause / 2);  // the title comes after loading
    if (!right()) return {ok: false, error: "This Gmail tab is not " + task.account};
  }
  if (task.kind === "diagnose") return {ok: true, report: diagnose(doc, host, task.name)};
  if (task.kind === "call") {
    if (!rightChat()) return {ok: false, error: "A different chat is open"};
    let found = callButton(doc, host, task.video);
    for (let i = 0; i < 4 && !found; i++) { await wait(pause / 2); found = callButton(doc, host, task.video); }
    if (!found) return {ok: false, error: "No call button found in this chat"};
    const button = found.closest('button, [role="button"], a') || found;
    if (!button.hasAttribute("tabindex")) button.setAttribute("tabindex", "0");
    button.focus();
    if (doc.activeElement !== button) return {ok: false, error: "Could not select the call button"};
    return doc.hasFocus() ? {ok: true} : {ok: false, error: "Click inside the chat page first, then try again"};
  }
  if (task.kind === "list") {
    const read = () => site === "gmail" ? mailList(doc) : chatList(doc, host);
    let data = read();
    for (let i = 0; i < 10 && !data.items.length; i++) { await wait(pause / 2); data = read(); }
    return data.items.length ? {ok: true, rows: data.rows, items: data.items}
      : {ok: false, error: locked(doc) || "Could not find the chat list on this page"};
  }
  if (task.kind === "open") {
    const scan = () => rowsOf(doc, host).map(e => ({row: e, name: linesOf(e)[0] || "", kind: kindOf(e, site)})).filter(r => r.name);
    let rows = [];
    for (let i = 0; i < 10 && !rows.length; i++) {
      rows = scan();
      if (!rows.length) await wait(pause / 2);
    }
    let {hits, groups, wantGroup, any} = pick(rows, task.name, task.anyKind);
    // the user already has this chat open: its name on top and a box to type in
    const isOpen = !!box() && headerIs(doc, host, task.name);
    if (!hits.length && !groups?.length && isOpen && !groupOpen(doc, host)) return {ok: true, name: task.name, chat: "unknown"};
    const field = !hits.length && !groups?.length && searchField(doc);
    if (field) {  // not among the chats shown: search for it. Only the exact name counts here.
      type(doc, field, task.name.replace(/^(nhóm chat|nhóm|group chat|group) /i, ""));
      for (let i = 0; i < 6 && !hits.length && !groups?.length; i++) {
        await wait(pause / 2);
        const found = pick(scan(), task.name, task.anyKind);
        hits = found.hits.filter(r => norm(r.name) === norm(task.name.replace(/^(nhóm chat|nhóm|group chat|group) /i, "")));
        groups = found.groups; wantGroup = found.wantGroup; any = found.any;
      }
    }
    if (!rows.length && !hits.length) return {ok: false, error: locked(doc) || "Could not find the chat list on this page"};
    if (groups?.length) return {ok: false, groups: groups.slice(0, 5)};
    if (!hits.length) return {ok: false, error: `No chat with that name among the ${rows.length} chats in the list`};
    if (hits.length > 1) return {ok: false, choices: hits.slice(0, 5).map(r => r.name)};
    const {row, name, kind} = hits[0];
    press(doc, row, name);
    await wait(pause);
    for (let i = 0; i < 4 && !headerIs(doc, host, name); i++) await wait(pause / 2);  // a slow page
    if (!headerIs(doc, host, name)) return {ok: false, error: locked(doc) || "Could not make sure the right chat opened"};
    const found = groupOpen(doc, host) ? "group" : kind;
    if (found === "group" && !wantGroup && !any) return {ok: false, groups: [name]};
    return {ok: true, name, chat: found};
  }
  if (task.kind === "read") {
    if (!rightChat()) return {ok: false, error: "A different chat is open"};
    let messages = [];
    for (let i = 0; i < 8 && !messages.length; i++) {  // the history may still be loading
      messages = messagesOf(doc, host);
      if (!messages.length) await wait(pause / 2);
    }
    return messages.length ? {ok: true, messages} : {ok: false, error: locked(doc) || "Could not find the messages on this page"};
  }
  if (task.kind === "focus") {
    if (!rightChat() || !box()) return {ok: false, error: "Chat or text box not found"};
    if (boxText() && task.text && same()) return {ok: true, typed: true};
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

if (typeof module !== "undefined") module.exports = {diagnose, callButton, readChats, mailList, headerIs, messagesOf, kindOf, pick, run};
else {
  const [site] = SITES[location.host] || [];
  const tell = data => new Promise(r => chrome.runtime.sendMessage(data, r));
  setInterval(() => {
    const data = readChats(document, location.host, location.pathname);
    if (data) tell(data);
  }, 10000);
  let working = false;
  setInterval(async () => {
    if (!site || working || document.visibilityState !== "visible" || !onPage(site, location.pathname)) return;
    working = true;
    try {
      const task = (await tell({poll: true, site}))?.task;
      if (task) await tell({id: task.id, result: await run(document, location.host, task)});
    } finally {
      working = false;
    }
  }, 1000);
}
