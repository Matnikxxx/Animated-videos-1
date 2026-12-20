#!/usr/bin/env python3
"""Music + sound effects for the car engine video, synthesised from scratch (no licensed assets).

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

def zap():  # spark plug: short electric crackle
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return bp_fast(rng.standard_normal(n) * (rng.random(n) < 0.3), 2500, 12000) * np.exp(-tt / 0.05)

def thump(f0=55, d=0.35):  # one cylinder firing
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (f0 + 70 * np.exp(-tt / 0.015)) * tt) * np.exp(-tt / (d / 4)) + 0.25 * lp_fast(rng.standard_normal(n), 900) * np.exp(-tt / 0.02)

def hiss(d, lo, hi):
    n = int(d * SR); tt = np.arange(n) / n
    return bp_fast(rng.standard_normal(n), lo, hi) * np.sin(np.pi * tt) ** 1.5

# crank phase keys: identical to PSI in scene.js (cylinder-4 cycle phase, degrees)
END = DUR
PSI = [(0, 0), (L(1), 4320), (L(2), 5040), (Wt(2, "drops"), 5040), (E(2) - 0.1, 5220), (Wt(3, "close,") + 0.2, 5220), (Wt(3, "space.") + 0.2, 5400),
       (Wt(4, "fires,"), 5400), (Wt(4, "fires,") + 0.35, 5404), (Wt(4, "down.") + 0.3, 5580), (Wt(5, "rises"), 5580), (E(5), 5760),
       (L(6), 5760), (E(6) + 0.2, 6480), (E(7) + 0.2, 8640), (E(8) + 0.2, 11520), (END, 11520 + 900 * (END - E(8) - 0.2))]
ts, vs = zip(*PSI)
psi = np.interp(t, ts, vs)
rate = np.gradient(psi) * SR  # deg/s
# a cylinder fires every 180 degrees of crank rotation
fires = np.nonzero(np.diff(np.floor(psi / 180)) > 0)[0]
for i in fires:
    at = i / SR; r = rate[i]
    slow = r < 300
    if L(2) <= at < L(6): continue  # the four-step close-up has its own sounds
    place(thump(48 if slow else 60, 0.5 if slow else 0.25), at, 0.9 if slow else 0.55)
# valve-train tick while turning
ticks = np.nonzero(np.diff(np.floor(psi / 90)) > 0)[0]
for i in ticks:
    if not (L(2) <= i / SR < L(6)): place(click(4200, 0.02), i / SR, 0.12)

for i in range(1, 10): place(whoosh(0.6, False), L(i) - 0.35, 0.35)
place(hiss(E(2) - Wt(2, "drops"), 600, 5000), Wt(2, "drops"), 0.45)                       # intake suck
x = hiss(Wt(3, "space.") + 0.2 - Wt(3, "close,") - 0.2, 300, 2500); x *= np.linspace(0.3, 1.4, len(x)); place(x, Wt(3, "close,") + 0.2, 0.35)  # squeeze
place(click(1800, 0.06), Wt(3, "close,"), 0.6); place(click(1600, 0.06), Wt(3, "close,") + 0.05, 0.5)  # valves seat
place(zap(), Wt(4, "fires,"), 0.7); place(boom(), Wt(4, "fires,") + 0.05, 0.9)
place(hiss(E(5) - Wt(5, "rises"), 200, 1800), Wt(5, "rises"), 0.5)                         # exhaust rush
place(boom(1.0), L(9) + 0.05, 0.4)
# gearbox whine during the drivetrain shot
g = (t > L(8)) & (t < E(8) + 0.6)
wf = 600 + 4 * np.clip(rate, 0, 5000) / 10
sfx += 0.08 * g * env(L(8), E(8) + 0.6, 0.4) * np.sin(2 * np.pi * np.cumsum(wf) / SR)
for line, w in [(1, "cylinders."), (1, "piston"), (2, "intake:"), (3, "compression:"), (4, "power:"), (5, "exhaust:"), (6, "crankshaft,"), (8, "gearbox"), (8, "wheels,")]:
    place(pop(), Wt(line, w), 0.3)
sfx /= np.abs(sfx).max() + 1e-9

st = lambda x, w=0.0: np.stack([x * (1 - w), x * (1 + w)], 1)
sf.write(f"{out}/music.wav", st(music) * 0.8, SR)
sf.write(f"{out}/sfx.wav", st(sfx) * 0.8, SR)
print("audio", DUR, "fires", len(fires))
