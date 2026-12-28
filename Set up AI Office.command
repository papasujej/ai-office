#!/bin/bash
# Sets up AI Office inside this folder. Safe to run again: finished steps are skipped and nothing outside this folder is changed.
# The work itself is in studio/app/install.py, which Windows uses too.
set -eu
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:/usr/bin:/bin:/usr/sbin:/sbin" PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
unset PYTHONPATH PYTHONHOME
stop(){ printf '\n%s\n' "$1"; exit 1; }

[ -f studio/app/install.py ] || stop 'Files are missing. Unpack the whole ZIP first, then double-click this file in the new folder.'
[ "$(uname -s)" = Darwin ] && [ "$(uname -m)" = arm64 ] || stop 'AI Office needs a Mac with Apple silicon (M1 or newer).'
if ! command -v python3.12 >/dev/null; then
  missing=(python@3.12)
  command -v node >/dev/null || missing+=(node)
  command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || missing+=(ffmpeg)
  command -v brew >/dev/null || stop 'Install Homebrew from https://brew.sh first, then run this again.'
  printf 'These free tools are missing: %s\n' "${missing[*]}"
  case " $* " in *' --yes '*) answer=n;; *) printf 'Install them now with Homebrew? [y/N] '; read -r answer || answer=n;; esac
  case "$answer" in y*|Y*) brew install "${missing[@]}" || true; hash -r;; esac
  command -v python3.12 >/dev/null || stop "Install them with this command in Terminal, then run this again:

  brew install ${missing[*]}"
fi
exec python3.12 -B studio/app/install.py "$@"
