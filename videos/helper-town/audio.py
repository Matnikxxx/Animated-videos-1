#!/usr/bin/env python3
"""Music + effects for the helper town. usage: audio.py timing.json cues.json out_dir"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1], seed=73); C = json.load(open(sys.argv[2])); L, E, W, t, at = K.L, K.E, K.W, K.t, K.at; TAU = 2 * np.pi
def accord(f, d): q = tt(d); v = 1 + .003 * np.sin(TAU * 5.5 * q); return filt(sum(np.sign(np.sin(TAU * np.cumsum(f * r * v) / SR)) * a for r, a in ((1, .6), (1.006, .5), (2, .25))), 150, 3200) * np.minimum(1, q / .03) * np.clip((d - q) / .05, 0, 1) * .35
def pizz(f, d=.5): q = tt(d); return sum(np.sin(TAU * f * h * q) / h ** 1.5 * np.exp(-q * (7 + 3 * h)) for h in range(1, 7)) * np.minimum(1, q / .002)
def whistle(f, d): q = tt(d); return np.sin(TAU * np.cumsum(f * (1 + .008 * np.sin(TAU * 5.4 * q) * np.minimum(1, q / .2))) / SR) * np.minimum(1, q / .04) * np.clip((d - q) / .06, 0, 1) + .05 * filt(K.noise(d), 1500, 5000)[:len(q)] * np.minimum(1, q / .04) * np.clip((d - q) / .06, 0, 1)
def glass(f, d=2.4): q = tt(d); return (np.sin(TAU * f * q) + .3 * np.sin(TAU * 2.76 * f * q) * np.exp(-q / .2)) * np.exp(-q / .7) * np.minimum(1, q / .004)
def cello(f, d): q = tt(d); return filt(sum(np.sign(np.sin(TAU * f * r * q)) for r in (.997, 1.003)), 60, 1200) * np.minimum(1, q / .15) * np.clip((d - q) / .2, 0, 1) * .4
kick = (lambda q: np.sin(TAU * (50 * q + 5 * (1 - np.exp(-q / .03)))) * np.exp(-q / .14))(tt(.4)); clap = filt(K.noise(.16), 900, 5500) * np.exp(-tt(.16) / .04); hat = filt(K.noise(.06), 7000) * np.exp(-tt(.06) / .012)
# town: accordion oom-pah, pizzicato and a whistled tune in F; sly: tiptoe pizzicato; deep: glass and warm pads underground; rage: pounding strings for the storm
b = 60 / 112; bar = 4 * b; town, sly, deep, rage = (np.zeros(K.N) for _ in range(4))
CH = [[53, 57, 60], [58, 62, 65], [55, 58, 62], [60, 64, 67]]; MN = [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]
TUNE = [[(0, 77, 1), (1, 81, .5), (1.5, 79, .5), (2, 77, 1), (3, 72, 1)], [(0, 74, 1.5), (1.5, 77, .5), (2, 82, 2)], [(0, 79, 1), (1, 82, .5), (1.5, 81, .5), (2, 79, 1), (3, 74, 1)], [(0, 76, 1.5), (1.5, 79, .5), (2, 72, 1.6)]]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; c = CH[k % 4]; m = MN[k % 4]
    for i in range(4):
        K.put(town, pizz(mid(c[0] - 12 - (5 if i == 2 else 0)), .6), a + i * b, .5 if i % 2 == 0 else 0); K.put(sly, pizz(mid(m[(0, 1, 2, 1)[i]] - 12), .5), a + i * b, .5); K.put(sly, pizz(mid(m[(2, 0, 1, 2)[i]] + 12), .3), a + (i + .5) * b, .22)
        if i % 2: [K.put(town, accord(mid(x + 12), b * .45), a + i * b, .10) for x in c]
        K.put(town, hat, a + (i + .5) * b, .08); K.put(town, kick, a + i * b, .32 if i % 2 == 0 else 0); K.put(rage, kick, a + i * b, .6); K.put(sly, hat, a + (i + .5) * b, .05)
        for q in range(4): K.put(rage, cello(mid(m[0] - 12 + (12 if q == 2 else 7 if q == 3 else 0)), b * .24), a + (i + q / 4) * b, .30)
    K.put(town, clap, a + 1 * b, .07); K.put(town, clap, a + 3 * b, .07); K.put(rage, clap, a + 2 * b, .25)
    for q, n, d in TUNE[k % 4]: K.put(town, whistle(mid(n), d * b), a + q * b, .10); K.put(deep, glass(mid(n + (0 if k % 8 < 4 else 12))), a + q * b, .13)
    [K.put(deep, pad(mid(x), bar + .4), a, .055) for x in c]; K.put(deep, cello(mid(c[0] - 12), bar + .1), a, .16); [K.put(rage, cello(mid(x + 12), bar), a, .13) for x in m]; [K.put(sly, pad(mid(x), bar + .3), a, .03) for x in m]
g = lambda a, z, f=.35: gate(t, a, z, f)
gS = np.maximum.reduce([g(L(7) - .1, W(9, "And")), g(L(10), L(11)), g(L(12), L(13))]); gD = np.maximum.reduce([g(L(11), L(12)), g(L(13) - .1, L(17) - .1), g(W(19, "Until"), L(23)), g(W(24, "And"), L(25))]); gR = g(L(17) - .1, W(19, "Until")); gT = np.clip(1 - gS - gD - gR, 0, 1)
hush = (1 - .9 * g(W(8, "saw") - .1, W(8, "The") + .1, .12)) * (1 - .92 * g(L(12) - .1, L(13), .15)) * (1 - .85 * g(W(18, "hollow") - .1, W(18, "All"), .12)) * (1 - .8 * g(W(21, "Everybody") - .1, W(22, "him"), .2))
music = (gT * town * 1.05 + gS * sly * 1.1 + gD * deep * 1.15 + gR * rage * .85) * hush * np.clip(t / .1, 0, 1) * np.clip((K.dur - t) / 1.0, 0, 1)
fx = K.fx; N = lambda lo, hi: filt(K.noise(K.dur + .1)[:K.N], lo, hi); fx += N(300, 1500) * .012 * (gT + gS); fx += N(400, 6000) * .10 * g(L(17) - .2, W(20, "All") - .1); fx += N(400, 6000) * .10 * g((E(20) + L(21)) / 2, W(21, "Everybody") - .1); fx += N(40, 260) * .10 * g(L(18) - .2, L(19)); fx += np.sin(TAU * 4200 * t) * (np.sin(TAU * 16 * t) > .3) * (np.sin(TAU * .8 * t) > .1) * .006 * g(L(8), W(9, "And"))
for c, _ in C["cuts"][1:]: at(K.whoosh(), c - .25, .11)
def brick(): q = tt(.3); return (np.sin(TAU * 190 * q) + .5 * np.sin(TAU * 430 * q)) * np.exp(-q / .04) + .7 * filt(K.noise(.3), 500, 3500) * np.exp(-q / .03) + .4 * np.pad(ding(1568, .25), (0, 9999))[:len(q)]
def grow(): x = np.zeros(int(1.5 * SR)); [K.put(x, brick(), i * .09, .5 + i * .07) for i in range(6)]; [K.put(x, glass(mid(n), .8), .25 + i * .07, .3) for i, n in enumerate((77, 81, 84, 89))]; return x
def many(): x = np.zeros(int(2.9 * SR)); [K.put(x, brick(), i * .1, .4) for i in range(18)]; [K.put(x, glass(mid(72 + (0, 4, 7, 12)[i % 4] + 12 * (i // 4 % 2)), .7), i * .11, .3) for i in range(17)]; return x
def meow(): q = tt(.55); f = 620 + 300 * np.sin(np.pi * np.minimum(1, q / .5)); return filt(np.sign(np.sin(TAU * np.cumsum(f) / SR)), 500, 3000) * np.sin(np.pi * np.minimum(1, q / .55)) ** .7 * .6
def slide(): q = tt(1.6); f = 1300 * np.exp(-q / 1.1); return np.sin(TAU * np.cumsum(f * (1 + .02 * np.sin(TAU * 7 * q))) / SR) * np.sin(np.pi * q / 1.6)
def hammer(): x = np.zeros(int(1.4 * SR)); [K.put(x, (np.sin(TAU * 520 * tt(.2)) + .6 * np.sin(TAU * 1370 * tt(.2))) * np.exp(-tt(.2) / .03) + .5 * filt(K.noise(.2), 900, 5000)[:len(tt(.2))] * np.exp(-tt(.2) / .012), i * .42, 1) for i in range(3)]; return x
def saw(): q = tt(1.1); return filt(K.noise(1.1), 900, 5200)[:len(q)] * np.abs(np.sin(TAU * 1.7 * q)) ** .7 * (1 + .6 * np.sign(np.sin(TAU * 85 * q)))
def splash(): q = tt(1.2); return filt(K.noise(1.2), 900, 6000)[:len(q)] * np.minimum(1, q / .03) * np.exp(-q / .5)
def shing(): q = tt(1.0); return sum(np.sin(TAU * f * q) for f in (2350, 3710, 5240)) * np.exp(-q / .3) * np.minimum(1, q / .05)
def creak(): q = tt(.9); f = 210 + 110 * np.sin(TAU * .8 * q); return filt(np.sign(np.sin(TAU * np.cumsum(f) / SR)) * (np.sin(TAU * 24 * q) > -.2), 300, 2600) * np.sin(np.pi * q / .9)
def crash(): return sum(np.pad(K.thud(), (int(i * .12 * SR), int((.9 - i * .12) * SR))) * (1 - i * .12) for i in range(6)) + .4 * filt(K.noise(1.5), 200, 3500) * np.exp(-tt(1.5) / .35)
def thunder(): q = tt(2.6); return filt(K.noise(2.6), 30, 420)[:len(q)] * np.exp(-q / .8) * (1 + .6 * np.sin(TAU * 3.1 * q)) + .5 * filt(K.noise(2.6), 700, 5000)[:len(q)] * np.exp(-q / .07)
def wave(): q = tt(2.4); return filt(K.noise(2.4), 60, 2600)[:len(q)] * np.sin(np.pi * np.minimum(1, q / 2.4)) ** .6
def paper(): x = np.zeros(int(3 * SR)); [K.put(x, filt(K.noise(.14), 1500, 8000) * np.exp(-tt(.14) / .04), i * .075, .6) for i in range(20)]; K.put(x, K.thud(), 1.1, 1); return x
def magic(): q = tt(2.2); return sum(np.sin(TAU * mid(n) * q) * np.exp(-q / .9) * (q > i * .07) for i, n in enumerate((77, 81, 84, 89))) * np.minimum(1, q / .02)
def fan(): x = np.zeros(int(1.8 * SR)); [K.put(x, accord(mid(n), d), a, 1) for a, d, n in ((0, .15, 72), (.18, .15, 72), (.36, .9, 77), (.36, .9, 81), (.36, .9, 84))]; return x
P = dict(brick=(brick, .4), grow=(grow, .32), many=(many, .28), meow=(meow, .16), fan=(fan, .3), slide=(slide, .12), cheer=(lambda: K.crowd(1.8), .24), crash=(crash, .4), hammer=(hammer, .28), splash=(splash, .26), laugh=(lambda: K.crowd(1.2, "cheer"), .16), sting=(lambda: K.sting(104, 1.6), .32), shing=(shing, .10), saw=(saw, .22), creak=(creak, .13), pop=(pop, .4), magic=(magic, .16), step=(lambda: K.thud(), .3), thunder=(thunder, .6), wave=(wave, .5), paper=(paper, .36))
for a, k in C["ev"]: f, v = P[k]; at(f(), a, v)
at(shimmer(1.3), .1, .2); at(K.steps(1.6, 4), W(4, "wheel") - .8, .2); at(K.crowd(1.1, "gasp"), W(21, "Everybody") - .2, .18)
for i, n in enumerate((77, 81, 84, 89, 93)): at(glass(mid(n)), E(25) + .05 + i * .1, .22)
K.save(sys.argv[3], music, fx)
