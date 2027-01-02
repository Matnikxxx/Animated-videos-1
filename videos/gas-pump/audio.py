#!/usr/bin/env python3
"""Music and sounds for the gas-pump video, all synthesised.   usage: audio.py cues.json outdir -> music.wav, sfx.wav   (cues.json: CUTS, EV and END of scene.js)"""
import json, sys, os, numpy as np, soundfile as sf
SR = 44100; J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); D = J["end"]; N = int(D * SR); rng = np.random.default_rng(87); Y = np.zeros((N, 2)); TAU = 2 * np.pi; tt = np.arange(N) / SR
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
ev = lambda k: [a for a, q in J["ev"] if q == k]; CL = ev("click")
# ---- music: 88 BPM night drive in E minor. Electric piano chords, a round bass, soft rim clicks; it holds its breath when the hole is covered
beat = 60 / 88; bar = 4 * beat; CH = [(40, (59, 62, 66, 71)), (36, (59, 64, 67, 71)), (45, (57, 60, 64, 67)), (35, (57, 59, 63, 66))]
def ep(m, d=1.9): u = S(d); return (np.sin(TAU * hz(m) * u + 1.6 * np.exp(-u / .25) * np.sin(TAU * hz(m) * u)) + .18 * np.sin(TAU * hz(m) * 7 * u) * np.exp(-u / .05)) * np.exp(-u / .75) * (1 + .18 * np.sin(TAU * 4.4 * u)) * np.minimum(1, u / .004) * np.minimum(1, (d - u) / .1)
def bass(m, d): u = S(d); return np.tanh(1.5 * (np.sin(TAU * hz(m) * u) + .25 * np.sin(TAU * hz(m) * 2 * u))) * np.minimum(1, u / .01) * np.exp(-u / .6) * np.minimum(1, (d - u) / .05)
u = S(.3); kick = np.sin(TAU * (46 * u + 5 * (1 - np.exp(-u / .03)))) * np.exp(-u / .12); rimc = nrm(filt(nz(.08), 1300, 5000)) * np.exp(-S(.08) / .012); hat = filt(nz(.06), 6000, 13000) * np.exp(-S(.06) / .014)
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]
    for o, g in ((0, 1), (1.5, .55), (2.75, .45)): [add(nrm(ep(m)), a + (o + i * .02) * beat, .085 * g, (i - 1.5) * .25) for i, m in enumerate(ch)]
    for o, m, g in ((0, r, 1), (1.5, r, .6), (2, r + 7, .7), (3.25, r + 12, .5)): add(nrm(bass(m, beat)), a + o * beat, .26 * g)
    add(nrm(ep(ch[(k * 2) % 4] + 12, 1.2)), a + 3 * beat, .07, .4); add(nrm(ep(ch[(k * 2 + 1) % 4] + 12, 1.2)), a + 3.5 * beat, .06, -.4)
    for o in (0, 2.5): add(kick, a + o * beat, .4)
    for o in (1, 3): add(rimc, a + o * beat, .14, .2)
    for i in range(8): add(hat, a + i * beat / 2, .03 if i % 2 else .015, -.3)
