#!/usr/bin/env python3
"""Music + sound effects for the gun build-up video, synthesised from scratch (no licensed assets).

usage: audio.py timing.json out_dir  -> out_dir/music.wav, out_dir/sfx.wav (44.1 kHz stereo)
"""
import json, sys, re
import numpy as np, soundfile as sf

SR = 44100
tm = json.load(open(sys.argv[1])); out = sys.argv[2]
DUR = tm["duration"] + 2.2
N = int(DUR * SR)
L = lambda i: tm["lines"][i]["s"]; E = lambda i: tm["lines"][i]["e"]
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def Wt(line, word, n=0): return [w for w in tm["words"] if w["line"] == line and norm(w["w"]) == norm(word)][n]["s"]
rng = np.random.default_rng(7)
t = np.arange(N) / SR


def lp_fast(x, cutoff):  # FFT brick-ish low-pass for long signals
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4); return np.fft.irfft(X, len(x))


def bp_fast(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); return np.fft.irfft(X, len(x))


def env(a, b, fade=0.3):
    return np.clip(np.minimum((t - a) / fade, (b - t) / fade), 0, 1)

# ---------------- music: cinematic pulse, 100 BPM, Dm-Bb-F-C ----------------
bpm = 100; beat = 60 / bpm
chords = [[50, 57, 62, 65], [46, 53, 58, 62], [53, 57, 60, 65], [48, 55, 60, 64]]  # MIDI
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
pad = np.zeros(N); bass = np.zeros(N)
bar = 4 * beat
for k in range(int(DUR / bar) + 1):
    c = chords[k % 4]; a, b = k * bar, (k + 1) * bar
    seg = (t >= a) & (t < b + 0.4)
    tt = t[seg] - a
    e = np.minimum(1, tt / 0.6) * np.exp(-np.maximum(0, tt - bar) / 0.25)
    for m in c:
        for det in (-0.08, 0.08):
            ph = 2 * np.pi * mid(m + det) * tt
            pad[seg] += 0.06 * e * (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph))
    for j in range(8):  # eighth-note pulsing bass
        s0 = a + j * beat / 2; sg = (t >= s0) & (t < s0 + beat / 2)
        tb = t[sg] - s0
        bass[sg] += 0.22 * np.exp(-tb / 0.18) * np.sin(2 * np.pi * mid(c[0] - 12) * tb)
pad = lp_fast(pad, 2200)
kick = np.zeros(N); hat = np.zeros(N)
for j in range(int(DUR / beat)):
    s0 = j * beat; sg = (t >= s0) & (t < s0 + 0.35); tk = t[sg] - s0
    kick[sg] += 0.5 * np.exp(-tk / 0.12) * np.sin(2 * np.pi * (45 + 90 * np.exp(-tk / 0.03)) * tk)
    h0 = s0 + beat / 2; sh = (t >= h0) & (t < h0 + 0.05)
    hat[sh] += 0.05 * rng.standard_normal(sh.sum()) * np.exp(-(t[sh] - h0) / 0.012)
hat = bp_fast(hat, 6000, 14000)
drums_in = np.clip((t - L(2) + 0.5) / 0.5, 0, 1)  # drums enter with the breakdown
music = pad + bass * (0.4 + 0.6 * drums_in) + (kick + hat) * drums_in
music *= np.clip(t / 1.0, 0, 1) * np.clip((DUR - t) / 1.8, 0, 1)
music /= np.abs(music).max() + 1e-9

# ---------------- sfx ----------------
sfx = np.zeros(N)
def place(x, at, gain):
    i = int(at * SR); j = min(N, i + len(x))
    if i < N: sfx[i:j] += gain * x[: j - i]

def whoosh(d=0.9, up=True):
    n = int(d * SR); x = rng.standard_normal(n); tt = np.arange(n) / n
    e = np.sin(np.pi * tt) ** 2
    # swept band: build by mixing two filtered copies with time-varying weight
    lo, hi = lp_fast(x, 700), bp_fast(x, 1500, 7000)
    w = tt if up else 1 - tt
    return e * ((1 - w) * lo * 1.6 + w * hi)

