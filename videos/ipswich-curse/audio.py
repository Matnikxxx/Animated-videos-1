#!/usr/bin/env python3
"""Music and sound effects for the Ipswich curse Short, all synthesised.
usage: audio.py cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[1])); out = sys.argv[2]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(34); Y = np.zeros((N, 2))
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 96 BPM, D Phrygian. A music box that always lands one semitone wrong (the curse), a low organ, a clock, and a bright major turn for the 0-0
ev = lambda k: [a for a, q in C["ev"] if q == k]
beat = 60 / 96; bar = 4 * beat; CH = [(38, [62, 65, 69]), (39, [63, 67, 70]), (38, [62, 65, 69]), (34, [58, 62, 65])]; MAJ = [(38, [62, 66, 69]), (43, [59, 62, 67])]; BOX = [0, None, 2, 1, None, 2, 0, None]
def box(m, d=1.1): u = S(d); return sum(a * np.sin(2 * np.pi * hz(m) * r * u) * np.exp(-u * k) for r, a, k in ((1, 1, 4), (2.76, .35, 9), (5.4, .18, 16))) * np.minimum(1, u / .002)
def organ(m, d): u = S(d); return sum(np.sin(2 * np.pi * hz(m) * k * u + .03 * np.sin(2 * np.pi * 5.6 * u)) * a for k, a in ((1, 1), (2, .5), (3, .3), (4, .2), (6, .1))) * np.minimum(1, u / .12) * np.minimum(1, (d - u) / .2)
def bow(m, d): u = S(d); return filt(sum(np.sin(2 * np.pi * hz(m) * k * u) / k for k in range(1, 14)), 0, 700) * np.minimum(1, u / .05) * np.minimum(1, (d - u) / .08) * np.exp(-u / 1.1)
u = S(.5); tom = np.sin(2 * np.pi * (62 * u + 5 * (1 - np.exp(-u / .03)))) * np.exp(-u / .14); tock = filt(nz(.06), 1800, 5200) * np.exp(-S(.06) / .008); free = ev('vanish')[0]; back = ev('boom')[-2]
for k in range(int(D / bar) + 1):
    a = k * bar; good = free - .5 * bar < a < free + 1.5 * bar; r, ch = MAJ[k % 2] if good else CH[k % 4]
    for i in range(8):
        n = BOX[i]; s = a + i * beat / 2
        if n is not None: add(nrm(box(ch[n] + 12 + (1 if i == 6 and not good else 0))), s, .2, -.35 if i % 2 else .35)
        add(nrm(tock), s, .07 if i % 2 else .11, .2)
    for m in ch: add(organ(m, bar * 1.02), a, .05)
    for s, d in ((0, 1.5), (1.5, .5), (2, 1.4), (3.5, .5)): add(nrm(bow(r, d * beat)), a + s * beat, .3)
    for s in (0, 1.5, 2, 3.5) if k > 0 else (0,): add(tom, a + s * beat, .5 if s in (0, 2) else .28)
mute = np.ones(N)
for a, d in [(free - .7, .7), (back - .5, .5)]: mute *= 1 - .93 * np.clip((t - a) / .03, 0, 1) * np.clip((a + d - t) / .1, 0, 1)
sf.write(f"{out}/music.wav", nrm(Y * (mute * np.minimum(1, t / .1) * np.clip((D - t) / .8, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects, with a soft synthetic crowd bed that swells on goals and drops when the players vanish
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
