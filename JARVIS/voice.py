"""Speaking (online voice with offline fallback) and listening."""
import asyncio, logging, os, queue, re, threading, time
import config, tools, features

# how "Jarvis" often comes out with different accents; add your own with WAKE_WORDS in .env
EXTRA = [re.escape(w.strip()) for w in os.getenv("WAKE_WORDS", "").split(",") if w.strip()]
WAKE = re.compile("".join(w + "|" for w in EXTRA) + r"jarvis|javis|jarves|jarvit|jervis|gia\s*vít|gia\s*vis|da\s*vít|chà\s*vít|giác\s*vít|贾维斯|賈維斯|ジャービス|ジャーヴィス|자비스|джарвис|जार्विस|جارفيس|จาร์วิส", re.I)

def chunks(text, limit=180):
    """Sentence-sized pieces, so speech can start before everything is synthesised."""
    out = []
    for s in re.split(r"(?<=[.!?…])\s+|(?<=[。！？])|\n+", re.sub(r"[*#_`|]", " ", text)[:4000]):
        s = s.strip()
        while len(s) > limit:
            cut = s.rfind(" ", 0, limit) if " " in s[:limit] else limit
            out.append(s[:cut]); s = s[cut:].strip()
        if not s:
            continue
        if out and len(out[-1]) + len(s) < 60:
            out[-1] += " " + s
        else:
            out.append(s)
    return out

class Speaker:
    def __init__(self, on_state, on_error):
        self.q, self.stop, self.speaking = queue.Queue(), threading.Event(), False
        self.on_state, self.on_error, self.on_done = on_state, on_error, lambda: None
        self.online_after = 0   # the online voice is skipped until then, after it failed
        threading.Thread(target=self.run, daemon=True).start()

    def say(self, text, lang):
        self.q.put((text, lang))

    def hush(self):
        while not self.q.empty():
            self.q.get_nowait()
        self.stop.set()

    def run(self):
        try:
            from comtypes import CoInitialize
            CoInitialize()
        except ImportError:
            pass
        while True:
            text, lang = self.q.get()
            if features.senses["mouth"]:  # muted: drop the text, but still reset "speaking" below
                self.speaking = True; self.stop.clear(); self.on_state("speak")
                try:
                    self.speak(text, lang)
                except Exception as e:
                    logging.exception("speak"); self.on_error(f"Voice error: {e}")
                time.sleep(0.2)
            if self.speaking and self.q.empty():
                self.speaking = False; self.on_state("idle"); self.on_done()

    def synth(self, text, lang, index):
        import edge_tts
        voice = config.LANGUAGES[lang][2] if lang in config.LANGUAGES else config.FALLBACK_VOICE
        path = config.DATA / f"tts_{index}.mp3"
        asyncio.run(asyncio.wait_for(edge_tts.Communicate(text, voice, rate="+12%", connect_timeout=5,
                                                          receive_timeout=12).save(str(path)), 20))
        return path

    def speak(self, text, lang):
        parts = chunks(text)
        if config.settings.get("fast_voice"):  # Windows voice starts at once
            while parts and not self.stop.is_set() and self.offline(parts[0], lang):
                parts.pop(0)
        files = queue.Queue(maxsize=2)
        def produce():
            online = time.time() >= self.online_after
            for i, c in enumerate(parts):
                if self.stop.is_set():
                    break
                path = None
                if online:
                    try:
                        path = self.synth(c, lang, i)
                    except Exception as e:
                        logging.warning("edge-tts failed: %r", e); online = False
                        self.online_after = time.time() + 300
                files.put((c, path))
            files.put(None)
        threading.Thread(target=produce, daemon=True).start()
        while item := files.get():
            text, path = item
            if self.stop.is_set():
                continue
            if path and self.play(path):
                continue
            if not self.offline(text, lang):
                if not path:   # no Windows voice for this language: the online one is the only chance
                    try:
                        if self.play(self.synth(text, lang, 99)):
                            continue
                    except Exception as e:
                        logging.warning("edge-tts failed: %r", e)
                self.on_error(f"No voice for '{lang}'. Install it in Windows Settings > Time & language > Speech.")

    def play(self, path):
        import pygame
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.load(str(path)); pygame.mixer.music.play()
            while pygame.mixer.music.get_busy() and not self.stop.is_set():
                time.sleep(0.03)
            pygame.mixer.music.stop(); pygame.mixer.music.unload()
            return True
        except pygame.error:
            logging.exception("playback"); pygame.mixer.quit()  # reopen next time (device may have changed)
            return False

    def offline(self, text, lang):
        """Windows built-in voice, used when the online voice fails."""
        try:
            from comtypes.client import CreateObject
            sapi = CreateObject("SAPI.SpVoice")
            query = f"Language={config.LANGUAGES[lang][3]:X}" if lang in config.LANGUAGES else ""
            if not query:
                return False
            found = sapi.GetVoices(query)
            if not found.Count:  # voices added in Windows Settings live in a second list
                category = CreateObject("SAPI.SpObjectTokenCategory")
                category.SetId(r"HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech_OneCore\Voices", False)
                found = category.EnumerateTokens(query)
            if not found.Count:
                return False
            sapi.Voice = found.Item(0)
            sapi.Speak(text, 1)
            while not sapi.WaitUntilDone(50):
                if self.stop.is_set():
                    sapi.Speak("", 3)
                    break
            return True
        except Exception:
            logging.exception("sapi")
            return False

