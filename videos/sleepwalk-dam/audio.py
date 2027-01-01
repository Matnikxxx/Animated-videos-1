#!/usr/bin/env python3
"""Music + effects for the sleepwalking town, all synthesised. usage: audio.py timing.json out_dir (reads sounds.json from make_story.py)
Grandpa's lullaby is hidden in the music from the start, hummed by the tap, and sung by the whole town at the end."""
import sys, os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../blocky-stories")
from sfx import *
K = Kit(sys.argv[1], seed=505); SN = json.load(open(H + "/sounds.json")); WD = K.tm["words"]; t, at, TAU = K.t, K.at, 2 * np.pi; N = K.noise
LN = [[x["s"] for x in WD if x["line"] == i] for i in range(len(K.tm["lines"]))]; T = lambda l, k=0: LN[l][k] if l < len(LN) else K.dur + 9
env = lambda q, d, a=.08, r=.2: np.minimum(1, q / a) * np.clip((d - q) / r, 0, 1)
def mix(x, y, a, g=1): i = int(a * SR); m = min(len(y), len(x) - i); x[i:i + m] += g * y[:max(0, m)] if m > 0 else 0
def felt(f, d=2.2): q = tt(d); return sum(np.sin(TAU * f * h * np.sqrt(1 + .0004 * h * h) * q) / h ** 2 * np.exp(-q * (1 + .7 * h)) for h in range(1, 6)) * np.minimum(1, q / .008)
def cello(f, d): q = tt(d); v = np.cumsum(f * (1 + .005 * np.sin(TAU * 5.1 * q) * np.minimum(1, q / .4))) / SR; return filt(sum(np.sin(TAU * h * v) / h for h in range(1, 10)), 60, 1500) * np.minimum(1, q / .18) * np.clip((d - q) / .25, 0, 1)
def bassp(f): q = tt(.7); return sum(np.sin(TAU * f * h * q) / h * np.exp(-q * (4 + 3 * h)) for h in range(1, 6)) * np.minimum(1, q / .003)
def low(f, d): q = tt(d); return filt(sum(np.sin(TAU * f * h * r * q) / h for h in range(1, 9) for r in (.994, 1.006)), None, 380) * np.minimum(1, q / .6) * np.clip((d - q) / .6, 0, 1)
def night(d): d += .3; q = tt(d); c = sum(np.sin(TAU * f * q) * (np.sin(TAU * r * q) > .2) for f, r in ((3900, 7.1), (4350, 5.3))); return .16 * filt(c, 2000, 7000) * env(q, d) + .5 * filt(N(d), 100, 600) * env(q, d)
def wind(d): d += .3; q = tt(d); return filt(N(d), 200, 1100) * (.6 + .4 * np.sin(TAU * .8 * q)) * env(q, d, .2, .3)
def far(x): return filt(x, None, 900)
def birds(d): d += .2; q = tt(d); x = .3 * filt(N(d), 200, 1500) * env(q, d); c = tt(.15); [mix(x, np.sin(TAU * np.cumsum(3000 + 800 * np.sin(TAU * 14 * c)) / SR) * np.sin(np.pi * c / .15), K.rng.uniform(0, max(.01, d - .2)), .35) for _ in range(int(d * 2) + 1)]; return x
def tuba(): x = np.zeros(int(.9 * SR)); [mix(x, bassp(mid(m)) * 1.2, i * .22) for i, m in enumerate((38, 32))]; return x
def slide(): q = tt(.5); return filt(N(.5), 400, 3000) * np.sin(np.pi * q / .5)
def clunk(): q = tt(.3); return np.sin(TAU * 180 * q) * np.exp(-q / .03) + .5 * np.sin(TAU * 1450 * q) * np.exp(-q / .02) + .5 * filt(N(.3), 800, 5000) * (np.exp(-q / .006) + .7 * np.exp(-np.abs(q - .07) / .006))
def creak(): q = tt(.9); return filt(np.sign(np.sin(TAU * np.cumsum(120 + 110 * np.sin(TAU * .6 * q)) / SR)) * (np.sin(TAU * 29 * q) > -.1), 250, 2000) * np.sin(np.pi * q / .9)
def shout(): x = K.crowd(.9).copy(); mix(x, callers(.5), 0, .5); return x
def laugh(d): d = min(d, 1.4); return K.crowd(d) * (.35 + .65 * (np.sin(TAU * 6.5 * tt(d)) > 0))
def heart(d): x = np.zeros(int((d + .3) * SR)); [mix(x, np.sin(TAU * 50 * tt(.17)) * np.sin(np.pi * tt(.17) / .17), a + o, v) for a in np.arange(0, d, .7) for o, v in ((0, 1), (.2, .7))]; return x
def pch(ms, d=1.6): return sum(felt(mid(m), d) for m in ms)
def kal(f, d=1.3): q = tt(d); return (np.sin(TAU * f * q) + .35 * np.sin(TAU * 2.02 * f * q) * np.exp(-q / .2) + .3 * np.sin(TAU * 5.4 * f * q) * np.exp(-q / .03) + .12 * np.sign(np.sin(TAU * 3 * f * q)) * np.exp(-q / .05)) * np.exp(-q / .38) * np.minimum(1, q / .002)
def glass(f, d): q = tt(d); return sum(np.sin(TAU * f * r * q + .6 * np.sin(TAU * 4.6 * q)) * a for r, a in ((1, 1), (2.003, .25), (3.01, .08))) * np.minimum(1, q / .5) * np.clip((d - q) / .6, 0, 1)
def brush(): return filt(N(.14), 2500, 9000) * np.exp(-tt(.14) / .04)
def cloth(): q = tt(.45); return filt(N(.45), 400, 3200) * np.sin(np.pi * q / .45) * (.6 + .4 * np.sin(TAU * 11 * q))
def blub(): x = np.zeros(int(.7 * SR)); [mix(x, bub(f), a) for f, a in ((420, 0), (560, .13), (760, .25), (980, .36))]; return x
def squish(): q = tt(.3); return (np.sin(TAU * np.cumsum(300 - 500 * q) / SR) + .6 * filt(N(.3), 300, 1500)) * np.sin(np.pi * q / .3)
def scribble(d): d = min(d, 1.6); q = tt(d); return filt(N(d), 1800, 7000) * np.abs(np.sin(TAU * 4.4 * q)) ** .6 * (.6 + .4 * np.sin(TAU * 1.3 * q)) * env(q, d, .02, .05)
def rooster(): x = np.zeros(int(1.2 * SR)); [mix(x, filt(np.sign(np.sin(TAU * np.cumsum(np.linspace(f0, f1, int(d * SR))) / SR)), 600, 3500) * env(tt(d), d, .02, .05), a) for f0, f1, d, a in ((620, 780, .12, 0), (700, 860, .12, .15), (760, 1080, .2, .3), (1080, 640, .5, .52))]; return x
def crunch(): x = np.zeros(int(.3 * SR)); [mix(x, filt(N(.05), 900, 6000) * np.exp(-tt(.05) / .01), a) for a in (0, .05, .11)]; return x
def motor(d): d = min(d + .3, 3); q = tt(d); f = 30 + 60 * np.minimum(1, q / .8); return filt(np.sign(np.sin(TAU * np.cumsum(f) / SR)) * .5 + N(d) * (.5 + .5 * np.sin(TAU * np.cumsum(f / 5) / SR)), 50, 1400) * env(q, d)
def rise(d): d = max(.6, min(d, 1.4)); q = tt(d); return (np.sin(TAU * np.cumsum(180 * 4 ** (q / d)) / SR) + .5 * filt(N(d), 600, 5000)) * (q / d) ** 1.5
def feedback(): q = tt(.7); return np.sin(TAU * (1900 * q + 40 * q * q)) * np.sin(np.pi * q / .7) ** 2
def drip(): return bub(1200) * 1.0
def callers(d): d = min(d + .3, 3); q = tt(d); x = np.zeros(len(q)); [x.__iadd__(filt(np.sign(np.sin(TAU * np.cumsum(f * (1 + .12 * np.sin(TAU * r * q))) / SR)), F * .85, F * 1.15) * (.5 + .5 * np.sin(TAU * r * 1.7 * q + f))) for f, r, F in ((180, .9, 700), (240, 1.3, 1100), (310, .7, 850), (150, 1.6, 500))]; return x * env(q, d, .2, .3)
def hum(d): d = min(d + .3, 3); q = tt(d); return sum(np.sin(TAU * np.cumsum(f * (1 + .02 * np.sin(TAU * 3.3 * q + f))) / SR) for f in (110, 116.5, 164.8, 233)) * env(q, d, .25, .4)
# --- Grandpa's song, in G: phrase one asks, phrase two answers
ONE, TWO = [(67, 1), (71, 1), (74, 1.5), (72, .5), (69, 1)], [(71, 1), (67, 1), (69, 1.5), (66, .5), (67, 1.5)]
def voice(f, d, form=(480, 950)): q = tt(d); x = filt(np.sign(np.sin(TAU * np.cumsum(f * (1 + .009 * np.sin(TAU * 5.3 * q) * np.minimum(1, q / .2))) / SR)), None, 1500); return sum(filt(x, F * .8, F * 1.25) for F in form) * np.minimum(1, q / .05) * np.clip((d - q) / .09, 0, 1)
def tune(ph, d, v=voice, oct=-12, u=.3): x = np.zeros(int((d + .6) * SR)); a = 0; [(mix(x, v(mid(m + oct), n * u + .05), sum(k for _, k in ph[:i]) * u)) for i, (m, n) in enumerate(ph) if sum(k for _, k in ph[:i]) * u < d]; return x
def pipe(x): y = filt(x, 260, 1500); z = y.copy(); [mix(z, y, k * .031, .5 ** k) for k in (1, 2, 3)]; return z  # short metal echoes
def choir(d): x = tune(ONE, d) + .7 * tune(ONE, d, oct=0) + .5 * tune(ONE, d, oct=-5); [mix(x, tune(ONE, d, lambda f, n: voice(f * r, n, (600, 1100))), o, .5) for r, o in ((1.006, .02), (.993, .045), (2.01, .03))]; return x
b = 60 / 92; bar = 4 * b
fun, soft, eerie, run, home = (np.zeros(K.N) for _ in range(5))
CH = [[43, 55, 59, 62], [40, 52, 55, 59], [36, 52, 55, 60], [38, 54, 57, 62]]; MIN = [[40, 52, 55, 59], [36, 48, 52, 55], [45, 52, 57, 60], [47, 51, 54, 57]]
MEL = [(67, 71, 74, 72), (71, 67, 69, 66), (67, 71, 74, 72), (69, 66, 67, 67)]
def box(f, d=1.6): q = tt(d); return (np.sin(TAU * f * q) + .5 * np.sin(TAU * 3.01 * f * q) * np.exp(-q / .12) + .2 * np.sin(TAU * 6.3 * f * q) * np.exp(-q / .03)) * np.exp(-q / .5) * np.minimum(1, q / .002)
for k in range(int(K.dur / bar) + 1):
    a = k * bar; M, m, u = CH[k % 4], MIN[k % 4], MEL[k % 4]
    for s in (0, 2): K.put(fun, bassp(mid(M[0] + (7 if s else 0))), a + s * b, .42)
    for s in (1, 3): [K.put(fun, kal(mid(n + 12), .5), a + s * b, .07) for n in M[1:]]; K.put(fun, brush(), a + s * b, .09)
    for s, n in zip((0, 1, 2, 3.5), u): K.put(fun, box(mid(n + 12)), a + s * b, .11); K.put(home, box(mid(n + 12)), a + s * b, .14)
    for s, n in zip((0, 1.5, 3), (u[0], u[2], u[1])): K.put(soft, felt(mid(n)), a + s * b, .17)
    for n in M: K.put(soft, felt(mid(n)), a, .09); K.put(home, felt(mid(n)), a, .12); K.put(home, cello(mid(n), bar + .2), a, .035)
    K.put(soft, glass(mid(u[0] + 12), bar), a, .016); K.put(home, cello(mid(M[0]), bar + .2), a, .07); K.put(home, glass(mid(u[2] + 12), bar), a, .02)
    for n in (m[0], m[0] + 7): K.put(eerie, low(mid(n), bar + .6), a, .08)
    for s, n in zip((0, 1.5, 3), (u[0], u[0] + 1, u[1])): K.put(eerie, glass(mid(n + 12), 1.6), a + s * b, .05)
    K.put(eerie, kal(mid(m[1 + k % 3] + 24), 1.6), a + 2.5 * b, .07)
    for s in range(8): K.put(run, bassp(mid(m[0] + (0, 0, 7, 0, 12, 0, 7, 3)[s])), a + s * b / 2, .27); K.put(run, kal(mid(m[1 + s % 3] + 24), .5), a + s * b / 2 + b / 4, .06)
    for s in (0, 1.5, 2, 3.5): K.put(run, K.thud()[:int(.3 * SR)], a + s * b, .24)
