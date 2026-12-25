#!/usr/bin/env python3
"""Music + effects for the trial film: a sly courtroom theme (walking bass, brushes, vibraphone, muted brass), darker for the money case, bright for the evidence.
usage: audio.py timing.json cues.json out_dir"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1], tail=1.8, seed=115); C = json.load(open(sys.argv[2])); L, W, t = K.L, K.W, K.t; TAU = 2 * np.pi
def upright(m, d=.55): q = tt(d); f = mid(m); return (np.sin(TAU * f * q) + .45 * np.sin(TAU * 2 * f * q) * np.exp(-q / .12) + .15 * np.sin(TAU * 3 * f * q) * np.exp(-q / .06)) * np.exp(-q / .28) * np.minimum(1, q / .006)
def vibes(m, d=1.8): q = tt(d); f = mid(m); return (np.sin(TAU * f * q) + .25 * np.sin(TAU * 4 * f * q) * np.exp(-q / .08)) * np.exp(-q / .7) * (1 + .25 * np.sin(TAU * 5.2 * q)) * np.minimum(1, q / .003)
def mute(m, d=.3): q = tt(d); f = mid(m); return filt(np.sign(np.sin(TAU * f * q)) + .5 * np.sign(np.sin(TAU * 1.004 * f * q)), 350, 2600) * np.minimum(1, q / .02) * np.clip((d - q) / .06, 0, 1) * .5
def cello(m, d): q = tt(d); f = mid(m); return filt(sum(np.sign(np.sin(TAU * f * r * q)) for r in (.997, 1.003)), 60, 1100) * np.minimum(1, q / .25) * np.clip((d - q) / .3, 0, 1) * .4
def organ(m, d): q = tt(d); f = mid(m); return sum(np.sin(TAU * f * h * q) * a for h, a in ((1, 1), (2, .5), (3, .25), (4, .12))) * np.minimum(1, q / .05) * np.clip((d - q) / .1, 0, 1) * .4
brush = filt(K.noise(.22), 2500, 9000) * np.sin(np.pi * tt(.22) / .22) ** 1.5; ride = (sum(np.sin(TAU * f * tt(.35)) for f in (3140, 4270, 5630)) * .3 + filt(K.noise(.35), 6000)) * np.exp(-tt(.35) / .07); snap = filt(K.noise(.12), 1200, 6000) * np.exp(-tt(.12) / .02); kick = np.sin(TAU * (50 * tt(.35) + 5 * (1 - np.exp(-tt(.35) / .03)))) * np.exp(-tt(.35) / .12)
def loop(bpm, chords, style):
    b = 60 / bpm; bar = 4 * b; n = int(8 * bar * SR); X = np.zeros(n + 3 * SR); 
    def put(x, a, g): i = int(a * SR); j = min(len(X), i + len(x)); X[i:j] += g * x[:j - i]
    for k in range(8):
        c = chords[k % 4]; a = k * bar; r, up = c[0], c[1:]; nx = chords[(k + 1) % 4][0]
        if style == "sly":
            for i, m in enumerate((r, r + 7, r + 10 if k % 2 else r + 3, nx - 1 if nx > r else nx + 1)): put(upright(m), a + i * b, .5)
            for i in range(4): put(ride, a + i * b, .10); put(brush, a + i * b, .06)
            for i in (1, 3): put(ride, a + (i + .64) * b, .07); put(snap, a + i * b, .14)
            for q, i in ((.0, 0), (1.64, 1), (2.5, 2)) if k % 2 == 0 else ((.64, 2), (2, 1), (3.3, 0)): put(vibes(up[i] + 12), a + q * b, .16)
            if k % 4 == 3: [put(mute(m + 12, .16), a + (2.64 + .36 * j) * b, .10) for j, m in enumerate(up)]
        if style == "chase":
            for i in range(8): put(upright(r + (0, 12, 7, 12, 0, 12, 10, 7)[i], .3), a + i * b / 2, .42); put(brush, a + i * b / 2, .07)
            for i in range(4): put(kick, a + i * b, .4); put(ride, a + (i + .5) * b, .09)
            for i in (1, 3): put(snap, a + i * b, .22)
            for i, q in enumerate((0, .75, 1.5, 2.5, 3.25)): put(vibes(up[i % 3] + 12, .8), a + q * b, .13)
        if style == "heavy":
            put(cello(r, bar + .2), a, .5); [put(cello(m, bar + .2), a, .16) for m in up]; put(kick, a, .5); put(kick, a + 2.5 * b, .3)
            for i in range(8): put(snap, a + i * b / 2, .05)
            put(vibes(up[2] + 12, 2.4), a + b, .12); put(vibes(up[1] + 12, 2.4), a + 3 * b, .10)
        if style == "bright":
            for i in range(4): put(kick, a + i * b, .4); put(upright(r + (0, 7, 12, 7)[i]), a + i * b, .4); [put(organ(m + 12, b * .3), a + (i + .5) * b, .08) for m in up]; put(brush, a + (i + .5) * b, .10)
            for i in (1, 3): put(snap, a + i * b, .24)
            for q, i in ((0, 0), (.75, 1), (1.5, 2), (2.5, 1), (3, 2), (3.5, 0)): put(vibes(up[i] + 24, .9), a + q * b, .10)
    X[:3 * SR] += X[n:]; return X[:n] / np.abs(X[:n]).max()
MIN = [[38, 53, 57, 60], [43, 53, 58, 62], [45, 52, 55, 61], [38, 53, 57, 62]]; MOOD = {"sly": (92, MIN), "chase": (112, [[40, 55, 59, 62], [45, 55, 60, 64], [47, 54, 57, 63], [40, 55, 59, 64]]), "heavy": (72, [[36, 51, 55, 60], [32, 51, 56, 60], [41, 53, 56, 60], [31, 50, 55, 59]]), "bright": (108, [[41, 57, 60, 65], [38, 57, 62, 65], [46, 58, 62, 65], [36, 55, 60, 64]])}
SEC = [("heavy", 0), ("sly", L(3)), ("sly", L(4)), ("chase", L(13)), ("sly", L(22)), ("chase", L(30)), ("heavy", L(35)), ("bright", L(43)), ("heavy", L(49)), ("bright", L(52))]
music = np.zeros(K.N); cache = {}
for i, (n, a) in enumerate(SEC):
    if n in cache: x0 = cache[n]
    else: x0 = cache[n] = loop(*MOOD[n], n)
    z = SEC[i + 1][1] if i + 1 < len(SEC) else K.dur + 1; s, e = int(max(0, a - .1) * SR), min(K.N, int((z - .1) * SR)); x = np.tile(x0, (e - s) // len(x0) + 1)[:e - s].copy(); f = int(.35 * SR); x[-f:] *= np.linspace(1, 0, f); x[:300] *= np.linspace(0, 1, 300); music[s:e] += x
duck = np.ones(K.N)
for a, d in ((W(0, "guilty") - .1, 1.1), (W(3, "trial") - .15, 1.0), (W(7, "still") - .1, 1.4), (W(8, "isn't") - .05, 1.8), (W(19, "gone") - .1, 1.2), (W(34, "out") - .1, 1.5), (W(37, "Guilty") - .3, 1.8), (L(42) + 4.4, 1.6), (W(49, "verdict") - .1, 1.6)): duck *= 1 - .9 * gate(t, a, a + d, .12)
music *= duck * np.clip(t / .05, 0, 1) * np.clip((K.dur - t) / 2, 0, 1)
def many(f, n, gap):
    x = np.zeros(int((n * gap + 1.2) * SR))
    for i in range(n): y = f(); k = int(i * gap * SR); x[k:k + len(y)] += y
    return x
def gavel(): q = tt(.9); k = (np.sin(TAU * 230 * q) + .7 * np.sin(TAU * 410 * q) + .4 * np.sin(TAU * 890 * q)) * np.exp(-q / .05) + .9 * filt(K.noise(.9), 300, 3500) * np.exp(-q / .012); return k + .35 * np.roll(k, int(.09 * SR)) * (q > .09) + .15 * filt(K.noise(.9), 200, 1500) * np.exp(-q / .3)
def paper(): q = tt(.35); return filt(K.noise(.35), 1500, 9000) * np.sin(np.pi * q / .35) * (1 + .7 * np.sign(np.sin(TAU * 31 * q)))
def stamp(): q = tt(.5); return np.sin(TAU * (75 * q + 6 * (1 - np.exp(-q / .02)))) * np.exp(-q / .1) + .6 * filt(K.noise(.5), 200, 2600) * np.exp(-q / .03)
def cash(): return np.concatenate([ding(2093, .09), ding(2637, .7)])
def printer(): return many(lambda: filt(K.noise(.07), 900, 5000) * np.sin(np.pi * tt(.07) / .07), 16, .12)
def tick(): q = tt(.1); return np.sin(TAU * 1700 * q) * np.exp(-q / .01) + .4 * filt(K.noise(.1), 3000) * np.exp(-q / .008)
def door(): q = tt(.8); return np.concatenate([.4 * filt(np.sign(np.sin(TAU * np.cumsum(170 + 90 * tt(.45)) / SR)), 300, 2200) * np.sin(np.pi * tt(.45) / .45), np.sin(TAU * 85 * q) * np.exp(-q / .09) + .7 * filt(K.noise(.8), 100, 1800) * np.exp(-q / .04)])
def static(): q = tt(1.1); return filt(K.noise(1.1), 800, 7000) * np.clip((1.1 - q) / .3, 0, 1)
def buzz(): q = tt(.45); return filt(np.sign(np.sin(TAU * 140 * q)), 90, 1200) * np.clip((.45 - q) / .05, 0, 1)
def whistle(): q = tt(.7); return np.sin(TAU * np.cumsum(2500 + 140 * np.sign(np.sin(TAU * 34 * q))) / SR) * np.minimum(1, q / .02) * np.clip((.7 - q) / .08, 0, 1)
def crash(): return many(K.thud, 7, .1)
def low(): q = tt(1.1); return np.sin(TAU * (120 * q - 32 * q ** 2)) * np.exp(-q / .4)
def boot(): q = tt(.25); return np.sin(TAU * (90 * q + 5 * (1 - np.exp(-q / .01)))) * np.exp(-q / .05) + .5 * filt(K.noise(.25), 800, 4000) * np.exp(-q / .012)
P = dict(gavel=(gavel, .62), paper=(paper, .2), stamp=(stamp, .5), cash=(cash, .16), print=(printer, .14), clock=(lambda: many(tick, 10, .32), .2), count=(lambda: many(tick, 22, .055), .12), door=(door, .3), static=(static, .16), buzz=(buzz, .16), whistle=(whistle, .13), crash=(crash, .45), low=(low, .4), boot=(boot, .5), net=(lambda: filt(K.noise(.4), 1200, 7000) * np.exp(-tt(.4) / .1), .24), pop=(pop, .28), ding=(lambda: ding(1568, 1.1), .14), hit=(K.thud, .5), roar=(lambda: K.crowd(2.6), .2), magic=(lambda: shimmer(1.4), .10), swish=(lambda: K.whoosh(.6), .28), scratch=(lambda: many(lambda: filt(K.noise(.16), 1800, 6000) * np.sin(np.pi * tt(.16) / .16), 7, .42), .16))
for a, kd, _ in C["cuts"][1:]: K.at(K.whoosh(.5 if kd == "wipe" else .35), a - .25, {"wipe": .22, "whoosh": .22}.get(kd, .08)); (K.at(paper(), a - .1, .1) if kd == "wipe" else None)
for a, k in C["ev"]: f, g = P[k]; K.at(f(), a, g)
K.save(sys.argv[3], music, K.fx)
