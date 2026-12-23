# AI Office

A cartoon studio that runs on your Mac. Give it an idea and it plans, casts, voices, animates and edits an original short. You approve the concept, and later the finished cut. It never posts anything for you.

![AI Office with a film open](docs/screen.jpg)

## What you need

- A Mac with Apple silicon (M1 or newer). It was built and tested on one Mac, an M4 with 16 GB of memory.
- About 1.5 GB of free space, or about 6 GB with the human-sounding narrators.
- [Google Chrome](https://www.google.com/chrome), and Node.js, FFmpeg and Python 3.12 from [Homebrew](https://brew.sh).
- For writing with Claude: [Claude Code](https://claude.com/claude-code) and your own [Anthropic API key](https://platform.claude.com). **Requests are billed to your Anthropic account**, so set a spend limit first. Without a key you can write the story and scenes by hand.

## Install

1. Download it, then open Terminal in the folder. With Git:

```bash
git clone https://github.com/papasujej/ai-office.git && cd ai-office
```

2. Run the setup. It lists anything that is missing and never installs system software by itself.

```bash
"./Set up AI Office.command"
```

3. Optional: add your API key. macOS keeps it in your Keychain.

```bash
"./Add Claude key.command"
```

4. Open the studio. After the first time you can double-click the file in Finder.

```bash
"./Open AI Office.command"
```

If you downloaded a ZIP, macOS may refuse to open the files by double-click. Running them from Terminal as shown works.

## Make a film

1. **Generate video.** Type a topic, paste a script, or leave the box empty for ideas. A script you supply is kept word for word unless you ask for a rewrite.
2. **Approve & produce.** Read the title, hook, story and ending. Change anything. After you approve, the team records, storyboards and shows a short motion preview, then makes the whole film.
3. **Review cut.** Play it. Click a scene to change its words, timing, performance, camera, light, props or sounds.
4. **Revise.** Or write what you want, for example: *In scene 3, have the robot pause half a second before it reaches for the switch.* Only the changed scenes are drawn again.
5. **Approve & export.** Watch the whole cut, then approve it. The package lands in `Finished videos`: captioned and clean film, subtitles, cover, posting text and credits.

On the M4, a 50-second film takes about 2 minutes to animate and 1 minute to edit, plus writing and review. The first draft makes about seven Claude requests, and each round of notes one or two more.

## Privacy

- The page answers only on this Mac, at `http://127.0.0.1:8790`.
- Voices, word timing, sound, animation and editing run locally. There is no tracking.
- With Claude on, your ideas, scripts, notes, reference pictures and some frames of the film are sent to Anthropic under your key. Fact checks also use Claude's web search. You can turn Claude or the picture review off in Settings.

## If something stops

The film page says what happened and offers Retry. **Settings** lists any missing part. Running the setup again repairs most of them. The service log is `studio/data/office-session-error.log`.

To remove AI Office, run this, then delete the folder and the "AI Office" entry in Keychain Access:

```bash
launchctl remove local.aioffice.app
```

## Tests

Run these from `studio/` while no film is being made. They use temporary folders and never call Claude.

```bash
.venv/bin/python -B -m tests.rules
```

```bash
.venv/bin/python -B -m tests.files
```

```bash
.venv/bin/python -B -m tests.flow
```

```bash
.venv/bin/python -B -m tests.interrupt
```

## Your films

Voices are synthetic, so label your videos where a platform asks for it. You are responsible for what you make and post. Credits for the parts used are in [THIRD-PARTY.md](THIRD-PARTY.md).

## License

[MIT](LICENSE). The parts it downloads keep their own licenses.
