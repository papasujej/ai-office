#!/bin/bash
# Saves your own Anthropic API key in the macOS Keychain. macOS asks for it and hides what you type.
echo 'Create a key at https://platform.claude.com and set a monthly spend limit there first.'
echo 'Requests AI Office makes with this key are billed to your Anthropic account. A Claude chat plan does not include them.'
echo 'Paste the key when asked, then paste it again to confirm. Nothing appears while you type.'
if /usr/bin/security add-generic-password -U -s 'AI Office' -a anthropic -w; then echo 'Saved. In AI Office, open Settings and press Check again.'; else echo 'Nothing was saved.'; exit 1; fi
echo 'To remove it later, delete "AI Office" in the Keychain Access app.'
