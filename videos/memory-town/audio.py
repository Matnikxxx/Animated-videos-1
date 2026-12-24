#!/usr/bin/env python3
"""Music + effects for "you pay with memories". usage: audio.py timing.json cues.json out_dir"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1], seed=33); C = json.load(open(sys.argv[2])); L, E, W, t, at = K.L, K.E, K.W, K.t, K.at; TAU = 2 * np.pi
def nylon(f, d=.9): q = tt(d); return sum(np.sin(TAU * f * h * (1 + .0002 * h * h) * q) / h ** 1.5 * np.exp(-q * (3 + 2.4 * h)) for h in range(1, 8)) * np.minimum(1, q / .004)
def accord(f, d): q = tt(d); v = 1 + .004 * np.sin(TAU * 5.2 * q); return filt(sum(np.sign(np.sin(TAU * np.cumsum(f * r * v) / SR)) for r in (1, 1.006)), 180, 2600) * np.minimum(1, q / .05) * np.clip((d - q) / .08, 0, 1) * .5
def piano(f, d=2.2): q = tt(d); return sum(np.sin(TAU * f * h * q) / h ** 1.7 * np.exp(-q * (1.1 + .9 * h)) for h in range(1, 8)) * np.minimum(1, q / .006)
def cello(f, d): q = tt(d); v = 1 + .003 * np.sin(TAU * 4.6 * q); return filt(sum(np.sin(TAU * h * np.cumsum(f * v) / SR) / h for h in range(1, 10)), None, 1500) * np.minimum(1, q / .25) * np.clip((d - q) / .3, 0, 1)
kick = (lambda q: np.sin(TAU * (50 * q + 5 * (1 - np.exp(-q / .03)))) * np.exp(-q / .1))(tt(.3)); shk = filt(K.noise(.07), 6000) * np.exp(-tt(.07) / .02)
# harbour waltz (guitar and accordion) for the town, slow piano and cello for what is lost, ticking low strings in the vault, and the waltz with everything at the end
b = 60 / 138; bar = 3 * b; town, lost, vault, big = (np.zeros(K.N) for _ in range(4))
CH = [[57, 60, 64], [55, 59, 62], [53, 57, 60], [52, 56, 59], [57, 60, 64], [50, 53, 57], [52, 56, 59], [57, 60, 64]]; MJ = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
TN = [[(0, 76), (1, 77), (2, 76)], [(0, 74), (2, 71)], [(0, 72), (1, 74), (2, 72)], [(0, 71), (2, 68)], [(0, 69), (1, 72), (2, 76)], [(0, 77), (2, 74)], [(0, 76), (1, 74), (2, 71)], [(0, 69)]]; TJ = [[(0, 79), (1, 76), (2, 79)], [(0, 83), (2, 79)], [(0, 84), (1, 83), (2, 79)], [(0, 81), (2, 77)]]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; c = CH[k % 8]; j = MJ[k % 4]
    for B, h, g in ((town, c, 1), (big, j, 1.1)):
        K.put(B, nylon(mid(h[0] - 12)), a, .42 * g)
        for s in (1, 2): [K.put(B, nylon(mid(m), .5), a + s * b + i * .012, .15 * g) for i, m in enumerate(h)]
        K.put(B, shk, a + b, .10); K.put(B, shk, a + 2 * b, .07)
    for s, m in TN[k % 8]: K.put(town, accord(mid(m), b * .92), a + s * b, .085)
    for s, m in TJ[k % 4]: K.put(big, accord(mid(m), b * .92), a + s * b, .09); K.put(big, nylon(mid(m + 12), .6), a + s * b, .13)
    K.put(big, kick, a, .55); K.put(big, sum(cello(mid(m - 12), bar) for m in j), a, .035)
    if k % 2 == 0:
        c2 = CH[(k // 2) % 8]
        for s, i in ((0, 0), (1.5, 1), (3, 2), (4.5, 1)): K.put(lost, piano(mid(c2[i] + 12)), a + s * b, .20)
        K.put(lost, piano(mid(TN[(k // 2) % 8][0][1])), a, .24); K.put(lost, cello(mid(c2[0] - 12), 2 * bar + .3), a, .10)
        K.put(vault, cello(mid([33, 33, 32, 36][(k // 2) % 4]), 2 * bar + .3), a, .16); K.put(vault, sum(pad(mid(m), 2 * bar + .4) for m in (57, 60, 64)), a, .022)
    for s in range(3): K.put(vault, nylon(mid(45 + (0, 7, 3)[s]), .3), a + s * b, .20)
g = lambda a, z, f=.4: gate(t, a, z, f)
gL = np.maximum.reduce([g(L(3) + 2.6, L(5) - .2), g(L(6) - .1, L(7) - .1), g(L(9) + 2, W(11, "All")), g(W(12, "And") - .1, W(14, "I") - .2), g(W(14, "If"), L(15)), g(W(16, "And"), L(18))])
gV = np.maximum.reduce([g(L(2) - .1, W(2, "He")), g(W(11, "All"), W(12, "And")), g(L(15) - .1, W(16, "And"))]); gF = np.maximum(g(L(5) + 1.8, L(6) - .1), g(L(20) + .3, K.dur + 2)); gT = np.clip(1 - gL - gV - gF, 0, 1)
no = W(14, "no"); hush = (1 - .95 * g(W(8, "whos") - .1, L(9) - .1, .12)) * (1 - .95 * g(no - .12, W(14, "If"), .1)) * (1 - .9 * g(W(6, "Then") - .05, W(6, "Then") + 1.2, .1))
music = (gT * town + gL * lost * 1.25 + gV * vault * 1.2 + gF * big) * hush * np.clip(t / .15, 0, 1) * np.clip((K.dur - t) / 1.0, 0, 1)
fx = K.fx; rain = g(L(9) - .2, L(12) - .1); fx += K.surf() * .03 * np.clip(1 - rain, 0, 1); fx += filt(K.noise(K.dur + .1)[:K.N], 900, 7000) * .045 * rain
for c, _ in C["cuts"][1:]: at(K.whoosh(), c - .25, .13)
def knock(): x = np.zeros(int(.9 * SR)); [x.__setitem__(slice(int(i * .24 * SR), int(i * .24 * SR) + int(.2 * SR)), (np.sin(TAU * 170 * tt(.2)) + .7 * filt(K.noise(.2), 200, 1800)[:int(.2 * SR)]) * np.exp(-tt(.2) / .03)) for i in range(3)]; return x
def creak(): q = tt(.9); f = 260 + 160 * np.sin(TAU * 1.1 * q); return filt(np.sign(np.sin(TAU * np.cumsum(f) / SR)) * (np.sin(TAU * 31 * q) > -.2), 400, 3000) * np.sin(np.pi * q / .9)
def horn(): q = tt(2.2); return filt(sum(np.sign(np.sin(TAU * f * q)) for f in (98, 123.5)), 60, 900) * np.minimum(1, q / .15) * np.clip((2.2 - q) / .6, 0, 1)
def glow(): q = tt(1.8); return sum(np.sin(TAU * f * q) * np.exp(-q / (.5 + i * .1)) for i, f in enumerate((880, 1320, 1760, 2640))) * np.minimum(1, q / .12) * (1 + .3 * np.sin(TAU * 7 * q))
def fall(): x = K.thud(); q = tt(.6); return x + .35 * sum(np.sin(TAU * f * q) * np.exp(-q / .08) for f in (1900, 2750)) + .3 * filt(K.noise(.6), 1500, 7000) * np.exp(-q / .05)
def gone(): q = tt(.5); return np.sin(TAU * np.cumsum(1400 * np.exp(-q / .16)) / SR) * np.exp(-q / .15)
P = dict(gone=(gone, .3), ding=(lambda: ding(1568, 1), .32), tag=(lambda: K.sting(131, 1.2), .3), glow=(glow, .2), horn=(horn, .3), pop=(pop, .4), knock=(knock, .7), creak=(creak, .12), slam=(K.thud, .8), sting=(lambda: K.sting(98, 1.6), .32), thud=(K.thud, .6), cheer=(lambda: K.crowd(2.2), .3), fall=(fall, .42))
for a, k in C["ev"]: f, v = P[k]; at(f(), a - (.1 if k == "knock" else 0), v)
at(shimmer(1.2), .3, .18); at(shimmer(1.0), W(1, "jar"), .14); at(shimmer(1.6), W(5, "jar") - .2, .2); at(shimmer(1.4), W(13, "day") - .2, .18); at(K.steps(1.8, 2.4), W(10, "walked"), .3); at(K.steps(2.2, 3), L(11) + .1, .28); at(K.steps(1.0, 5), L(14), .4); at(K.thunder(), W(10, "out"), .3); at(K.crowd(1.2, "gasp"), W(8, "whos") + .5, .25); at(bell(523), L(18), .2); at(ding(2093, .8), W(19, "bike"), .3); at(ding(2093, .8), W(19, "bike") + .16, .3)
for i, m in enumerate((72, 76, 79, 84)): at(piano(mid(m)), E(21) + .05 + i * .12, .3)
K.save(sys.argv[3], music, fx)
