#!/usr/bin/env python3
"""Music and sound effects for the heart video, all synthesised. usage: audio.py cues.json outdir   (cues: window.CUTS, EV, END; every heartbeat you see is a cue)"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[1])); out = sys.argv[2]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(5); Y = np.zeros((N, 2)); TAU = 2 * np.pi
S = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); nz = lambda d: rng.standard_normal(int(d * SR)); nrm = lambda x: x / (np.abs(x).max() + 1e-9)
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
def add(b, a, g=1., pan=0.):
    i = int(a * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: warm, curious pulse in A minor / C at 92 BPM with a soft bell line
b = 60 / 92; bar = 4 * b; CH = [(45, [57, 60, 64, 71]), (41, [57, 60, 65, 69]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 69])]
def pad(m, d): u = S(d); return sum(np.sin(TAU * hz(m) * k * (1 + e) * u) / k ** 1.4 for k in (1, 2, 3) for e in (-.002, .002)) * np.minimum(1, u / .7) * np.clip((d - u) / .7, 0, 1)
def bell(m, d=1.4): u = S(d); return (np.sin(TAU * hz(m) * u) + .3 * np.sin(TAU * 3 * hz(m) * u) * np.exp(-u / .12)) * np.exp(-u / .45) * np.minimum(1, u / .004)
def bass(m, d): u = S(d); return np.tanh(1.5 * (np.sin(TAU * hz(m) * u) + .3 * np.sin(2 * TAU * hz(m) * u))) * np.minimum(1, u / .008) * np.clip((d - u) / .05, 0, 1)
hat = filt(nz(.05), 7500) * np.exp(-S(.05) / .012); clap = filt(nz(.15), 900, 7000) * np.exp(-S(.15) / .035)
for k in range(int(D / bar) + 1):
    a = k * bar; r, c = CH[k % 4]; busy = 2 <= k % 8
    for m in c: add(pad(m, bar + .6), a, .03, (m % 3 - 1) * .3)
    for s, m in ((0, c[0]), (.5, c[2]), (1, c[3]), (1.5, c[2]), (2, c[1]), (2.5, c[3]), (3, c[2]), (3.5, c[1])): add(bell(m + 12), a + s * b, .05, .35 if s % 1 else -.35)
    for s, d, o in ((0, .9, 0), (1.5, .4, 0), (2, .9, 7), (3.5, .4, 12)): add(bass(r + o, d * b), a + s * b, .16)
    if busy:
        for s in (1, 3): add(clap, a + s * b, .10)
        for s in range(8): add(hat, a + s * b / 2, .06 if s % 2 else .03, .2)
sf.write(f"{out}/music.wav", nrm(Y * (np.clip(t / .3, 0, 1) * np.clip((D - t) / 1.2, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects
def thump(f0, d=.42): u = S(d); return np.sin(TAU * np.cumsum(f0 + 55 * np.exp(-u / .025)) / SR) * np.exp(-u / .085) * np.minimum(1, u / .004) + .35 * filt(nz(d), 60, 380) * np.exp(-u / .05)
def snap(): u = S(.35); return filt(nz(.35), 700, 6000) * np.exp(-u / .012) + .9 * thump(62, .35)[:len(u)]
def flow(d=1.3): u = S(d); return filt(nz(d) * (.6 + .4 * np.sin(TAU * 9 * u) * np.sin(TAU * 5.3 * u)), 180, 1300) * np.sin(np.pi * u / d) ** 1.2
def air(d=1.6): u = S(d); return filt(nz(d), 700, 5200) * np.sin(np.pi * u / d) ** 2
def squash(): u = S(.9); return filt(nz(.9), 90, 700) * np.sin(np.pi * u / .9) ** 2 + .5 * np.sin(TAU * np.cumsum(60 + 40 * u) / SR) * np.sin(np.pi * u / .9)
def spark(): u = S(.7); return filt(np.sign(np.sin(TAU * 58 * u)) * (rng.random(len(u)) > .4) + .5 * nz(.7), 1200, 9000) * np.exp(-u / .16) + .4 * np.sin(TAU * np.cumsum(600 + 2200 * u) / SR) * np.exp(-u / .2)
def ding(): return bell(81, 1.4) + .7 * bell(88, 1.4)
def whoosh(d=.5): x = nz(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 1000) + u * filt(x, 1500, 6500))
F = dict(lub=(lambda: thump(52), .55), dub=(lambda: thump(74, .32), .38), snap=(snap, .5), squeeze=(squash, .6), flow=(flow, .5), air=(air, .4), ding=(ding, .22), spark=(spark, .32))
for a, k in C["ev"]: f, g = F[k]; add(nrm(f()), a, g)
for i, c in enumerate(C["cuts"][1:]): add(whoosh(), c[0] - .22, .22, .3 if i % 2 else -.3)
Y += (filt(rng.standard_normal(N), 150, 900) * .010)[:, None]; sf.write(f"{out}/sfx.wav", np.clip(Y, -1, 1) * .9, SR); print("audio", round(D, 2))
