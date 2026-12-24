#!/usr/bin/env python3
"""Music and sound effects for the film of Raphinha's season, all synthesised here (no licensed assets, no broadcast sound).
usage: audio.py timing.json cues.json out_dir -> music.wav, sfx.wav. cues.json = {"cuts": [[t, kind]], "ev": [[t, kind]], "end": s} exported by scene.js"""
import json, sys
import numpy as np, soundfile as sf
SR = 44100; tm = json.load(open(sys.argv[1])); cu = json.load(open(sys.argv[2])); out = sys.argv[3]; DUR = cu["end"]; N = int(DUR * SR) + SR; rng = np.random.default_rng(11); L = lambda i: tm["lines"][i]["s"]
def filt(x, lo=None, hi=None, o=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** o)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** o)
    return np.fft.irfft(X, len(x)).astype("f4")
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12); ln = lambda d: np.arange(int(d * SR)) / SR; noise = lambda d: rng.standard_normal(int(d * SR))
def put(B, b, at, g=1., pan=0.):
    i = int(at * SR); j = min(len(B), i + len(b))
    if 0 <= i < len(B): B[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); B[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
# instruments
u = ln(.42); KICK = np.sin(2 * np.pi * (43 * u + 8 * (1 - np.exp(-u / .028)))) * np.exp(-u / .15)
u = ln(.6); SURDO = np.sin(2 * np.pi * (62 * u + 3 * (1 - np.exp(-u / .04)))) * np.exp(-u / .22) + .15 * filt(noise(.6), 100, 500) * np.exp(-u / .03)
u = ln(.09); SHAKE = filt(noise(.09), 5200) * np.sin(np.pi * u / .09) ** 2
u = ln(.2); SNAP = filt(noise(.2), 1200, 7000) * np.exp(-u / .035); RIM = (np.sin(2 * np.pi * 1700 * u) + .6 * np.sin(2 * np.pi * 2630 * u)) * np.exp(-u / .016)
def guitar(m, d=.9):  # Karplus-Strong string
    p = int(SR / hz(m)); n = int(d * SR); b = filt(noise(.05), 80, 3800)[:p].copy(); y = np.zeros(n, "f4"); 
    for k in range(0, n, p):
        e = min(n, k + p); y[k:e] = b[: e - k]; b = .5 * (b + np.roll(b, 1)) * .994
    return nrm(y) * np.minimum(1, ln(d)[:n] / .002)
def keys(m, d=1.1): u = ln(d); return (np.sin(2 * np.pi * hz(m) * u + 1.1 * np.exp(-u / .2) * np.sin(4 * np.pi * hz(m) * u)) + .25 * np.sin(6 * np.pi * hz(m) * u) * np.exp(-u / .1)) * np.exp(-u / .42) * np.minimum(1, u / .003)
def strings(m, d): u = ln(d); e = np.minimum(1, u / .6) * np.minimum(1, (d - u) / .5); x = sum((2 * ((hz(m + q) * u + p) % 1) - 1) for q, p in ((-.08, 0), (0, .37), (.08, .71))); return filt(x, None, 1300, 2) * e
def bass(m, d=.5): u = ln(d); return np.tanh(1.8 * (np.sin(2 * np.pi * hz(m) * u) + .35 * np.sin(4 * np.pi * hz(m) * u))) * np.exp(-u / .3) * np.minimum(1, u / .005)
G = {}; gt = lambda m: G.setdefault(m, guitar(m))
# mood: bpm, 4 chords (bass, notes), arrangement
MOOD = {"hook": (104, [[38, 57, 60, 65], [34, 58, 62, 65], [36, 55, 60, 64], [33, 57, 61, 64]], "trap"), "street": (106, [[41, 57, 60, 64, 67], [38, 57, 60, 65, 69], [43, 58, 62, 65, 69], [36, 58, 62, 64, 69]], "samba"),
 "low": (82, [[38, 57, 62, 65], [34, 57, 62, 65], [31, 58, 62, 67], [33, 57, 61, 64]], "sparse"), "rush": (126, [[38, 57, 62, 65], [34, 58, 62, 65], [41, 57, 60, 65], [36, 55, 60, 64]], "drive"),
 "lab": (96, [[43, 58, 62, 65], [36, 57, 60, 64], [41, 57, 60, 64], [38, 57, 60, 65]], "trap")}
def loop(name):
    bpm, ch, ar = MOOD[name]; b = 60 / bpm; bar = 4 * b; n = int(8 * bar * SR); X = np.zeros((n + 2 * SR, 2), "f4")
    for k in range(8):
        c = ch[k % 4]; a = k * bar; hi = c[1:]
        if ar != "samba":
            for m in hi: put(X, strings(m, bar + .4), a, .035 if ar == "sparse" else .045, (m % 5 - 2) * .2)
        for j in range(16):
            s = a + j * b / 4 + (.012 if j % 2 else 0); q = hi[(j * 2 + k) % len(hi)]
            if ar == "samba":
                if j in (0, 3, 6, 10, 12): [put(X, gt(m), s + .012 * i, .12, (i - 1.5) * .22) for i, m in enumerate(hi)]
                if j in (0, 8): put(X, bass(c[0]), s, .22)
                if j in (6, 14): put(X, bass(c[0] + 7), s, .15)
                put(X, SHAKE, s, .06 * (1.6 if j % 4 == 0 else 1), .35)
                if j in (4, 12): put(X, SURDO, s, .3)
                if j in (0, 3, 6, 10, 13): put(X, RIM, s, .05, -.4)
            if ar == "trap":
                if j in (0, 6, 10): put(X, KICK, s, .5)
                if j in (0, 6, 10): put(X, bass(c[0], .6), s, .2)
                if j == 8: put(X, SNAP, s, .26)
                put(X, SHAKE, s, .045, .3)
                if j % 4 == 2 or j == 7: put(X, keys(q + 12), s, .08, .4 if j % 8 < 4 else -.4)
            if ar == "drive":
                if j % 4 == 0: put(X, KICK, s, .5)
                if j % 4 == 2: put(X, bass(c[0]), s, .22)
                if j % 4 == 3: put(X, bass(c[0] + 12, .25), s, .1)
                if j in (4, 12): put(X, SNAP, s, .22)
                put(X, SHAKE, s, .05 * (1.5 if j % 4 == 2 else 1), .3)
                if j in (0, 3, 6, 9, 12, 14): put(X, gt(q + 12), s, .1, .45 if j % 2 else -.45)
            if ar == "sparse":
                if j in (0, 8): put(X, bass(c[0], .9), s, .17)
                if j in (0, 4, 7, 11): put(X, keys(q + (12 if j == 7 else 0)), s, .1, .3 if j == 4 else -.3)
                if j in (4, 12): put(X, RIM, s, .04)
    X[:2 * SR] += X[n:n + 2 * SR]; return X[:n] / (np.abs(X[:n]).max() + 1e-9)
SEC = [("hook", 0), ("street", L(5)), ("low", L(11) + 2.6), ("street", L(14)), ("lab", L(23)), ("rush", L(31)), ("low", L(35)), ("rush", L(38)), ("street", L(45)), ("lab", L(46)), ("low", L(52)), ("street", L(55)), ("hook", L(56))]
M = np.zeros((N, 2), "f4"); cache = {}
for i, (n, a) in enumerate(SEC):
    b = SEC[i + 1][1] if i + 1 < len(SEC) else DUR + .5; l = cache[n] = cache.get(n) if n in cache else loop(n); s, e = int(max(0, a - .15) * SR), int((b - .15) * SR); x = np.tile(l, ((e - s) // len(l) + 1, 1))[:e - s].copy(); f = min(int(.4 * SR), len(x) // 3); x[:200] *= np.linspace(0, 1, 200)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; M[s:min(N, e)] += x[:min(N, e) - s]
v = np.ones(N, "f4")
def at(line, word): return next((x["s"] for x in tm["words"] if x["line"] == line and x["w"].lower().startswith(word)), L(line))
W = lambda i, w: at(i, w)
for t0, d in ((W(3, "left") - .1, 1.3), (W(12, "wasn") - .1, 1.6), (L(24), 1.6), (L(34) - .1, 2.2), (L(43), 1.9), (W(55, "won't"), .9)): a = int((t0 - .1) * SR); v[a:a + int(d * SR)] *= .1  # silence under the punch lines
k = int(.05 * SR); v = np.convolve(v, np.ones(k) / k, "same"); v *= np.clip((DUR - np.arange(N) / SR) / 2, 0, 1); sf.write(f"{out}/music.wav", (nrm(M * v[:, None]) * .8).astype("f4"), SR)
# effects
F = np.zeros((N, 2), "f4")
def whoosh(d): x = noise(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 180, 800) * 1.6 + u * filt(x, 1500, 6500))
WH = [whoosh(d) for d in (.36, .44, .5, .4)]; u = ln(1.5); BOOM = np.sin(2 * np.pi * (44 * u + 13 * (1 - np.exp(-u / .05)))) * np.exp(-u / .36) + .3 * filt(noise(1.5), 40, 450) * np.exp(-u / .12)
u = ln(.22); KCK = np.sin(2 * np.pi * (92 * u + 5 * (1 - np.exp(-u / .01)))) * np.exp(-u / .045) + .5 * filt(noise(.22), 800, 4000) * np.exp(-u / .012); u = ln(.4); NET = filt(noise(.4), 1200, 7000) * np.exp(-u / .1) * np.minimum(1, u / .01)
u = ln(.16); POP = np.sin(2 * np.pi * (520 * u + 9 * np.minimum(u / .05, 1) ** 2)) * np.exp(-u / .035); u = ln(.7); CASH = sum(np.sin(2 * np.pi * f * u) * np.exp(-u / d) for f, d in ((2093, .16), (2637, .22), (3136, .12))) * .4
u = ln(1.7); RING = (np.sin(2 * np.pi * 880 * u) + np.sin(2 * np.pi * 1108 * u)) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 11 * u))) * ((u % .85) < .5)
def roar(d): n = noise(d); u = ln(d); m = 1 + .25 * np.sin(2 * np.pi * 3.1 * u) * np.sin(2 * np.pi * .7 * u); return nrm((filt(n, 250, 900) + .55 * filt(noise(d), 700, 2200)) * np.minimum(1, u / .22) * np.exp(-np.maximum(0, u - .5) / (d * .33)) * m)
R1 = roar(4)
u = ln(.12); TICK = np.sin(2 * np.pi * 1900 * u) * np.exp(-u / .01) + .5 * filt(noise(.12), 3000) * np.exp(-u / .008)
u = ln(.5); STAMP = np.sin(2 * np.pi * (70 * u + 5 * (1 - np.exp(-u / .02)))) * np.exp(-u / .09) + .8 * filt(noise(.5), 200, 3000) * np.exp(-u / .025)
u = ln(1.4); DING = sum(np.sin(2 * np.pi * f * u) * np.exp(-u / d) * g for f, d, g in ((1175, .5, 1), (1760, .35, .7), (3520, .15, .3)))
u = ln(.9); LOW = np.sin(2 * np.pi * (150 * u - 55 * u ** 2)) * np.exp(-u / .3) + .4 * np.sin(2 * np.pi * (75 * u - 27 * u ** 2)) * np.exp(-u / .4)
u = ln(.7); BUZZ = filt(np.sign(np.sin(2 * np.pi * 165 * u)) * ((u % .35) < .22), 90, 900)
SCR = np.concatenate([filt(noise(.11), 1800, 6000) * np.sin(np.pi * ln(.11) / .11) * (.6 + .4 * (i % 2)) for i in range(8)])
HITS = {"pop": (POP, .24), "hit": (BOOM, .5), "stamp": (STAMP, .55), "ding": (DING, .13), "low": (LOW, .4), "buzz": (BUZZ, .22), "swish": (whoosh(.5), .24), "scratch": (SCR, .22), "boot": (KCK, .5)}
for i, (t0, kd, _) in enumerate(cu["cuts"]):
    if kd != "none": put(F, WH[i % 4], t0 - .18, .34 if kd == "wipe" else .16, (-1) ** i * .35)
for t0, kd in cu["ev"]:
    if kd == "net": put(F, KCK, t0 - .4, .35); put(F, NET, t0, .28); put(F, R1, t0 + .02, .17)
    elif kd == "count": [put(F, TICK, t0 + i * .05, .16) for i in range(22)]
    elif kd == "clock": [put(F, TICK, t0 + i * .25, .3) for i in range(8)]
    else: put(F, HITS[kd][0], t0 - .05, HITS[kd][1])
sf.write(f"{out}/sfx.wav", (nrm(F) * .8).astype("f4"), SR); print("audio", DUR, len(cu["cuts"]), "cuts", len(cu["ev"]), "events")
