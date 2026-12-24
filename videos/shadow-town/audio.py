#!/usr/bin/env python3
"""Music + effects for "your shadow shows what you really want". usage: audio.py timing.json cues.json out_dir"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1], seed=21); C = json.load(open(sys.argv[2])); L, E, W, t, at = K.L, K.E, K.W, K.t, K.at; TAU = 2 * np.pi
def pluck(f, d=.5): q = tt(d); return sum(np.sin(TAU * f * h * q) / h ** 1.3 * np.exp(-q * (5 + 3 * h)) for h in range(1, 7)) * np.minimum(1, q / .003)
def marimba(f, d=.5): q = tt(d); return (np.sin(TAU * f * q) * np.exp(-q / .16) + .35 * np.sin(TAU * 3.93 * f * q) * np.exp(-q / .03)) * np.minimum(1, q / .002)
def box(f, d=1.6): q = tt(d); return (np.sin(TAU * f * q) + .25 * np.sin(TAU * 2.98 * f * q) * np.exp(-q / .1) + .1 * np.sin(TAU * 5.1 * f * q) * np.exp(-q / .04)) * np.exp(-q / .45)
kick = (lambda q: np.sin(TAU * (48 * q + 6 * (1 - np.exp(-q / .03)))) * np.exp(-q / .11))(tt(.3)); clap = filt(K.noise(.16), 900, 7000) * np.exp(-tt(.16) / .035); hat = filt(K.noise(.05), 7000) * np.exp(-tt(.05) / .012)
# four moods: sunny ukulele-and-marimba bounce, sneaking pizzicato for the mayor, a music box for the kite, and the bounce with full drums at the end
b = 60 / 112; bar = 4 * b; sun, spy, box_, full = (np.zeros(K.N) for _ in range(4)); CH = [[60, 64, 67, 72], [57, 60, 64, 69], [65, 69, 72, 77], [67, 71, 74, 79]]; TUNE = [[(0, 76), (.75, 79), (1.5, 81), (2.5, 79), (3, 76)], [(0, 72), (1, 76), (1.5, 74), (2.5, 72)], [(0, 77), (.75, 81), (1.5, 84), (2.5, 81), (3, 77)], [(0, 79), (1, 83), (2, 81), (3, 79)]]; SP = [45, 48, 47, 44]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; c = CH[k % 4]
    for s, up in ((0, 0), (1, 0), (1.5, 1), (2.5, 1), (3, 0), (3.5, 1)): [K.put(sun, pluck(mid(m), .45), a + s * b + i * .012, .10) for i, m in enumerate(c[::-1] if up else c)]
    for s, m in TUNE[k % 4]: K.put(sun, marimba(mid(m)), a + s * b, .20)
    for s, o in ((0, -24), (1.5, -17), (2, -24), (3, -17)): K.put(sun, pluck(mid(c[0] + o), .5), a + s * b, .42)
    for s in (0, 2): K.put(full, kick, a + s * b, .55)
    for s in (1, 3): K.put(full, clap, a + s * b, .25)
    for s in range(8): K.put(full, hat, a + s * b / 2, .10 if s % 2 else .05)
    r = SP[k % 4]
    for s, o in ((0, 0), (.5, 12), (1, 15), (1.5, 12), (2, 7), (2.5, 12), (3, 11), (3.5, 12)): K.put(spy, pluck(mid(r + o), .35), a + s * b, .26)
    K.put(spy, sum(pad(mid(r + o - 12), bar + .4) for o in (0, 3, 7)), a, .035); K.put(spy, hat, a + 1 * b, .08); K.put(spy, hat, a + 3 * b, .08)
    for s, i in ((0, 0), (1, 2), (2, 3), (3, 1)): K.put(box_, box(mid(c[i] + 12)), a + s * b, .17)
    for s, m in TUNE[k % 4][::2]: K.put(box_, box(mid(m + 12)), a + s * b, .13)
    K.put(box_, sum(pad(mid(m - 12), bar + .5) for m in c[:3]), a, .035)
tK, tM = W(11, "and") - .1, L(16) - .15; on = W(10, "on") + .05; hush = 1 - .95 * gate(t, W(10, "One") - .2, on, .15)
gB = gate(t, tK, tM, .5); gS = gate(t, L(5) - .15, tK, .3); gA = np.clip(1 - gB - gS, 0, 1); gF = np.maximum(gate(t, L(18) - .1, K.dur + 2, .1), .8 * gate(t, L(0) + .1, E(3), .2))
music = (gA * sun + gF * gA * full + gS * spy * 1.25 + gB * box_ * 1.3) * hush * np.clip(t / .15, 0, 1) * np.clip((K.dur - t) / .9, 0, 1)
fx = K.fx; fx += filt(K.noise(K.dur + .1)[:K.N], 200, 1500) * (.012 + .05 * gate(t, L(18), E(18), .3) + .03 * gate(t, L(5), L(6), .3))
for c, _ in C["cuts"][1:]: at(K.whoosh(), c - .25, .16)
def snore(): q = tt(1.1); return filt(np.sign(np.sin(TAU * np.cumsum(70 + 30 * np.sin(np.pi * q / 1.1)) / SR)), 80, 700) * np.sin(np.pi * q / 1.1) ** 1.5
def munch(): x = np.zeros(int(.5 * SR)); [x.__setitem__(slice(int(i * .13 * SR), int(i * .13 * SR) + int(.06 * SR)), filt(K.noise(.06), 900, 5000)[:int(.06 * SR)] * np.exp(-tt(.06) / .015)) for i in range(3)]; return x
def honk(f=420): q = tt(.28); return filt(np.sign(np.sin(TAU * f * q)) + np.sign(np.sin(TAU * f * 1.26 * q)), 250, 2600) * np.minimum(1, q / .01) * np.clip((.28 - q) / .04, 0, 1)
def clang(): q = tt(1.2); return sum(np.sin(TAU * f * q) * np.exp(-q / d) for f, d in ((310, .3), (823, .2), (1497, .12), (2390, .06))) + filt(K.noise(1.2), 800, 6000) * np.exp(-q / .03)
def click(): q = tt(.06); return filt(K.noise(.06), 1500, 9000) * np.exp(-q / .004) + np.sin(TAU * 1900 * q) * np.exp(-q / .006)
def cricket(): q = tt(.5); return np.sin(TAU * 4300 * q) * (np.sin(TAU * 28 * q) > 0) * np.sin(np.pi * q / .5)
def boom(): q = tt(1.8); return np.sin(TAU * np.cumsum(38 + 50 * np.exp(-q / .08)) / SR) * np.exp(-q / .5) + .3 * filt(K.noise(1.8), 60, 700) * np.exp(-q / .2)
def tick(): q = tt(.08); return np.sin(TAU * 1100 * q) * np.exp(-q / .012)
P = dict(click=(click, .8), boom=(boom, .7), ding=(lambda: ding(1568, 1.0), .35), snore=(snore, .35), munch=(munch, .5), honk=(honk, .12), clang=(clang, .35), sting=(lambda: K.sting(98, 1.5), .4), tick=(tick, .6), pop=(pop, .45), cheer=(lambda: K.crowd(2.4), .4))
for a, k in C["ev"]: f, g = P[k]; at(f(), a, g)
at(shimmer(1.0), .15, .2); at(snore(), W(1, "asleep") - 1.1, .25); at(munch(), W(2, "already"), .4); at(honk(520), W(3, "car"), .1); at(K.crowd(1.4, "gasp"), W(7, "terrified") - .3, .35); at(K.crowd(1.2, "gasp"), W(6, "law"), .2); at(K.crowd(1.6, "gasp"), W(17, "stared"), .25); at(shimmer(1.4), W(11, "turned"), .15); at(K.steps(1.5, 3), W(15, "walked"), .3); at(K.steps(1.4, 3), L(5) + .2, .3); at(K.thud(), W(9, "climbed") + .95, .45); at(shimmer(1.2), W(18, "whole"), .2); at(bell(523), L(16), .25)
for i in range(6): at(cricket(), L(5) + .3 + i * .75, .035)
for i, m in enumerate((72, 76, 79, 84)): at(box(mid(m + 12)), W(15, "string") + i * .11, .25); at(ding(mid(m + 12)), E(21) + .05 + i * .1, .25)
K.save(sys.argv[3], music, fx)
