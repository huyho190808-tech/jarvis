"""Computer control. Every tool returns a dict with 'ok' and the real outcome."""
import ctypes, difflib, html as htmllib, json, os, re, subprocess, threading, time, urllib.parse, urllib.request, webbrowser
from ctypes import wintypes
from pathlib import Path
import config

u32 = ctypes.windll.user32
NO_WINDOW = 0x08000000
pending = None            # (description, function, created) waiting for the user's confirmation
on_pending = lambda desc: None
on_leave = lambda: None   # another window is about to open: shrink the HUD
last_external = None      # last focused window that is not Jarvis
tainted = False           # True after reading mail or the screen in the current request
RISKY = (r"delete|remove|send|\bpay|buy|purchase|order|submit|format|uninstall|confirm|xóa|xoá|gửi|thanh toán|mua|gỡ|"
         r"删除|发送|支付|购买|削除|送信|購入|삭제|보내기|결제|supprimer|envoyer|payer|löschen|senden|kaufen|eliminar|enviar|pagar|удалить|отправить|купить")
YES = ("confirm", "yes confirm", "yes", "ok", "oke", "okay", "okie", "ok gửi đi", "oke gửi đi", "gửi đi", "làm đi", "được rồi", "gửi", "gửi luôn", "ok luôn", "oke luôn", "ok gửi", "oke gửi", "đồng ý gửi", "xác nhận đi", "confirm đi", "xác nhận", "đồng ý", "确认", "確認", "확인", "confirmer", "bestätigen", "confirmar", "подтверждаю", "confermo")
NO = ("cancel", "no", "khoan", "đừng gửi", "không gửi", "stop", "hủy", "huỷ", "không", "thôi", "取消", "キャンセル", "취소", "annuler", "abbrechen", "cancelar", "отмена", "annulla")

def ps(command, timeout=10):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; " + command],
                       capture_output=True, encoding="utf-8", errors="ignore", timeout=timeout, creationflags=NO_WINDOW)
    return (r.stdout or "").strip()

private_now = False       # this request read private message text

def keep_private():
    global tainted, private_now
    tainted = private_now = True

# ---------- confirmation ----------
confirm_hook = None

def ask_confirm(desc, fn):
    global pending
    if confirm_hook:
        fn = confirm_hook(desc, fn)
    pending = (desc, fn, time.time())
    on_pending(desc)
    return {"ok": False, "needs_confirmation": f"NOT done yet. Ask the user to say 'confirm' (or press Confirm) to {desc}."}

def resolve(yes):
    """Only called from the user's own voice, text or button - never exposed to the AI."""
    global pending
    item, pending = pending, None
    on_pending(None)
    if not item or time.time() - item[2] > 90:
        return {"ok": False, "error": "Nothing is waiting for confirmation"}
    if not yes:
        return {"ok": True, "cancelled": item[0]}
    try:
        return item[1]()
    except Exception as e:
        return {"ok": False, "error": str(e)}

def waiting():
    """The action awaiting confirmation, if it has not expired."""
    global pending
    if pending and time.time() - pending[2] > 90:
        pending = None
        on_pending(None)
    return pending

# ---------- windows ----------
def _title(h):
    b = ctypes.create_unicode_buffer(256); u32.GetWindowTextW(h, b, 256); return b.value

def windows():
    out = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(h, _):
        t = _title(h)
        if u32.IsWindowVisible(h) and t and t not in ("Program Manager", "JARVIS"):
            out.append((h, t))
        return True
    u32.EnumWindows(cb, 0)
    return out

def _activate(h):
    if u32.GetForegroundWindow() == h and not u32.IsIconic(h):
        return True  # tapping Alt here would move the keyboard to the browser's menu
    if u32.IsIconic(h):
        u32.ShowWindow(h, 9)
    u32.keybd_event(0x12, 0, 0, 0); u32.SetForegroundWindow(h); u32.keybd_event(0x12, 0, 2, 0)
    time.sleep(0.25)
    return u32.GetForegroundWindow() == h

def _target():
    """The window the user means: the focused one, or the last one used before Jarvis."""
    h = u32.GetForegroundWindow()
    if _title(h) == "JARVIS" and last_external and u32.IsWindow(last_external):
        _activate(last_external)
        h = u32.GetForegroundWindow()
    return h

