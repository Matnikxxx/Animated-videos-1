#!/usr/bin/env python3
"""Music + sound effects for "the town where lies make you shrink", synthesised from scratch (no licensed assets).

usage: audio.py timing.json out_dir  -> out_dir/music.wav, out_dir/sfx.wav (44.1 kHz stereo)
Cuts and beats come from cues.json (same file scene.js reads).
"""
import json, sys, re, os
import numpy as np, soundfile as sf

SR = 44100
tm = json.load(open(sys.argv[1])); out = sys.argv[2]
cues = json.load(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "cues.json")))
DUR = tm["duration"] + 1.6
N = int(DUR * SR)
L = lambda i: tm["lines"][i]["s"]; E = lambda i: tm["lines"][i]["e"]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def Wt(line, word, n=0): return [w for w in tm["words"] if w["line"] == line and norm(w["w"]) == norm(word)][n]["s"]
cue = lambda c: Wt(c[0], c[1], c[3] if len(c) > 3 else 0) + c[2]
CUT = [cue(c) for c in cues["cuts"]]; B = {k: cue(v) for k, v in cues["beats"].items()}
rng = np.random.default_rng(7)
t = np.arange(N) / SR


def filt(x, lo=None, hi=None, order=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X *= 1 / (1 + (f / hi) ** order)
    if lo: X *= 1 / (1 + (lo / np.maximum(f, 1)) ** order)
    return np.fft.irfft(X, len(x))
def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)
def gate(a, b, f=0.3): return np.clip(np.minimum((t - a) / f, (b - t) / f), 0, 1)
def nrm(x): return x / (np.abs(x).max() + 1e-9)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------------- music: quirky bright pluck groove (major) <-> suspense (minor), 112 BPM ----------------
beat = 60 / 112; bar = 4 * beat
bright = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]   # C Am F G
dark = [[57, 60, 64, 69], [53, 57, 60, 65], [52, 56, 59, 64], [57, 60, 64, 69]]     # Am F E Am
# mood: 1 = bright, 0 = suspense
mood = np.ones(N)
for a, b in [(L(5) - 0.2, L(12) - 0.2), (L(13) - 0.2, DUR + 1)]: mood *= 1 - gate(a, b, 0.4)
def pluck(f, d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(4 * np.pi * f * tt) + 0.2 * np.sin(6 * np.pi * f * tt)) * np.exp(-tt / 0.09)
mb = np.zeros(N); md = np.zeros(N); bass = np.zeros(N); kick = np.zeros(N); hat = np.zeros(N)
def put(buf, x, at):
    i = int(at * SR); j = min(N, i + len(x))
    if 0 <= i < N: buf[i:j] += x[: j - i]
pat = [0, 2, 1, 3, 2, 1, 3, 2]
for k in range(int(DUR / bar) + 1):
    a = k * bar
    for j in range(8):
        s0 = a + j * beat / 2
        put(mb, 0.18 * pluck(mid(bright[k % 4][pat[j]] + 12)), s0)
        put(md, 0.16 * pluck(mid(dark[k % 4][pat[j]] + 12), 0.5), s0)
        hn = int(0.05 * SR); put(hat, 0.08 * rng.standard_normal(hn) * np.exp(-np.arange(hn) / SR / 0.01), s0 + beat / 4)
    for j in range(4):
        s0 = a + j * beat; n = int(0.4 * SR); tk = np.arange(n) / SR
        put(kick, 0.5 * np.exp(-tk / 0.13) * np.sin(2 * np.pi * (45 + 90 * np.exp(-tk / 0.025)) * tk), s0)
        fb = mid(bright[k % 4][0] - 24); fd = mid(dark[k % 4][0] - 24); nb = int(beat * SR); tb = np.arange(nb) / SR
        env = np.exp(-tb / 0.25)
        put(bass, 0.25 * env * np.sin(2 * np.pi * fb * tb), s0); put(md, 0.25 * env * np.sin(2 * np.pi * fd * tb), s0)
hat = filt(hat, 6000, None)
drone = 0.12 * np.sin(2 * np.pi * 55 * t) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.25 * t)) + 0.05 * filt(rng.standard_normal(N), 80, 400)
music = mood * (mb + bass + hat) + (1 - mood) * (filt(md, None, 2500) * 0.9 + drone) + kick * (0.6 + 0.4 * mood)
music *= np.clip(t / 0.5, 0, 1) * np.clip((DUR - t) / 1.2, 0, 1)
music = nrm(music)

# ---------------- sfx ----------------
sfx = np.zeros(N)
def place(x, at, gain): put(sfx, gain * x, at)
def whoosh(d=0.5):
    n = int(d * SR); x = rng.standard_normal(n); tt = np.arange(n) / n
    return np.sin(np.pi * tt) ** 2 * ((1 - tt) * filt(x, None, 900) * 1.5 + tt * filt(x, 1500, 8000))
