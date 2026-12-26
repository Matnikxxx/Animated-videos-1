#!/usr/bin/env python3
"""Music + effects for the chess film: Spanish guitar in a dark mode over a ticking clock, a gallop for the attacks, a slow one for the lost points.
usage: audio.py timing.json cues.json out_dir"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../_shared"))
from film_audio import *
def cello(m, d): q = tt(d); f = mid(m) * (1 + .004 * S(5, q)); p = TAU * np.cumsum(f) / SR; return filt(np.sign(np.sin(p)) + np.sign(np.sin(p * 1.004)), 60, 1200) * env(q, d, .15, .25) * .5
def bass(m, d=.5): return filt(pluck(m, d, .3), None, 800) * 1.5
def harp(m, d=1.4): q = tt(d); f = mid(m); return (S(f, q) + .3 * S(2 * f, q) + .1 * S(3 * f, q)) * np.exp(-q / .4) * np.minimum(1, q / .003)
cajon = np.sin(TAU * (70 * tt(.25) + 3 * (1 - np.exp(-tt(.25) / .02)))) * np.exp(-tt(.25) / .06) + .3 * filt(K.noise(.25), 200, 1500) * np.exp(-tt(.25) / .02); slap = filt(K.noise(.12), 1200, 7000) * np.exp(-tt(.12) / .018); palmas = filt(K.noise(.1), 1500, 6000) * np.exp(-tt(.1) / .012)
AND = [(40, 59, 64, 68), (41, 57, 60, 65), (43, 59, 62, 67), (41, 57, 60, 65)]  # E - F - G - F, the Spanish cadence
def opening():
    B = Bars(96, 8); b = B.b
    for k in range(8):
        c = AND[k % 4]; a = k * B.bar; B.put(bass(c[0], 1.2), a, .55); B.put(bass(c[0] + 7, .8), a + 2.5 * b, .35)
        for i in range(8): B.put(tick(), a + i * b / 2, .07 if i % 2 else .12); B.put(pluck(c[1 + (0, 1, 2, 1, 2, 1, 0, 1)[i]], 1, .7), a + i * b / 2, .16)
        for i in (1.5, 3, 3.5): B.put(cajon if i > 3.2 else slap, a + i * b, .16)
        B.put(cajon, a, .35)
        if k % 2: [B.put(pluck(m, .35, .9), a + (2 + j * .25) * b, .15) for j, m in enumerate((76, 77, 76, 74, 72, 71, 69, 68))]
        B.put(cello(c[0] + 12, B.bar), a, .08)
    return B.done()
def gallop():
    B = Bars(126, 8); b = B.b
    for k in range(8):
        c = [(45, 57, 60, 64), (43, 59, 62, 67), (41, 57, 60, 65), (40, 59, 64, 68)][k % 4]; a = k * B.bar
        for i in range(4):
            B.put(cajon, a + i * b, .45); B.put(cajon, a + (i + .5) * b, .2); B.put(cajon, a + (i + .75) * b, .25); B.put(slap, a + (i + .5) * b, .16); [B.put(pluck(m, .22, .9), a + (i + j) * b, .10) for m in c[1:] for j in (0, .5, .75)]; B.put(bass(c[0] + (0, 0, 7, 12)[i], .35), a + i * b, .45)
            B.put(palmas, a + (i + .5) * b, .22)
        for j, m in enumerate(((76, 0), (77, .5), (76, 1), (72, 2), (74, 2.5), (71, 3)) if k % 2 else ((69, 0), (72, 1), (76, 2), (81, 3))): B.put(pluck(m[0], .5, .9), a + m[1] * b, .2)
    return B.done()
def endgame():
    B = Bars(72, 8); b = B.b
    for k in range(8):
        c = [(33, 57, 60, 64), (41, 57, 60, 65), (38, 57, 62, 65), (40, 56, 59, 64)][k % 4]; a = k * B.bar; [B.put(cello(m, B.bar + .2), a, .10) for m in (c[0] + 12, c[1])]; B.put(bass(c[0], 1.5), a, .5)
        for i in range(4): B.put(tick(), a + i * b, .10); B.put(harp(c[1 + i % 3] + 12), a + (i + .5) * b, .12)
        B.put(cajon, a, .25)
    return B.done()
def crown():
    B = Bars(104, 8); b = B.b
    for k in range(8):
        c = [(33, 57, 60, 64), (43, 59, 62, 67), (36, 60, 64, 67), (41, 57, 60, 65)][k % 4]; a = k * B.bar; [B.put(cello(m, B.bar + .2), a, .07) for m in c[1:]]
        for i in range(4): B.put(cajon, a + i * b, .4); B.put(bass(c[0] + (0, 7, 12, 7)[i], .5), a + i * b, .45); B.put(palmas, a + (i + .5) * b, .15)
        for i in range(16): B.put(harp(c[1 + i % 3] + 12 + 12 * (i // 3 % 2), .7), a + i * b / 4, .07)
    return B.done()
mix(dict(opening=opening(), gallop=gallop(), endgame=endgame(), crown=crown()), [("opening", 0), ("endgame", L(5)), ("gallop", L(8)), ("opening", L(12)), ("crown", L(16)), ("gallop", L(20)), ("opening", L(28)), ("gallop", L(31)), ("endgame", L(35)), ("opening", L(43)), ("endgame", L(47)), ("crown", L(50)), ("opening", L(55)), ("gallop", L(57)), ("endgame", L(58)), ("opening", L(60))],
    [(W(2, "eight") - .15, 1.3), (W(6, "nothing") - .1, 1.0), (W(11, "nothing") - .1, 1.2), (W(31, "Two") - .3, 1.4), (W(46, "still") - .1, 1.2), (W(49, "number") - .1, 1.4), (W(53, "hundred") - .1, 1.6)], "chess")
