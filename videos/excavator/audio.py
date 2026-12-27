#!/usr/bin/env python3
"""Music and sound effects for the excavator video, all synthesised.
usage: audio.py timing.json cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[2])); out = sys.argv[3]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(61); Y = np.zeros((N, 2)); cuts = C["cuts"]; ev = {k: a for a, k in C["ev"]}; TAU = 2 * np.pi
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 100 BPM funk in D minor: clavinet, slap bass, a clanking pipe for a cowbell and a brass stab on the big numbers
beat = 60 / 100; bar = 4 * beat; CH = [(38, (62, 65, 69, 72)), (38, (62, 65, 67, 72)), (43, (62, 65, 71, 74)), (41, (60, 65, 69, 72))]
def clav(m, d=.16): u = S(d); return filt(np.sign(np.sin(TAU * hz(m) * u)) * .5 + np.sin(TAU * hz(m) * 2 * u), 350, 3200) * np.exp(-u / .06) * np.minimum(1, u / .002)
def slap(m, d): u = S(d); return np.tanh(2.6 * np.sin(TAU * hz(m) * u + 1.8 * np.exp(-u / .04) * np.sin(TAU * hz(m) * 2 * u))) * np.exp(-u / .35) * np.minimum(1, u / .003) * np.minimum(1, (d - u) / .02)
def brass(m, d=.55): u = S(d); return filt(sum(np.sin(TAU * hz(m) * (1 + e) * k * u) / k for k in range(1, 9) for e in (-.003, .004)), 150, 2600) * np.minimum(1, u / .03) * np.minimum(1, (d - u) / .12)
u4 = S(.35); kick = np.sin(TAU * (48 * u4 + 7 * (1 - np.exp(-u4 / .02)))) * np.exp(-u4 / .1); snap = filt(nz(.2), 900, 7000) * np.exp(-S(.2) / .05); hat = filt(nz(.05), 8000) * np.exp(-S(.05) / .010); pipe = sum(np.sin(TAU * f * S(.25)) * np.exp(-S(.25) / .05) for f in (820, 1310, 2170))
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]; big = any(ev[n] - bar / 2 < a + bar / 2 < ev[n] + bar for n in ("tonne", "herd", "giant", "end")); quiet = ev["tip"] - .5 < a + bar / 2 < ev["block"]
    for i in (0, 3, 4, 6, 7, 10, 11, 14): [add(clav(m), a + i * beat / 4, .10 if i % 4 else .07, (n - 1) * .35) for n, m in enumerate(ch[:3])]
    if quiet: continue
    for i, d, o in ((0, .6, 0), (1.5, .2, 12), (1.75, .2, 10), (2.5, .5, 0), (3.5, .25, 7)): add(slap(r + o, beat * d), a + i * beat, .30)
    for i in ((0, 1.75, 2.5) if k % 2 else (0, 2.5, 3.25)): add(kick, a + i * beat, .48)
    for i in (1, 3): add(snap, a + i * beat, .20)
    for i in range(16): add(hat, a + i * beat / 4, .05 if i % 4 == 2 else .02, .3)
    for i in (.75, 2.25): add(pipe, a + i * beat, .035, -.5)
    if big: [add(brass(m), a + q * beat, .05, (n - 1.5) * .3) for q in (0, 1.5) for n, m in enumerate(ch)]
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .2) * np.clip((D - t) / 1.3, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects
def whoosh(d=.5): x = nz(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 1000) + u * filt(x, 1500, 6500))
def ding(m, d=1.2): u = S(d); return sum(np.sin(TAU * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .45), (2.76, .3, .18), (5.4, .12, .08)))
def boom(d=1.8): u = S(d); return np.sin(TAU * (36 * u + 10 * (1 - np.exp(-u / .06)))) * np.exp(-u / (d * .3)) + .45 * filt(nz(d), 50, 900) * np.exp(-u / (d * .2))
def sweep(f0, f1, d): u = S(d); f = f0 * (f1 / f0) ** (u / d); p = np.cumsum(f) / SR; return (np.sin(TAU * p) + .4 * np.sin(2 * TAU * p)) * np.sin(np.pi * np.minimum(1, u / d)) ** .6
click = lambda: filt(nz(.05), 2500) * np.exp(-S(.05) / .008); snd = lambda d, lo, hi: filt(nz(d), lo, hi)
bed = nrm(filt(rng.standard_normal(N), 150, 1100) * (.8 + .2 * np.sin(TAU * .25 * t))) * .05 + nrm(np.tanh(2 * np.sin(TAU * 38 * t + .7 * np.sin(TAU * 19 * t))) + .5 * filt(rng.standard_normal(N), 60, 300)) * .045
Y += bed[:, None]
def clank(d=.7): u = S(d); return sum(np.sin(TAU * f * u) * np.exp(-u / q) for f, q in ((310, .18), (742, .12), (1390, .07), (2210, .04)))
def hiss(d, lo=1500, hi=7000): u = S(d); return filt(nz(d), lo, hi) * np.minimum(1, u / .04) * np.minimum(1, (d - u) / .25)
def whine(f0, f1, d): u = S(d); f = np.linspace(f0, f1, len(u)); p = np.cumsum(f) / SR; return (np.sin(TAU * p) + .35 * np.sin(TAU * 2.01 * p)) * np.minimum(1, u / .1) * np.minimum(1, (d - u) / .2)
def rev(d): u = S(d); f = np.interp(u, [0, .4, d], [30, 62, 55]); p = np.cumsum(f) / SR; return np.tanh(3 * np.sin(TAU * p) + np.sin(TAU * p * 2)) * np.minimum(1, u / .1) * np.minimum(1, (d - u) / .4)
for i, (a, k) in enumerate(cuts):
    if i: add(whoosh(.42), a - .2, .20, .3 if i % 2 else -.3)
add(rev(3.4), ev["lift"], .10); add(whine(260, 420, 1.6), ev["lift"], .03); [add(ding(m, .8), ev["cars"] + i * .12, .12) for i, m in enumerate((74, 81))]; add(boom(), ev["oil"], .45); add(whine(300, 520, 1.5), ev["ram"], .05); add(hiss(1.2), ev["ram"], .05)
add(sweep(900, 160, .5), ev["air"] - .1, .16); add(hiss(.5, 800, 5000), ev["air"], .12); add(sweep(200, 380, .35), ev["air"] + .4, .10); add(boom(1.2), ev["thud"], .7); add(clank(), ev["thud"], .25)
add(hiss(3.6, 900, 6000), ev["spray"], .16); add(clank(.4), ev["small"] - .3, .12); add(whine(180, 240, 1.4), ev["small"], .04); add(whine(120, 210, 1.5), ev["tonne"], .10); add(boom(1.4), ev["tonne"] + 1.0, .5); add(ding(86, 1.2), ev["tonne"] + 1.0, .16)
add(rev(2.4), ev["engine"], .22); [add(click(), ev["pump"] + i * .062, .20, (i % 9 - 4) * .15) for i in range(66)]; add(whine(360, 700, 4), ev["pump"], .035); add(whine(200, 1100, 2.2), ev["press"], .05); [add(click(), ev["press"] + i * .07, .16) for i in range(26)]; add(ding(79, 1.), ev["press"] + 2.1, .18)
add(click(), ev["joy"] + .1, .8); add(clank(.4), ev["valve"] + .2, .28); add(hiss(1.6), ev["rush"], .16); add(whine(150, 300, 1.6), ev["rush"], .06); add(ding(83, 1.2), ev["cd"] + .3, .16); add(boom(), ev["forty"], .55); add(whine(120, 260, 2.4), ev["herd"] - .4, .09)
def trumpet(d=1.1): u = S(d); f = np.interp(u, [0, .15, .6, d], [330, 620, 560, 380]) * (1 + .03 * np.sin(TAU * 26 * u)); p = np.cumsum(f) / SR; return filt(np.tanh(3 * np.sin(TAU * p)) + .3 * nz(d)[:len(u)], 300, 3000) * np.sin(np.pi * u / d) ** .5
add(trumpet(), ev["herd"] + 1.5, .10, -.3); add(trumpet(.8), ev["herd"] + 2.1, .07, .4); add(rev(1.6), ev["strain"] - .4, .2); add(clank(), ev["strain"] + .3, .15); add(sweep(500, 180, .7), ev["lever"], .14); add(whine(240, 460, 1.8), ev["swing"] - .3, .05); add(whoosh(1.0), ev["swing"], .35)
add(clank(1.2), ev["tip"], .3); add(sweep(420, 90, .9), ev["tip"] - .1, .16); add(boom(1.6), ev["tip"] + .7, .5); add(clank(), ev["block"], .4); add(boom(1.2), ev["block"], .7); add(rev(4.5), ev["giant"] - 1, .22); add(boom(2.4), ev["giant"], .7); [add(snd(.25, 80, 700) * np.exp(-S(.25) / .07), ev["bite"] + .3 + rng.random() * 1.4, .25, rng.random() - .5) for i in range(22)]; add(boom(2.2), ev["end"], .6); add(ding(74, 2), ev["end"], .16)
sf.write(f"{out}/sfx.wav", nrm(Y * np.clip((D - t) / .8, 0, 1)[:, None]) * .8, SR); print("audio", round(D, 2))
