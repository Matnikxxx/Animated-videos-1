#!/usr/bin/env python3
"""Music and sound effects for the football duel Shorts, all synthesised; each style has its own tempo, key and beat.
usage: duel_audio.py cues.json outdir sunset|day|rain -> music.wav, sfx.wav      cues.json holds window.CUTS, EV and END from scene.js"""
import json, sys, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[1])); out = sys.argv[2]; D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(43); Y = np.zeros((N, 2))
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# ---- music
ST = dict(sunset=(100, [(26, [50, 53, 57, 62]), (22, [50, 53, 58, 62]), (29, [48, 53, 57, 60]), (24, [48, 52, 55, 60])], [0, 1.5, 2.75], [1, 3], [0, 3, 1, 2, 3, 1, 2, 0]),
  day=(112, [(24, [55, 60, 64, 67]), (31, [55, 59, 62, 67]), (33, [57, 60, 64, 69]), (29, [53, 57, 60, 65])], [0, 1, 2, 3], [1, 3], [0, 1, 2, 3, 2, 3, 1, 2]),
  rain=(84, [(24, [51, 55, 60, 63]), (20, [51, 56, 60, 63]), (27, [51, 55, 58, 63]), (22, [50, 53, 58, 62])], [0, .75, 2.5], [1, 3], [3, 1, 2, 0, 3, 2, 1, 2]))
bpm, CH, KICK, CLAP, PAT = ST[sys.argv[3]]; beat = 60 / bpm; bar = 4 * beat
def pluck(m, d=.8): u = S(d); return sum(np.sin(2 * np.pi * hz(m) * k * u + k) * np.exp(-u * (3 + 2.2 * k)) / k for k in range(1, 7)) * np.minimum(1, u / .003)
def bass(m, d): u = S(d); return np.tanh(1.8 * np.sin(2 * np.pi * hz(m) * u) + .5 * np.sin(4 * np.pi * hz(m) * u)) * np.minimum(1, u / .008) * np.minimum(1, (d - u) / .06)
def pad(m, d): u = S(d); return sum(np.sin(2 * np.pi * hz(m) * k * (1 + e) * u + k) / k ** 1.4 for k in (1, 2, 3, 4) for e in (-.003, .003)) * np.minimum(1, u / .4) * np.minimum(1, (d - u) / .4)
u = S(.4); kick = np.sin(2 * np.pi * (46 * u + 8 * (1 - np.exp(-u / .028)))) * np.exp(-u / .13); clap = filt(nz(.22), 1100, 6500) * np.exp(-S(.22) / .045); hat = filt(nz(.05), 8000) * np.exp(-S(.05) / .012)
for k in range(int(D / bar) + 1):
    a = k * bar; r, ch = CH[k % 4]
    for m in ch: add(pad(m, bar + .3), a, .018, (m % 5 - 2) * .2)
    for i, q in enumerate(PAT): add(pluck(ch[q] + 12), a + i * beat / 2, .1 if i % 4 else .13, .3 if i % 2 else -.3)
    for s, d in ((0, 1.3), (1.5, .4), (2.5, 1.2)): add(bass(r + 12, d * beat), a + s * beat, .17)
    for s in KICK: add(kick, a + s * beat, .45)
    for s in CLAP: add(clap, a + s * beat, .17)
    for s in range(16): add(hat, a + s * beat / 4, (.06, .02, .04, .025)[s % 4], .25)
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .2) * np.clip((D - t) / 1.0, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects, with a soft synthetic crowd bed
crowd = nrm(filt(rng.standard_normal(N), 280, 1500) * (.7 + .3 * np.sin(2 * np.pi * .11 * t))); Y += (crowd * .05)[:, None]
def whoosh(d=.45): x = nz(d); q = np.arange(len(x)) / len(x); return np.sin(np.pi * q) ** 2 * ((1 - q) * filt(x, 250, 1200) + q * filt(x, 1800, 7000))
def thump(f, d): q = S(d); return np.sin(2 * np.pi * (f * q + 6 * (1 - np.exp(-q / .02)))) * np.exp(-q / (d * .3))
SFX = dict(boot=thump(75, .4) + .7 * filt(nz(.4), 900, 4500) * np.exp(-S(.4) / .012), hit=thump(60, .6), boom=thump(38, 1.4), thud=thump(52, .5), tick=filt(nz(.03), 2500) * np.exp(-S(.03) / .005), pop=np.sin(2 * np.pi * (420 * S(.12) + 2200 * S(.12) ** 2)) * np.exp(-S(.12) / .035),
  bad=np.tanh(2 * np.sin(2 * np.pi * 116 * S(.45)) + np.sin(2 * np.pi * 123 * S(.45))) * np.exp(-S(.45) / .16), win=thump(80, .3) + .5 * filt(nz(.3), 1000, 5000) * np.exp(-S(.3) / .02))
G = dict(boot=.7, hit=.6, boom=.8, thud=.5, tick=.16, pop=.25, bad=.2, win=.45)
for i, c in enumerate(C["cuts"]):
    if i: add(whoosh(), c[0] - .2, .26, .3 if i % 2 else -.3)
if sys.argv[3] == "rain": Y += np.stack([filt(rng.standard_normal(N), 1500, 9000) for _ in "lr"], 1) * .012
for a, k in C["ev"]: add(nrm(SFX[k]), a, G[k])
sf.write(f"{out}/sfx.wav", nrm(Y) * .8, SR); print("audio", round(D, 2), len(C["cuts"]), "cuts", sorted({k for _, k in C["ev"]}))
