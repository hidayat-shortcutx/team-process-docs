#!/bin/bash
# Run on your Mac. Makes one audio file per scene with a built-in voice. Skips files already done.
VOICE="${1:-Zoe (Premium)}"
cd "$(dirname "$0")"
for f in *_scene*.txt; do
  [ -f "${f%.txt}.aiff" ] && continue
  say -v "$VOICE" -r 175 -o "${f%.txt}.aiff" -f "$f" && echo "done $f"
done
