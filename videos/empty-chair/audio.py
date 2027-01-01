#!/usr/bin/env python3
"""Music + effects for the empty chair, all synthesised. usage: audio.py timing.json out_dir (reads sounds.json from make_story.py)
The kalimba tune has four notes, and the fourth is missing from every bar. It is heard for the first time when Pip is seen."""
import sys, os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../blocky-stories")
from sfx import *
K = Kit(sys.argv[1], seed=404); SN = json.load(open(H + "/sounds.json")); WD = K.tm["words"]; t, at, TAU = K.t, K.at, 2 * np.pi; N = K.noise
LN = [[x["s"] for x in WD if x["line"] == i] for i in range(len(K.tm["lines"]))]; T = lambda l, k=0: LN[l][k] if l < len(LN) else K.dur + 9
env = lambda q, d, a=.08, r=.2: np.minimum(1, q / a) * np.clip((d - q) / r, 0, 1)
def mix(x, y, a, g=1): i = int(a * SR); m = min(len(y), len(x) - i); x[i:i + m] += g * y[:max(0, m)] if m > 0 else 0
def dulc(f, d=1.5): q = tt(d); return sum(np.sin(TAU * f * h * r * q) / h ** 1.1 * np.exp(-q * (1.6 + .9 * h)) for h in range(1, 8) for r in (1, 1.0022)) * np.minimum(1, q / .0015)
def felt(f, d=2.2): q = tt(d); return sum(np.sin(TAU * f * h * np.sqrt(1 + .0004 * h * h) * q) / h ** 2 * np.exp(-q * (1 + .7 * h)) for h in range(1, 6)) * np.minimum(1, q / .008)
def cello(f, d): q = tt(d); v = np.cumsum(f * (1 + .005 * np.sin(TAU * 5.1 * q) * np.minimum(1, q / .4))) / SR; return filt(sum(np.sin(TAU * h * v) / h for h in range(1, 10)), 60, 1500) * np.minimum(1, q / .18) * np.clip((d - q) / .25, 0, 1)
def bassp(f): q = tt(.7); return sum(np.sin(TAU * f * h * q) / h * np.exp(-q * (4 + 3 * h)) for h in range(1, 6)) * np.minimum(1, q / .003)
def low(f, d): q = tt(d); return filt(sum(np.sin(TAU * f * h * r * q) / h for h in range(1, 9) for r in (.994, 1.006)), None, 380) * np.minimum(1, q / .6) * np.clip((d - q) / .6, 0, 1)
def night(d): d += .3; q = tt(d); c = sum(np.sin(TAU * f * q) * (np.sin(TAU * r * q) > .2) for f, r in ((3900, 7.1), (4350, 5.3))); return .16 * filt(c, 2000, 7000) * env(q, d) + .5 * filt(N(d), 100, 600) * env(q, d)
def hum(d): d = min(d + .3, 3); q = tt(d); return sum(np.sin(TAU * np.cumsum(f * (1 + .02 * np.sin(TAU * 3.3 * q + f))) / SR) for f in (110, 116.5, 164.8, 233)) * env(q, d, .25, .4)
def far(x): return filt(x, None, 900)
def birds(d): d += .2; q = tt(d); x = .3 * filt(N(d), 200, 1500) * env(q, d); c = tt(.15); [mix(x, np.sin(TAU * np.cumsum(3000 + 800 * np.sin(TAU * 14 * c)) / SR) * np.sin(np.pi * c / .15), K.rng.uniform(0, max(.01, d - .2)), .35) for _ in range(int(d * 2) + 1)]; return x
def tuba(): x = np.zeros(int(.9 * SR)); [mix(x, bassp(mid(m)) * 1.2, i * .22) for i, m in enumerate((38, 32))]; return x
def slide(): q = tt(.5); return filt(N(.5), 400, 3000) * np.sin(np.pi * q / .5)
def clunk(): q = tt(.3); return np.sin(TAU * 180 * q) * np.exp(-q / .03) + .5 * np.sin(TAU * 1450 * q) * np.exp(-q / .02) + .5 * filt(N(.3), 800, 5000) * (np.exp(-q / .006) + .7 * np.exp(-np.abs(q - .07) / .006))
def creak(): q = tt(.9); return filt(np.sign(np.sin(TAU * np.cumsum(120 + 110 * np.sin(TAU * .6 * q)) / SR)) * (np.sin(TAU * 29 * q) > -.1), 250, 2000) * np.sin(np.pi * q / .9)
def wind(d): d += .3; q = tt(d); return filt(N(d), 200, 1100) * (.6 + .4 * np.sin(TAU * .8 * q)) * env(q, d, .2, .3)
def callers(d): d = min(d + .3, 3); q = tt(d); x = np.zeros(len(q)); [x.__iadd__(filt(np.sign(np.sin(TAU * np.cumsum(f * (1 + .12 * np.sin(TAU * r * q))) / SR)), F * .85, F * 1.15) * (.5 + .5 * np.sin(TAU * r * 1.7 * q + f))) for f, r, F in ((180, .9, 700), (240, 1.3, 1100), (310, .7, 850), (150, 1.6, 500))]; return x * env(q, d, .2, .3)
def shout(): x = K.crowd(.9).copy(); mix(x, callers(.5), 0, .5); return x
def laugh(d): d = min(d, 1.4); return K.crowd(d) * (.35 + .65 * (np.sin(TAU * 6.5 * tt(d)) > 0))
def heart(d): x = np.zeros(int((d + .3) * SR)); [mix(x, np.sin(TAU * 50 * tt(.17)) * np.sin(np.pi * tt(.17) / .17), a + o, v) for a in np.arange(0, d, .7) for o, v in ((0, 1), (.2, .7))]; return x
def drum(d): x = np.zeros(int((d + .4) * SR)); [mix(x, K.thud()[:int(.3 * SR)], a) for a in np.arange(0, d, .156)]; return x
def pch(ms, d=1.6): return sum(felt(mid(m), d) for m in ms)
def none(): return np.zeros(8)
def kal(f, d=1.3): q = tt(d); return (np.sin(TAU * f * q) + .35 * np.sin(TAU * 2.02 * f * q) * np.exp(-q / .2) + .3 * np.sin(TAU * 5.4 * f * q) * np.exp(-q / .03) + .12 * np.sign(np.sin(TAU * 3 * f * q)) * np.exp(-q / .05)) * np.exp(-q / .38) * np.minimum(1, q / .002)
def glass(f, d): q = tt(d); return sum(np.sin(TAU * f * r * q + .6 * np.sin(TAU * 4.6 * q)) * a for r, a in ((1, 1), (2.003, .25), (3.01, .08))) * np.minimum(1, q / .5) * np.clip((d - q) / .6, 0, 1)
def reed(f, d): q = tt(d); return filt(sum(np.sign(np.sin(TAU * f * r * q)) for r in (.997, 1.004)), 150, 2200) * np.minimum(1, q / .06) * np.clip((d - q) / .1, 0, 1)
def brush(): return filt(N(.14), 2500, 9000) * np.exp(-tt(.14) / .04)
b = 60 / 104; bar = 3 * b; SEE = T(36)
fun, soft, eerie, run, home = (np.zeros(K.N) for _ in range(5))
MA, MI = [[50, 54, 57], [47, 50, 54], [43, 47, 50], [45, 49, 52]], [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]
TA, TI = [(66, 69, 74, 73), (66, 69, 71, 69), (67, 71, 74, 71), (64, 69, 73, 76)], [(65, 69, 74, 73), (65, 70, 74, 70), (67, 70, 74, 70), (64, 69, 73, 76)]
for k in range(int(K.dur / bar) + 1):
    a = k * bar; M, m, u, v = MA[k % 4], MI[k % 4], TA[k % 4], TI[k % 4]; last = a >= SEE
    K.put(fun, bassp(mid(M[0] - 12)), a, .42)
    for s in (1, 2): [K.put(fun, reed(mid(n + 12), .16), a + s * b, .022) for n in M]; K.put(fun, brush(), a + s * b, .09)
    for B, q, tn in ((fun, .17, u), (soft, .15, v if not last else u), (home, .2, u), (eerie, .07, v)):
        for s, n in zip((0, .5, 1, 2), tn):
            if s < 2 or (last and B is not eerie): K.put(B, kal(mid(n + (12 if B is fun else 0))), a + s * b, q)
    for n in m: K.put(soft, felt(mid(n)), a, .1)
    K.put(soft, glass(mid(v[0] + 12), bar), a, .018)
    for n in M: K.put(home, felt(mid(n)), a, .13); K.put(home, cello(mid(n), bar + .2), a, .035); K.put(home, kal(mid(n + 12)), a + b * (1 + .5 * (n % 3)), .06)
    K.put(home, cello(mid(M[0] - 12), bar + .2), a, .08); K.put(home, glass(mid(u[2] + 12), bar), a, .02)
    for n in (38, 39 if k % 2 else 44): K.put(eerie, low(mid(n), bar + .6), a, .09)
    K.put(eerie, glass(mid((74, 75, 73, 74)[k % 4]), bar + .3), a, .05); K.put(eerie, glass(mid((69, 68, 69, 66)[k % 4]), bar + .3), a, .035)
    for s in range(6): K.put(run, bassp(mid(m[0] - 12 + (0, 0, 7, 0, 12, 7)[s])), a + s * b / 2, .26); K.put(run, kal(mid(m[(0, 1, 2, 1, 2, 0)[s]] + 24), .5), a + s * b / 2, .07)
    for s in (0, 1, 2): K.put(run, K.thud()[:int(.3 * SR)], a + s * b, .24)
