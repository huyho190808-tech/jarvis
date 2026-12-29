// Reads only the chat list. It never clicks, types or opens a chat.
const SITES = {
  "web.whatsapp.com": ["whatsapp", '#pane-side [role="row"], #pane-side [role="listitem"]'],
  "www.facebook.com": ["messenger", 'a[href*="/messages/t/"], a[href*="/messages/e2ee/t/"]'],
  "www.instagram.com": ["instagram", '[role="listitem"]'],
};
function readChats(doc, host, path) {
  const [site, selector] = SITES[host] || [];
  if (!site || (site === "messenger" && !path.startsWith("/messages")) || (site === "instagram" && !path.startsWith("/direct"))) return null;
  const rows = [...doc.querySelectorAll(selector)].slice(0, 20)
    .map(e => (e.innerText || e.textContent || "").replace(/\s+/g, " ").trim().slice(0, 200)).filter(Boolean);
  const count = /^\((\d+)\+?\)/.exec(doc.title);
  return {site, rows, unread: count ? Number(count[1]) : 0};
}
if (typeof module !== "undefined") module.exports = readChats;
else setInterval(() => {
  const data = readChats(document, location.host, location.pathname);
  if (data) chrome.runtime.sendMessage(data);
}, 10000);
