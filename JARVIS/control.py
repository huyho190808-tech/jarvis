"""Browser extension bridge, Wi-Fi/Bluetooth, and running commands without Gemini."""
import asyncio, inspect, json, logging, os, queue, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import config, features, tools, skills

last_seen = 0

# ----- browser extension: it polls this local server -----
commands, results = queue.Queue(), queue.Queue()

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        # web pages cannot fake an extension Origin
        if not self.headers.get("Origin", "").startswith(("chrome-extension://", "moz-extension://")):
            return self.send_error(403)
        origin = self.headers["Origin"]
        trusted = os.getenv("EXTENSION_ORIGIN")
        if not trusted and origin.startswith("moz-extension://"):  # Firefox gives a random ID: trust the first one
            trusted = config.settings.get("firefox_origin")
            if not trusted:
                config.set_setting("firefox_origin", origin)
                trusted = origin
        if origin != (trusted or config.HELPER_ORIGIN):
            logging.warning("rejected extension %s", origin)
            return self.send_error(403)
        global last_seen
        last_seen = time.time()
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}")
        if body.get("result") is not None:
            results.put(body["result"])
        try:
            cmd = commands.get_nowait()
        except queue.Empty:
            cmd = None
        self.send_response(200); self.end_headers(); self.wfile.write(json.dumps(cmd).encode())

    def log_message(self, *a):
        pass

def serve():
    try:
        ThreadingHTTPServer(("127.0.0.1", 5056), Handler).serve_forever()
    except OSError:
        logging.exception("extension server")

def browser(**cmd):
    for q in (commands, results):
        while not q.empty():
            q.get_nowait()
    commands.put(cmd)
    try:
        r = results.get(timeout=8)
    except queue.Empty:
        while not commands.empty():
            commands.get_nowait()
        return {"ok": False, "error": "Browser extension not connected (see GUIDE.md)"}
    tools.tainted = True
    return r

def web_read() -> dict:
    """Read the current web page (text and numbered links) to summarise it."""
    return browser(action="read")

def web_open_result(number: int) -> dict:
    """Open the Nth search result or link of the current web page."""
    return browser(action="open", number=number)

def web_fill(field: str, value: str) -> dict:
    """Fill a form field, found by its label or placeholder. Does not submit."""
    return browser(action="fill", target=field, value=value)

def web_click(label: str) -> dict:
    """Click a button or link on the current web page."""
    return tools.ask_confirm(f"click '{label}' on the web page", lambda: browser(action="click", target=label))

# ----- radios -----
def set_radio(which: str, on: bool) -> dict:
    """Turn "wifi" or "bluetooth" on or off."""
    kind = "BLUETOOTH" if "blue" in which.lower() else "WI_FI"
    async def go():
        from winrt.windows.devices.radios import Radio, RadioKind, RadioState, RadioAccessStatus
        if await Radio.request_access_async() != RadioAccessStatus.ALLOWED:
            return False
        found = [r for r in await Radio.get_radios_async() if r.kind == getattr(RadioKind, kind)]
        state = RadioState.ON if on else RadioState.OFF
        return bool(found) and all([await r.set_state_async(state) == RadioAccessStatus.ALLOWED for r in found])
    def run():
        try:
            if asyncio.run(go()):
                return {"ok": True}
        except Exception:
            logging.exception("radio")
        skills.open_radio_settings(which)
        return {"ok": False, "error": "Windows did not allow it. The settings page is open."}
    return run() if on else tools.ask_confirm(f"turn {kind} off (no Wi-Fi means no AI)", run)

# ----- self check -----
def test(fn):
    try:
        return fn()
    except Exception as e:
        return f"FAILED ({type(e).__name__})"

def check_ai():
    if not os.getenv("GEMINI_API_KEY"):
        return f"no Gemini key; other key: {'yes, not tested' if other() else 'none'}"
    return "working" if features.ai("Reply with OK") else "FAILED (empty reply)"

def check_mic():
    import speech_recognition as sr
    return "device found, sound not tested" if sr.Microphone.list_microphone_names() else "FAILED (no device)"

def check_camera():
    import cv2
    with features._cam_lock:
        cam = features.preview or cv2.VideoCapture(0, cv2.CAP_DSHOW)
        ok = cam.read()[0]
        if cam is not features.preview:
            cam.release()
    return "working" if ok else "FAILED (no picture)"

def check_net():
    import requests
    requests.get("https://api.open-meteo.com", timeout=5)
    return "working"

LIMITS = ["YouTube ads are not blocked", "typed messages do not use Gemini Live",
          "WhatsApp chats can be listed but not opened or written to", "no call button is found in Zalo Web",
          "apps running as administrator cannot be controlled", "opening an app or website is not checked on screen"]

