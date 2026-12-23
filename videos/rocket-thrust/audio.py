#!/usr/bin/env python3
"""Music + sound effects for the rocket video, synthesised from scratch (no licensed assets).
usage: audio.py timing.json out_dir -> music.wav, sfx.wav (44.1 kHz stereo). Cue times mirror T in scene.js."""
import json, sys, re
import numpy as np, soundfile as sf
SR = 44100; tm = json.load(open(sys.argv[1])); out = sys.argv[2]; DUR = tm["duration"] + 1.6; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(41)
L = lambda i: tm["lines"][i]["s"]; E = lambda i: tm["lines"][i]["e"]; mid = lambda a, b: (E(a) + L(b)) / 2
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def Wt(l, w, n=0): return [x for x in tm["words"] if x["line"] == l and norm(x["w"]) == norm(w)][n]["s"]
def filt(x, lo=None, hi=None, o=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** o)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** o)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def gate(a, b, f=.3): return np.clip(np.minimum((t - a) / f, (b - t) / f), 0, 1)
# ---- music: rising 124 BPM launch theme in E minor (Em C G D), drops out for the quiet parts, full drums from liftoff
beat = 60 / 124; bar = 4 * beat; ch = [[40, 52, 59, 64, 67], [36, 48, 55, 60, 64], [43, 55, 59, 62, 67], [38, 50, 57, 62, 66]]; Lr = np.zeros((N, 2))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Lr[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Lr[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
def tone(m, d, dec, h=(1, .4, .2, .1), det=0.):
    tt = np.arange(int(d * SR)) / SR; f = hz(m) * (1 + det); return sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(h)) * np.exp(-tt / dec) * np.minimum(1, tt / .004)
def padn(m, d):
    tt = np.arange(int(d * SR)) / SR; e = np.minimum(1, tt / .5) * np.minimum(1, (d - tt) / .5); return e * sum(np.sin(2 * np.pi * hz(m + q) * tt + p) + .35 * np.sin(4 * np.pi * hz(m + q) * tt) for q, p in ((-.07, 0), (.07, 1)))
kick = (lambda tt: np.sin(2 * np.pi * (46 * tt + 9 * (1 - np.exp(-tt / .03)))) * np.exp(-tt / .13))(np.arange(int(.4 * SR)) / SR); hat = filt(rng.standard_normal(int(.07 * SR)), 7000) * np.exp(-np.arange(int(.07 * SR)) / SR / .018); clap = filt(rng.standard_normal(int(.22 * SR)), 900, 6000) * np.exp(-np.arange(int(.22 * SR)) / SR / .06)
fire = Wt(5, "mix"); lift = mid(9, 10); quiet = [(mid(0, 1), mid(1, 2)), (mid(5, 6), Wt(7, "only"))]
hush = lambda x: any(a <= x < b for a, b in quiet); lead = [0, 3, 4, 3, 2, 3, 1, 2]
for k in range(int(DUR / bar) + 1):
    c = ch[k % 4]; a = k * bar; big = a > lift or a < mid(0, 1)
    for m in c[1:]: add(padn(m, bar + .4), a, .042 if big else .034, (m % 5 - 2) * .2)
    for j in range(8):
        s = a + j * beat / 2
        add(tone(c[0] - (0 if j % 4 else 12) + 12 * (j % 2), .28, .13, (1, .7, .4, .25)), s, .06 if hush(s) else .15)
        if not hush(s): add(tone(c[lead[(j + k) % 8] % 5] + 12, .45, .16, (1, .3, .25, .05)), s, .06 if big else .042, .4 if j % 2 else -.4)
        if big and j in (0, 3, 6): add(tone(c[4] + 12, .9, .4, (1, .5, .35, .2, .1)), s, .035)
        if hush(s): continue
        if j % 2 == 0: add(kick, s, .5 if big or s > fire else .3)
        if j % 4 == 2 and (big or s > fire): add(clap, s, .17)
        if j % 2 and (big or s > fire): add(hat, s, .08, .3)
        if big: add(hat, s + beat / 4, .04, -.3)
music = Lr * (np.clip(t / .4, 0, 1) * np.clip((DUR - t) / 1.4, 0, 1))[:, None]; sf.write(f"{out}/music.wav", nrm(music) * .8, SR)
# ---- effects
Lr = np.zeros((N, 2)); noise = lambda d: rng.standard_normal(int(d * SR))
def whoosh(d=.55):
    x = noise(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 150, 900) * 1.6 + u * filt(x, 1500, 7000))
