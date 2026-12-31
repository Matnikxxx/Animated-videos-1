#!/usr/bin/env python3
"""Music and sound effects for the ball trap Short, all synthesised.
usage: audio.py cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[1])); out = sys.argv[2]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(104); Y = np.zeros((N, 2))
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 104 BPM heist in E minor: tiptoe pizzicato, an upright bass that sneaks up in half steps, finger snaps, and a stab of low strings when the trap closes
ev = lambda k: [a for a, q in C["ev"] if q == k]
beat = 60 / 104; bar = 4 * beat; CH = [(40, [64, 67, 71, 76]), (40, [64, 67, 73, 76]), (45, [64, 69, 72, 76]), (47, [63, 66, 69, 71])]; RIFF = [0, None, 1, None, 2, 1, None, 3, None, 2, 1, None, 0, None, 2, None]; WALK = [0, 3, 6, 7]
def pizz(m, d=.4): u = S(d); return filt(sum(np.sin(2 * np.pi * hz(m) * k * u) / k ** 1.3 * np.exp(-u * (9 + 5 * k)) for k in range(1, 8)), 100, 3500) * np.minimum(1, u / .002)
def upright(m, d=.55): u = S(d); return (np.sin(2 * np.pi * hz(m) * u) + .45 * np.sin(4 * np.pi * hz(m) * u) * np.exp(-u / .1)) * np.exp(-u / .26) * np.minimum(1, u / .004) + .12 * filt(nz(d), 800, 2500) * np.exp(-u / .008)
def low(m, d=1.1): u = S(d); return filt(sum(np.sin(2 * np.pi * hz(m) * (1 + e) * k * u) / k for k in range(1, 9) for e in (-.004, .005)), 60, 1300) * np.minimum(1, u / .02) * np.exp(-u / .45)
u = S(.3); kick = np.sin(2 * np.pi * (48 * u + 6 * (1 - np.exp(-u / .02)))) * np.exp(-u / .09); snap = filt(nz(.12), 1600, 5200) * np.exp(-S(.12) / .016); brush = filt(nz(.14), 5000) * np.sin(np.pi * S(.14) / .14) ** 2
goal = ev('roar')[0]
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]; hot = goal < a < goal + 4 * bar
    for i, n in enumerate(RIFF):
        if n is not None: add(pizz(ch[n] + (12 if hot else 0)), a + (i + (.18 if i % 2 else 0)) * beat / 4, .17, (n - 1.5) * .35)
    for i, w in enumerate(WALK): add(upright(r - 12 + (w if k % 2 else [0, 7, 5, 6][i])), a + i * beat, .34)
    for i in (1, 3): add(snap, a + i * beat, .26, .3)
    for i in range(8): add(brush, a + i * beat / 2 + (.03 if i % 2 else 0), .035, -.3)
    if k > 1 or hot: [add(kick, a + i * beat, .42) for i in ((0, 1.5, 2) if hot else (0, 2.5))]
for a in ev('boom') + [goal]: [add(low(m), a, .10) for m in (28, 40, 47)]
mute = np.ones(N); a = goal - .55; mute *= 1 - .9 * np.clip((t - a) / .03, 0, 1) * np.clip((goal - t) / .06, 0, 1)
sf.write(f"{out}/music.wav", nrm(Y * (mute * np.minimum(1, t / .1) * np.clip((D - t) / .8, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects, with a soft synthetic crowd bed that swells on goals
swell = .05 + sum(.13 * np.clip((t - a) / .15, 0, 1) * np.exp(-np.clip(t - a, 0, None) / .9) for a in ev('roar')); crowd = nrm(filt(rng.standard_normal(N), 280, 1500) * (.7 + .3 * np.sin(2 * np.pi * .13 * t))); Y += (crowd * swell * mute)[:, None]
def whoosh(d=.42): x = nz(d); q = np.arange(len(x)) / len(x); return np.sin(np.pi * q) ** 2 * ((1 - q) * filt(x, 300, 1300) + q * filt(x, 1800, 7000))
def thump(f, d): q = S(d); return np.sin(2 * np.pi * (f * q + 6 * (1 - np.exp(-q / .02)))) * np.exp(-q / (d * .3))
q = S(1.3); van = filt(nz(1.3), 2500, 9000) * np.exp(-q / .4) * .6 + sum(np.sin(2 * np.pi * f * q * (1 - .12 * q)) * np.exp(-q / .35) for f in (1480, 1975, 2637, 3136)) * .25; w = S(.5)
SFX = dict(boot=thump(75, .4) + .7 * filt(nz(.4), 900, 4500) * np.exp(-S(.4) / .012), head=thump(120, .25) + .4 * filt(nz(.25), 700, 3000) * np.exp(-S(.25) / .01), vanish=van, net=filt(nz(.16), 1500, 7000) * np.exp(-S(.16) / .035), hit=thump(60, .6), boom=thump(38, 1.4), thud=thump(52, .5), tick=filt(nz(.03), 2500) * np.exp(-S(.03) / .005), pop=np.sin(2 * np.pi * (420 * S(.12) + 2200 * S(.12) ** 2)) * np.exp(-S(.12) / .035), curve=whoosh(.9),
  bar=sum(np.sin(2 * np.pi * f * S(.8)) * np.exp(-S(.8) / d) for f, d in ((410, .22), (873, .16), (1490, .1), (2210, .05))), whistle=np.sin(2 * np.pi * 2350 * w + 5 * np.sin(2 * np.pi * 34 * w)) * np.minimum(1, w / .02) * np.minimum(1, (.5 - w) / .05),
  bad=np.tanh(2 * np.sin(2 * np.pi * 110 * S(.6)) + np.sin(2 * np.pi * 116 * S(.6))) * np.exp(-S(.6) / .2), win=thump(80, .3) + .5 * filt(nz(.3), 1000, 5000) * np.exp(-S(.3) / .02), roar=filt(nz(1.2), 400, 2500) * np.sin(np.pi * np.minimum(1, S(1.2) / 1.2)) ** .7)
G = dict(boot=.7, head=.6, vanish=.42, net=.2, hit=.55, boom=.8, thud=.5, tick=.15, pop=.25, curve=.25, bar=.4, whistle=.13, bad=.22, win=.45, roar=.2)
for i, c in enumerate(C["cuts"]):
    if i: add(whoosh(), c[0] - .2, .24, .3 if i % 2 else -.3)
for a, k in C["ev"]: add(nrm(SFX[k]), a, G[k])
sf.write(f"{out}/sfx.wav", nrm(Y) * .8, SR); print("audio", round(D, 2), len(C["cuts"]), "cuts", sorted({k for _, k in C["ev"]}))