def _blocked(h):
    c = ctypes.create_unicode_buffer(128); u32.GetClassNameW(h, c, 128)
    if _title(h) == "JARVIS":
        return "Focus the target window first"
    if c.value in ("ConsoleWindowClass", "CASCADIA_HOSTING_WINDOW_CLASS") or _title(h) == "Run":
        return "Sending keys to a terminal or the Run box is not allowed"

def list_windows() -> dict:
    """List open windows."""
    return {"ok": True, "windows": [t for _, t in windows()]}

def window_control(name: str, action: str) -> dict:
    """Control a window matched by part of its title. action: focus, minimize, maximize, close, left, right."""
    found = [w for w in windows() if name.lower() in w[1].lower()]
    if not found:
        return {"ok": False, "error": "Window not found", "open": [t for _, t in windows()]}
    h, t = found[0]
    if action == "close":
        def go():
            u32.PostMessageW(h, 0x10, 0, 0); time.sleep(0.8)
            return {"ok": not u32.IsWindow(h) or not u32.IsWindowVisible(h), "window": t, "note": "ok=false may mean it asks to save"}
        return ask_confirm(f"close '{t}'", go)
    if action in ("minimize", "maximize"):
        u32.ShowWindow(h, 6 if action == "minimize" else 3)
        return {"ok": True, "window": t}
    focused = _activate(h)
    if action in ("left", "right"):
        u32.ShowWindow(h, 9)
        r = wintypes.RECT(); u32.SystemParametersInfoW(48, 0, ctypes.byref(r), 0)
        w = (r.right - r.left) // 2
        u32.MoveWindow(h, r.left + (w if action == "right" else 0), r.top, w, r.bottom - r.top, True)
    return {"ok": focused, "window": t}

# ---------- apps ----------
_apps = {}

def _installed(refresh=False):
    """Every app in the Start menu, including Microsoft Store apps."""
    if refresh or not _apps:
        data = json.loads(ps("Get-StartApps | ConvertTo-Json -Compress", 30) or "[]")
        _apps.clear()
        _apps.update({a["Name"]: a["AppID"] for a in (data if isinstance(data, list) else [data])})
    return _apps

def _match(name, apps):
    low = name.lower().strip()
    names = {a.lower(): a for a in apps}
    if low in names:
        return names[low]
    part = sorted((a for a in apps if low in a.lower()), key=lambda a: (not re.search(rf"(?<!\w){re.escape(low)}(?!\w)", a.lower()), len(a)))
    if part:
        return part[0]
    close = difflib.get_close_matches(low, names, n=1, cutoff=0.7)
    return names[close[0]] if close else None

def list_apps(filter: str = "") -> dict:
    """List installed apps, optionally filtered by part of the name."""
    return {"ok": True, "apps": sorted(a for a in _installed() if filter.lower() in a.lower())[:150]}

def open_app(name: str) -> dict:
    """Open any installed app by name (desktop or Microsoft Store). Use the name as shown in the Start menu."""
    hit = _match(name, _installed()) or _match(name, _installed(refresh=True))
    if not hit:
        return {"ok": False, "error": f"No installed app matches '{name}'"}
    def go():
        on_leave()
        subprocess.Popen(["explorer.exe", "shell:AppsFolder\\" + _apps[hit]])
        return {"ok": True, "launched": hit, "verified": False}
    if re.search(r"uninstall|remove|reset|gỡ|卸载", hit, re.I):
        return ask_confirm(f"run '{hit}'", go)
    return go()

# ---------- web and links ----------
def gmail_account():
    """The Gmail address to use, from EMAIL_USER. "" if not set."""
    user = os.getenv("EMAIL_USER", "").strip().lower()
    return user if "@" in user else ""

def chrome_profile_open(url):
    """Open url in the Chrome profile named by CHROME_PROFILE. False if that is not set or Chrome is not found."""
    mail = url.startswith("https://mail.google.com")
    profile = (mail and os.getenv("GMAIL_PROFILE", "").strip()) or os.getenv("CHROME_PROFILE", "").strip()
    if not profile:
        return False
    for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        exe = os.path.join(os.getenv(var) or "", "Google", "Chrome", "Application", "chrome.exe")
        if os.getenv(var) and os.path.isfile(exe):
            try:
                subprocess.Popen([exe, "--profile-directory=" + profile, url])
                return True
            except OSError:
                return False
    return False

