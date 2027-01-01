#!/usr/bin/env python3
"""Music and sounds for the elevator fall, all synthesised.   usage: audio.py timing.json outdir -> music.wav, sfx.wav"""
import json, re, sys, os, numpy as np, soundfile as sf
SR = 44100; J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); D = 55.4; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(75); Y = np.zeros((N, 2)); TAU = 2 * np.pi
def Wt(l, w, n=0): return [x["s"] for x in J["words"] if x["line"] == l and re.sub("[^a-z]", "", x["w"].lower()) == w][n]
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); S = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: rng.standard_normal(int(d * SR))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Y[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Y[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
HIT = 32.68; WAKE = Wt(9, "how") - .2; HOME = Wt(11, "the") - .1; PAST = Wt(3, "but") - .1; FALL = Wt(7, "your") - .1
# ---- music: low strings and a pulse in D minor; old-time piano for 1945; nothing at the impact; it opens into D major at the end
def strings(ch, d, hi=1500): u = S(d); return filt(sum((2 * ((hz(m) * (1 + e) * u + m * .37) % 1) - 1) / len(ch) for m in ch for e in (-.003, 0, .0035)), 60, hi) * np.minimum(1, u / .35) * np.minimum(1, (d - u) / .45)
def pulse(m, d=.3): u = S(d); return filt(np.tanh(2.2 * np.sin(TAU * hz(m) * u)), 40, 900) * np.exp(-u / .1) * np.minimum(1, u / .003)
def piano(m, d=1.6): u = S(d); return sum(np.sin(TAU * hz(m) * k * (1 + .0004 * k * k) * u) * np.exp(-u * (1.6 + k * 1.3)) / k ** 1.5 for k in range(1, 8)) * np.minimum(1, u / .003)
beat = .5; seq = [(38, (50, 57, 62, 65)), (34, (50, 58, 62, 65)), (31, (50, 55, 58, 62)), (33, (49, 57, 61, 64))]
def bed(a, b, g, div=4, rise=0., hi=1500):
    k = 0
    while a < b - .05:
        d = min(2., b - a); r, ch = seq[k % 4]; add(strings((r,) + ch[:3], d + .4, hi), a, g)
        for i in range(int(d * div)): add(pulse(r + (12 if i % 4 == 2 else 0)), a + i / div, .30 * (1 + rise * k) * (1 if i % 2 == 0 else .6), (i % 3 - 1) * .2)
        a += d; k += 1
bed(0, PAST, .15, 4)
for k, (a, ch) in enumerate([(PAST, (38, 54, 57, 62)), (PAST + 2.5, (43, 55, 59, 62))]):
    for i, m in enumerate((ch[0], ch[1], ch[2], ch[3], ch[2], ch[1])): add(piano(m + (12 if i else 0)), a + i * .4, .30, (i % 3 - 1) * .3)
    add(strings(ch, 3, 900), a, .07)
bed(Wt(4, "and") - .2, FALL, .15, 4, .15); bed(FALL, HIT - .1, .20, 8, .15, 3200)
u = S(HIT - FALL); add(filt(sum(np.sin(TAU * np.cumsum(hz(m) * 2 ** (u / u[-1] * .8)) / SR) for m in (62, 65, 68, 74)), 200, 4000) * (u / u[-1]) ** 2, FALL, .12)
add(strings((62, 69), 2.8, 900) * .6, 34.6, .07); bed(WAKE, HOME, .13, 4, .05, 2200)
for a, ch in ((HOME, (43, 59, 62, 67)), (Wt(12, "months") - .1, (38, 57, 62, 66)), (Wt(12, "came") + .3, (45, 57, 61, 64))):
    add(strings(ch, 2.9, 1800), a, .12); [add(piano(m + 12), a + i * .33, .26, (i % 3 - 1) * .3) for i, m in enumerate((ch[1], ch[2], ch[3], ch[2], ch[1], ch[2]))]
add(strings((38, 50, 57, 62), 1.7, 1500), Wt(12, "elevator") + .1, .2)
gate = np.clip((HIT - t) / .03, 0, 1) + np.clip((t - 34.5) / .4, 0, 1)
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .05) * np.clip((D - t) / .6, 0, 1) * gate)[:, None]) * .8, SR); Y[:] = 0
# ---- effects
def whoosh(d=.4): x = nz(d); q = np.arange(len(x)) / len(x); return np.sin(np.pi * q) ** 2 * ((1 - q) * filt(x, 200, 1000) + q * filt(x, 1500, 6500))
def boom(d=1.6, f=36): u = S(d); return np.tanh(2 * np.sin(TAU * (f * u + 9 * (1 - np.exp(-u / .06)))) * np.exp(-u / (d * .28)))
def metal(f=420, d=1.2): u = S(d); return sum(np.sin(TAU * f * k * u + k) * np.exp(-u / (d * q)) * w for k, q, w in ((1, .3, 1), (1.51, .25, .8), (2.37, .2, .6), (3.83, .12, .5), (5.9, .08, .4)))
def snap(d=.9): u = S(d); return nrm(filt(nz(d), 900, 9000) * np.exp(-u / .03)) + .5 * np.sin(TAU * np.cumsum(180 + 1500 * np.exp(-u / .09)) / SR) * np.exp(-u / .18) + .25 * metal(700, d)
def screech(d): u = S(d); f = 1900 + 260 * np.sin(TAU * 31 * u) + 130 * np.sin(TAU * 7 * u); return (filt(nz(d), 1800, 7000) * .5 + .35 * np.sin(TAU * np.cumsum(f) / SR) + .25 * np.sin(TAU * np.cumsum(f * 1.47) / SR)) * np.minimum(1, u / .02) * np.minimum(1, (d - u) / .12)
def wind(d, k0=1., k1=1.): u = S(d); x = nz(d); q = u / d; return (filt(x, 150, 700) * (1 - q) * k0 * 1.5 + filt(x, 500, 2600) * (k0 + (k1 - k0) * q)) * (.85 + .15 * np.sin(TAU * 5.5 * u)) * np.minimum(1, u / .1) * np.minimum(1, (d - u) / .04)
def props(d): u = S(d); return filt(np.tanh(3 * sum(np.sin(TAU * f * k * u + k) / k for f in (62, 64.5) for k in range(1, 7))), 50, 1400) * (.75 + .25 * np.sin(TAU * 2.5 * u))
def ding(m, d=1.4): u = S(d); return sum(np.sin(TAU * hz(m) * k * u) * w * np.exp(-u / q) for k, w, q in ((1, 1, .5), (2.76, .3, .18), (5.4, .12, .08)))
def debris(d=1.5, n=60): x = np.zeros(int(d * SR)); [x.__setitem__(slice(i, i + 2000), x[i:i + 2000] + (filt(rng.standard_normal(2000), 300, 2500 + 3000 * rng.random()) * np.exp(-np.arange(2000) / 350) * rng.random())[:len(x[i:i + 2000])]) for i in (rng.random(n) ** 1.6 * (d - .1) * SR).astype(int)]; return x
def creak(d=1.1): u = S(d); return filt(np.sign(np.sin(TAU * np.cumsum(38 + 26 * np.sin(TAU * 1.3 * u) + 10 * np.sin(TAU * 4 * u)) / SR)), 300, 1600) * np.sin(np.pi * u / d)
breath = lambda d=.9: filt(nz(d), 500, 2600) * np.sin(np.pi * S(d) / d) ** 2
hum = lambda d: filt(sum(np.sin(TAU * f * S(d)) for f in (55, 110, 165.5)), 40, 400) * np.minimum(1, S(d) / .15) * np.minimum(1, (d - S(d)) / .15)
# 0-1 the snap
[add(snap(), .05 + i * .11, .25 + .1 * (i % 2), (i % 3 - 1) * .5) for i in range(4)]; add(snap(1.4), .45, .9); add(boom(), .45, .9); add(creak(), 1.25, .22); [add(metal(260 + 60 * i, .5), 1.3 + i * .37, .10) for i in range(4)]
s = Wt(0, "snapped"); add(snap(1.3), s, .9); add(boom(2), s, 1.); add(wind(1.0, .2, 1), s + .05, .3); add(whoosh(), Wt(1, "that") - .3, .2); add(whoosh(.7), Wt(1, "it") - .4, .3)
# 2 the safety
b = Wt(2, "bite"); add(metal(330, 1), Wt(2, "jaws"), .22); add(whoosh(.9), Wt(2, "under") - .1, .2); [add(metal(900, .12), Wt(2, "fall") + i * .085, .12, (i % 2 - .5)) for i in range(13)]; add(whoosh(.8), Wt(2, "and") - .1, .35); add(ding(81, 1), Wt(2, "thin"), .14); add(boom(), b, .8); add(metal(240, 1.4), b, .5); add(screech(.95), b, .42); add(boom(1), Wt(2, "stop") - .03, .8); add(metal(180, 1.5), Wt(2, "stop") - .03, .4)
# 3-4 1945
add(whoosh(.9), PAST - .3, .35); add(wind(2.3, .5, .5), PAST, .10); add(hum(3.0), Wt(3, "you") - .1, .16); add(ding(76), Wt(3, "state"), .22); add(ding(72), Wt(3, "state") + .28, .18)
a = Wt(4, "and") - .2; d = Wt(5, "its") - .2 - a; add(props(d) * np.linspace(.15, 1, int(d * SR)) ** 1.6, a, .5); add(wind(d, .3, .6), a, .12)
# 5-6 the engine, the ropes, the one that matters
x = Wt(5, "its") + .08; add(boom(2.6, 32), x, 1.2); add(debris(2.2, 130), x, .9); add(metal(150, 2), x + .1, .5); add(filt(nz(1.2), 60, 3000) * np.exp(-S(1.2) / .28), x, .5); w = Wt(5, "it") + .02; [add(snap(.8), w + i * .12, .4, (i % 3 - 1) * .5) for i in range(6)]; add(debris(1.2, 40), w, .4)
c = Wt(5, "thin"); [add(snap(.25), c - .55 + i * .14, .12) for i in range(4)]; add(snap(1.5), c + .07, .8); add(ding(93, 1.6), c + .07, .12); add(wind(FALL - Wt(6, "so") + .1, .4, .9), Wt(6, "so") - .15, .28); [add(metal(620, .3), Wt(6, "so") + i * .2, .16) for i in range(6)]
# 7 the fall, the hit, the silence
add(wind(HIT - FALL, .5, 2.2), FALL, .5); [add(filt(nz(.09), 200, 1800) * np.sin(np.pi * S(.09) / .09), q, .5, .6 if i % 2 else -.6) for i, q in enumerate(FALL + (HIT - FALL) * np.sqrt(np.linspace(.05, .99, 26)))]
add(boom(1.3, 30), HIT, 1.5); add(metal(120, .9), HIT, .7); add(debris(.8, 70) * np.exp(-S(.8) / .2), HIT, .8); add(filt(np.sin(TAU * 3100 * S(2.6)), 0, 0) * np.exp(-S(2.6) / .9) * np.minimum(1, S(2.6) / .3), HIT + .25, .03)
add(creak(1.0), 33.9, .10); add(debris(1.4, 12), 33.6, .22); [add(breath(), Wt(8, "and") + .15 + i * .95, .16) for i in range(2)]; [add(boom(.4, 46), 34.4 + i * .85, .22) for i in range(3)]
# 9-10 the air and the cables
add(whoosh(.6), WAKE - .2, .4); add(wind(Wt(9, "it") - WAKE, .9, .4), WAKE, .24); u = S(1.6); add(filt(nz(1.6), 80, 500) * u / 1.6, Wt(9, "the", 1), .45); add(boom(1.4, 44), Wt(9, "pushed"), .7); add(whoosh(.8), Wt(9, "pushed") - .2, .4)
add(whoosh(.8), Wt(10, "but") - .1, .3); q = Wt(10, "your"); [add(metal(300 + 240 * rng.random(), .35), q + i * .075, .13, rng.random() * 1.2 - .6) for i in range(24)]; add(debris(2, 80), q, .35); add(ding(74), Wt(10, "thousand"), .14)
p = Wt(10, "piled") - .1 + .42; add(boom(1.6), p, .9); add(creak(1.5), p, .35); u = S(1.2); add(np.sin(TAU * np.cumsum(70 + 55 * np.exp(-u / .5) * np.sin(TAU * 7 * u)) / SR) * np.exp(-u / .45), p + .02, .55); add(whoosh(), HOME - .1, .25); add(metal(500, 1.2), Wt(11, "dropped"), .14); add(boom(1.6, 42), Wt(11, "caught"), .6)
# 12 months later
add(hum(2.2), Wt(12, "months"), .05); [add(filt(nz(.07), 150, 1400) * np.exp(-S(.07) / .018), Wt(12, "months") + i * .46, .5, (i % 2 - .5) * .6) for i in range(5)]; g = Wt(12, "and"); [add(metal(1100 + 90 * i, .1), g + i * .045, .12) for i in range(9)]; add(ding(76), Wt(12, "took") + .1, .22); add(hum(1.9), Wt(12, "took") + .2, .16); add(creak(.9), D - 1.3, .16)
sf.write(f"{out}/sfx.wav", nrm(Y * np.clip((D - t) / .25, 0, 1)[:, None]) * .9, SR); print("audio", D)
