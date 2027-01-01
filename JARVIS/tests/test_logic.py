"""Logic tests with Windows and AI services faked. Run: python tests/test_logic.py"""
import ctypes, os, sys, tempfile, threading, urllib.request, urllib.error
from pathlib import Path
from unittest.mock import MagicMock as M
tmp = Path(tempfile.mkdtemp()).resolve()
os.environ["JARVIS_DATA_DIR"] = str(tmp / "data")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
ctypes.windll = M(); ctypes.WINFUNCTYPE = lambda *a: (lambda f: f)
for m in "psutil requests google google.genai pyperclip".split(): sys.modules[m] = M()
import config, tools, features, skills, control, webapps, fast, brain
os.environ.pop("EXTENSION_ORIGIN", None); os.environ.pop("ICS_URLS", None)

names = [f.__name__ for f in tools.ALL + features.ALL + skills.ALL + control.ALL + webapps.ALL]
assert len(names) == len(set(names)), "duplicate tool name"
for text, secret in [("abcXY12!z", True), ("482913", True), ("hello world", False), ("https://a.com/Ab1", False)]:
    assert skills.looks_secret(text) is secret, text

# file tidy waits for confirmation
skills.HOME = tmp; (tmp / "Downloads").mkdir(); (tmp / "Downloads" / "a.txt").write_text("x")
skills.tidy_folder(); assert (tmp / "Downloads" / "a.txt").exists()
assert tools.resolve(True)["moved"] == 1 and (tmp / "Downloads" / "TXT" / "a.txt").exists()

# times with a zone, and memory selection
assert features.set_reminder("x", when="2099-01-01T10:00:00+07:00")["ok"]
features.add_event("y", "2099-01-01T10:00+07:00")
assert "+" not in features.view_schedule("2098-12-31", 3)["events"][0]["start"]
features.remember("likes green tea")
for i in range(10): features.remember(f"note {i}")
assert "likes green tea" in features.relevant_notes("which tea?")

# apps and fast commands
tools._installed = lambda refresh=False: {"WhatsApp": "x"}
for text in ("mở facebook", "mở trang web whatsapp", "open whatsapp in the browser"):
    assert fast.match(text), text
assert webapps.installed_app("whatsapp") == "WhatsApp" and webapps.installed_app("messenger") is None

# Telegram shutdown asks first
features.telegram_text = lambda t: None
features.telegram_command("/shutdown"); assert tools.waiting(); tools.resolve(False)