def boom(d=1.6, f=48):
    u = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f * u + 14 * (1 - np.exp(-u / .05)))) * np.exp(-u / .4) + .4 * filt(noise(d), 40, 500) * np.exp(-u / .15)
def pop(f=900):
    u = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * (f + 600 * np.exp(-u / .02)) * u) * np.exp(-u / .03)
def servo(d, a, b):
    u = np.arange(int(d * SR)) / SR; f = np.cumsum(a + (b - a) * u / d) / SR; return filt(np.sign(np.sin(2 * np.pi * f)) + .4 * np.sin(4 * np.pi * f), 80, 1500) * np.minimum(1, u / .06) * np.minimum(1, (d - u) / .1)
def bub(d, rate):
    x = np.zeros(int(d * SR) + 4000)
    for i in np.nonzero(rng.random(int(d * SR)) < rate / SR)[0]:
        u = np.arange(1700) / SR; f = rng.uniform(300, 1100); x[i:i + 1700] += np.sin(2 * np.pi * f * (1 + 60 * u) * u) * np.exp(-u / .011)
    return x
def bed(x, a, b, g, f=.3): Lr[:] += (nrm(x) * gate(a, b, f) * g)[:, None]
def hiss_shot(d):
    u = np.arange(int(d * SR)) / SR; return filt(noise(d), 1500, 8000) * np.minimum(1, u / .03) * np.exp(-u / (d * .35))
