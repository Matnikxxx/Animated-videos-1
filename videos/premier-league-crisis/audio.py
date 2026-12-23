#!/usr/bin/env python3
"""Music beds + sound effects for the Premier League film, synthesised from scratch (no licensed assets, no broadcast sound).
usage: audio.py timing.json cues.json out_dir -> music.wav, sfx.wav. cues.json = {"cuts": [[t, kind]], "ev": [[t, kind]]} exported by scene.js"""
import json, sys
import numpy as np, soundfile as sf
SR = 44100; tm = json.load(open(sys.argv[1])); cu = json.load(open(sys.argv[2])); out = sys.argv[3]; DUR = tm["duration"]; N = int(DUR * SR) + SR; rng = np.random.default_rng(4); L = lambda i: tm["lines"][i]["s"]
def filt(x, lo=None, hi=None, o=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** o)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** o)
    return np.fft.irfft(X, len(x)).astype("f4")
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); ln = lambda d: np.arange(int(d * SR)) / SR; noise = lambda d: rng.standard_normal(int(d * SR))
def put(B, b, at, g=1., pan=0.):
    i = int(at * SR); j = min(len(B), i + len(b))
    if 0 <= i < len(B): B[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); B[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
u = ln(.4); KICK = np.sin(2 * np.pi * (45 * u + 9 * (1 - np.exp(-u / .03)))) * np.exp(-u / .14); u = ln(.07); HAT = filt(noise(.07), 7000) * np.exp(-u / .016); u = ln(.25); CLAP = filt(noise(.25), 900, 6000) * np.exp(-u / .06); u = ln(.5); SUB = filt(noise(.5), 60, 400) * np.exp(-u / .09)
def pluck(m, d, dec, h=(1, .45, .22, .1)): u = ln(d); return sum(a * np.sin(2 * np.pi * hz(m) * (k + 1) * u) for k, a in enumerate(h)) * np.exp(-u / dec) * np.minimum(1, u / .004)
def pad(m, d): u = ln(d); e = np.minimum(1, u / .4) * np.minimum(1, (d - u) / .4); return e * sum(np.sin(2 * np.pi * hz(m + q) * u) + .4 * np.sin(4 * np.pi * hz(m + q) * u) for q in (-.07, .07))
# each mood = 8-bar loop: bpm, chords (bass + notes), groove, arp octave, brightness
MOOD = {
 "dark": (92, [[33, 57, 60, 64], [29, 53, 57, 60], [26, 50, 53, 57], [28, 52, 56, 59]], "half", 12, .8), "tense": (118, [[38, 50, 53, 57], [38, 50, 55, 58], [34, 46, 53, 58], [33, 49, 52, 57]], "four", 12, 1.),
 "groove": (104, [[36, 55, 58, 63], [32, 56, 60, 63], [39, 55, 58, 62], [34, 53, 58, 62]], "funk", 0, 1.), "lift": (112, [[41, 53, 57, 60], [36, 52, 55, 60], [38, 53, 57, 62], [34, 53, 58, 62]], "four", 12, 1.1),
 "calm": (96, [[36, 52, 55, 59], [33, 52, 57, 60], [41, 53, 57, 60], [31, 50, 55, 59]], "soft", 12, .8), "final": (116, [[33, 57, 60, 64], [29, 57, 60, 65], [36, 55, 60, 64], [31, 55, 59, 62]], "four", 12, 1.2)}
def loop(name):
    bpm, ch, gr, oc, br = MOOD[name]; b = 60 / bpm; bar = 4 * b; B = np.zeros((int(8 * bar * SR), 2), "f4"); n = len(B); X = np.zeros((n + 2 * SR, 2), "f4")
    for k in range(8):
        c = ch[k % 4]; a = k * bar
        for m in c[1:]: put(X, pad(m, bar + .35), a, .05, (m % 5 - 2) * .22)
        for j in range(16):
            s = a + j * b / 4; q = [1, 2, 3, 2, 1, 3, 2, 3][(j + k) % 8]
            if gr != "soft" or j % 2 == 0: put(X, pluck(c[q] + oc, .4, .13), s, .05 * br * (1.25 if j % 4 == 0 else .85), .45 if j % 2 else -.45)
            bass = {"half": j in (0, 6, 10), "four": j % 2 == 0, "funk": j in (0, 3, 6, 8, 11, 14), "soft": j in (0, 8)}[gr]
            if bass: put(X, pluck(c[0] + (12 if gr == "funk" and j in (6, 14) else 0), .4, .2, (1, .6, .35, .2)), s, .2)
            kick = {"half": j in (0, 10), "four": j % 4 == 0, "funk": j in (0, 7, 8), "soft": False}[gr]; snare = {"half": j == 8, "four": j in (4, 12), "funk": j in (4, 12), "soft": False}[gr]
            if kick: put(X, KICK, s, .55)
            if snare: put(X, CLAP, s, .2)
            if gr != "soft" and (j % 2 == 0 or gr == "funk"): put(X, HAT, s, .055 * (1.4 if j % 4 == 2 else 1), .3)
            if k == 7 and j >= 12 and gr != "soft": put(X, SUB, s, .12 + .05 * (j - 12))
    X[:2 * SR] += X[n:n + 2 * SR]; return X[:n]
SEC = [("dark", 0), ("tense", L(7)), ("dark", L(17)), ("groove", L(31)), ("tense", L(41)), ("lift", L(45)), ("calm", L(54)), ("final", L(60))]; M = np.zeros((N, 2), "f4"); cache = {}
for i, (n, a) in enumerate(SEC):
    b = SEC[i + 1][1] if i + 1 < len(SEC) else DUR + .5; l = cache.setdefault(n, loop(n)); s, e = int(max(0, a - .15) * SR), int((b - .15) * SR); x = np.tile(l, ((e - s) // len(l) + 1, 1))[:e - s].copy(); f = min(int(.35 * SR), len(x) // 3); x[:200] *= np.linspace(0, 1, 200)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; M[s:e] += x
v = np.ones(N, "f4")
for line, d in ((4, 1.6), (12, 1.2), (60, 1.0)):  # music drops out for the punch lines
    a = int((L(line) - .1) * SR); v[a:a + int(d * SR)] *= .12
k = int(.05 * SR); v = np.convolve(v, np.ones(k) / k, "same"); v *= np.clip((DUR - np.arange(N) / SR) / 2, 0, 1); sf.write(f"{out}/music.wav", (nrm(M * v[:, None]) * .8).astype("f4"), SR)
# ---- effects
F = np.zeros((N, 2), "f4")
def whoosh(d=.45): x = noise(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 900) * 1.6 + u * filt(x, 1600, 7000))
WH = [whoosh(d) for d in (.38, .45, .52)]; u = ln(1.6); BOOM = np.sin(2 * np.pi * (46 * u + 14 * (1 - np.exp(-u / .05)))) * np.exp(-u / .38) + .35 * filt(noise(1.6), 40, 500) * np.exp(-u / .12); u = ln(.9); POST = sum(a * np.sin(2 * np.pi * f * u) * np.exp(-u / d) for f, a, d in ((523, 1, .22), (1310, .7, .16), (2420, .5, .09), (3890, .3, .05))); u = ln(.22); KCK = np.sin(2 * np.pi * (95 * u + 5 * (1 - np.exp(-u / .01)))) * np.exp(-u / .045) + .5 * filt(noise(.22), 800, 4000) * np.exp(-u / .012); u = ln(.4); NET = filt(noise(.4), 1200, 7000) * np.exp(-u / .1) * np.minimum(1, u / .01)
def roar(d, bright=1.): n = noise(d); u = ln(d); m = 1 + .25 * np.sin(2 * np.pi * 3.1 * u) * np.sin(2 * np.pi * .7 * u); return (filt(n, 250, 900) + .55 * bright * filt(noise(d), 700, 2200)) * np.minimum(1, u / .22) * np.exp(-np.maximum(0, u - .5) / (d * .33)) * m
R1 = nrm(roar(4)); OOH = nrm(filt(noise(1.6), 200, 800)) * np.sin(np.pi * ln(1.6) / 1.6) ** 1.5
for i, (t0, kd) in enumerate(cu["cuts"]):
    put(F, WH[i % 3], t0 - .2, .16 if kd == "punch" else .34, (-1) ** i * .35)
    if kd == "hit": put(F, BOOM, t0, .7)
    if kd == "wipe": put(F, BOOM, t0 + .12, .4); put(F, whoosh(.9), t0 - .35, .3)
for t0, kd in cu["ev"]:
    if kd in ("goal", "net"): put(F, KCK, t0 - .42, .4); put(F, NET, t0, .3); put(F, R1, t0 + .02, .34 if kd == "goal" else .16)
    if kd == "post": put(F, KCK, t0 - .5, .4); put(F, POST, t0, .32); put(F, OOH, t0 + .12, .3)
    if kd == "drop":
        for q in range(10): put(F, BOOM[: int(.35 * SR)], t0 + .09 * q, .25, q / 5 - 1)
amb = filt(noise(20), 180, 900); amb = nrm(amb) * (.8 + .2 * np.sin(2 * np.pi * ln(20) / 5)); f = SR; amb[:f] = amb[:f] * np.linspace(0, 1, f) + amb[-f:] * np.linspace(1, 0, f); amb = amb[:-f]; a, b = int((L(7) - .2) * SR), int(L(17) * SR); bed = np.resize(amb, b - a) * .05; bed[:f] *= np.linspace(0, 1, f); bed[-f:] *= np.linspace(1, 0, f); F[a:b] += bed[:, None]
sf.write(f"{out}/sfx.wav", (nrm(F) * .8).astype("f4"), SR); print("audio", DUR, len(cu["cuts"]), "cuts")
