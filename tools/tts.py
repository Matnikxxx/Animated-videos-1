#!/usr/bin/env python3
"""Narration for every video. Voice = ElevenLabs "Mike" when ELEVEN_API works, else Kokoro fallback.

usage: tts.py "text" out.wav
Writes out.wav plus out.words.json (per-word start/end seconds) for centre-screen captions.
"""
import json, os, subprocess, sys, base64, urllib.request

MODELS = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/184413811886/scratchpad/models")
MIKE_VOICE_ID = os.environ.get("MIKE_VOICE_ID", "")  # ElevenLabs voice id of "Mike"


def eleven(text, out):
    # Key is injected by the environment proxy as xi-api-key; a dummy value satisfies the header.
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{MIKE_VOICE_ID}/with-timestamps",
        data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2"}).encode(),
        headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=120))
    open(out + ".mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".mp3", "-ar", "44100", "-ac", "1", out], check=True)
    a = r["alignment"]
    words, cur, start = [], "", None
    for ch, s, e in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
        if ch.isspace():
            if cur: words.append({"w": cur, "s": start, "e": end})
            cur, start = "", None
        else:
            cur += ch; start = s if start is None else start; end = e
    if cur: words.append({"w": cur, "s": start, "e": end})
    return words


def kokoro(text, out):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    a, sr = k.create(text, voice="am_fenrir", speed=1.08)
    sf.write(out + ".raw.wav", a, sr)
    # fenrir median F0 ~138 Hz, Mike ~154 Hz: lift ~1.9 semitones, brighten, normalise.
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".raw.wav", "-af",
                    "rubberband=pitch=1.115:formant=preserved,highshelf=f=4000:g=3,"
                    "acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", "-ac", "1", out], check=True)
    return None  # word timing comes from align()


if __name__ == "__main__":
    text, out = sys.argv[1], sys.argv[2]
    words = None
    if MIKE_VOICE_ID:
        try: words = eleven(text, out)
        except Exception as e: print("ElevenLabs failed, using Kokoro fallback:", e, file=sys.stderr)
    if words is None:
        kokoro(text, out)
    if words: json.dump(words, open(out + ".words.json", "w"), indent=1)
    print(out)
