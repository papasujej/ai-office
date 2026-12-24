# AI Office

A cartoon studio that runs on your own computer, on Windows or on a Mac. Give it an idea, a script or nothing at all. It writes, casts, voices, animates and edits an original short. It can do that completely by itself, or stop twice so you can approve the concept and the finished cut. It never posts anything for you.

![AI Office with a film open](docs/screen.jpg)

**[Download the ZIP](https://github.com/papasujej/ai-office/archive/refs/heads/main.zip)**

## What you need

| | Windows | Mac |
|---|---|---|
| Computer | Windows 11, or Windows 10 version 1809 or newer, with an Intel or AMD processor | Apple silicon (M1 or newer) |
| Memory | 16 GB recommended | 16 GB recommended |
| Free disk space | About 3 GB during setup, about 1 GB afterwards | The same, plus 3.7 GB for the human-sounding narrators if you want them |
| Browser | Chrome, or the Edge that Windows already has | Google Chrome |
| Other programs | Python 3.12, Node.js, FFmpeg and Microsoft's C++ runtime. The setup offers to install what is missing | Python 3.12, Node.js and FFmpeg from [Homebrew](https://brew.sh). The setup shows the command |

Windows PCs with an ARM processor and Macs with an Intel processor are not supported. A PC without a graphics chip draws very slowly.

You need no account and no key. Making films works offline once everything is installed.

## Install on Windows

1. Download the ZIP. Right-click it, choose **Extract All** and pick a short place such as `C:\AI Office`. Do not use the Desktop or Documents if OneDrive syncs them, and do not start the files from inside the ZIP.
2. In the new folder, double-click **Set up AI Office.cmd**. A black window opens. It lists missing programs and asks once before it installs them with winget, the installer tool of Windows. Windows may ask for permission, and winget may show license terms for you to answer.
3. Wait until it says that AI Office is ready. It downloads about 1 GB, which can take a while.
4. Double-click **Open AI Office.cmd**. The studio opens in your browser. You can close the black window.

**Windows may show a warning** the first time, such as "Windows protected your PC" or "The publisher could not be verified". That happens because these files come from the internet and carry no paid signature. Go on only if you downloaded the ZIP from this page: choose **More info**, then **Run anyway**, or **Run**. The files are plain text, so you can open them in Notepad and read them first. If Smart App Control or your company blocks them without that choice, AI Office cannot be used on that PC. Do not switch off your protection for it.

Your antivirus program checks thousands of small new files, which makes the setup slower. That is normal.

## Install on a Mac

1. Download the ZIP and double-click it to unpack it. Move the folder to where you want to keep it.
2. Install [Google Chrome](https://www.google.com/chrome) and [Homebrew](https://brew.sh). Then open Terminal and run:

```bash
brew install python@3.12 node ffmpeg
```

3. Double-click **Set up AI Office.command**. It asks whether you want the human-sounding narrators.
4. Double-click **Open AI Office.command**. The studio opens in your browser.

macOS may refuse to open files from a ZIP by double-click. Then open Terminal, type `cd` and a space, drag the folder into the window, press Return and run:

```bash
"./Set up AI Office.command"
```

```bash
"./Open AI Office.command"
```

## Make a film

Press **Make a film**. Type a topic, paste a script, or leave the box empty for a surprise. A script you supply is kept word for word unless you ask for a rewrite.

**Automatic.** The studio does every step, checks the result with measurements and saves the finished video. You can order up to ten films in a row, and they are made one after the other. If a check finds something wrong, that film stops and says why, and the next one goes on. Nobody has watched an automatic film before it is saved, and its credits file says so. Watch it before you post it.

**With your approval.** The studio stops twice:

1. **Approve the concept.** Read the title, hook, story and ending, and change anything. Then the team records, storyboards and animates.
2. **Approve the final cut.** Play it. Click a scene to change its words, timing, performance, camera, light, props or sounds, or write what you want, for example: *In scene 3, have the robot pause half a second before it reaches for the switch.* Only the changed scenes are drawn again.

Finished films land in the `Finished videos` folder: film with and without captions, subtitles, cover, posting text and credits.

On a Mac with an M4 chip, a 50-second film takes about 2 minutes to animate and 1 minute to edit, plus writing and review. How long a Windows PC takes depends on its graphics chip. On a test machine without one, a 14-second film took about 14 minutes.

Both ways of working were tested from a fresh install on macOS and Windows.

## Who writes, and what it costs

Voices, drawing, sound and editing always run on your computer and cost nothing. Only the writer is a choice, under **Settings**.

| Writer | Cost | Good to know |
|---|---|---|
| **Built-in writer** | Free | Always ready, no account, works offline. Tells small, simple stories. Checks no facts. |
| **A chat assistant**, such as Claude on a free plan | Free within that plan | You carry the text over yourself: press **Write it with a chat assistant for free**, copy the request, paste it into the chat, and paste the script back. AI Office is not connected to the chat. |
| **A local model** through [Ollama](https://ollama.com) | Free | Runs on your computer and needs several GB. The automatic choice takes models of roughly 6.5 to 15 billion parameters. You can pick another one by hand. Ollama's cloud models are skipped, so nothing leaves your computer. Checks no facts. |
| **Claude** with your own API key | **Billed to your Anthropic account** | The strongest writer. It can check facts on the web and look at frames of the film. |

**A Claude chat plan, free or paid, does not include API use and cannot be connected.** For Claude inside AI Office you need your own key from [platform.claude.com](https://platform.claude.com). Set a monthly spend limit there first. Then double-click **Add Claude key** and paste the key. It is kept in the Windows Credential Manager or the Mac Keychain, never in a file. Fact checks use Claude's web search, which Anthropic bills at $10 per 1,000 searches on top of the text. One request makes at most 6 searches.

## Voices

- **Windows and Mac:** the Kokoro voices, for narrators and characters. They are clear, but you can hear that they are synthetic.
- **Mac with Apple silicon only:** four more natural narrators, made with Qwen3-TTS. The program they need does not exist for Windows.

## Privacy

- The page answers only on your own computer, at `http://127.0.0.1:8790`. There is no tracking.
- With the built-in writer or a local model, nothing about your films leaves your computer.
- With Claude, your ideas, scripts, notes, reference pictures and some frames of the film are sent to Anthropic under your key. You can turn the picture review off in Settings.
- The setup downloads parts from python.org's package index, npm, GitHub and Hugging Face. The voice models are checked against fixed fingerprints.

## Problems and fixes

Run **Set up AI Office** again first. It is safe, skips what is finished and repairs most things. In the studio, **Settings** lists missing parts, and a stopped film says why and offers Retry.

| What you see | What to do |
|---|---|
| "Files are missing next to this one" | You opened the file inside the ZIP. Extract the whole ZIP first. |
| The path is too long, or the folder is in OneDrive | Move the whole folder to a short place such as `C:\AI Office` and run the setup again. |
| The voices do not work, and your folder path has letters such as é or ü (Windows) | Move the folder to `C:\AI Office` and run the setup again. |
| winget was not found | Open the Microsoft Store, install or update **App Installer**, and run the setup again. |
| A program was installed but is still not found | Restart the computer and run the setup again. |
| Node.js is too old | On Windows, update it at [nodejs.org](https://nodejs.org). On a Mac, run `brew upgrade node`. It has to be 20.19 or newer, or 22.12 or newer. |
| A download stopped | Run the setup again. It continues where it left off. |
| Another program uses port 8790 | Close that program or restart the computer. |
| AI Office does not start | Run the setup again. The log is `studio/data/office-session-error.log`. |

## Updating from 1.0

1. Let any film finish, then restart the computer so the old version is closed.
2. Unpack the new version into a new folder.
3. Move these folders from the old one to the same places in the new one: `studio/data` (your films), `studio/models` (so they are not downloaded again) and `Finished videos`.
4. Run the setup in the new folder, then open AI Office. If you use the human-sounding narrators, say yes to them again.
5. When everything is there, delete the old folder. A saved Claude key stays saved.

If an older version is still running when you open the new one, it is closed for you, or you are asked first.

## Removing it

1. Restart the computer, so AI Office is closed.
2. Keep the films you want from `Finished videos`, then delete the folder.
3. If you saved a key, remove it: on Windows in **Credential Manager**, under Windows Credentials, `AI Office/anthropic`. On a Mac in **Keychain Access**, the entry "AI Office".
4. Python, Node.js and FFmpeg stay, because other apps may use them. On Windows remove them under Settings, Apps. On a Mac use `brew uninstall`.

## What has not been tested

This list is kept honest on purpose.

- Version 2.0 on a Windows PC with a real graphics chip. Automatic tests run on rented Windows and Mac machines without one.
- The Windows security warnings, the winget installation and typing a key on a new PC.
- Films written with a real Claude key or a real Ollama model. Both were only tested against stand-ins.
- Updating a real 1.0 folder in place. A copy of one finished 1.0 film was opened in 2.0 on a Mac and shown with all its cuts, but not changed or exported again.
- Macs other than one M4 with 16 GB of memory.

## Tests

Run these inside the `studio` folder while no film is being made. They use temporary folders, never call Claude and never touch your films. On Windows, type `.venv\Scripts\python.exe` instead of `.venv/bin/python`.

```bash
.venv/bin/python -B -m tests.rules
```

`hosts`, `rules`, `files`, `writers`, `stories` and `auto` are quick. `auto render`, `flow` and `interrupt` make real films and take minutes. On a computer without a graphics chip, set `AI_OFFICE_SOFTWARE=1` first. That is very slow. `.github/workflows/test.yml` runs all but `interrupt` on both systems.

## Your films

Voices are synthetic, so label your videos where a platform asks for it. You are responsible for what you make and post. Credits for the parts used are in [THIRD-PARTY.md](THIRD-PARTY.md).

## License

[MIT](LICENSE). The parts it downloads keep their own licenses.
