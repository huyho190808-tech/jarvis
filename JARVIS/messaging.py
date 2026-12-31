"""Read one chat and draft messages in the browser. Nothing is read or sent until the user confirms.
Chat text is shown and spoken by JARVIS itself; it is never given to the AI."""
import logging, os, time, unicodedata, urllib.parse
import config, tools, features, chatreader

SITES = {"zalo": ("https://chat.zalo.me/", "zalo"), "messenger": ("https://www.facebook.com/messages", "messenger"),
         "instagram": ("https://www.instagram.com/direct/inbox/", "instagram"),
         "gmail": ("https://mail.google.com/", "mail")}
LISTS = {**SITES, "whatsapp": ("https://web.whatsapp.com/", "whatsapp")}  # sites whose list can be read
NOTES = {}  # confirmation description -> what to say if the user cancels
ALIASES = {"mail": "gmail", "email": "gmail", "mess": "messenger", "facebook": "messenger", "fb": "messenger", "face": "messenger", "ig": "instagram", "insta": "instagram"}

def site_name(service):
    s = str(service).lower().strip()
    return ALIASES.get(s, s)

def label(kind):
    """Said next to the chat name, so a group is never confirmed by mistake."""
    return {"group": t(" (NHÓM)", " (GROUP)"), "person": ""}.get(kind, t(" (chưa rõ nhóm hay cá nhân)", " (group or one person: unknown)"))

def vi():
    return config.settings["language"] in ("vi", "auto")

def t(v, e):
    return v if vi() else e

def norm(s):
    return " ".join(unicodedata.normalize("NFC", str(s)).lower().split())

def _browser_title(title, word):
    title = title.lower()  # never the Zalo desktop app or another program with the same word
    return word in title and any(b in title for b in ("chrome", "edge", "cốc cốc", "coc coc", "brave", "opera"))

def _window(word):
    return next((h for h, title in tools.windows() if _browser_title(title, word)), None)

def _word(site):
    """What the browser title of this site's window contains. For Gmail: the chosen address."""
    return (site == "gmail" and tools.gmail_account()) or LISTS[site][1]

def _select_tab(word):
    """Bring up an already open tab, also one behind others. True if found."""
    for h, title in tools.windows():
        if not _browser_title(title, ""):
            continue
        try:
            from pywinauto import Desktop
            for tab in Desktop(backend="uia").window(handle=h).descendants(control_type="TabItem"):
                if word in tab.window_text().lower():
                    tools._activate(h); tab.select()
                    return True
        except Exception:
            logging.warning("could not list the tabs of %s", title, exc_info=True)
    return False

def _show(site):
    """Bring the site's browser tab up and wait for the extension in it."""
    url, word = LISTS[site][0], _word(site)
    features.hud("mini")
    h = _window(word)
    if h:
        tools._activate(h)
        if chatreader.ask_page(site, {"kind": "ping"}, 4).get("ok"):
            return {"ok": True}
    if _select_tab(word):  # already open: never add a second tab
        return chatreader.ask_page(site, {"kind": "ping"}, 25)
    if not tools.open_url(url)["ok"]:
        return {"ok": False, "error": "Could not open the browser"}
    return chatreader.ask_page(site, {"kind": "ping"}, 25)

def _in_front(site):
    return _browser_title(tools._title(tools.u32.GetForegroundWindow()), _word(site))

def inbox(site):
    """The chat or mail list of one site: {"ok", "rows", "items"}. Opens the tab if needed."""
    site = site_name(site)
    if site not in LISTS:
        return {"ok": False, "error": "Unknown service"}
    if (seen := chatreader.snapshot(site)):
        return {"ok": True, "rows": seen["rows"], "items": seen["items"]}
    if not (r := _show(site)).get("ok"):
        return r
    r = chatreader.ask_page(site, {"kind": "list"}, 15)
    if r.get("ok") and site != "gmail":  # mail is not kept
        chatreader.latest[site] = {"rows": r["rows"], "items": [tuple(i) for i in r["items"]], "unread": 0, "time": time.time()}
    return r

def _save_report(site, person, error=""):
    report = chatreader.ask_page(site, {"kind": "diagnose", "name": person}, 10).get("report")
    if report:
        (config.DATA / f"diagnose_{site}.txt").write_text(f"error: {error}\n{report}", "utf-8")

