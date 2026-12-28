# AI Office

A cartoon studio for YouTube Shorts that runs on your own computer, on Windows or on a Mac. Pick a story and it voices, animates and edits an original short of about a minute. You approve the story, watch the finished cut, ask for changes and approve the final files. It never posts anything for you.

It is free. The voices come from Google, so you need your own free Google key. The setup shows you where to get it.

![AI Office with a film open](docs/screen.jpg)

## 1. Check your computer

| | Windows | Mac |
|---|---|---|
| Computer | Windows 11, or Windows 10 version 1809 or newer, with an Intel or AMD processor | Apple silicon (M1 or newer) |
| Memory | 16 GB recommended | 16 GB recommended |
| Free disk space | 5 GB | 5 GB |

Windows PCs with an ARM processor and Macs with an Intel processor do not work.

## 2. Download

**[Download AI Office (ZIP)](https://github.com/papasujej/ai-office/archive/refs/heads/main.zip)**

You need no GitHub account. Then follow the steps for your computer.

## 3. Install on Windows

1. Open your **Downloads** folder. Right-click **ai-office-main.zip** and choose **Extract All**.
2. Type `C:\AI Office` as the place and press **Extract**. Do not use the Desktop or Documents, because OneDrive often copies those.
3. Open the new folder, then **ai-office-main**. Double-click **Set up AI Office.cmd**.
4. If Windows says it protected your PC, choose **More info**, then **Run anyway**. This appears because the files have no paid signature.
5. If it lists missing programs, press **Y**. If it asks you to restart the PC, do that and double-click the same file again.
6. Wait until it asks for the Google key, then go to [step 5](#5-get-your-free-google-key).

## 4. Install on a Mac

1. Install [Google Chrome](https://www.google.com/chrome) if you do not have it.
2. Install Homebrew: open **Terminal**, paste the command from [brew.sh](https://brew.sh) and press Return. It asks for your Mac password.
3. Paste this line in Terminal and press Return:

```bash
brew install python@3.12 node ffmpeg
```

4. Double-click the ZIP you downloaded. Move the new folder **ai-office-main** to your home folder. Do not leave it in Downloads.
5. In Terminal, type `bash` and a space. Drag the file **Set up AI Office.command** into the Terminal window and press Return.
6. Wait until it asks for the Google key, then go to step 5.

## 5. Get your free Google key

1. Open [aistudio.google.com/apikey](https://aistudio.google.com/apikey) and sign in with a Google account.
2. Accept Google's terms if it asks. Google may already have made a key for you. If not, press **Create API key**.
3. Copy the key, paste it into the setup window and press Enter. **Nothing appears while you paste. That is normal.**

The key is like a password. Never send it to anyone and never show it in a video. It is stored in the password store of your own computer.

To add or replace the key later, double-click **Add Google key** in the AI Office folder.

## 6. Open it

- **Windows:** double-click **Open AI Office.cmd**.
- **Mac:** double-click **Open AI Office.command**. If macOS blocks it, open **System Settings → Privacy & Security**, scroll down and press **Open Anyway**. You do this once.

The studio opens in your browser at http://127.0.0.1:8791. That address works only on your computer.

## Make your first film

1. Press **Generate Video**. Type an idea, or leave it empty. The studio picks the story from its library that fits best.
2. Read the story and approve it.
3. Wait. The film is recorded, drawn and edited. Drawing takes roughly ten minutes on an M4 Mac, and much longer on a computer without a graphics chip.
4. Watch the cut. Ask for changes in plain words if you want some, then approve it.
5. Your video, cover, subtitles and posting text are in the folder **Finished videos**. Upload them to YouTube yourself.

**About one film a day.** One film needs 6 to 9 recordings, sometimes a few more. When this was written, a free Google key allowed about 10 a day, and Google can change that. If you reach the limit, nothing is lost: press **Retry** the next day. Google starts counting again at midnight Pacific time.

**Before you post:** the library has 24 stories, and everyone who downloads AI Office has the same ones. Names and details change, but check that your film differs from what is already on YouTube. For new stories, install [Ollama](https://ollama.com) with a model and choose it in Settings.

## If something goes wrong

| What you see | What to do |
|---|---|
| Any error during the setup | Run **Set up AI Office** again. It keeps what is finished and continues |
| "Files are missing next to this one" | You opened the file inside the ZIP. Extract the ZIP first |
| Windows: "winget was not found" | Install **App Installer** from the Microsoft Store, then run the setup again |
| Windows: the folder is in OneDrive or the path is too long | Move the whole folder to `C:\AI Office` and run the setup again |
| Mac: the file "cannot be opened" | In Terminal, type `bash` and a space, drag the file into the window and press Return |
| "No key yet" or "did not accept the key" | Double-click **Add Google key** and paste the key again |
| "has reached its daily limit" | Wait until the next day, then press **Retry** |
| The page does not load | Double-click **Open AI Office** again |

Still stuck? [Open an issue](https://github.com/papasujej/ai-office/issues) and paste the last lines of the setup window. Never paste your key.

## Update

Download the ZIP again and unpack it into a new folder. Move the folders `Finished videos` and `studio/app/data` from the old one into the same places in the new one, then run the setup. Your key stays saved. Films from version 2 stay in the old folder, because version 3 cannot open them.

## Good to know

- Your films stay on your computer. The words of new lines are sent to Google to be spoken, and on a free key Google may use them to improve its products.
- To remove AI Office, close it and delete its folder. Move your finished videos out first.
- Some sounds need a credit when you publish. The app writes it into the posting text, so keep it there.
- Watch every film before you post it. The app checks picture and sound, but it cannot tell whether a joke works.
- Optional: with your own paid key from Anthropic, Claude can direct the shots. Add it with the same **Add Google key** file. Anthropic bills you for each direction.

## Licenses

The parts written for AI Office are under the MIT license in `LICENSE`. Parts made by others are listed in `THIRD-PARTY.md`.
