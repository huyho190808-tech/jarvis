"""JARVIS - voice assistant HUD for Windows."""
import sys
sys.coinit_flags = 2
import base64, ctypes, io, json, locale, logging, queue, socket, threading, time
from datetime import datetime
import config, tools, features, voice, weather, skills, control, fast, language, chatreader, messaging, live
from orb import Orb
from popup import Popup

logging.basicConfig(filename=config.DATA / "jarvis.log", encoding="utf-8", level=logging.WARNING,
                    format="%(asctime)s %(levelname)s %(message)s")

from PyQt6.QtCore import Qt, QObject, QUrl, QTimer, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QCursor, QKeySequence, QRegion, QShortcut
from PyQt6.QtWidgets import QApplication, QMenu
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebChannel import QWebChannel
import psutil

def system_language():
    code = (locale.getlocale()[0] or "").lower()
    for k, v in (("vietnam", "vi"), ("chinese", "zh"), ("japan", "ja"), ("korea", "ko"), ("french", "fr"),
                 ("german", "de"), ("spanish", "es"), ("portug", "pt"), ("italian", "it"), ("russia", "ru")):
        if k in code or code.startswith(v + "_"):
            return v
    return "en"

class NoBrain:
    """Stands in when the AI cannot start, so quick and typed commands still run."""
    client = None

    def __init__(self, why):
        self.why, self.history = why, []

    def ai(self, *a, **k):
        raise RuntimeError(f"The AI could not start: {self.why}")

    def translate(self, text, lang):
        return text

    def ask(self, **k):
        return "", "en", "The AI could not start. Quick commands still work."