def _find(site, person, any_kind=False):
    if site == "gmail" or site not in SITES:
        return None, {"ok": False, "error": "service must be zalo, messenger or instagram"}
    if not (r := _show(site)).get("ok"):
        return None, r
    r = chatreader.ask_page(site, {"kind": "open", "name": person, "anyKind": any_kind}, 40)  # may have to search
    if not (r.get("ok") or r.get("groups") or r.get("choices")):
        _save_report(site, person, r.get("error"))  # ready to send when something does not work
    if r.get("groups"):
        r = {"ok": False, "error": t("Tên này là nhóm: ", "That name is a group: ") + ", ".join(r["groups"])
             + t(". Nếu đúng nhóm, hãy nói 'nhóm' trước tên.", ". If you mean the group, say 'group' before the name.")}
    if r.get("choices"):
        r = {"ok": False, "error": t("Có nhiều người trùng tên: ", "Several chats match: ") + ", ".join(r["choices"])}
    return (r.get("name"), r) if r.get("ok") else (None, r)

def read_now(site, person, any_kind=False, summary=False):
    """Runs only after the user's confirmation. any_kind: person is a full name taken from the chat list."""
    name, r = _find(site, person, any_kind)
    if not name:
        return r
    kind = r.get("chat")
    r = chatreader.ask_page(site, {"kind": "read", "name": name, "single": kind != "group"}, 15)
    if not r.get("ok"):
        return r
    lines = [m for m in r["messages"] if m][-8:]
    who = name + label(kind)
    note = ""
    if summary:
        if os.getenv("OLLAMA_MODEL"):
            try:
                short = chatreader.ollama("Summarise this chat: what it is about and what needs a reply.", lines, vi())
                return {"ok": True, "say": t(f"Tóm tắt đoạn chat với {who}:\n", f"Summary of the chat with {who}:\n") + short}
            except Exception:
                logging.exception("chat summary")
        note = t("Chưa dùng được AI trên máy (Ollama) nên đây là nguyên văn.\n", "No local AI (Ollama), so here is the text.\n")
    return {"ok": True, "say": note + t(f"Tin nhắn gần đây với {who}:\n", f"Recent messages with {who}:\n") + "\n".join(lines)}

def read_chat(person: str, service: str = "", summary: bool = False) -> dict:
    """Read the recent messages of one person's chat. service: zalo, messenger or instagram. For a group chat, person is "nhóm <name>". summary=true to summarise it on this PC. Waits for the user's confirmation."""
    site = site_name(service) or chatreader.site_of(person)
    if site not in SITES or site == "gmail":
        ask = t("Ngài muốn xem trên Zalo, Messenger hay Instagram?", "Zalo, Messenger or Instagram?")
        return {"ok": False, "error": ask, "say": ask}
    verb = "summarise" if summary else "read"
    return tools.ask_confirm(f"open and {verb} the chat with {person} on {site}", lambda: read_now(site, person, summary=summary))

def diagnose(site, person=""):
    """Write the page's structure to data/diagnose_<site>.txt, to find out why a site does not work."""
    site = site_name(site)
    if site not in SITES or site == "gmail":
        return {"ok": False, "error": "zalo, messenger or instagram"}
    r = _show(site)
    if r.get("ok"):
        time.sleep(3)  # let the chats appear
        r = chatreader.ask_page(site, {"kind": "diagnose", "name": person}, 20)
    path = config.DATA / f"diagnose_{site}.txt"
    path.write_text(r.get("report") or f"failed: {r.get('error')}", "utf-8")
    done = t(f"Đã ghi kết quả vào {path}", f"Written to {path}")
    return {"ok": True, "say": done}

