#!/usr/bin/env python3
"""Music + sound effects for the reactor video, synthesised from scratch (no licensed assets).
usage: audio.py timing.json out_dir -> music.wav, sfx.wav (44.1 kHz stereo). Cue times mirror T in scene.js."""
import json, sys, re
import numpy as np, soundfile as sf
SR = 44100; tm = json.load(open(sys.argv[1])); out = sys.argv[2]; DUR = tm["duration"] + 1.6; N = int(DUR * SR); t = np.arange(N) / SR; rng = np.random.default_rng(8)
L = lambda i: tm["lines"][i]["s"]; E = lambda i: tm["lines"][i]["e"]; mid = lambda a, b: (E(a) + L(b)) / 2
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def Wt(l, w, n=0): return [x for x in tm["words"] if x["line"] == l and norm(x["w"]) == norm(w)][n]["s"]
def filt(x, lo=None, hi=None, o=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** o)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** o)
    return np.fft.irfft(X, len(x))
nrm = lambda x: x / (np.abs(x).max() + 1e-9); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def gate(a, b, f=.3): return np.clip(np.minimum((t - a) / f, (b - t) / f), 0, 1)
# ---- music: driving 112 BPM pulse, Dm Bb F C, builds as each part of the plant joins
beat = 60 / 112; bar = 4 * beat; ch = [[38, 50, 57, 62, 65], [34, 46, 53, 58, 62], [41, 53, 57, 60, 65], [36, 48, 55, 60, 64]]; Lr = np.zeros((N, 2))
def add(b, at, g=1., pan=0.):
    i = int(at * SR); j = min(N, i + len(b))
    if 0 <= i < N: Lr[i:j, 0] += b[:j - i] * g * (1 - max(0, pan)); Lr[i:j, 1] += b[:j - i] * g * (1 + min(0, pan))
def tone(m, d, dec, h=(1, .4, .2, .1), det=0.):
    tt = np.arange(int(d * SR)) / SR; f = hz(m) * (1 + det); return sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(h)) * np.exp(-tt / dec) * np.minimum(1, tt / .004)
def padn(m, d):
    tt = np.arange(int(d * SR)) / SR; e = np.minimum(1, tt / .5) * np.minimum(1, (d - tt) / .5); return e * sum(np.sin(2 * np.pi * hz(m + q) * tt + p) + .35 * np.sin(4 * np.pi * hz(m + q) * tt) for q, p in ((-.07, 0), (.07, 1)))
kick = (lambda tt: np.sin(2 * np.pi * (46 * tt + 9 * (1 - np.exp(-tt / .03)))) * np.exp(-tt / .13))(np.arange(int(.4 * SR)) / SR); hat = filt(rng.standard_normal(int(.07 * SR)), 7000) * np.exp(-np.arange(int(.07 * SR)) / SR / .018); clap = filt(rng.standard_normal(int(.22 * SR)), 900, 6000) * np.exp(-np.arange(int(.22 * SR)) / SR / .06)
chain = Wt(3, "they"); turb = mid(6, 7); quiet = [(mid(1, 2), chain), (mid(9, 10), Wt(10, "built"))]
hush = lambda x: any(a <= x < b for a, b in quiet)
for k in range(int(DUR / bar) + 1):
    c = ch[k % 4]; a = k * bar
    for m in c[1:]: add(padn(m, bar + .4), a, .035, (m % 5 - 2) * .2)
    for j in range(16):
        s = a + j * beat / 4
        if s > L(1) and not hush(s): add(tone(c[[1, 2, 3, 4, 3, 2, 4, 3][j % 8]] + 12, .35, .12), s, .034 * (1.3 if s > turb else 1), .5 if j % 2 else -.5)
        if j % 2 == 0: add(tone(c[0], .3, .16, (1, .6, .35, .2)), s, .15 if not hush(s) else .06)
        if s > L(1) and not hush(s):
            if j % 4 == 0: add(kick, s, .5)
            if j in (4, 12) and s > chain: add(clap, s, .16)
            if j % 2 and s > chain: add(hat, s, .07, .3)
music = Lr * (np.clip(t / .4, 0, 1) * np.clip((DUR - t) / 1.4, 0, 1))[:, None]; sf.write(f"{out}/music.wav", nrm(music) * .8, SR)
# ---- effects
Lr = np.zeros((N, 2)); noise = lambda d: rng.standard_normal(int(d * SR))
def whoosh(d=.55):
    x = noise(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 150, 900) * 1.6 + u * filt(x, 1500, 7000))
def boom(d=1.6, f=48):
    u = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * (f * u + 14 * (1 - np.exp(-u / .05)))) * np.exp(-u / .4) + .4 * filt(noise(d), 40, 500) * np.exp(-u / .15)
def pop(f=900):
    u = np.arange(int(.12 * SR)) / SR; return np.sin(2 * np.pi * (f + 600 * np.exp(-u / .02)) * u) * np.exp(-u / .03)
def zap():
    u = np.arange(int(.35 * SR)) / SR; return np.sin(2 * np.pi * (1700 * u - 1900 * u * u)) * np.exp(-u / .09) + .3 * filt(noise(.35), 3000) * np.exp(-u / .04)
def servo(d, a, b):
    u = np.arange(int(d * SR)) / SR; f = np.cumsum(a + (b - a) * u / d) / SR; return filt(np.sign(np.sin(2 * np.pi * f)) + .4 * np.sin(4 * np.pi * f), 80, 1500) * np.minimum(1, u / .06) * np.minimum(1, (d - u) / .1)
def bub(d, rate):
    x = np.zeros(int(d * SR) + 4000)
    for i in np.nonzero(rng.random(int(d * SR)) < rate / SR)[0]:
        u = np.arange(1700) / SR; f = rng.uniform(300, 1100); x[i:i + 1700] += np.sin(2 * np.pi * f * (1 + 60 * u) * u) * np.exp(-u / .011)
    return x
