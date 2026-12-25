#!/usr/bin/env python3
"""Music and sound effects for the smartphone video, all synthesised.
usage: audio.py timing.json cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[2])); out = sys.argv[3]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(19); Y = np.zeros((N, 2)); cuts = C["cuts"]; ev = {k: a for a, k in C["ev"]}; TAU = 2 * np.pi
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 104 BPM in E minor; soft electric keys, a glassy arpeggio and a half-time beat
beat = 60 / 104; bar = 4 * beat; CH = [(40, (59, 64, 67, 74)), (36, (60, 64, 67, 71)), (43, (59, 62, 67, 74)), (38, (57, 62, 66, 69))]; ARP = [0, 2, 1, 3, 2, 3, 1, 2]
def keys(m, d): u = S(d); return np.sin(TAU * hz(m) * u + 1.3 * np.exp(-u / .5) * np.sin(TAU * hz(m) * u)) * np.exp(-u / 1.1) * np.minimum(1, u / .006) * np.minimum(1, (d - u) / .1) * (1 + .15 * np.sin(TAU * 4.6 * u))
def glass(m, d=.7): u = S(d); return sum(np.sin(TAU * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .3), (3.0, .25, .10), (6.2, .10, .04)))
def bass(m, d): u = S(d); return np.tanh(2 * np.sin(TAU * hz(m) * u)) * np.minimum(1, u / .006) * np.minimum(1, (d - u) / .05) * np.exp(-u / 1.4)
u4 = S(.4); kick = np.sin(TAU * (45 * u4 + 6 * (1 - np.exp(-u4 / .025)))) * np.exp(-u4 / .13); snap = filt(nz(.22), 1200, 6500) * np.exp(-S(.22) / .05); hat = filt(nz(.05), 8000) * np.exp(-S(.05) / .010)
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]; hero = a > ev["hero"] - bar / 2; dark = ev["off"] - .3 < a + bar / 2 < ev["off"] + 1.6
    for m in ch: add(keys(m, bar), a, .07, (m % 3 - 1) * .3)
    if dark: continue
    for i in range(16 if hero else 8): add(glass(ch[ARP[i % 8]] + 12), a + i * beat / (4 if hero else 2), .07 if i % 2 == 0 else .045, .5 if i % 2 else -.5)
    if k:
        for i, d in ((0, 1.4), (1.5, .45), (2.5, 1.2)): add(bass(r, beat * d), a + i * beat, .15)
        for i in (0, 1.5, 2.5) if k % 2 else (0, 2.5): add(kick, a + i * beat, .42)
        add(snap, a + 2 * beat, .15)
        for i in range(8): add(hat, a + (i + .08 * (i % 2)) * beat / 2, .05 if i % 2 else .025, .3)
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .2) * np.clip((D - t) / 1.3, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects
def whoosh(d=.5): x = nz(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 1000) + u * filt(x, 1500, 6500))
def ding(m, d=1.2): u = S(d); return sum(np.sin(TAU * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .45), (2.76, .3, .18), (5.4, .12, .08)))
def boom(d=1.8): u = S(d); return np.sin(TAU * (36 * u + 10 * (1 - np.exp(-u / .06)))) * np.exp(-u / (d * .3)) + .45 * filt(nz(d), 50, 900) * np.exp(-u / (d * .2))
def sweep(f0, f1, d): u = S(d); f = f0 * (f1 / f0) ** (u / d); p = np.cumsum(f) / SR; return (np.sin(TAU * p) + .4 * np.sin(2 * TAU * p)) * np.sin(np.pi * np.minimum(1, u / d)) ** .6
click = lambda: filt(nz(.05), 2500) * np.exp(-S(.05) / .008); snd = lambda d, lo, hi: filt(nz(d), lo, hi)
bed = dict(roof=nrm(filt(rng.standard_normal(N), 180, 1300) * (.8 + .2 * np.sin(TAU * .3 * t))) * .09, lab=nrm(sum(np.sin(TAU * f * t + i) / (i + 1) for i, f in enumerate((82.4, 123.5, 247, 370)))) * .035, space=nrm(filt(rng.standard_normal(N), 30, 220)) * .10)
gate = lambda a, b: np.clip(np.minimum((t - a) / .12, (b - t) / .12), 0, 1)
for i, (a, k) in enumerate(cuts):
    b = cuts[i + 1][0] if i + 1 < len(cuts) else D; Y += (gate(a - .06, b + .06) * bed["space" if k == "space" else "roof" if k in ("roof", "heat", "map", "fing") else "lab"])[:, None]
    if i: add(whoosh(), a - .22, .24, .3 if i % 2 else -.3)
add(boom(), ev["num"], .5); add(sweep(180, 900, .9), ev["open"] - .1, .12); [add(click(), ev["open"] + .1 + i * .09, .5, (i - 4) * .15) for i in range(8)]
add(ding(76, .8), ev["touch"], .16); [add(ding(m, .9), ev["lock"] + .4 + i * .09, .16) for i, m in enumerate((81, 88))]; add(sweep(200, 1600, 1.3), ev["zoom"], .10); add(sweep(700, 60, 1.2), ev["off"], .2)
[add(ding(rng.choice([71, 74, 76, 79, 83]), .4), ev["ions"] + i * .16, .05, rng.random() * 1.4 - .7) for i in range(22)]; add(sweep(90, 500, 1.2), ev["elec"], .10); add(click(), ev["plug"] + .3, .8); [add(ding(m, .9), ev["plug"] + .4 + i * .11, .15) for i, m in enumerate((67, 74))]
add(boom(1.2), ev["chip"], .4); [add(click(), ev["flip"] + i * .055, .30, rng.random() * 1.4 - .7) for i in range(44)]; add(snd(2.2, 200, 2400) * np.sin(np.pi * S(2.2) / 2.2), ev["heat"], .06)
w = snd(1.2, 200, 2600) * (1 + .5 * np.sin(TAU * 21 * S(1.2))) * np.minimum(1, (1.2 - S(1.2)) / .1); add(w, ev["fan"], .10); add(sweep(700, 90, .7), ev["drop"], .16); add(whoosh(.6), ev["turn"], .5); add(sweep(220, 330, 1.4), ev["grav"], .09); [add(ding(64 + 5 * (i % 2), .5), ev["grav"] + .2 + i * .22, .08) for i in range(6)]
hum = np.sin(TAU * 110 * S(3)) * (1 + np.sin(TAU * 7 * S(3))) * np.sin(np.pi * S(3) / 3); add(hum, ev["mag"], .06); [add(ding(88 + 3 * (i % 4), .7), ev["sat"] + i * .28, .07, (i % 4 - 1.5) * .5) for i in range(12)]; [add(np.sin(TAU * 1500 * S(.07)), ev["ping"] + i * .25, .06) for i in range(5)]; [add(ding(84 + i * 2, .5), ev["late"] + .3 + i * .21, .10, (i - 1.5) * .4) for i in range(4)]; add(ding(91, 1.4), ev["here"], .2)
[add(ding(m, 1.8), ev["hero"] + i * .07, .10, (i - 2) * .2) for i, m in enumerate((64, 71, 76, 79, 83))]; add(sweep(900, 200, .5), ev["snap"] - .1, .12); add(click(), ev["snap"] + .35, 1.); add(boom(1.4), ev["snap"] + .35, .6); add(ding(88, 1.6), ev["end"], .2)
sf.write(f"{out}/sfx.wav", nrm(Y * np.clip((D - t) / .8, 0, 1)[:, None]) * .8, SR); print("audio", round(D, 2))