def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (700 + 900 * np.exp(-tt / 0.015)) * tt) * np.exp(-tt / 0.035)
def ding(f=1800, d=0.6):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 2.76 * f * tt)) * np.exp(-tt / 0.15)
def shrink():  # puff + falling "boing"
    n = int(0.8 * SR); tt = np.arange(n) / SR
    puff = filt(rng.standard_normal(n), 300, 4000) * np.exp(-tt / 0.12)
    boing = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-tt / 0.25) + 120) / SR) * np.exp(-tt / 0.35) * (1 + 0.3 * np.sin(2 * np.pi * 18 * tt))
    return 0.7 * puff + 0.6 * boing
def sting(f0=110, d=1.6, minor=True):  # dramatic hit
    n = int(d * SR); tt = np.arange(n) / SR; env = np.exp(-tt / 0.6) * np.minimum(1, tt / 0.005)
    x = sum(np.sin(2 * np.pi * f0 * r * tt) for r in ((1, 1.189, 1.498, 2) if minor else (1, 1.26, 1.498, 2)))
    return (filt(np.sign(x) * 0.3 + x * 0.3, None, 3000) + filt(rng.standard_normal(n), 30, 160) * 1.5 * np.exp(-tt / 0.2)) * env
def crowd(d, kind="cheer"):
    n = int(d * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for _ in range(14):  # many formant-ish voices
        f = rng.uniform(180, 420); x += np.sin(2 * np.pi * np.cumsum(f * (1 + 0.08 * np.sin(2 * np.pi * rng.uniform(3, 7) * tt))) / SR) * rng.uniform(0.3, 1)
    x = filt(x + 2 * rng.standard_normal(n), 300, 3500)
    env = np.minimum(1, tt / 0.08) * (np.exp(-tt / 0.5) if kind == "gasp" else np.clip((d - tt) / 0.8, 0, 1))
    return nrm(x) * env
def thud():
    n = int(0.7 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (60 + 60 * np.exp(-tt / 0.04)) * tt) * np.exp(-tt / 0.15) + 0.5 * filt(rng.standard_normal(n), 100, 1500) * np.exp(-tt / 0.05)
def steps(d, rate=9):
    n = int(d * SR); x = np.zeros(n)
    for i in np.arange(0, d, 1 / rate):
        m = int(0.04 * SR); tt = np.arange(m) / SR; y = filt(rng.standard_normal(m), 1500, 6000) * np.exp(-tt / 0.01); k = int(i * SR); x[k:k + m] += y[: n - k]
    return x

for c in CUT[1:]: place(whoosh(), c - 0.25, 0.28)
place(shrink(), B["shrink1"], 0.6); place(shrink(), B["shrink2"], 0.6); place(shrink(), B["friendShrink"], 0.75)
for k in ("jaw", "reveal", "gasp", "friendShrink"): place(sting(98 if k != "friendShrink" else 73), B[k], 0.55)
place(sting(130, 1.2, minor=False), Wt(1, "honest"), 0.25)
for at in (Wt(1, "honest"), Wt(1, "liars"), Wt(2, "never"), Wt(3, "say"), Wt(4, "promised"), Wt(5, "giant"), B["lies"], Wt(8, "Keep"), Wt(8, "I'll"),
           Wt(9, "Just"), B["truth"], Wt(13, "I'm"), Wt(15, "Follow")): place(pop(), at, 0.35)
place(crowd(2.0), B["icecream"], 0.35); place(crowd(1.2, "gasp"), B["gasp"], 0.45); place(crowd(3.0), B["cheer"] - 1.5, 0.4)
place(crowd(1.5, "gasp") * 0.6, Wt(3, "laughed"), 0.3)  # kids laughing murmur
for i in range(14): place(ding(1600 + 300 * (i % 4), 0.5), B["coins"] + i * 0.13, 0.22)
place(thud(), B["boxTip"] + 0.55, 0.7); place(thud() * 0.5, B["boxTip"] + 0.8, 0.5)
place(steps(CUT[27] - CUT[26], 12), CUT[26], 0.25)
place(steps(CUT[14] - CUT[13], 3.5), CUT[13], 0.3)  # sneaking
place(steps(1.6, 4), CUT[21] + 0.1, 0.3)
place(steps(2.2, 3.2), CUT[29] + 0.3, 0.25)
# night ambience: crickets
cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 28 * t) > 0.6) * (np.sin(2 * np.pi * 0.9 * t) > 0)
sfx += 0.03 * cr * (t > CUT[29])
sfx = nrm(sfx)

st = lambda x: np.stack([x, x], 1)
sf.write(f"{out}/music.wav", st(music) * 0.8, SR)
sf.write(f"{out}/sfx.wav", st(sfx) * 0.8, SR)
print("audio", round(DUR, 2))
