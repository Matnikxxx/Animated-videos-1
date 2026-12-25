#!/usr/bin/env python3
"""Music + effects for the promise town. usage: audio.py timing.json cues.json out_dir"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1], seed=51); C = json.load(open(sys.argv[2])); L, E, W, t, at = K.L, K.E, K.W, K.t, K.at; TAU = 2 * np.pi
def celesta(f, d=1.6): q = tt(d); return (np.sin(TAU * f * q) + .45 * np.sin(TAU * 4 * f * q) * np.exp(-q / .12) + .2 * np.sin(TAU * 2 * f * q)) * np.exp(-q / (d * .28)) * np.minimum(1, q / .003)
def harp(f, d=1.4): q = tt(d); return sum(np.sin(TAU * f * h * q) / h ** 1.9 * np.exp(-q * (1.6 + 1.5 * h)) for h in range(1, 7)) * np.minimum(1, q / .004)
def strings(f, d): q = tt(d); v = 1 + .004 * np.sin(TAU * 5 * q); return filt(sum(np.sign(np.sin(TAU * np.cumsum(f * r * v) / SR)) for r in (.997, 1, 1.004)), 90, 2200) * np.minimum(1, q / .35) * np.clip((d - q) / .4, 0, 1) * .4
kick = (lambda q: np.sin(TAU * (48 * q + 6 * (1 - np.exp(-q / .03)))) * np.exp(-q / .16))(tt(.45)); clap = filt(K.noise(.16), 900, 5500) * np.exp(-tt(.16) / .04); hat = filt(K.noise(.06), 7000) * np.exp(-tt(.06) / .014)
# magic: celesta and harp for the town; low: lonely harp and cello for Juno; walk: ticking strings for the forest and canyon; big: everybody, for the bridge
b = 60 / 104; bar = 4 * b; magic, low, walk, big = (np.zeros(K.N) for _ in range(4))
CH = [[62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64]]; MN = [[59, 62, 66], [55, 59, 62], [52, 55, 59], [54, 58, 61]]
ME = [[78, None, 81, 78, 86, None, 81, None], [78, None, 74, 78, 83, None, 78, None], [79, None, 83, 79, 86, None, 83, 79], [81, None, 85, 81, 88, None, 85, None]]; MB = [[86, None, None, 85, 86, None, 90, None], [88, None, 86, None, 83, None, None, None], [83, None, None, 81, 83, None, 86, None], [88, None, 85, None, 81, None, None, None]]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; c = CH[k % 4]; m = MN[k % 4]
    for i in range(8):
        n = ME[k % 4][i]; o = a + i * b / 2
        if n: K.put(magic, celesta(mid(n)), o, .17); K.put(big, celesta(mid(n + (12 if i % 4 == 0 else 0))), o, .10)
        K.put(magic, harp(mid(c[(0, 1, 2, 1)[i % 4]] + 12 * (i // 4) - 12)), o, .24); K.put(big, harp(mid(c[(0, 1, 2, 1)[i % 4]])), o, .22); K.put(walk, strings(mid(m[0] - 24 + (12 if i % 2 else 0)), b * .42), o, .20); K.put(walk, hat, o, .10)
        if MB[k % 4][i]: K.put(big, strings(mid(MB[k % 4][i] - 12), b * 1.4), o, .16)
    for i in (0, 3, 6): K.put(low, harp(mid(m[(i // 3) % 3] + (12 if i == 6 else 0)), 2.6), a + i * b / 2, .36)
    K.put(low, strings(mid(m[0] - 12), bar + .3), a, .10); K.put(low, celesta(mid(m[2] + 12), 2.4), a + 2.5 * b, .10); K.put(magic, sum(pad(mid(x), bar + .3) for x in c), a, .025); K.put(walk, sum(strings(mid(x), bar + .3) for x in m), a, .045); K.put(big, sum(strings(mid(x), bar + .3) for x in c), a, .10); K.put(big, strings(mid(c[0] - 24), bar + .2), a, .16)
    for i in range(4): K.put(big, kick, a + i * b, .6 if i % 2 == 0 else .3); K.put(walk, kick, a + i * b, .34 if i in (0, 2) else 0); K.put(magic, hat, a + (i + .5) * b, .07)
    for i in (1, 3): K.put(big, clap, a + i * b, .22); K.put(magic, clap, a + i * b, .05)
g = lambda a, z, f=.4: gate(t, a, z, f); mid12 = (E(11) + L(12)) / 2
gL = np.maximum.reduce([g(W(4, "But"), L(5)), g(W(6, "Who"), W(8, "Through")), g(L(12), L(14) - .1), g(W(14, "And", 1), W(15, "And")), g(W(19, "And", 1), W(20, "Im"))]); gW = np.maximum.reduce([g(W(8, "Through") - .2, L(12)), g(L(14) - .1, W(14, "And", 1))]); gB = np.maximum.reduce([g(W(16, "Hundreds") - .1, W(19, "And", 1)), g(W(20, "Im"), K.dur + 2)]); gM = np.clip(1 - gL - gW - gB, 0, 1)
hush = (1 - .92 * g(W(1, "black") - .15, W(1, "sees") + .2, .12)) * (1 - .9 * g(W(7, "On") - .1, W(7, "me") + .5, .1)) * (1 - .92 * g(W(14, "Ill") - .15, W(15, "Then"), .15)) * (1 - .8 * g(W(20, "empty") - .1, W(20, "So") + .1, .15))
music = (gM * magic * 1.1 + gL * low * 1.2 + gW * walk * 1.05 + gB * big * .92) * hush * np.clip(t / .12, 0, 1) * np.clip((K.dur - t) / 1.0, 0, 1)
fx = K.fx; night = g(L(8) + 1, L(15)); fx += filt(K.noise(K.dur + .1)[:K.N], 200, 1200) * .02 * night; fx += np.sin(TAU * 4300 * t) * (np.sin(TAU * 17 * t) > .3) * (np.sin(TAU * .8 * t) > .1) * .006 * night
for c, _ in C["cuts"][1:]: at(K.whoosh(), c - .25, .12)
def zip_(): q = tt(.8); f = 500 * 2 ** (2.2 * np.minimum(1, q / .45)); return (np.sin(TAU * np.cumsum(f) / SR) + .5 * np.sin(TAU * 1.5 * np.cumsum(f) / SR)) * np.exp(-q / .3) * np.minimum(1, q / .02) + .4 * np.pad(ding(2349, .4), (int(.4 * SR), 0))[:len(q)]
def twang(): q = tt(1.2); f = 110 * (1 + .25 * np.exp(-q / .05)); return sum(np.sin(TAU * h * np.cumsum(f) / SR) / h * np.exp(-q * (2 + h)) for h in range(1, 9))
def many(): x = np.zeros(int(1.9 * SR)); z = zip_(); [K.put(x, z * (.5 + .5 * K.rng.random()), i * .11, 1) for i in range(10)]; return x
def rust(): q = tt(1.1); return filt(K.noise(1.1), 1800, 8000) * np.sin(np.pi * q / 1.1) * (.5 + .5 * np.sin(TAU * 9 * q))
def creak(): q = tt(1.0); f = 170 + 90 * np.sin(TAU * .9 * q); return filt(np.sign(np.sin(TAU * np.cumsum(f) / SR)) * (np.sin(TAU * 27 * q) > -.2), 300, 2600) * np.sin(np.pi * q)
def crash(): return sum(np.pad(K.thud(), (int(i * .13 * SR), int((.9 - i * .13) * SR))) * (1 - i * .12) for i in range(6)) + .4 * filt(K.noise(1.5), 200, 3500) * np.exp(-tt(1.5) / .4)
def dim(): q = tt(1.3); return np.sin(TAU * np.cumsum(620 * np.exp(-q / .6)) / SR) * np.exp(-q / .5)
def hammer(): q = tt(.25); return (np.sin(TAU * 240 * q) + .6 * np.sin(TAU * 610 * q)) * np.exp(-q / .03) + .5 * filt(K.noise(.25), 1000, 5000) * np.exp(-q / .015)
def warm(): q = tt(2.2); return sum(np.sin(TAU * mid(n) * q) * np.exp(-q / .9) * (q > i * .07) for i, n in enumerate((74, 78, 81, 86))) * np.minimum(1, q / .02)
def fall(): q = tt(2.0); return filt(K.noise(2.0), 150, 2500) * np.sin(np.pi * q / 2.0) ** .7
P = dict(zip=(zip_, .2), ding=(lambda: ding(1760, 1), .3), snap=(lambda: K.sting(92, 1.5), .35), pop=(pop, .4), pile=(rust, .22), creak=(creak, .14), laugh=(lambda: K.crowd(1.2, "cheer"), .16), dim=(dim, .32), wood=(lambda: K.steps(1.4, 2.6), .28), fall=(fall, .25), crash=(crash, .4), sting=(lambda: K.sting(110, 1.6), .28), warm=(warm, .2), hammer=(hammer, .4), door=(crash, .5), many=(many, .16), twang=(twang, .4), cheer=(lambda: K.crowd(2.0), .26))
for a, k in C["ev"]: f, v = P[k]; at(f(), a, v)
at(shimmer(1.3), .15, .2); at(K.steps(1.4, 5), L(14), .4); at(K.steps(1.4, 2.4), W(19, "walked"), .26); at(K.crowd(1.1, "gasp"), W(15, "quiet") - .3, .2)
for i, n in enumerate((74, 78, 81, 86, 90)): at(celesta(mid(n)), E(21) + .05 + i * .1, .22)
K.save(sys.argv[3], music, fx)
