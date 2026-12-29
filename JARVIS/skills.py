"""Plans, AI services, files, routines and system actions."""
import os, re, sys, threading, time, webbrowser
from collections import deque
from pathlib import Path
import requests
import config, tools, features

plan, stopped, clips = "", False, deque(maxlen=20)
HOME = Path.home()

def after_confirm(desc, fn):
    """Continue an approved plan after a confirmed step."""
    if not plan or desc.startswith("start this plan"):
        return fn
    def go():
        r = fn()
        features.submit(f"[plan] Confirmed and done: {desc}. Continue the remaining steps.", None, True)
        return r
    return go

tools.confirm_hook = after_confirm
gate = tools.ask_confirm

def make_plan(steps: str) -> dict:
    """Show a numbered plan for a multi-step task and wait for the user's approval."""
    def approve():
        global plan
        plan = steps
        features.submit(f"[plan] Approved. Carry out these steps now:\n{steps}", None, True)
        return {"ok": True}
    return tools.ask_confirm("start this plan:\n" + steps, approve)

def stop():
    global plan, stopped
    plan, stopped, tools.pending = "", True, None
    tools.on_pending(None)

WEB = {"chatgpt": "https://chatgpt.com/", "claude": "https://claude.ai/new",
       "gemini": "https://gemini.google.com/app", "deepseek": "https://chat.deepseek.com/"}
API = {"chatgpt": ("OPENAI", "https://api.openai.com/v1/chat/completions", "gpt-6.2-sol"),
       "deepseek": ("DEEPSEEK", "https://api.deepseek.com/chat/completions", "deepseek-flash"),
       "claude": ("ANTHROPIC", "https://api.anthropic.com/v1/messages", "claude-sonnet-5-6")}

def ask_ai(service: str, prompt: str, browser: str = "") -> dict:
    """Ask chatgpt, claude, deepseek or gemini. Uses the API key if set, otherwise pastes into the website in the browser the user named."""
    s = service.lower().replace(" ", "")
    if s not in WEB:
        return {"ok": False, "error": "Unknown service", "services": list(WEB)}
    name, url, model = API.get(s, ("GEMINI", "", ""))
    key = os.getenv(name + "_API_KEY")
    if key and s == "gemini":
        tools.tainted = True
        return {"ok": True, "answer": features.ai(prompt)}
    if key:
        head = {"x-api-key": key, "anthropic-version": "2023-06-01"} if s == "claude" else {"Authorization": f"Bearer {key}"}
        body = {"model": os.getenv(name + "_MODEL") or model, "messages": [{"role": "user", "content": prompt}]}
        if s == "claude":
            body["max_tokens"] = 2000
        r = requests.post(url, headers=head, json=body, timeout=90)
        if not r.ok:
            return {"ok": False, "error": f"{s} API error {r.status_code}", "hint": "Offer another AI or the website"}
        j = r.json(); tools.tainted = True
        text = "".join(b.get("text", "") for b in j["content"]) if s == "claude" else j["choices"][0]["message"]["content"]
        return {"ok": True, "answer": text[:6000]}
    import pyperclip, pyautogui
    pyperclip.copy(prompt); open_in(browser, WEB[s]); time.sleep(7)
    if s in tools._title(tools.u32.GetForegroundWindow()).lower():
        pyautogui.hotkey("ctrl", "v")
    return {"ok": True, "note": "No API key: website opened, prompt is on the clipboard. User checks it, presses Enter, "
                                "then copies the answer and says 'continue'."}

