#!/bin/bash
# Run on your Mac. Makes one audio file per scene using a built-in voice.
# Best quality: System Settings > Accessibility > Spoken Content > System Voice > Manage Voices,
# download a Premium or Enhanced voice (e.g. Ava, Zoe, Evan), then set VOICE below.
VOICE="${1:-Ava (Premium)}"
cd "$(dirname "$0")"
for f in s*_scene*.txt; do
  say -v "$VOICE" -r 175 -o "${f%.txt}.aiff" -f "$f" && echo "done $f"
done