def bed(x, a, b, g, f=.3): Lr[:] += (nrm(x) * gate(a, b, f) * g)[:, None]
T = dict(open=mid(0, 1) - .1, rods=Wt(1, "long") - .1, coal=Wt(1, "one") - .15, fis=mid(1, 2), chain=chain - .1, ctl=mid(3, 4), heat=mid(4, 5), press=Wt(5, "but") - .1, sg=mid(5, 6), boil=Wt(6, "and", 1) - .1, turb=turb, gen=Wt(7, "the", 1) - .1, elec=Wt(7, "electricity") - .75, cond=mid(7, 8), p3=Wt(8, "back") - .1, cloud=mid(8, 9), dome=mid(9, 10), shell=Wt(10, "built") - .15, r1=mid(10, 11), r2=Wt(11, "boil") - .12, r3=Wt(11, "spin") - .12, last=Wt(11, "that's") - .15)
for k, a in T.items(): add(whoosh(), a - .25, .3, .3 if len(k) % 2 else -.3)
wind = filt(rng.standard_normal(N), 120, 900) * (.7 + .3 * np.sin(t * .8)); hum = sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate((50, 100, 150, 200))); hiss = filt(rng.standard_normal(N), 2500, 9000); water = filt(rng.standard_normal(N), 150, 1400)
for a, b in ((0, T["open"]), (T["coal"], T["fis"]), (T["p3"], T["dome"]), (T["last"], DUR)): bed(wind, a, b, .11)
for a, b in ((T["open"], T["rods"]), (T["ctl"], T["turb"]), (T["dome"], T["r1"])): bed(hum, a, b, .07)
bed(filt(rng.standard_normal(N), 30, 160), 0, .9, .3); add(boom(1.8), .05, .5); add(servo(1.4, 60, 140), T["open"] + .1, .1)
for i in range(12): add(pop(500 + 25 * i), T["rods"] + (Wt(1, "one") - Wt(1, "long")) * (.14 + i * .05), .22)
add(pop(1300), T["coal"] + .35, .4); add(boom(1.0, 60), Wt(1, "ton") - .1, .45); add(filt(noise(1.1), 400, 4000) * np.exp(-np.arange(int(1.1 * SR)) / SR / .3), Wt(1, "ton") - .1, .1)
sp = Wt(2, "splits"); add(zap()[::-1], sp - .36, .3); add(boom(2, 42), sp, .85); add(zap(), sp + .02, .4)
for i, a in enumerate(np.sort(np.concatenate([np.linspace(0, .12, 3) + .35, rng.uniform(.4, .65, 7), rng.uniform(.62, .95, 15)]))): add(boom(.7, 60 + i * 2), T["chain"] + a * (T["ctl"] - T["chain"]), .28, rng.uniform(-.5, .5)); add(zap(), T["chain"] + a * (T["ctl"] - T["chain"]), .12, rng.uniform(-.7, .7))
for a, b, x, y in ((Wt(4, "slide") - .1, .9, 170, 120), (Wt(4, "rods", 1) - .1, 1.0, 180, 100), (Wt(4, "rods", 2), 1.1, 110, 230)): add(servo(b, x, y), a, .11); add(boom(.4, 75), a + b, .25)
bed(water, T["heat"], T["sg"], .13); bed(hiss, T["press"], T["sg"], .03); add(bub(T["turb"] - T["sg"], 70), T["sg"], .14); add(bub(T["turb"] - T["boil"], 130), T["boil"], .16); bed(hiss, Wt(6, "steam") - .3, T["turb"], .13)
spin = np.cumsum(np.interp(t, [T["turb"], T["turb"] + 1.6, T["elec"]], [90, 330, 360])) / SR; bed(filt(np.sin(2 * np.pi * spin) + .5 * np.sin(4 * np.pi * spin) + .25 * np.sin(6 * np.pi * spin), 70), T["turb"], T["elec"], .13); bed(hiss, T["turb"], T["gen"], .07)
buzz = filt(np.sign(np.sin(2 * np.pi * 100 * t)) * (.6 + .4 * np.sin(2 * np.pi * 7 * t)), 90, 2500); bed(buzz, Wt(7, "generator") - .1, T["elec"], .08); bed(buzz, T["elec"], T["cond"], .035)
for i in range(7): add(pop(1000 + 110 * i), T["elec"] + .4 + i * .15, .2, rng.uniform(-.6, .6))
add(tone(74, 1.4, .5), Wt(7, "electricity"), .14); add(tone(81, 1.4, .5), Wt(7, "electricity") + .1, .12)
bed(water, T["cond"], T["cloud"], .13); add(bub(2.4, 35), T["cond"] + .3, .15); add(boom(1.5, 52), Wt(9, "smoke"), .3); add(servo(1.6, 130, 70), T["shell"] + .1, .12); add(boom(1.6, 40), T["shell"] + 1.7, .7)
add(boom(1, 50), T["r1"] + .35, .5); add(zap(), T["r1"] + .35, .3); add(bub(T["r3"] - T["r2"], 120), T["r2"], .2); bed(np.sin(2 * np.pi * spin), T["r3"], T["last"], .1, .15); add(boom(2, 44), T["last"], .55)
for l, wd in ((1, "uranium"), (2, "neutron"), (2, "uranium"), (4, "rods"), (6, "thousands"), (6, "second"), (7, "turbine"), (7, "generator"), (8, "third"), (10, "steel"), (10, "concrete"), (9, "just")): add(pop(), Wt(l, wd), .22)
sf.write(f"{out}/sfx.wav", nrm(Lr) * .8, SR); print("audio", round(DUR, 2))