def open_url(url: str) -> dict:
    """Open an http/https address in the chosen Chrome profile, or the default browser."""
    if not url.startswith(("http://", "https://")):
        return {"ok": False, "error": "Only http/https"}
    if url.startswith("https://mail.google.com") and gmail_account():  # which of the signed-in accounts
        p = urllib.parse.urlsplit(url)
        query = "authuser=" + urllib.parse.quote(gmail_account()) + ("&" + p.query if p.query else "")
        url = urllib.parse.urlunsplit((p.scheme, p.netloc, p.path or "/", query, p.fragment))
    on_leave()
    return {"ok": chrome_profile_open(url) or webbrowser.open(url), "verified": False}

def web_search(query: str) -> dict:
    """Show Google search results in the browser."""
    return open_url("https://www.google.com/search?q=" + urllib.parse.quote(query))

def play_youtube(query: str, autoplay: bool = True) -> dict:
    """Play the first YouTube result. Only when the user names what to watch or hear; to just open YouTube use open_site."""
    if query.strip().lower() in ("", "youtube"):
        return open_url("https://www.youtube.com/")
    results = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
    if autoplay:
        try:
            req = urllib.request.Request(results, headers={"User-Agent": "Mozilla/5.0"})
            found = re.search(r'"videoId":"([\w-]{11})"', urllib.request.urlopen(req, timeout=4).read().decode("utf-8", "ignore"))
            if found:
                return open_url("https://www.youtube.com/watch?v=" + found.group(1))
        except OSError:
            pass
    return open_url(results)

def search_spotify(query: str) -> dict:
    """Show Spotify search results for a song or artist in the Spotify app. Does not start playback."""
    try:
        os.startfile("spotify:search:" + urllib.parse.quote(query))
    except OSError:
        return {"ok": False, "error": "Could not open Spotify. Is it installed?"}
    return {"ok": True, "note": "Search opened, nothing is playing yet. The user has to press Play."}

def extract_link(text, html=""):
    """First web link in a copied selection (HTML clipboard first, then plain text)."""
    fragment = html.split("<!--StartFragment-->")[-1].split("<!--EndFragment-->")[0]
    for href in re.findall(r"<a\s[^>]*?href=[\"']([^\"']+)", fragment, re.I):
        url = htmllib.unescape(href)
        p = urllib.parse.urlparse(url)
        if "google." in p.netloc and p.path == "/url":   # Google redirect link
            q = urllib.parse.parse_qs(p.query)
            url = (q.get("q") or q.get("url") or [url])[0]
        if url.startswith(("http://", "https://")):
            return url
    found = re.search(r"https?://[^\s<>\"']+", text) or re.fullmatch(r"\s*((?:www\.)?[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}(?:/\S*)?)\s*", text, re.I)
    if found:
        url = found.group(found.lastindex or 0).rstrip(".,);]")
        return url if url.startswith("http") else "https://" + url

def _copy_selection():
    import pyautogui, pyperclip, win32clipboard
    h = _target()
    if (why := _blocked(h)):
        raise RuntimeError(why)
    end = time.time() + 1.5
    while u32.GetAsyncKeyState(0x12) & 0x8000 and time.time() < end:  # let the hotkey be released
        time.sleep(0.05)
    old = pyperclip.paste()
    pyperclip.copy("")
    for k in ("alt", "shift", "ctrl"):
        pyautogui.keyUp(k)
    pyautogui.hotkey("ctrl", "c"); time.sleep(0.25)
    text, html = pyperclip.paste(), ""
    try:
        win32clipboard.OpenClipboard()
        fmt = win32clipboard.RegisterClipboardFormat("HTML Format")
        if text and win32clipboard.IsClipboardFormatAvailable(fmt):
            html = win32clipboard.GetClipboardData(fmt).decode("utf-8", "replace")
    finally:
        win32clipboard.CloseClipboard()
    pyperclip.copy(old)
    return text.strip(), html

