#!/usr/bin/env python3
"""Music and sounds for the haunted house, all synthesised.   usage: audio.py timing.json outdir -> music.wav, sfx.wav"""
import json, re, sys, os, numpy as np, soundfile as sf
SR = 44100; J = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True); D = 61.5; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(300); Y = np.zeros((N, 2)); TAU = 2 * np.pi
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
ROOM = Wt(5, "but") - .3; SUN = Wt(5, "outside") - .2; OLD = Wt(6, "in") - .25; DIG = Wt(7, "so") - .2; AIR = Wt(13, "air") - .05; SAFE = Wt(14, "and") - .3; LAST = Wt(16, "you") - .2
# ---- music: a worn music box over a bowed drone in A minor; a wind-up gramophone waltz for 1912; the same tune comes back in A major once the air is clean
def box(m, d=1.9): u = S(d); return sum(np.sin(TAU * hz(m) * k * u * (1 + .0006 * np.sin(TAU * 5 * u))) * w * np.exp(-u / q) for k, w, q in ((1, 1, .8), (2.01, .35, .35), (5.42, .16, .09), (8.9, .06, .04)))
def drone(ch, d, hi=700): u = S(d); return filt(sum(np.sin(TAU * hz(m) * k * u + 1.5 * np.sin(TAU * (.11 + .03 * i) * u)) / k ** 1.3 for i, m in enumerate(ch) for k in (1, 2, 3, 4)) / len(ch), 45, hi) * np.minimum(1, u / .7) * np.minimum(1, (d - u) / .7)
def heart(f=48): u = S(.3); return np.tanh(1.6 * np.sin(TAU * (f * u + 2 * (1 - np.exp(-u / .03)))) * np.exp(-u / .07))
TUNE = (76, 72, 69, 71, 72, 64, 68, 71, 76, 77, 76, 72, 71, 69, 68, 64)
def tune(a, b, g, step=.5, up=(), det=0.):
    for i in range(int((b - a) / step)): m = TUNE[i % 16]; add(box(m + (1 if m % 12 in up else 0) + det), a + i * step, g, .35 * np.sin(i * 1.7))