def open_in(browser, url):
    b = browser.lower().replace(" ", "")
    exe = next((v for k, v in {"chrome": "chrome", "edge": "msedge", "firefox": "firefox"}.items() if k in b), "")
    if "coc" in b or "cốc" in b:
        found = [Path(os.getenv(v, "")) / r"CocCoc\Browser\Application\browser.exe" for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
        exe = next((str(p) for p in found if p.exists()), "")
    try:
        os.startfile(exe, arguments=url) if exe else webbrowser.open(url)
    except OSError:
        webbrowser.open(url)

def folder_of(name):
    p = Path(name).expanduser()
    p = (p if p.is_absolute() else HOME / p).resolve()
    if HOME not in p.parents:
        raise ValueError("Only folders inside your user folder are allowed")
    return p

def move(pairs):
    done = 0
    for a, b in pairs:
        if not b.exists():
            b.parent.mkdir(exist_ok=True); a.rename(b); done += 1
    return {"ok": True, "moved": done, "skipped": len(pairs) - done}

def tidy_folder(folder: str = "Downloads") -> dict:
    """Sort the files of a folder into subfolders by file type."""
    d = folder_of(folder)
    pairs = [(f, d / (f.suffix[1:].upper() or "OTHER") / f.name) for f in d.iterdir() if f.is_file() and f.name != "desktop.ini"]
    return gate(f"move {len(pairs)} files in {d.name} into type folders", lambda: move(pairs))

def rename_files(folder: str, find: str, replace: str) -> dict:
    """Rename many files: replace some text in their names."""
    d = folder_of(folder)
    pairs = [(f, d / f.name.replace(find, replace)) for f in d.iterdir()
             if f.is_file() and find and find in f.name and not set('\\/:') & set(replace)]
    example = f", e.g. {pairs[0][0].name} -> {pairs[0][1].name}" if pairs else ""
    return gate(f"rename {len(pairs)} files{example}", lambda: move(pairs))

def search_in_files(text: str, folder: str = "Documents") -> dict:
    """Find text files that contain some words."""
    found = []
    for f in folder_of(folder).rglob("*"):
        if f.suffix.lower() in (".txt", ".md", ".py", ".csv", ".json", ".html") and f.is_file() and f.stat().st_size < 2e6:
            if text.lower() in f.read_text("utf-8", "ignore").lower():
                found.append(str(f))
        if len(found) >= 15:
            break
    tools.tainted = True
    return {"ok": True, "files": found}

def recycle(path: str) -> dict:
    """Move one file or folder to the Recycle Bin."""
    p = folder_of(path)
    def go():
        from send2trash import send2trash
        send2trash(str(p))
        return {"ok": True}
    return gate(f"move {p.name} to the Recycle Bin", go)

def kill_app(name: str) -> dict:
    """Force close a frozen app by process name."""
    import psutil
    safe = ("system", "explorer", "csrss", "winlogon", "services", "lsass", "svchost", "python", "dwm")
    ps = [p for p in psutil.process_iter(["name"]) if len(name) > 2 and name.lower() in (p.info["name"] or "").lower()
          and not (p.info["name"] or "").lower().startswith(safe)]
    if not ps:
        return {"ok": False, "error": "No matching app"}
    def go():
        for p in ps:
            p.kill()
        return {"ok": True}
    return gate(f"force close {sorted({p.info['name'] for p in ps})} (unsaved work is lost)", go)

def open_radio_settings(which: str = "wifi") -> dict:
    """Open the Windows Wi-Fi or Bluetooth settings page (the user flips the switch)."""
    os.startfile("ms-settings:bluetooth" if "blue" in which.lower() else "ms-settings:network-wifi")
    return {"ok": True, "note": "Settings page opened, nothing was switched"}

def quiet_python():
    """pythonw.exe starts without a console window."""
    w = Path(sys.executable).with_name("pythonw.exe")
    return w if w.exists() else sys.executable

def set_autostart(on: bool) -> dict:
    """Start JARVIS automatically when Windows starts, or stop doing so."""
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE) as k:
        if on:
            winreg.SetValueEx(k, "JARVIS", 0, winreg.REG_SZ, f'"{quiet_python()}" "{config.BASE / "main.py"}"')
        else:
            try:
                winreg.DeleteValue(k, "JARVIS")
            except FileNotFoundError:
                pass
    return {"ok": True}

def app_windows():
    import psutil, win32gui, win32process
    for h, _ in tools.windows():
        try:
            yield h, psutil.Process(win32process.GetWindowThreadProcessId(h)[1]).exe(), win32gui.GetWindowRect(h)
        except Exception:
            continue

def save_routine(name: str) -> dict:
    """Remember the open apps and window positions under a name."""
    apps = {exe: rect for _, exe, rect in app_windows() if not exe.lower().endswith("explorer.exe")}
    config.set_setting("routines", {**config.settings.get("routines", {}), name.lower(): apps})
    return {"ok": True, "apps": [Path(a).stem for a in apps]}

def run_routine(name: str) -> dict:
    """Open a saved routine and restore window positions."""
    import win32gui
    apps = config.settings.get("routines", {}).get(name.lower())
    if not apps:
        return {"ok": False, "error": "No such routine", "saved": list(config.settings.get("routines", {}))}
    running, failed = {exe for _, exe, _ in app_windows()}, []
    for exe in apps:
        if exe not in running:
            try:
                os.startfile(exe)
            except OSError:
                failed.append(Path(exe).stem)
    time.sleep(4)
    for h, exe, _ in app_windows():
        if exe in apps:
            x, y, r, b = apps[exe]; win32gui.MoveWindow(h, x, y, r - x, b - y, True)
    return {"ok": not failed, "error": f"Could not open: {failed}" if failed else ""}

def clipboard_history() -> dict:
    """The last copied texts since JARVIS started."""
    tools.tainted = True
    return {"ok": True, "items": [c[:300] for c in clips]}

def looks_secret(t):
    """Guess at passwords, keys, one-time codes and card numbers."""
    t = t.strip()
    if re.search(r"sk-[\w-]{16}|AIza[\w-]{30}|gh[pousr]_\w{30}|PRIVATE KEY|\b\d{8,10}:[\w-]{30}|(password|mật khẩu|otp)\s*[:=]", t, re.I):
        return True
    if re.fullmatch(r"\d{4,8}|(\d[ -]?){13,19}", t):
        return True
    if " " in t or "\n" in t or not 8 <= len(t) <= 128 or re.match(r"https?://|www\.|[A-Za-z]:\\", t):
        return False
    return sum(bool(re.search(p, t)) for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^\w]")) >= 3

def clip_loop():
    import pyperclip
    while True:
        try:
            # password managers mark their copies with this format
            private = tools.u32.IsClipboardFormatAvailable(tools.u32.RegisterClipboardFormatW("ExcludeClipboardContentFromMonitorProcessing"))
            t = "" if private else pyperclip.paste()
            t = "" if looks_secret(t) else t
            if t and (not clips or clips[0] != t):
                clips.appendleft(t[:5000])
        except Exception:
            pass
        time.sleep(1)

ALL = [make_plan, ask_ai, tidy_folder, rename_files, search_in_files, recycle, kill_app, open_radio_settings,
       set_autostart, save_routine, run_routine, clipboard_history]