def boom(d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * (38 + 60 * np.exp(-tt / 0.08)) * tt) * np.exp(-tt / 0.5)
    x += 0.5 * lp_fast(rng.standard_normal(n), 400) * np.exp(-tt / 0.35)
    return x

def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (900 + 600 * np.exp(-tt / 0.01)) * tt) * np.exp(-tt / 0.025)

def clank():
    n = int(0.6 * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt / dcy) for f, dcy in [(320, 0.2), (871, 0.12), (1460, 0.08), (2230, 0.05)]) * 0.5

def click(f=2600, d=0.05):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.6 * bp_fast(rng.standard_normal(n), 2000, 9000)) * np.exp(-tt / 0.008)

def shimmer(d=0.7):  # blueprint part materialising: rising sparkle + lock click
    n = int(d * SR); tt = np.arange(n) / SR
    f = 600 + 1400 * tt / d
    x = 0.4 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / d) ** 2
    x += 0.3 * bp_fast(rng.standard_normal(n), 4000, 12000) * np.sin(np.pi * tt / d)
    return x

def shot():  # stylised: punchy low thump + short crack, nothing harsh
    n = int(1.2 * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * (55 + 140 * np.exp(-tt / 0.02)) * tt) * np.exp(-tt / 0.18)
    x += 0.8 * bp_fast(rng.standard_normal(n), 800, 6000) * np.exp(-tt / 0.03)
    x += 0.3 * lp_fast(rng.standard_normal(n), 300) * np.exp(-tt / 0.4)
    return x

def fizz(d):  # powder burning in the open
    n = int(d * SR); tt = np.arange(n) / SR
    crack = (rng.random(n) < 0.004) * rng.standard_normal(n)
    return (0.5 * bp_fast(rng.standard_normal(n), 1500, 8000) + 2 * bp_fast(crack, 1000, 9000)) * np.minimum(1, np.minimum(tt / 0.3, (d - tt) / 0.4))

def tink():  # brass case landing
    n = int(0.5 * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt / dc) for f, dc in [(3100, 0.12), (5230, 0.07), (7400, 0.05)]) * 0.4

# quiet workshop room tone
room = lp_fast(rng.standard_normal(N), 300); sfx += 0.05 * room / np.abs(room).max()
for i in range(1, 10): place(whoosh(0.6, False), L(i) - 0.35, 0.35)
place(whoosh(1.0), 0.1, 0.4)
a, b = Wt(1, "gunpowder.") + 0.3, Wt(2, "pack")
place(fizz(b - a + 0.4), a, 0.5)
place(shimmer(0.6), Wt(2, "brass") - 0.2, 0.4); place(click(1800), Wt(2, "bullet.") + 0.1, 0.5)
place(click(2200), Wt(3, "primer,") + 0.3, 0.5); place(pop(), Wt(3, "sparks"), 0.5)
installs = [Wt(4, "striker,"), Wt(4, "trigger.") - 0.1, Wt(5, "barrel"), Wt(7, "slide"), Wt(8, "spring"), Wt(8, "magazine.") - 0.3]
for at in installs: place(shimmer(), at, 0.35); place(click(2000, 0.06), at + 0.5, 0.55)
place(click(3200), Wt(4, "trigger.") + 0.22, 0.7)                     # striker snaps forward
for at in [Wt(5, "blast") + 0.2, Wt(7, "kick") + 0.18, Wt(9, "trigger") + 0.3]: place(shot(), at, 0.9)
place(whoosh(1.2), Wt(6, "spin") - 0.3, 0.35)
for at in [Wt(7, "back,") - 0.1, Wt(9, "all", 1)]: place(clank(), at, 0.3); place(tink(), at + 0.9, 0.35)
for at in [E(8) - 0.15, E(9) + 0.3]: place(clank(), at, 0.35)
place(boom(), L(9) + 0.05, 0.45)
sfx /= np.abs(sfx).max() + 1e-9

st = lambda x, w=0.0: np.stack([x * (1 - w), x * (1 + w)], 1)
sf.write(f"{out}/music.wav", st(music) * 0.8, SR)
sf.write(f"{out}/sfx.wav", st(sfx) * 0.8, SR)
print("audio", DUR)
