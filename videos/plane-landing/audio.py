#!/usr/bin/env python3
"""Music + sound effects for the airplane-landing video, synthesised from scratch (no licensed assets).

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
rng = np.random.default_rng(33)
t = np.arange(N) / SR
T = dict(flaps=Wt(2, "flaps"), slats=Wt(2, "slats"), gear=Wt(3, "drops"), flare=Wt(4, "lifts"), td=Wt(5, "hit"),
         spoil=Wt(6, "spoilers"), rev=Wt(7, "reversers,"), brake=Wt(8, "brakes"), stow=L(9))


def filt(x, lo=None, hi=None, order=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X *= 1 / (1 + (f / hi) ** order)
    if lo: X *= 1 / (1 + (lo / np.maximum(f, 1)) ** order)
    return np.fft.irfft(X, len(x))
def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)
def gate(a, b, f=0.3): return np.clip(np.minimum((t - a) / f, (b - t) / f), 0, 1)
def nrm(x): return x / (np.abs(x).max() + 1e-9)
mid = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------------- music: airy, hopeful pulse, 96 BPM, D-A-Bm-G ----------------
beat = 60 / 96; bar = 4 * beat
chords = [[50, 57, 62, 66], [45, 52, 57, 61], [47, 54, 59, 62], [43, 50, 55, 59]]
pad = np.zeros(N); bass = np.zeros(N); arp = np.zeros(N)
for k in range(int(DUR / bar) + 1):
    c = chords[k % 4]; a = k * bar
    seg = (t >= a) & (t < a + bar + 0.5); tt = t[seg] - a
    e = np.minimum(1, tt / 0.8) * np.exp(-np.maximum(0, tt - bar) / 0.3)
    for m in c:
        for det in (-0.06, 0.06):
            ph = 2 * np.pi * mid(m + det) * tt; pad[seg] += 0.05 * e * (np.sin(ph) + 0.25 * np.sin(2 * ph))
    for j in range(8):
        s0 = a + j * beat / 2; sg = (t >= s0) & (t < s0 + beat / 2); tb = t[sg] - s0
        bass[sg] += 0.22 * np.exp(-tb / 0.2) * np.sin(2 * np.pi * mid(c[0] - 12) * tb)
        n = c[[1, 2, 3, 2][j % 4]] + 12; sa = (t >= s0) & (t < s0 + 0.6); ta = t[sa] - s0
        arp[sa] += 0.04 * np.exp(-ta / 0.25) * (np.sin(2 * np.pi * mid(n) * ta) + 0.3 * np.sin(4 * np.pi * mid(n) * ta))
pad = filt(pad, None, 2200); arp = filt(arp, None, 5000)
kick = np.zeros(N)
for j in range(int(DUR / beat)):
    s0 = j * beat; sg = (t >= s0) & (t < s0 + 0.4); tk = t[sg] - s0
    kick[sg] += 0.45 * np.exp(-tk / 0.14) * np.sin(2 * np.pi * (42 + 80 * np.exp(-tk / 0.03)) * tk)
# drums in from line 1, drop out for the slow-motion touchdown, back in for braking
drums = ramp(L(1) - 0.3, L(1) + 0.3) * (1 - gate(T["flare"] + 2, T["td"] + 1.8, 0.4))
music = pad + bass * (0.5 + 0.5 * drums) + arp * ramp(L(2), L(2) + 1) + kick * drums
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
def motor(d, f0, f1, g=1.0):  # hydraulic / electric actuator whir
    n = int(d * SR); tt = np.arange(n) / SR; f = f0 + (f1 - f0) * tt / d
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sign(np.sin(2 * np.pi * np.cumsum(f / 2) / SR)) + 0.3 * rng.standard_normal(n)
    return g * filt(x, 120, 3500) * np.minimum(1, tt / 0.08) * np.minimum(1, (d - tt) / 0.15)
def clunk(f=70):
    n = int(0.6 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.09) + 0.6 * filt(rng.standard_normal(n), 200, 2500) * np.exp(-tt / 0.03)

slow = gate(T["td"] - 1.1, T["td"] + 1.7, 0.45)  # slow-motion window (matches rate() in scene.js)
# speed profile after touchdown (fraction of approach speed), drives runway rumble
spd = np.where(t < T["td"], 1.0, np.clip(1 - (t - T["td"]) / (E(9) - 1.5 - T["td"]) * 0.97, 0.03, 1))
air = (t < T["td"]).astype(float)
# jet engines: low roar + fan whine, quieter while gliding at idle, ducked in slow motion
roar = nrm(filt(rng.standard_normal(N), 40, 600)); whine = np.sin(2 * np.pi * np.cumsum(2400 + 40 * np.sin(2 * np.pi * 0.2 * t)) / SR)
eng = (0.55 * roar + 0.06 * whine) * (1 - 0.75 * slow) * (0.7 + 0.3 * air)
sfx += 0.45 * eng * np.clip(t / 0.8, 0, 1)
# wind rush in the air
sfx += 0.18 * nrm(filt(rng.standard_normal(N), 500, 5000)) * air * (1 - 0.7 * slow)
# runway rumble after touchdown, fading with speed
rum = nrm(filt(rng.standard_normal(N), 25, 260)) * (1 + 0.3 * np.sin(2 * np.pi * 11 * t))
sfx += 0.5 * rum * (t > T["td"]) * spd ** 0.7 * np.clip((t - T["td"]) / 0.1, 0, 1)
# line transitions
for i in range(1, 11): place(whoosh(0.7), L(i) - 0.35, 0.22)
# flaps and slats: actuator whir
place(motor(1.8, 380, 520, 1), T["flaps"], 0.18); place(motor(1.4, 520, 650, 1), T["slats"], 0.14)
# landing gear: doors, hydraulic whine, rush of air, lock clunk
place(motor(1.6, 260, 340), T["gear"] - 0.1, 0.25)
place(filt(noise(2.5), 150, 1500) * np.linspace(0, 1, int(2.5 * SR)) ** 0.5, T["gear"] + 0.3, 0.2)
place(clunk(60), T["gear"] + 1.5, 0.7)
# touchdown in slow motion: deep thump, stretched tyre chirp, smoke hiss
place(clunk(40) * 1.2, T["td"], 0.9)
n = int(2.4 * SR); tt = np.arange(n) / SR
chirp = filt(rng.standard_normal(n), 700, 2600) * np.exp(-tt / 0.6) * np.minimum(1, tt / 0.01)
place(chirp + 0.4 * np.sin(2 * np.pi * 900 * tt) * np.exp(-tt / 0.5), T["td"], 0.55)
place(filt(noise(3), 2000, 9000) * np.exp(-np.arange(int(3 * SR)) / SR / 1.2), T["td"] + 0.1, 0.25)
n = int(4 * SR); tt = np.arange(n) / SR
place(np.sin(2 * np.pi * (34 + 10 * np.exp(-tt)) * tt) * np.exp(-tt / 1.2), T["td"], 0.7)  # sub boom
# spoilers: quick hydraulic snap + thunk
place(motor(0.35, 600, 900), T["spoil"] - 0.05, 0.25); place(clunk(90), T["spoil"] + 0.3, 0.5)
# thrust reversers: cowl clunk, then big roar until stow
place(clunk(55), T["rev"], 0.5)
d = T["stow"] + 1.5 - T["rev"]; n = int(d * SR); tt = np.arange(n) / SR
env = np.minimum(1, np.maximum(0, tt - 0.4) / 0.9) * np.clip((d - tt) / 2.0, 0, 1)
place((nrm(filt(rng.standard_normal(n), 50, 1200)) + 0.4 * nrm(filt(rng.standard_normal(n), 1500, 6000))) * env, T["rev"], 0.6)
# brakes: squeal + grind
d = E(9) - T["brake"]; n = int(d * SR); tt = np.arange(n) / SR
sq = np.sin(2 * np.pi * np.cumsum(2900 + 120 * np.sin(2 * np.pi * 3 * tt)) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt))
env = np.minimum(1, tt / 0.6) * np.clip((d - tt) / 1.5, 0, 1)
place(sq * env, T["brake"] + 0.3, 0.06)
place(filt(rng.standard_normal(n), 300, 2500) * env, T["brake"], 0.18)
# label / badge pops
for line, w in [(0, "sixty"), (1, "three"), (1, "radio"), (2, "flaps"), (2, "slats"), (3, "landing"), (4, "flare,"), (5, "main"),
                (5, "standing"), (6, "spoilers"), (7, "reversers,"), (8, "hundreds"), (9, "one"),
                (10, "glide,"), (10, "flare,"), (10, "touch"), (10, "stop.")]:
    place(pop(), Wt(line, w), 0.25)
sfx = nrm(sfx)

st = lambda x, w=0.0: np.stack([x * (1 - w), x * (1 + w)], 1)
sf.write(f"{out}/music.wav", st(music) * 0.8, SR)
sf.write(f"{out}/sfx.wav", st(sfx) * 0.8, SR)
print("audio", round(DUR, 2))
