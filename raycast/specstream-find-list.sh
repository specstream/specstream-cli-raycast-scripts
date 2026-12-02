#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Find a Data List
# @raycast.mode fullOutput
# @raycast.packageName SpecStream

# Optional parameters:
# @raycast.icon 🗂️
# @raycast.argument1 { "type": "text", "placeholder": "e.g. bank failures texas" }

# Documentation:
# @raycast.description Finds SpecStream's public data lists by words, with row counts and prices. No key needed.
# @raycast.author SpecStream
# @raycast.authorURL https://specstream.ai

here="$(cd "$(dirname "$0")" && pwd)"
exec /usr/bin/env python3 "$here/../bin/specstream" lists "$1"