def call_contact(person: str, service: str = "", video: bool = False) -> dict:
    """Start a voice call (video=true for video) with a person in messenger, instagram or zalo in the browser. Waits for the user's confirmation."""
    site = site_name(service) or chatreader.site_of(person)
    if site not in SITES or site == "gmail":
        ask = t("Ngài muốn gọi qua Zalo, Messenger hay Instagram?", "Call on Zalo, Messenger or Instagram?")
        return {"ok": False, "error": ask, "say": ask}
    def go():
        name, r = _find(site, person)
        if not name:
            return r
        r = chatreader.ask_page(site, {"kind": "call", "name": name, "video": video, "single": r.get("chat") != "group"}, 15)
        if r.get("error", "").startswith("Click inside") or (r.get("ok") and not _in_front(site)):
            ask()  # keep waiting, so the next "ok" tries again
            again = t("Chưa gọi vì trình duyệt chưa nhận bàn phím. Ngài bấm vào trang chat rồi nói ok.",
                      "Not called: the browser does not have the keyboard. Click the chat page, then say ok.")
            return {"ok": False, "error": again, "say": again}
        if not r.get("ok"):
            return r
        import pyautogui
        pyautogui.press("enter")  # a real key press, so the browser lets the call window open
        return {"ok": True, "say": t(f"Đã nhấn nút gọi {name}. Nếu không thấy cửa sổ cuộc gọi, Ngài cho phép pop-up cho trang này.",
                                     f"I pressed the call button for {name}. If no call window appears, allow pop-ups for this site.")}
    kind = "video call" if video else "call"
    ask = lambda: tools.ask_confirm(f"{kind} {person} on {site}", go)
    return ask()

def _paste(text):
    import pyperclip, pyautogui
    old = pyperclip.paste()
    pyperclip.copy(text)
    pyautogui.hotkey("ctrl", "v"); time.sleep(0.8)
    pyperclip.copy(old)

def _busy():
    w = tools.waiting()
    return bool(w and w[0].startswith("send "))

def _send(site, name, text, single=False):
    """Runs only after the user's confirmation. Checks the chat and the box again before pressing Enter."""
    if not (r := _show(site)).get("ok"):
        return r
    r = chatreader.ask_page(site, {"kind": "check", "name": name, "text": text, "single": single}, 15)
    no_keyboard = r.get("error", "").startswith("Click inside") or (r.get("ok") and not _in_front(site))
    if no_keyboard:  # keep waiting, so the next "ok" tries again
        _ask_send(site, name, text, name, single)
        again = t("Chưa gửi vì trình duyệt chưa nhận bàn phím. Ngài bấm vào ô chat rồi nói ok.",
                  "Not sent: the browser does not have the keyboard. Click the chat box, then say ok.")
        return {"ok": False, "error": again, "say": again}
    if not r.get("ok"):
        return r
    import pyautogui
    pyautogui.hotkey(*(("ctrl", "enter") if site == "gmail" else ("enter",))); time.sleep(2)
    r = chatreader.ask_page(site, {"kind": "sent", "text": text}, 10)
    if not r.get("ok"):
        return {"ok": False, "error": t("Chưa chắc đã gửi, Ngài kiểm tra giúp.", "Not sure it was sent, please check.")}
    return {"ok": True, "say": t("Đã gửi.", "Sent.")}

def _ask_send(site, name, text, shown, single=False):
    desc = f"send {site} to {shown}: {text}"
    NOTES[desc] = t("Chưa gửi. Nội dung vẫn để ở khung chat.", "Not sent. The text is still in the chat box.")
    tools.ask_confirm(desc, lambda: _send(site, name, text, single))
    return {"ok": False, "needs_confirmation": "Drafted in the browser but NOT sent. Ask the user to check it and say 'ok' to send, "
                                               "or 'cancel' to leave it in the box.", "draft": text}

def draft_message(service: str, person: str, text: str) -> dict:
    """Put a message in a zalo, messenger or instagram chat, ready to send. For a group chat, person is "nhóm <name>". text: the full, well written message. It is sent only after the user confirms."""
    site = site_name(service)
    if _busy():
        return {"ok": False, "error": "Another message is waiting. Confirm or cancel it first."}
    name, r = _find(site, person)
    if not name:
        return r
    kind = r.get("chat")
    single = kind != "group"
    r = chatreader.ask_page(site, {"kind": "focus", "name": name, "text": text, "single": single}, 10)
    if not r.get("ok") or not _in_front(site):
        return {"ok": False, "error": r.get("error") or "The chat window was not in front"}
    if not r.get("typed"):  # the same draft may still be there from an earlier try
        _paste(text)
    r = chatreader.ask_page(site, {"kind": "check", "name": name, "text": text, "single": single}, 15)
    if not r.get("ok"):
        return r
    return _ask_send(site, name, text, name + label(kind), single)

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

ALL = [read_chat, draft_message, draft_email, call_contact]
