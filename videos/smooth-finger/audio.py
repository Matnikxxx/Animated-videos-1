#!/usr/bin/env python3
"""Music and sounds for "one smooth finger", all synthesised.   usage: audio.py timing.json outdir -> music.wav, sfx.wav"""
import json, re, sys, os, numpy as np, soundfile as sf
SR = 44100; J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); D = 59.4; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(83); Y = np.zeros((N, 2)); TAU = 2 * np.pi
def Wt(l, w): return next(x["s"] for x in J["words"] if x["line"] == l and re.sub("[^a-z]", "", x["w"].lower()) == w)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scene.js")).read(); cuts = [float(x) for x in re.findall(r"^  \[([\d.]+), \(k, l, t\)", src[src.index("const SH = ["):], re.M)]
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 92 BPM, curious marimba and plucked bass in A minor; it thins out for the cut, and turns to major for the ending
beat = 60 / 92; bar = 4 * beat
def marimba(m, d=.9): u = S(d); return (np.sin(TAU * hz(m) * u) * np.exp(-u / .28) + .35 * np.sin(TAU * hz(m) * 3.93 * u) * np.exp(-u / .05) + .1 * np.sin(TAU * hz(m) * 9.2 * u) * np.exp(-u / .02)) * np.minimum(1, u / .002)
def bass(m, d=.6): u = S(d); return np.tanh(1.6 * (np.sin(TAU * hz(m) * u) + .3 * np.sin(TAU * hz(m) * 2 * u) * np.exp(-u / .08))) * np.exp(-u / .3) * np.minimum(1, u / .004)
def pad(ch, d): u = S(d); return filt(sum(np.sin(TAU * hz(m) * (1 + e) * u + m) / k for m in ch for k, e in ((1, 0), (1, .003), (2, -.002))), 120, 1400) * np.minimum(1, u / .7) * np.minimum(1, (d - u) / .7)
shk = filt(nz(.06), 6000) * np.exp(-S(.06) / .014); tick = filt(nz(.04), 2200, 5200) * np.exp(-S(.04) / .008); u4 = S(.3); kick = np.sin(TAU * (50 * u4 + 5 * (1 - np.exp(-u4 / .02)))) * np.exp(-u4 / .09)
MIN = [(45, (57, 60, 64, 69)), (41, (57, 60, 65, 69)), (48, (55, 60, 64, 67)), (43, (55, 59, 62, 67))]; MAJ = [(45, (57, 61, 64, 69)), (42, (57, 61, 66, 69)), (38, (57, 62, 66, 69)), (40, (56, 59, 64, 68))]; RUN = [0, 2, 1, 3, 2, 1, 3, 2]; night, cutn, late = Wt(7, "remember") - .1, Wt(8, "under"), Wt(11, "so") - .1
for k in range(int(D / bar) + 1):
    a = k * bar; dark = night - bar / 2 < a + bar / 2 < Wt(9, "doctors"); r, ch = (MAJ if a > late - bar / 2 else MIN)[k % 4]; add(pad(ch[:3], bar + .7), a, .055 if not dark else .08)
    for i in range(8):
        if dark and i % 4: continue
        add(marimba(ch[RUN[(i + k) % 8]] + (12 if i in (3, 6) else 0)), a + i * beat / 2 + (.012 if i % 2 else 0), .16 if i % 2 == 0 else .11, (i % 3 - 1) * .4)
    if dark: continue
    for i, o in ((0, 0), (1.5, 0), (2, 7), (3.5, 12 if k % 2 else 5)): add(bass(r - 12 + o), a + i * beat, .26)
    for i in (0, 2): add(kick, a + i * beat, .34)
    for i in range(8): add(shk, a + i * beat / 2, .07 if i % 2 else .035, .35)
    for i in (1, 3): add(tick, a + i * beat, .2, -.2)
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .15) * np.clip((D - t) / 1.1, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects
def whoosh(d=.4): x = nz(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 1000) + u * filt(x, 1500, 6500))
def drip(f=900, d=.22): u = S(d); return np.sin(TAU * np.cumsum(f * (1 + 1.6 * u / d)) / SR) * np.exp(-u / .045)
def ding(m, d=1.2): u = S(d); return sum(np.sin(TAU * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .45), (2.76, .3, .18), (5.4, .12, .08)))
def boom(d=1.4): u = S(d); return np.sin(TAU * (38 * u + 9 * (1 - np.exp(-u / .06)))) * np.exp(-u / (d * .3))
def sweep(f0, f1, d): u = S(d); p = np.cumsum(f0 * (f1 / f0) ** (u / d)) / SR; return (np.sin(TAU * p) + .3 * np.sin(2 * TAU * p)) * np.sin(np.pi * u / d) ** .6
def water(d, k=1.): u = S(d); n = filt(nz(d), 350, 4200) * (.55 + .45 * np.sin(TAU * 2.2 * u + 1) * np.sin(TAU * .7 * u)); return n * np.minimum(1, u / .15) * np.minimum(1, (d - u) / .2) * k
def squeak(d=.16): u = S(d); f = 1500 + 500 * np.sin(TAU * 5 * u); return np.sin(TAU * np.cumsum(f) / SR) * np.sin(np.pi * u / d) ** 2
def heart(): u = S(.35); return np.sin(TAU * 52 * u) * np.exp(-u / .05) + .7 * np.concatenate([np.zeros(int(.16 * SR)), (np.sin(TAU * 46 * u) * np.exp(-u / .05))[:len(u) - int(.16 * SR)]])
def zap(d=.3): u = S(d); return filt(np.sign(np.sin(TAU * 70 * u)) * nz(d)[:len(u)], 1500, 8000) * np.exp(-u / .09)
def crash(d=1.3): u = S(d); x = filt(nz(d), 2500, 12000) * np.exp(-u / .07); [x.__iadd__(np.where(u > q, np.sin(TAU * f * (u - q)) * np.exp(-np.maximum(0, u - q) / .05), 0) * .35) for q, f in zip(rng.random(26) * .55, 2200 + rng.random(26) * 5200)]; return x
muffle = lambda d: filt(nz(d), 40, 260) * np.minimum(1, S(d) / .2) * np.minimum(1, (d - S(d)) / .2)
room = nrm(filt(rng.standard_normal(N), 120, 900)) * .02; Y += room[:, None]
for i, a in enumerate(cuts[1:]): add(whoosh(.36), a - .18, .13, .35 if i % 2 else -.35)
c = dict(enumerate(cuts)); add(drip(), .5, .3); add(drip(1200), .95, .22, .3); add(ding(81, .9), Wt(0, "smooth"), .14); add(boom(), c[2], .4)
add(water(1.95), c[3], .22); [add(squeak(), c[3] + .35 + i * .5, .035, (i % 2 - .5)) for i in range(4)]; add(water(.7), c[5], .3); [add(drip(700 + 250 * (i % 4)), c[5] + .35 + i * .27, .14, (i % 3 - 1) * .5) for i in range(9)]; add(ding(81, .9), Wt(1, "one"), .16)
add(sweep(180, 520, 1.4), c[7] + .5, .06); add(filt(nz(1.4), 300, 1500) * np.sin(np.pi * S(1.4) / 1.4), c[7] + .4, .12); add(sweep(150, 700, 1.0), c[8] + .1, .09); add(sweep(320, 150, .4), Wt(2, "wrinkle"), .12)
add(whoosh(1.5), c[11] + .2, .4); add(boom(), c[12], .5); add(muffle(18.8 - c[12] + 6.2), c[12], .5); [add(drip(300 + 80 * (i % 5), .3), c[12] + .2 + i * .19, .13, (i % 3 - 1) * .5) for i in range(11)]
for i in range(12): add(heart(), c[12] + .3 + i * .92, .34)
[add(zap(.18), c[13] + i * .22, .10, (i % 2 - .5)) for i in range(5)]; add(sweep(300, 1500, .6), c[14], .10); add(boom(1.8), Wt(3, "squeeze"), .8); add(sweep(420, 70, 1.0), Wt(3, "squeeze"), .22); add(sweep(260, 110, 1.4), c[17] + .4, .10); [add(squeak(.3), c[18] + .4 + i * .3, .03, (i % 2 - .5)) for i in range(5)]; add(boom(), Wt(4, "fold"), .5)
add(water(1.9, .7), c[19], .2); add(ding(88, .7), Wt(5, "grip"), .10); u = S(2.0); add((filt(nz(2.0), 60, 500) * 1.2 + filt(nz(2.0), 1200, 7000) * .7) * np.minimum(1, u / .1) * np.minimum(1, (2.0 - u) / .15), c[20], .34)
[add(zap(.16), c[21] + .1 + i * .3, .10) for i in range(3)]; add(sweep(500, 90, .7), Wt(6, "order") - .5, .16); add(boom(), Wt(6, "order") + .05, .5)
add(sweep(900, 300, .7), 33.3, .05); add(crash(), 34.03, .8); add(water(.6), 34.05, .25); add(filt(nz(.18), 900, 6000) * np.exp(-S(.18) / .06), Wt(7, "one"), .22); [add(filt(nz(.04), 700, 3000) * np.exp(-S(.04) / .01), c[24] + .1 + i * .39, .35) for i in range(4)]; add(ding(57, 1.0), Wt(7, "numb"), .16)
add(whoosh(.8), c[25], .3); add(boom(2), c[26], .8); [add(zap(.3), c[26] + .1 + i * .4, .22, (i % 2 - .5)) for i in range(4)]; add(water(2.8, .6), c[27], .18); [add(tick, c[27] + i * .5, .25, .4) for i in range(6)]; add(water(2.6, .7), c[29], .2)
q = S(.22); [add(filt(np.tanh(3 * np.sin(TAU * np.cumsum(np.interp(q, [0, .1, .22], [900, 1250, 700])) / SR)), 600, 4000) * np.sin(np.pi * q / .22), c[29] + a, .10, .4) for a in (.9, 1.2)]; add(ding(84, 1.1), Wt(9, "first"), .15)
[add(squeak(.12), c[31] + .5 + i * .4, .05) for i in range(4)]; add(ding(76, .8), Wt(10, "together"), .14); add(sweep(220, 880, 2.3), c[32] + .1, .07); [add(tick, c[32] + .2 + i * .11, .16, i / 11 - 1) for i in range(20)]; add(ding(79, 1), Wt(10, "millimetre"), .15)
add(water(1.3, .8), c[33], .2); [add(drip(800 + 200 * (i % 3)), c[34] + .3 + i * .45, .12, (i % 3 - 1) * .5) for i in range(7)]; add(sweep(250, 1200, .85), Wt(11, "wrinkle") - .1, .10); [add(ding(m, 1.4), Wt(11, "wrinkle") + .55 + i * .07, .13) for i, m in enumerate((69, 73, 76, 81))]
sf.write(f"{out}/sfx.wav", nrm(Y * np.clip((D - t) / .7, 0, 1)[:, None]) * .8, SR); print("audio", D, len(cuts), "shots")