def span(*L, f=.3): return np.maximum.reduce([gate(t, a, z, f) for a, z in L])
gF = span((T(0), T(1)), (T(2), T(4)), (T(6), T(9)), (T(23), T(25)), (T(33), K.dur + 9)); gS = span((T(1), T(2)), (T(4), T(5)), (T(9), T(10)), (T(20, 14), T(21)), (T(26), T(27)), (T(30), T(32)))
gE = span((T(5), T(6)), (T(10), T(12, 2)), (T(16), T(19)), (T(29), T(30))); gR = span((T(13), T(16)), (T(21), T(23))); gH = span((T(19), T(20, 14)), (T(28), T(29)), (T(32), T(33)))
hush = np.ones(K.N)
for a, z, v in ((T(12), T(13), .95), (T(17), T(18), .55), (T(21, 17), T(22), .8), (T(27), T(28) - .05, .97), (T(33, 9), K.dur + 9, .3)) + tuple((x[1], x[1] + x[2], .72) for x in SN if x[0].startswith("song")): hush = np.minimum(hush, 1 - v * gate(t, a, z, .12))
music = (gF * fun + gS * soft * 1.2 + gE * eerie * 1.1 + gR * run + gH * home * 1.15) * hush * np.clip((t + .05) / .05, 0, 1) * np.clip((K.dur - t) / .9, 0, 1)
# --- effects
def snore(d): d = max(1., min(d, 1.3)); q = tt(d); h = d * .55; i = np.sin(np.pi * np.clip(q / h, 0, 1)); o = np.sin(np.pi * np.clip((q - h) / (d - h), 0, 1)); return filt(np.sign(np.sin(TAU * np.cumsum(46 + 10 * q) / SR)) * .8 + N(d), 120, 900) * i + .35 * filt(N(d), 900, 3200) * o
def rope(): q = tt(.55); return filt(N(.55), 250, 2400) * (np.sin(TAU * np.cumsum(26 + 22 * q) / SR) > .3) * np.sin(np.pi * q / .55)
def snapr(): q = tt(.5); return filt(N(.5), 700, 9000) * np.exp(-q / .012) * 2 + np.sin(TAU * np.cumsum(300 * np.exp(-q / .08) + 70) / SR) * np.exp(-q / .1) + .4 * filt(N(.5), 400, 2500) * np.exp(-q / .14)
def shuffle(d): x = np.zeros(int((d + .4) * SR)); [mix(x, filt(N(.24), 500, 3500) * np.sin(np.pi * tt(.24) / .24) ** 2, a, K.rng.uniform(.6, 1)) for a in np.arange(.05, d, .36)]; return x
def pant(d): x = np.zeros(int((d + .2) * SR)); [mix(x, filt(N(.1), 900, 4000) * np.hanning(int(.1 * SR)), a) for a in np.arange(0, d - .1, .17)]; return x
def crackbig(): q = tt(1.3); x = 1.4 * filt(N(1.3), 60, 700) * np.exp(-q / .3) + np.sin(TAU * (38 + 50 * np.exp(-q / .07)) * q) * np.exp(-q / .35); [mix(x, filt(N(.09), 500, 7000) * np.exp(-tt(.09) / .012), a, g) for a, g in ((0, 1.6), (.06, 1), (.17, 1.2), (.3, .8), (.46, .7), (.7, .4))]; return x
def jet(d): d += .25; return (filt(N(d), 300, 4200) + .8 * filt(N(d), 60, 300)) * env(tt(d), d, .1, .2)
def rain(d): d += .25; return (filt(N(d), 1200, 9000) * (.8 + .2 * K.rng.random(int(d * SR))) + .6 * filt(N(d), 150, 700)) * env(tt(d), d, .12, .2)
def river(d): d += .3; q = tt(d); return filt(N(d), 250, 2200) * (.7 + .3 * np.sin(TAU * 1.7 * q)) * env(q, d, .2, .3)
def pianodrop(): x = np.zeros(int(1.8 * SR)); mix(x, K.thud(), 0, 1.6); [mix(x, felt(mid(n), 1.7), .01 + i * .004, .5) for i, n in enumerate((31, 32, 38, 43, 49, 54, 61, 66, 73))]; return x
def strain(d): d = min(d, 1.6); q = tt(d); return voice(115 + 0 * d, d, (420, 800))[:len(q)] * (.5 + .5 * np.sin(TAU * 17 * q)) + .25 * filt(N(d), 300, 1500) * env(q, d)
def honk(): q = tt(.4); return filt(sum(np.sign(np.sin(TAU * f * q)) for f in (311, 392)), 200, 2200) * env(q, .4, .01, .05)
def splat(): q = tt(.5); return filt(N(.5), 120, 1600) * np.exp(-q / .07) + K.slurp(.5)[:len(q)] * .4
def slap(): q = tt(.18); return filt(N(.18), 400, 3800) * np.exp(-q / .02) + np.sin(TAU * 150 * q) * np.exp(-q / .03)
def baa(): q = tt(.55); return filt(np.sign(np.sin(TAU * np.cumsum(330 + 22 * np.sign(np.sin(TAU * 11 * q)) - 60 * q) / SR)), 450, 2400) * env(q, .55, .04, .15)
def yawn(): q = tt(1.3); return filt(np.sign(np.sin(TAU * np.cumsum(170 + 90 * np.sin(np.pi * q / 1.3) - 40 * q) / SR)), 300, 1100) * np.sin(np.pi * q / 1.3) + .2 * filt(N(1.3), 800, 3000) * np.sin(np.pi * q / 1.3)
def echo(): x = filt(shout(), 450, 2600); y = np.zeros(int(2.2 * SR)); [mix(y, x, a, g) for a, g in ((.28, .6), (.6, .35), (.95, .18))]; return y
def creakbig(): x = np.zeros(int(1.4 * SR)); mix(x, np.interp(np.arange(int(1.35 * SR)) / 1.5, np.arange(int(.9 * SR)), creak()), 0); return x
def reveal(): x = shimmer(1.3).copy(); [mix(x, box(mid(n), .9), i * .07, .6) for i, n in enumerate((67, 71, 74, 79))]; return x
P = {"snore": (snore, .3), "creak": (creak, .13), "rope": (rope, .22), "snapr": (snapr, .5), "riser": (rise, .13), "night": (night, .13), "hitlow": (lambda: filt(K.thud(), None, 200) * 1.3, .5), "shuffle": (shuffle, .2), "memory": (lambda: shimmer(1.2), .06), "chordlow": (lambda: pch((40, 47, 52, 55), 2), .28), "wind": (wind, .18), "whoosh": (K.whoosh, .25), "day": (birds, .07), "pop_a": (pop, .26), "pop_b": (lambda: bub(700), .33), "pant": (pant, .25), "rooster": (rooster, .12), "squish": (squish, .3), "tuba": (tuba, .42), "clink": (lambda: ding(2300, .5), .17), "crunch": (crunch, .24), "sparkle": (lambda: shimmer(.8), .13), "hit": (K.thud, .6), "crowdlow": (callers, .07), "song": (lambda d: pipe(tune(ONE, d)), .36), "song2": (lambda d: pipe(tune(TWO, d)), .36), "songbig": (choir, .3), "clunk": (clunk, .32), "pianodrop": (pianodrop, .42), "laugh": (laugh, .26), "river": (river, .12), "thunder": (K.thunder, .42), "rain": (rain, .1), "hum": (hum, .07), "drip": (drip, .26), "belltoll": (lambda: far(bell(196, 2.6)), .32), "crackbig": (crackbig, .5), "jet": (jet, .13), "motor": (motor, .2), "honk": (honk, .14), "splat": (splat, .36), "slide": (slide, .2), "strain": (strain, .25), "panic": (lambda d: K.crowd(min(d + .3, 2), "gasp"), .26), "run": (lambda d: K.steps(d, 5), .4), "gasp": (lambda: K.crowd(.9, "gasp"), .22), "reveal": (reveal, .2), "ding": (ding, .2), "slap": (slap, .3), "feedback": (feedback, .035), "heart": (heart, .6), "shouted": (shout, .05), "echo": (echo, .16), "blub": (blub, .36), "baa": (baa, .2), "yawn": (yawn, .22), "thud": (K.thud, .5), "chord": (lambda: pch((55, 59, 62, 67, 71), 2.2), .2), "creakbig": (creakbig, .2), "scribble": (scribble, .13), "slurp": (K.slurp, .2)}
for n, a, d in SN:
    f, v = P[n]
    try: x = f(max(.25, d))
    except TypeError: x = f()
    assert np.isfinite(x).all(), n
    at(x / (np.abs(x).max() + 1e-9) ** .5, a, v)
K.fx *= np.clip((K.dur - .5 - t) / .5, 0, 1); K.save(sys.argv[2], music, K.fx)
