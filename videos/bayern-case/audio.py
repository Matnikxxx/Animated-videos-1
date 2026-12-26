#!/usr/bin/env python3
"""Music + effects for the detective film: smoky noir (walking bass, brushes, lonely muted horn), a tense stakeout loop, and a warmer one for the league table.
usage: audio.py timing.json cues.json out_dir"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../_shared"))
from film_audio import *
def bass(m, d=.6): q = tt(d); f = mid(m); return (S(f, q) + .45 * S(2 * f, q) * np.exp(-q / .12)) * np.exp(-q / .3) * np.minimum(1, q / .006)
def rhodes(m, d=2.6): q = tt(d); f = mid(m); return (S(f, q) + .5 * np.sin(TAU * f * q + 1.1 * np.exp(-q / .3) * S(f, q)) + .12 * S(7 * f, q) * np.exp(-q / .05)) * np.exp(-q / 1.1) * (1 + .22 * S(4.6, q)) * env(q, d, .004, .3)
def horn2(m, d): q = tt(d); f = mid(m) * (1 + .006 * S(5.1, q) * np.clip((q - .25) / .3, 0, 1)); p = TAU * np.cumsum(f * np.ones(len(q))) / SR; return filt(np.sin(p) + .5 * np.sin(2 * p) + .35 * np.sin(3 * p) + .2 * np.sin(4 * p) + .12 * K.noise(d)[:len(q)], 180, 2400) * env(q, d, .09, .18)
def strings(m, d): q = tt(d); f = mid(m); return filt(sum(np.sign(S(f * r, q)) for r in (.996, 1.004)), 80, 1500) * env(q, d, .4, .5) * (1 + .5 * S(9, q))
brush = filt(K.noise(.3), 2200, 8000) * np.sin(np.pi * tt(.3) / .3) ** 1.6; ride = (sum(S(f, tt(.4)) for f in (3140, 4270, 5630)) * .3 + filt(K.noise(.4), 6000)) * np.exp(-tt(.4) / .08); kick = np.sin(TAU * (48 * tt(.35) + 4 * (1 - np.exp(-tt(.35) / .03)))) * np.exp(-tt(.35) / .11)
def noir():
    B = Bars(74, 8); b = B.b; ch = [(33, 55, 60, 64, 71), (38, 53, 57, 60, 64), (40, 56, 59, 62, 65), (33, 55, 60, 64, 67)]
    for k in range(8):
        c = ch[k % 4]; a = k * B.bar; n = ch[(k + 1) % 4][0]
        for i, m in enumerate((c[0], c[0] + 7, c[0] + 10, n + (1 if n < c[0] else -1))): B.put(bass(m), a + i * b, .5); B.put(brush, a + (i + .1) * b, .08); B.put(ride, a + (i + (.66 if i % 2 else 0)) * b, .05)
        [B.put(rhodes(m), a + (.02 * j) + (k % 2) * 1.5 * b, .10) for j, m in enumerate(c[1:])]
    for m, s, d in ((76, 0, 2.4), (74, 2.5, .5), (72, 3, 1), (69, 4, 3), (71, 8, 1.5), (72, 9.5, .5), (74, 10, 2), (68, 12, 3), (76, 16, 1.5), (79, 17.5, 2.4), (77, 20, 1), (74, 21, 2.5), (71, 24, 2), (68, 26, 1), (69, 28, 3.4)): B.put(horn2(m, d * b), s * b, .13)
    return B.done()
def stake():
    B = Bars(100, 8); b = B.b; ch = [(33, 57, 60, 64), (33, 57, 60, 65), (32, 56, 59, 64), (31, 55, 59, 62)]
    for k in range(8):
        c = ch[k % 4]; a = k * B.bar; [B.put(strings(m, B.bar + .3), a, .06) for m in c[1:]]
        for i in range(8): B.put(bass(c[0] + (0, 0, 12, 0, 0, 10, 12, 7)[i], .3), a + i * b / 2, .4); B.put(tick(), a + i * b / 2, .05)
        for i in (0, 1.5, 2.5): B.put(kick, a + i * b, .4)
        for i in (1, 3): B.put(brush, a + i * b, .2)
        if k % 2: [B.put(rhodes(m + 12, 1.2), a + (2 + j * .5) * b, .10) for j, m in enumerate(c[1:])]
    return B.done()
def warm():
    B = Bars(92, 8); b = B.b; ch = [(36, 52, 55, 59, 64), (33, 52, 55, 60, 64), (38, 53, 57, 60, 65), (31, 53, 57, 59, 65)]
    for k in range(8):
        c = ch[k % 4]; a = k * B.bar
        for i, m in enumerate((c[0], c[0] + 7, c[0] + 12, c[0] + 7)): B.put(bass(m), a + i * b, .45); B.put(ride, a + (i + .5) * b, .07); B.put(kick if i % 2 == 0 else brush, a + i * b, .3 if i % 2 == 0 else .2)
        for q in (0, 1.5, 2.5): [B.put(rhodes(m, 1.4), a + q * b, .09) for m in c[1:]]
        for i, q in enumerate((.5, 1, 2, 3, 3.5)): B.put(rhodes(c[1 + i % 4] + 24, .9), a + q * b, .06)
    return B.done()
mix(dict(noir=noir(), stake=stake(), warm=warm()), [("noir", 0), ("stake", L(5)), ("noir", L(14)), ("stake", L(18)), ("noir", L(23)), ("stake", L(31)), ("noir", L(41)), ("warm", L(47)), ("noir", L(54)), ("stake", L(57)), ("noir", L(59))],
    [(W(0, "ever") - .1, 1.3), (W(1, "five") - .4, 1.7), (W(11, "Gone") - .15, 1.3), (W(19, "Not") - .1, 1.2), (W(36, "Five", 1) - .3, 1.8), (W(48, "table") - .3, 1.6), (W(56, "verdict") - .1, 1.6), (W(56, "fell") - .1, 1.4)], "paper")
