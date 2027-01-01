"""Common commands run at once, without the AI. Anything not matched exactly goes to the AI as before."""
import re, unicodedata
import os
import config, tools, features, voice, webapps, chatreader, messaging

COLORS = {"đỏ": "red", "cam": "orange", "vàng": "yellow", "xanh lá": "green", "xanh lục": "green", "xanh dương": "blue",
          "xanh nước biển": "blue", "xanh da trời": "sky", "lục lam": "cyan", "tím": "purple", "hồng": "pink",
          "trắng": "white", "mặc định": "default", **{c: c for c in features.NAMED}}
EFFECTS = {"static": ("tĩnh", "đứng yên", "static", "tắt hiệu ứng", "no effect"),
           "breathe": ("hơi thở", "thở", "breathe", "breathing"), "strobe": ("nhấp nháy", "chớp nháy", "strobe", "blink", "blinking"),
           "cycle": ("chuyển màu", "đổi màu liên tục", "color cycle"), "rainbow": ("cầu vồng", "rainbow"),
           "star": ("ngôi sao", "star"), "rain": ("mưa", "rain"), "highlight": ("highlight",), "laser": ("laser",),
           "ripple": ("gợn sóng", "ripple"), "comet": ("sao chổi", "comet"), "flash": ("lóe sáng", "flash"),
           "heatmap": ("theo nhiệt độ", "heatmap"), "gpu": ("theo gpu", "gpu mode"),
           "ambient": ("theo màn hình", "ambient"), "battery": ("theo pin", "battery")}
ANCHOR = r"\b(đèn|phím|màu|hiệu ứng|keyboard|color|colour|effect)\b"
FILLER = ("đổi", "chuyển", "sang", "thành", "bật", "để", "đèn", "bàn phím", "phím", "màu", "chế độ", "hiệu ứng", "kiểu", "cho",
          "hud", "to", "the", "set", "change", "turn", "on", "make", "keyboard", "color", "colour", "effect", "mode",
          "lights", "light", "backlight", "into", "and", "và")
VIETNAMESE = r"[ăâđêôơưàáạảãèéẹẻẽìíịỉĩòóọỏõùúụủũỳýỵỷỹầấậẩẫằắặẳẵềếệểễồốộổỗờớợởỡừứựửữ]"

def clean(text):
    t = unicodedata.normalize("NFC", text).lower()
    t = voice.WAKE.sub(" ", t).strip(" ,.!?")
    t = re.sub(r"^(?:(?:hey|này|ơi|please|hãy|giúp tôi|cho tôi)\b[ ,]*)+", "", t.strip(" ,.!?"))
    t = re.sub(r"(?:[ ,]*\b(?:đi|nhé|nha|giúp tôi|cho tôi|please|sir))+$", "", t.strip(" ,.!?"))
    return " ".join(t.strip(" ,.!?").split())

def take(t, words):
    """Remove the first of these phrases found as whole words. Returns (rest, found)."""
    for w in sorted(words, key=len, reverse=True):
        rest, n = re.subn(rf"(?<!\w){re.escape(w)}(?!\w)", " ", t, count=1)
        if n:
            return rest, w
    return t, None

def keyboard(t):
    if not re.search(ANCHOR, t):
        return None
    rest, effect, phrase = t, None, None
    for name, words in EFFECTS.items():
        rest, found = take(rest, words)
        if found:
            effect, phrase = name, found
            break
    rest, color = take(rest, COLORS)
    if color and phrase == "chuyển màu":  # "chuyển màu đỏ" means change to red, not cycle
        effect = None
    while True:
        rest, found = take(rest, FILLER)
        if not found:
            break
    if rest.strip(" ,") or not (effect or color):
        return None  # something we did not understand: let the AI handle it
    return lambda: features.set_keyboard(COLORS.get(color, ""), -1, effect or "")

def level(current, up, amount):
    return max(0, min(100, current + (int(amount or 10) * (1 if up else -1))))

def brightness_step(up, amount):
    import screen_brightness_control as sbc
    return tools.set_brightness(level(sbc.get_brightness()[0], up, amount))

def app(name):
    """Only an exact Start menu name, so 'open a song on YouTube' is never guessed."""
    names = {a.lower(): a for a in tools._installed()}
    return next((names[n] for n in (name, "google " + name, "microsoft " + name) if n in names), None)

def voice_mode(fast_on):
    config.set_setting("fast_voice", fast_on)
    return {"ok": True}