add(drone((33, 45, 52), 8.4), 0, .26); tune(.05, Wt(1, "and") - .1, .10, .5, det=.12); tune(Wt(2, "you") - .2, ROOM - .1, .085, .5, det=.12)
add(drone((29, 41, 48, 53), ROOM - 7.4), 7.6, .26); add(drone((33, 45, 57, 61), OLD - ROOM + .6), ROOM, .2); tune(SUN, OLD - .1, .12, .25, (0, 7, 5))
for i in range(int((DIG - OLD) / .28)): add(filt(box((57, 64, 69)[i % 3] + (0, -2, -5, -1)[i // 3 % 4] + .35 * np.sin(i * .6), .5), 400, 2600), OLD + i * .28, .20 if i % 3 == 0 else .11)
add(filt(nz(DIG - OLD), 1500, 5000) * (rng.random(int((DIG - OLD) * SR)) > .97), OLD, .05)
add(drone((28, 40, 47, 52), 8.2), DIG, .28); add(drone((29, 41, 48, 56), 9.2), DIG + 7.8, .3); add(drone((33, 45, 51, 57), AIR - DIG - 16.4), DIG + 16.6, .3)
for a, b, g, st in ((DIG, Wt(9, "carbon"), .15, .5), (Wt(10, "you"), Wt(12, "that") - .2, .2, .42), (Wt(13, "so") - .2, AIR, .3, .25)): [add(heart(), a + i * st, g * (1 if i % 2 == 0 else .6)) for i in range(int((b - a) / st))]
tune(DIG + .25, Wt(9, "carbon") - .2, .05, 1.0); tune(Wt(11, "so"), Wt(12, "that") - .2, .07, .5, det=.3)
for a, ch in ((AIR, (45, 52, 57, 61, 64)), (SAFE, (50, 57, 62, 66)), (Wt(15, "your") - .3, (47, 54, 62, 66)), (Wt(15, "but") - .1, (40, 52, 59, 64))): add(drone(ch, 3.6, 1700), a, .24)
tune(SAFE, LAST - .1, .11, .5, (0, 7, 5)); add(drone((33, 45, 52, 57), D - LAST, 900), LAST, .3); add(box(69, 2.5), Wt(16, "battery"), .16); add(box(64, 2.5), Wt(16, "battery") + .28, .12)
sf.write(f"{out}/music.wav", nrm(Y * (np.minimum(1, t / .05) * np.clip((D - t) / .6, 0, 1))[:, None]) * .8, SR); Y[:] = 0
# ---- effects
def whoosh(d=.4): x = nz(d); q = np.arange(len(x)) / len(x); return np.sin(np.pi * q) ** 2 * ((1 - q) * filt(x, 200, 1000) + q * filt(x, 1500, 6500))
def boom(d=1.6, f=36): u = S(d); return np.tanh(2 * np.sin(TAU * (f * u + 9 * (1 - np.exp(-u / .06)))) * np.exp(-u / (d * .28)))
def metal(f=420, d=1.2): u = S(d); return sum(np.sin(TAU * f * k * u + k) * np.exp(-u / (d * q)) * w for k, q, w in ((1, .3, 1), (1.51, .25, .8), (2.37, .2, .6), (3.83, .12, .5), (5.9, .08, .4)))
def creak(d=1.1): u = S(d); return filt(np.sign(np.sin(TAU * np.cumsum(38 + 26 * np.sin(TAU * 1.3 * u) + 10 * np.sin(TAU * 4 * u)) / SR)), 300, 1600) * np.sin(np.pi * u / d)
breath = lambda d=.9: filt(nz(d), 500, 2600) * np.sin(np.pi * S(d) / d) ** 2
def step(): u = S(.35); return np.sin(TAU * (62 * u + 2.5 * (1 - np.exp(-u / .02)))) * np.exp(-u / .06) + .3 * filt(nz(.35), 120, 900) * np.exp(-u / .03)
def beep(f=3150, d=.1): u = S(d); return np.sin(TAU * f * u) * np.minimum(1, u / .004) * np.minimum(1, (d - u) / .006)
def click(f=1800): u = S(.06); return filt(nz(.06), 700, 7000) * np.exp(-u / .006) + .5 * np.sin(TAU * f * u) * np.exp(-u / .01)
def pop(f=520): u = S(.16); return np.sin(TAU * (f * u + 14 * (1 - np.exp(-u / .03)))) * np.exp(-u / .04)
def burn(d): u = S(d); return filt(nz(d), 90, 800) * (.7 + .3 * filt(nz(d), 0, 9) * 20).clip(.3, 1.4) * np.minimum(1, u / .1) * np.minimum(1, (d - u) / .1)
def room(d, lo=60, hi=260): u = S(d); return filt(nz(d), lo, hi) * np.minimum(1, u / .1) * np.minimum(1, (d - u) / .1)
def chirp(): u = S(.13); return np.sin(TAU * np.cumsum(3400 + 1500 * np.sin(TAU * 11 * u)) / SR) * np.sin(np.pi * u / .13)
def sting(d=1.3): u = S(d); return sum(np.sin(TAU * hz(m) * (1 + .004 * np.sin(TAU * 7 * u)) * k * u) / k for m in (69, 70, 75, 81) for k in (1, 2, 3)) * np.exp(-u / .4) * np.minimum(1, u / .006)
# 0-2 somebody is there, then nobody
add(room(7.2), 0, .35); add(boom(1.8, 34), .02, .9); add(sting(), .03, .10); [add(click(900), i * 1.0 + .5, .07, .5) for i in range(7)]
x = Wt(0, "and") - .05; add(boom(2.2, 31), x, .7); add(creak(1.0), x + .5, .16); w = Wt(0, "end") - .1; add(breath(1.3), w, .3); add(sting(1.6), w + .1, .09); [add(heart(44), w + .1 + i * .44, .5) for i in range(5)]
b = Wt(1, "blink"); add(whoosh(.3), b - .05, .4); add(whoosh(.7), Wt(1, "and") - .25, .45); add(boom(1.2), Wt(1, "and") - .02, .5); add(room(2, 200, 900), Wt(2, "you") - .25, .25)
# 3 footsteps and a headache
a = Wt(3, "then") - .25; [add(step(), a + .06 + i / 6.2 * 1.0, .75 + .05 * i, -.5 + .15 * i) for i in range(5)]; add(creak(1.1), a + .2, .2, .4); q = Wt(3, "upstairs") - .05; [add(step(), q + i / 2.1, .9) for i in range(3)]; h = Wt(3, "headache"); [add(heart(40), h - .1 + i * .7, .7) for i in range(3)]; add(filt(np.sin(TAU * 4200 * S(1.6)), 0) * np.sin(np.pi * S(1.6) / 1.6), h - .2, .05); add(pop(), h, .25)
# 4 the alarm, cut off in the middle
p = Wt(4, "pull") - .2; a = Wt(4, "even") - .25; [add(beep(), a + i / 3.4, .17) for i in range(int((p + .28 - a) * 3.4) + 1)]; add(click(), p + .3, .8); add(click(1200), p + .36, .5); c = Wt(4, "battery") + .1; add(step() * .5 + .5 * np.pad(click(700), (0, int(.35 * SR) - int(.06 * SR))), c, .9)
# 5 outside
add(creak(.9), ROOM + .85, .28); add(whoosh(.8), SUN - .4, .4); add(filt(nz(OLD - SUN), 300, 2500) * .5, SUN, .10); [add(chirp(), SUN + v, .10, pn) for v, pn in ((.1, -.6), (.3, -.6), (.95, .5), (1.12, .5), (1.6, -.3), (2.0, .6))]; add(breath(1.1), SUN + .25, .25); add(pop(700), Wt(5, "fine"), .3)
# 6 1912
add(whoosh(.5), OLD - .25, .35); add(burn(DIG - OLD), OLD, .25); add(pop(400), Wt(6, "nineteen"), .25); g = Wt(6, "same") - .25; add(sting(1.5), g, .11); add(whoosh(1.1), g, .25); add(boom(1.2), Wt(6, "then") - .15, .6); add(burn(2.1), Wt(6, "then") - .15, .5); add(metal(210, 1.2), Wt(6, "then") - .1, .2)
# 7 the flame
n = Wt(8, "and") - .25; add(burn(n - DIG), DIG, .35); add(pop(620), Wt(7, "should"), .3); y = Wt(7, "its"); add(whoosh(.5), y - .1, .45); add(burn(1.1) * np.exp(-S(1.1) / .5), y, .8); add(pop(300), Wt(7, "yellow"), .35)
# 8-9 nest, fumes
[add(filt(nz(.05), 200, 1500) * np.sin(np.pi * S(.05) / .05), n + i * .058, .4 * (1 - i / 18), .6 - i * .05) for i in range(15)]; [add(chirp(), n + .8 + i * .17, .12) for i in range(3)]; z = Wt(8, "pipe") - .3; add(whoosh(1.4), z, .5); add(room(2.4, 100, 700), z, .4); add(boom(1.1), Wt(8, "outside") - .3, .6); add(pop(420), Wt(8, "outside") - .3, .3)
a = Wt(9, "so") - .2; add(whoosh(1.2)[::-1], a, .6); add(room(2.4, 100, 600), a, .4); [add(pop(f), Wt(9, w) - .05, .28) for w, f in (("see", 480), ("smell", 420))]; c = Wt(9, "carbon") - .1; add(boom(2, 30), c, 1.0); add(sting(1.5), c, .07)
# 10 blood
a = Wt(10, "you"); add(breath(1.1), a - .05, .5); v = Wt(10, "and") - .05; e = Wt(11, "so") - .2; add(room(e - v, 50, 320), v, .5); s0 = Wt(10, "seat") - .35; [add(pop(300 + 50 * i), s0 + i * .22, .6, (i - 1.5) * .3) for i in range(4)]; add(whoosh(.5), s0 - .4, .35)
# 11-12 the brain, the coat
u = S(2.9); add(np.sin(TAU * np.cumsum(620 * 2 ** (-u * .55)) / SR) * np.minimum(1, u / .3) * np.exp(-u / 1.6), e, .10); [add(click(2600 + 300 * i), Wt(11, "out") + v, .2, (i % 3 - 1) * .6) for i, v in enumerate((.05, .17, .3, .52, .7))]; i0 = Wt(11, "see"); [add(click(500), i0 + i * .13, .25) for i in range(7)]; add(sting(1.6), i0 + .85, .12); add(boom(1.6, 34), i0 + .87, .8)
k = Wt(12, "that") - .2; add(whoosh(.8), k + .25, .55); add(click(1500), k + .56, .5); add(breath(1.2), Wt(12, "being") - .1, .35); [add(heart(40), Wt(12, "that", 1) + i * .5, .55 - i * .05) for i in range(4)]
# 13 out
o = Wt(13, "so") - .2; [add(step(), o + .1 + i * .19, .5, (i % 2 - .5)) for i in range(6)]; r0 = Wt(13, "the") - .1; [add(step(), r0 + .05 + i * .13, .7, (i % 2 - .5) * .6) for i in range(4)]; d0 = Wt(13, "stairs") + .1; add(creak(.5), d0, .35); add(whoosh(.5), d0 + .05, .6); add(breath(1.0), AIR, .8); add(breath(.9), AIR + 1.0, .5); [add(chirp(), AIR + v, .09, pn) for v, pn in ((.3, -.6), (.5, -.6), (1.1, .5))]
# 14-16 quiet
q = Wt(14, "stop") - .05; [add(step(), q - .16 * (4 - i) * 1.6, .7, -.4 + .2 * i) for i in range(4)]; a = Wt(15, "your") - .3; add(filt(nz(1.8), 300, 2200) * np.sin(np.pi * S(1.8) / 1.8), a, .1); [add(chirp(), a + v, .09, pn) for v, pn in ((.2, .6), (.42, .6), (1.2, -.5))]; add(whoosh(1.0), Wt(15, "but") - .1, .25); add(whoosh(.5), LAST, .3); add(boom(1.5, 36), Wt(16, "battery"), .6); add(click(700), Wt(16, "battery"), .5)
sf.write(f"{out}/sfx.wav", nrm(Y * np.clip((D - t) / .25, 0, 1)[:, None]) * .9, SR); print("audio", D)
