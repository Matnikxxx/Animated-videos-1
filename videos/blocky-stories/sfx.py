"""Shared synth kit for the "In this town" stories: timing cues, instruments, sound effects. Everything is synthesised (no licensed assets)."""
import json, re, numpy as np, soundfile as sf
SR = 44100
class Kit:
    def __init__(s, path, tail=1.6, seed=7):
        s.tm = json.load(open(path)); s.dur = s.tm["duration"] + tail; s.N = int(s.dur * SR); s.t = np.arange(s.N) / SR; s.rng = np.random.default_rng(seed); s.fx = np.zeros(s.N)
    def L(s, i): return s.tm["lines"][i]["s"]
    def E(s, i): return s.tm["lines"][i]["e"]
    def W(s, line, word, n=0):
        k = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
        return [w for w in s.tm["words"] if w["line"] == line and k(w["w"]) == k(word)][n]["s"]
    def noise(s, d): return s.rng.standard_normal(int(d * SR))
    def put(s, buf, x, at, g=1.0):
        i = int(at * SR)
        if i < 0: x = x[-i:]; i = 0
        j = min(s.N, i + len(x))
        if j > i: buf[i:j] += g * x[:j - i]
    def at(s, x, at, g): s.put(s.fx, x, at, g)
    def save(s, out, music, fx):
        for n, x in (("music", music), ("sfx", fx)): x = x / (np.abs(x).max() + 1e-9) * .8; sf.write(f"{out}/{n}.wav", np.stack([x, x], 1), SR)
        print("audio", round(s.dur, 2))
    # ---- effects
    def whoosh(s, d=.5): n = int(d * SR); x = s.noise(d); q = np.arange(n) / n; return np.sin(np.pi * q) ** 2 * ((1 - q) * filt(x, None, 900) * 1.5 + q * filt(x, 1500, 8000))
    def splash(s, d=1.1): q = tt(d); return filt(s.noise(d), 500, 6000) * np.exp(-q / .22) * np.minimum(1, q / .01) + .8 * filt(s.noise(d), 60, 400) * np.exp(-q / .12) + .4 * s.drops(d)
    def drops(s, d, rate=22):
        x = np.zeros(int(d * SR))
        for a in s.rng.uniform(0, d, int(d * rate)): y = bub(s.rng.uniform(500, 1500)); k = int(a * SR); m = min(len(y), len(x) - k); x[k:k + m] += y[:m] * s.rng.uniform(.2, .8)
        return x
    def slurp(s, d=.9): q = tt(d); f = 160 + 500 * (q / d) ** 2 + 60 * np.sin(2 * np.pi * 11 * q); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .6 + .5 * filt(s.noise(d), 300, 2500)) * np.sin(np.pi * q / d) ** 1.2
    def crowd(s, d, kind="cheer"):
        q = tt(d); x = np.zeros(len(q))
        for _ in range(14): f = s.rng.uniform(180, 420); x += np.sin(2 * np.pi * np.cumsum(f * (1 + .08 * np.sin(2 * np.pi * s.rng.uniform(3, 7) * q))) / SR) * s.rng.uniform(.3, 1)
        x = filt(x + 2 * s.noise(d)[:len(x)], 300, 3500); return x / np.abs(x).max() * np.minimum(1, q / .08) * (np.exp(-q / .5) if kind == "gasp" else np.clip((d - q) / .8, 0, 1))
    def thunder(s): q = tt(2.5); x = s.noise(2.5); return .8 * filt(x, 800, 6000) * np.exp(-q / .06) + 1.6 * filt(x, 25, 220) * np.exp(-q / .9) * (1 + .5 * np.sin(18 * q))
    def surf(s, rate=.14): a = filt(s.noise(s.dur + .1)[:s.N], 200, 3000); return a * (.35 + .65 * np.sin(np.pi * rate * s.t) ** 2)
    def roar(s, d): q = tt(d); return (filt(s.noise(d), 30, 500) * 1.6 + .5 * filt(s.noise(d), 500, 5000)) * (q / d) ** 1.6
    def sting(s, f0=110, d=1.6, minor=True): q = tt(d); x = sum(np.sin(2 * np.pi * f0 * r * q) for r in ((1, 1.189, 1.498, 2) if minor else (1, 1.26, 1.498, 2))); return (filt(np.sign(x) * .3 + x * .3, None, 3000) + filt(s.noise(d), 30, 160) * 1.5 * np.exp(-q / .2)) * np.exp(-q / .6) * np.minimum(1, q / .005)
    def steps(s, d, rate=3.4):
        x = np.zeros(int(d * SR))
        for a in np.arange(0, d - .1, 1 / rate): y = filt(s.noise(.06), 400, 3000) * np.exp(-tt(.06) / .015); k = int(a * SR); x[k:k + len(y)] += y
        return x
    def thud(s): q = tt(.6); return np.sin(2 * np.pi * (55 + 70 * np.exp(-q / .04)) * q) * np.exp(-q / .14) + .5 * filt(s.noise(.6), 100, 1500) * np.exp(-q / .05)
def tt(d): return np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, order=4):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X *= 1 / (1 + (f / hi) ** order)
    if lo: X *= 1 / (1 + (lo / np.maximum(f, 1)) ** order)
    return np.fft.irfft(X, len(x))
def gate(t, a, b, f=.3): return np.clip(np.minimum((t - a) / f, (b - t) / f), 0, 1)
def mid(m): return 440 * 2 ** ((m - 69) / 12)
def bub(f=900): q = tt(.09); return np.sin(2 * np.pi * np.cumsum(f * (1 + 6 * q)) / SR) * np.exp(-q / .025)
def pop(): q = tt(.12); return np.sin(2 * np.pi * (700 + 900 * np.exp(-q / .015)) * q) * np.exp(-q / .035)
def ding(f=1800, d=.6): q = tt(d); return (np.sin(2 * np.pi * f * q) + .4 * np.sin(2 * np.pi * 2.76 * f * q)) * np.exp(-q / .15)
def bell(f=520, d=2.4): q = tt(d); return sum(a * np.sin(2 * np.pi * f * r * q) * np.exp(-q / (.9 / r ** .5)) for r, a in ((.5, .5), (1, 1), (1.2, .6), (2, .5), (2.7, .3), (5.2, .15)))
def shimmer(d=.8): q = tt(d); f = 400 * 2 ** (q / d * 3); return sum(np.sin(2 * np.pi * np.cumsum(f * r) / SR) for r in (1, 1.5, 2.01)) * np.minimum(1, q / .1) * np.clip((d - q) / .15, 0, 1) * (.3 + .7 * q / d)
def wah(f=110, d=.6): q = tt(d); return filt(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 - .15 * q / d)) / SR)), None, 1200) * np.exp(-q / .35)
def pan(f, d=.5): q = tt(d); return (np.sin(2 * np.pi * f * q + 1.2 * np.exp(-q / .05) * np.sin(4 * np.pi * f * q)) + .35 * np.sin(2 * np.pi * 2 * f * q) + .15 * np.sin(2 * np.pi * 3.01 * f * q)) * np.exp(-q / .16) * np.minimum(1, q / .003)
def pad(f, d): q = tt(d); return sum(np.sin(2 * np.pi * f * r * q) for r in (1, 1.004, .996, 2.001)) * np.minimum(1, q / .4) * np.clip((d - q) / .5, 0, 1)