SITE = r"(messenger|mess|facebook|fb|face|instagram|insta|ig|zalo|whatsapp|gmail|mail|email)"
READ = r"(check|kiểm tra|đọc|xem|tóm tắt|read|summari[sz]e)"

def messages(t, vi):
    """(action, Vietnamese sentence, English sentence) for reading messages, or None."""
    local = bool(os.getenv("OLLAMA_MODEL"))
    person = site = None
    if (m := re.fullmatch(rf"{READ} (?:tin nhắn (?:của|từ|với)|(?:my )?(?:messages|chat) (?:from|with)) (.+?)(?: (?:trên|bên|on) {SITE})?", t)):
        verb, person, site = m[1], m[2], m[3] or ""
        if not re.fullmatch(SITE, person):
            summary = verb.startswith(("tóm", "summari"))
            return (lambda: messaging.read_chat(person, site, summary)), "Chờ Ngài xác nhận.", "Waiting for your confirmation."
        verb, site = m[1], person  # "tin nhắn của instagram" is the whole inbox
    else:
        m = (re.fullmatch(rf"{READ}(?: các)? (?:tin nhắn|hộp thư)(?: mới)?(?: (?:(?:trên|bên|của|ở) )?{SITE})?", t)
             or re.fullmatch(rf"{READ} (?:my )?(?:new )?(?:{SITE} )?(?:messages|inbox|emails)", t)
             or re.fullmatch(rf"(check|kiểm tra|đọc|tóm tắt) {SITE}", t))
        if not m:
            return None
        site = m[2]
    if not local:  # the cloud AI sorts the list (read_inbox), as before
        return None
    key = messaging.site_name(site or "")
    return (lambda: chatreader.local_summary(key, vi)), "Đang tóm tắt trên máy.", "Summarising on this PC."

