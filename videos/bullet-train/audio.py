#!/usr/bin/env python3
"""Music and sound effects for the bullet-train video, all synthesised.
usage: audio.py timing.json cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[2])); out = sys.argv[3]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(320); Y = np.zeros((N, 2)); cuts = C["cuts"]; ev = {k: a for a, k in C["ev"]}
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 126 BPM in A, a rolling train rhythm with a koto-like pluck in a pentatonic scale over warm chords
beat = 60 / 126; bar = 4 * beat; CH = [(45, (61, 64, 69)), (42, (61, 66, 69)), (38, (62, 66, 69)), (40, (59, 64, 68))]; PEN = [69, 71, 73, 76, 78, 81, 83, 85]; MEL = [0, 3, 4, 3, 5, 4, 3, 1, 2, 3, 5, 6, 5, 4, 3, 2]
def koto(m, d=.9): u = S(d); f = hz(m) * (1 + .012 * np.exp(-u / .03)); p = np.cumsum(f) / SR; return sum(np.sin(2 * np.pi * p * k) / k ** 1.1 * np.exp(-u * (3 + 2.2 * k)) for k in range(1, 9)) * np.minimum(1, u / .002)
def pad(m, d): u = S(d); return sum(np.sin(2 * np.pi * hz(m) * k * (1 + e) * u) / k ** 1.5 for k in (1, 2, 3, 4) for e in (-.004, .004)) * np.minimum(1, u / .5) * np.minimum(1, (d - u) / .5)
def bass(m, d): u = S(d); return np.tanh(1.8 * np.sin(2 * np.pi * hz(m) * u) + .5 * np.sin(4 * np.pi * hz(m) * u)) * np.minimum(1, u / .004) * np.exp(-u / (d * .7)) * np.minimum(1, (d - u) / .02)
kick = (lambda u: np.sin(2 * np.pi * (48 * u + 7 * (1 - np.exp(-u / .022)))) * np.exp(-u / .12))(S(.4)); clap = filt(nz(.2), 900, 7000) * np.exp(-S(.2) / .045); hat = filt(nz(.05), 7500) * np.exp(-S(.05) / .012); shk = filt(nz(.07), 4000, 9000) * np.sin(np.pi * S(.07) / .07)
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]; quiet = any(ev[q] - .3 < a + bar / 2 < ev[q] + 1.6 for q in ("boom", "sensor")); hero = a > ev["hero"] - bar / 2
    for m in ch: add(pad(m, bar + .5), a, .026 + .01 * hero, (m % 5 - 2) * .2)
    for i in range(8):
        if (i + k) % 3 or hero: add(koto(PEN[MEL[(i + 8 * (k % 2)) % 16] + (hero and i % 4 == 3)]), a + i * beat / 2, (.10 if i % 2 == 0 else .07) * (.4 if quiet else 1), .35 if i % 2 else -.35)
    if quiet: continue
    for i in range(16): add(shk, a + i * beat / 4, .07 if i % 4 in (0, 3) else .03, -.3)
    if k:
        for i, o in ((0, 0), (.75, 0), (1.5, 12), (2, 0), (2.75, 7), (3.5, 12)): add(bass(r - 12 + o, beat * .7), a + i * beat, .15)
        for i in range(4): add(kick, a + i * beat, .40)
        for i in (1, 3): add(clap, a + i * beat, .11)
        for i in range(4): add(hat, a + (i + .5) * beat, .06, .3)
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .2) * np.clip((D - t) / 1.3, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects: every place has its own sound bed
def whoosh(d=.5): x = nz(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 1000) + u * filt(x, 1500, 6500))
wind = nrm(filt(rng.standard_normal(N), 150, 1400) * (.8 + .2 * np.sin(2 * np.pi * .7 * t))); rail = nrm(filt(rng.standard_normal(N), 40, 260)); hum = nrm(sum(np.sin(2 * np.pi * f * t + i) / (i + 1) for i, f in enumerate((174, 349, 523)))); air = nrm(filt(rng.standard_normal(N), 300, 900)); sea = nrm(filt(rng.standard_normal(N), 200, 2500) * (.5 + .5 * np.sin(2 * np.pi * .13 * t)) ** 2)
clack = np.zeros(N); c1 = filt(nz(.09), 250, 2600) * np.exp(-S(.09) / .014)
for a in np.arange(0, D - .3, .42):
    for d, g in ((0, 1), (.07, .8)): i = int((a + d) * SR); clack[i:i + len(c1)] += c1 * g
clack = nrm(clack); gate = lambda a, b: np.clip(np.minimum((t - a) / .12, (b - t) / .12), 0, 1)
for i, (a, k) in enumerate(cuts):
    b = cuts[i + 1][0] if i + 1 < len(cuts) else D; g = gate(a - .06, b + .06)
    if i: add(whoosh(), a - .22, .24, .3 if i % 2 else -.3)
    still = ev["sensor"] - 3.2 < a < ev["sensor"] + 1; Y += (g * (sea * .16 if still else {"coast": wind * .13 + rail * .10 + hum * .012 + clack * .05, "coast-in": rail * .07 + hum * .010 + clack * .025, "tunnel": rail * .17 + air * .06, "map": air * .08}[k]))[:, None]
def ding(m, d=1.2): u = S(d); return sum(np.sin(2 * np.pi * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .45), (2.76, .3, .18), (5.4, .12, .08)))
def boom(d=1.8): u = S(d); return np.sin(2 * np.pi * (36 * u + 10 * (1 - np.exp(-u / .06)))) * np.exp(-u / (d * .3)) + .45 * filt(nz(d), 50, 900) * np.exp(-u / (d * .2))
def sweep(f0, f1, d): u = S(d); f = f0 * (f1 / f0) ** (u / d); p = np.cumsum(f) / SR; return (np.sin(2 * np.pi * p) + .4 * np.sin(4 * np.pi * p)) * np.sin(np.pi * np.minimum(1, u / d)) ** .6
def jet(d=2.6): u = S(d); return filt(nz(d), 90, 1500) * np.sin(np.pi * u / d) ** 2
add(jet(), ev["plane"] - .6, .5, .4); add(whoosh(1.4), ev["air"] - .4, .6); add(boom(), ev["one"], .35); add(sweep(280, 900, .9), ev["morph"] - .3, .10); add(ding(81), ev["morph"] + .55, .18)
add(boom(2.6), ev["boom"], .95); add(filt(nz(1.4), 100, 700) * np.exp(-S(1.4) / .4), ev["boom"] + .35, .3, .5); add(filt(nz(1.2), 100, 500) * np.sin(np.pi * S(1.2) / 1.2) ** 2, ev["soft"] - .2, .25)
[add(ding(m, .9), ev["motors"] + i * .08, .14, (i - 1.5) * .25) for i, m in enumerate((69, 73, 76, 81))]; add(sweep(90, 420, 1.6), ev["motors"], .10); add(jet(1.6), ev["pass"] - .5, .6); add(sweep(400, 1200, 1.2), ev["circle"] - .2, .05)
add(sweep(500, 260, .5), ev["side"] - .2, .10); add(filt(nz(.8), 900, 6000) * np.exp(-S(.8) / .25), ev["lean"], .2); add(ding(88, 1.4), ev["saved"], .2); add(sweep(700, 180, .9), ev["flip"] - .1, .14); [add(filt(nz(.05), 2500) * np.exp(-S(.05) / .01), ev["elec"] + a, .3, p) for a, p in zip(np.cumsum(rng.random(14) * .16), rng.random(14) * 1.2 - .6)]; add(sweep(200, 1400, 1.4), ev["elec"] - .2, .07)
[add(np.sign(np.sin(2 * np.pi * 1320 * S(.09))) * .4, ev["sensor"] + .15 + i * .2, .10) for i in range(7)]; add(sweep(500, 45, .8), ev["cut"] - .05, .25); add(boom(3.2), ev["big"] - .25, .8)
[add(ding(m, 1.8), ev["hero"] + i * .07, .10, (i - 2) * .2) for i, m in enumerate((73, 76, 81, 85, 88))]; add(boom(), ev["end"], .3)
sf.write(f"{out}/sfx.wav", nrm(Y * np.clip((D - t) / .8, 0, 1)[:, None]) * .8, SR); print("audio", round(D, 2))
