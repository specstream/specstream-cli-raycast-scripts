#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Read Page as Markdown
# @raycast.mode fullOutput
# @raycast.packageName SpecStream

# Optional parameters:
# @raycast.icon 📄
# @raycast.argument1 { "type": "text", "placeholder": "URL (empty: the URL on the clipboard)", "optional": true }

# Documentation:
# @raycast.description The main text of a web page, PDF or Office file as clean Markdown.
# @raycast.author SpecStream
# @raycast.authorURL https://specstream.ai

here="$(cd "$(dirname "$0")" && pwd)"
url="$1"
if [ -z "$url" ]; then
  url="$(pbpaste | head -n 1 | tr -d '[:space:]')"
fi
case "$url" in
  http://*|https://*) ;;
  *) echo "Give a URL, or copy one first."; exit 1 ;;
esac
exec /usr/bin/env python3 "$here/../bin/specstream" extract "$url"
