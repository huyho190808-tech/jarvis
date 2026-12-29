# JARVIS - multilingual voice assistant HUD for Windows

**New here? Follow [GUIDE.md](GUIDE.md), step by step.**

![HUD](docs/hud.png)

> **Early release, not yet tested on real hardware. Please read "Before you start".**

https://github.com/user-attachments/assets/cd6a4127-1983-4305-88bd-508fa6d8bd0a

## Before you start
- **Windows 10 (2004 or newer) or Windows 11, 64-bit.** Windows 7/8, macOS and Linux do not work. Windows on ARM is untested.
- You need internet, a few GB of free disk space and a free Google Gemini API key (the free quota is limited).
- Microphone and webcam are optional. Without a microphone, type in the chat box.
- Keyboard colors and fan modes need an ASUS laptop (colors need [G-Helper](https://github.com/seerge/g-helper), running).

## Install
1. Install [Python 3.13 or 3.12, 64-bit](https://www.python.org/downloads/windows/), including the "py launcher".
2. On GitHub click **Code > Download ZIP**, then **Extract All** to a folder such as `C:\JARVIS`. Do not run from inside the ZIP.
3. Double-click `install.bat` and wait for **Done**. If SmartScreen appears, read the file, then choose More info > Run anyway.
4. Get a key at https://aistudio.google.com/apikey, open `.env` in Notepad, paste it after `GEMINI_API_KEY=`, save.
5. Double-click `run.bat`. Allow microphone and camera in Windows privacy settings.

## Use
Say "Jarvis, open Notepad" or type in the chat box, in your own language.

| Shortcut | Action |
|---|---|
| Ctrl+Alt+C | Chat box |
| Ctrl+Alt+Space | Listen now |
| Ctrl+Alt+O / D | Open / translate highlighted text |
| Ctrl+Alt+H or Esc | Shrink |
| Ctrl+Alt+J / K | Full HUD / Quit |

**WEBCAM** switches the live view, **VOICE** mutes spoken replies, **LITE** reduces load. Type a city in the weather box (`auto` = by IP).

## More commands
- **Multi-step tasks:** JARVIS shows a plan, waits for Confirm, and asks again before risky file or app actions. **STOP** cancels. Plans are written by an AI, so read them.
- **Other AIs:** "ask Claude / ChatGPT / DeepSeek ...". With an API key in `.env` it answers directly. API use is billed separately from ChatGPT Plus or Claude Pro. Without a key the website opens and the prompt is pasted; you press Enter. Without a Gemini key, typed commands still work with another key.
- "tidy my Downloads", "rename ... in Pictures", "find files containing ...", "delete ... to the Recycle Bin"
- "save this layout as work", "run work", "start with Windows", "force close Chrome", "open Bluetooth settings", "show clipboard history"

Clipboard history (last 20 items) stays in memory and may contain passwords; it is sent to Gemini only when you ask for it.

## Privacy and safety
- While the mic is on, speech is sent to Google, **including speech without the wake word**.
- Commands, email headers, and screenshots or webcam images you ask about go to Gemini. Google may use free-tier data.
- Weather sends your IP to ipwho.is and your location to [Open-Meteo](https://open-meteo.com) (free for non-commercial use).
- The live screen/webcam view stays on your PC.
- An AI controlling a PC can make mistakes. Telegram power commands run without a second confirmation.
- Never share `.env` or the `data` folder.

## Troubleshooting
| Problem | Fix |
|---|---|
| Nothing opens | Run `.venv\Scripts\python main.py` and read the error. It may already be running: press Ctrl+Alt+J. |
| Install fails | Check the Python version and internet, delete `.venv`, run `install.bat` again. |
| No voice | Windows Settings > Time & language > Speech: add your language. |
| Quota used up | Wait, or use another Gemini key. |
| Wrong weather city | VPNs change your IP: type your city. |

Errors are logged in `data\jarvis.log`.

## License
MIT for this code. It depends on PyQt6 (GPL v3), so bundled or compiled builds must follow the GPL. A fan project, not affiliated with Marvel or Disney.
