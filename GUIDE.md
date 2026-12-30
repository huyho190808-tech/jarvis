# JARVIS setup guide (no technical knowledge needed)

**[REQUIRED]** = you must do it. **[OPTIONAL]** = only if you want that feature.

## Before you begin [REQUIRED]
- A PC with **Windows 10 (version 2004 or newer) or Windows 11, 64-bit**. To check: press the Windows key, type `winver`, press Enter; then Settings > System > About > System type.
- Internet and a few GB of free space. Windows 7/8, Mac, Linux and phones do not work.
- This is an early release that has **not been fully tested on real Windows PCs**. Back up important files first.

## Step 1. Install Python [REQUIRED]
1. Open https://www.python.org/downloads/windows/
2. Download **Python 3.13, Windows installer (64-bit)**. Not 3.14, not 32-bit.
3. Run it. Tick **Add python.exe to PATH** and keep **py launcher** selected, then click Install.

## Step 2. Download JARVIS [REQUIRED]
1. On the GitHub page click the green **Code** button > **Download ZIP**.
2. Right-click the ZIP > **Extract All** > choose `C:\JARVIS`. Never run files from inside the ZIP.
3. Open the extracted folder until you see `install.bat` (it is in the inner `JARVIS` folder, for example `C:\JARVIS\jarvis-main\JARVIS`). All steps below happen there.
4. Do not move the folder after installing. If you do, delete the `.venv` folder and install again.

## Step 3. Install [REQUIRED]
1. Double-click `install.bat`. If "Windows protected your PC" appears: More info > Run anyway (only if you downloaded it from the official page).
2. Wait, possibly several minutes, until it says **Done**. If it says INSTALL FAILED, see Problems below.

## Step 4. Get an AI key [REQUIRED: at least one]
A key is like a password that lets JARVIS use an AI. **Never show it to anyone or post screenshots of it.**

| AI | Where to get a key | Cost |
|---|---|---|
| **Gemini (recommended)** | https://aistudio.google.com/apikey : sign in, **Create API key**, Copy | Free tier with limits |
| ChatGPT [OPTIONAL] | https://platform.openai.com/api-keys | Paid, separate from ChatGPT Plus |
| Claude [OPTIONAL] | https://console.anthropic.com : API Keys | Paid, separate from Claude Pro |
| DeepSeek [OPTIONAL] | https://platform.deepseek.com : API keys | Paid |

Without Gemini: typing works, voice needs a fixed language (pick it in the Conversation box), and screen/webcam questions are unavailable.

**Paste the key:** in the JARVIS folder right-click `.env` > Open with > Notepad. Paste right after the `=`, no spaces or quotes, for example `GEMINI_API_KEY=abc123`. Press Ctrl+S.

## Step 5. Start [REQUIRED]
1. Double-click `run.bat`.
2. Turn on Settings > Privacy & security > **Microphone** and **Camera** > allow desktop apps.
3. In the **CONVERSATION** box (bottom middle), change **Auto detect** to your language. It is saved. With a fixed language, voice commands can also fall back to the local AI.
4. Say "Jarvis, open Notepad", or press **Ctrl+Alt+C** and type. Quit with **Ctrl+Alt+K**.

## Small reactor and self check
- **SHRINK**, Esc or Ctrl+Alt+H shrinks JARVIS to a small reactor. **Click** it to reopen, **drag** it to move it, right-click for the menu.
- A 4.5 second start animation with sound plays; click to skip. With **LITE ON** it is skipped from the next start.
- Something broken? Type **check** in the chat box (works even if the AI does not) or say "Jarvis, check yourself".

## Fast commands and keyboard effects
- These run at once without the AI (English or Vietnamese): keyboard color and effects, volume, brightness, play/pause/next, lock, and "open <exact app name>" (also common websites such as Facebook).
- Effects: static, breathe, color cycle, rainbow, strobe and more, for example "keyboard breathing red" or "đèn phím nhấp nháy màu xanh lá". Which effects light up depends on your keyboard.
- Say "fast voice" (giọng nhanh) to use the Windows voice, which starts at once. Say "natural voice" (giọng tự nhiên) to switch back.

## Apps, websites and messages
- "open WhatsApp" opens the app if it is in the Start menu, otherwise the website. "open WhatsApp in the browser" forces the website.
- "summarise my Messenger messages" (or WhatsApp, Instagram; Zalo Web too with Ollama): install the browser helper below, sign in first, and keep that tab in front while it reads (about 10 seconds). Message text goes to the AI. Opening Messenger may mark the newest chat as seen.

## Which accounts does JARVIS read? [OPTIONAL but recommended]
**Note: JARVIS reads wherever you install the extensions.** It has no accounts of its own.

You can use a Chrome profile you already have, where you are signed in. Or, to keep things separate, make a new one:

