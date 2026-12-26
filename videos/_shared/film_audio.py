"""Shared mixer and effects for the drawn long-form football films (videos/_shared/film.js writes the cues). Everything is synthesised.
A film's audio.py makes its own loops, then calls mix(). Run as: audio.py timing.json cues.json out_dir"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blocky-stories"))
from sfx import *
K = Kit(sys.argv[1], tail=1.8, seed=133); C = json.load(open(sys.argv[2])); L, W, t = K.L, K.W, K.t; TAU = 2 * np.pi
S = lambda f, q: np.sin(TAU * f * q); env = lambda q, d, a=.02, r=.08: np.minimum(1, q / a) * np.clip((d - q) / r, 0, 1)
class Bars:  # a loop of n bars that wraps round without a click
    def __init__(s, bpm, bars, beats=4): s.b = 60 / bpm; s.bar = beats * s.b; s.n = int(bars * s.bar * SR); s.x = np.zeros(s.n + 4 * SR)
    def put(s, x, a, g): i = int(a * SR); j = min(len(s.x), i + len(x)); s.x[i:j] += g * x[:j - i]
    def done(s): X = s.x; X[:4 * SR] += X[s.n:]; X = X[:s.n]; return X / np.abs(X).max()
def many(f, n, gap):
    x = np.zeros(int((n * gap + 1.4) * SR))
    for i in range(n): y = f(); k = int(i * gap * SR); x[k:k + len(y)] += y
    return x
def paper(): q = tt(.35); return filt(K.noise(.35), 1500, 9000) * np.sin(np.pi * q / .35) * (1 + .7 * np.sign(S(31, q)))
def stamp(): q = tt(.5); return np.sin(TAU * (75 * q + 6 * (1 - np.exp(-q / .02)))) * np.exp(-q / .1) + .6 * filt(K.noise(.5), 200, 2600) * np.exp(-q / .03)
def tick(): q = tt(.1); return S(1700, q) * np.exp(-q / .01) + .4 * filt(K.noise(.1), 3000) * np.exp(-q / .008)
def low(): q = tt(1.1); return np.sin(TAU * (120 * q - 32 * q ** 2)) * np.exp(-q / .4)
def boot(): q = tt(.25); return np.sin(TAU * (90 * q + 5 * (1 - np.exp(-q / .01)))) * np.exp(-q / .05) + .5 * filt(K.noise(.25), 800, 4000) * np.exp(-q / .012)
def pin(): q = tt(.22); return (S(420, q) + .5 * S(910, q)) * np.exp(-q / .018) + .7 * filt(K.noise(.22), 900, 6000) * np.exp(-q / .012)
def wood(f=330): q = tt(.3); return (S(f, q) + .6 * S(f * 2.71, q)) * np.exp(-q / .03) + .5 * S(f / 3, q) * np.exp(-q / .05) + .5 * filt(K.noise(.3), 400, 4000) * np.exp(-q / .008)
def flash(): q = tt(.9); return filt(K.noise(.9), 2500) * np.exp(-q / .04) + .25 * S(2400 + 1400 * q, q) * env(q, .9, .1, .4)
def creak(): q = tt(1.0); return filt(np.sign(np.sin(TAU * np.cumsum(120 + 70 * np.sin(2.6 * q) + 14 * np.sin(40 * q)) / SR)), 250, 2400) * np.sin(np.pi * q) ** .7
def crack(): return many(lambda: filt(K.noise(.12), 700, 7000) * np.exp(-tt(.12) / .015), 6, .045) + .8 * np.pad(K.thud(), (0, 99999))[:int(1.67 * SR)]
def chap(): q = tt(1.8); return sum(a * S(110 * r, q) for r, a in ((1, 1), (1.5, .6), (2, .5), (3, .25))) * np.exp(-q / .6) * np.minimum(1, q / .01) + .5 * stampy(1.8)
def stampy(d): return np.pad(stamp(), (0, int(d * SR) - int(.5 * SR)))
def mando(ms=(76, 79, 83, 88)):
    x = np.zeros(int(2.4 * SR))
    for i, m in enumerate(ms): y = many(lambda: pluck(m, .25), 5, .07); k = int(i * .11 * SR); x[k:k + len(y)] += y
    return x
def pluck(m, d=1.2, br=.5, ks=None):  # Karplus-Strong string
    f = mid(m); n = int(SR / f); r = np.random.default_rng(m); b = r.uniform(-1, 1, n); b = br * b + (1 - br) * np.convolve(b, np.ones(5) / 5, "same"); N = int(d * SR); o = np.empty(N); p = 0
    while p < N: m2 = min(n, N - p); o[p:p + m2] = b[:m2]; b = .4985 * (b + np.roll(b, 1)); p += n
    return o * np.clip((d - tt(d)[:N]) / .05, 0, 1)
def horn(f=(196, 233)): q = tt(1.3); return filt(sum(np.sign(S(x, q)) for x in f), 90, 1100) * env(q, 1.3, .08, .25)
def whistle(): q = tt(.7); return np.sin(TAU * np.cumsum(2500 + 140 * np.sign(S(34, q))) / SR) * env(q, .7)
def plane(): q = tt(3); return filt(K.noise(3), 80, 900) * np.sin(np.pi * q / 3) ** 1.5
def water(): q = tt(3); return filt(K.noise(3), 300, 2600) * np.sin(np.pi * q / 3) * (.5 + .5 * np.sin(2.2 * q) ** 2)
def snore(): q = tt(1.6); return filt(np.sign(S(62, q)) * (1 + S(23, q)), 60, 700) * np.sin(np.pi * q / 1.6) ** 2
def saw(): return many(lambda: filt(K.noise(.22), 900, 5000) * np.sin(np.pi * tt(.22) / .22) * (1 + S(70, tt(.22))), 4, .26)
def ring(): return many(lambda: (S(1320, tt(.32)) + S(1650, tt(.32))) * (np.sin(TAU * 20 * tt(.32)) > 0) * env(tt(.32), .32), 2, .45)
def buzz(): q = tt(.45); return filt(np.sign(S(140, q)), 90, 1200) * np.clip((.45 - q) / .05, 0, 1)
def cash(): return np.concatenate([ding(2093, .09), ding(2637, .7)])
def tip(): return np.concatenate([wood(300), np.zeros(int(.05 * SR)), .7 * wood(240), .5 * wood(200), .3 * wood(180)])
P = dict(pin=(pin, .34), paper=(paper, .2), stamp=(stamp, .5), thud=(K.thud, .45), hit=(K.thud, .5), low=(low, .4), tick=(tick, .10), count=(lambda: many(tick, 24, .062), .10), ding=(lambda: ding(1568, 1.1), .13), pop=(pop, .26), swish=(lambda: K.whoosh(.6), .27), sting=(lambda: K.sting(98, 1.8), .16), flash=(flash, .20), step=(lambda: wood(150), .3), magic=(lambda: shimmer(1.4), .09), crack=(crack, .32), string=(lambda: pluck(52, 1.2, .9), .2), beep=(lambda: S(1050, tt(.16)) * env(tt(.16), .16), .10), scratch=(lambda: filt(K.noise(.3), 1800, 6000) * np.sin(np.pi * tt(.3) / .3), .16), type=(lambda: many(tick, 16, .08), .10), crowd=(lambda: K.crowd(2.4), .13), roar=(lambda: K.crowd(2.8), .19), net=(lambda: filt(K.noise(.4), 1200, 7000) * np.exp(-tt(.4) / .1) + .6 * np.pad(boot(), (0, int(.15 * SR))), .3), buzz=(buzz, .14), creak=(creak, .16), crash=(lambda: many(K.thud, 5, .1), .4),
    chap=(chap, .3), mandolin=(mando, .2), water=(water, .14), cash=(cash, .15), coin=(lambda: ding(2400, .4), .08), plane=(plane, .22), splash=(lambda: K.splash(), .3), boot=(boot, .5), horn=(horn, .10), keys=(lambda: many(lambda: ding(3100, .25), 5, .09), .09), saw=(saw, .13), chess=(lambda: wood(330), .42), clock=(lambda: many(tick, 8, .4), .16), tip=(tip, .4), ring=(ring, .10), whistle=(whistle, .12), snore=(snore, .2), gallop=(lambda: many(lambda: wood(210), 3, .09), .3))
def mix(loops, sections, quiet, door):
    """loops: name -> loop; sections: (name, start) in order; quiet: (start, length) where the music drops out; door: sound of the big chapter wipe"""
    music = np.zeros(K.N)
    for i, (n, a) in enumerate(sections):
        x0 = loops[n]; z = sections[i + 1][1] if i + 1 < len(sections) else K.dur + 1; s, e = int(max(0, a - .1) * SR), min(K.N, int((z - .1) * SR)); x = np.tile(x0, (e - s) // len(x0) + 1)[:e - s].copy(); f = int(.35 * SR); x[-f:] *= np.linspace(1, 0, f); x[:300] *= np.linspace(0, 1, 300); music[s:e] += x
    duck = np.ones(K.N)
    for a, d in quiet: duck *= 1 - .9 * gate(t, a, a + d, .12)
    music *= duck * np.clip(t / .05, 0, 1) * np.clip((K.dur - t) / 2, 0, 1)
    for a, kd, _ in C["cuts"][1:]: K.at(K.whoosh(.5 if kd == "wipe" else .35), a - .25, {"wipe": .2, "whoosh": .2}.get(kd, .07)); (K.at(P[door][0](), a - .1, P[door][1] * .5) if kd == "wipe" else None)
    for a, k in C["ev"]: f, g = P[k]; K.at(f(), a, g)
    K.save(sys.argv[3], music, K.fx)