def answer_word(text):
    return " ".join(re.sub(r"[,.!。！]", " ", WAKE.sub("", text)).lower().split())

def is_answer(text):
    return answer_word(text) in tools.YES + tools.NO

def listen_loop(app):
    import speech_recognition as sr
    import fast, live  # imported here: fast.py itself imports this module
    rec = sr.Recognizer()
    rec.pause_threshold, rec.non_speaking_duration, rec.operation_timeout = 0.45, 0.3, 8
    while True:
        try:
            with sr.Microphone() as mic:
                rec.adjust_for_ambient_noise(mic, 0.6)
                app.log("Microphone ready. Say 'Jarvis'.", True)
                read = lambda: mic.stream.read(mic.CHUNK)
                talk = lambda first=None: live.available(app) and live.run(app, read, mic.SAMPLE_RATE, first)
                while True:
                    if not (app.mic_on and features.senses["ears"]) or app.speaker.speaking:
                        time.sleep(0.1); continue
                    if time.time() < app.ptt and live.available(app):   # J: start talking at once
                        app.ptt = 0
                        if not talk():
                            app.ptt = time.time() + 8
                        continue
                    try:
                        audio = rec.listen(mic, timeout=1.5, phrase_time_limit=12)
                    except sr.WaitTimeoutError:
                        continue
                    if app.speaker.speaking or not (app.mic_on and features.senses["ears"]):
                        continue
                    if time.time() < app.ptt and not tools.waiting():  # J was pressed
                        app.ptt = 0
                        if talk(audio.get_raw_data()):
                            continue
                        if os.getenv("GEMINI_API_KEY"):  # the model hears which language it is
                            app.submit("audio", audio.get_wav_data(convert_rate=16000, convert_width=2))
                        else:
                            try:
                                app.submit("text", rec.recognize_google(audio, language=app.stt_code()))
                            except Exception as e:
                                logging.warning("speech recognition %r", e)
                        continue
                    if app.busy:  # the AI is working: only quick commands with the wake word
                        try:
                            text = rec.recognize_google(audio, language=app.stt_code())
                        except Exception:
                            continue
                        if WAKE.search(text) and fast.match(text):
                            app.submit("text", text)
                        continue
                    auto = config.settings["language"] == "auto" and bool(os.getenv("GEMINI_API_KEY"))
                    awake = time.time() < app.awake_until
                    wav = lambda: audio.get_wav_data(convert_rate=16000, convert_width=2)
                    short = len(audio.frame_data) < audio.sample_rate * audio.sample_width * 4.5
                    if auto and awake and not short and not tools.waiting():   # follow-up: the model detects the language
                        if not talk(audio.get_raw_data()):
                            app.submit("audio", wav())
                        continue
                    try:
                        text = rec.recognize_google(audio, language=app.stt_code())
                    except sr.UnknownValueError:
                        if auto and awake and not tools.waiting():
                            app.submit("audio", wav())
                        continue
                    except (sr.RequestError, TimeoutError) as e:
                        logging.warning("speech recognition %s", e); app.log("Speech recognition is offline", False); continue
                    if os.getenv("WAKE_DEBUG"):
                        app.log("Heard: " + text)
                    if tools.waiting() and is_answer(text):
                        app.submit("text", text)
                    elif (WAKE.search(text) or awake) and fast.match(text):
                        app.submit("text", text)  # a common command: no need to send audio to the AI
                    elif WAKE.search(text) or awake:
                        if talk(audio.get_raw_data()):
                            continue
                        app.submit("audio", wav()) if auto else app.submit("text", text)
        except Exception as e:
            logging.exception("microphone"); app.log(f"Microphone error: {e}", False)
            time.sleep(15)
