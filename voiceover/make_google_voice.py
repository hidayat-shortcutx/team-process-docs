#!/usr/bin/env python3
"""Makes one MP3 per scene with Google Cloud Text-to-Speech (female voice).
Usage:  GOOGLE_TTS_KEY="your-api-key" python3 make_google_voice.py [voice-name]
Default voice: en-US-Neural2-F. Other good female options: en-US-Studio-O, en-US-Neural2-C, en-GB-Neural2-A.
"""
import os, sys, json, glob, base64, urllib.request
key = os.environ.get("GOOGLE_TTS_KEY")
if not key: sys.exit("Set GOOGLE_TTS_KEY first.")
voice = sys.argv[1] if len(sys.argv) > 1 else "en-US-Neural2-F"
lang = "-".join(voice.split("-")[:2])
os.chdir(os.path.dirname(os.path.abspath(__file__)))
for f in sorted(glob.glob("s*_scene*.txt")):
    text = open(f).read().strip()
    body = json.dumps({"input": {"text": text},
        "voice": {"languageCode": lang, "name": voice},
        "audioConfig": {"audioEncoding": "MP3", "speakingRate": 1.0}}).encode()
    req = urllib.request.Request("https://texttospeech.googleapis.com/v1/text:synthesize?key=" + key,
        data=body, headers={"Content-Type": "application/json"})
    try:
        out = json.load(urllib.request.urlopen(req))
    except Exception as e:
        sys.exit(f"{f}: {e}")
    open(f[:-4] + ".mp3", "wb").write(base64.b64decode(out["audioContent"]))
    print("done", f)
