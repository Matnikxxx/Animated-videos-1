#!/usr/bin/env python3
"""Music + effects for the door town, all synthesised. usage: audio.py timing.json out_dir (reads sounds.json from make_story.py)
The tune is built on Mom's knock (one, two-three, four). It is hidden in the scary parts and complete when the door opens."""
import sys, os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../blocky-stories")
from sfx import *
K = Kit(sys.argv[1], seed=147); SN = json.load(open(H + "/sounds.json")); w = [x["s"] for x in K.tm["words"]]; t, at, TAU = K.t, K.at, 2 * np.pi; N = K.noise
env = lambda q, d, a=.08, r=.2: np.minimum(1, q / a) * np.clip((d - q) / r, 0, 1)
def mix(x, y, a, g=1): i = int(a * SR); m = min(len(y), len(x) - i); x[i:i + m] += g * y[:max(0, m)] if m > 0 else 0
def dulc(f, d=1.5): q = tt(d); return sum(np.sin(TAU * f * h * r * q) / h ** 1.1 * np.exp(-q * (1.6 + .9 * h)) for h in range(1, 8) for r in (1, 1.0022)) * np.minimum(1, q / .0015)
def felt(f, d=2.2): q = tt(d); return sum(np.sin(TAU * f * h * np.sqrt(1 + .0004 * h * h) * q) / h ** 2 * np.exp(-q * (1 + .7 * h)) for h in range(1, 6)) * np.minimum(1, q / .008)
def cello(f, d): q = tt(d); v = np.cumsum(f * (1 + .005 * np.sin(TAU * 5.1 * q) * np.minimum(1, q / .4))) / SR; return filt(sum(np.sin(TAU * h * v) / h for h in range(1, 10)), 60, 1500) * np.minimum(1, q / .18) * np.clip((d - q) / .25, 0, 1)
def bassp(f): q = tt(.7); return sum(np.sin(TAU * f * h * q) / h * np.exp(-q * (4 + 3 * h)) for h in range(1, 6)) * np.minimum(1, q / .003)
def wood(f=640): q = tt(.12); return (np.sin(TAU * f * q) + .5 * np.sin(TAU * f * 2.6 * q)) * np.exp(-q / .02)
def low(f, d): q = tt(d); return filt(sum(np.sin(TAU * f * h * r * q) / h for h in range(1, 9) for r in (.994, 1.006)), None, 380) * np.minimum(1, q / .6) * np.clip((d - q) / .6, 0, 1)
b = 60 / 96; bar = 4 * b; KN = (0, 1, 1.5, 2.5)
sneak, day, lull, dread, chase, warm = (np.zeros(K.N) for _ in range(6))
MI = [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]; MA = [[53, 57, 60], [48, 52, 55], [50, 53, 57], [46, 50, 53]]
LT = [(69, 72, 72, 77), (67, 72, 72, 76), (65, 69, 69, 74), (65, 70, 70, 74)]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; m, M, T = MI[k % 4], MA[k % 4], LT[k % 4]
    for s in range(4): K.put(sneak, bassp(mid(m[(0, 2, 1, 2)[s]] - 12)), a + s * b, .3)
    for s, n in zip((.5, 1.5, 1.75, 3.5), (2, 1, 2, 0)): K.put(sneak, dulc(mid(m[n] + 24), .9), a + s * b, .035)
    for s in KN: K.put(sneak, wood(520), a + s * b, .05)
    for s in range(4): K.put(day, bassp(mid(M[0] - 12 if s % 2 == 0 else M[2] - 12)), a + s * b, .3)
    for s in range(8): K.put(day, dulc(mid(M[(0, 2, 1, 2, 0, 1, 2, 1)[s]] + 12), .8), a + s * b / 2, .045)
    for s in (1, 3): [K.put(day, dulc(mid(n + 12), .3), a + s * b, .03) for n in M]
    for B, v in ((lull, 1), (warm, 1.1)):
        for s, n in zip(KN, T): K.put(B, felt(mid(n)), a + s * b, .2 * v)
        for n in M: K.put(B, felt(mid(n - 12)), a, .09 * v)
    for s in range(8): K.put(warm, dulc(mid(M[(0, 1, 2, 1, 2, 1, 0, 2)[s]] + 12)), a + s * b / 2, .04)
    for n in M: K.put(warm, cello(mid(n), bar + .2), a, .035)
    K.put(warm, cello(mid(M[0] - 12), bar + .2), a, .07); K.put(warm, cello(mid(T[3]), bar * .9), a, .035); K.put(lull, cello(mid(M[0]), bar + .2), a, .03)
    for n in (38, 39 if k % 2 else 45): K.put(dread, low(mid(n), bar + .6), a, .09)
    for s in (0, .33, 2, 2.33): K.put(dread, K.thud()[:int(.3 * SR)], a + s * b, .2)
    K.put(dread, cello(mid((62, 63, 61, 62)[k % 4]), bar), a, .03)
    for s in range(16): K.put(chase, filt(cello(mid((38, 38, 41, 38, 43, 38, 41, 44)[s % 8] + (0, 1, 3, 5)[k % 4]), .16), 80, 1200), a + s * b / 4, .19 if s % 4 == 0 else .12)
    for s in range(4): K.put(chase, K.thud()[:int(.3 * SR)], a + s * b, .3)
