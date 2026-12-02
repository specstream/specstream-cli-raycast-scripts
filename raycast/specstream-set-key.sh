#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Set SpecStream API Key
# @raycast.mode compact
# @raycast.packageName SpecStream

# Optional parameters:
# @raycast.icon 🔑
# @raycast.argument1 { "type": "password", "placeholder": "API key from Agents & API" }

# Documentation:
# @raycast.description Saves your SpecStream API key to ~/.config/specstream/api_key, readable by you only.
# @raycast.author SpecStream
# @raycast.authorURL https://specstream.ai

dir="$HOME/.config/specstream"
mkdir -p "$dir"
umask 077
printf '%s\n' "$1" > "$dir/api_key"
chmod 600 "$dir/api_key"
echo "Key saved"
