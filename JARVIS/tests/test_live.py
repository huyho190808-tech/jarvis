"""Live conversation with the connection, microphone and speaker faked. Run: python tests/test_live.py"""
import asyncio, ctypes, os, sys, tempfile, time
from pathlib import Path
from types import SimpleNamespace as N
from unittest.mock import MagicMock as M
os.environ["JARVIS_DATA_DIR"] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
ctypes.windll = M(); ctypes.WINFUNCTYPE = lambda *a: (lambda f: f)
for m in "psutil requests pyperclip".split(): sys.modules[m] = M()
try:
    from google.genai import types   # the real library checks the shapes
except ImportError:
    sys.modules["google"] = sys.modules["google.genai"] = M()
import tools, voice, live

for heard in ("Jarvis", "javis ơi", "gia vít mở nhạc", "Jarvit"):
    assert voice.WAKE.search(heard), heard
assert not voice.WAKE.search("gia vị nấu ăn")

def msg(tool=None, **content):
    fields = dict(input_transcription=None, output_transcription=None, interrupted=None, model_turn=None, turn_complete=None)
    return N(session_resumption_update=None, go_away=None, tool_call=tool, server_content=None if tool else N(**{**fields, **content}))

class Session:
    def __init__(self, turns): self.turns, self.sent, self.answers = turns, [], []
    async def send_realtime_input(self, **k): self.sent.append(k)
    async def send_tool_response(self, function_responses): self.answers += function_responses
    async def receive(self):
        if not self.turns:
            await asyncio.sleep(60)
        for m in self.turns.pop(0):
            yield m
    async def __aenter__(self): return self
    async def __aexit__(self, *a): return False

def go(turns, fail=False):
    session, events, played = Session(turns), [], []
    def connect(**k):
        if fail: raise OSError("no network")
        return session
    def close_note() -> dict:
        """Needs a confirmation."""
        return tools.ask_confirm("close it", lambda: {"ok": True})
    fake = N(aio=N(live=N(connect=connect)))
    brain = N(client=fake, live_client=fake, history=[], private=[], tools=[close_note])
    app = N(brain=brain, busy=False, mic_on=True, lang="vi", awake_until=0, speaker=N(speaking=False),
            emit=lambda kind, **d: events.append((kind, d)), log=lambda *a: None)
    live._speaker = lambda: (played.append, lambda: None)
    def read():
        time.sleep(0.01); return b"\x01\x00" * 160
    ok = live.run(app, read, 16000, b"\x02\x00" * 160)
    return ok, app, session, events, played

live.IDLE = 0.6
audio = N(parts=[N(inline_data=N(data=b"\x00" * 9600))])
ok, app, session, events, played = go([[msg(input_transcription=N(text="please open it")), msg(model_turn=audio),
                                        msg(output_transcription=N(text="Opening.")), msg(turn_complete=True)]])
assert ok and len(played) == 2 and app.lang == "en"
assert app.brain.history == [("user", "please open it"), ("model", "Opening.")]
assert session.sent[0]["audio"].data.startswith(b"\x02\x00") if hasattr(session.sent[0]["audio"], "data") else True

# a tool that needs "ok" ends the conversation and leaves the answer to the normal listener
live.IDLE = 30
started = time.time()
ok, app, session, _, _ = go([[msg(tool=N(function_calls=[N(id="1", name="close_note", args={})]))]])
assert ok and tools.waiting() and app.awake_until > time.time() and time.time() - started < 10 and len(session.answers) == 1
tools.resolve(False)

# no connection: the caller falls back to the normal way
ok, app, *_ = go([], fail=True)
assert not ok and not live.available(app)
print("LIVE TESTS PASSED")

import brain, fast
assert brain.parse("LANG: vi\nHEARD: 00:00\nDạ tôi nghe")[2] is None
assert brain.parse("LANG: en\nHEARD: 00:01 Jarvis, turn on YouTube\nOpening")[0] == "Jarvis, turn on YouTube"
assert fast.match("Jarvis, turn on YouTube")
print("HEARD CLEANUP TESTS PASSED")

import honest, control, config
for request, reply in [("turn on YouTube", "I'm opening YouTube, sir."), ("mở youtube", "Thưa Ngài, tôi đang mở YouTube ạ."),
                       ("mở đi", "Đã mở YouTube."), ("send it", "I have sent the message.")]:
    assert honest.claims(request, reply), reply
for request, reply in [("bạn mở youtube chưa?", "Tôi đã mở rồi ạ."), ("hello", "Hello sir, how can I help?"),
                       ("bạn làm được gì", "Tôi có thể mở YouTube, gửi tin nhắn."), ("open it", "I cannot open that.")]:
    assert not honest.claims(request, reply), reply

# a claim without a command is questioned once
config.spoken = "en"
b = brain.Brain.__new__(brain.Brain); b.ran, b.on_tool = 0, lambda *a: None
assert "not done that" in b.truthful("open youtube", "en", "Opening YouTube.", lambda c: N(text="LANG: en\nOpening YouTube."))[1]
assert b.truthful("open youtube", "en", "Opening YouTube.", lambda c: N(text="LANG: en\nI could not open it."))[1] == "I could not open it."

# Live asks the model to correct itself
live.retry_after, live.IDLE = 0, 0.6
ok, app, session, _, _ = go([[msg(input_transcription=N(text="open youtube")), msg(output_transcription=N(text="Opening YouTube.")), msg(turn_complete=True)]])
assert ok and any(s.get("text") == honest.CHECK for s in session.sent)
assert "worked" in live.status() or "off" in live.status()
print("HONESTY TESTS PASSED")
