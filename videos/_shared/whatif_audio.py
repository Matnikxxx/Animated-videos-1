#!/usr/bin/env python3
"""Sound design for the "what if" videos without narration, all synthesised. usage: whatif_audio.py cues.json out.wav   (cues: window.CUTS, EV, MUSIC, END)"""
import sys, json, numpy as np, soundfile as sf
SR = 44100; C = json.load(open(sys.argv[1])); D = C["end"]; N = int(D * SR); t = np.arange(N) / SR; rng = np.random.default_rng(17); Y = np.zeros((N, 2)); TAU = 2 * np.pi
S = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); nz = lambda d: rng.standard_normal(int(d * SR)); nrm = lambda x: x / (np.abs(x).max() + 1e-9)
def filt(x, lo=0, hi=0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X = X / (1 + (f / hi) ** 4)
    if lo: X = X / (1 + (lo / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))
def add(x, a, g=1., pan=0., wide=0.):
    i = max(0, int(a * SR)); j = min(N, i + len(x))
    if j <= i: return
    x = x[:j - i]; r = np.roll(x, int(wide * SR)) if wide else x; Y[i:j, 0] += x * g * (1 - max(0, pan)); Y[i:j, 1] += r * g * (1 + min(0, pan))
env = lambda d, a=.4, r=.5: np.minimum(1, S(d) / a) * np.clip((d - S(d)) / r, 0, 1); lfo = lambda d, f, lo=.6, p=0: lo + (1 - lo) * (.5 + .5 * np.sin(TAU * f * S(d) + p))
# ---- music: three moods, cross-faded at the scene changes in MUSIC
def pad(ms, d, br=1.): u = S(d); return sum(np.sin(TAU * hz(m) * k * (1 + e) * u + m * k) / k ** (1.7 / br) for m in ms for k in (1, 2, 3, 4) for e in (-.0025, .0025)) * env(d, 1.0, 1.2)
def key(m, d=2.6): u = S(d); return (np.sin(TAU * hz(m) * u) + .4 * np.sin(TAU * 2 * hz(m) * u) * np.exp(-u / .5) + .12 * np.sin(TAU * 4.02 * hz(m) * u) * np.exp(-u / .1)) * np.exp(-u / .9) * np.minimum(1, u / .006)
def strike(m, d=.5): u = S(d); return np.tanh(2.2 * sum(np.sin(TAU * hz(m) * k * u) / k for k in range(1, 9))) * np.exp(-u / .13) * np.minimum(1, u / .004)
def drum(d=1.3): u = S(d); return np.sin(TAU * np.cumsum(44 + 60 * np.exp(-u / .035)) / SR) * np.exp(-u / .3) + .25 * filt(nz(d), 80, 900) * np.exp(-u / .05)
M = {k: np.zeros((N, 2)) for k in ("calm", "dread", "slow")}
def into(k, f): 
    global Y; Z, Y = Y, M[k]; f(); Y = Z
def calm():
    b = 60 / 76; bar = 4 * b; CH = [[45, 52, 57, 60, 64], [41, 48, 57, 60, 65], [48, 52, 55, 60, 67], [43, 50, 55, 59, 62]]
    for i in range(int(D / bar) + 1):
        c = CH[i % 4]; add(pad(c[:4], bar + 1.2), i * bar, .035, wide=.011)
        for j, n in enumerate((0, 2, 3, 4, 3, 2, 4, 3)): add(key(c[n] + 12), i * bar + j * b / 2, .085 if j else .12, (-.4, .4)[j % 2])
def dread():
    b = 60 / 96; bar = 4 * b; R = [33, 33, 36, 32]
    for i in range(int(D / bar) + 1):
        r = R[i % 4]; add(pad([r, r + 7, r + 12, r + 15], bar + 1, 1.25), i * bar, .05, wide=.013); add(drum(), i * bar, .75); add(drum(), i * bar + 2.5 * b, .45)
        for j in range(16): add(strike(r + 12 + (0, 0, 12, 0, 3, 0, 7, 0)[j % 8]), i * bar + j * b / 4, .06 if j % 4 else .10, (-.3, .3)[j % 2])
        add(pad([r + 24 + (0, 3, 2, -1)[i % 4]], bar + .8, 1.4), i * bar, .05, wide=.009)
def slow():
    b = 60 / 64; bar = 4 * b; CH = [[38, 45, 53, 57], [34, 46, 53, 58], [36, 43, 52, 55], [33, 45, 52, 60]]
    for i in range(int(D / bar) + 1):
        c = CH[i % 4]; add(pad(c, bar + 1.4, 1.1), i * bar, .055, wide=.015); add(drum(), i * bar, .35)
        for j, n in ((0, 3), (1.5, 2), (3, 3)): add(key(c[n] + 12, 3), i * bar + j * b, .11, .25 if n == 3 else -.25)
for k, f in (("calm", calm), ("dread", dread), ("slow", slow)): into(k, f); M[k] /= np.abs(M[k]).max()
mus = C["mus"]; mix = np.zeros((N, 2))
for i, (a, k) in enumerate(mus): b = mus[i + 1][0] if i + 1 < len(mus) else D + 5; mix += M[k] * (np.clip((t - a) / .5 + (a == 0), 0, 1) * np.clip((b - t) / .5 + .5, 0, 1))[:, None]
mix *= .42
# ---- effects
def shaped(d, lo, hi, f=.3, p=0., a=.3): return nrm(filt(nz(d), lo, hi)) * lfo(d, f, .55, p) * env(d, a, .35)
def boom(d=2.6): u = S(d); return np.tanh(1.6 * np.sin(TAU * np.cumsum(30 + 60 * np.exp(-u / .09)) / SR)) * np.exp(-u / .7) + .6 * filt(nz(d), 40, 600) * np.exp(-u / .35) + .4 * filt(nz(d), 800, 6000) * np.exp(-u / .06)
def crash(d=1.4): u = S(d); x = .8 * filt(nz(d), 200, 5000) * np.exp(-u / .22); return x + sum(np.sin(TAU * f * u) * np.exp(-u / .12) * .16 for f in rng.uniform(700, 3800, 9))
def crack(d=1.8): x = np.zeros(int(d * SR)); [x.__setitem__(slice(i, i + 900), x[i:i + 900] + nz(900 / SR + .001)[:900] * np.exp(-np.arange(900) / 160) * g) for i, g in zip(rng.integers(0, len(x) - 1000, 34), rng.uniform(.2, 1, 34))]; return filt(x, 120, 4500) * 1.5
def riser(d): u = S(d); return (filt(nz(d), 300, 5000) * .35 + np.sin(TAU * np.cumsum(90 * 2 ** (2.4 * u / d)) / SR) * .4) * (u / d) ** 2 * np.clip((d - u) / .05, 0, 1)
def chime(d=2.6): x = np.zeros(int((d + .8) * SR)); [x.__setitem__(slice(int(i * .11 * SR), int(i * .11 * SR) + int(d * SR)), x[int(i * .11 * SR):int(i * .11 * SR) + int(d * SR)] + key(m, d)) for i, m in enumerate((76, 81, 84, 88))]; return x * .5
def ticks(d): x = np.zeros(int(d * SR)); [x.__setitem__(slice(int(i / 30 * len(x)), int(i / 30 * len(x)) + 1300), np.sin(TAU * (700 + 26 * i) * S(1300 / SR + .001)[:1300]) * np.exp(-np.arange(1300) / 260)) for i in range(29)]; return x
def brake(d=1.0): u = S(d); return filt(np.sign(np.sin(TAU * np.cumsum(900 * np.exp(-u * 3)) / SR)), 100, 2200) * np.exp(-u / .3) * .5
F = dict(space=lambda d: .16 * nrm(np.sin(TAU * 41 * S(d)) + .6 * np.sin(TAU * 61.7 * S(d)) + .4 * filt(nz(d), 60, 400)) * env(d), city=lambda d: .13 * shaped(d, 250, 2200, .7), wind=lambda d: .42 * nrm(shaped(d, 150, 1400, .9) + .5 * shaped(d, 1200, 5200, 1.7, 1) + .35 * np.sin(TAU * np.cumsum(420 + 130 * np.sin(TAU * .6 * S(d))) / SR) * env(d) * .25), wave=lambda d: .42 * nrm(shaped(d, 40, 700, .25) + .6 * shaped(d, 600, 5000, .4, 2)) * np.minimum(1, .35 + S(d) / d), fire=lambda d: .30 * shaped(d, 50, 900, 1.3) + .35 * nrm(filt((rng.random(int(d * SR)) > .9993) * nz(d), 500, 7000)) * env(d), rumble=lambda d: .42 * shaped(d, 22, 140, 1.1), cold=lambda d: .16 * shaped(d, 500, 2600, .3), heat=lambda d: .10 * shaped(d, 300, 1500, .4) + .03 * np.sin(TAU * 5200 * S(d)) * lfo(d, 9, 0) * env(d), water=lambda d: .22 * shaped(d, 200, 2600, .35), sea=lambda d: .22 * shaped(d, 200, 3200, .22, 4), aurora=lambda d: .07 * nrm(sum(np.sin(TAU * f * S(d) + 3 * np.sin(TAU * .3 * S(d) + f)) for f in (523, 784, 1046, 1318))) * lfo(d, .5, .2) * env(d, 1, 1), night=lambda d: .035 * np.sin(TAU * 4200 * S(d)) * (np.sin(TAU * 24 * S(d)) > 0) * (np.sin(TAU * 1.1 * S(d)) > 0) * env(d),
    boom=lambda d: .62 * nrm(boom()), crash=lambda d: .36 * nrm(crash()), crack=lambda d: .4 * nrm(crack()), riser=lambda d: .40 * nrm(riser(d)), chime=lambda d: .20 * chime(), ticks=lambda d: .10 * ticks(d), brake=lambda d: .3 * brake(), whoosh=lambda d: .3 * whoosh(min(d, 2)))
def whoosh(d=.55): x = nz(d); u = np.arange(len(x)) / len(x); return np.sin(np.pi * u) ** 2 * ((1 - u) * filt(x, 200, 1000) + u * filt(x, 1500, 6500))
for a, k, g, d in C["ev"]: add(F[k](min(d, D - a)), a, g, 0, .007 if k in ("wind", "wave", "fire", "water", "sea", "rumble", "city") else 0)
for i, c in enumerate(C["cuts"][1:]): add(whoosh(), c[0] - .3, .16, .3 if i % 2 else -.3)
add(whoosh(.8), D - 4.6, .15); Y += mix; Y *= (np.clip(t / .25, 0, 1) * np.clip((D - t) / 1.4, 0, 1))[:, None]; sf.write(sys.argv[2], np.tanh(1.15 * Y / np.percentile(np.abs(Y), 99.9)) * .85, SR); print("audio", round(D, 2))
