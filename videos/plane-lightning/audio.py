#!/usr/bin/env python3
"""Music and sounds for the lightning video, all synthesised.   usage: audio.py cues.json outdir -> music.wav, sfx.wav   (cues.json: CUTS, EV and END of scene.js)"""
import json, sys, os, numpy as np, soundfile as sf
SR = 44100; J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); D = J["end"]; N = int(D * SR); rng = np.random.default_rng(787); Y = np.zeros((N, 2)); TAU = 2 * np.pi
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
ev = lambda k: [a for a, q in J["ev"] if q == k]; st = ev("strike"); BANG, START = st[1], st[2]; Q = ev("quiet")
# ---- music: B minor, 96 BPM. A glassy arpeggio like charge ticking over, a deep swell, strings; it stops for the strike and the coffee, then climbs to the twist
beat = .625; CH = [(35, (59, 62, 66, 71)), (31, (59, 62, 67, 71)), (38, (57, 62, 66, 69)), (33, (57, 61, 64, 69))]
def glass(m, d=1.1): u = S(d); return sum(np.sin(TAU * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .34), (2.01, .35, .2), (3.9, .18, .08), (6.3, .08, .04))) * np.minimum(1, u / .002)
def string(m, d, hi=1700): u = S(d); return filt(sum(2 * ((hz(m) * (1 + e) * u + m * .31) % 1) - 1 for e in (-.003, 0, .003)), 90, hi) * np.minimum(1, u / .3) * np.minimum(1, (d - u) / .3)
def sub(m, d): u = S(d); return np.tanh(1.6 * np.sin(TAU * hz(m) * u)) * np.minimum(1, u / .04) * np.minimum(1, (d - u) / .2)
u = S(.35); thump = np.sin(TAU * (48 * u + 5 * (1 - np.exp(-u / .03)))) * np.exp(-u / .12)
for k in range(int(D / (4 * beat)) + 1):
    a = k * 4 * beat; r, ch = CH[k % 4]; late = a > ev("charge")[0]
    add(nrm(sub(r, 4 * beat)), a, .20); [add(nrm(string(m, 4 * beat + .3, 2400 if late else 1500)), a, .045, (i - 1.5) * .3) for i, m in enumerate(ch)]
    for i in range(16): add(nrm(glass(ch[(i * 3 + k) % 4] + (12 if i % 8 in (3, 6) else 0))), a + i * beat / 4, .10 * (1 if i % 4 == 0 else .6), .5 * np.sin(i * 1.3))
    for i in (0, 1.5, 2.5) if late else (0, 2.5): add(thump, a + i * beat, .42)
tt = np.arange(N) / SR; mute = np.ones(N)
for a, b, k in [(BANG - .35, BANG + 1.0, .0), (Q[0], Q[0] + 1.6, .25), (Q[1], Q[1] + 1.9, .0), (START - .3, START + .5, .05)]: mute = np.minimum(mute, 1 - (1 - k) * np.clip((tt - a) / .08, 0, 1) * np.clip((b - tt) / .25, 0, 1))
sf.write(f"{out}/music.wav", nrm(Y * (mute * np.minimum(1, tt / .05) * np.clip((D - tt) / .7, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects
def crack(d=2.4): u = S(d); x = sum(nrm(filt(rng.standard_normal(len(u)), 700, 11000)) * np.exp(-np.maximum(0, u - o) / q) * (u >= o) * g for o, q, g in ((0, .018, 1), (.05, .03, .7), (.11, .05, .5))); return x + 1.1 * nrm(np.tanh(2 * np.sin(TAU * (34 * u + 8 * (1 - np.exp(-u / .05)))) * np.exp(-u / .5))) + .55 * nrm(filt(nz(d), 40, 260)) * np.exp(-u / .8) * np.minimum(1, u / .03)
def thunder(d=3.2): u = S(d); return nrm(filt(nz(d), 25, 170) * (np.exp(-((u - .5) / .4) ** 2) + .7 * np.exp(-((u - 1.3) / .5) ** 2) + .35 * np.exp(-((u - 2.2) / .5) ** 2)))
def arc(d): u = S(d); g = filt(nz(d), 0, 24); g = np.clip(g / g.std() + .5, 0, 2); return filt(np.sign(np.sin(TAU * 100 * u + 2 * np.sin(TAU * 37 * u))) * .4 + nz(d), 1200, 9500) * g * np.minimum(1, u / .01) * np.minimum(1, (d - u) / .08)
def engine(d, hi=420): u = S(d); return filt(nz(d), 60, hi) * (1 + .08 * np.sin(TAU * .7 * u)) * np.minimum(1, u / .03) * np.minimum(1, (d - u) / .03) + .2 * np.sin(TAU * 118 * u) * .6
def whoosh(d=.6): x = nz(d); q = np.arange(len(x)) / len(x); return np.sin(np.pi * q) ** 2 * ((1 - q) * filt(x, 200, 1000) + q * filt(x, 1500, 7000))
def rise(d): u = S(d); return np.sin(TAU * np.cumsum(180 * 2 ** (u / d * 2.2)) / SR) * (u / d) ** 2 + .6 * nrm(filt(nz(d), 2500, 9000)) * (u / d) ** 3
def hum(d): u = S(d); return (np.sin(TAU * 220 * u) + .6 * np.sin(TAU * 331 * u) + .4 * nrm(arc(d)) + .3 * np.sin(TAU * 1760 * u) * (.5 + .5 * np.sin(TAU * 9 * u))) * np.minimum(1, u / .5) * np.minimum(1, (d - u) / .2)
def peel(d=.9): u = S(d); return filt(nz(d), 900, 6000) * (.5 + .5 * np.sign(np.sin(TAU * np.cumsum(40 + 90 * u / d) / SR))) * np.sin(np.pi * u / d) ** .6
def pop(): u = S(.16); return np.sin(TAU * np.cumsum(420 + 700 * u / .16) / SR) * np.exp(-u / .045)
def ting(): u = S(1.4); return sum(np.sin(TAU * f * u) * np.exp(-u / q) * w for f, q, w in ((2350, .35, 1), (4120, .18, .5), (6600, .09, .3)))
def tick(): u = S(.25); return nrm(filt(nz(.25), 1500, 9000)) * np.exp(-u / .03) + .4 * np.sin(TAU * 70 * u) * np.exp(-u / .07)
c = [a for a, _ in J["cuts"]] + [D]; inside = [1, 3, 9, 11, 14, 21, 24, 25, 33, 34]
for i, (a, b) in enumerate(zip(c, c[1:])): add(nrm(engine(b - a + .04, 260 if i in inside else 900)), a, .075 if i in inside else .13)
F = dict(strike=(crack, .95), strike2=(crack, .6), thunder=(thunder, .4), zap=(lambda: arc(.9), .2), rush=(lambda: arc(1.5) + 2 * whoosh(1.5), .2), hum=(lambda: hum(1.9), .13), whoosh=(whoosh, .32), peel=(peel, .16), pop=(pop, .28), ting=(ting, .22), tick=(tick, .2), charge=(lambda: rise(4.3), .22))
for i, (a, k) in enumerate(J["ev"]):
    if k in F: f, g = F[k]; add(nrm(f()), a, g, .35 * np.sin(i * 2.1))
for a, d in ((BANG, 1.4), (START, 1.3)): add(nrm(rise(d)), a - d, .24)
Y = np.tanh(1.1 * Y); sf.write(f"{out}/sfx.wav", np.clip(Y / max(1, np.abs(Y).max()) * .9, -1, 1), SR); print("audio", D, len(c) - 1, "cuts")