def seen(when):
    return f"connected (last contact {int(time.time() - when)} s ago)" if time.time() - when < 30 else "NOT connected now"

def check_ollama():
    if not os.getenv("OLLAMA_MODEL"):
        return "not set up"
    import requests
    requests.get("http://127.0.0.1:11434/api/tags", timeout=3).raise_for_status()
    return f"running, model {os.getenv('OLLAMA_MODEL')}"

def self_check() -> dict:
    """What JARVIS can do and the real state of each part right now. Call it for any question about yourself, your abilities, or whether something works."""
    import live, chatreader, webapps, messaging
    out = {"ok": True, "internet": test(check_net), "AI": test(check_ai), "microphone": test(check_mic),
           "webcam": test(check_camera),
           "Gemini Live": test(live.status),
           "page reading extension": seen(last_seen), "chat reader extension": seen(chatreader.last_seen),
           "local AI (Ollama)": test(check_ollama),
           "commands available": ", ".join(sorted(f.__name__ for f in ALL + tools.ALL + features.ALL + skills.ALL + webapps.ALL + messaging.ALL)),
           "limits": "; ".join(LIMITS)}
    log = test(lambda: (config.DATA / "jarvis.log").read_text("utf-8", "ignore").splitlines())
    out["recent errors"] = [l[:160] for l in log if " ERROR " in l][-3:] if isinstance(log, list) else []
    tools.tainted = True
    return out

def report():
    r = self_check()
    errors = r.pop("recent errors"); r.pop("ok")
    return "\n".join([f"{k}: {v}" for k, v in r.items()] + (["Recent errors:"] + errors if errors else ["No errors logged."]))

ALL = [web_read, web_open_result, web_fill, web_click, set_radio, self_check]

# ----- commands without a Gemini key -----
OTHERS = [("OPENAI", "chatgpt"), ("ANTHROPIC", "claude"), ("DEEPSEEK", "deepseek"), ("NVIDIA", "nvidia")]

def other():
    found = next(((k, s) for k, s in OTHERS if os.getenv(k + "_API_KEY") and (k != "NVIDIA" or os.getenv("NVIDIA_MODEL"))), None)
    return found or (("OLLAMA", "ollama") if os.getenv("OLLAMA_MODEL") else None)

def schema(fn):
    kinds = {int: "integer", bool: "boolean", float: "number", list: "array"}
    params = inspect.signature(fn).parameters
    props = {n: {"type": kinds.get(p.annotation, "string")} for n, p in params.items()}
    for v in props.values():
        if v["type"] == "array":
            v["items"] = {"type": "string"}
    return {"type": "function", "function": {"name": fn.__name__, "description": fn.__doc__ or fn.__name__,
            "parameters": {"type": "object", "properties": props,
                           "required": [n for n, p in params.items() if p.default is p.empty]}}}

def chat(system, history, text, functions, service_id=None):
    import requests
    name, service = service_id or other()
    if service == "ollama":
        url, model = "http://127.0.0.1:11434/v1/chat/completions", os.getenv("OLLAMA_MODEL")
    elif service == "nvidia":
        url, model = "https://integrate.api.nvidia.com/v1/chat/completions", os.getenv("NVIDIA_MODEL")
    else:
        _, url, model = skills.API[service]
    if service == "claude":
        url = "https://api.anthropic.com/v1/chat/completions"  # Anthropic's OpenAI-compatible endpoint
    by_name = {f.__name__: f for f in functions}
    msgs = [{"role": "system", "content": system}]
    msgs += [{"role": "assistant" if r == "model" else "user", "content": s} for r, s in history]
    msgs.append({"role": "user", "content": text})
    for _ in range(15):
        r = requests.post(url, headers={"Authorization": f"Bearer {os.getenv(name + '_API_KEY')}"}, timeout=90,
                          json={"model": os.getenv(name + "_MODEL") or model, "messages": msgs,
                                **({"tools": [schema(f) for f in functions]} if functions else {})})
        r.raise_for_status()
        m = r.json()["choices"][0]["message"]
        if not m.get("tool_calls"):
            return m.get("content") or "Done."
        msgs.append(m)
        for c in m["tool_calls"]:
            try:
                out = by_name[c["function"]["name"]](**json.loads(c["function"]["arguments"] or "{}"))
            except Exception as e:
                out = {"ok": False, "error": str(e)}
            msgs.append({"role": "tool", "tool_call_id": c["id"], "content": json.dumps(out, default=str)[:8000]})
    return "I stopped after too many steps."
