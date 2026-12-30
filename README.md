# JARVIS - multilingual voice assistant HUD for Windows

**New here? Follow [GUIDE.md](GUIDE.md), step by step.**

![HUD](JARVIS/docs/hud.png)

> **Early release, tried on little real hardware. Please read "Before you start".**

[(https://github.com/user-attachments/assets/6399386e-cc14-4f31-8360-4b4429a85005)](https://github.com/user-attachments/assets/6399386e-cc14-4f31-8360-4b4429a85005)

## Before you start
- **Windows 10 (2004 or newer) or Windows 11, 64-bit.** Windows 7/8, macOS and Linux do not work. Windows on ARM is untested.
- You need internet, a few GB of free disk space and a free Google Gemini API key (the free quota is limited).
- Microphone and webcam are optional. Without a microphone, type in the chat box.
- Keyboard colors and fan modes need an ASUS laptop (colors need [G-Helper](https://github.com/seerge/g-helper), running).

## Install
1. Install [Python 3.13 or 3.12, 64-bit](https://www.python.org/downloads/windows/), including the "py launcher".
2. On GitHub click **Code > Download ZIP**, then **Extract All** to a folder such as `C:\JARVIS`. Do not run from inside the ZIP. Open the inner `JARVIS` folder, where `install.bat` is.
3. Double-click `install.bat` and wait for **Done**. If SmartScreen appears, read the file, then choose More info > Run anyway.
4. Get a key at https://aistudio.google.com/apikey, open `.env` in Notepad, paste it after `GEMINI_API_KEY=`, save.
5. Double-click `run.bat`. Allow microphone and camera in Windows privacy settings.

## Use
Say "Jarvis, open Notepad" or type in the chat box, in your own language.

- "open Facebook / WhatsApp / Zalo": opens the installed app, otherwise the website. Add "in the browser" to force the website (Messenger is always the website).
- Messages, mail, calls, alarms and places: see the tables below.

| Shortcut | Action |
|---|---|
| Ctrl+Alt+C | Chat box |
| Ctrl+Alt+Space | Listen now |
| Ctrl+Alt+O / D | Open / translate highlighted text |
| Ctrl+Alt+H or Esc | Shrink |
| Ctrl+Alt+J / K | Full HUD / Quit |

Choose your language in the **CONVERSATION** box (15 languages or Auto detect).

**WEBCAM** switches the live view, **VOICE** mutes spoken replies, **LITE** reduces load. Type a city in the weather box (`auto` = by IP).

## Chat reader and local AI
- `chat_extension` (Chrome, Edge, Coc Coc: Developer mode > Load unpacked) lets JARVIS work with WhatsApp Web, Zalo Web, Messenger, Instagram Direct and Gmail. `extension` lets it read web pages and Google Maps.
- Optional local AI ([details](GUIDE.md#local-ai-with-ollama-optional)): install [Ollama](https://ollama.com), then in cmd:
```
ollama pull qwen3.5:9b
setx OLLAMA_CONTEXT_LENGTH 16384
```
Restart Ollama and set `OLLAMA_MODEL=qwen3.5:9b` in `.env`. It is a backup when Gemini fails, and message summaries then run on your PC.
- The chat reader works with Zalo Web, not the Zalo app, and no call button was found in Zalo Web.
- Quick commands (volume, open, media) work while the AI is busy. Two AI requests still run one after the other.

**Limits:** the chat reader breaks if a site changes its page. Inbox summaries use the list preview only (20 chats). WhatsApp can be listed, but not opened or written to. Gmail account choice, calls on a video button and Google Maps reading have had little or no real testing. Local models are slower and less accurate, especially in Vietnamese.

## Messages, mail, calls
Needs `chat_extension` loaded and the sites signed in ([setup](GUIDE.md#messages-mail-and-calls-optional)).

| Say or type | What happens |
|---|---|
| "xem tin nhắn mess", "check ig", "xem tin nhắn zalo", "kiểm tra gmail" | Lists the inbox and sorts it |
| "đọc tin nhắn của Lan trên ig" | After **ok**, opens the chat and reads the last messages (the other person may see it as read) |
| "tóm tắt tin nhắn của Lan trên mess" | Same, summarised on this PC (needs Ollama) |
| "nhắn cho Mẹ trên zalo là tối nay con về muộn" | Writes the message into the chat box; **ok** sends it, **cancel** leaves it there |
| "gửi mail cho cô Ngân xin nghỉ học thứ sáu" | Opens a Gmail draft; **ok** sends it |
| "gọi cho Huy Ho trên messenger", "gọi video cho Lan trên ig" | After **ok**, presses the call button |
| "nhớ rằng cô Ngân có email ngan@example.com" | Saved as a note, used when you write to her |
| "bật / tắt thông báo tin nhắn" | New-message alerts (off by default) |

Confirm words: ok, oke, okay, làm đi, gửi đi, được rồi, đồng ý, xác nhận. **Anyone near the microphone can say them.**

## Timers, alarms, places
| Say or type | What happens |
|---|---|
| "10 phút nữa gọi tôi dậy và bật nhạc remix trên youtube, âm lượng 60" | Alarm with music at that volume |
| "lúc 16 giờ 30 mở tiktok", "30 phút nữa viết mail cho cô Ngân xin nghỉ học" | Opens a site or does a task later; sending still waits for **ok** |
| "hủy tất cả lời nhắc", "xóa hết ghi chú" | Clears reminders; clears saved notes (after **ok**) |
| "tìm quán lẩu ở khu Thủ Đức", "từ KFC Hiệp Bình đến Đại học Việt Đức bao xa" | Opens Google Maps and reads the answer (needs `extension`) |

Timers run **once**, and only while JARVIS is running and the PC is awake.

## More commands
- **Multi-step tasks:** JARVIS shows a plan, waits for Confirm, and asks again before risky file or app actions. **STOP** cancels. Plans are written by an AI, so read them.
- **Other AIs:** "ask Claude / ChatGPT / DeepSeek ...". With an API key in `.env` it answers directly. API use is billed separately from ChatGPT Plus or Claude Pro. Without a key the website opens and the prompt is pasted; you press Enter. Without a Gemini key, typed commands still work with another key.
- "tidy my Downloads", "rename ... in Pictures", "find files containing ...", "delete ... to the Recycle Bin"
- "save this layout as work", "run work", "start with Windows", "force close Chrome", "open Bluetooth settings", "show clipboard history"

Clipboard history (last 20 items) stays in memory. Text that looks like a password, key, code or card number is skipped, but this is a guess. It is sent to the AI only when you ask for it.

## Privacy and safety
- While the mic is on, speech is sent to Google, **including speech without the wake word**.
- Commands, saved notes (including contacts you asked it to remember), email headers, inbox lists, the text of Google Maps results, and screenshots or webcam images you ask about go to the AI (Gemini by default). Google may use free-tier data. With Ollama, the message commands above stay on your PC. The text of a single chat is never sent to a cloud AI.
- Spoken replies, including message summaries, alerts and chats you asked it to read, are sent to Microsoft's online voice service (edge-tts). "Fast voice" uses the Windows voice when your language is installed.
- With Telegram set up, screenshots, webcam pictures and intruder photos travel through Telegram.
- Weather sends your IP to ipwho.is and your location to [Open-Meteo](https://open-meteo.com) (free for non-commercial use).
- The live screen/webcam view stays on your PC.
- An AI controlling a PC can make mistakes. Telegram shutdown, restart and sleep wait for you to send `confirm`.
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

## Tests
`python tests/test_logic.py` checks the logic with Windows and AI services faked. It does not replace testing on a real PC.

## License
MIT for this code. It depends on PyQt6 (GPL v3), so bundled or compiled builds must follow the GPL. A fan project, not affiliated with Marvel or Disney.
