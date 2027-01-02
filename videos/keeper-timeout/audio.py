#!/usr/bin/env python3
"""Music and sound effects for the goalkeeper timeout Short, all synthesised: a sneaky plucked-bass caper with finger snaps and a ticking clock.
usage: audio.py cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[1])); out = sys.argv[2]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(925); Y = np.zeros((N, 2))
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
ev = lambda k: [a for a, q in C["ev"] if q == k]
# ---- music: 118 BPM swing in D minor. Upright bass walks, snaps on two and four, a muted vibraphone answers
beat = 60 / 118; bar = 4 * beat; sw = lambda i: (i // 2 + (.64 if i % 2 else 0)) * beat
def bass(m, d=.55): q = S(d); return nrm(filt(sum(np.sin(2 * np.pi * hz(m) * k * q + .3 * k) * np.exp(-q * (3 + 1.8 * k)) / k for k in range(1, 9)), 0, 1100) + .06 * filt(nz(d), 900, 3000) * np.exp(-q / .008)) * np.minimum(1, (d - q) / .04)
def vibe(m, d=1.1): q = S(d); return nrm((np.sin(2 * np.pi * hz(m) * q) + .35 * np.sin(2 * np.pi * hz(m) * 4 * q) * np.exp(-q / .09)) * np.exp(-q / .38) * (1 + .25 * np.sin(2 * np.pi * 5 * q)))
snap = nrm(filt(nz(.12), 1500, 4200) * np.exp(-S(.12) / .014)); brush = filt(nz(.16), 4000, 11000) * np.exp(-S(.16) / .05); q = S(.3); kick = np.sin(2 * np.pi * (48 * q + 4 * (1 - np.exp(-q / .03)))) * np.exp(-q / .1)
WALK = [[38, 41, 43, 44], [45, 44, 43, 41], [43, 46, 48, 49], [50, 48, 45, 44]]; HOOK = [[(1, 74), (2, 77), (3, 76)], [(5, 74), (6, 69)], [(1, 79), (2, 82), (3, 80)], [(3, 77), (5, 76), (7, 73)]]
for k in range(int(D / bar) + 1):
    a = k * bar; w = WALK[k % 4]
    for i, m in enumerate(w): add(bass(m), a + i * beat, .42); add(snap, a + i * beat, .22 if i % 2 else 0, .3)
    add(bass(w[3] - 1, .2), a + sw(7), .2); add(kick, a, .4); add(kick, a + 2 * beat + sw(1), .25)
    for i in range(8): add(brush, a + sw(i), .05 if i % 2 else .03, -.3)
    if k % 8 != 3:
        for i, m in HOOK[k % 4]: add(vibe(m), a + sw(i), .13, .25); add(vibe(m - 12 if k % 2 else m - 9), a + sw(i), .06, -.3)
mute = np.ones(N); bd = ev("bad")
for a, d in [(ev("thud")[0] - .25, .7), (ev("thud")[1] - .5, .8), (bd[-1] - .05, .45), (C["cuts"][-1][0] - .12, .3)]: mute *= 1 - .95 * np.clip((t - a) / .03, 0, 1) * np.clip((a + d - t) / .08, 0, 1)
sf.write(f"{out}/music.wav", nrm(Y * (mute * np.minimum(1, t / .05) * np.clip((D - t) / .8, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects, over a soft synthetic crowd that swells on goals
swell = .05 + sum(.12 * np.clip((t - a) / .15, 0, 1) * np.exp(-np.clip(t - a, 0, None) / .9) for a in ev('roar')); Y += (nrm(filt(rng.standard_normal(N), 280, 1500) * (.7 + .3 * np.sin(2 * np.pi * .11 * t))) * swell * mute)[:, None]
def whoosh(d=.42): x = nz(d); q = np.arange(len(x)) / len(x); return np.sin(np.pi * q) ** 2 * ((1 - q) * filt(x, 300, 1300) + q * filt(x, 1800, 7000))
def thump(f, d): q = S(d); return np.sin(2 * np.pi * (f * q + 6 * (1 - np.exp(-q / .02)))) * np.exp(-q / (d * .3))
w = S(.5); q = S(1.1)
SFX = dict(boot=thump(75, .4) + .7 * filt(nz(.4), 900, 4500) * np.exp(-S(.4) / .012), net=filt(nz(.16), 1500, 7000) * np.exp(-S(.16) / .035), hit=thump(60, .6), boom=thump(38, 1.4), thud=thump(50, .5) + .3 * filt(nz(.5), 100, 900) * np.exp(-S(.5) / .05), tick=filt(nz(.03), 2500) * np.exp(-S(.03) / .005), pop=np.sin(2 * np.pi * (420 * S(.12) + 2200 * S(.12) ** 2)) * np.exp(-S(.12) / .035), whoosh2=whoosh(.8),
  whistle=np.sin(2 * np.pi * 2350 * w + 5 * np.sin(2 * np.pi * 34 * w)) * np.minimum(1, w / .02) * np.minimum(1, (.5 - w) / .05), vanish=filt(nz(1.1), 2500, 9000) * np.exp(-q / .3) * .5 + sum(np.sin(2 * np.pi * f * q * (1 - .2 * q)) * np.exp(-q / .28) for f in (1480, 1975, 2637)) * .25,
  bad=np.tanh(2 * np.sin(2 * np.pi * 110 * S(.6)) + np.sin(2 * np.pi * 116 * S(.6))) * np.exp(-S(.6) / .2), roar=filt(nz(1.2), 400, 2500) * np.sin(np.pi * np.minimum(1, S(1.2) / 1.2)) ** .7)
G = dict(boot=.7, net=.2, hit=.5, boom=.75, thud=.6, tick=.2, pop=.25, whoosh2=.25, whistle=.13, vanish=.4, bad=.22, roar=.2)
for i, c in enumerate(C["cuts"]):
    if i: add(whoosh(), c[0] - .2, .2, .3 if i % 2 else -.3)
for a, k in C["ev"]: add(nrm(SFX[k]), a, G[k])
sf.write(f"{out}/sfx.wav", nrm(Y) * .8, SR); print("audio", round(D, 2), len(C["cuts"]), "cuts", sorted({k for _, k in C["ev"]}))
