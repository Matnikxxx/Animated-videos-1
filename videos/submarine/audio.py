#!/usr/bin/env python3
"""Music + sound effects for the submarine video, synthesised from scratch (no licensed assets).

usage: audio.py timing.json out_dir  -> out_dir/music.wav, out_dir/sfx.wav (44.1 kHz stereo)
Cue times mirror the T table in scene.js.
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
rng = np.random.default_rng(21)
t = np.arange(N) / SR
T = dict(imm0=(E(0) + L(1)) / 2, imm1=(E(5) + L(6)) / 2, deep=(E(6) + L(7)) / 2, dio2=(E(7) + L(8)) / 2, dio3=(E(8) + L(9)) / 2,
         floods=Wt(3, "floods"), vents=Wt(3, "vents"), sink0=L(4), sink1=E(4) + 0.4, trim=Wt(5, "trim"), hovers=Wt(5, "hovers."),
         up=Wt(6, "up"), down=Wt(6, "down"), blast=Wt(8, "blasts"), upgoes=Wt(8, "up"))


def filt(x, lo=None, hi=None, order=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X *= 1 / (1 + (f / hi) ** order)
    if lo: X *= 1 / (1 + (lo / np.maximum(f, 1)) ** order)
    return np.fft.irfft(X, len(x))
def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)
def gate(a, b, f=0.3): return np.clip(np.minimum((t - a) / f, (b - t) / f), 0, 1)
def nrm(x): return x / (np.abs(x).max() + 1e-9)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------------- music: deep, slow pulse, 90 BPM, Am-F-C-G ----------------
beat = 60 / 90; bar = 4 * beat
chords = [[45, 52, 57, 60], [41, 48, 53, 57], [48, 55, 60, 64], [43, 50, 55, 59]]
pad = np.zeros(N); bass = np.zeros(N); arp = np.zeros(N)
for k in range(int(DUR / bar) + 1):
    c = chords[k % 4]; a = k * bar
    seg = (t >= a) & (t < a + bar + 0.5); tt = t[seg] - a
    e = np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - bar) / 0.3)
    for m in c:
        for det in (-0.07, 0.07):
            ph = 2 * np.pi * mid(m + det) * tt; pad[seg] += 0.05 * e * (np.sin(ph) + 0.3 * np.sin(2 * ph))
    for j in range(8):
        s0 = a + j * beat / 2; sg = (t >= s0) & (t < s0 + beat / 2); tb = t[sg] - s0
        bass[sg] += 0.22 * np.exp(-tb / 0.2) * np.sin(2 * np.pi * mid(c[0] - 12) * tb)
        n = c[[1, 2, 3, 2][j % 4]] + 12; sa = (t >= s0) & (t < s0 + 0.6); ta = t[sa] - s0
        arp[sa] += 0.04 * np.exp(-ta / 0.25) * (np.sin(2 * np.pi * mid(n) * ta) + 0.3 * np.sin(4 * np.pi * mid(n) * ta))
pad = filt(pad, None, 1800); arp = filt(arp, None, 4000)
kick = np.zeros(N)
for j in range(int(DUR / beat)):
    s0 = j * beat; sg = (t >= s0) & (t < s0 + 0.4); tk = t[sg] - s0
    kick[sg] += 0.45 * np.exp(-tk / 0.14) * np.sin(2 * np.pi * (42 + 80 * np.exp(-tk / 0.03)) * tk)
drums = ramp(L(1) - 0.3, L(1) + 0.3) * (1 - 0.7 * gate(T["deep"], T["dio2"], 0.4))
music = pad + bass * (0.5 + 0.5 * drums) + arp * ramp(L(3), L(3) + 1) + kick * drums
music *= np.clip(t / 1.0, 0, 1) * np.clip((DUR - t) / 1.8, 0, 1)
music = nrm(music)

# ---------------- sfx ----------------
sfx = np.zeros(N)
def place(x, at, gain):
    i = int(at * SR); j = min(N, i + len(x))
    if i < N: sfx[i:j] += gain * x[: j - i]
def noise(d): return rng.standard_normal(int(d * SR))
def whoosh(d=0.8):
    n = int(d * SR); x = rng.standard_normal(n); tt = np.arange(n) / n
    return np.sin(np.pi * tt) ** 2 * ((1 - tt) * filt(x, None, 700) * 1.6 + tt * filt(x, 1500, 7000))
def pop():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (900 + 600 * np.exp(-tt / 0.02)) * tt) * np.exp(-tt / 0.03)
def ping(f=1450, d=3.0):
    n = int(d * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.5) * np.minimum(1, tt / 0.004)
    for dl, g in ((0.35, 0.35), (0.8, 0.18), (1.4, 0.08)):  # sea echoes
        k = int(dl * SR); x[k:] += g * x[: n - k]
    return x
def bubbles(d, rate=60):
    n = int(d * SR); x = np.zeros(n)
    for i in np.nonzero(rng.random(n) < rate / SR)[0]:
        m = int(0.04 * SR); tt = np.arange(m) / SR; f = rng.uniform(300, 1200)
        y = np.sin(2 * np.pi * f * (1 + 3 * tt / 0.04) * tt) * np.exp(-tt / 0.012); j = min(n, i + m); x[i:j] += y[: j - i]
    return x
def creak(d=1.4, f=70):
    n = int(d * SR); tt = np.arange(n) / SR
    fm = f * (1 + 0.25 * np.sin(2 * np.pi * 0.7 * tt)); x = np.sign(np.sin(2 * np.pi * np.cumsum(fm) / SR)) * (np.sin(2 * np.pi * 13 * tt) > -0.2)
    return filt(x, 60, 900) * np.sin(np.pi * tt / d) ** 2

imm = ((t < T["imm0"]) | ((t >= T["imm1"]) & (t < T["dio2"]))).astype(float)
under = np.clip(imm + gate(T["sink0"] + 1, T["imm1"], 1.0) + gate(T["dio2"], T["upgoes"], 0.3) + gate(T["dio3"], DUR, 0.3), 0, 1)
surface = 1 - under
# ambiences: underwater rumble, surface waves
sfx += 0.35 * nrm(filt(rng.standard_normal(N), 25, 220)) * under * (1 + 0.6 * gate(T["deep"], T["dio2"], 0.4))
sw = nrm(filt(rng.standard_normal(N), 200, 2500)) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 4.5) ** 2)
sfx += 0.18 * sw * surface * (t > T["imm0"])
# sonar pings
for at in (0.4, 3.6, T["imm1"] + 0.6, T["dio3"] + 0.6): place(ping(), at, 0.22)
# line transitions
for i in range(1, 11): place(whoosh(0.7), L(i) - 0.35, 0.25)
# flooding: vents hiss (air rushing out) + gurgle + bubbles
place(filt(noise(T["sink0"] + 1.5 - T["vents"]), 1500, 9000) * np.linspace(1, 0.2, int((T["sink0"] + 1.5 - T["vents"]) * SR)), T["vents"], 0.35)
place(filt(noise(T["sink1"] - T["floods"]), 80, 700) * (0.6 + 0.4 * np.sin(np.linspace(0, 40, int((T["sink1"] - T["floods"]) * SR)))), T["floods"], 0.4)
place(bubbles(T["sink1"] + 1 - T["floods"], 90), T["floods"], 0.35)
# trim pump
d = T["hovers"] - T["trim"]; tt = np.arange(int(d * SR)) / SR
place(filt(np.sin(2 * np.pi * 140 * tt) + 0.5 * np.sign(np.sin(2 * np.pi * 70 * tt)), None, 1200) * np.minimum(1, tt / 0.1) * np.minimum(1, (d - tt) / 0.2), T["trim"], 0.10)
# dive plane hydraulics
for at in (T["up"] - 0.25, T["down"] - 0.25):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    place(filt(np.sin(2 * np.pi * np.cumsum(300 + 400 * tt / 0.6) / SR) + 0.4 * rng.standard_normal(n), 150, 3000) * np.sin(np.pi * tt / 0.6), at, 0.18)
    place(pop() * 0.6, at + 0.6, 0.4)
# pressure: hull creaks and a deep groan
for k, at in enumerate(np.arange(T["deep"] + 0.6, T["dio2"] - 0.6, 1.3)): place(creak(1.3, 55 + 12 * k), at, 0.35)
n = int(3.5 * SR); tt = np.arange(n) / SR
place(filt(np.sin(2 * np.pi * (38 + 6 * np.sin(2 * np.pi * 0.4 * tt)) * tt), None, 300) * np.sin(np.pi * tt / 3.5), Wt(7, "squeezes"), 0.6)
# blow: high-pressure air blast, bubbles, breach splash
d = E(8) - T["blast"]
place(filt(noise(d), 400, 9000) * np.exp(-np.arange(int(d * SR)) / SR / 1.5), T["blast"], 0.6)
place(filt(noise(d), 30, 200) * np.exp(-np.arange(int(d * SR)) / SR / 2), T["blast"], 0.5)
place(bubbles(d + 0.5, 160), T["blast"], 0.4)
n = int(2.2 * SR); tt = np.arange(n) / SR
place(filt(rng.standard_normal(n), 300, 6000) * np.exp(-tt / 0.5) * np.minimum(1, tt / 0.02), T["upgoes"] + 0.45, 0.8)
place(filt(rng.standard_normal(n), 40, 300) * np.exp(-tt / 0.6), T["upgoes"] + 0.45, 0.6)
# reactor hum + oxygen bubbles
d = E(9) + 1 - Wt(9, "nuclear"); tt = np.arange(int(d * SR)) / SR
place((np.sin(2 * np.pi * 60 * tt) + 0.5 * np.sin(2 * np.pi * 120 * tt) + 0.2 * np.sin(2 * np.pi * 180 * tt)) * np.minimum(1, tt / 0.4) * np.minimum(1, (d - tt) / 0.4), Wt(9, "nuclear"), 0.10)
place(bubbles(2.5, 40), Wt(9, "oxygen"), 0.3)
# label / badge pops
for line, w in [(0, "thousands"), (1, "pushes"), (1, "weight"), (2, "lighter"), (3, "ballast"), (3, "floods"), (4, "heavier"), (5, "trim"), (5, "hovers."),
                (6, "dive"), (7, "pressure"), (8, "compressed"), (8, "up"), (9, "nuclear"), (9, "oxygen"), (9, "months."), (10, "heavier"), (10, "lighter")]:
    place(pop(), Wt(line, w), 0.25)
sfx = nrm(sfx)

st = lambda x, w=0.0: np.stack([x * (1 - w), x * (1 + w)], 1)
sf.write(f"{out}/music.wav", st(music) * 0.8, SR)
sf.write(f"{out}/sfx.wav", st(sfx) * 0.8, SR)
print("audio", round(DUR, 2))