def get_selection() -> dict:
    """Read the text the user has highlighted with the mouse in the active window."""
    text, _ = _copy_selection()
    return {"ok": bool(text), "selected_text": text[:4000]}

def open_selected_link() -> dict:
    """Open the link the user has highlighted with the mouse (for example a Google result)."""
    text, html = _copy_selection()
    url = extract_link(text, html)
    if not url:
        return {"ok": False, "error": "No link in the selection", "selected_text": text[:300]}
    return {**open_url(url), "url": url}

# ---------- files ----------
def find_files(keyword: str) -> dict:
    """Search files and folders by name in Desktop, Documents, Downloads and drive D."""
    roots = [Path.home() / d for d in ("Desktop", "Documents", "Downloads")] + [Path("D:/")]
    hits, end = [], time.time() + 8
    for root in roots:
        for cur, ds, fs in os.walk(root):
            ds[:] = [d for d in ds if not d.startswith((".", "$")) and d != "node_modules"]
            hits += [os.path.join(cur, n) for n in ds + fs if keyword.lower() in n.lower()]
            if len(hits) >= 20 or time.time() > end:
                return {"ok": True, "results": hits[:20], "partial": True}
    return {"ok": True, "results": hits}

def open_path(path: str) -> dict:
    """Open a folder, document, picture, music or video file (never runs programs or scripts)."""
    p = Path(path)
    if not p.exists():
        return {"ok": False, "error": "Path does not exist"}
    name = p.name.rstrip(". ")  # Windows ignores trailing dots and spaces: "a.exe." runs a.exe
    allowed = (".txt .md .log .csv .json .pdf .rtf .doc .docx .xls .xlsx .ppt .pptx .odt .ods .odp "
               ".png .jpg .jpeg .gif .bmp .webp .heic .tif .tiff .mp3 .wav .flac .m4a .aac .ogg "
               ".mp4 .mkv .avi .mov .wmv .webm .zip .rar .7z").split()
    if ":" in name or not (p.is_dir() or "." + name.rsplit(".", 1)[-1].lower() in allowed):
        return {"ok": False, "error": "Only folders, documents, pictures, music and videos can be opened"}
    os.startfile(p)
    return {"ok": True}

# ---------- keyboard and mouse ----------
def type_text(text: str) -> dict:
    """Paste text into the active window. Does not press Enter."""
    import pyperclip, pyautogui
    if (why := _blocked(_target())):
        return {"ok": False, "error": why}
    pyperclip.copy(" ".join(text.splitlines())); pyautogui.hotkey("ctrl", "v")
    return {"ok": True}

SAFE_KEYS = "ctrl+c ctrl+v ctrl+s ctrl+z ctrl+a ctrl+t ctrl+w alt+tab alt+left enter esc tab pageup pagedown".split()

def press_keys(keys: str) -> dict:
    """Press a shortcut: ctrl+c, ctrl+v, ctrl+s, ctrl+z, ctrl+a, ctrl+t, ctrl+w, alt+tab, alt+left, enter, esc, tab, pageup, pagedown."""
    import pyautogui
    k = keys.lower().replace(" ", "")
    if k not in SAFE_KEYS:
        return {"ok": False, "error": "Key not allowed"}
    h = _target()
    if (why := _blocked(h)):
        return {"ok": False, "error": why}
    if k == "enter":
        if re.search(r"messenger|facebook|instagram|zalo|gmail", _title(h), re.I):
            return {"ok": False, "error": "Do not send messages with Enter. Call draft_message or draft_email; the user's 'ok' sends it."}
        def go():
            if not _activate(h):
                return {"ok": False, "error": "Could not return to the window"}
            pyautogui.press("enter"); return {"ok": True}
        return ask_confirm(f"press Enter in '{_title(h)}'", go)
    pyautogui.hotkey(*k.split("+"))
    return {"ok": True}

def click_element(label: str) -> dict:
    """Click a button, link or item by its visible text in the active window."""
    from pywinauto import Desktop
    els = Desktop(backend="uia").window(handle=_target()).descendants()
    hit = next((e for e in els if label.lower() in e.window_text().lower() and e.is_visible()), None)
    if not hit:
        return {"ok": False, "error": "Not found", "visible": [e.window_text() for e in els if e.window_text()][:40]}
    def go():
        hit.click_input(); return {"ok": True, "clicked": hit.window_text()}
    return ask_confirm(f"click '{hit.window_text()}'", go)

