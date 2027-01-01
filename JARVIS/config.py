"""Settings, data files and language table."""
import json, os, threading
from pathlib import Path

BASE = Path(__file__).parent

if (BASE / ".env").exists():
    for line in (BASE / ".env").read_text("utf-8-sig").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            if v.strip():
                os.environ.setdefault(k.strip(), v.strip().strip('"'))

DATA = Path(os.getenv("JARVIS_DATA_DIR") or BASE / "data")
DATA.mkdir(parents=True, exist_ok=True)
MODELS = [os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite", "gemini-3.6-flash"]

# code: (name, speech-recognition code, edge-tts voice, Windows voice language id)
LANGUAGES = {
    "en": ("English", "en-US", "en-GB-RyanNeural", 0x409),
    "vi": ("Tiếng Việt", "vi-VN", "vi-VN-NamMinhNeural", 0x42A),
    "zh": ("中文", "zh-CN", "zh-CN-YunxiNeural", 0x804),
    "ja": ("日本語", "ja-JP", "ja-JP-KeitaNeural", 0x411),
    "ko": ("한국어", "ko-KR", "ko-KR-InJoonNeural", 0x412),
    "fr": ("Français", "fr-FR", "fr-FR-HenriNeural", 0x40C),
    "de": ("Deutsch", "de-DE", "de-DE-ConradNeural", 0x407),
    "es": ("Español", "es-ES", "es-ES-AlvaroNeural", 0xC0A),
    "pt": ("Português", "pt-BR", "pt-BR-AntonioNeural", 0x416),
    "it": ("Italiano", "it-IT", "it-IT-DiegoNeural", 0x410),
    "ru": ("Русский", "ru-RU", "ru-RU-DmitryNeural", 0x419),
    "hi": ("हिन्दी", "hi-IN", "hi-IN-MadhurNeural", 0x439),
    "ar": ("العربية", "ar-SA", "ar-SA-HamedNeural", 0x401),
    "th": ("ไทย", "th-TH", "th-TH-NiwatNeural", 0x41E),
    "id": ("Indonesia", "id-ID", "id-ID-ArdiNeural", 0x421),
}
FALLBACK_VOICE = "en-US-AndrewMultilingualNeural"

# fixed by the "key" line in each extension's manifest.json, so no other extension can take their place
HELPER_ORIGIN = "chrome-extension://oiakeofeeonngfpocccmadhjcfenpdhh"
CHAT_ORIGIN = "chrome-extension://fnecaapmhjhjcdijiajoegdoljiempnb"

spoken = "vi"  # language the user is using now; main.py keeps it up to date

def speaks_vietnamese():
    chosen = settings["language"]
    return (spoken if chosen == "auto" else chosen) == "vi"

_lock = threading.RLock()

def load(name, default):
    with _lock:
        try:
            return json.loads((DATA / name).read_text("utf-8"))
        except (OSError, ValueError):
            return default

def save(name, value):
    with _lock:
        tmp = DATA / (name + ".tmp")
        tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), "utf-8")
        tmp.replace(DATA / name)

settings = {
    "language": "auto",        # "auto" or a code from LANGUAGES
    "guard": False,            # lock the PC when a stranger uses it (needs register_face)
    "auto_power": True,        # react to overheating / unplugging
    "links": {"Gmail": "https://mail.google.com", "YouTube": "https://youtube.com",
              "Calendar": "https://calendar.google.com", "Drive": "https://drive.google.com",
              "Meet": "https://meet.google.com", "GitHub": "https://github.com",
              "Translate": "https://translate.google.com", "Wikipedia": "https://wikipedia.org"},
    **load("settings.json", {}),
}

def set_setting(key, value):
    settings[key] = value
    save("settings.json", settings)
