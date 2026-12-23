#!/usr/bin/env python3
"""Music + effects for "the sea trades with you every night". usage: audio.py timing.json out_dir"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1]); L, E, W, t, at = K.L, K.E, K.W, K.t, K.at
# music: steel-pan island groove, swapping to low suspense for the theft and the wave, soft pads for Finn's father
beat = 60 / 106; bar = 4 * beat; happy = np.zeros(K.N); tense = np.zeros(K.N); warm = np.zeros(K.N); drum = np.zeros(K.N)
CH = [[60, 64, 67, 72], [65, 69, 72, 77], [67, 71, 74, 79], [60, 64, 67, 76]]; DK = [[57, 60, 64, 69], [57, 60, 65, 69], [55, 58, 62, 67], [52, 56, 59, 64]]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; c, d = CH[k % 4], DK[k % 4]
    for j, n in ((0, 0), (.75, 2), (1.5, 3), (2, 1), (2.75, 2), (3.25, 3), (3.5, 1)): K.put(happy, pan(mid(c[n] + 12)), a + j * beat, .16)
    for j in (0, 1.5, 2, 3.5): K.put(happy, np.sin(2 * np.pi * mid(c[0] - 24) * tt(.35)) * np.exp(-tt(.35) / .16), a + j * beat, .3)
    for j in range(8): K.put(tense, pan(mid(d[(j * 3) % 4]), .3), a + j * beat / 2, .1)
    K.put(tense, pad(mid(d[0] - 24), bar + .3), a, .1); K.put(warm, sum(pad(mid(m), bar + .5) for m in c[:3]), a, .035); K.put(warm, pan(mid(c[(k * 2) % 4] + 12), 1.0), a + beat, .09); K.put(warm, pan(mid(c[(k * 2 + 1) % 4] + 12), 1.0), a + 3 * beat, .07)
    for j in (0, 2): q = tt(.3); K.put(drum, np.sin(2 * np.pi * (46 + 80 * np.exp(-q / .025)) * q) * np.exp(-q / .11), a + j * beat, .5)
    for j in range(16): K.put(drum, filt(K.noise(.05), 6000) * np.exp(-tt(.05) / .012), a + j * beat / 4, .1 if j % 4 == 2 else .045)
gT = np.maximum(gate(t, L(9) + 1.2, L(16), .5), 0); gW = np.maximum(gate(t, L(7), E(8) + .1, .5), gate(t, L(16), L(19), .5)); gH = np.clip(1 - gT - gW, 0, 1)
music = (gH * happy + gT * filt(tense, None, 2600) * 1.5 + gW * warm * 1.5 + drum * (gH + .55 * gT)) * np.clip(t / .3, 0, 1) * np.clip((K.dur - t) / 1.0, 0, 1)
# effects
fx = K.fx; fx += .05 * K.surf()
cuts = [W(0, "thing") - .15, E(0) + .1, W(1, "something") - .1, E(1) + .1, W(2, "the") - .1, E(2) + .1, W(3, "got") - .2, E(3) + .1, W(4, "it") - .1, E(4) + .1, W(5, "he") - .15, W(5, "got") - .2, E(5) + .1, W(6, "and") - .1, E(6) + .1, W(7, "five") - .15, W(7, "never") - .15, E(7) + .1, W(8, "everyone") - .2, W(8, "never") - .15, E(8) + .1, W(9, "the") - .1, E(9) + .1, W(10, "then") - .15, E(10) + .1, E(11) + .1, W(12, "stealing") - .25, W(12, "trading") - .2, E(13) + .1, W(14, "then") - .15, E(14) + .1, W(15, "one") - .15, E(17) + .1, L(19) - .1, W(19, "it") - .1, E(19) + .1]
for c in cuts: at(K.whoosh(), c - .25, .2)
at(K.slurp(1.4), .3, .4); at(K.slurp(1.1), W(0, "thing") + .7, .4); at(K.splash(), E(0) + .55, .5); at(ding(1500), E(0) + .75, .3); at(shimmer(.7), W(1, "something") - .15, .25); at(ding(1980), W(1, "something") + .2, .3)
at(K.thud(), E(2) - 2.0, .15); at(K.splash(), W(2, "the") + .2, .6); at(K.crowd(1.6), W(2, "left", 1), .25); at(K.splash(.7), W(3, "got") - .15, .4); at(wah(120), W(3, "got") + .3, .35)
at(ding(1320), W(4, "love") - .02, .35); at(ding(1760), W(4, "love") + .12, .3); at(K.sting(131, 1.4, False), W(5, "gold") - .05, .3); at(K.splash(.6), W(5, "got") - .1, .35); at(wah(98, .9), W(5, "wet"), .4)
at(K.splash(), W(6, "and") - .1, .5); at(K.crowd(2.6), W(6, "turtle") - .2, .35); at(shimmer(.8), W(6, "and") - .2, .3)
for a in (W(7, "five") + .3, W(7, "five") + 1.7): at(K.thunder(), a, .55)
at(K.roar(2.4), W(7, "five") - .2, .2)
for i in range(6): at(ding(3000, .1), E(7) + .2 + i * .28, .1)
at(K.sting(73), W(9, "empty") - .05, .4); at(K.crowd(1.3, "gasp"), W(9, "empty") + .05, .35)
at(K.slurp(1.6), L(10) + .2, .45); at(K.thud(), L(10) + .75, .5); at(K.thud(), L(10) + 1.05, .5); at(K.slurp(1.6), W(10, "then") + .2, .4)
for i, m in enumerate((76, 74, 72, 74, 76, 76, 76)): at(ding(mid(m + 12) * (1 - .02 * i), .4), W(10, "then") + .1 + i * .2, .2)
at(K.splash(1.4), W(10, "then") + 1.85, .7); at(K.steps(2.6, 2.4), E(11) + .1, .3); at(pop(), W(12, "stealing"), .3); at(ding(2400), W(12, "trading") + .5, .3)
at(K.slurp(1.6), L(13), .5); at(K.sting(65), W(13, "noticed") - .3, .6)
q = tt(3.0); at(filt(K.noise(3.0), 100, 2500) * np.sin(np.pi * q / 3.0), L(14) - .1, .35); a = W(14, "then"); at(K.roar(L(17) + .4 - a), a, .75); at(K.crowd(3.2, "cheer"), L(15) - .1, .25); at(K.steps(2.2, 11), L(15) - .1, .3)
at(ding(1100), W(16, "down"), .3); at(K.sting(55, 2.4), L(17) + .3, .5); at(K.slurp(1.3), W(17, "took") - .3, .3); at(ding(1760, 1.0), W(17, "compass"), .25); q = tt(3); at(filt(K.noise(3), 150, 2500) * np.exp(-q / 1.1), W(17, "quietly"), .35)
at(K.splash(.7), E(17) + .1, .3); at(shimmer(1.0), W(18, "dad") - .5, .3); at(K.sting(131, 2.2, False), W(18, "dad"), .35); at(K.crowd(2.0), E(18) - .4, .3)
at(K.slurp(1.4), L(19) + .1, .5); at(K.splash(1.2), L(19) + 1.6, .6); at(pop(), W(19, "crab") - .45, .4); at(K.splash(.7), W(19, "it"), .35); at(wah(140, .4), W(19, "crab") + .1, .3)
for i in range(5): at(pop(), E(19) + .15 + i * .16, .22)
at(K.crowd(4.2), E(19) + .2, .4); at(K.sting(131, 2.4, False), E(20) - .1, .45)
for i, m in enumerate((72, 76, 79, 84)): at(ding(mid(m + 12)), E(20) + .1 + i * .11, .3)
gv = np.ones(K.N); 
for i in (14, 15, 16): gv *= 1 - .4 * gate(t, L(i), E(i), .15)
K.save(sys.argv[2], music, fx * gv)