# only the first browser helper is trusted
server = control.ThreadingHTTPServer(("127.0.0.1", 0), control.Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
def post(origin):
    url = f"http://127.0.0.1:{server.server_port}"
    try: return urllib.request.urlopen(urllib.request.Request(url, b"{}", {"Origin": origin})).status
    except urllib.error.HTTPError as e: return e.code
assert [post(o) for o in ("chrome-extension://a", config.HELPER_ORIGIN, "https://x")] == [403, 200, 403]
assert [post(o) for o in ("moz-extension://a", "moz-extension://b")] == [200, 403]

# the tab does not answer: nothing is read
import chatreader, messaging
real_ask = chatreader.ask_page
tools.open_url = lambda u: {"ok": True}; features.hud = lambda m: None
chatreader.ask_page = lambda site, task, timeout=10: {"ok": False, "error": "silent"}
assert not webapps.read_inbox("whatsapp")["ok"] and not tools.private_now

# the list is asked from the page, "ig" included
asked = []
def fake_ask(site, task, timeout=10):
    asked.append((site, task["kind"]))
    return {"ok": True, "rows": ["Lan hello"], "items": [["Lan", "hello"]]}
chatreader.ask_page = fake_ask
assert webapps.read_inbox("ig")["chats"] == ["Lan hello"] and ("instagram", "list") in asked
chatreader.latest.clear()
assert features.read_gmail()["chats"] and ("gmail", "list") in asked and "gmail" not in chatreader.latest
chatreader.ask_page = real_ask
tools.private_now = tools.tainted = False

# private text keeps later requests protected
bot = brain.Brain(lambda *a: None); bot.client = None; control.other = lambda: True
control.chat = lambda *a: (tools.keep_private(), "summary")[1]
bot.ask("read messages")
control.chat = lambda *a: "ok"
bot.ask("hello"); assert tools.tainted
server.shutdown()
print("ALL TESTS PASSED")

# chat reader and local AI command
import chatreader
said = []; features.say = said.append
assert not config.settings.get("chat_alerts", False); config.set_setting("chat_alerts", True)
chatreader.update({"site": "whatsapp", "rows": ["An: hi"], "unread": 0})
chatreader.update({"site": "whatsapp", "rows": ["An: hi"], "unread": 2})
assert len(said) == 1 and chatreader.snapshot("whatsapp") and webapps.read_inbox("whatsapp")["chats"]
os.environ["OLLAMA_MODEL"] = "test"
assert fast.match("tóm tắt tin nhắn whatsapp") and fast.match("summarize my messages")
sys.modules["requests"].post.return_value.json.return_value = {"choices": [{"message": {"content": "ok"}}]}
assert chatreader.local_summary("whatsapp")["say"] == "ok"
print("CHAT TESTS PASSED")

# quick commands for messages
for text in ("đọc tin nhắn của Lan trên mess", "tóm tắt tin nhắn của Lan trên ig", "check ig", "xem tin nhắn mess",
             "tóm tắt tin nhắn trên instagram", "đọc tin nhắn bên zalo", "kiểm tra gmail", "check my ig messages"):
    assert fast.match(text), text
del os.environ["OLLAMA_MODEL"]
assert fast.match("đọc tin nhắn của Lan trên ig") and not fast.match("tóm tắt tin nhắn mess")
print("MESSAGE COMMAND TESTS PASSED")

# notes can be deleted, only after confirmation
features.remember("delete me")
assert fast.match("xóa hết ghi chú") and fast.match("hủy tất cả lời nhắc") and fast.match("clear all notes")
assert features.forget_notes("delete me")["needs_confirmation"] and features.recall("delete me")["notes"]
assert tools.resolve(True)["deleted"] == 1 and not features.recall("delete me")["notes"] and features.recall("green tea")["notes"]
features.forget_notes(all=True); tools.resolve(True); assert not features.recall()["notes"]
print("NOTE TESTS PASSED")

# a browser without the keyboard: nothing is sent, and "ok" can be said again
import messaging
messaging._show = lambda site: {"ok": True}
chatreader.ask_page = lambda site, task, timeout=10: {"ok": False, "error": "Click inside the chat page first, then try again"}
assert "ok" in messaging._send("messenger", "Huy Ho", "hi")["say"] and tools.waiting()[0].startswith("send ")
tools.resolve(False)
tools._target = lambda: 1; tools._title = lambda h: "Messenger - Google Chrome"; sys.modules["pyautogui"] = M()
assert not tools.press_keys("enter")["ok"] and not tools.waiting()
print("SEND RETRY TESTS PASSED")

# Gmail opens with its own account and profile
import importlib
real_tools_open = importlib.util.module_from_spec(tools.__spec__); tools.__spec__.loader.exec_module(real_tools_open)
opened = []
real_tools_open.subprocess = M(Popen=lambda a: opened.append(a)); real_tools_open.os = M(getenv=lambda k, d="": {"EMAIL_USER": "A@x.com", "GMAIL_PROFILE": "Profile 2", "CHROME_PROFILE": "Default", "PROGRAMFILES": "p"}.get(k, d), path=M(isfile=lambda p: True, join=os.path.join))
real_tools_open.open_url("https://mail.google.com/mail/?view=cm")
assert opened[-1][1] == "--profile-directory=Profile 2" and opened[-1][2] == "https://mail.google.com/mail/?authuser=a%40x.com&view=cm"
real_tools_open.open_url("https://www.facebook.com/messages")
assert opened[-1][1] == "--profile-directory=Default" and "authuser" not in opened[-1][2]
print("GMAIL ACCOUNT TESTS PASSED")

# an alarm can play music
played = []; tools.play_youtube = played.append; tools.set_mute = tools.set_volume = lambda *a: {"ok": True}
features.config.save("reminders.json", [{"id": 1, "due": "2000-01-01T00:00:00", "message": "wake up", "meet": False, "youtube": "nhạc remix"}])
features.fire_due()
assert played == ["nhạc remix"] and not features.reminders()
print("ALARM TEST PASSED")

# timed actions: any website, a task for later, seconds, and confirmation after reading private text
ran, visited = [], []; features.submit = lambda text, reply, speak: ran.append(text); tools.open_url = lambda u: visited.append(u) or {"ok": True}
tools.tainted = False
assert features.set_reminder("a", minutes=0.5, website="https://example.com", task="write an email")["ok"]
saved = features.reminders(); saved[0]["due"] = "2000-01-01T00:00:00"; features.config.save("reminders.json", saved); features.fire_due()
assert visited == ["https://example.com"] and ran == ["[hẹn giờ] write an email"]
tools.tainted = True
assert features.set_reminder("b", minutes=1, task="x")["needs_confirmation"] and not features.reminders()
tools.resolve(True); assert len(features.reminders()) == 1
assert features.set_reminder("c", minutes=1)["ok"]  # a plain reminder needs no confirmation
tools.tainted = False
print("TIMED ACTION TESTS PASSED")

# the alarm uses the volume that was asked for
levels, played[:] = [], []
tools.set_volume = levels.append; tools.play_youtube = played.append
features.config.save("reminders.json", [])
assert features.set_reminder("wake", minutes=1, youtube="song", volume=60)["ok"]
saved = features.reminders(); saved[0]["due"] = "2000-01-01T00:00:00"; features.config.save("reminders.json", saved); features.fire_due()
assert levels == [60] and played == ["song"]
print("ALARM VOLUME TEST PASSED")

# calls wait for "ok"; the diagnose and call commands work without the AI
for text in ("gọi cho Mẹ trên zalo", "gọi video cho Huy Ho trên mess", "call Lan on ig", "chẩn đoán instagram", "chẩn đoán zalo Mẹ"):
    assert fast.match(text), text
assert not fast.match("gọi tôi dậy lúc 17 giờ")
assert messaging.call_contact("Mẹ", "zalo")["needs_confirmation"] and tools.waiting()[0] == "call Mẹ on zalo"
tools.resolve(False)
chatreader.ask_page = lambda site, task, timeout=10: {"ok": True, "report": "r"}
messaging.time = M(sleep=lambda s: None, time=lambda: 0)
assert messaging.diagnose("ig")["ok"] and (config.DATA / "diagnose_instagram.txt").read_text() == "r"
print("CALL TESTS PASSED")

# places and distances through Google Maps
opened = []; tools.open_url = lambda u: opened.append(u) or {"ok": True}; features.hud = lambda m: None
control.last_seen = 0
r = webapps.find_places("quán lẩu", "Thủ Đức; Quận 9")
assert r["ok"] and "pages" not in r and len(opened) == 2 and "maps/search/?api=1&query=qu%C3%A1n" in opened[0]
assert webapps.find_places(destination="Chợ Bến Thành", origin="Thủ Đức")["ok"] and "maps/dir/?api=1&destination=" in opened[-1] and "origin=" in opened[-1]
assert not webapps.find_places()["ok"]
webapps.time = M(time=lambda: 0, sleep=lambda s: None)
control.web_read = lambda: {"ok": True, "title": "x - Google Maps", "text": "25 min (10 km) " * 30}
assert "10 km" in webapps.find_places(destination="A")["pages"][0]["text"]
control.web_read = lambda: {"ok": True, "title": "My bank", "text": "secret " * 100}
assert "pages" not in webapps.find_places(destination="A")
print("MAP TESTS PASSED")

# alerts only tell, ignore my own drafts, and can be switched off
shown = []; features.show = shown.append; config.set_setting("chat_alerts", True)
while tools.waiting(): tools.resolve(False)
chatreader.latest.clear(); chatreader.announced.clear()
send = lambda preview: chatreader.update({"site": "messenger", "rows": ["x"], "items": [["An", preview]], "unread": 0})
send("a"); send("Bản nháp: chào"); assert not shown
send("đi ăn không"); assert len(shown) == 1 and not tools.waiting()
assert fast.match("tắt thông báo tin nhắn")[0]()["ok"]; send("alo"); assert len(shown) == 1
print("ALERT TESTS PASSED")

# a call is made with a real Enter, only after "ok", and only with the chat in front
keys = M(); sys.modules["pyautogui"] = keys
messaging._find = lambda site, person, any_kind=False: ("Mẹ", {"ok": True, "chat": "person"})
chatreader.ask_page = lambda site, task, timeout=10: {"ok": True}
messaging._in_front = lambda site: False
messaging.call_contact("Mẹ", "zalo"); assert "ok" in tools.resolve(True)["say"] and tools.waiting() and not keys.press.called
messaging._in_front = lambda site: True
assert tools.resolve(True)["ok"] and keys.press.call_args[0] == ("enter",) and not tools.waiting()
print("REAL CALL KEY TESTS PASSED")

# questions follow the user's language
config.set_setting("language", "auto")
config.spoken = "en"; assert messaging.t("vi", "en") == "en"
config.spoken = "vi"; assert messaging.t("vi", "en") == "vi"
# only harmless file types open
tools.os.startfile = lambda p: None
for n in ("a.pdf", "a.chm", "a.psm1", "a.application", "a.exe."):
    (tmp / n).write_text("x")
    assert tools.open_path(str(tmp / n))["ok"] is (n == "a.pdf"), n
assert tools.open_path(str(tmp))["ok"]
print("REVIEW FIX TESTS PASSED")