mute = np.ones(N); hold0, hold1 = ev("glug")[0], CL[1]
for a, b, k in [(CL[0] - .25, CL[0] + .5, 0), (hold0, hold1 - .5, .35), (hold1 - .5, hold1 + .55, 0), (CL[2] - .15, CL[2] + .4, .05), (CL[3] - .1, CL[3] + .35, .05)]: mute = np.minimum(mute, 1 - (1 - k) * np.clip((tt - a) / .1, 0, 1) * np.clip((b - tt) / .15, 0, 1))
sf.write(f"{out}/music.wav", nrm(Y * (mute * np.minimum(1, tt / .05) * np.clip((D - tt) / .7, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects
def env(u, a, d, r): return np.minimum(1, u / a) * np.minimum(1, np.maximum(0, d - u) / r)
def flow(d): u = S(d); return nrm(filt(nz(d), 350, 2600) * (1 + .3 * filt(nz(d), 0, 9) / .02 * .02)) * env(u, .08, d, .1) + .12 * np.sin(TAU * 96 * u) * env(u, .08, d, .1)
def bubbles(d, n): x = np.zeros(int(d * SR)); [x.__setitem__(slice(i, i + len(b)), x[i:i + len(b)] + b[:len(x) - i]) for f, i in zip(rng.uniform(260, 900, n), np.sort(rng.integers(0, len(x) - 4000, n))) for b in [np.sin(TAU * np.cumsum(f * (1 + 5 * S(.07))) / SR) * np.exp(-S(.07) / .02) * rng.uniform(.3, 1)]]; return x
def whoosh(d=.6): x = nz(d); q = np.arange(len(x)) / len(x); return np.sin(np.pi * q) ** 2 * ((1 - q) * filt(x, 200, 1000) + q * filt(x, 1500, 7000))
def suck(d=.8): u = S(d); x = nz(d); q = u / d; return (q ** 1.6) * np.minimum(1, (d - u) / .03) * ((1 - q) * filt(x, 500, 1600) + q * filt(x, 1600, 6000))
def breath(d=1.1): u = S(d); x = filt(nz(d), 500, 2600); return x * (np.sin(np.pi * np.minimum(1, u / .5)) ** 2 * (u < .5) + .6 * np.sin(np.pi * np.clip((u - .55) / .5, 0, 1)) ** 2)
def click(): u = S(.35); return nrm(filt(nz(.35), 1400, 9000)) * (np.exp(-u / .006) + .7 * (u > .028) * np.exp(-np.maximum(0, u - .028) / .008)) + sum(np.sin(TAU * f * u) * np.exp(-u / q) * w for f, q, w in ((210, .05, .9), (1850, .03, .5), (3300, .02, .3)))
def snap(): u = S(.4); return np.sin(TAU * np.cumsum(520 * np.exp(-u / .05) + 110) / SR) * np.exp(-u / .09) + .5 * nrm(filt(nz(.4), 900, 5000)) * np.exp(-u / .01)
def slide(): u = S(.35); return nrm(filt(nz(.35), 2500, 9000)) * np.exp(-((u - .16) / .07) ** 2) + .5 * np.sin(TAU * 2600 * u) * np.exp(-np.maximum(0, u - .22) / .03) * (u > .22)
def creak(): u = S(1.3); return filt(np.sign(np.sin(TAU * np.cumsum(34 + 50 * u) / SR)) * np.sin(TAU * (300 + 160 * u) * u), 200, 1800) * np.sin(np.pi * u / 1.3) ** 1.2
def ratchet(): x = np.zeros(int(.5 * SR)); [x.__setitem__(slice(int(o * SR), int(o * SR) + len(c)), x[int(o * SR):int(o * SR) + len(c)] + c * g) for o, g in ((0, .5), (.09, .6), (.18, 1)) for c in [nrm(filt(nz(.05), 1800, 8000)) * np.exp(-S(.05) / .006)]]; return x
def pop(): u = S(.16); return np.sin(TAU * np.cumsum(420 + 700 * u / .16) / SR) * np.exp(-u / .045)
def ting(): u = S(1.4); return sum(np.sin(TAU * f * u) * np.exp(-u / q) * w for f, q, w in ((2350, .35, 1), (4120, .18, .5), (6600, .09, .3)))
def hit(): u = S(.6); return np.sin(TAU * (52 * u + 6 * (1 - np.exp(-u / .03)))) * np.exp(-u / .17)
def tick(): u = S(.1); return nrm(filt(nz(.1), 1500, 9000)) * np.exp(-u / .01)
def rise(d): u = S(d); return np.sin(TAU * np.cumsum(140 * 2 ** (u / d * 1.8)) / SR) * (u / d) ** 2 + .5 * nrm(filt(nz(d), 2000, 8000)) * (u / d) ** 3
c = [a for a, _ in J["cuts"]] + [D]; city = nrm(filt(rng.standard_normal(N), 60, 420)); Y += (city * .035)[:, None]
DRY = {5, 6, 13, 14, 15, 16, 30, 31, 32, 34, 36, 37}; runs = [nrm(flow(b - a + .06)) for a, b in zip(c, c[1:])]
for i, a in enumerate(c[:-1]):
    if i not in DRY: add(runs[i], a, .06)
F = dict(flow=(whoosh, .2), open=(whoosh, .3), tick=(tick, .2), rise=(lambda: rise(1.1), .14), click=(click, .8), click2=(click, .45), ratchet=(ratchet, .35), pop=(pop, .25), pour=(lambda: bubbles(1.3, 34), .25), spill=(lambda: bubbles(1.2, 26), .3), splash=(lambda: bubbles(1.0, 40) + whoosh(1.0), .25), whoosh=(whoosh, .28), ting=(ting, .2), suck=(suck, .28), breath=(breath, .3), glug=(lambda: bubbles(1.4, 22), .4), hit=(hit, .55), creak=(creak, .16), snap=(snap, .6), slide=(slide, .4))
for i, (a, k) in enumerate(J["ev"]): f, g = F[k]; add(nrm(f()), a, g, .3 * np.sin(i * 2.1))
add(nrm(rise(1.6)), CL[1] - 1.75, .16)
Y = np.tanh(1.1 * Y); sf.write(f"{out}/sfx.wav", np.clip(Y / max(1, np.abs(Y).max()) * .9, -1, 1), SR); print("audio", D, len(c) - 1, "cuts")
