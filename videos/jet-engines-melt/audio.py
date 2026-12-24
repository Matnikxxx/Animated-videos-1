#!/usr/bin/env python3
"""Music and sound effects for the jet-engine video, all synthesised.
usage: audio.py timing.json cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[2])); out = sys.argv[3]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(31); Y = np.zeros((N, 2)); cuts = C["cuts"]; ev = {k: a for a, k in C["ev"]}
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 96 BPM, E minor, pulsing synth arpeggio over a slow rise; the last trick opens into G major
beat = 60 / 96; bar = 4 * beat; CH = [(40, (64, 67, 71, 74)), (36, (64, 67, 72, 76)), (43, (62, 67, 71, 74)), (38, (62, 66, 69, 74))]
def pluck(m, d=.5): u = S(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * u) / k * np.exp(-u * (4 + 3 * k)) for k in range(1, 8)) * np.minimum(1, u / .003)
def pad(m, d): u = S(d); return sum(np.sin(2 * np.pi * hz(m) * k * (1 + e) * u) / k ** 1.3 for k in (1, 2, 3) for e in (-.003, .003)) * np.minimum(1, u / .8) * np.minimum(1, (d - u) / .8)
def bass(m, d): u = S(d); return np.tanh(2 * np.sin(2 * np.pi * hz(m) * u) + .6 * np.sin(4 * np.pi * hz(m) * u)) * np.minimum(1, u / .005) * np.exp(-u / (d * .8)) * np.minimum(1, (d - u) / .02)
kick = (lambda u: np.sin(2 * np.pi * (46 * u + 8 * (1 - np.exp(-u / .025)))) * np.exp(-u / .13))(S(.4)); snap = filt(nz(.18), 1200, 8000) * np.exp(-S(.18) / .035); hat = filt(nz(.05), 7000) * np.exp(-S(.05) / .011)
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]; quiet = any(ev[q] - .4 < a + bar / 2 < ev[q] + 1.2 for q in ("drip", "t4")); up = a > ev["chime"]
    for m in ch[:3]: add(pad(m - 12, bar + .7), a, .024 + .01 * up, (m % 5 - 2) * .22)
    for i in range(16): add(pluck(ch[(i * 3 + k) % 4] + (12 if i % 8 == 7 else 0)), a + i * beat / 4, (.075 if i % 4 == 0 else .045) * (.5 if quiet else 1), .4 if i % 2 else -.4)
    if not quiet and k:
        for i, o in ((0, 0), (1.5, 0), (2, 12), (3, 7)): add(bass(r - 12 + o, beat * .9), a + i * beat, .16)
        for i in (0, 1.75, 2.5): add(kick, a + i * beat, .42)
        for i in (1, 3): add(snap, a + i * beat, .15)
        for i in range(8): add(hat, a + i * beat / 2, .05 if i % 2 else .03, .3)
    if up: [add(pluck(m, .9), a + i * beat, .09) for i, m in enumerate((83, 79, 81, 78))]
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .3) * np.clip((D - t) / 1.3, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects: every place has its own sound bed
def whoosh(d=.5): x = nz(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 1000) + u * filt(x, 1500, 6500))
wind = nrm(filt(rng.standard_normal(N), 60, 700)); roar = nrm(filt(rng.standard_normal(N) * (.75 + .25 * np.sin(2 * np.pi * 1.7 * t) * np.sin(2 * np.pi * .9 * t)), 40, 480)); crack = nrm(filt(rng.standard_normal(N) * (rng.random(N) > .9992), 700, 5000)); whine = nrm(np.sin(2 * np.pi * np.cumsum(620 + 25 * np.sin(2 * np.pi * .3 * t)) / SR) + .5 * np.sin(2 * np.pi * 1240.7 * t)); fur = nrm(filt(rng.standard_normal(N), 90, 320) + .02 * np.sin(2 * np.pi * 100 * t))
gate = lambda a, b: np.clip(np.minimum((t - a) / .15, (b - t) / .15), 0, 1)
for i, (a, k) in enumerate(cuts):
    b = cuts[i + 1][0] if i + 1 < len(cuts) else D; g = gate(a - .07, b + .07)
    if i: add(whoosh(), a - .22, .26, .3 if i % 2 else -.3)
    Y += (g * {"sky": wind * .16 + whine * .008, "hangar": wind * .05 + whine * .02, "fire": roar * .2 + crack * .09, "foundry": fur * .12 + crack * .05}[k])[:, None]
def ding(m, d=1.2): u = S(d); return sum(np.sin(2 * np.pi * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .45), (2.76, .3, .18), (5.4, .12, .08)))
def hiss(d): u = S(d); return filt(nz(d), 1200, 7500) * np.minimum(1, u / .03) * np.exp(-u / (d * .45))
def boom(): u = S(1.6); return np.sin(2 * np.pi * (38 * u + 9 * (1 - np.exp(-u / .06)))) * np.exp(-u / .5) + .4 * filt(nz(1.6), 60, 900) * np.exp(-u / .3)
def blob(): u = S(.3); return np.sin(2 * np.pi * np.cumsum(260 + 420 * np.exp(-((u - .1) / .05) ** 2)) / SR) * np.exp(-u / .08)
add(boom(), ev["ignite"], .5); [add(blob(), ev["drip"] + i * .27, .2, (i % 3 - 1) * .4) for i in range(6)]; add(whoosh(.9)[::-1], ev["rewind"], .4)
for i in (1, 2, 3, 4): add(ding(64 + (0, 3, 7, 11)[i - 1]), ev[f"t{i}"], .22); add(boom(), ev[f"t{i}"], .22)
add(hiss(1.6), ev["hiss"], .2); [add(hiss(.35), ev["jets"] + i * .16, .16, (i % 2) * .8 - .4) for i in range(6)]; add(ding(88, .8), ev["coin"], .2)
[add(filt(nz(.25), 300, 4500) * np.exp(-S(.25) / .04), ev["tear"] - .5 + a, .4, p) for a, p in ((0, -.4), (.22, .3), (.36, -.1), (.55, .4), (.7, 0))]; add(boom(), ev["tear"], .3)
[add(ding(m, 1.8), ev["chime"] + i * .09, .13, (i - 2) * .2) for i, m in enumerate((79, 83, 86, 91, 95))]; add(boom(), ev["end"], .25)
sf.write(f"{out}/sfx.wav", nrm(Y * np.clip((D - t) / .8, 0, 1)[:, None]) * .8, SR); print("audio", round(D, 2))