def match(text):
    """(action, sentence to say, language) or None."""
    t = clean(text)
    chosen = config.settings["language"]
    vi = chosen == "vi" if chosen in ("vi", "en") else bool(re.search(VIETNAMESE, t))
    lang = "vi" if vi else "en"
    def reply(action, v, e):
        return action, v if vi else e, lang
    is_ = lambda pattern: re.fullmatch(pattern, t)

    if is_(r"(?:xóa|xoá) (?:hết|tất cả|toàn bộ)(?: các)? (?:ghi chú|notes?)|(?:clear|delete) all (?:my )?notes"):
        return reply(lambda: features.forget_notes(all=True), "Vâng.", "Yes, sir.")
    if is_(r"(?:xóa|xoá|hủy|huỷ) (?:hết|tất cả|toàn bộ)(?: các)? (?:lời nhắc|nhắc nhở|reminders?)|(?:cancel|clear|delete) all (?:my )?reminders"):
        return reply(lambda: features.cancel_reminders(all=True), "Đang hủy lời nhắc.", "Cancelling the reminders.")
    if (m := is_(rf"(?:chẩn đoán|diagnose) {SITE}(?: (.+))?")):
        return reply(lambda: messaging.diagnose(m[1], m[2] or ""), "Đang chẩn đoán, chờ một chút.", "Checking the page.")
    if (m := is_(rf"(?:gọi( video)?(?: điện)?( video)? cho|(video )?call) (.+?) (?:trên|bên|qua|on) {SITE}")):
        video = bool(m[1] or m[2] or m[3])
        return reply(lambda: messaging.call_contact(m[4], m[5], video), "Chờ Ngài xác nhận.", "Waiting for your confirmation.")
    if (m := is_(r"(tắt|bật) (?:thông báo|báo) (?:tin nhắn|mess|tin mới)|turn (off|on) (?:chat|message) alerts")):
        on = m[1] == "bật" or m[2] == "on"
        return reply(lambda: chatreader.set_chat_alerts(on), "Đã bật báo tin mới." if on else "Đã tắt báo tin mới.",
                     "Message alerts are on." if on else "Message alerts are off.")
    if (found := messages(t, vi)):
        return reply(*found)
    if is_(r"tắt đèn( bàn)? phím|turn off (the )?keyboard( light| backlight)?"):
        return reply(lambda: features.set_keyboard("", 0), "Đã nhận, đang tắt đèn phím.", "Turning the keyboard light off.")
    if (run := keyboard(t)):
        return reply(run, "Vâng, đang đổi đèn.", "Changing the lights, sir.")
    if (m := is_(r"(tăng|giảm) âm lượng(?: (thêm|lên|xuống))?(?: (\d+))?%?|(?:turn )?volume (up|down)(?: by)?(?: (\d+))?%?")):
        if m[2] in ("lên", "xuống") and m[3]:  # "lên 50" is a target level, not a step
            return reply(lambda: tools.set_volume(int(m[3])), "Vâng, thưa Ngài.", "Yes, sir.")
        up, amount = m[1] == "tăng" or m[4] == "up", m[3] or m[5]
        return reply(lambda: tools.change_volume(int(amount or 10) * (1 if up else -1)), "Vâng, thưa Ngài.", "Yes, sir.")
    if (m := is_(r"(?:đặt |chỉnh )?âm lượng (?:còn |là |lên |xuống )?(\d+)%?|(?:set )?volume (?:to )?(\d+)%?")):
        return reply(lambda: tools.set_volume(int(m[1] or m[2])), "Vâng, thưa Ngài.", "Yes, sir.")
    if is_(r"tắt tiếng|tắt âm thanh|mute"):
        return reply(lambda: tools.set_mute(True), "Đã tắt tiếng.", "Muted.")
    if is_(r"bật tiếng|bật âm thanh|unmute"):
        return reply(lambda: tools.set_mute(False), "Đã bật tiếng.", "Sound is on.")
    if (m := is_(r"(tăng|giảm) độ sáng(?: (thêm|lên|xuống))?(?: (\d+))?%?|brightness (up|down)(?: (\d+))?%?")):
        if m[2] in ("lên", "xuống") and m[3]:
            return reply(lambda: tools.set_brightness(int(m[3])), "Vâng, thưa Ngài.", "Yes, sir.")
        return reply(lambda: brightness_step(m[1] == "tăng" or m[4] == "up", m[3] or m[5]), "Vâng, thưa Ngài.", "Yes, sir.")
    if (m := is_(r"(?:đặt |chỉnh )?độ sáng (?:còn |là |lên |xuống )?(\d+)%?|(?:set )?brightness (?:to )?(\d+)%?")):
        return reply(lambda: tools.set_brightness(int(m[1] or m[2])), "Vâng, thưa Ngài.", "Yes, sir.")
    if is_(r"tạm dừng( nhạc| video)?|dừng nhạc|phát tiếp|tiếp tục phát|pause( music| the music| video)?|resume"):
        return reply(lambda: tools.media("play_pause"), "Vâng.", "Yes, sir.")
    if is_(r"(chuyển )?bài (tiếp|sau)( theo)?|next (song|track)"):
        return reply(lambda: tools.media("next"), "Vâng.", "Yes, sir.")
    if is_(r"(quay lại )?bài trước|previous (song|track)"):
        return reply(lambda: tools.media("previous"), "Vâng.", "Yes, sir.")
    if is_(r"kh(óa|oá) (máy|máy tính|màn hình)|lock( the)? (computer|pc|screen)"):
        return reply(lambda: tools.power_now("lock"), "Đang khóa máy.", "Locking the computer.")
    if is_(r"(bật )?giọng nhanh|fast voice"):
        return reply(lambda: voice_mode(True), "Đã bật giọng nhanh.", "Fast voice is on.")
    if is_(r"(bật )?giọng (tự nhiên|thường)|natural voice"):
        return reply(lambda: voice_mode(False), "Đã dùng giọng tự nhiên.", "Natural voice is on.")
    if is_(r"(?:mở|bật|vào|open|turn on|go to)(?: giùm| giúp| dùm)?(?: tôi| mình)?(?: trang| web)? you ?tube(?: lên)?(?: (?:giùm|dùm|cho) (?:tôi|mình))?(?: lên)?"):
        return reply(lambda: webapps.open_site("youtube"), "Đang mở YouTube.", "Opening YouTube.")
    if (m := is_(r"(?:mở|open) (trang web |web )?(.+?)( trên web| trên trình duyệt| in the browser)?")) and webapps.site_key(m[2]):
        web = bool(m[1] or m[3])
        return reply(lambda: webapps.open_site(m[2], web), f"Đang mở {m[2]}.", f"Opening {m[2]}.")
    if (m := is_(r"(?:mở|open)(?: ứng dụng| app)? (.+)")) and (hit := app(m[1])):
        return reply(lambda: tools.open_app(hit), f"Đang mở {hit}.", f"Opening {hit}.")
    return None