# ---------- sound, screen, power ----------
def _volume():
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from comtypes import CLSCTX_ALL, CoInitialize
    CoInitialize()
    d = AudioUtilities.GetSpeakers()
    return getattr(d, "EndpointVolume", None) or ctypes.cast(
        d.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None), ctypes.POINTER(IAudioEndpointVolume))

def set_volume(percent: int) -> dict:
    """Set speaker volume 0-100."""
    v = _volume(); v.SetMasterVolumeLevelScalar(max(0, min(100, percent)) / 100, None)
    return {"ok": True, "volume": round(v.GetMasterVolumeLevelScalar() * 100)}

def change_volume(delta: int) -> dict:
    """Raise (positive) or lower (negative) the volume by this many percent."""
    return set_volume(round(_volume().GetMasterVolumeLevelScalar() * 100) + delta)

def set_mute(mute: bool) -> dict:
    """Mute or unmute the speakers."""
    _volume().SetMute(int(mute), None)
    return {"ok": True, "muted": mute}

def set_brightness(percent: int) -> dict:
    """Set screen brightness 0-100."""
    import screen_brightness_control as sbc
    sbc.set_brightness(max(0, min(100, percent)))
    return {"ok": True, "brightness": sbc.get_brightness()}

def media(action: str) -> dict:
    """Media keys. action: play_pause, next, previous."""
    code = {"play_pause": 0xB3, "next": 0xB0, "previous": 0xB1}.get(action)
    if not code:
        return {"ok": False, "error": "Unknown action"}
    u32.keybd_event(code, 0, 1, 0); u32.keybd_event(code, 0, 3, 0)
    return {"ok": True, "verified": False}

def power_now(action, delay=5):
    if action == "lock":
        return {"ok": bool(u32.LockWorkStation())}
    if action == "cancel":
        return {"ok": subprocess.run(["shutdown", "/a"], creationflags=NO_WINDOW).returncode == 0}
    delay = max(0, min(3600, int(delay)))
    if action == "sleep":
        threading.Timer(delay, subprocess.run, [["rundll32", "powrprof.dll,SetSuspendState", "0,1,0"]]).start()
        return {"ok": True, "in_seconds": delay}
    flag = {"shutdown": "/s", "restart": "/r"}.get(action)
    if not flag:
        return {"ok": False, "error": "Unknown action"}
    r = subprocess.run(["shutdown", flag, "/t", str(delay)], creationflags=NO_WINDOW)
    return {"ok": r.returncode == 0, "in_seconds": delay}

def power(action: str, delay_seconds: int = 15) -> dict:
    """Computer power. action: lock, sleep, shutdown, restart, cancel. Shutdown, restart and sleep wait for the user's confirmation."""
    if action in ("lock", "cancel"):
        return power_now(action)
    return ask_confirm(f"{action} the computer", lambda: power_now(action, delay_seconds))

# ---------- self diagnosis ----------
def read_log() -> dict:
    """Read Jarvis's own recent errors."""
    f = config.DATA / "jarvis.log"
    return {"ok": True, "log": f.read_text("utf-8", "ignore")[-3000:] if f.exists() else ""}

def read_own_code(file: str, function: str = "") -> dict:
    """Read Jarvis source. file: any .py file of Jarvis, such as control.py or webapps.py."""
    if Path(file).name != file or not file.endswith(".py") or not (config.BASE / file).is_file():
        return {"ok": False, "error": "Not a Jarvis source file"}
    s = (config.BASE / file).read_text("utf-8")
    if function:
        m = re.search(rf"^[ \t]*def {re.escape(function)}\(.*?(?=^[ \t]*def |^class |\Z)", s, re.M | re.S)
        if not m:
            return {"ok": False, "error": "No such function"}
        s = m.group(0)
    return {"ok": True, "code": s[:12000]}

ALL = [list_windows, window_control, list_apps, open_app, open_url, web_search, play_youtube, search_spotify, get_selection,
       open_selected_link, find_files, open_path, type_text, press_keys, click_element, set_volume, change_volume,
       set_mute, set_brightness, media, power, read_log, read_own_code]
