#!/usr/bin/env python3
"""Score and effects for the Gabriel film: felt piano over a low pulse, a colder string bed for the boys who went before, a restrained lift for the question.
usage: audio.py timing.json cues.json out_dir"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../_shared"))
from film_audio import *
T = json.load(open(sys.argv[1]))
def felt(m, d=2.2): q = tt(d); f = mid(m); return filt(sum(a * S(f * r, q) * np.exp(-q * (1.1 + r * .7)) for r, a in ((1, 1), (2.001, .42), (3.003, .16), (4.01, .06))), None, 2600) * np.minimum(1, q / .006) * np.clip((d - q) / .2, 0, 1) + .05 * np.pad(filt(K.noise(.05), 200, 1500) * np.exp(-tt(.05) / .01), (0, len(q) - len(tt(.05))))
def strings(m, d): q = tt(d); f = mid(m); return filt(sum(np.sign(S(f * r * 1, q + .0006 * np.sin(5 * q + r * 9))) for r in (.996, 1, 1.004)), 90, 900) * env(q, d, .9, .9) * .33
def sub(m, d): q = tt(d); return np.sin(TAU * mid(m) * q) * env(q, d, .02, .3)
def pulse(m): q = tt(.28); return filt(np.sign(S(mid(m), q)), 50, 420) * np.exp(-q / .09)
def theme(bpm, ch, mel, n=8, pad=.07, pul=.16, arp=.13):
    B = Bars(bpm, n); b = B.b
    for k in range(n):
        c = ch[k % len(ch)]; a = k * B.bar; B.put(sub(c[0], B.bar), a, .34); [B.put(strings(m, B.bar + .8), a, pad) for m in c[1:]]
        if pul: [B.put(pulse(c[0] + 12), a + i * b / 2, pul * (1 if i % 4 == 0 else .55)) for i in range(8)]
        if arp: [B.put(felt(c[1 + i % 3] + 12 * (i // 3 % 2)), a + i * b, arp) for i in range(4)]
    for m, s, d in mel: B.put(felt(m, 3), s * b, d)
    return B.done()
Am = [(33, 57, 60, 64), (29, 57, 60, 65), (36, 55, 60, 64), (31, 55, 59, 62)]; Dm = [(38, 57, 62, 65), (34, 58, 62, 65), (31, 55, 58, 62), (33, 57, 61, 64)]; Em = [(28, 55, 59, 64), (36, 55, 60, 64), (31, 55, 59, 62), (38, 54, 57, 62)]
open_ = theme(84, Am, [(76, 0, .2), (72, 3, .16), (77, 4, .2), (72, 8, .18), (71, 12, .18), (76, 16, .2), (81, 19, .2), (79, 24, .2), (74, 28, .18)], arp=0)
facts = theme(96, Em, [(83, 2, .12), (79, 6, .12), (78, 14, .12), (83, 18, .12), (86, 26, .12)], pul=.2, pad=.05)
cold = theme(66, Dm, [(77, 0, .22), (76, 2, .18), (74, 4, .2), (70, 8, .18), (69, 12, .2), (77, 16, .22), (81, 18, .2), (79, 24, .18), (73, 28, .18)], pul=0, arp=.07, pad=.09)
lift = theme(88, [(36, 55, 60, 64), (31, 55, 59, 62), (33, 57, 60, 64), (29, 57, 60, 65)], [(79, 0, .2), (76, 2, .18), (74, 4, .18), (72, 8, .2), (76, 12, .18), (84, 16, .2), (83, 20, .18), (81, 24, .18)], pul=.12)
q = [(v[0] - .2, v[1] + .3) for v in T["clips"].values()]
q += [(L(1) - .1, 1.1), (L(37) - .15, 1.2), (L(42) - .1, 1.0), (L(49) - .1, 2.4), (L(113) - .15, 1.6), (L(140) - .1, 1.2), (L(154) - .1, 1.2), (L(157) - .2, 2.2)]
word = lambda k, w: next(x["s"] for x in T["words"] if x["line"] == k and x["w"].strip("“\"(").lower().startswith(w.lower())); C["ev"] = []
E = lambda k, w, s: C["ev"].append((word(k, w) if w else L(k), s))
for k, w, s in ((1, None, "low"), (6, None, "tick"), (8, None, "swish"), (9, None, "low"), (13, None, "tick"), (14, None, "tick"), (15, None, "tick"), (17, None, "hit"), (19, None, "count"), (22, None, "stamp"), (25, None, "thud"), (27, None, "paper"), (32, None, "paper"), (34, None, "tick"), (35, None, "tick"), (36, None, "tick"), (37, None, "thud"), (38, None, "type"), (39, None, "low"), (43, "youngest", "hit"), (48, None, "clock"), (49, None, "low"), (56, None, "tick"), (58, None, "stamp"), (59, "door", "hit"), (62, None, "scratch"), (65, None, "hit"), (68, None, "type"), (74, None, "low"), (78, None, "hit"), (84, None, "tick"), (85, None, "tick"), (89, "twice", "thud"), (91, None, "swish"), (92, None, "swish"), (93, None, "swish"), (98, None, "hit"), (101, None, "low"), (107, "forty", "hit"), (111, None, "tick"), (113, None, "hit"), (115, "first", "tick"), (115, "stay", "hit"), (118, "relegation", "low"), (126, None, "swish"), (130, None, "swish"), (135, None, "thud"), (136, None, "thud"), (137, None, "thud"), (138, None, "thud"), (139, None, "thud"), (140, None, "low"), (142, None, "hit"), (145, None, "hit"), (148, None, "hit"), (151, "twenty", "tick"), (152, "three", "hit"), (155, None, "buzz"), (156, None, "crowd"), (157, None, "low")): E(k, w, s)
C["cuts"] = C["cuts"][:1]
mix(dict(open=open_, facts=facts, cold=cold, lift=lift), [("open", 0), ("facts", L(17)), ("cold", L(41)), ("facts", L(54)), ("cold", L(74)), ("lift", L(95)), ("cold", L(97)), ("lift", L(106)), ("facts", L(116)), ("open", L(124)), ("facts", L(141)), ("open", L(150))], q, "low")
