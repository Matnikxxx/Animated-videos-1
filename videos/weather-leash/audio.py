#!/usr/bin/env python3
"""Music + effects for "weather on a leash", all synthesised. usage: audio.py timing.json out_dir (reads sounds.json from make_story.py)"""
import sys, os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../blocky-stories")
from sfx import *
K = Kit(sys.argv[1], seed=91); SN = json.load(open(H + "/sounds.json")); w = [x["s"] for x in K.tm["words"]]; t, at, TAU = K.t, K.at, 2 * np.pi
def kal(f, d=1.1): q = tt(d); return (np.sin(TAU * f * q) + .35 * np.sin(TAU * f * 2.92 * q) * np.exp(-q / .05) + .2 * np.sin(TAU * f * 5.8 * q) * np.exp(-q / .02)) * np.exp(-q / .28) * np.minimum(1, q / .002)
def clar(f, d): q = tt(d); v = 1 + .0035 * np.sin(TAU * 5 * q) * np.minimum(1, q / .3); p = TAU * np.cumsum(f * v) / SR; return (np.sin(p) + .42 * np.sin(3 * p) + .2 * np.sin(5 * p) + .06 * np.sin(7 * p)) * np.minimum(1, q / .03) * np.clip((d - q) / .06, 0, 1)
def tuba(f, d): q = tt(d); return filt(sum(np.sin(TAU * f * h * q) / h for h in range(1, 7)), None, 420) * np.minimum(1, q / .025) * np.exp(-q / .35) * np.clip((d - q) / .05, 0, 1)
def box(f, d=1.8): q = tt(d); return (np.sin(TAU * f * q) + .3 * np.sin(TAU * 3.01 * f * q) * np.exp(-q / .15) + .12 * np.sin(TAU * 6.2 * f * q) * np.exp(-q / .04)) * np.exp(-q / .55) * np.minimum(1, q / .002)
def oo(f, d): q = tt(d); x = sum(np.sin(TAU * np.cumsum(f * r * (1 + .004 * np.sin(TAU * 4.8 * q + r))) / SR * h) / h ** 1.6 for r in (.996, 1, 1.005) for h in (1, 2, 3)); return x * np.minimum(1, q / .5) * np.clip((d - q) / .7, 0, 1)
b = 60 / 104; bar = 4 * b; town, fogm, lampm, big = (np.zeros(K.N) for _ in range(4))
CH = [[53, 57, 60], [58, 62, 65], [55, 58, 62], [48, 52, 55]]; TN = [[(0, 72), (.75, 77), (1.5, 76), (2, 72), (3, 69)], [(0, 70), (1, 74), (1.75, 72), (2.5, 70)], [(0, 67), (.75, 70), (1.5, 74), (2.5, 72), (3.25, 70)], [(0, 72), (1, 67), (2, 64), (3, 67)]]
FG = [[53, 60, 65, 69], [50, 57, 62, 65], [58, 62, 65, 69], [48, 55, 60, 64]]; FT = [[(0, 81), (2, 84), (3, 81)], [(0, 77), (2, 76), (3, 74)], [(0, 74), (1, 77), (2, 82)], [(0, 79), (3, 76)]]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; c = CH[k % 4]; g = FG[k % 4]
    for s, m in ((0, c[0] - 12), (2, c[2] - 24)): K.put(town, tuba(mid(m), b * .9), a + s * b, .34)
    for s in range(8): K.put(town, kal(mid(c[(0, 1, 2, 1, 0, 2, 1, 2)[s]] + 12), .8), a + s * b / 2 + (.05 if s % 2 else 0), .15)
    for s, m in TN[k % 4]: K.put(town, clar(mid(m), b * .62), a + s * b, .055)
    for B, v in ((fogm, 1), (big, 1.15)):
        for m in g: K.put(B, oo(mid(m), bar + .7), a, .022 * v)
        for s, m in FT[k % 4]: K.put(B, box(mid(m)), a + s * b, .13 * v)
    for s in range(8): K.put(big, kal(mid(g[(0, 2, 1, 3, 2, 1, 3, 2)[s]] + 12), .9), a + s * b / 2, .12)
    K.put(big, oo(mid(g[0] - 12), bar + .7), a, .09); [K.put(big, clar(mid(m - 12), b * .95 * (1 if s < 3 else 1)), a + s * b, .05) for s, m in FT[k % 4]]
    for s in range(4): K.put(lampm, filt(oo(mid((29, 29, 30, 28)[k % 4] + 12), .55), None, 500), a + s * b, .5 if s in (0, 2) else .3)
    for m in (53, 54, 60): K.put(lampm, oo(mid(m), bar + .7), a, .02)
