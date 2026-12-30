"""Read one chat and draft messages in the browser. Nothing is read or sent until the user confirms.
Chat text is shown and spoken by JARVIS itself; it is never given to the AI."""
import time, unicodedata, urllib.parse
import config, tools, features, chatreader

SITES = {"zalo": ("https://chat.zalo.me/", "zalo"), "messenger": ("https://www.facebook.com/messages", "messenger"),
         "instagram": ("https://www.instagram.com/direct/inbox/", "instagram"),
         "gmail": ("https://mail.google.com/", "mail")}
NOTES = {}  # confirmation description -> what to say if the user cancels

def vi():
    return config.settings["language"] in ("vi", "auto")

def t(v, e):
    return v if vi() else e

def norm(s):
    return " ".join(unicodedata.normalize("NFC", str(s)).lower().split())

def _browser_title(title, word):
    title = title.lower()  # never the Zalo desktop app or another program with the same word
    return word in title and any(b in title for b in ("chrome", "edge", "cốc cốc", "coc coc"))

def _window(word):
    return next((h for h, title in tools.windows() if _browser_title(title, word)), None)

def _show(site):
    """Bring the site's browser tab up and wait for the extension in it."""
    url, word = SITES[site]
    features.hud("mini")
    h = _window(word)
    if h:
        tools._activate(h)
        if chatreader.ask_page(site, {"kind": "ping"}, 4).get("ok"):
            return {"ok": True}
    if not tools.open_url(url)["ok"]:
        return {"ok": False, "error": "Could not open the browser"}
    return chatreader.ask_page(site, {"kind": "ping"}, 25)

def _in_front(site):
    return _browser_title(tools._title(tools.u32.GetForegroundWindow()), SITES[site][1])

def _find(site, person):
    if site == "gmail" or site not in SITES:
        return None, {"ok": False, "error": "service must be zalo, messenger or instagram"}
    if not (r := _show(site)).get("ok"):
        return None, r
    r = chatreader.ask_page(site, {"kind": "open", "name": person}, 15)
    if r.get("choices"):
        r = {"ok": False, "error": t("Có nhiều người trùng tên: ", "Several chats match: ") + ", ".join(r["choices"])}
    return (r.get("name"), r) if r.get("ok") else (None, r)

def read_now(site, person):
    """Runs only after the user's confirmation."""
    name, r = _find(site, person)
    if not name:
        return r
    r = chatreader.ask_page(site, {"kind": "read", "name": name}, 15)
    if not r.get("ok"):
        return r
    lines = [m for m in r["messages"] if m][-8:]
    return {"ok": True, "say": t(f"Tin nhắn gần đây với {name}:\n", f"Recent messages with {name}:\n") + "\n".join(lines)}

def read_chat(person: str, service: str = "") -> dict:
    """Read the recent messages of one person's chat. service: zalo, messenger or instagram. Waits for the user's confirmation."""
    site = service.lower().strip() or chatreader.site_of(person)
    if site not in SITES or site == "gmail":
        return {"ok": False, "error": t("Ngài muốn xem trên Zalo, Messenger hay Instagram?", "Zalo, Messenger or Instagram?")}
    return tools.ask_confirm(f"open and read the chat with {person} on {site}", lambda: read_now(site, person))

def _paste(text):
    import pyperclip, pyautogui
    old = pyperclip.paste()
    pyperclip.copy(text)
    pyautogui.hotkey("ctrl", "v"); time.sleep(0.8)
    pyperclip.copy(old)

def _busy():
    w = tools.waiting()
    return bool(w and w[0].startswith("send "))

def _send(site, name, text):
    """Runs only after the user's confirmation. Checks the chat and the box again before pressing Enter."""
    if not (r := _show(site)).get("ok"):
        return r
    r = chatreader.ask_page(site, {"kind": "check", "name": name, "text": text}, 15)
    if not r.get("ok") or not _in_front(site):
        return {"ok": False, "error": r.get("error") or t("Không đúng cửa sổ nên chưa gửi.", "Wrong window, nothing sent.")}
    import pyautogui
    pyautogui.hotkey(*(("ctrl", "enter") if site == "gmail" else ("enter",))); time.sleep(2)
    r = chatreader.ask_page(site, {"kind": "sent", "text": text}, 10)
    if not r.get("ok"):
        return {"ok": False, "error": t("Chưa chắc đã gửi, Ngài kiểm tra giúp.", "Not sure it was sent, please check.")}
    return {"ok": True, "say": t("Đã gửi.", "Sent.")}

def _ask_send(site, name, text, shown):
    desc = f"send {site} to {shown}: {text}"
    NOTES[desc] = t("Chưa gửi. Nội dung vẫn để ở khung chat.", "Not sent. The text is still in the chat box.")
    tools.ask_confirm(desc, lambda: _send(site, name, text))
    return {"ok": False, "needs_confirmation": "Drafted in the browser but NOT sent. Ask the user to check it and say 'ok' to send, "
                                               "or 'cancel' to leave it in the box.", "draft": text}

def draft_message(service: str, person: str, text: str) -> dict:
    """Put a message in a zalo, messenger or instagram chat, ready to send. text: the full, well written message. It is sent only after the user confirms."""
    site = service.lower().strip()
    if _busy():
        return {"ok": False, "error": "Another message is waiting. Confirm or cancel it first."}
    name, r = _find(site, person)
    if not name:
        return r
    r = chatreader.ask_page(site, {"kind": "focus", "name": name}, 10)
    if not r.get("ok") or not _in_front(site):
        return {"ok": False, "error": r.get("error") or "The chat window was not in front"}
    _paste(text)
    r = chatreader.ask_page(site, {"kind": "check", "name": name, "text": text}, 15)
    if not r.get("ok"):
        return r
    return _ask_send(site, name, text, name)

def draft_email(to: str, subject: str, body: str) -> dict:
    """Open a Gmail draft, ready to send. body starts with 'Dear <name>,' and ends with 'Best regards,'. It is sent only after the user confirms."""
    if _busy():
        return {"ok": False, "error": "Another message is waiting. Confirm or cancel it first."}
    if "@" not in to or " " in to.strip():
        return {"ok": False, "error": "Need the recipient's email address"}
    features.hud("mini")
    q = urllib.parse.urlencode({"view": "cm", "fs": "1", "to": to.strip(), "su": subject, "body": body}, quote_via=urllib.parse.quote)
    if not tools.open_url("https://mail.google.com/mail/?" + q)["ok"]:
        return {"ok": False, "error": "Could not open the browser"}
    r = chatreader.ask_page("gmail", {"kind": "check", "text": body}, 30)
    if not r.get("ok"):
        return r
    return _ask_send("gmail", to.strip(), body, f"{to.strip()} ({subject})")

ALL = [read_chat, draft_message, draft_email]
