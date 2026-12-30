**JARVIS setup guide**  
**[REQUIRED]** = you must do it.  **[OPTIONAL]** = only if you want that feature.  
**Before you begin [REQUIRED]**  
- A PC with **Windows 10 (version 2004 or newer) or Windows 11, 64-bit**. To check: press the Windows key, type winver, press Enter; then Settings > System > About > System type.  
- Chrome, Edge or Coc Coc for messages, mail and calls.  
- Internet and a few GB of free space. Windows 7/8, Mac, Linux and phones do not work.  
- This is an early release with **little testing on real Windows PCs**. Back up important files first.  
**Step 1. Install Python [REQUIRED]**  
1. Open [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/ "https://www.python.org/downloads/windows/")  
2. Download **Python 3.13, Windows installer (64-bit)**. Not 3.14, not 32-bit.  
3. Run it. Tick **Add python.exe to PATH** and keep  **py launcher** selected, then click Install.  
**Step 2. Download JARVIS [REQUIRED]**  
1. On the GitHub page click the green **Code** button >  **Download ZIP**.  
2. Right-click the ZIP > **Extract All** > choose C:\JARVIS. Never run files from inside the ZIP.  
3. Open the extracted folder until you see install.bat (it is in the inner JARVIS folder, for example C:\JARVIS\jarvis-main\JARVIS). All steps below happen there.  
4. Do not move the folder after installing. If you do, delete the .venv folder and install again.  
**Step 3. Install [REQUIRED]**  
1. Double-click install.bat. If "Windows protected your PC" appears: More info > Run anyway (only if you downloaded it from the official page).  
2. Wait, possibly several minutes, until it says **Done**. If it says INSTALL FAILED, see Problems below.  
**Updating an older copy:** quit JARVIS, copy the new files over the old ones and choose  **Replace**. Keep your .env file and data folder. Then reload both extensions in chrome://extensions and reload your tabs (F5). Make sure you do not end up with a JARVIS folder inside JARVIS.  
**Step 4. Get an AI key [REQUIRED: at least one]**  
A key is like a password that lets JARVIS use an AI. **Never show it to anyone or post screenshots of it.**  
| | | |  
|-|-|-|  
| **AI** | **Where to get a key** | **Cost** |   
| **Gemini (recommended)** | [https://aistudio.google.com/apikey : sign in, **Create API key**, Copy](https://aistudio.google.com/apikey "https://aistudio.google.com/apikey") | Free tier with limits |   
| ChatGPT [OPTIONAL] | [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys "https://platform.openai.com/api-keys") | Paid, separate from ChatGPT Plus |   
| Claude [OPTIONAL] | [https://console.anthropic.com : API Keys](https://console.anthropic.com "https://console.anthropic.com") | Paid, separate from Claude Pro |   
| DeepSeek [OPTIONAL] | [https://platform.deepseek.com : API keys](https://platform.deepseek.com "https://platform.deepseek.com") | Paid |   
   
Without Gemini: typing works, voice needs a fixed language (pick it in the Conversation box), and screen/webcam questions are unavailable.  
**Paste the key:** in the JARVIS folder right-click .env > Open with > Notepad. Paste right after the =, no spaces or quotes, for example GEMINI_API_KEY=abc123. Press Ctrl+S.  
**Step 5. Start [REQUIRED]**  
1. Double-click run.bat.  
2. Turn on Settings > Privacy & security > **Microphone** and  **Camera** > allow desktop apps.  
3. In the **CONVERSATION** box (bottom middle), change  **Auto detect** to your language. It is saved. With a fixed language, voice commands can also fall back to the local AI.  
4. Say "Jarvis, open Notepad", or press **Ctrl+Alt+C** and type. Quit with  **Ctrl+Alt+K**.  
**What each feature needs**  
After Step 5, set up only what you want. "Restart JARVIS" means quit with Ctrl+Alt+K, then double-click run.bat.  
| | | |  
|-|-|-|  
| **Feature** | **What you must set up** | **How** |   
| Voice, typing, opening apps and websites | Microphone permission (voice only) | Steps 1-5 |   
| Read and write Messenger, Instagram, Zalo | chat_extension, signed-in tabs | [Messages](#anchor-1 "#anchor-1") |   
| Calls on Messenger, Instagram, Zalo | The above, **pop-ups allowed**, browser microphone and camera | [Allow calls](#anchor-2 "#anchor-2") |   
| WhatsApp list | chat_extension, signed in at [https://web.whatsapp.com](https://web.whatsapp.com "https://web.whatsapp.com") | [Messages](#anchor-1 "#anchor-1") |   
| Gmail | chat_extension, EMAIL_USER; app password optional | [Gmail](#anchor-3 "#anchor-3") |   
| Read web pages, Google Maps, fill forms | extension | [Browser control](#anchor-4 "#anchor-4") |   
| Always the same Chrome profile | CHROME_PROFILE | [Profile](#anchor-5 "#anchor-5") |   
| Private summaries, backup AI | Ollama, OLLAMA_MODEL | [Ollama](#anchor-6 "#anchor-6") |   
| Calendar from Google or Outlook | ICS_URLS | [Calendar](#anchor-7 "#anchor-7") |   
| Control from your phone | Telegram bot, token and chat ID | [Telegram](#anchor-8 "#anchor-8") |   
| Spotify search | Spotify app installed and signed in | [Music](#anchor-9 "#anchor-9") |   
| Screen and webcam questions | Gemini key; camera permission for the webcam | Steps 4-5 |   
| Intruder guard | Webcam, your registered face | [Guard](#anchor-10 "#anchor-10") |   
| Keyboard colors, fan | ASUS laptop, G-Helper | [ASUS](#anchor-11 "#anchor-11") |   
| Page opened by study mode | STUDY_URL | [Study page](#anchor-12 "#anchor-12") |   
| Commands from your own programs | JARVIS_API_TOKEN | [Local API](#anchor-13 "#anchor-13") |   
   
**Keyboard shortcuts**  
| | |  
|-|-|  
| **Shortcut** | **What it does** |   
| Ctrl+Alt+C | Open the chat box |   
| Ctrl+Alt+Space | Listen now |   
| Ctrl+Alt+O | Open the link you highlighted with the mouse |   
| Ctrl+Alt+D | Translate the highlighted text into your chosen language (with Auto detect: the language last used). Needs an AI; the text is sent to it |   
| Ctrl+Alt+H, or Esc in the HUD | Shrink to the small reactor (Ctrl+Alt+H also reopens it) |   
| Ctrl+Alt+J | Full screen HUD |   
| Ctrl+Alt+K | Quit |   
   
**Small reactor and self check**  
- **SHRINK**, Esc or Ctrl+Alt+H shrinks JARVIS to a small reactor.  **Click** it to reopen,  **drag** it to move it, right-click for the menu.  
- A 4.5 second start animation with sound plays; click to skip. With **LITE ON** it is skipped from the next start.  
- Something broken? Type **check** in the chat box (works even if the AI does not) or say "Jarvis, check yourself".  
**Fast commands and keyboard effects**  
- These run at once without the AI (English or Vietnamese): keyboard color and effects, volume, brightness, play/pause/next, lock, and "open " (also common websites such as Facebook).  
- Effects: static, breathe, color cycle, rainbow, strobe and more, for example "keyboard breathing red" or "đèn phím nhấp nháy màu xanh lá". Which effects light up depends on your keyboard.  
- Say "fast voice" (giọng nhanh) to use the Windows voice, which starts at once. Say "natural voice" (giọng tự nhiên) to switch back.  
**Apps, websites and messages**  
- "open WhatsApp" opens the app if it is in the Start menu, otherwise the website. "open WhatsApp in the browser" forces the website.  
- To read or write messages, see [Messages, mail and calls.](#anchor-1 "#anchor-1")  
**Which accounts does JARVIS read? [OPTIONAL but recommended]**  
**Note: JARVIS reads wherever you install the extensions.** It has no accounts of its own.  
You can use a Chrome profile you already have, where you are signed in. Or, to keep things separate, make a new one:  
1. Use your existing profile, or click your picture (top right) > **Add Chrome profile** > name it  **JARVIS**.  
2. In that profile, check you are signed in to the accounts you want read.  
3. Install extension and chat_extension (below) in that profile. If Gmail is in another profile, load chat_extension there too, from the same folder, and set GMAIL_PROFILE.  
4. Make Chrome your default browser: Windows Settings > Apps > Default apps > Google Chrome.  
5. Click that profile's window before asking JARVIS to open a site.  
**Messages, mail and calls [OPTIONAL]**  
**Set up**  
**1. Load the two extensions** (in the browser profile where you are signed in):  
1. Type chrome://extensions in the address bar (Edge: edge://extensions) and press Enter.  
2. Switch on **Developer mode** (top right in Chrome, left side in Edge).  
3. Click **Load unpacked** and choose the chat_extension folder inside the JARVIS folder.  
4. Click **Load unpacked** again and choose the extension folder.  
5. Check that both are switched on. Do not move or delete those folders.  
**2. Sign in and reload.** Start JARVIS, open the sites you use, sign in, then press  **F5** on each tab: [https://www.facebook.com/messages, ](https://www.facebook.com/messages "https://www.facebook.com/messages")[https://www.instagram.com/direct/inbox/, ](https://www.instagram.com/direct/inbox/ "https://www.instagram.com/direct/inbox/")[https://chat.zalo.me, ](https://chat.zalo.me "https://chat.zalo.me")[https://web.whatsapp.com, ](https://web.whatsapp.com "https://web.whatsapp.com")[https://mail.google.com. If Messenger asks for a PIN to restore chats, type it.](https://mail.google.com "https://mail.google.com")  
**3. Choose the profile:** see [Always open the same Chrome profile.](#anchor-5 "#anchor-5")  
**4. Test:** say "check ig" or "xem tin nhắn mess". You should get a list.  
**Allow calls (pop-ups, microphone, camera)**  
Calls open in a new window, which the browser blocks unless you allow it.  
1. Type chrome://settings/content/popups (Edge: edge://settings/content/popups) and press Enter.  
2. Find the list of sites **allowed** to send pop-ups (not the blocked list) and click  **Add**.  
3. Add these one at a time: [*.]facebook.com, [*.]instagram.com, chat.zalo.me.  
4. Open each site, click the icon at the left of the address bar > **Site settings**, and set  **Microphone** and  **Camera** to  **Allow**.  
5. Windows: Settings > Privacy & security > Microphone and Camera > allow desktop apps.  
6. Test with a friend who expects it: "gọi cho  trên messenger", then **ok**.  
If nothing happens, look for a blocked pop-up icon at the right of the address bar and choose **Always allow**. JARVIS only presses the call button: you talk and hang up yourself. No call button was found in Zalo Web.  
**Gmail account**  
| | |  
|-|-|  
| **.env** ** setting** | **Meaning** |   
| EMAIL_USER | The Gmail address to read and send from |   
| GMAIL_PROFILE | Chrome profile signed in to it, if it is not the one in CHROME_PROFILE; otherwise empty |   
| EMAIL_PASS | Optional app password. Empty: JARVIS reads the list from the Gmail tab |   
   
Check the **From** line before saying ok.  
**Commands**  
- "xem tin nhắn mess", "check ig", "kiểm tra gmail": the inbox list.  
- "đọc tin nhắn của Mẹ trên zalo": after **ok**, reads the last messages. The other person may see it as read.  
- "nhắn cho Mẹ trên zalo là tối nay con về muộn": the AI turns your points into a polite message and puts it in the chat box. **Read it**, then  **ok** sends it,  **cancel** leaves it there.  
- "gửi mail cho [ten@example.com xin nghỉ học thứ sáu": opens a Gmail draft. **ok** sends it.](mailto:ten@example.com "mailto:ten@example.com")  
- "gọi cho Huy Ho trên messenger", "gọi video cho Lan trên ig": after **ok**, presses the call button. No call button was found in Zalo Web.  
- "nhớ rằng giáo sư Dương có email duong@example.edu": then "gửi mail cho giáo sư Dương ..." is enough. Type addresses rather than saying them. "xóa hết ghi chú" deletes these too.  
Say the chat name as it appears on the screen. One person is chosen by default; for a group, say "nhóm" before its name. "mess", "fb" and "ig" work as service names. Group detection is a best guess, so **read the chat name before saying ok**. JARVIS always asks before sending or calling; a question expires after 90 seconds.  
**New message alerts**  
Off by default. "bật thông báo tin nhắn" turns them on, "tắt thông báo tin nhắn" off. JARVIS says the sender and the preview line once. Keep the tabs open.  
**When something fails**  
| | |  
|-|-|  
| **What JARVIS says** | **What to do** |   
| The extension is not connected | Reload the extension, then reload the tab (F5) |   
| JARVIS is refusing this extension | Quit JARVIS, delete the chat_origin line in data\settings.json, start again |   
| The tab did not answer | Check you are signed in and on the messages page |   
| Click the chat box, then say ok | Click in that tab, then say ok |   
| No chat with that name | Use the exact name on screen, or open that chat yourself and ask again |   
   
Still failing: type "chẩn đoán instagram " (or messenger, zalo). It writes data\diagnose_<site>.txt with the page layout and where that name appears. Read it before sharing it.  
**Everything else you can ask**  
Apart from the fast commands, these need an AI key. Use your own words.  
**Buttons on the screen**  
| | |  
|-|-|  
| **Button** | **What it does** |   
| MIC / VOICE | Turn listening / spoken replies on or off |   
| LOOK, WEBCAM | Ask the AI to describe the screen or the camera picture |   
| GMAIL, AGENDA | Unread mail, today's events |   
| COLORS | Pick one of 28 colors |   
| HUSH / STOP | Stop talking / cancel a plan |   
| LOCK, SHRINK, LITE | Lock the PC, small reactor, lighter graphics |   
| WEBCAM ⇄ | Switch the live view between screen and camera |   
   
You can also use the Google search box, click a quick link or an open window, and copy a reply with ⧉.  
**Music and video**  
- "play lofi music on YouTube" opens the first result.  
- "find Shape of You on Spotify" needs the Spotify app. It only shows the search results: **press Play yourself**.  
- "pause", "next song", "previous song" work with the player that has the media keys.  
**Screen, camera, windows**  
- "what is on my screen?" and "what do you see on the webcam?" send the picture to the AI. Do not use them with private things in view. Needs a Gemini key.  
- "take a screenshot" saves data\screenshot.png; "open the snipping tool" lets you select an area.  
- "minimize Notepad", "snap Chrome to the left", "close Notepad" (closing asks first).  
- "remember my Downloads folder as homework", then "open homework" (give the full path if it does not find it).  
**Calendar and meetings**  
- "add an event on Friday at 2 pm: math exam", "what is on my calendar this week?"  
- "import the calendar on my screen" reads a timetable you have open.  
- Put .ics links in ICS_URLS to include other calendars. "start a Google Meet" opens a new meeting.  
**Modes (fan and keyboard color need an ASUS laptop)**  
| | | | |  
|-|-|-|-|  
| **Say** | **Fan** | **Keyboard** | **Brightness** |   
| "study mode" | silent | purple | 65% |   
| "game mode" | turbo | red | 80% |   
| "battery saver mode" | silent | off | 40% |   
   
Study mode also opens STUDY_URL and reads today's events. You can also say "set the fan to silent / balanced / turbo". At start-up JARVIS sets a cyan-blue keyboard color and restarts G-Helper to apply it.  
**Automatic power actions**  
On by default: unplugging the charger lowers brightness to 50% (and sets the ASUS fan to silent); at 88°C or more the ASUS fan goes to turbo. To turn this off, quit JARVIS, open data\settings.json in Notepad, add "auto_power": false inside the braces (with a comma between entries), save and start again.  
**Intruder guard [OPTIONAL]**  
1. Look at the webcam and say "register my face".  
2. Say "turn the intruder guard on" (or "off").  
An unknown face that stays about 10 seconds while the PC is being used locks it and saves a photo in data (also sent to Telegram if set up). Recognition is basic: it can miss a stranger or lock you out to the Windows sign-in screen. It needs the camera.  
**Power, radios and answers**  
- "lock the computer", "shut down in 1 minute", "restart", "sleep", "cancel shutdown". Shutdown, restart and sleep ask first.  
- "turn Wi-Fi / Bluetooth on or off". Turning one off asks first; without internet the cloud AI stops.  
- "give longer answers" / "keep it short".  
**Multi-step tasks and other AIs [OPTIONAL]**  
Needs an AI key.  
- **Multi-step tasks:** describe the whole job, for example "find my math files, then open the newest one". For a multi-step task JARVIS shows a numbered plan.  **Read it**, then press  **Confirm**. It asks again before risky steps.  **STOP** cancels.  
- **Ask another AI:** "ask Claude ...", "ask ChatGPT ...", "ask DeepSeek ...". With that AI's key in .env, JARVIS answers directly (paid). Without a key it opens the website and pastes your question: press Enter yourself, copy the answer, then say "continue". You can name the browser: "ask ChatGPT in Coc Coc ...".  
**Files, apps and clipboard [OPTIONAL]**  
Needs an AI key. File changes only work inside your Windows user folder, and JARVIS asks before changing anything.  
| | |  
|-|-|  
| **Say or type** | **What happens** |   
| "tidy my Downloads" | Sorts the files into folders by file type |   
| "in Pictures, rename IMG to Holiday in all file names" | Renames many files at once |   
| "find files containing budget in Documents" | Searches inside .txt, .md, .py, .csv, .json and .html files (not Word or PDF) |   
| "find files named report" | Searches names in Desktop, Documents, Downloads and drive D |   
| "delete Downloads/old.zip to the Recycle Bin" | Moves it to the Recycle Bin |   
| "save this layout as work", then "run work" | Remembers open apps and window positions, then restores them |   
| "force close Chrome" | Closes a frozen app. Unsaved work is lost |   
| "open Bluetooth settings" | Opens the Windows settings page |   
| "show clipboard history" | Last 20 copied texts since JARVIS started |   
   
Clipboard history is kept in memory only. Text that looks like a password, key or card number is skipped, but this is a guess.  
**Typing, clicking and web forms [OPTIONAL]**  
Needs an AI key. Click into the target window first.  
| | |  
|-|-|  
| **Say or type** | **What happens** |   
| "type: see you tomorrow" | Pastes the text into the active window. Does not press Enter |   
| "press Ctrl+S" | Allowed: Ctrl+C/V/S/Z/A/T/W, Alt+Tab, Alt+Left, Enter, Esc, Tab, Page Up, Page Down |   
| "click Save" | Clicks the item with that text, after you confirm |   
   
Enter also needs your confirmation, and is refused in message and mail windows.  
On web pages (needs the extension folder, see [Browser control):](#anchor-4 "#anchor-4")  
- "summarise this page"  
- "open the third result"  
- "fill the Full name field with An Nguyen" (never password fields, and the form is not submitted)  
- "click Sign up on this page" (after you confirm)  
**Notes, reminders and quick links [OPTIONAL]**  
- "remember that my class is in room B204", then "what did you remember about class?". Notes are sent to the AI, so do not save secrets.  
- "list my reminders", "cancel the reminder about homework".  
- "in 30 minutes remind me to study and open a meeting" also starts a Google Meet at that time.  
- **Change the LINKS panel:** quit JARVIS, open data\settings.json in Notepad (create it containing {} if it is missing), add the entry below inside the braces, with a comma between entries. This list  **replaces** the default links.  
"links": {"Gmail": "https://mail.google.com", "School": "https://classroom.google.com"}  
   
**Timers and alarms [OPTIONAL]**  
Needs an AI key.  
- "10 phút nữa gọi tôi dậy và bật nhạc remix trên youtube, âm lượng 60"  
- "lúc 16 giờ 30 mở tiktok" (other sites are only opened, nothing is played)  
- "30 phút nữa nhắn cho Mẹ trên zalo là con về muộn" (written at that time, sent only after **ok**)  
- "hủy tất cả lời nhắc"  
Each runs **once**. JARVIS must be running and the PC awake: Settings > System > Power > set  **Sleep** to  **Never** when plugged in, and do not close the lid. Keep a phone alarm for anything important.  
**Places and distances [OPTIONAL]**  
Needs an AI key and the extension folder loaded (without it the map only opens).  
- "tìm quán lẩu ở khu Thủ Đức"  
- "chi nhánh Highlands nào gần Quận 9 và gần Thủ Đức"  
- "từ KFC Hiệp Bình đến Đại học Việt Đức bao xa"  
Say where you start from: "from here" can be far off on a PC. The free Gemini API has no Google Maps access, so JARVIS reads the map page in your browser. Check the map before you go.  
**Local AI with Ollama [OPTIONAL]**  
Recommended with 16 GB of RAM or more. Keep your Gemini key: Gemini stays the main AI, Ollama is the backup and summarises messages on your PC.  
1. Install from [https://ollama.com/download. Close the "Run Ollama" window.](https://ollama.com/download "https://ollama.com/download")  
2. Press the Windows key, type cmd, press Enter.  
3. Download one model:  
| | |  
|-|-|  
| **Your RAM** | **Command** |   
| 8 GB (may be slow) | ollama pull qwen3.5:4b |   
| 16 GB or more | ollama pull qwen3.5:9b |   
   
1. Wait for success. Then give the model more room, because JARVIS sends a long list of tools:  
setx OLLAMA_CONTEXT_LENGTH 16384  
   
1. Right-click the llama icon near the clock (maybe under ^) > **Quit Ollama**. Press the Windows key, type ollama, open it again. (Restarting the PC also works.)  
2. In .env set OLLAMA_MODEL= to the same name, for example OLLAMA_MODEL=qwen3.5:9b. Restart JARVIS.  
3. After using it once, check with:  
ollama ps  
   
The **CONTEXT** column should show 16384.  
Typing just ollama opens a menu you do not need: press **Esc** to leave it.  
Short message commands such as "tóm tắt tin nhắn", "xem tin nhắn mess", "check ig" or "summarise my messages" then stay on your PC. Other wording, and writing messages or mail, may go to the cloud AI. Local AI cannot look at the screen. The spoken answer may still use the online voice.  
**Zalo**  
"open Zalo" opens the installed app; "open Zalo in the browser" opens the website. Messages work with **Zalo Web** (chat.zalo.me),  **not the Zalo app**. No call button was found in Zalo Web, so call from the app or your phone.  
**Always open the same Chrome profile [OPTIONAL]**  
In the right Chrome window go to chrome://version, copy the last part of **Profile Path** (Default, Profile 1, ...), set CHROME_PROFILE= to it in .env, restart JARVIS.  
**Browser control [OPTIONAL]**  
Lets JARVIS summarise pages, read Google Maps, open the 3rd result and fill forms.  
**Chrome, Edge or Coc Coc:** open chrome://extensions (Edge: edge://extensions) > switch on  **Developer mode** >  **Load unpacked** > select the extension folder. Keep that folder where it is.  
**Firefox:** open about:debugging > This Firefox >  **Load Temporary Add-on** > select extension\manifest.json. You must repeat this each time Firefox restarts. If it cannot read pages: about:addons > the helper > Permissions > allow all websites.  
JARVIS trusts only the first helper that connects. After reinstalling it or changing browser, quit JARVIS and delete the extension_origin line in data\settings.json.  
Use one browser with the helper at a time. It can read the page you are viewing when you ask, and that text goes to the AI. Do not use it on banking pages.  
**Other extras [all OPTIONAL]**  
To edit a setting: right-click .env > Open with > Notepad, type right after =, save, restart JARVIS.  
**Gmail app password (**EMAIL_PASS **)**  
Only needed to read mail without the Gmail tab.  
1. Turn on **2-Step Verification** in your Google Account > Security.  
2. Open [https://myaccount.google.com/apppasswords, type the name JARVIS, click **Create**.](https://myaccount.google.com/apppasswords "https://myaccount.google.com/apppasswords")  
3. Copy the 16 characters into EMAIL_PASS= without spaces, and put your address in EMAIL_USER=.  
School or work accounts may not offer app passwords: leave EMAIL_PASS empty.  
**Calendar links (**ICS_URLS **)**  
- **Google Calendar** (on a computer): gear > Settings > click your calendar on the left >  **Integrate calendar** > copy  **Secret address in iCal format**.  
- **Outlook on the web:** Settings > Calendar > Shared calendars >  **Publish a calendar** > copy the  **ICS** link.  
Paste it as ICS_URLS=link1,link2, then ask "what is on my calendar today?". Anyone with a secret link can read that calendar, so do not share it.  
**Telegram remote control**  
1. In Telegram, open **@BotFather**, send /newbot, choose a name and a username ending in bot. Copy the token.  
2. Open your new bot and send it any message, for example hi.  
3. In a browser open https://api.telegram.org/bot<TOKEN>/getUpdates (replace <TOKEN>). Find "chat":{"id":123456789 and copy the number.  
4. Set TELEGRAM_BOT_TOKEN= and TELEGRAM_CHAT_ID=, then restart JARVIS.  
5. Send /status to your bot.  
The PC must be on with JARVIS running. Only your chat ID is obeyed. Anyone with access to your Telegram or the token is a risk.  
**Telegram commands**  
| | |  
|-|-|  
| **Send to your bot** | **Result** |   
| /screenshot, /webcam, /status | Picture of the screen or camera, or system status |   
| /lock, /sleep, /shutdown, /restart, /cancel_power | Power. Sleep, shutdown and restart wait for confirm |   
| /turbo, /silent | ASUS fan |   
| /blind/unblind, /deaf/undeaf, /mute/unmute | Screen and camera, microphone, voice off / on |   
| /gmail | Unread mail |   
| /kill | Quits JARVIS at once, without asking |   
   
Any other text is run as a normal command.  
**ASUS laptops**  
Install [G-Helper, run it **not** as administrator and keep it running. Then say "keyboard breathing red" or "set the fan to silent". If G-Helper is not found, set GHELPER_EXE= to the full path, for example C:\Tools\GHelper.exe.](https://github.com/seerge/g-helper/releases "https://github.com/seerge/g-helper/releases")  
**Study page (**STUDY_URL **)**  
Set a full address, for example STUDY_URL=https://classroom.google.com. "study mode" opens it.  
**Offline voice and Start with Windows**  
- **Offline voice:** Settings > Time & language > Speech > Add voices.  
- **Start with Windows:** say "start with Windows"; "do not start with Windows" turns it off.  
**Local API (**JARVIS_API_TOKEN **)**  
Advanced. Set a long random text as the token and restart. Programs on this PC can then send commands, for example from PowerShell:  
Invoke-RestMethod -Uri http://127.0.0.1:5050/command -Method Post -Headers @{Authorization="Bearer YOUR_TOKEN"} -Body '{"command":"open Notepad"}'  
   
**All settings in **.env  
Paste right after =, no spaces or quotes. Restart JARVIS after changes. Empty means off or default.  
| | |  
|-|-|  
| **Setting** | **What it is for** |   
| GEMINI_API_KEY | Main AI: voice and screen questions (recommended) |   
| OPENAI_API_KEY, ANTHROPIC_API_KEY, DEEPSEEK_API_KEY | Other paid AIs: [Step 4](#anchor-14 "#anchor-14") |   
| EMAIL_USER, EMAIL_PASS | Gmail address, and optional app password |   
| CHROME_PROFILE, GMAIL_PROFILE | Chrome profile for websites, and for Gmail if different |   
| TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID | Remote control from your phone |   
| ICS_URLS | Calendar .ics links, separated by commas |   
| STUDY_URL | Page opened by study mode |   
| GHELPER_EXE | Path to GHelper.exe (ASUS only, usually empty) |   
| JARVIS_API_TOKEN | Lets programs on this PC send commands on port 5050. Leave empty |   
| JARVIS_DATA_DIR | Full path of another data and log folder (default: data) |   
| GEMINI_MODEL, OPENAI_MODEL, ANTHROPIC_MODEL, DEEPSEEK_MODEL | Use another model |   
| OLLAMA_MODEL | Local model name: [Ollama](#anchor-6 "#anchor-6") |   
| EXTENSION_ORIGIN | Which browser helper to trust (leave empty; otherwise chrome-extension://<ID> of the extension folder) |   
   
**Commands for the command window (cmd)**  
| | |  
|-|-|  
| **Command** | **What it does** |   
| ollama pull qwen3.5:9b | Download the local model |   
| setx OLLAMA_CONTEXT_LENGTH 16384 | Give the model more room (then restart Ollama) |   
| ollama ps | Show the loaded model and its context |   
| ollama list | Show downloaded models |   
| .venv\Scripts\python main.py | Start JARVIS and show errors (run in the JARVIS folder) |   
| .venv\Scripts\python tests\test_logic.py | Run the logic tests (in the JARVIS folder) |   
   
To open cmd in the JARVIS folder: open the folder, click the address bar, type cmd, press Enter.  
**Small things that matter**  
- JARVIS asks before clicking, pressing Enter, deleting, renaming or closing apps. **Read the question before pressing Confirm.** It expires after 90 seconds.  
- Press **STOP** to cancel a plan. An action already running may still finish.  
- Click into the window you want controlled before giving the command.  
- Apps run "as administrator" cannot be controlled.  
- While the mic is on, nearby speech is sent to Google. Turn the mic off for private talks.  
- The AI can misunderstand. Do not let it handle payments or passwords.  
- After changing .env, quit and start JARVIS again.  
**Problems**  
| | |  
|-|-|  
| **What you see** | **What to do** |   
| Nothing happens on run | Press Ctrl+Alt+J. Still nothing: open the folder, type cmd in the address bar, run .venv\Scripts\python main.py and read the message. |   
| "Python 3.12 or 3.13 is required" | Redo Step 1. |   
| INSTALL FAILED | Check internet, delete .venv, run install.bat again. |   
| "Quota" or AI service error | Wait, or check your key and credit. |   
| Extension not connected | Start JARVIS, reload the extension, click a normal web page. |   
| Uninstall | Say "do not start with Windows", quit, delete the folder, remove the extension. |   
   
**Disclaimer**  
This software is provided free, "as is", without warranty of any kind. **You use it entirely at your own risk. The author accepts no responsibility or liability** for data loss, damage, charges from AI services, privacy issues or any other consequence of using it.  
