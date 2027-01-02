#!/usr/bin/env python3
"""Music + effects for the hill that moves, all synthesised. usage: audio.py timing.json out_dir (reads sounds.json from make_story.py)
A slow waltz for Button: a music box plays it when he is small, a low clarinet when he is a hill. His heart beats in three."""
import sys, os, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../blocky-stories")
from sfx import *
K = Kit(sys.argv[1], seed=919); SN = json.load(open(H + "/sounds.json")); WD = K.tm["words"]; t, at, TAU = K.t, K.at, 2 * np.pi; N = K.noise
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
def clunk(): q = tt(.3); return np.sin(TAU * 180 * q) * np.exp(-q / .03) + .5 * np.sin(TAU * 1450 * q) * np.exp(-q / .02) + .5 * filt(N(.3), 800, 5000) * (np.exp(-q / .006) + .7 * np.exp(-np.abs(q - .07) / .006))
def creak(): q = tt(.9); return filt(np.sign(np.sin(TAU * np.cumsum(120 + 110 * np.sin(TAU * .6 * q)) / SR)) * (np.sin(TAU * 29 * q) > -.1), 250, 2000) * np.sin(np.pi * q / .9)
def laugh(d): d = min(d, 1.4); return K.crowd(d) * (.35 + .65 * (np.sin(TAU * 6.5 * tt(d)) > 0))
def heart(d): x = np.zeros(int((d + .3) * SR)); [mix(x, np.sin(TAU * 50 * tt(.17)) * np.sin(np.pi * tt(.17) / .17), a + o, v) for a in np.arange(0, d, .7) for o, v in ((0, 1), (.2, .7))]; return x
def pch(ms, d=1.6): return sum(felt(mid(m), d) for m in ms)
def glass(f, d): q = tt(d); return sum(np.sin(TAU * f * r * q + .6 * np.sin(TAU * 4.6 * q)) * a for r, a in ((1, 1), (2.003, .25), (3.01, .08))) * np.minimum(1, q / .5) * np.clip((d - q) / .6, 0, 1)
def rooster(): x = np.zeros(int(1.2 * SR)); [mix(x, filt(np.sign(np.sin(TAU * np.cumsum(np.linspace(f0, f1, int(d * SR))) / SR)), 600, 3500) * env(tt(d), d, .02, .05), a) for f0, f1, d, a in ((620, 780, .12, 0), (700, 860, .12, .15), (760, 1080, .2, .3), (1080, 640, .5, .52))]; return x
def crunch(): x = np.zeros(int(.3 * SR)); [mix(x, filt(N(.05), 900, 6000) * np.exp(-tt(.05) / .01), a) for a in (0, .05, .11)]; return x
def motor(d): d = min(d + .3, 3); q = tt(d); f = 30 + 60 * np.minimum(1, q / .8); return filt(np.sign(np.sin(TAU * np.cumsum(f) / SR)) * .5 + N(d) * (.5 + .5 * np.sin(TAU * np.cumsum(f / 5) / SR)), 50, 1400) * env(q, d)
def rise(d): d = max(.6, min(d, 1.4)); q = tt(d); return (np.sin(TAU * np.cumsum(180 * 4 ** (q / d)) / SR) + .5 * filt(N(d), 600, 5000)) * (q / d) ** 1.5
def callers(d): d = min(d + .3, 3); q = tt(d); x = np.zeros(len(q)); [x.__iadd__(filt(np.sign(np.sin(TAU * np.cumsum(f * (1 + .12 * np.sin(TAU * r * q))) / SR)), F * .85, F * 1.15) * (.5 + .5 * np.sin(TAU * r * 1.7 * q + f))) for f, r, F in ((180, .9, 700), (240, 1.3, 1100), (310, .7, 850), (150, 1.6, 500))]; return x * env(q, d, .2, .3)
def hum(d): d = min(d + .3, 3); q = tt(d); return sum(np.sin(TAU * np.cumsum(f * (1 + .02 * np.sin(TAU * 3.3 * q + f))) / SR) for f in (110, 116.5, 164.8, 233)) * env(q, d, .25, .4)
# --- Button's waltz, in D
b = 60 / 104; bar = 3 * b
fun, soft, eerie, run, home = (np.zeros(K.N) for _ in range(5))
CH = [[50, 54, 57, 62], [47, 54, 59, 62], [43, 55, 59, 62], [45, 55, 57, 61]]; MIN = [[38, 50, 53, 57], [34, 50, 53, 58], [43, 50, 55, 58], [45, 49, 52, 57]]
MEL = [[(74, 0, 2), (78, 2, 1)], [(76, 0, 1), (74, 1, 1), (71, 2, 1)], [(74, 0, 2), (71, 2, 1)], [(69, 0, 1), (73, 1, 1), (76, 2, 1)], [(78, 0, 2), (81, 2, 1)], [(79, 0, 1), (78, 1, 1), (74, 2, 1)], [(71, 0, 1), (74, 1, 1), (76, 2, 1)], [(74, 0, 3)]]
def box(f, d=1.4): q = tt(d); return (np.sin(TAU * f * q) + .4 * np.sin(TAU * 4.01 * f * q) * np.exp(-q / .09) + .2 * np.sin(TAU * 9.2 * f * q) * np.exp(-q / .02)) * np.exp(-q / .45) * np.minimum(1, q / .002)
def clar(f, d): q = tt(d); v = TAU * np.cumsum(f * (1 + .005 * np.sin(TAU * 4.8 * q) * np.minimum(1, q / .3))) / SR; return filt(sum(np.sin(h * v) / h ** 1.1 for h in (1, 3, 5, 7, 9)), 80, 2200) * np.minimum(1, q / .05) * np.clip((d - q) / .08, 0, 1)
def mar(f, d=.6): q = tt(d); return (np.sin(TAU * f * q) + .3 * np.sin(TAU * 3.93 * f * q) * np.exp(-q / .03)) * np.exp(-q / .16) * np.minimum(1, q / .002)
def horn(f, d): q = tt(d); return filt(sum(np.sin(TAU * f * h * q) / h ** 1.3 for h in range(1, 8)), 60, 900) * np.minimum(1, q / .09) * np.clip((d - q) / .15, 0, 1)
for k in range(int(K.dur / bar) + 1):
    a = k * bar; M, m = CH[k % 4], MIN[k % 4]
    K.put(fun, bassp(mid(M[0] - 12 if M[0] > 46 else M[0])), a, .42)
    for s in (1, 2): [K.put(fun, mar(mid(n + 12)), a + s * b, .09) for n in M[1:]]
    for n, s, d in MEL[k % 8]: K.put(fun, clar(mid(n - 12), d * b * .92), a + s * b, .1); K.put(soft, box(mid(n + 12)), a + s * b, .11); K.put(home, clar(mid(n - 12), d * b * .95), a + s * b, .1); K.put(home, box(mid(n + 12)), a + s * b, .08); K.put(home, horn(mid(n - 24), d * b), a + s * b, .06)
    for n in M: K.put(soft, felt(mid(n)), a, .09); K.put(home, felt(mid(n)), a, .1); K.put(home, cello(mid(n), bar + .2), a, .035)
    K.put(soft, glass(mid(M[2] + 12), bar), a, .014); K.put(home, bassp(mid(M[0] - 12 if M[0] > 46 else M[0])), a, .36)
    for s in (1, 2): [K.put(home, mar(mid(n + 12)), a + s * b, .06) for n in M[1:]]
    for n in (m[0], m[0] + 7): K.put(eerie, low(mid(n), bar + .6), a, .08)
    K.put(eerie, box(mid(m[2] + 24), 1.6), a + 2 * b, .06); K.put(eerie, glass(mid(m[1] + 12), 1.6), a, .045)
    for s in range(6): K.put(run, bassp(mid(m[0] + (0, 12, 7, 0, 12, 3)[s] + (12 if m[0] < 40 else 0))), a + s * b / 2, .27); K.put(run, mar(mid(m[1 + s % 3] + 24), .3), a + s * b / 2 + b / 4, .07)
    for s in (0, 2): K.put(run, horn(mid(m[0]), b * .9), a + s * b, .1); K.put(run, K.thud()[:int(.3 * SR)], a + s * b, .22)