class Bridge(QObject):
    message = pyqtSignal(str)
    ask = pyqtSignal(str)
    window = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.q, self.brain, self.view, self.visible, self.started = queue.Queue(), None, None, True, False
        self.mic_on, self.awake_until, self.busy = True, 0, False
        self.ptt = 0  # deadline of a push-to-talk request
        self.source, self.lite = "screen", False
        chosen = config.settings["language"]
        self.lang = system_language() if chosen == "auto" else chosen  # last language used
        config.spoken = self.lang
        self.speaker = voice.Speaker(lambda s: self.emit("state", value=s), lambda m: self.log(m, False))
        self.speaker.on_done = self.wake_window

    def emit(self, kind, **data):
        try:
            self.message.emit(json.dumps({"kind": kind, **data}, ensure_ascii=False, default=str))
        except RuntimeError:   # JARVIS is closing: the window is already gone
            pass

    def log(self, text, ok=True):
        self.emit("log", text=text[:90], ok=ok)

    def wake_window(self, seconds=20):
        self.awake_until = time.time() + seconds

    def stt_code(self):
        chosen = config.settings["language"]
        return config.LANGUAGES[self.lang if chosen == "auto" else chosen][1]

    def submit(self, kind, data=None, reply=None, speak=True):
        if kind == "text" and self.busy and not tools.waiting() and (cmd := fast.match(data)):
            threading.Thread(target=self.run_fast, args=(data, cmd, reply, speak), daemon=True).start()
            return
        self.q.put((kind, data, reply, speak))

    @pyqtSlot()
    def talk(self):
        """Push to talk (J): stop speaking and take the next sentence without the wake word."""
        self.speaker.hush()
        live.skip()
        self.mic_on, self.ptt = True, 0 if live.active else time.time() + 8
        self.wake_window()
        features.beep("wake")

    # ----- called by the HUD -----
    @pyqtSlot()
    def ready(self):
        self.emit("init", lite=config.settings.get("lite", False), links=config.settings["links"], colors=features.COLORS_28, language=config.settings["language"],
                  languages=[["auto", "Auto detect"]] + [[k, v[0]] for k, v in config.LANGUAGES.items()])
        if self.started:
            return
        self.started = True
        tools.on_pending = lambda d: (self.emit("confirm", text=d or ""), self.ask.emit(d or ""))
        features.say = lambda m: self.submit("say", m)
        features.show = lambda m: self.submit("show", m)
        features.hud = self.window.emit
        tools.on_leave = lambda: self.window.emit("mini")
        features.open_mic = lambda: setattr(self, "mic_on", True)
        features.submit = lambda text, reply, speak: self.submit("text", text, reply, speak)
        for f in (self.brain_loop, lambda: voice.listen_loop(self), self.data_loop, self.view_loop, skills.clip_loop, control.serve, chatreader.serve, lambda: weather.loop(lambda d: self.emit("weather", **d))):
            threading.Thread(target=f, daemon=True).start()
        QTimer.singleShot(8000, self.boot_color)  # after the 6 s start animation

    def boot_color(self, retry=True):
        def change():
            r = features.boot_color()
            if r and not r.get("keyboard_changed"):
                if retry:  # G-Helper may still be starting with Windows
                    threading.Timer(20, self.boot_color, [False]).start()
                else:
                    self.log("Keyboard not changed: " + r.get("note", ""), False)
        self.submit("tool", change)

    @pyqtSlot(str)
    def send(self, text):
        self.submit("text", text)

    @pyqtSlot()
    def toggle_mic(self):
        self.mic_on = not (self.mic_on and features.senses["ears"])  # flip what is really happening
        features.senses["ears"] = True
        self.log("Microphone on" if self.mic_on else "Microphone off")

    @pyqtSlot()
    def hush(self):
        live.end()
        self.speaker.hush()

    @pyqtSlot(str)
    def set_language(self, code):
        if code == "auto" or code in config.LANGUAGES:
            config.set_setting("language", code)
            if code != "auto":
                self.lang = config.spoken = code

    @pyqtSlot(bool)
    def confirm(self, yes):
        self.submit("confirm", yes)

    @pyqtSlot(int)
    def color(self, n):
        def change():
            r = features.set_keyboard(str(n))
            if not r.get("keyboard_changed"):
                self.log("Keyboard not changed: " + r.get("note", r.get("error", "")), False)
        self.submit("tool", change)

    @pyqtSlot(bool)
    def boot_sound(self, on):
        threading.Thread(target=features.boot_sound, args=(on,), daemon=True).start()

    @pyqtSlot(str)
    def focus(self, name):
        tools.window_control(name, "focus")

    @pyqtSlot(str)
    def open_link(self, url):
        tools.open_url(url)

    @pyqtSlot(bool)
    def mini(self, on):
        self.window.emit("mini" if on else "full")

    @pyqtSlot(int, int)
    def drag(self, dx, dy):
        self.view.move(self.view.x() + dx, self.view.y() + dy)

    @pyqtSlot()
    def orb_menu(self):
        m = QMenu()
        m.addAction("Open HUD", lambda: self.window.emit("full"))
        m.addAction("Look at my screen", lambda: self.send("What is on my screen?"))
        m.addAction("Game mode", lambda: self.send("Turn on game mode"))
        m.addAction("Study mode", lambda: self.send("Turn on study mode"))
        m.addAction("Microphone on/off", self.toggle_mic)
        m.addSeparator()
        m.addAction("Quit JARVIS", lambda: self.window.emit("quit"))
        m.exec(QCursor.pos())

    @pyqtSlot(str)
    def set_source(self, name):
        self.source = "cam" if name == "cam" else "screen"

    @pyqtSlot(str)
    def set_city(self, name):
        weather.set_city(name)

    @pyqtSlot(str)
    def copy(self, text):
        QApplication.clipboard().setText(text)

    @pyqtSlot(bool)
    def set_voice(self, on):
        features.senses["mouth"] = on
        if not on:
            self.speaker.hush()

    @pyqtSlot(bool)
    def set_lite(self, on):
        self.lite = on
        config.set_setting("lite", on)

    @pyqtSlot()
    def stop(self):
        skills.stop()
        live.end()
        self.speaker.hush()
        self.log("Stopped")

    def view_loop(self):
        from PIL import ImageGrab
        cam = None
        while True:
            start = time.time()
            try:
                on = self.visible and features.senses["eyes"]
                if cam and not (on and self.source == "cam"):
                    with features._cam_lock:
                        features.preview = None
                        cam.release(); cam = None
                data = ""
                if on and self.source == "cam":
                    import cv2
                    with features._cam_lock:
                        cam = cam or cv2.VideoCapture(0, cv2.CAP_DSHOW)
                        features.preview = cam
                        ok, frame = cam.read()
                    if ok:
                        data = base64.b64encode(cv2.imencode(".jpg", cv2.resize(frame, (480, 360)))[1].tobytes()).decode()
                elif on:  # the HUD is excluded from capture, so this shows what is behind it
                    img = ImageGrab.grab(); img.thumbnail((640, 360)); buf = io.BytesIO()
                    img.convert("RGB").save(buf, "JPEG", quality=55)
                    data = base64.b64encode(buf.getvalue()).decode()
                self.emit("screen", img=data)
                if not data:
                    time.sleep(0.5)
            except Exception:
                logging.exception("view"); time.sleep(5)
            time.sleep(max(0.01, (0.2 if self.lite else 0.1) - (time.time() - start)))

    # ----- worker threads -----
    def answer(self, heard, lang, text, reply_cb=None, speak=True):
        lang = language.detect(text, lang or self.lang)  # the voice follows the words, not the AI's label
        if lang in config.LANGUAGES:
            self.lang = config.spoken = lang
        if heard:
            self.emit("chat", who="You", text=heard)
        self.emit("chat", who="JARVIS", text=text)
        if reply_cb:
            threading.Thread(target=reply_cb, args=(text,), daemon=True).start()
        if speak and features.senses["mouth"]:
            self.speaker.say(text, lang or self.lang)
        else:
            self.wake_window()

    def outcome(self, r, reply_cb=None):
        if note := r.get("say") or messaging.NOTES.get(r.get("cancelled")):  # already in the user's language
            return self.answer("", self.lang, note, reply_cb)
        text = ("Please confirm once more." if r.get("needs_confirmation") else "Cancelled." if r.get("cancelled") else "Done." if r.get("ok")
                else f"That did not work: {r.get('error', 'unknown reason')}")
        self.answer("", self.lang, self.brain.translate(text, self.lang), reply_cb)

    def run_fast(self, text, cmd, reply_cb, speak):
        action, sentence, lang = cmd
        self.emit("chat", who="You", text=text)
        self.answer("", lang, sentence, None, speak)  # speak while the command runs
        try:
            r = action()
        except Exception as e:
            logging.exception("fast"); r = {"ok": False, "error": f"{type(e).__name__}: {e}"}
        problem = ""
        if r.get("needs_confirmation"):
            if sentence not in ("Chờ Ngài xác nhận.", "Waiting for your confirmation."):
                problem = "Cần Ngài xác nhận." if lang == "vi" else "Please confirm."
        elif not r.get("ok"):
            self.log(str(r.get("error", "")), False)  # tool errors are English: shown, not read aloud
            if not r.get("say"):
                problem = "Không thực hiện được, thưa Ngài." if lang == "vi" else "That did not work, sir."
        elif r.get("keyboard_changed") is False:
            self.log("Keyboard not changed: " + r.get("note", ""), False)
            problem = "Đèn bàn phím chưa đổi được." if lang == "vi" else "The keyboard did not change."
        self.log(sentence, not problem)
        if r.get("say"):
            self.answer("", lang, r["say"], None, speak)
        if problem:
            self.answer("", lang, problem, None, speak)
        if reply_cb:
            reply_cb(problem or r.get("say") or sentence)
        self.brain.history = (self.brain.history + [("user", text), ("model", problem or sentence)])[-20:]

    def brain_loop(self):
        try:
            from comtypes import CoInitialize
            CoInitialize()
            from brain import Brain
            self.brain = Brain(lambda name, args, ok: self.log(f"{name} {args or ''}", ok))
            features.ai = self.brain.ai
        except Exception as e:
            logging.exception("init"); self.log(f"Startup error: {e}", False)
            self.brain = NoBrain(str(e))
        else:
            ready = bool(self.brain.client or control.other())
            self.log("AI connected" if ready else "Missing API key", ready)
        features.start()
        threading.Thread(target=tools._installed, daemon=True).start()  # so "open ..." is instant
        if config.settings.get("lite"):  # otherwise the start animation plays its own sound
            features.beep("boot")
        while True:
            kind, data, reply_cb, speak = self.q.get()
            try:
                self.busy = True
                self.emit("state", value="think")
                if kind == "text" and not data.startswith("["):  # questions asked by tools use this language
                    config.spoken = language.detect(data, self.lang)
                if kind == "say":
                    self.answer("", self.lang, self.brain.translate(data, self.lang))
                elif kind == "show":
                    self.answer("", self.lang, data)
                elif kind == "text" and data.strip(" .!?").lower() in ("check", "self check", "check yourself", "kiểm tra hệ thống"):
                    self.emit("chat", who="You", text=data)  # works even when the AI is down
                    self.answer("", "en", control.report(), reply_cb, False)
                elif kind == "confirm":
                    self.outcome(tools.resolve(data))
                elif kind == "tool":
                    data()
                elif kind == "link":
                    r = tools.open_selected_link()
                    self.log(f"Open link: {r.get('url') or r.get('error')}", r["ok"])
                elif kind == "translate":
                    text = tools.get_selection()["selected_text"]
                    if text:
                        target = self.lang if config.settings["language"] == "auto" else config.settings["language"]
                        name = config.LANGUAGES[target][0]
                        self.answer("", target, self.brain.ai(f"Translate into {name}. Output only the translation:\n{text}"))
                elif kind == "text" and tools.waiting() and voice.is_answer(data):
                    self.emit("chat", who="You", text=data)
                    self.outcome(tools.resolve(voice.answer_word(data) in tools.YES), reply_cb)
                elif kind == "text" and not tools.waiting() and (cmd := fast.match(data)):
                    self.run_fast(data, cmd, reply_cb, speak)
                else:
                    text = data if kind == "text" else None
                    if text:
                        self.emit("chat", who="You", text=text)
                    heard, lang, reply = self.brain.ask(text=text, wav=data if kind == "audio" else None,
                                                        language=config.settings["language"])
                    missed = kind == "audio" and reply is not None and not self.brain.ran and fast.match(heard)
                    if missed:
                        self.run_fast(heard, missed, reply_cb, speak)
                    elif reply is not None:
                        self.answer(heard, lang, reply, reply_cb, speak)
            except Exception as e:
                logging.exception("request"); self.log(str(e), False)
                if reply_cb:  # Telegram and the local API are waiting for an answer
                    threading.Thread(target=reply_cb, args=("That did not work.",), daemon=True).start()
            self.busy = False
            if not self.speaker.speaking:
                self.emit("state", value="idle")

    def data_loop(self):
        from PIL import ImageGrab
        net, t0, last, history, i = psutil.net_io_counters(), time.time(), "", [], 0
        while True:
            time.sleep(1); i += 1
            try:
                now, n2 = time.time(), psutil.net_io_counters()
                down, up = (n2.bytes_recv - net.bytes_recv) / 1024 / (now - t0), (n2.bytes_sent - net.bytes_sent) / 1024 / (now - t0)
                net, t0 = n2, now
                h = tools.u32.GetForegroundWindow(); title = tools._title(h)
                if title and title != "JARVIS":
                    tools.last_external = h
                    if title != last:
                        last, history = title, ([[datetime.now().strftime("%H:%M"), title]] + history)[:12]
                disks = []
                for d in psutil.disk_partitions():
                    try:
                        u = psutil.disk_usage(d.mountpoint); disks.append([d.mountpoint[:2], u.total >> 30, u.free >> 30, u.percent])
                    except OSError:
                        pass
                try:
                    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                        s.connect(("8.8.8.8", 80)); ip = s.getsockname()[0]
                except OSError:
                    ip = "offline"
                b, st = psutil.sensors_battery(), features.state
                notes = [f"{r['due'][11:16]} {r['message']}" for r in features.reminders()] + features.recall()["notes"][::-1]
                self.emit("sys", cpu=psutil.cpu_percent(), cores=psutil.cpu_percent(percpu=True), ram=psutil.virtual_memory().percent,
                          gpu=st["gpu"], temp=st["temp"], pin=b.percent if b else None, sac=b.power_plugged if b else True,
                          disks=disks[:3], down=down, up=up, ip=ip, uptime=int(now - psutil.boot_time()), procs=len(psutil.pids()),
                          windows=[t for _, t in tools.windows()][:8], history=history, notes=notes[:10], mode=st["mode"],
                          fan=st["fan"], who=st["identity"], guard=config.settings["guard"], color=st["color"],
                          effect=st["effect"], mic=self.mic_on and features.senses["ears"])
            except Exception:
                logging.exception("data"); time.sleep(5)

