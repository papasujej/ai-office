# AI Office

A cartoon studio that runs on your own computer, on Windows or on a Mac. It writes, voices, animates and edits an original short of about a minute. You approve the story, watch the finished cut, ask for changes and approve the final files. Nothing is uploaded anywhere.

No account, no key and no subscription. After the setup it works offline.

![AI Office with a film open](docs/screen.jpg)

**[Download the ZIP](https://github.com/papasujej/ai-office/archive/refs/heads/main.zip)**

## What you need

| | Windows | Mac |
|---|---|---|
| Computer | Windows 11, or Windows 10 version 1809 or newer, with an Intel or AMD processor | Apple silicon (M1 or newer) |
| Memory | 16 GB recommended | 16 GB recommended |
| Free disk space | About 3 GB during setup | The same, plus about 4.5 GB for the natural storytellers if you want them |
| Browser | Chrome, or the Edge that Windows already has | Google Chrome |
| Other programs | Python 3.12, Node.js, FFmpeg and Microsoft's C++ runtime. The setup offers to install what is missing | Python 3.12, Node.js and FFmpeg from [Homebrew](https://brew.sh) |
| Narrators | The smaller built-in voices | Pip and four other natural storytellers, or the smaller voices |

Windows PCs with an ARM processor and Macs with an Intel processor are not supported.

## Install on Windows

1. Download the ZIP. Right-click it, choose **Extract All** and pick a short place such as `C:\AI Office`. Do not use a folder that OneDrive syncs.
2. Double-click **Set up AI Office.cmd**. It lists missing free programs and asks before it installs them.
3. When it says AI Office is ready, double-click **Open AI Office.cmd**.

Windows may warn that the publisher is unknown, because these files come from the internet and carry no paid signature. Go on only if you downloaded them from this page: choose **More info**, then **Run anyway**. They are plain text, so you can read them in Notepad first.

## Install on a Mac

1. Download the ZIP, double-click it and move the folder to where you want to keep it.
2. Install [Google Chrome](https://www.google.com/chrome) and [Homebrew](https://brew.sh), then run this in Terminal:

```bash
brew install python@3.12 node ffmpeg
```

3. Double-click **Set up AI Office.command**. It asks whether you want the natural storytellers.
4. Double-click **Open AI Office.command**.

If macOS refuses to open these files, open Terminal, type `cd` and a space, drag the folder into the window, press Return and run:

```bash
"./Set up AI Office.command"
```

```bash
"./Open AI Office.command"
```

## Make a film

Start a new film, pick a story and approve it. Drawing takes roughly ten minutes on an M4 Mac and much longer on a computer without a graphics chip. Play the cut, ask for changes in plain words if you want them, and approve it. The video, cover, subtitles and posting text are saved in **Finished videos**.

The library holds 24 stories whose names and details vary. If [Ollama](https://ollama.com) is installed, a local model can write new ones (choose it in Settings).

## Coming from version 2

Version 3 draws in a new style and has its own project format. Unpack it into a new folder. Films made in version 2 stay in the old one.

## Good to know

- Everything stays in this folder. To remove AI Office, close it and delete the folder.
- The app answers only on this computer, at http://127.0.0.1:8791.
- Some sounds need a credit when you publish. The app writes the credits into the posting text.
- Watch every film before you post it. The app measures pictures and sound, it cannot tell whether a joke works.

## Licenses

The parts written for AI Office are under the MIT license in `LICENSE`. Parts made by others are listed in `THIRD-PARTY.md`.