T = dict(jets=Wt(0, "thirty") - .55, air=Wt(0, "and") - .12, bal=mid(0, 1), off=Wt(1, "balloon", 1) - .5, gas=mid(1, 2), fast=Wt(2, "faster") - .25, tanks=mid(2, 3), lox=Wt(3, "the", 1) - .1, pump=mid(3, 4), sec=Wt(4, "saturn") - .15, burn=mid(4, 5), temp=Wt(5, "three") - .35, cool=mid(5, 6), chan=Wt(6, "cold") - .1, press=mid(6, 7), thr=mid(7, 8), bell=Wt(8, "then") - .12, exit=mid(8, 9), lift=mid(9, 10), push=Wt(10, "the") - .12, climb=mid(10, 11), sp=Wt(11, "all") - .1, r1=mid(11, 12), r2=Wt(12, "squeeze") - .1, r3=Wt(12, "blast") - .1, last=Wt(12, "that's") - .12)
for i, a in enumerate(T.values()): add(whoosh(), a - .25, .3, .3 if i % 2 else -.3)
wn = rng.standard_normal(N); rumble = filt(wn, 25, 170) * (.8 + .2 * np.sin(2 * np.pi * 7.3 * t)); crackle = filt(np.where(rng.random(N) < .004, rng.standard_normal(N) * 5, 0), 300, 5000); roar = nrm(rumble) + .45 * nrm(filt(wn, 150, 1400)) + .5 * nrm(crackle); jetty = filt(wn, 500, 5200); wind = filt(rng.standard_normal(N), 120, 900) * (.7 + .3 * np.sin(t * .8)); water = filt(rng.standard_normal(N), 200, 2200) * (.55 + .45 * np.sin(t * 1.1)); liquid = filt(rng.standard_normal(N), 150, 1200)
for a, b, g in ((0, T["jets"], .42), (T["jets"], T["bal"], .3), (T["gas"], T["tanks"], .4), (T["lift"], T["climb"], .42), (T["climb"], T["sp"], .24), (T["last"], DUR, .32)): bed(roar, a, b, g, .25)
ig = Wt(5, "mix") - .1
for a, b, g in ((ig, T["cool"], .2), (T["cool"], T["chan"], .16), (T["press"], T["thr"], .12), (T["thr"], T["bell"], .17), (T["bell"], T["lift"], .24), (T["r1"], T["r3"], .16), (T["r3"], T["last"], .26)): bed(jetty, a, b, g, .15); bed(rumble, a, b, g * .9, .15)
bed(water, T["bal"], T["gas"], .06); bed(wind, T["bal"], T["gas"], .05); bed(wind, T["tanks"], T["pump"], .06); add(boom(2.2, 40), .05, .8); add(boom(1.6, 48), T["gas"], .5); add(boom(2.2, 42), ig, .85)
d = T["gas"] - T["off"]; u = np.arange(int(d * SR)) / SR; f = 420 + 260 * np.sin(2 * np.pi * 2.1 * u) + 90 * np.sin(2 * np.pi * 27 * u) - 60 * u; bz = np.sin(2 * np.pi * np.cumsum(f) / SR); add(filt(np.sign(bz) * .5 + bz, 250, 3500) * np.minimum(1, u / .03) * np.minimum(1, (d - u) / .3) * (.7 + .3 * np.sin(2 * np.pi * 27 * u)), T["off"] + .1, .1, .2); add(hiss_shot(1.6), Wt(1, "rushes") - .1, .25)
for i in range(4): add(tone(91 + i % 2 * 3, .12, .04), T["bal"] + .5 + i * .33, .02, -.5)
add(servo(1.3, 70, 170), T["tanks"] + .15, .12); bed(liquid, T["tanks"] + 1.2, T["burn"], .1); add(bub(T["pump"] - T["lox"], 60), T["lox"], .16)
sp = np.cumsum(np.interp(t, [T["pump"], T["pump"] + 1.8, T["burn"]], [90, 460, 520])) / SR; bed(filt(np.sin(2 * np.pi * sp) + .5 * np.sin(4 * np.pi * sp) + .3 * np.sin(6 * np.pi * sp), 80), T["pump"], T["burn"], .14); bed(hiss := filt(rng.standard_normal(N), 3000, 9000), T["burn"], ig, .05)
bed(hiss, T["chan"], T["press"], .06); add(bub(T["press"] - T["chan"], 40), T["chan"], .12); add(servo(max(.6, Wt(7, "only") - T["press"]), 70, 300), T["press"], .1); add(boom(1.4, 46), Wt(7, "only"), .5)
for a in (Wt(8, "sound"),): add(boom(1.6, 55), a, .75); add(hiss_shot(.9), a, .3)
for i, (l, w, n) in enumerate(((8, "faster", 0), (8, "faster", 1), (9, "three", 0))): add(whoosh(.7), Wt(l, w, n) - .3, .35); add(tone(76 + i * 3, 1.0, .35), Wt(l, w, n), .1)
u = np.arange(int(.5 * SR)) / SR; add(np.sin(2 * np.pi * (2600 * u - 1700 * u * u)) * np.exp(-u / .12), Wt(9, "bullet") - .1, .09); add(boom(2.4, 38), Wt(10, "up") - 1.0, .8); add(boom(1.4, 60), T["sp"], .3); bed(np.sin(2 * np.pi * 55 * t) + .4 * np.sin(2 * np.pi * 82.5 * t), T["sp"], T["r1"], .08); add(boom(2, 44), T["last"], .7)
add(tone(76, 1.6, .6), Wt(11, "space"), .12); add(tone(83, 1.6, .6), Wt(11, "space") + .12, .1)
for l, w in ((3, "fuel"), (3, "liquid"), (3, "air"), (4, "pumps"), (4, "thirteen"), (5, "combustion"), (5, "three"), (6, "melt"), (6, "carries"), (7, "enormous"), (8, "narrow"), (8, "nozzle"), (10, "beats"), (10, "lifts"), (11, "lighter"), (1, "one"), (1, "other"), (2, "bigger")): add(pop(), Wt(l, w), .22)
for i, g in ((1, .8), (3, .55), (4, .45), (5, .65), (6, .8), (7, .55), (8, .6), (9, .65), (10, .75)): Lr *= (1 - (1 - g) * gate(L(i) - .1, E(i) + .1, .2))[:, None]  # keep the narration on top
sf.write(f"{out}/sfx.wav", nrm(Lr) * .8, SR); print("audio", round(DUR, 2))
