#!/usr/bin/env python3
"""Music and sound effects for the Arsenal corners Short, all synthesised.
usage: audio.py cues.json outdir -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[1])); out = sys.argv[2]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(19); Y = np.zeros((N, 2))
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music: 112 BPM, D minor, short bowed strings over stadium stamps; it stops dead when the players vanish and for the lonely "1"
ev = lambda k: [a for a, q in C["ev"] if q == k]
beat = 60 / 112; bar = 4 * beat; CH = [(38, [62, 65, 69]), (34, [62, 65, 70]), (41, [60, 65, 69]), (36, [60, 64, 67])]
def bow(m, d=.2): u = S(d); return filt(sum(np.sin(2 * np.pi * hz(m) * k * (1 + e) * u + k) / k for k in range(1, 9) for e in (-.004, .004)), 0, 3200) * np.minimum(1, u / .012) * np.exp(-u / (d * .55))
def brass(m, d): u = S(d); f = hz(m); return np.tanh(1.5 * sum(np.sin(2 * np.pi * f * k * u) / k * np.minimum(1, u / (.02 + .012 * k)) for k in range(1, 8))) * np.minimum(1, (d - u) / .12)
def sub(m, d): u = S(d); return np.tanh(1.7 * np.sin(2 * np.pi * hz(m) * u) + .4 * np.sin(4 * np.pi * hz(m) * u)) * np.minimum(1, u / .008) * np.minimum(1, (d - u) / .05)
u = S(.5); stamp = np.sin(2 * np.pi * (48 * u + 7 * (1 - np.exp(-u / .03)))) * np.exp(-u / .14) + .25 * filt(nz(.5), 80, 900) * np.exp(-u / .05); clap = sum(np.roll(filt(nz(.25), 900, 5200) * np.exp(-S(.25) / .035), int(k * SR)) for k in (0, .011, .019)); shk = filt(nz(.06), 6500) * np.exp(-S(.06) / .016)
big = ev('roar')[1] - 6 if len(ev('roar')) > 1 else 50  # the lift into the Christmas part
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]; hot = a > big
    for i in range(8): add(bow(ch[[0, 1, 2, 1, 0, 2, 1, 2][i]] + (12 if hot else 0)), a + i * beat / 2, .07 if i % 4 else .11, .35 if i % 2 else -.35)
    for s, d in ((0, 1.4), (1.5, .4), (2, .9), (3, .9)): add(sub(r, d * beat), a + s * beat, .2)
    for s in (0, .5, 2, 2.5): add(stamp, a + s * beat, .42)
    for s in (1, 3): add(clap, a + s * beat, .13)
    if k > 1:
        for s in range(16): add(shk, a + s * beat / 4, (.04, .012, .025, .015)[s % 4], .2)
    if k % 4 == 0 or hot:
        for m in (r + 12, r + 19, ch[1]): add(brass(m, .45 if not hot else .3), a, .035)
mute = np.ones(N)
for a, d in [(ev('vanish')[0], 1.15), (ev('bad')[0], 1.5)]: mute *= 1 - .93 * np.clip((t - a) / .03, 0, 1) * np.clip((a + d - t) / .1, 0, 1)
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