def main():
    ctypes.windll.kernel32.CreateMutexW(None, False, "Local\\JarvisHUD")
    if ctypes.windll.kernel32.GetLastError() == 183:
        return
    app = QApplication(sys.argv)
    view, bridge, channel = QWebEngineView(), Bridge(), QWebChannel()
    bridge.view = view
    view.setWindowTitle("JARVIS"); view.setWindowFlags(Qt.WindowType.FramelessWindowHint)
    view.page().setBackgroundColor(Qt.GlobalColor.black)
    channel.registerObject("jarvis", bridge); view.page().setWebChannel(channel)
    view.load(QUrl.fromLocalFile(str(config.BASE / "hud.html")))

    orb = Orb(lambda: bridge.window.emit("full"), bridge.orb_menu)

    def show(mode):
        if mode == "quit":
            return app.quit()
        bridge.visible = mode == "full"
        if bridge.visible:
            orb.hide(); view.showFullScreen(); view.activateWindow()
            ctypes.windll.user32.SetWindowDisplayAffinity(int(view.winId()), 0x11)
        else:
            view.hide(); orb.place()
            if item := tools.waiting():  # keep the Confirm box reachable
                popup.ask(item[0])

    bridge.window.connect(show)
    popup = Popup(bridge.confirm, orb)
    bridge.ask.connect(lambda d: popup.ask(d) if d and not bridge.visible else popup.hide())
    show("full")

    def covered():  # another window took over the only screen: show the reactor
        if bridge.visible and len(app.screens()) == 1 and app.applicationState() != Qt.ApplicationState.ApplicationActive:
            show("mini")
    app.applicationStateChanged.connect(lambda _: QTimer.singleShot(600, covered))

    held = {}
    actions = {0x4A: bridge.talk,                                            # J
               0x48: lambda: show("mini" if bridge.visible else "full"),    # H
               0x4B: app.quit,                                              # K
               0x44: lambda: bridge.submit("translate"),                    # D
               0x4F: lambda: bridge.submit("link"),                         # O
               0x43: lambda: (show("full"), view.setFocus(), bridge.emit("focus")),  # C
               0x20: lambda: (bridge.wake_window(), features.beep("wake"))} # Space
    def tick():
        key = lambda k: ctypes.windll.user32.GetAsyncKeyState(k) & 0x8000
        for code, action in actions.items():
            down = bool(key(0x11) and key(0x12) and key(code))
            if down and not held.get(code):
                action()
            held[code] = down
    timer = QTimer(); timer.timeout.connect(tick); timer.start(60)
    QShortcut(QKeySequence("Esc"), view, lambda: (bridge.hush(), show("mini")))
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
