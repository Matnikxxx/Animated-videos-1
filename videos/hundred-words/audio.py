#!/usr/bin/env python3
"""Music + effects for Lantern Cove. usage: audio.py timing.json cues.json out_dir"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1], seed=91); C = json.load(open(sys.argv[2])); L, E, W, t, at = K.L, K.E, K.W, K.t, K.at; TAU = 2 * np.pi
env = lambda q, d, a=.01, r=.06: np.minimum(1, q / a) * np.clip((d - q) / r, 0, 1)
def uke(f, d=.7):  # plucked nylon string: a noise burst circulating in a damped delay line
    n = max(2, int(SR / f)); m = int(d * SR); x = np.zeros(m + n); x[:n] = K.noise(n / SR + .01)[:n]; x[:n] = (x[:n] + np.roll(x[:n], 1) + np.roll(x[:n], 2)) / 3
    for i in range(n, m + n, n): j = min(i + n, m + n); a = x[i - n:j - n]; x[i:j] = .985 * (.6 * a + .4 * np.roll(a, 1))
    return x[:m] * np.clip((d - tt(d)[:m]) / .05, 0, 1) * 1.6
def box(f, d=1.6): q = tt(d); return (np.sin(TAU * f * q) + .35 * np.sin(TAU * 3.01 * f * q) * np.exp(-q / .12) + .12 * np.sin(TAU * 6.2 * f * q) * np.exp(-q / .05)) * np.exp(-q / .45) * np.minimum(1, q / .002)
def tuba(f, d): q = tt(d); return filt(np.sign(np.sin(TAU * f * q)) + .4 * np.sin(TAU * 2 * f * q), 40, 520) * env(q, d, .03, .06) * .8
def clar(f, d): q = tt(d); return sum(np.sin(TAU * f * h * q * (1 + .002 * np.sin(TAU * 5 * q) * np.minimum(1, q / .2))) / h ** 1.2 for h in (1, 3, 5, 7)) * env(q, d, .03, .05) * .6
def bow(f, d): q = tt(d); return filt(sum(((f * r * q) % 1) * 2 - 1 for r in (.996, 1, 1.004)), 80, 2200) * env(q, d, .12, .2) * .35
kick = (lambda q: np.sin(TAU * (48 * q + 5 * (1 - np.exp(-q / .03)))) * np.exp(-q / .16))(tt(.45)); snap = filt(K.noise(.12), 1200, 6000) * np.exp(-tt(.12) / .025); shk = filt(K.noise(.07), 6000) * np.exp(-tt(.07) / .018)
b = 60 / 104; bar = 4 * b; town, pomp, cold, fire, warm, brave = (np.zeros(K.N) for _ in range(6))
CH = [[60, 64, 67], [57, 60, 64], [65, 69, 72], [55, 59, 62]]; MN = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]
TUNE = [[(0, 79, .5), (.5, 76, .5), (1, 72, 1), (2.5, 74, .5), (3, 76, 1)], [(0, 76, 1), (1.5, 72, .5), (2, 69, 1.8)], [(0, 81, .5), (.5, 77, .5), (1, 72, 1), (2.5, 77, .5), (3, 79, 1)], [(0, 74, 1), (1.5, 71, .5), (2, 67, 1.8)]]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; c = CH[k % 4]; m = MN[k % 4]
    for i, on in enumerate((1, 0, 1, 1, 0, 1, 1, 0)):
        if on: [K.put(town, uke(mid(x + (12 if j == 0 else 0)), .5), a + i * b / 2 + j * .012, .16) for j, x in enumerate(c)]
        K.put(town, shk, a + i * b / 2, .07); K.put(warm, box(mid(c[(0, 1, 2, 1)[i % 4]] + (24 if i % 4 == 2 else 12))), a + i * b / 2, .11); K.put(cold, box(mid(m[(0, 2, 1, 2)[i % 4]] + 12), 2) if i % 2 == 0 else np.zeros(9), a + i * b / 2, .10); K.put(fire, bow(mid(m[0] - 12 + (0, 0, 7, 0, 8, 0, 7, 6)[i]), b * .42), a + i * b / 2, .42); K.put(brave, bow(mid(c[0] - 12 + (0, 7)[i % 2]), b * .45), a + i * b / 2, .22)
    for i in range(4):
        K.put(town, kick, a + i * b, .3 if i % 2 == 0 else 0); K.put(town, snap, a + i * b, .10 if i % 2 else 0); K.put(pomp, tuba(mid(m[0] - 24 + (7 if i % 2 else 0)), b * .6), a + i * b, .5); K.put(pomp, snap, a + (i + .5) * b, .06); K.put(fire, kick, a + i * b, .7); K.put(brave, kick, a + i * b, .5 if i % 2 == 0 else .25)
    for q, n, d in TUNE[k % 4]: K.put(town, box(mid(n + 12), 1.2), a + q * b, .13); K.put(pomp, clar(mid(n - 15), d * b * .8), a + q * b, .16); K.put(brave, bow(mid(n), d * b), a + q * b, .30)
    for x in c: K.put(warm, pad(mid(x), bar + .4), a, .05); K.put(brave, bow(mid(x), bar), a, .10); K.put(town, pad(mid(x), bar + .3), a, .02)
    for x in m: K.put(cold, pad(mid(x), bar + .5), a, .05); K.put(fire, bow(mid(x + 12), bar), a, .08)
g = lambda a, z, f=.35: gate(t, a, z, f); cut = {}
gP = np.maximum.reduce([g(L(7) - .1, L(9) - .1), g(L(10) - .1, L(11) - .2), g(L(19) - .1, W(19, "And"))]); gC = np.maximum.reduce([g(L(4) - .1, L(5) - .1), g(L(9) - .1, L(10) - .1), g(W(19, "And"), L(20) - .3), g(L(21) - .1, L(22) - .1)]); gF = g(L(11) - .2, L(13) - .2); gW = np.maximum.reduce([g(L(5) - .1, L(7) - .1), g(L(13) - .2, W(18, "gave")), g(L(23) - .2, K.dur + 9)]); gB = np.maximum(g(W(18, "gave"), L(19) - .1), g(L(20) + .35, L(21) - .1, .1)); gT = np.clip(1 - gP - gC - gF - gW - gB, 0, 1)
hush = (1 - .9 * g(W(1, "empty"), W(1, "sunrise") - .1, .12)) * (1 - .85 * g(W(11, "tried"), W(11, "But"), .15)) * (1 - .85 * g(W(12, "heard"), W(12, "Fire") - .05, .15)) * (1 - .9 * g(W(19, "same"), L(20) + .3, .15)) * (1 - .7 * g(L(17) + .1, W(17, "saying"), .3))
music = (gT * town + gP * pomp * .8 + gC * cold * 1.2 + gF * fire * .75 + gW * warm * 1.2 + gB * brave) * hush * np.clip(t / .1, 0, 1) * np.clip((K.dur - t) / 1.0, 0, 1)
fx = K.fx; N = lambda lo, hi: filt(K.noise(K.dur + .1)[:K.N], lo, hi); sea = .5 + .5 * np.sin(TAU * t / 5.2); fx += N(200, 1400) * .014 * (gT + gW + gP) * (.4 + sea); fx += N(500, 2400) * .018 * gC * (.5 + .5 * np.sin(TAU * t / 3.1)); fx += N(60, 900) * .12 * g(L(11) - .2, L(15) - .2) * (.7 + .3 * np.sin(TAU * 7 * t)); fx += N(2500, 9000) * (K.noise(K.dur + .1)[:K.N] > .97) * .5 * g(L(11) - .2, L(15) - .2)
for c, _ in C["cuts"][1:]: at(K.whoosh(), c - .25, .10)
def word(): q = tt(.6); f = 900 + 900 * np.minimum(1, q / .12); return np.sin(TAU * np.cumsum(f) / SR) * np.exp(-q / .07) * .6 + np.pad(box(mid(84), .55), (0, 9999))[:len(q)] * .7
def jr(): q = tt(1.1); return sum(np.sin(TAU * f * q) * np.exp(-q / d) for f, d in ((1870, .3), (2960, .18), (4410, .1))) * np.minimum(1, q / .002) + .5 * np.pad(uke(mid(72), .4), (0, 99999))[:len(q)]
def run(ns, dt, v=.5): x = np.zeros(int((len(ns) * dt + 1.5) * SR)); [K.put(x, box(mid(n), 1.3), i * dt, v) for i, n in enumerate(ns)]; return x
def cash(): x = np.zeros(int(1.2 * SR)); K.put(x, filt(K.noise(.1), 1500, 7000) * np.exp(-tt(.1) / .02), 0, .8); [K.put(x, ding(f, .8), .09 + i * .06, .5) for i, f in enumerate((1760, 2217, 2637))]; return x
def bell(): x = np.zeros(int(1.2 * SR)); [K.put(x, ding(2350, .7), i * .16, .6) for i in range(2)]; return x
def tada(d=1.1): x = np.zeros(int(1.9 * SR)); [K.put(x, clar(mid(n), dd) * 1.0 + bow(mid(n), dd), a, .5) for a, dd, n in ((0, .14, 67), (.17, .14, 67), (.34, d, 72), (.34, d, 76), (.34, d, 79))]; return x
def stamp(): q = tt(.9); return np.sin(TAU * 70 * q) * np.exp(-q / .12) * 1.2 + .7 * filt(K.noise(.9), 200, 2500)[:len(q)] * np.exp(-q / .05)
def flame(): q = tt(2.4); return filt(K.noise(2.4), 80, 1500)[:len(q)] * np.minimum(1, q / .4) * np.exp(-q / 1.1)
def hit(): q = tt(1.6); return np.sin(TAU * np.cumsum(48 + 70 * np.exp(-q / .05)) / SR) * np.exp(-q / .4) * 1.3 + sum(bow(mid(n), 1.6)[:len(q)] for n in (60, 67, 72, 76)) * np.exp(-q / .5) * .7
def corks(): x = np.zeros(int(3 * SR)); [K.put(x, pop(), i * .055 + .02 * (i % 3), .5) for i in range(34)]; [K.put(x, box(mid(72 + (0, 4, 7, 11)[i % 4] + 12 * (i // 4 % 2)), 1.0), i * .08, .3) for i in range(26)]; return x
def no(): q = tt(3.0); v = sum(filt(((f * (1 + .004 * np.sin(TAU * (4 + i) * q + i)) * q) % 1) * 2 - 1, 350, 900) + .4 * filt(((f * q) % 1) * 2 - 1, 90, 300) for i, f in enumerate((110, 131, 147, 165, 196, 220, 262, 294))) * np.minimum(1, q / .03) * np.exp(-q / .55); return np.sin(TAU * np.cumsum(36 + 90 * np.exp(-q / .06)) / SR) * np.exp(-q / .7) * 1.6 + v * .5 + .6 * filt(K.noise(3.0), 100, 3000)[:len(q)] * np.exp(-q / .22)
P = dict(jar=(jr, .18), word=(word, .2), drain=(lambda: run((84, 80, 77, 72, 68, 65), .07), .2), fillup=(lambda: run((72, 76, 79, 84, 88, 91), .07), .22), ding=(lambda: ding(2093, 1.2), .2), laugh=(lambda: K.crowd(1.2, "cheer"), .15), magic=(lambda: run((72, 79, 84, 88, 91, 96), .06), .2), fan=(tada, .22), tada=(tada, .22), cash=(cash, .26), bell=(bell, .16), stamp=(stamp, .5), fire=(flame, .45), hit=(hit, .42), cheer=(lambda: K.crowd(1.8), .22), pop=(pop, .4), reveal=(lambda: run((60, 64, 67, 71, 74, 76, 79, 83, 86, 88, 91), .09, .6), .26), corks=(corks, .34), no=(no, .62))
for a, k in C["ev"]: f, v = P[k]; at(f(), a, v)
at(K.steps(1.2, 6), W(11, "ran") - .1, .22); at(K.crowd(1.1, "gasp"), W(12, "voice") - .1, .10); at(K.crowd(2.2), L(20) + .9, .24); at(K.crowd(2.2), W(18, "away"), .2); at(shimmer(1.3), .1, .18)
for i, n in enumerate((72, 76, 79, 84, 91)): at(box(mid(n), 2), E(23) + .1 + i * .12, .24)
K.save(sys.argv[3], music, fx)
