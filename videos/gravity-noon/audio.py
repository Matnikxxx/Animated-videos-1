#!/usr/bin/env python3
"""Music + effects for "gravity switches off at noon". usage: audio.py timing.json out_dir"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1], seed=12); L, E, W, t, at = K.L, K.E, K.W, K.t, K.at
def pizz(f, d=.35): q = tt(d); return (np.sin(2 * np.pi * f * q) + .5 * np.sin(4 * np.pi * f * q) * np.exp(-q / .05) + .25 * np.sin(6 * np.pi * f * q) * np.exp(-q / .03)) * np.exp(-q / .1) * np.minimum(1, q / .003)
def glock(f, d=1.0): q = tt(d); return (np.sin(2 * np.pi * f * q) + .3 * np.sin(2 * np.pi * 3.9 * f * q) * np.exp(-q / .06)) * np.exp(-q / .3)
# music: plucked village waltz; a floaty version for lift-off; sad pads for losing Biscuit; full party beat above the clouds
b = 60 / 138; bar = 3 * b; waltz = np.zeros(K.N); sad = np.zeros(K.N); fly = np.zeros(K.N); CH = [[62, 66, 69, 74], [67, 71, 74, 79], [69, 73, 76, 81], [62, 66, 69, 78], [59, 62, 66, 71], [64, 67, 71, 76], [69, 73, 76, 79], [62, 66, 69, 74]]; ME = [(0, 3), (1.5, 2), (2, 1), (0, 2), (1, 3), (2, 2)]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; c = CH[k % 8]; K.put(waltz, pizz(mid(c[0] - 24), .5), a, .45)
    for j in (1, 2): [K.put(waltz, pizz(mid(m)), a + j * b, .13) for m in c[:3]]
    for j, n in (ME[:3] if k % 2 else ME[3:]): K.put(waltz, glock(mid(c[n] + 12)), a + j * b, .11)
    K.put(sad, sum(pad(mid(m - 12), bar + .5) for m in (c[0], c[2] - 0, c[1] - 1)), a, .045); K.put(sad, glock(mid(c[(k * 2) % 3]), 1.4), a, .12)
    K.put(fly, sum(pad(mid(m), bar + .5) for m in c[:3]), a, .03); [K.put(fly, glock(mid(c[j % 4] + 12 + 12 * (j > 3)), .7), a + j * b / 2, .075) for j in range(6)]
b2 = 60 / 124; party = np.zeros(K.N); PC = [[62, 66, 69], [67, 71, 74], [59, 62, 66], [69, 73, 76]]
for k in range(int(K.dur / (4 * b2)) + 1):
    a = k * 4 * b2; c = PC[k % 4]
    for j in range(4): q = tt(.3); K.put(party, np.sin(2 * np.pi * (46 + 90 * np.exp(-q / .025)) * q) * np.exp(-q / .11), a + j * b2, .5); K.put(party, filt(K.noise(.05), 6000) * np.exp(-tt(.05) / .014), a + (j + .5) * b2, .12); K.put(party, sum(pizz(mid(m + 12), .25) for m in c), a + (j + .5) * b2, .1); K.put(party, pizz(mid(c[0] - 24), .4), a + j * b2, .4)
    for j, n in ((0, 0), (.75, 1), (1.5, 2), (2.5, 1), (3, 2), (3.5, 0)): K.put(party, glock(mid(c[n] + 24), .5), a + j * b2, .13)
    for j in (1, 3): K.put(party, filt(K.noise(.15), 900, 7000) * np.exp(-tt(.15) / .04), a + j * b2, .18)
tw = W(16, "tied") - .1
gS = gate(t, L(5) + 2.3, W(7, "so") - .1, .4); gF = np.maximum(gate(t, L(9), L(12), .5), gate(t, tw, L(18), .4)); gP = np.maximum(gate(t, L(12) - .2, tw, .2), np.maximum(gate(t, L(18), E(18), .3), gate(t, L(20) - .05, K.dur + 2, .15))); quiet = gate(t, L(19), L(20), .2)
gW = np.clip(1 - gS - gF - gP - quiet * .75, 0, 1); music = (gW * waltz + gS * sad * 1.6 + gF * fly * 1.6 + gP * party) * np.clip(t / .2, 0, 1) * np.clip((K.dur - t) / 1.0, 0, 1)
# effects
fx = K.fx; wind = filt(K.noise(K.dur + .1)[:K.N], 200, 1600); fx += wind * (.02 + .09 * gate(t, L(10), L(11) + .6, .4))
cuts = [W(0, "at") - .12, W(0, "exactly") - .1, E(0) + .1, W(1, "nine") - .1, E(1) + .1, W(2, "the", 1) - .1, E(2) + .1, W(3, "eats") - .15, E(3) + .1, W(4, "never") - .1, W(4, "because") - .1, W(4, "never", 1) - .1, E(4) + .1, W(5, "when") - .1, W(5, "slipped") - .15, E(5) + .1, W(6, "until") - .1, E(6) + .1, W(7, "so") - .1, E(7) + .1, W(8, "washing") - .15, W(8, "jump") - .1, W(8, "even") - .15, E(8) + .1, W(9, "and") - .15, E(9) + .1, W(10, "past", 1) - .1, W(10, "past", 2) - .1, E(10) + .1, W(11, "i") - .1, E(11) + .1, W(12, "cars") - .1, W(12, "an") - .1, W(12, "and") - .1, E(12) + .1, E(13) + .1, W(14, "wearing") - .1, E(14) + .1, W(15, "and") - .1, E(15) + .1, W(16, "were") - .1, E(16) + .1, W(17, "i") - .1, W(17, "so") - .1, W(17, "and") - .1, E(17) + .1, W(18, "we") - .1, W(18, "and") - .1, W(18, "for") - .1, E(18) + .1, W(19, "still") - .15, E(19) + .1]
for c in cuts: at(K.whoosh(), c - .25, .18)
def rise(d=1.6, f0=180): q = tt(d); f = f0 * 2 ** (q / d * 2); return (np.sin(2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * 7 * q))) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, q / .1) * np.clip((d - q) / .4, 0, 1)
def clink(): q = tt(.18); return sum(np.sin(2 * np.pi * f * q) for f in (2100, 3170, 4530)) * np.exp(-q / .03)
def tick(): q = tt(.05); return np.sin(2 * np.pi * 2400 * q) * np.exp(-q / .006)
def bark(): q = tt(.17); f = 520 - 1500 * q; return filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + .5 * K.noise(.17)[:len(q)], 250, 2600) * np.sin(np.pi * q / .17) ** .6
def moo(): q = tt(1.1); f = 150 + 40 * np.sin(np.pi * q / 1.1); return filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 120, 900) * np.sin(np.pi * q / 1.1) ** .7
def quack(): q = tt(.14); return filt(np.sign(np.sin(2 * np.pi * np.cumsum(900 + 500 * np.sin(np.pi * q / .14)) / SR)), 500, 4000) * np.sin(np.pi * q / .14)
at(bell(440), 0, .45); at(rise(2.0), .1, .3); at(shimmer(1.2), .2, .2); at(K.crowd(1.6), .5, .15); at(bell(440), W(0, "noon") - .1, .4); at(rise(1.2, 260), W(0, "exactly") - .1, .15)
for i in range(6): at(tick(), L(1) + i * .5, .5)
at(K.steps(1.6, 7), W(1, "nine"), .25); at(K.crowd(1.3, "gasp"), W(1, "ties"), .15)
for i in range(7): at(clink(), W(2, "get") - .3 + i * .1, .16)
at(clink(), W(2, "chained"), .4); at(moo(), W(2, "cows") + .1, .3); at(K.thud(), W(2, "iron"), .5); at(K.thud(), W(2, "boots"), .5)
at(clink(), W(3, "straps") + .1, .35); at(K.slurp(1.7), W(3, "floats") - .3, .3); [at(bub(f), W(3, "past") + .13 * i, .2) for i, f in enumerate((600, 800, 700, 1000, 900))]
at(K.sting(73, 1.4), W(4, "never") - .1, .35); at(rise(1.8, 140), W(4, "floats") - .3, .25); at(K.sting(65, 1.8), W(4, "never", 1), .3)
at(ding(1480), W(5, "maya"), .3); at(bark(), W(5, "dog") + .05, .35); at(bark(), W(5, "dog") + .28, .3); at(pop(), W(5, "slipped") - .02, .5); at(rise(1.5, 300), W(5, "slipped"), .25); at(bark(), W(5, "at"), .25); at(bark(), W(6, "watched"), .14); at(bark(), W(6, "up", 1), .08)
at(ding(1318), W(7, "plan"), .3); at(ding(1760), W(7, "plan") + .12, .3)
for i in range(12): at(pop(), L(8) + .15 + i * .19, .12 + .01 * i)
at(K.whoosh(.35), W(8, "washing") + .25, .3); at(K.steps(.8, 4), W(8, "jump") - .1, .3); at(pop(), W(8, "ropes") + .1, .35); at(wah(110, .7), W(8, "belt") - .15, .4); at(K.crowd(1.2), W(8, "belt") - .05, .25)
at(bell(440), W(9, "noon"), .45); at(bell(440), W(9, "rang"), .5); at(rise(2.2, 160), W(9, "let") + .05, .4); at(shimmer(1.4), W(9, "go"), .3)
[at(quack(), W(10, "birds") - .1 + i * .22, .22) for i in range(3)]; a = W(10, "past", 2) - .1; q = tt(L(11) - a + .2); at(filt(np.sign(np.sin(2 * np.pi * 95 * q)) + .5 * np.sign(np.sin(2 * np.pi * 47 * q)), 60, 900) * np.sin(np.pi * q / q[-1]) ** .7, a, .3); at(wah(180, .5), W(10, "pilot") + .1, .3)
at(K.whoosh(1.1), L(11) - .1, .5); at(K.sting(147, 2.4, False), W(11, "everything") - .1, .4); at(shimmer(1.5), W(11, "found") - .2, .3)
at(pop(), W(12, "sofas"), .35); at(ding(700, .3), W(12, "cars"), .3); at(ding(880, .3), W(12, "cars"), .3); at(K.splash(1.2), W(12, "swimming"), .5); at(K.crowd(3.6), W(12, "people") - .1, .35); at(K.crowd(2.4), W(13, "party") - .6, .35)
for i, m in enumerate((74, 78, 81, 86)): at(ding(mid(m)), W(14, "crown") + i * .1, .3)
at(K.sting(147, 2.0, False), W(14, "was"), .35); at(bark(), E(14) - .05, .4); at(bark(), E(14) + .15, .35)
q = tt(1.9); at(K.crowd(1.9) * (.5 + .5 * np.sin(2 * np.pi * 5.4 * q)) ** 1.5, W(15, "laughing") - .9, .5); at(K.sting(98, 1.8), W(16, "tied") - .1, .35)
q = tt(.9); at(filt(np.sin(2 * np.pi * np.cumsum(90 * (1 + .25 * np.exp(-q / .1))) / SR) + .4 * np.sin(2 * np.pi * 183 * q), None, 1500) * np.exp(-q / .25), W(17, "went") + .02, .7)
for i in range(8): at(tick(), W(17, "i") + i * .165, .6)
at(bark(), W(17, "biscuit"), .3); q = tt(1.3); at(np.sin(2 * np.pi * np.cumsum(900 * 2 ** (-2 * q / 1.3)) / SR) * np.clip((1.3 - q) / .3, 0, 1), W(17, "jumped") - .05, .25); at(K.whoosh(.9), W(17, "jumped"), .4)
at(bell(440), L(18), .4); at(K.crowd(2.4), W(18, "nobody"), .22); at(rise(1.8, 200), W(18, "we"), .25); at(rise(1.6, 260), W(18, "and"), .2); at(K.crowd(1.6), W(18, "lunch") - .3, .35)
[at(quack(), W(19, "except") + i * .3, .14) for i in range(2)]; at(wah(90, .8), E(19) - .15, .45)
at(K.slurp(1.0), W(20, "find"), .35); at(K.sting(147, 2.2, False), E(20), .45); at(bark(), E(20) + .1, .4); at(bark(), E(20) + .32, .35); at(K.crowd(2.0), E(20), .4)
for i, m in enumerate((74, 78, 81, 86)): at(ding(mid(m + 12)), E(20) + .1 + i * .11, .3)
K.save(sys.argv[2], music, fx)
