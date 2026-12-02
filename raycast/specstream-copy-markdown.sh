#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Copy Clipboard URL as Markdown
# @raycast.mode compact
# @raycast.packageName SpecStream

# Optional parameters:
# @raycast.icon 📋

# Documentation:
# @raycast.description Reads the URL on the clipboard and puts the page's text back on the clipboard as Markdown, ready to paste into a chat or a note.
# @raycast.author SpecStream
# @raycast.authorURL https://specstream.ai

here="$(cd "$(dirname "$0")" && pwd)"
url="$(pbpaste | head -n 1 | tr -d '[:space:]')"
case "$url" in
  http://*|https://*) ;;
  *) echo "Copy a URL first"; exit 1 ;;
esac
markdown="$(/usr/bin/env python3 "$here/../bin/specstream" extract "$url" 2>&1)" || { echo "$markdown" | tail -n 1; exit 1; }
printf '%s\n' "$markdown" | pbcopy
echo "Copied $(printf '%s' "$markdown" | wc -c | tr -d ' ') characters of Markdown"
