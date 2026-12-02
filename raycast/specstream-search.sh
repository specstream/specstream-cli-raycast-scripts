#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Search the Web
# @raycast.mode fullOutput
# @raycast.packageName SpecStream

# Optional parameters:
# @raycast.icon 🔎
# @raycast.argument1 { "type": "text", "placeholder": "Question or keywords" }

# Documentation:
# @raycast.description Live web search with SpecStream: a direct answer when the pages give one, then ranked results with URLs.
# @raycast.author SpecStream
# @raycast.authorURL https://specstream.ai

here="$(cd "$(dirname "$0")" && pwd)"
exec /usr/bin/env python3 "$here/../bin/specstream" search "$1"
