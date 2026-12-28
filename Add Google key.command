#!/bin/bash
# Saves your own Google key for the voices in the macOS Keychain. What you paste stays hidden.
cd "$(dirname "$0")" || exit 1
unset PYTHONPATH PYTHONHOME
export PYTHONUTF8=1
[ -x studio/app/.venv/bin/python ] || { echo 'AI Office is not set up yet. Double-click "Set up AI Office.command" first.'; exit 1; }
exec studio/app/.venv/bin/python -B studio/app/install.py --key
