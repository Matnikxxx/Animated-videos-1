#!/usr/bin/env python3
"""Script JSON -> narration WAV + per-word timings for captions and scene cues.

usage: narrate.py script.json outdir
script.json: {"lines": ["sentence", ...], "gap": 0.28}
Writes outdir/voice.wav (44.1 kHz mono) and outdir/words.json:
  [{"w": word, "s": start, "e": end, "line": i}, ...] and line starts/ends.
ElevenLabs (Mike) returns exact timestamps. Kokoro fallback has none: words are placed between the detected pauses by phoneme count.
Good to ~0.1 s, enough for captions.
"""
import json, subprocess, sys, os
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
import tts
from tts import MODELS, MIKE_MATCH, eleven, eleven_key
from kokoro_onnx import Kokoro
from kokoro_onnx.tokenizer import Tokenizer
TOK = Tokenizer()

VOICE, SPEED = "am_fenrir", 1.08


def speech_len(a, sr, thr=0.02):
    idx = np.nonzero(np.abs(a) > thr)[0]
    return (idx[-1] + 1) / sr if len(idx) else 0.0


def speech_start(a, sr, thr=0.02):
    idx = np.nonzero(np.abs(a) > thr)[0]
    return idx[0] / sr if len(idx) else 0.0


def word_times(a, sr, toks):
    """Split speech at its real pauses (matched to punctuation), then share each span by phoneme count."""
    env = np.sqrt(np.convolve(a.astype(float) ** 2, np.ones(240) / 240, "same"))
    quiet = env < 0.012
    sil, i, n = [], 0, len(a)
    while i < n:  # silent runs >= 70 ms
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) / sr >= 0.07 and i > 0 and j < n: sil.append((i / sr, j / sr))
            i = j
        else: i += 1
    weight = [len(TOK.phonemize(w.strip(",.:;?!"), "en-us")) + 1 for w in toks]
    breaks = [k for k, w in enumerate(toks[:-1]) if w[-1] in ",.:;?!"]
    # expected break time if speech were spread evenly by phonemes over the non-silent time
    speech = len(a) / sr - sum(e - s for s, e in sil)
    cum = np.cumsum(weight) / sum(weight) * speech
    def to_real(x):  # map speech-only time to real time by inserting silences before it
        for s, e in sorted(sil):
            if s < x: x += e - s
        return x
    est = {k: to_real(cum[k]) for k in breaks}
    pick = {}  # break -> silence, longest silences first, nearest break, order kept
    for s, e in sorted(sil, key=lambda x: x[0] - x[1]):
        free = [k for k in breaks if k not in pick and abs(est[k] - (s + e) / 2) < 0.45
                and all((k < k2) == (s < pick[k2][0]) for k2 in pick)]
        if free: pick[min(free, key=lambda k: abs(est[k] - (s + e) / 2))] = (s, e)
    spans, start, k0 = [], 0.0, 0
    for k in sorted(pick):
        ps, pe = pick[k]
        spans.append((k0, k + 1, start, ps)); k0, start = k + 1, pe
    spans.append((k0, len(toks), start, len(a) / sr))
    out = []
    for k0, k1, s0, s1 in spans:
        tot, c = sum(weight[k0:k1]), s0
        for k in range(k0, k1):
            d = (s1 - s0) * weight[k] / tot
            out.append((c, c + d)); c += d
    return out


def main(script, outdir):
    cfg = json.load(open(script))
    gap = cfg.get("gap", 0.28)
    if cfg.get("voice_id"): tts.MIKE_VOICE_ID = cfg["voice_id"]  # per-video ElevenLabs voice
    tts.ELEVEN_SPEED = cfg.get("speed", 1.0)
    use_eleven = cfg.get("engine") != "kokoro" and bool(eleven_key())  # ElevenLabs Mike with exact timestamps, else Kokoro estimate
    k = None if use_eleven else Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    chunks, words, lines, t = [], [], [], 0.0
    L = cfg["lines"]
    for li, line in enumerate(L):
        if use_eleven:
            tmp = os.path.join(outdir, f"line{li:02d}.wav")
            ws_ = eleven(line, tmp, L[li - 1] if li else "", L[li + 1] if li + 1 < len(L) else "")
            a, sr = sf.read(tmp, dtype="float32")
            s0, e0 = max(0.0, ws_[0]["s"] - 0.03), min(len(a) / sr, ws_[-1]["e"] + 0.08)
            a = a[int(s0 * sr): int(e0 * sr)]
            assert [w["w"] for w in ws_] == line.split(), f"word mismatch in line {li}"
            times = [(w["s"] - s0, w["e"] - s0) for w in ws_]
        else:
            a, sr = k.create(line, voice=cfg.get("kokoro_voice", VOICE), speed=cfg.get("kokoro_speed", SPEED))
            s0 = speech_start(a, sr)
            a = a[int(s0 * sr): int(speech_len(a, sr) * sr) + int(0.05 * sr)]
            times = word_times(a, sr, line.split())
        for w, (ws, we) in zip(line.split(), times):
            words.append({"w": w, "s": round(t + ws, 3), "e": round(t + we, 3), "line": li})
        lines.append({"s": round(t, 3), "e": round(t + len(a) / sr, 3), "text": line})
        chunks += [a, np.zeros(int(gap * sr), dtype=a.dtype)]
        t += len(a) / sr + gap
    raw = os.path.join(outdir, "voice_raw.wav")
    sf.write(raw, np.concatenate(chunks), sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5" if use_eleven else MIKE_MATCH, "-ar", "44100", "-ac", "1",
                    os.path.join(outdir, "voice.wav")], check=True)
    assert all(w["e"] > w["s"] for w in words), "non-increasing word timing"
    json.dump({"words": words, "lines": lines, "duration": round(t, 3)}, open(os.path.join(outdir, "words.json"), "w"), indent=1)
    print(f"{len(words)} words, {t:.2f}s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