1. Use your existing profile, or click your picture (top right) > **Add Chrome profile** > name it **JARVIS**.
2. In that profile, check you are signed in to the accounts you want read.
3. Install `extension` and `chat_extension` (below) in **that profile only**.
4. Make Chrome your default browser: Windows Settings > Apps > Default apps > Google Chrome.
5. Click that profile's window before asking JARVIS to open a site.

## Chat alerts and summaries [OPTIONAL]
1. Open `chrome://extensions` > **Developer mode** > **Load unpacked** > choose the `chat_extension` folder.
2. Sign in to WhatsApp Web, chat.zalo.me, facebook.com/messages or Instagram Direct and keep the tab open (reload it once after installing).
3. JARVIS announces new messages, with the sender and the preview line, shown and spoken. Say "summarise my messages" for a summary, "turn off chat alerts" to stop.

Good to know: alerts and summaries use only the chat list. A conversation is opened only when you ask and confirm (see "Read and send messages"). It may miss or misread things, and in summaries without a local AI the text goes to your cloud AI. After reinstalling the extension, delete the `chat_origin` line in `data\settings.json`.

## Local AI with Ollama [OPTIONAL]
Recommended with 16 GB of RAM or more. Keep your Gemini key: Gemini stays the main AI, Ollama is the backup and summarises messages on your PC.

1. Install from https://ollama.com/download. Close the "Run Ollama" window.
2. Press the Windows key, type `cmd`, press Enter.
3. Download one model:

| Your RAM | Command |
|---|---|
| 8 GB (may be slow) | `ollama pull qwen3.5:4b` |
| 16 GB or more | `ollama pull qwen3.5:9b` |

4. Wait for `success`. Then give the model more room, because JARVIS sends a long list of tools:
```
setx OLLAMA_CONTEXT_LENGTH 16384
```
5. Right-click the llama icon near the clock (maybe under `^`) > **Quit Ollama**. Press the Windows key, type `ollama`, open it again. (Restarting the PC also works.)
6. In `.env` set `OLLAMA_MODEL=` to the same name, for example `OLLAMA_MODEL=qwen3.5:9b`. Restart JARVIS.
7. After using it once, check with:
```
ollama ps
```
The **CONTEXT** column should show 16384.

Typing just `ollama` opens a menu you do not need: press **Esc** to leave it.

Only the exact commands "summarise my messages" / "tóm tắt tin nhắn" (optionally naming messenger, whatsapp, instagram or zalo) stay on your PC. Other wording may go to the cloud AI. Local AI cannot look at the screen. The spoken answer may still use the online voice.

## Zalo
"open Zalo" opens the installed app; "open Zalo in the browser" opens the website. The chat reader works with **Zalo Web** (chat.zalo.me), **not the Zalo app**. Ways to try (not tested yet):
- **App:** show the chats on screen, press Esc to shrink JARVIS, then type "look at my screen and summarise my Zalo messages". Needs a Gemini key; the screenshot is sent to Google.
- **Web (recommended):** sign in to https://chat.zalo.me with `chat_extension` installed, then see "Read and send messages" below.

## Read and send messages [OPTIONAL, new and not tested on real accounts]
Needs the chat reader extension (reload it in `chrome://extensions` after updating) in the Chrome profile named in `CHROME_PROFILE`.

- "check tin nhắn của Mẹ trên zalo" opens that chat and reads the last messages, after you say **ok**. The other person may see it as read.
- "nhắn cho Mẹ trên zalo là tối nay con về muộn": JARVIS writes the message and puts it in the chat box. **ok** sends it, **cancel** leaves it there. Needs an AI key.
- "gửi mail cho ten@example.com xin nghỉ học thứ sáu": opens a Gmail draft. **ok** sends it.
- One person is chosen by default. For a group, say "nhóm" before its name ("nhắn cho nhóm Gia đình trên zalo ..."). "mess", "fb" and "ig" work as service names.
- Group detection is a best guess, mostly on Messenger and Instagram. **Read the chat name before saying ok.**
- New messages are announced from the chat list without opening the chat.

Confirm words: ok, oke, okay, làm đi, gửi đi, được rồi, đồng ý, xác nhận. Anyone near the microphone can say them.
Chat text is not given to the chat AI, but reading it aloud uses the online voice (Microsoft). Press VOICE to turn speech off.

## Always open the same Chrome profile [OPTIONAL]
In the right Chrome window go to `chrome://version`, copy the last part of **Profile Path** (`Default`, `Profile 1`, ...), set `CHROME_PROFILE=` to it in `.env`, restart JARVIS.

## Browser control [OPTIONAL]
Lets JARVIS summarise pages, open the 3rd result and fill forms.

**Chrome, Edge or Coc Coc:** open `chrome://extensions` (Edge: `edge://extensions`) > switch on **Developer mode** > **Load unpacked** > select the `extension` folder. Keep that folder where it is.

