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
3. Do not move the folder after installing. If you do, delete the `.venv` folder and install again.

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
3. Say "Jarvis, open Notepad", or press **Ctrl+Alt+C** and type. Quit with **Ctrl+Alt+K**.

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
- "summarise my Messenger messages" (or WhatsApp, Instagram): install the browser helper below, sign in first, and keep that tab in front while it reads (about 10 seconds). Message text goes to the AI. Opening Messenger may mark the newest chat as seen.

## Chat alerts and summaries [OPTIONAL]
1. Open `chrome://extensions` > **Developer mode** > **Load unpacked** > choose the `chat_extension` folder.
2. Sign in to WhatsApp Web, facebook.com/messages or Instagram Direct and keep the tab open (reload it once after installing).
3. JARVIS announces new activity. Say "summarise my messages" for a summary, "turn off chat alerts" to stop.

Good to know: only the chat list is read (not whole conversations), it may miss or misread things, and without a local AI the text goes to your cloud AI. After reinstalling the extension, delete the `chat_origin` line in `data\settings.json`.

## Local AI [OPTIONAL]
1. Install Ollama from https://ollama.com. It needs several GB of disk space and enough RAM.
2. In a command window run `ollama pull <model name>` (pick a small model with tool support).
3. Put the same name after `OLLAMA_MODEL=` in `.env` and restart JARVIS.

Only the exact commands "summarise my messages" / "tóm tắt tin nhắn" (optionally naming one app) stay on your PC. Other wording may go to the cloud AI. The spoken answer may still use the online voice.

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
- **Telegram:** message @BotFather, send `/newbot`, put the token in `TELEGRAM_BOT_TOKEN` and your chat ID in `TELEGRAM_CHAT_ID`. Anyone who gets the token is a risk; shutdown, restart and sleep wait for you to send `confirm`.
- **Start with Windows:** say "start with Windows".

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
