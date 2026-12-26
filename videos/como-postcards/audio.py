#!/usr/bin/env python3
"""Music + effects for the lake film: mandolin and accordion waltz, a sunny strolling guitar, a big-night march and a thoughtful one for the bill.
usage: audio.py timing.json cues.json out_dir"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../_shared"))
from film_audio import *
def acc(m, d): q = tt(d); f = mid(m); return filt(sum(np.sign(S(f * r, q)) + .4 * S(2 * f * r, q) for r in (.997, 1.003)), 150, 2600) * env(q, d, .05, .08) * .4
def bass(m, d=.5): return filt(pluck(m, d, .3), None, 900) * 1.4
def trem(m, d): return many(lambda: pluck(m, .2, .8), max(1, int(d / .075)), .075)
def pad2(m, d): q = tt(d); f = mid(m); return filt(sum(np.sign(S(f * r, q)) for r in (.996, 1.004)), 80, 1100) * env(q, d, .4, .5)
kick = np.sin(TAU * (52 * tt(.35) + 5 * (1 - np.exp(-tt(.35) / .03)))) * np.exp(-tt(.35) / .11); tamb = filt(K.noise(.14), 5000) * np.exp(-tt(.14) / .03); clap = filt(K.noise(.16), 900, 5000) * np.exp(-tt(.16) / .03)
def waltz():
    B = Bars(148, 16, 3); b = B.b; ch = [(43, 59, 62, 67), (43, 59, 62, 67), (38, 57, 60, 66), (38, 57, 60, 66), (38, 57, 60, 66), (38, 57, 60, 66), (43, 59, 62, 67), (43, 59, 62, 67), (36, 60, 64, 67), (36, 60, 64, 67), (43, 59, 62, 67), (40, 59, 64, 67), (45, 57, 60, 64), (38, 57, 60, 66), (43, 59, 62, 67), (43, 59, 62, 67)]
    for k, c in enumerate(ch):
        a = k * B.bar; B.put(bass(c[0] + (7 if k % 2 else 0)), a, .6); [B.put(pluck(m, .35, .6), a + i * b, .13) for i in (1, 2) for m in c[1:]]; [B.put(tamb, a + i * b, .06) for i in (1, 2)]; [B.put(acc(m, B.bar), a, .035) for m in c[1:]]
    for m, s, d in ((74, 0, 2), (71, 2, 1), (79, 3, 3), (78, 6, 2), (76, 8, 1), (74, 9, 3), (72, 12, 2), (69, 14, 1), (78, 15, 3), (76, 18, 1), (74, 19, 1), (72, 20, 1), (71, 21, 3), (76, 24, 2), (79, 26, 1), (84, 27, 3), (83, 30, 2), (79, 32, 1), (76, 33, 3), (72, 36, 1), (76, 37, 1), (81, 38, 1), (78, 39, 2), (74, 41, 1), (79, 42, 5)): B.put(trem(m, d * b * .92), s * b, .14)
    return B.done()
def stroll():
    B = Bars(104, 8); b = B.b; ch = [(36, 60, 64, 67), (33, 57, 60, 64), (41, 57, 60, 65), (43, 59, 62, 67)]
    for k in range(8):
        c = ch[k % 4]; a = k * B.bar
        for i, m in enumerate((c[0], c[0] + 7, c[0] + 12, c[0] + 7)): B.put(bass(m), a + i * b, .5); [B.put(pluck(n, .4, .6), a + (i + .5) * b, .10) for n in c[1:]]; B.put(tamb, a + (i + .5) * b, .08)
        B.put(kick, a, .35); B.put(kick, a + 2 * b, .35); B.put(clap, a + b, .12); B.put(clap, a + 3 * b, .12)
        for i, q in enumerate((0, .5, 1, 2, 2.5, 3) if k % 2 == 0 else (.5, 1.5, 2, 3)): B.put(pluck(c[1 + (i * 2 + k) % 3] + 12, .8, .8), a + q * b, .16)
    return B.done()
def night():
    B = Bars(120, 8); b = B.b; ch = [(33, 57, 60, 64), (41, 57, 60, 65), (36, 55, 60, 64), (43, 55, 59, 62)]
    for k in range(8):
        c = ch[k % 4]; a = k * B.bar; [B.put(pad2(m, B.bar + .2), a, .07) for m in c[1:]]
        for i in range(4): B.put(kick, a + i * b, .45); B.put(tamb, a + (i + .5) * b, .10)
        for i in range(8): B.put(bass(c[0] + (12 if i % 2 else 0), .3), a + i * b / 2, .4)
        for i in (1, 3): B.put(clap, a + i * b, .25)
        for i, q in enumerate((0, .75, 1.5, 2.25, 3)): B.put(trem(c[1 + i % 3] + 12, .5 * b), a + q * b, .12)
    return B.done()
def think():
    B = Bars(76, 8); b = B.b; ch = [(33, 57, 60, 64), (38, 57, 62, 65), (40, 56, 59, 64), (33, 57, 60, 64)]
    for k in range(8):
        c = ch[k % 4]; a = k * B.bar; B.put(bass(c[0], 1.4), a, .5); B.put(bass(c[0] + 7, 1), a + 2 * b, .35); [B.put(acc(m, B.bar), a, .04) for m in c[1:]]
        for i in range(8): B.put(pluck(c[1 + (0, 1, 2, 1, 0, 1, 2, 1)[i]], 1.2, .4), a + i * b / 2, .13)
        if k % 2 == 0: B.put(trem(c[3] + 12, 1.6 * b), a + b, .08); B.put(trem(c[2] + 12, b), a + 3 * b, .08)
    return B.done()
mix(dict(waltz=waltz(), stroll=stroll(), night=night(), think=think()), [("night", 0), ("waltz", L(2)), ("think", L(5)), ("waltz", L(8)), ("stroll", L(10)), ("night", L(17)), ("stroll", L(19)), ("think", L(24)), ("night", L(28)), ("think", L(39)), ("stroll", L(45)), ("think", L(46)), ("waltz", L(52)), ("night", L(54)), ("waltz", L(56))],
    [(W(0, "nine") - .15, 1.5), (L(18) - .1, 1.6), (W(32, "Nine") - .15, 1.6), (W(39, "price") - .1, 1.2), (W(49, "gone") - .1, 1.2)], "water")