**Firefox:** open `about:debugging` > This Firefox > **Load Temporary Add-on** > select `extension\manifest.json`. You must repeat this each time Firefox restarts. If it cannot read pages: `about:addons` > the helper > Permissions > allow all websites.

JARVIS trusts only the first helper that connects. After reinstalling it or changing browser, quit JARVIS and delete the `extension_origin` line in `data\settings.json`.

Use one browser with the helper at a time. It can read the page you are viewing when you ask, and that text goes to the AI. Do not use it on banking pages.

## Other extras [all OPTIONAL]
- **ASUS keyboard colors:** install [G-Helper](https://github.com/seerge/g-helper/releases) and keep it running. ASUS laptops only.
- **Offline voice:** Settings > Time & language > Speech > Add voices.
- **Gmail:** turn on 2-Step Verification, create an app password at https://myaccount.google.com/apppasswords, put your address in `EMAIL_USER` and that password in `EMAIL_PASS`.
- **Telegram:** message @BotFather, send `/newbot`, put the token in `TELEGRAM_BOT_TOKEN` and your chat ID in `TELEGRAM_CHAT_ID`. To find your chat ID, send your bot a message and, before putting the token in `.env`, open `https://api.telegram.org/bot<TOKEN>/getUpdates` and look for `chat` > `id`. Anyone who gets the token is a risk; shutdown, restart and sleep wait for you to send `confirm`.
- **Start with Windows:** say "start with Windows".

## All settings in `.env`
Paste right after `=`, no spaces or quotes. Restart JARVIS after changes. Empty means off or default.

| Setting | What it is for |
|---|---|
| `GEMINI_API_KEY` | Main AI: voice and screen questions (recommended) |
| `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `DEEPSEEK_API_KEY` | Other paid AIs |
| `EMAIL_USER`, `EMAIL_PASS` | Gmail address and app password, to read senders and subjects |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Remote control from your phone |
| `ICS_URLS` | Calendar `.ics` links, separated by commas |
| `STUDY_URL` | Page opened by study mode |
| `GHELPER_EXE` | Path to `GHelper.exe` (ASUS only, usually empty) |
| `JARVIS_API_TOKEN` | Lets programs on this PC send commands on port 5050. Leave empty |
| `JARVIS_DATA_DIR` | Data and log folder (default: `data`) |
| `GEMINI_MODEL`, `OPENAI_MODEL`, `ANTHROPIC_MODEL`, `DEEPSEEK_MODEL` | Use another model |
| `OLLAMA_MODEL` | Local model name |
| `EXTENSION_ORIGIN` | Which browser helper to trust (leave empty) |

## Commands for the command window (cmd)
| Command | What it does |
|---|---|
| `ollama pull qwen3.5:9b` | Download the local model |
| `setx OLLAMA_CONTEXT_LENGTH 16384` | Give the model more room (then restart Ollama) |
| `ollama ps` | Show the loaded model and its context |
| `ollama list` | Show downloaded models |
| `.venv\Scripts\python main.py` | Start JARVIS and show errors (run in the JARVIS folder) |
| `.venv\Scripts\python tests\test_logic.py` | Run the logic tests (in the JARVIS folder) |

To open cmd in the JARVIS folder: open the folder, click the address bar, type `cmd`, press Enter.

## Small things that matter
- JARVIS asks before clicking, pressing Enter, deleting, renaming or closing apps. **Read the question before pressing Confirm.** It expires after 90 seconds.
- Press **STOP** to cancel a plan. An action already running may still finish.
- Click into the window you want controlled before giving the command.
- Apps run "as administrator" cannot be controlled.
- While the mic is on, nearby speech is sent to Google. Turn the mic off for private talks.
- The AI can misunderstand. Do not let it handle payments or passwords.
- After changing `.env`, quit and start JARVIS again.

## Problems
| What you see | What to do |
|---|---|
| Nothing happens on run | Press Ctrl+Alt+J. Still nothing: open the folder, type `cmd` in the address bar, run `.venv\Scripts\python main.py` and read the message. |
| "Python 3.12 or 3.13 is required" | Redo Step 1. |
| INSTALL FAILED | Check internet, delete `.venv`, run `install.bat` again. |
| "Quota" or AI service error | Wait, or check your key and credit. |
| Extension not connected | Start JARVIS, reload the extension, click a normal web page. |
| Uninstall | Say "do not start with Windows", quit, delete the folder, remove the extension. |

## Disclaimer
This software is provided free, "as is", without warranty of any kind. **You use it entirely at your own risk. The author accepts no responsibility or liability** for data loss, damage, charges from AI services, privacy issues or any other consequence of using it.

## Feedback and suggestions
Email **hohuy190808@gmail.com** or open a GitHub issue. Include what you did, what happened and `data\jarvis.log` (check it for personal information first).
