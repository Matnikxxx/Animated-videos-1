#!/usr/bin/env python3
"""Narration for every video. Voice = ElevenLabs "Mike" when ELEVEN_API works, else Kokoro fallback.

usage: tts.py "text" out.wav
Writes out.wav plus out.words.json (per-word start/end seconds) for centre-screen captions.
"""
import json, os, subprocess, sys, base64, urllib.request

MODELS = os.environ.get("KOKORO_DIR", "/tmp/claude-0/s/184413811886/scratchpad/models")
MIKE_VOICE_ID = os.environ.get("MIKE_VOICE_ID", "cBTYF7NiJbR8Bvmdeuse")  # "Mike - Animation, Explainers & Gaming"
ELEVEN_SPEED = 1.0  # 0.7-1.2
KEY_FILE = os.environ.get("ELEVEN_KEY_FILE", "/tmp/claude-0/s/184413811886/scratchpad/.eleven_key")  # never commit the key


def eleven_key():
    return os.environ.get("ELEVEN_API_KEY") or (open(KEY_FILE).read().strip() if os.path.exists(KEY_FILE) else "")


def eleven(text, out, prev="", nxt=""):
    # prev/next text keep intonation continuous across separately generated lines
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{MIKE_VOICE_ID}/with-timestamps",
        data=json.dumps({"text": text, "model_id": "eleven_multilingual_v2", "previous_text": prev, "next_text": nxt,
                         "voice_settings": {"speed": ELEVEN_SPEED, "stability": 0.45, "similarity_boost": 0.8, "style": 0.3}}).encode(),
        headers={"xi-api-key": eleven_key() or "dummy", "Content-Type": "application/json"})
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


# fenrir median F0 ~138 Hz, Mike ~154 Hz: lift ~1.9 semitones, brighten, normalise.
MIKE_MATCH = ("rubberband=pitch=1.115:formant=preserved,highshelf=f=4000:g=3,"
              "acompressor=threshold=-18dB:ratio=3,loudnorm=I=-16:TP=-1.5")


def kokoro(text, out):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    a, sr = k.create(text, voice="am_fenrir", speed=1.08)
    sf.write(out + ".raw.wav", a, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".raw.wav", "-af", MIKE_MATCH,
                    "-ar", "44100", "-ac", "1", out], check=True)
    return None  # word timing comes from align()


if __name__ == "__main__":
    text, out = sys.argv[1], sys.argv[2]
    words = None
    if eleven_key():
        try: words = eleven(text, out)
        except Exception as e: print("ElevenLabs failed, using Kokoro fallback:", e, file=sys.stderr)
    if words is None:
        kokoro(text, out)
    if words: json.dump(words, open(out + ".words.json", "w"), indent=1)
    print(out)