def span(*L, f=.3): return np.maximum.reduce([gate(t, a, z, f) for a, z in L])
gF = span((T(1), T(2)), (T(5, 5), T(8, 15)), (T(12), T(13)), (T(38), K.dur + 9)); gS = span((T(2), T(3)), (T(8, 15), T(12)), (T(18), T(19)), (T(31), T(35)))
gE = span((-9, T(1)), (T(3), T(5, 5)), (T(19), T(22)), (T(24), T(26))); gR = span((T(13), T(18)), (T(26), T(30, 8))); gH = span((T(23), T(24)), (T(30, 8), T(31)), (SEE, T(38)))
hush = np.ones(K.N)
for a, z, v in ((T(9, 3), T(10), .6), (T(20), T(21), .9), (T(22), T(23), .95), (T(25, 7), T(26), .8), (T(26, 12), T(27), .95), (T(28), T(29), .9), (T(33), T(34), .5), (T(34, 6), SEE - .02, .97), (T(39, 9), T(40), .3), (T(41, 2), K.dur + 9, .25)): hush *= 1 - v * gate(t, a, z, .1)
music = (gF * fun + gS * soft * 1.15 + gE * eerie * 1.1 + gR * run + gH * home * 1.15) * hush * np.clip((t + .05) / .05, 0, 1) * np.clip((K.dur - t) / .9, 0, 1)
# --- effects
def scrape(): q = tt(.42); return filt(np.sign(np.sin(TAU * np.cumsum(95 + 30 * np.sin(TAU * 13 * q)) / SR)) * .6 + N(.42), 180, 2600) * np.sin(np.pi * q / .42) ** .6
def clock(d): x = np.zeros(int((d + .2) * SR)); [mix(x, filt(N(.05), 1500, 7000) * np.exp(-tt(.05) / .006), a, 1 if i % 2 else .7) for i, a in enumerate(np.arange(.05, d, .5))]; return x
def wash(d): d = min(d + .1, 3.2); q = tt(d); x = .6 * filt(N(d), 900, 5000) * (.4 + .6 * np.sin(TAU * 2.3 * q) ** 2) * env(q, d); [mix(x, bub(K.rng.uniform(600, 1900)), K.rng.uniform(0, max(.02, d - .1)), .5) for _ in range(int(9 * d))]; return x
def shh(): q = tt(.5); return filt(N(.5), 2500, 8000) * np.sin(np.pi * q / .5)
def fog(d): d = min(d + .4, 3.4); q = tt(d); return (filt(N(d), 60, 420) * 1.5 + .25 * filt(N(d), 900, 3000) * (.5 + .5 * np.sin(TAU * .7 * q))) * env(q, d, .4, .5)
def vanish(): q = tt(1.1); return np.sin(TAU * np.cumsum(1500 * 2 ** (-q * 1.8)) / SR) * np.exp(-q / .4) * .5 + filt(N(1.1), 1500, 9000) * np.exp(-q / .25) * np.minimum(1, q / .05)
def reveal(): x = vanish()[::-1][int(.5 * SR):].copy(); y = np.zeros(int(1.9 * SR)); y[:len(x)] = x * .7; [mix(y, kal(mid(n)), .5 + i * .07) for i, n in enumerate((69, 74, 78, 81, 86))]; return y
def squish(): q = tt(.3); return (np.sin(TAU * np.cumsum(300 - 500 * q) / SR) + .6 * filt(N(.3), 300, 1500)) * np.sin(np.pi * q / .3)
def party(): x = K.crowd(1.3).copy(); q = tt(.4); mix(x, filt(np.sign(np.sin(TAU * np.cumsum(520 + 380 * q) / SR)), 400, 3500) * np.sin(np.pi * q / .4), .05, .4); return x
def blub(): x = np.zeros(int(.7 * SR)); [mix(x, bub(f), a) for f, a in ((420, 0), (560, .13), (760, .25), (980, .36))]; return x
def scribble(d): d = min(d, 1.6); q = tt(d); return filt(N(d), 1800, 7000) * np.abs(np.sin(TAU * 4.4 * q)) ** .6 * (.6 + .4 * np.sin(TAU * 1.3 * q)) * env(q, d, .02, .05)
def rooster(): x = np.zeros(int(1.2 * SR)); [mix(x, filt(np.sign(np.sin(TAU * np.cumsum(np.linspace(f0, f1, int(d * SR))) / SR)), 600, 3500) * env(tt(d), d, .02, .05), a) for f0, f1, d, a in ((620, 780, .12, 0), (700, 860, .12, .15), (760, 1080, .2, .3), (1080, 640, .5, .52))]; return x
def crunch(): x = np.zeros(int(.3 * SR)); [mix(x, filt(N(.05), 900, 6000) * np.exp(-tt(.05) / .01), a) for a in (0, .05, .11)]; return x
def motor(d): d = min(d + .3, 3); q = tt(d); f = 30 + 60 * np.minimum(1, q / .8); return filt(np.sign(np.sin(TAU * np.cumsum(f) / SR)) * .5 + N(d) * (.5 + .5 * np.sin(TAU * np.cumsum(f / 5) / SR)), 50, 1400) * env(q, d)
def boing(): q = tt(.7); return np.sin(TAU * np.cumsum(190 + 120 * np.sin(TAU * 9 * q) * np.exp(-q / .25)) / SR) * np.exp(-q / .25)
def siren(d): d = min(d + .2, 2.4); q = tt(d); return filt(np.sign(np.sin(TAU * np.cumsum(np.where((q * 2.6) % 1 < .5, 620, 830)) / SR)), 300, 2200) * env(q, d)
def cloth(): q = tt(.45); return filt(N(.45), 400, 3200) * np.sin(np.pi * q / .45) * (.6 + .4 * np.sin(TAU * 11 * q))
def muffled(): return filt(shout()[:int(.8 * SR)], 120, 480) * 2
def sizzle(d): d = min(d + .2, 1.5); return filt(N(d), 3000, 11000) * (K.rng.random(int(d * SR)) > .6) * env(tt(d), d)
def rise(d): d = max(.6, min(d, 1.4)); q = tt(d); return (np.sin(TAU * np.cumsum(180 * 4 ** (q / d)) / SR) + .5 * filt(N(d), 600, 5000)) * (q / d) ** 1.5
def feedback(): q = tt(.7); return np.sin(TAU * (1900 * q + 40 * q * q)) * np.sin(np.pi * q / .7) ** 2
def horn(): x = shout(); y = np.zeros(int(2.2 * SR)); [mix(y, filt(x, 450, 2600), a, g) for a, g in ((0, 1), (.28, .45), (.58, .22), (.9, .1))]; return y
def names(d): d = min(d, 2.2); x = np.zeros(int((d + .4) * SR)); [mix(x, filt(shout()[:int(.3 * SR)] * env(tt(.3), .3, .02, .1), 450, 2400), a) for a in np.arange(0, d - .2, .36)]; return x
def cricket(): x = np.zeros(int(.8 * SR)); [mix(x, np.sin(TAU * 4200 * tt(.03)) * np.hanning(int(.03 * SR)), a + o) for a in (0, .4) for o in (0, .05, .1)]; return x
def drip(): return bub(1200) * 1.0
P = {"scrape": (scrape, .30), "night": (night, .13), "clock": (clock, .16), "hum": (hum, .09), "thud": (K.thud, .5), "whoosh": (K.whoosh, .28), "day": (birds, .07), "slurp": (K.slurp, .22), "wash": (wash, .2), "clink": (lambda: ding(2300, .5), .18), "hit": (K.thud, .7), "pop_a": (pop, .28), "pop_b": (lambda: bub(700), .35), "shh": (shh, .16), "fog": (fog, .32), "bellfar": (lambda: far(bell(262, 2.6)), .2), "vanish": (vanish, .2), "reveal": (reveal, .26), "tuba": (tuba, .45), "squish": (squish, .3), "party": (party, .24), "laugh": (laugh, .3), "blub": (blub, .4), "scribble": (scribble, .13), "rooster": (rooster, .12), "sparkle": (lambda: shimmer(.8), .15), "crunch": (crunch, .22), "memory": (lambda: shimmer(1.2), .07), "chord": (lambda: pch((62, 66, 69, 74), 2.2), .2), "chordlow": (lambda: pch((38, 45, 50, 53), 2), .3), "boom": (lambda: np.tanh(2 * far(bell(88, 2))), .45), "panic": (lambda d: K.crowd(min(d + .3, 2), "gasp"), .28), "run": (lambda d: K.steps(d, 5), .4), "steps": (lambda d: K.steps(d, 3), .3), "clunk": (clunk, .32), "motor": (motor, .2), "cheer": (lambda d: K.crowd(min(d + .4, 2.6)), .2), "wind": (wind, .18), "boing": (boing, .25), "siren": (siren, .07), "cloth": (cloth, .2), "heart": (heart, .6), "sting": (K.sting, .3), "muffled": (muffled, .22), "sizzle": (sizzle, .12), "shout": (shout, .25), "rise": (rise, .13), "drum": (drum, .28), "feedback": (feedback, .05), "cricket": (cricket, .12), "horn": (horn, .34), "names": (names, .16), "quiet": (none, 0), "drip": (drip, .3)}
for n, a, d in SN:
    f, v = P[n]
    try: x = f(max(.25, d))
    except TypeError: x = f()
    assert np.isfinite(x).all(), n
    at(x, a, v)
K.fx *= np.clip((K.dur - .5 - t) / .5, 0, 1); K.save(sys.argv[2], music, K.fx)