g = lambda i, j, f=.35: gate(t, w[i] if isinstance(i, int) else i, w[j] if isinstance(j, int) else j, f)
gF = np.maximum.reduce([g(89, 107), g(120, 126), g(139, 192, .6), g(281, 291), g(300, 318), g(351, 363), g(363, 401, .6), g(408, 418)]); gL = np.maximum(g(192, 281, .5), g(339, 351)); gB = np.maximum(g(323, 339, .5), g(418, K.dur + 3, .15)); gA = np.clip(1 - gF - gL - gB, 0, 1) * (1 - g(291, 339, .3)); gA *= 1 - g(192, 351, .3)
hush = (1 - .95 * g(w[38] - .1, w[52] - .2, .12)) * (1 - .97 * g(w[318] - .2, w[323] - .02, .08)) * (1 - .9 * g(w[371], w[377], .15)) * (1 - .92 * g(w[417] - .05, w[420] + .1, .06)) * (1 - .9 * g(w[212] - .1, w[216], .1))
music = (gA * town + gF * fogm * 1.25 + gL * lampm * 1.1 + gB * big * 1.1) * hush * np.clip(t / .1, 0, 1) * np.clip((K.dur - t) / .9, 0, 1)
N = K.noise; env = lambda q, d, a=.08, r=.2: np.minimum(1, q / a) * np.clip((d - q) / r, 0, 1)
def street(d): q = tt(d); x = .5 * filt(N(d), 200, 1600) * env(q, d); [K.put(x, .0 * bub(), 0) for _ in ()]; y = np.zeros(len(q)); [y.__setitem__(slice(i, min(len(y), i + len(c))), y[i:i + len(c)] + c[:len(y) - i]) for i, c in ((int(K.rng.uniform(0, max(.01, d - .3)) * SR), chirp()) for _ in range(int(d * 1.6)))]; return x + y
def chirp(): q = tt(.16); return np.sin(TAU * np.cumsum(2900 + 900 * np.sin(TAU * 13 * q)) / SR) * np.sin(np.pi * q / .16) * .35
def wind(d, lo=250, hi=1400): q = tt(d); return filt(N(d), lo, hi) * (.6 + .4 * np.sin(TAU * .9 * q + 1)) * env(q, d, .15, .3) + .25 * np.sin(TAU * np.cumsum(520 + 130 * np.sin(TAU * .7 * q)) / SR) * filt(N(d), None, 20) * 4 * env(q, d)
def fire(d): q = tt(d); x = .35 * filt(N(d), 60, 500) * env(q, d); [K.rng.random() for _ in range(3)]; n = int(d * 14); [x.__setitem__(slice(i, i + 200), x[i:i + 200] + np.hanning(200)[:len(x[i:i + 200])] * K.rng.uniform(.3, 1.2) * K.rng.choice((-1, 1))) for i in (K.rng.uniform(0, max(.01, d - .02), n) * SR).astype(int)]; return x
def rain(d): q = tt(d); return filt(N(d), 900, 8000) * env(q, d)
def zap(): q = tt(.4); return filt(np.sign(np.sin(TAU * 95 * q)) * (N(.4) * .8 + 1), 700, 7000) * (np.sin(TAU * 27 * q) > -.3) * np.exp(-q / .13)
def creak(): q = tt(.8); return filt(np.sign(np.sin(TAU * np.cumsum(150 + 90 * np.sin(TAU * .8 * q)) / SR)) * (np.sin(TAU * 33 * q) > -.2), 250, 2200) * np.sin(np.pi * q / .8)
def stomp(): q = tt(1.1); return 1.3 * np.sin(TAU * (34 + 40 * np.exp(-q / .05)) * q) * np.exp(-q / .3) + .5 * filt(N(1.1), 60, 900) * np.exp(-q / .1)
def hum(d): d = min(d, 3); q = tt(d); return (sum(np.sin(TAU * f * q) for f in (87.3, 88.1, 174.6, 262)) * .5 + .15 * np.sin(TAU * 1310 * q)) * env(q, d, .1, .3)
def lampcome(): q = tt(1.6); return filt(sum(np.sign(np.sin(TAU * f * q)) for f in (43.7, 65.4, 69.3, 87.3)), 40, 700) * np.minimum(1, q / .05) * np.exp(-q / .7)
def suck(): q = tt(.9); return (filt(N(.9), 400, 4000) + .6 * np.sin(TAU * np.cumsum(300 * 8 ** (q / .9)) / SR)) * (q / .9) ** 1.5 * np.clip((.9 - q) / .03, 0, 1)
def heart(d): q = tt(d); x = np.zeros(len(q)); [K_put(x, np.sin(TAU * 52 * tt(.16)) * np.sin(np.pi * tt(.16) / .16), a + o, g) for a in np.arange(0, d, .72) for o, g in ((0, 1), (.2, .7))]; return x
def K_put(x, y, a, g): i = int(a * SR); m = min(len(y), len(x) - i); x[i:i + m] += g * y[:max(0, m)] if m > 0 else 0
def clang(): q = tt(1); return sum(np.sin(TAU * f * q) * np.exp(-q / (.25 / (i + 1))) for i, f in enumerate((410, 1130, 1990, 2710))) + .4 * filt(N(1), 800, 5000) * np.exp(-q / .03)
def squish(): q = tt(.35); return (np.sin(TAU * np.cumsum(330 - 190 * q / .35 + 60 * np.sin(TAU * 14 * q)) / SR) * .8 + .5 * filt(N(.35), 300, 1500)) * np.sin(np.pi * q / .35)
def baby(): return np.concatenate([clar(mid(m), .1) * .8 for m in (84, 88, 86, 91)])
def bells(): x = np.zeros(int(2.4 * SR)); [K_put(x, bell(f, 1.6), i * .3, 1) for i, f in enumerate((784, 659, 587, 523, 784))]; return x
def crash(): q = tt(1); return filt(N(1), 200, 5000) * np.exp(-q / .16) + sum(np.sin(TAU * f * q) * np.exp(-q / .06) for f in (310, 540, 890)) * .6
def drop(): x = np.zeros(int(1.1 * SR)); [K_put(x, filt(N(.08), 300, 2600) * np.exp(-tt(.08) / .02), K.rng.uniform(0, .9), K.rng.uniform(.5, 1)) for _ in range(12)]; return x
def swell(): q = tt(1.3); return (filt(N(1.3), 200, 2500) * .5 + sum(np.sin(TAU * mid(m) * q) for m in (53, 60, 65, 69, 72)) * .3) * (q / 1.3) ** 1.2 * np.clip((1.3 - q) / .3, 0, 1)
def laugh(d): return K.crowd(min(d, 1.4)) * (.35 + .65 * (np.sin(TAU * 6.5 * tt(min(d, 1.4))) > 0))
def band(d): x = np.zeros(int(min(d + 1.2, 3) * SR)); [K_put(x, tuba(mid((41, 48)[i % 2]), .3), i * b / 2, 1) for i in range(9)]; return x
def rise(): q = tt(.7); return np.sin(TAU * np.cumsum(220 * 3 ** (q / .7)) / SR) * np.sin(np.pi * q / .7)
def hopp(): q = tt(.22); return np.sin(TAU * np.cumsum(300 + 1500 * q) / SR) * np.exp(-q / .08)
def chord(): x = np.zeros(int(2.5 * SR)); [K_put(x, box(mid(m), 2), i * .09, 1) for i, m in enumerate((65, 69, 72, 77, 81))]; return x
def flt(): q = tt(1.1); return np.sin(TAU * np.cumsum(500 * 2 ** (1.3 * q)) / SR) * np.exp(-q / .5) * np.minimum(1, q / .05)
P = {"street": (street, .07), "fire": (fire, .10), "hum": (hum, .16), "pop_a": (pop, .3), "pop_b": (lambda: bub(700), .35), "pop_c": (lambda: bub(1100), .35), "creak": (creak, .11), "windlow": (lambda d: wind(d, 120, 700), .14), "memory": (lambda: shimmer(1.2), .10), "whoosh": (K.whoosh, .3), "cheer": (lambda d: K.crowd(min(d + .4, 2.6)), .16), "heart": (heart, .55), "sun": (lambda: chord()[:int(1.2 * SR)], .09), "wind": (wind, .3), "zap": (zap, .14), "ding": (lambda: ding(1568, .9), .22), "thunder": (K.thunder, .34), "sparkle": (lambda: shimmer(.8), .18), "winter": (lambda d: wind(d, 300, 1500), .09), "hit": (K.thud, .7), "tuba": (lambda: tuba(mid(34), .6), .5), "squish": (squish, .34), "clang": (clang, .17), "panic": (lambda d: K.crowd(min(d + .3, 2), "gasp"), .3), "gasp": (lambda: K.crowd(.9, "gasp"), .32), "suck": (suck, .28), "windbig": (lambda d: wind(d + .3, 90, 1800), .55), "crash": (crash, .3), "steps": (lambda d: K.steps(d, 3), .3), "swell": (swell, .3), "fogrush": (lambda d: wind(d + .3, 150, 900), .32), "baby": (baby, .14), "chord": (chord, .14), "rise": (rise, .16), "click": (lambda: bub(1700), .4), "float": (flt, .16), "hopp": (hopp, .3), "bells": (bells, .13), "rain": (rain, .12), "laugh": (laugh, .3), "band": (band, .25), "transition": (K.whoosh, .25), "lampcome": (lampcome, .5), "steam": (lambda d: filt(N(d), 2500, 9000) * env(tt(d), d, .05, .4), .07), "boom": (stomp, .8), "stomp": (stomp, .75), "drop": (drop, .5)}
for n, a, d in SN:
    f, v = P[n]
    try: x = f(max(.25, d))
    except TypeError: x = f()
    at(x, a, v)
K.fx *= np.clip((K.dur - .7 - t) / .5, 0, 1); K.save(sys.argv[2], music, K.fx)
