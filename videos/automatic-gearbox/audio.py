#!/usr/bin/env python3
"""Music and sound effects for the gearbox video, all synthesised.
usage: audio.py timing.json cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; tm = json.load(open(sys.argv[1])); C = json.load(open(sys.argv[2])); out = sys.argv[3]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(8); Y = np.zeros((N, 2)); cuts = C["cuts"]; ev = {k: a for a, k in C["ev"]}
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 104 BPM night-drive groove in D minor (Dm9 Bbmaj7 F C), round bass, soft keys, light drums
beat = 60 / 104; bar = beat * 4; CH = [(38, [57, 60, 64, 65]), (34, [57, 58, 62, 65]), (41, [57, 60, 64, 67]), (36, [55, 60, 62, 64])]
def ep(m, d): u = S(d); return (np.sin(2 * np.pi * hz(m) * u + 1.1 * np.exp(-u / .25) * np.sin(2 * np.pi * hz(m) * 2 * u)) + .12 * np.sin(2 * np.pi * hz(m) * 7 * u) * np.exp(-u / .05)) * np.exp(-u / .7) * np.minimum(1, u / .005)
def bass(m, d): u = S(d); return np.tanh(1.6 * (np.sin(2 * np.pi * hz(m) * u) + .35 * np.sin(4 * np.pi * hz(m) * u))) * np.minimum(1, u / .006) * np.minimum(1, (d - u) / .04)
def pad(m, d): u = S(d); return sum(np.sin(2 * np.pi * hz(m) * k * (1 + e) * u) / k for k in (1, 2, 3) for e in (-.002, .002)) * np.minimum(1, u / .7) * np.minimum(1, (d - u) / .7)
kick = (lambda u: np.sin(2 * np.pi * (48 * u + 7 * (1 - np.exp(-u / .03)))) * np.exp(-u / .12))(S(.35)); sn = filt(rng.standard_normal(int(.2 * SR)), 900, 7000) * np.exp(-S(.2) / .05); hat = filt(rng.standard_normal(int(.06 * SR)), 7500) * np.exp(-S(.06) / .014)
brk = [c[0] for c in cuts if 44 < c[0] < 47][0]
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]; full = not (brk - .2 < a < brk + bar) and a > .1
    for m in ch: add(pad(m, bar + .5), a, .022, (m % 5 - 2) * .2)
    for s, g in ((0, 1), (1.5, .7), (2.5, .85)):
        for i, m in enumerate(ch): add(ep(m, 1.1), a + (s + i * .012) * beat, .05 * g, .35 if i % 2 else -.35)
    if full:
        for s, d, o in ((0, .9, 0), (1.5, .4, 0), (2, .4, 12), (2.75, .3, 0), (3.5, .4, 7)): add(bass(r + o, d * beat), a + s * beat, .17)
        for s in (0, 1.75, 2): add(kick, a + s * beat, .42)
        for s in (1, 3): add(sn, a + s * beat, .16)
        for s in range(8): add(hat, a + (s + (.12 if s % 2 else 0)) * beat / 2, .07 if s % 2 else .045, .3)
    if k % 2: [add(ep(m + 12, .8), a + (2 + i * .5) * beat, .035, .5) for i, m in enumerate(ch[::-1][:3])]
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .3) * np.clip((D - t) / 1.3, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects
nz = lambda d: rng.standard_normal(int(d * SR))
def whoosh(d=.5): x = nz(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 1000) + u * filt(x, 1500, 6500))
def clunk(f=110): u = S(.4); return np.sin(2 * np.pi * (f * u + 3 * (1 - np.exp(-u / .01)))) * np.exp(-u / .07) + .5 * np.sin(2 * np.pi * f * 7.3 * u) * np.exp(-u / .03) + .4 * filt(nz(.4), 1500, 6000) * np.exp(-u / .012)
def ding(m): u = S(1.1); return sum(np.sin(2 * np.pi * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .4), (2.76, .3, .18), (5.4, .12, .08)))
def engine(d, f0, f1): u = S(d); p = np.cumsum(f0 + (f1 - f0) * (u / d) ** .8) / SR; return filt(sum(np.sin(2 * np.pi * p * k + k) * w for k, w in ((1, 1), (2, .8), (3, .5), (4.5, .4), (6, .25))) + .25 * nz(d), 45, 900) * np.minimum(1, u / .15) * np.minimum(1, (d - u) / .2)
liquid = nrm(filt(rng.standard_normal(N) * (.6 + .4 * np.sin(2 * np.pi * 2.3 * t) * np.sin(2 * np.pi * 3.7 * t)), 180, 900)); hum = nrm(np.sin(2 * np.pi * 86 * t) + .5 * np.sin(2 * np.pi * 172 * t) + .2 * np.sin(2 * np.pi * 688 * t)); E_ = [c[0] for c in cuts] + [D]
gate = lambda a, b: np.clip(np.minimum((t - a) / .15, (b - t) / .15), 0, 1)
for i, (a, k) in enumerate(cuts):
    b = E_[i + 1]
    if i: add(whoosh(), a - .22, .3, .3 if i % 2 else -.3)
    if k == "street": hold = i in (9,); add(nrm(engine(b - a, 42 if hold else 60, 42 if hold else 105)), a, .2)
    else: Y += (hum * gate(a, b) * .045)[:, None]
Y += (liquid * gate(E_[5], E_[13]) * .11)[:, None]
for a, b, r in ((E_[15], E_[22], 11), (E_[23], E_[24], 13), (E_[31], D - .4, 12)):
    n = 0
    while a + n / r < b: add(clunk(900)[:2500] * .5, a + n / r, .035, .2); n += 1
for k in ("grab0", "lock", "slide1", "slide2", "held", "one", "held2", "hold", "let", "lets", "grabs", "still"): add(clunk(95 if k in ("lock", "grabs", "grab0", "still") else 130), ev[k], .5)
for i, k in enumerate(("sun", "planet", "ring")): add(ding(74 + i * 3), ev[k] - .08, .13)
for k, n, st in (("four", 4, .13), ("five", 5, .13), ("eight", 8, 1 / 6)): [add(ding(69 + j * 2), ev[k] + j * st, .08) for j in range(n)]
def hiss(d): u = S(d); return filt(nz(d), 1200, 7000) * np.minimum(1, u / .02) * np.exp(-u / (d * .4))
for k in ("squeeze", "valve", "send", "hits"): add(hiss(.6), ev[k] - .05, .16)
u = S(.9); [add(np.sin(2 * np.pi * 980 * S(.16)) * np.minimum(1, S(.16) / .01) * np.minimum(1, (.16 - S(.16)) / .02), E_[22] + .15 + j * .34, .07) for j in range(4)]  # reversing beeps
sf.write(f"{out}/sfx.wav", nrm(Y) * .8, SR); print("audio", round(D, 2))
