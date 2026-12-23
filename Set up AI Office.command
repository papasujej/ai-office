#!/bin/bash
# Sets up AI Office inside this folder. Safe to run again: finished steps are skipped and nothing outside this folder is changed.
set -eu
cd "$(dirname "$0")/studio"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
stop(){ printf '\n%s\n' "$1"; exit 1; }
ask(){ local a; read -r -p "$1 [y/N] " a || a=n; [[ "$a" == [yY]* ]]; }

[ "$(uname -s)" = Darwin ] && [ "$(uname -m)" = arm64 ] || stop 'AI Office needs a Mac with Apple silicon (M1 or newer).'
missing=()
command -v node >/dev/null || missing+=(node)
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || missing+=(ffmpeg)
command -v python3.12 >/dev/null || missing+=(python@3.12)
if [ ${#missing[@]} -gt 0 ]; then
  command -v brew >/dev/null || stop 'Install Homebrew from https://brew.sh first, then run this again.'
  stop "These free tools are missing. Install them with this command, then run this again:

  brew install ${missing[*]}"
fi
[ -x '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' ] || stop 'Install Google Chrome in Applications (https://www.google.com/chrome), then run this again. It draws the frames.'

# Downloads one listed file, checks its fingerprint and only then puts it in place.
fetch(){
  local sum size file url
  while read -r sum size file url; do
    case "$sum" in ''|'#'*) continue;; esac
    if [ -f "models/$file" ] && [ "$(stat -f %z "models/$file")" = "$size" ] && [ "$(shasum -a 256 "models/$file" | cut -d' ' -f1)" = "$sum" ]; then echo "  have $file"; continue; fi
    mkdir -p "$(dirname "models/$file")"; echo "  getting $file ($((size/1000000)) MB)"
    curl -fL --retry 3 -C - --progress-bar -o "models/$file.part" "$url" || stop "The download of $file stopped. Check your connection and run this again. It continues where it left off."
    if [ "$(shasum -a 256 "models/$file.part" | cut -d' ' -f1)" != "$sum" ]; then rm -f "models/$file.part"; stop "$file did not match its fingerprint and was thrown away. Run this again."; fi
    mv "models/$file.part" "models/$file"
  done < "$1"
}

echo '1 of 4  Python parts'
[ -x .venv/bin/python ] || python3.12 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt
echo '2 of 4  Animation engine'
[ -d engine/node_modules/three ] && [ -d engine/node_modules/playwright-core ] && [ -d engine/node_modules/vite ] || (cd engine && npm ci --ignore-scripts --no-audit --no-fund --loglevel=error)
(cd engine && node node_modules/vite/bin/vite.js build)
echo '3 of 4  Voices and word timing (about 500 MB)'
fetch models.txt
echo '4 of 4  Human-sounding narrators'
if [ -x .venv-narrator/bin/python ] && [ -f models/qwen-tts/base/model.safetensors ]; then fetch models-narrator.txt
elif ask '  They sound much more natural but need about 3.7 GB of disk space and 16 GB of memory. Add them?'; then
  [ -x .venv-narrator/bin/python ] || python3.12 -m venv .venv-narrator
  .venv-narrator/bin/python -m pip install --disable-pip-version-check -q -r requirements-narrator.txt
  fetch models-narrator.txt
else echo '  Skipped. Pick one of the other voices under Cast in each film, or run this again later.'; fi

mkdir -p data
printf '\nAI Office is ready. Double-click "Open AI Office" to start.\n'
command -v claude >/dev/null || echo 'To let Claude write and storyboard, install Claude Code from https://claude.com/claude-code'
/usr/bin/security find-generic-password -s 'AI Office' -a anthropic >/dev/null 2>&1 || echo 'Then double-click "Add Claude key". Without a key you can still write films by hand.'