g = lambda i, j, f=.3: gate(t, w[i], w[j] if j < len(w) else K.dur + 9, f)
gN = np.maximum.reduce([np.where(t < w[86], np.clip((w[86] - t) / .2, 0, 1), 0), g(359, 376, .1) * 0, g(456, 460, .1)]); gD = np.maximum.reduce([g(86, 128), g(427, 438), g(460, 999, .1)]); gL = np.maximum(g(128, 164), g(438, 456)); gS = np.maximum.reduce([g(164, 285, .6), g(336, 376, .5) * .7]); gC = g(285, 305, .15); gW = g(383, 427, .5)
hush = np.ones(K.N)
for i, j, v in ((57, 65, .55), (84, 86, .97), (142, 148, .6), (252, 255, .8), (276, 279, .7), (304, 336, .93), (351, 363, .95), (375, 383, .98), (446, 451, .5), (456, 460, .3)): hush *= 1 - v * g(i, j, .08)
music = (gN * sneak + gD * day * .95 + gL * lull * 1.1 + gS * dread * 1.1 + gC * chase * 1.05 + gW * warm * 1.05) * hush * np.clip(t / .05, 0, 1) * np.clip((K.dur - t) / .9, 0, 1)
# --- effects
def knock(): q = tt(.4); return 1.2 * np.sin(TAU * (95 + 60 * np.exp(-q / .01)) * q) * np.exp(-q / .055) + .6 * np.sin(TAU * 310 * q) * np.exp(-q / .02) + .5 * filt(N(.4), 300, 3000) * np.exp(-q / .006)
def knock3(): x = np.zeros(int(1.1 * SR)); [mix(x, knock(), i * .2) for i in range(3)]; return x
def night(d): d += .3; q = tt(d); c = sum(np.sin(TAU * f * q) * (np.sin(TAU * r * q) > .2) for f, r in ((3900, 7.1), (4350, 5.3))); return .16 * filt(c, 2000, 7000) * env(q, d) + .5 * filt(N(d), 100, 600) * env(q, d)
def hum(d): d = min(d + .3, 3); q = tt(d); return sum(np.sin(TAU * np.cumsum(f * (1 + .02 * np.sin(TAU * 3.3 * q + f))) / SR) for f in (110, 116.5, 164.8, 233)) * env(q, d, .25, .4)
def callers(d): d = min(d + .3, 3); q = tt(d); x = np.zeros(len(q)); [x.__iadd__(filt(np.sign(np.sin(TAU * np.cumsum(f * (1 + .12 * np.sin(TAU * r * q))) / SR)), F * .85, F * 1.15) * (.5 + .5 * np.sin(TAU * r * 1.7 * q + f))) for f, r, F in ((180, .9, 700), (240, 1.3, 1100), (310, .7, 850), (150, 1.6, 500))]; return x * env(q, d, .2, .3)
def chorus(d): return callers(d + .4)
def bong(k=1., d=3.2): return bell(196 * k, d) + .7 * bell(98 * k, d) + .4 * filt(N(d), 600, 5000) * np.exp(-tt(d) / .02)
def bigbong(): q = tt(4); x = bong(.75, 4) + .9 * np.sin(TAU * 49 * q) * np.exp(-q / 1.2); return np.tanh(1.3 * x) * (1 + .15 * np.sin(TAU * 4 * q))
def far(x): return filt(x, None, 900)
def woof(): x = np.zeros(int(.6 * SR)); q = tt(.16); y = filt(np.sign(np.sin(TAU * np.cumsum(330 - 900 * q) / SR)) + .4 * N(.16), 250, 1500) * np.sin(np.pi * q / .16); [mix(x, y, a) for a in (0, .26)]; return x
def meow(): q = tt(.7); f = 520 + 380 * np.sin(np.pi * np.minimum(1, q / .55)) - 120 * q; return filt(sum(np.sin(TAU * h * np.cumsum(f) / SR) / h for h in range(1, 8)), 400, 3500) * np.sin(np.pi * q / .7) ** .7
def birds(d): d += .2; q = tt(d); x = .3 * filt(N(d), 200, 1500) * env(q, d); c = tt(.15); [mix(x, np.sin(TAU * np.cumsum(3000 + 800 * np.sin(TAU * 14 * c)) / SR) * np.sin(np.pi * c / .15), K.rng.uniform(0, max(.01, d - .2)), .35) for _ in range(int(d * 2) + 1)]; return x
def tuba(): x = np.zeros(int(.9 * SR)); [mix(x, bassp(mid(m)) * 1.2, i * .22) for i, m in enumerate((38, 32))]; return x
def slide(): q = tt(.5); return filt(N(.5), 400, 3000) * np.sin(np.pi * q / .5)
def clunk(): q = tt(.3); return np.sin(TAU * 180 * q) * np.exp(-q / .03) + .5 * np.sin(TAU * 1450 * q) * np.exp(-q / .02) + .5 * filt(N(.3), 800, 5000) * (np.exp(-q / .006) + .7 * np.exp(-np.abs(q - .07) / .006))
def creak(): q = tt(.9); return filt(np.sign(np.sin(TAU * np.cumsum(120 + 110 * np.sin(TAU * .6 * q)) / SR)) * (np.sin(TAU * 29 * q) > -.1), 250, 2000) * np.sin(np.pi * q / .9)
def wind(d): d += .3; q = tt(d); return filt(N(d), 200, 1100) * (.6 + .4 * np.sin(TAU * .8 * q)) * env(q, d, .2, .3)
def beep(f=1320): q = tt(.13); return np.sin(TAU * f * q) * np.sin(np.pi * q / .13) ** .5
def beepoff(): return np.concatenate([beep(1320), beep(990), beep(660)])
def shout(): x = K.crowd(.9).copy(); mix(x, callers(.5), 0, .5); return x
def laugh(d): d = min(d, 1.4); return K.crowd(d) * (.35 + .65 * (np.sin(TAU * 6.5 * tt(d)) > 0))
def rope(): q = tt(.5); return filt(N(.5), 500, 2500) * (np.sin(TAU * 21 * q) > 0) * np.sin(np.pi * q / .5)
def thumpy(d): d = min(d, 3); x = np.zeros(int((d + .4) * SR)); [mix(x, K.thud()[:int(.35 * SR)], a) for a in np.arange(0, d, .3125)]; return x
def radio(d): d = min(d + .2, 3); x = np.zeros(int(d * SR)); [mix(x, dulc(mid((65, 69, 72, 74, 72, 69)[i % 6]), .3), i * .156) for i in range(int(d / .156))]; return filt(np.tanh(3 * x), 400, 2600) + .06 * filt(N(d), 1000, 5000)
def rumble(d): d += .5; q = tt(d); return filt(N(d), 25, 160) * env(q, d) * 2
def squish(): q = tt(.3); return (np.sin(TAU * np.cumsum(300 - 500 * q) / SR) + .6 * filt(N(.3), 300, 1500)) * np.sin(np.pi * q / .3)
def munch(d): x = np.zeros(int(max(.5, min(d, 1.5)) * SR)); [mix(x, filt(N(.09), 500, 3500) * np.hanning(int(.09 * SR)), a) for a in np.arange(0, len(x) / SR - .1, .2)]; return x
def pch(ms, d=1.6): return sum(felt(mid(m), d) for m in ms)
def pianoroll(): x = np.zeros(int(1.6 * SR)); [mix(x, felt(mid(45 + 2 * i), .7), i * .055, .6) for i in range(16)]; return x + .3 * rumble(1.1)[:len(x)]
def march(d): d = min(d + .3, 3); x = np.zeros(int(d * SR)); [mix(x, filt(N(.14), 80, 900) * np.exp(-tt(.14) / .03), a + K.rng.uniform(-.03, .03)) for a in np.arange(.04, d - .15, .42) for _ in range(4)]; return x
def drum(d): x = np.zeros(int((d + .4) * SR)); [mix(x, K.thud()[:int(.3 * SR)], a) for a in np.arange(0, d, .156)]; return x
def rise(d): d = max(.7, min(d, 1.8)); q = tt(d); return (np.sin(TAU * np.cumsum(180 * 4 ** (q / d)) / SR) + .5 * filt(N(d), 600, 5000)) * (q / d) ** 1.5
def glass(): x = np.zeros(int(1.2 * SR)); mix(x, filt(N(.2), 2500, 11000) * np.exp(-tt(.2) / .04), 0); [mix(x, np.sin(TAU * K.rng.uniform(2200, 6500) * tt(.25)) * np.exp(-tt(.25) / .05), K.rng.uniform(0, .8), K.rng.uniform(.15, .5)) for _ in range(26)]; return x
def screech(d): d = max(1, min(d, 2)); q = tt(d); return filt(sum(np.sign(np.sin(TAU * np.cumsum(f * (1 + .06 * np.sin(TAU * 17 * q) - .25 * q / d)) / SR)) for f in (880, 1050, 1320)), 700, 5000) * env(q, d, .03, .4)
def fall(): q = tt(.6); return np.concatenate([np.sin(TAU * np.cumsum(1100 - 1300 * q) / SR) * np.sin(np.pi * q / .6) * .5, K.thud()])
def heart(d): x = np.zeros(int((d + .3) * SR)); [mix(x, np.sin(TAU * 50 * tt(.17)) * np.sin(np.pi * tt(.17) / .17), a + o, v) for a in np.arange(0, d, .7) for o, v in ((0, 1), (.2, .7))]; return x
def slam(): x = K.thud() * 1.3; x[:len(clunk())] += clunk(); return x
def mumble(): x = np.zeros(int(.7 * SR)); q = tt(.12); [mix(x, filt(np.sign(np.sin(TAU * f * q)), 200, 800) * np.sin(np.pi * q / .12), i * .14) for i, f in enumerate((210, 180, 230, 170))]; return x
def none(): return np.zeros(8)
P = {"night": (night, .16), "knock3": (knock3, .55), "knock": (knock, .6), "hum": (hum, .10), "bellfar": (lambda: far(bong()), .16), "bongfar": (lambda: far(bong(.89)), .22), "bong": (bong, .22), "bigbong": (bigbong, .5), "steps": (lambda d: K.steps(d, 3), .3), "run": (lambda d: K.steps(d, 5), .42), "stairs": (lambda d: K.steps(d, 6), .42), "callers": (callers, .13), "chorus": (chorus, .17), "pop_a": (pop, .28), "pop_b": (lambda: bub(700), .35), "woof": (woof, .28), "day": (birds, .07), "tuba": (tuba, .5), "ding": (lambda: ding(1568, .9), .2), "slide": (slide, .2), "hit": (K.thud, .7), "clunk": (clunk, .32), "creak": (creak, .11), "wind": (wind, .16), "whoosh": (K.whoosh, .28), "beep": (beep, .12), "beepoff": (beepoff, .13), "shout": (shout, .3), "laugh": (laugh, .3), "rope": (rope, .14), "memory": (lambda: shimmer(1.2), .09), "thumpy": (thumpy, .3), "chord": (lambda: pch((65, 69, 72, 77), 2.2), .2), "chordlow": (lambda: pch((38, 45, 50, 53), 2), .3), "meow": (meow, .16), "radio": (radio, .15), "radiofar": (lambda d: far(radio(d)), .3), "rumble": (rumble, .25), "boom": (lambda: np.tanh(2 * far(bong(.4, 2))), .45), "sparkle": (lambda: shimmer(.8), .16), "squish": (squish, .3), "munch": (munch, .4), "pianochord": (lambda: pch((48, 49, 54, 60, 61)), .28), "pianoroll": (pianoroll, .3), "thud": (K.thud, .7), "march": (march, .4), "drum": (drum, .3), "rise": (rise, .13), "glass": (glass, .28), "screech": (screech, .11), "fall": (fall, .4), "heart": (heart, .7), "sting": (K.sting, .3), "panic": (lambda d: K.crowd(min(d + .3, 2), "gasp"), .3), "slam": (slam, .6), "quiet": (none, 0), "click": (lambda: bub(1700), .35), "cheer": (lambda d: K.crowd(min(d + .4, 2.6)), .2), "mumble": (mumble, .28)}
for n, a, d in SN:
    f, v = P[n]
    try: x = f(max(.25, d))
    except TypeError: x = f()
    assert np.isfinite(x).all(), n
    at(x, a, v)
K.fx *= np.clip((K.dur - .7 - t) / .5, 0, 1); K.save(sys.argv[2], music, K.fx)