def span(*L, f=.3): return np.maximum.reduce([gate(t, a, z, f) for a, z in L])
E_ = K.dur + 9; gF = span((T(0), T(1)), (T(2), T(4)), (T(10), T(11)), (T(12), T(13))); gS = span((T(6), T(7)), (T(8), T(10)), (T(22), T(23)), (T(30), T(31) + .1))
gE = span((T(1), T(2)), (T(4), T(6)), (T(7), T(8)), (T(11), T(12)), (T(18), T(22)), (T(23), T(24))); gR = span((T(14), T(18)), (T(25), T(28))); gH = span((T(24), T(25)), (T(29), T(30)), (T(31), E_)); gE = np.maximum(gE, span((T(28), T(29))))
hush = np.ones(K.N)
for a, z, v in ((T(13), T(14), .9), (T(20), T(21), .97), (T(28, 8), T(29), .8), (T(33, 9), E_, .3)): hush = np.minimum(hush, 1 - v * gate(t, a, z, .12))
music = (gF * fun + gS * soft * 1.2 + gE * eerie * 1.1 + gR * run + gH * home * 1.1) * hush * np.clip((t + .05) / .05, 0, 1) * np.clip((K.dur - t) / .9, 0, 1)
def voice(f, d, form=(480, 950)): q = tt(d); x = filt(np.sign(np.sin(TAU * np.cumsum(f * (1 + .009 * np.sin(TAU * 5.3 * q) * np.minimum(1, q / .2))) / SR)), None, 1500); return sum(filt(x, F * .8, F * 1.25) for F in form) * np.minimum(1, q / .05) * np.clip((d - q) / .09, 0, 1)
# --- effects
def snore(d): d = max(1., min(d, 1.3)); q = tt(d); h = d * .55; i = np.sin(np.pi * np.clip(q / h, 0, 1)); o = np.sin(np.pi * np.clip((q - h) / (d - h), 0, 1)); return filt(np.sign(np.sin(TAU * np.cumsum(46 + 10 * q) / SR)) * .8 + N(d), 120, 900) * i + .35 * filt(N(d), 900, 3200) * o
def rope(): q = tt(.55); return filt(N(.55), 250, 2400) * (np.sin(TAU * np.cumsum(26 + 22 * q) / SR) > .3) * np.sin(np.pi * q / .55)
def snapr(): q = tt(.5); return filt(N(.5), 700, 9000) * np.exp(-q / .012) * 2 + np.sin(TAU * np.cumsum(300 * np.exp(-q / .08) + 70) / SR) * np.exp(-q / .1) + .4 * filt(N(.5), 400, 2500) * np.exp(-q / .14)
def crackbig(): q = tt(1.3); x = 1.4 * filt(N(1.3), 60, 700) * np.exp(-q / .3) + np.sin(TAU * (38 + 50 * np.exp(-q / .07)) * q) * np.exp(-q / .35); [mix(x, filt(N(.09), 500, 7000) * np.exp(-tt(.09) / .012), a, g) for a, g in ((0, 1.6), (.06, 1), (.17, 1.2), (.3, .8), (.46, .7), (.7, .4))]; return x
def rain(d): d += .25; return (filt(N(d), 1200, 9000) * (.8 + .2 * K.rng.random(int(d * SR))) + .6 * filt(N(d), 150, 700)) * env(tt(d), d, .12, .2)
def river(d): d += .3; q = tt(d); return filt(N(d), 250, 2200) * (.7 + .3 * np.sin(TAU * 1.7 * q)) * env(q, d, .2, .3)
def strain(d): d = min(d, 1.6); q = tt(d); return voice(115 + 0 * d, d, (420, 800))[:len(q)] * (.5 + .5 * np.sin(TAU * 17 * q)) + .25 * filt(N(d), 300, 1500) * env(q, d)
def honk(): q = tt(.4); return filt(sum(np.sign(np.sin(TAU * f * q)) for f in (311, 392)), 200, 2200) * env(q, .4, .01, .05)
def slap(): q = tt(.18); return filt(N(.18), 400, 3800) * np.exp(-q / .02) + np.sin(TAU * 150 * q) * np.exp(-q / .03)
def yawn(): q = tt(1.3); return filt(np.sign(np.sin(TAU * np.cumsum(170 + 90 * np.sin(np.pi * q / 1.3) - 40 * q) / SR)), 300, 1100) * np.sin(np.pi * q / 1.3) + .2 * filt(N(1.3), 800, 3000) * np.sin(np.pi * q / 1.3)
def creakbig(): x = np.zeros(int(1.4 * SR)); mix(x, np.interp(np.arange(int(1.35 * SR)) / 1.5, np.arange(int(.9 * SR)), creak()), 0); return x
def reveal_(): x = shimmer(1.3).copy(); [mix(x, box(mid(n), .9), i * .07, .6) for i, n in enumerate((67, 71, 74, 79))]; return x
# --- this story's own sounds
def dig_(): x = np.zeros(int(.5 * SR)); mix(x, filt(N(.16), 700, 6000) * np.exp(-tt(.16) / .04), 0); mix(x, filt(N(.3), 120, 1200) * np.sin(np.pi * tt(.3) / .3), .14, 1.2); return x
def grow(): q = tt(.8); return filt(N(.8), 150, 1600) * np.sin(np.pi * q / .8) * (.5 + .5 * np.sin(TAU * 31 * q)) + .6 * np.sin(TAU * np.cumsum(70 * 5 ** (q / .8)) / SR) * np.sin(np.pi * q / .8)
def boom(): q = tt(1.3); return 1.5 * np.sin(TAU * np.cumsum(34 + 60 * np.exp(-q / .05)) / SR) * np.exp(-q / .32) + .7 * filt(N(1.3), 50, 900) * np.exp(-q / .16)
def boing(): q = tt(.5); return np.sin(TAU * np.cumsum(260 + 160 * np.sin(TAU * 13 * q) * np.exp(-q / .15)) / SR) * np.exp(-q / .16)
def slideup(): q = tt(.35); return np.sin(TAU * np.cumsum(1300 - 2200 * q) / SR) * np.sin(np.pi * q / .35)
def heartstop(): x = np.zeros(int(1.1 * SR)); [mix(x, np.sin(TAU * 55 * tt(.16)) * np.sin(np.pi * tt(.16) / .16), a, v) for a, v in ((0, 1), (.18, .7), (.72, .45))]; return x
def sadv(): return sum(np.pad(cello(mid(m), 1.2), (int(i * .25 * SR), int((.5 - i * .25) * SR))) for i, m in enumerate((62, 60, 57)))
def breath(): q = tt(1.5); return filt(N(1.5), 90, 900) * np.sin(np.pi * q / 1.5) ** 2 + .3 * np.sin(TAU * 62 * q) * np.sin(np.pi * q / 1.5)
def ringer(f, d, r=15): d = min(d + .1, 1.6); q = tt(d); return sum(np.sin(TAU * f * k * q) * a for k, a in ((1, 1), (2.41, .6), (3.9, .4), (5.3, .2))) * (.35 + .65 * (np.sin(TAU * r * q) > 0)) * env(q, d, .01, .1)
def ringbig(d): x = ringer(310, d, 9) + .7 * ringer(236, d, 9); x = np.tanh(x * 1.4); mix(x, boom(), 0, .5); return x
def rumble(d): d = min(d + .4, 3); q = tt(d); return filt(N(d), 25, 190) * (.7 + .3 * np.sin(TAU * 6.3 * q)) * env(q, d, .1, .35)
def glassbreak(): x = np.zeros(int(1.4 * SR)); mix(x, filt(N(.3), 2000, 11000) * np.exp(-tt(.3) / .05), 0, 1.4); [mix(x, ding(K.rng.uniform(2200, 5200), .3), K.rng.uniform(0, .9), K.rng.uniform(.1, .4)) for _ in range(34)]; return x
def step(): x = boom().copy(); mix(x, filt(N(.5), 200, 2500) * np.exp(-tt(.5) / .09), .02, .5); return x
def crash(): x = np.zeros(int(1.2 * SR)); [mix(x, clunk(), a, g) for a, g in ((0, 1.2), (.09, .9), (.2, .8), (.42, .6), (.6, .4))]; mix(x, filt(N(.7), 200, 5000) * np.exp(-tt(.7) / .15), 0); return x
def heartbig(): x = np.zeros(int(1.1 * SR)); mix(x, boom(), 0, 1.1); return x
def roarlow(): q = tt(1.8); f = 52 + 22 * np.sin(np.pi * q / 1.8); return filt(np.sign(np.sin(TAU * np.cumsum(f) / SR)), 60, 700) * np.sin(np.pi * q / 1.8) * (.8 + .2 * np.sin(TAU * 9 * q)) + .3 * filt(N(1.8), 80, 600) * np.sin(np.pi * q / 1.8)
def stomach(): q = tt(1.2); return filt(np.sign(np.sin(TAU * np.cumsum(60 + 35 * np.sin(TAU * 1.9 * q) + 22 * np.sin(TAU * 7 * q)) / SR)), 70, 600) * np.sin(np.pi * q / 1.2) * (.6 + .4 * np.sin(TAU * 13 * q))
def rocks(): x = np.zeros(int(1 * SR)); [mix(x, filt(N(.06), 400, 4000) * np.exp(-tt(.06) / .012), K.rng.uniform(0, .8), K.rng.uniform(.3, 1)) for _ in range(16)]; return x
def crunchbig(): x = np.zeros(int(.9 * SR)); [mix(x, filt(N(.16), 250, 5500) * np.exp(-tt(.16) / .035), a, g) for a, g in ((0, 1.5), (.05, 1), (.12, 1.1), (.2, .7), (.31, .5))]; mix(x, boom(), 0, .3); return x
def sea(d): d += .4; q = tt(d); return filt(N(d), 200, 3500) * (.35 + .65 * np.sin(np.pi * (q * .45 % 1)) ** 2) * env(q, d, .2, .3)
def yawnbig(): y = yawn(); return np.interp(np.arange(int(1.9 * SR)) / (1.9 / 1.3), np.arange(len(y)), y)
P = {"snore": (snore, .3), "rope": (rope, .22), "snapr": (snapr, .5), "riser": (rise, .13), "night": (night, .13), "hitlow": (lambda: filt(K.thud(), None, 200) * 1.3, .5), "memory": (lambda: shimmer(1.2), .06), "chordlow": (lambda: pch((40, 47, 52, 55), 2), .28), "wind": (wind, .18), "whoosh": (K.whoosh, .25), "day": (birds, .07), "pop_a": (pop, .26), "pop_b": (lambda: bub(700), .33), "rooster": (rooster, .12), "tuba": (tuba, .42), "crunch": (crunch, .24), "sparkle": (lambda: shimmer(.8), .13), "hit": (K.thud, .6), "crowdlow": (callers, .07), "laugh": (laugh, .26), "river": (river, .12), "thunder": (K.thunder, .42), "rain": (rain, .1), "hum": (hum, .07), "belltoll": (lambda: far(bell(196, 2.6)), .32), "crackbig": (crackbig, .5), "motor": (motor, .2), "honk": (honk, .14), "strain": (strain, .25), "panic": (lambda d: K.crowd(min(d + .3, 2), "gasp"), .26), "run": (lambda d: K.steps(d, 5), .4), "gasp": (lambda: K.crowd(.9, "gasp"), .22), "reveal": (reveal_, .2), "ding": (ding, .2), "slap": (slap, .3), "heart": (heart, .6), "yawn": (yawn, .22), "thud": (K.thud, .5), "chord": (lambda: pch((55, 59, 62, 67, 71), 2.2), .2), "creakbig": (creakbig, .2), "dig": (dig_, .26), "grow": (grow, .32), "boom": (boom, .5), "boing": (boing, .2), "slideup": (slideup, .14), "heartstop": (heartstop, .6), "sadv": (sadv, .1), "steps": (lambda d: K.steps(min(d, 2), 2.2), .22), "breath": (breath, .32), "ringsmall": (lambda d: ringer(1250, d, 19), .1), "ringbig": (ringbig, .26), "rumble": (rumble, .42), "silence": (lambda: np.zeros(SR // 4), .1), "glassbreak": (glassbreak, .34), "step": (step, .5), "crash": (crash, .36), "heartbig": (heartbig, .85), "roarlow": (roarlow, .24), "stomach": (stomach, .3), "rocks": (rocks, .24), "crunchbig": (crunchbig, .42), "sea": (sea, .16), "home": (lambda: pch((50, 57, 62, 66, 69), 2.2), .18), "cheer": (lambda d: K.crowd(min(d + .3, 2.4)), .16), "yawnbig": (yawnbig, .3)}
for n, a, d in SN:
    f, v = P[n]
    try: x = f(max(.25, d))
    except TypeError: x = f()
    assert np.isfinite(x).all(), n
    at(x / (np.abs(x).max() + 1e-9) ** .5, a, v)
K.fx *= np.clip((K.dur - .5 - t) / .5, 0, 1); K.save(sys.argv[2], music, K.fx)
