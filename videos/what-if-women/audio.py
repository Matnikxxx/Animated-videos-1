#!/usr/bin/env python3
"""Sound design for "What if every woman on Earth disappeared?" (no narration). Everything is synthesised here.

usage: audio.py out_dir  -> out_dir/mix.wav (44.1 kHz stereo, not yet loudness-normalised)
Times must match S in scene.js.
"""
import sys
import numpy as np, soundfile as sf

SR = 44100
S = dict(crowd=0, vanish=10.5, hospital=19, nursery=30, school=41, port=52, kitchen=63, lab=75, ruins=87, snow=99, out=113, end=119, END=127)
N = int(S["END"] * SR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
out = sys.argv[1]


def filt(x, lo=None, hi=None, order=4):  # FFT band filter
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X *= 1 / (1 + (f / hi) ** order)
    if lo: X *= 1 / (1 + (lo / np.maximum(f, 1)) ** order)
    return np.fft.irfft(X, len(x))

def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def seg(a, b, f=0.3): return ramp(a, a + f) * (1 - ramp(b - f, b))  # gate for one scene
L = np.zeros(N); R = np.zeros(N)
def add(x, at=0.0, g=1.0, pan=0.0):
    i = int(at * SR); j = min(N, i + len(x))
    if i < N: L[i:j] += g * (1 - pan) * x[: j - i]; R[i:j] += g * (1 + pan) * x[: j - i]
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
noise = lambda: rng.standard_normal(N)
def tone(f, dur, decay, h=(1, 2, 3.01), att=0.005):
    n = int(dur * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * k * tt) / k ** 1.4 for k in h) * np.exp(-tt / decay) * np.minimum(1, tt / att)
def click(f=2500, dur=0.03, d=0.005):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.4 * filt(rng.standard_normal(n), 1500, 7000)) * np.exp(-tt / d)

# ---- 1. crowd at night: murmur + cheers, cut to near silence at the vanishing ----
crowdOn = np.minimum(1, t / 1.0) * (1 - ramp(S["vanish"] + 0.2, S["vanish"] + 1.3))
for pan in (-0.6, 0.6):
    mur = filt(noise(), 250, 2500) * (0.7 + 0.3 * filt(np.abs(noise()), None, 4))
    add(norm(mur) * crowdOn, 0, 0.22, pan)
for at in (1.5, 4.2, 7.8):  # swelling cheers
    n = int(2.5 * SR); tt = np.arange(n) / SR
    add(norm(filt(rng.standard_normal(n), 600, 4000)) * np.sin(np.pi * tt / 2.5) ** 2, at, 0.18, rng.uniform(-0.4, 0.4))
add(norm(filt(noise(), 40, 120)) * (0.5 + 0.5 * (np.sin(2 * np.pi * 2.0 * t) > 0.6)) * crowdOn, 0, 0.12)  # distant bass thump
# vanishing: whoosh up + crystalline shimmer, then empty air
n = int(1.4 * SR); tt = np.arange(n) / SR
add(norm(filt(rng.standard_normal(n), 800, 9000)) * (tt / 1.4) ** 2, S["vanish"] - 1.2, 0.35)
for k, m in enumerate((84, 88, 91, 96, 100, 103)):
    add(tone(mid(m), 4, 1.3, h=(1,)), S["vanish"] + 0.05 * k, 0.05, (-1) ** k * 0.5)
add(tone(45, 4, 1.8, h=(1, 2)), S["vanish"], 0.35)
empty = seg(S["vanish"] + 0.8, S["hospital"])
add(norm(filt(noise(), 80, 500)) * empty, 0, 0.12)

# ---- music: soft piano Am-F-C-G from the hospital to the snow ----
music = ramp(S["hospital"] - 1, S["hospital"] + 3) * (1 - ramp(S["out"] - 1, S["out"] + 1.5))
chords = [(57, 60, 64), (53, 57, 60), (48, 55, 60), (55, 59, 62)]
beat = 0.75; k = 0; x = S["hospital"]
pno = np.zeros(N)
while x < S["out"]:
    ch = chords[(k // 8) % 4]; nt = ch[[0, 1, 2, 1, 2, 1, 2, 1][k % 8]] + 12
    p = tone(mid(nt), 2.5, 0.9); i = int(x * SR); j = min(N, i + len(p)); pno[i:j] += p[: j - i]
    if k % 8 == 0:
        b = tone(mid(ch[0] - 12), 5, 2.0); j = min(N, i + len(b)); pno[i:j] += 0.8 * b[: j - i]
    k += 1; x += beat
add(filt(pno, None, 3000) * music, 0, 0.05)
pad = sum(np.sin(2 * np.pi * mid(m) * (1 + d) * t) for m in (45, 52, 57) for d in (-0.002, 0.002))
add(filt(pad, None, 900) * music, 0, 0.018)

# ---- 2. hospital: alarm beeps in sync with the red lights + flat-line monitor ----
hosp = seg(S["hospital"], S["nursery"])
k = S["hospital"] + 0.2
while k < S["nursery"] - 0.3:
    add(tone(880, 0.25, 0.08, h=(1, 3)), k, 0.10, 0.4); add(tone(660, 0.25, 0.08, h=(1, 3)), k + 0.3, 0.10, 0.4); k += 1.26
mon = np.sin(2 * np.pi * 1000 * t) * ramp(S["hospital"] + 5, S["hospital"] + 5.1) * hosp
add(mon, 0, 0.015, -0.5)
add(norm(filt(noise(), 100, 1200)) * hosp, 0, 0.08)
for at in (S["hospital"] + 2.0, S["hospital"] + 7.5):  # a door swings, a trolley rattles
    n = int(0.8 * SR); tt = np.arange(n) / SR
    add(filt(rng.standard_normal(n), 300, 3000) * np.exp(-tt / 0.15) * (1 + np.sin(2 * np.pi * 30 * tt)), at, 0.12, -0.3)

# ---- 3. nursery: music box + one baby's soft cry ----
nur = seg(S["nursery"], S["school"])
mb = np.zeros(N); x = S["nursery"] + 0.5
for nt in (76, 79, 84, 83, 79, 76, 74, 76, 79, 72, 74, 76, 79, 84, 83, 81):
    p = tone(mid(nt), 2, 0.6, h=(1, 4.1, 6.3)); i = int(x * SR); j = min(N, i + len(p)); mb[i:j] += p[: j - i]; x += 0.62
add(mb * nur, 0, 0.06)
n = int(1.6 * SR); tt = np.arange(n) / SR
f0 = 420 + 120 * np.sin(np.pi * tt / 1.6) - 60 * tt
cry = (np.sin(2 * np.pi * np.cumsum(f0) / SR) + 0.5 * np.sin(4 * np.pi * np.cumsum(f0) / SR) + 0.3 * np.sin(6 * np.pi * np.cumsum(f0) / SR)) * np.sin(np.pi * tt / 1.6) ** 0.5 * (1 + 0.2 * np.sin(2 * np.pi * 6 * tt))
for at in (S["nursery"] + 6.5, S["nursery"] + 8.4):
    add(filt(cry, 300, 3500), at, 0.04, -0.2)
add(norm(filt(noise(), 60, 400)) * nur, 0, 0.06)

# ---- 4. classroom: wall clock tick + distant birds through the window ----
sch = seg(S["school"], S["port"])
k = S["school"] + 0.3
while k < S["port"] - 0.3: add(click(1800, 0.03, 0.004), k, 0.09, 0.5); k += 1.0
for at in np.arange(S["school"] + 1.0, S["port"] - 1, 1.9):
    m = int(0.18 * SR); tt = np.arange(m) / SR
    add(np.sin(2 * np.pi * np.cumsum(3200 + 900 * np.sin(2 * np.pi * 18 * tt)) / SR) * np.sin(np.pi * tt / 0.18), at + rng.uniform(0, 0.6), 0.02, 0.7)
add(norm(filt(noise(), 200, 2000)) * sch, 0, 0.04)

# ---- 5. port: wind, water, gulls, a crane creak ----
prt = seg(S["port"], S["kitchen"])
for pan in (-0.5, 0.5):
    add(norm(filt(noise(), 100, 900)) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 5 + pan) ** 2) * prt, 0, 0.16, pan)
for at in (S["port"] + 1.0, S["port"] + 4.6, S["port"] + 8.2):
    m = int(0.9 * SR); tt = np.arange(m) / SR
    f = 1500 + 900 * np.exp(-tt / 0.08) * np.sin(2 * np.pi * 5 * tt) ** 2
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.25) * np.minimum(1, tt / 0.02), at, 0.05, rng.uniform(-0.7, 0.7))
m = int(2.2 * SR); tt = np.arange(m) / SR
creak = np.sin(2 * np.pi * np.cumsum(180 + 60 * np.sin(2 * np.pi * 0.6 * tt)) / SR) * (np.sin(2 * np.pi * 23 * tt) > 0.2) * np.sin(np.pi * tt / 2.2)
add(filt(creak, 120, 2000), S["port"] + 6.0, 0.06, 0.3)

# ---- 6. kitchen: clock, tap drip, fridge hum ----
kit = seg(S["kitchen"], S["lab"])
k = S["kitchen"] + 0.2
while k < S["lab"] - 0.3: add(click(2200, 0.03, 0.004), k, 0.07, -0.5); k += 1.0
k = S["kitchen"] + 0.9
while k < S["lab"] - 0.5:
    m = int(0.12 * SR); tt = np.arange(m) / SR
    add(np.sin(2 * np.pi * (900 + 1400 * tt / 0.12) * tt) * np.exp(-tt / 0.02), k, 0.08, 0.4); k += 2.3
add(sum(np.sin(2 * np.pi * f * t) for f in (60, 120, 180)) * kit, 0, 0.012)
# the counter filling up: soft rising whoosh
n = int(3.6 * SR); tt = np.arange(n) / SR
add(norm(filt(rng.standard_normal(n), 300, 3000)) * (tt / 3.6) ** 2 * (1 - (tt > 3.55)), S["kitchen"] + 0.4, 0.12)

# ---- 7. lab: hum, bubbling tanks, beeps, then the fail buzzer ----
lab = seg(S["lab"], S["ruins"])
add(filt(sum(np.sin(2 * np.pi * f * t) for f in (50, 100, 150, 200)), None, 400) * lab, 0, 0.02)
bub = np.zeros(N); idx = np.nonzero(rng.random(N) < 0.0015 * lab)[0]
for i in idx:
    m = int(0.03 * SR); tt = np.arange(m) / SR; f = rng.uniform(300, 900)
    x = np.sin(2 * np.pi * f * (1 + 2 * tt / 0.03) * tt) * np.exp(-tt / 0.01); j = min(N, i + m); bub[i:j] += x[: j - i]
add(norm(bub), 0, 0.10, -0.3)
for k in np.arange(S["lab"] + 0.5, 81.0, 0.8): add(tone(1600, 0.1, 0.03, h=(1,)), k, 0.04, 0.3)
FAIL = 81.2
for d in (0, 0.55, 1.1):
    m = int(0.45 * SR); tt = np.arange(m) / SR
    add(filt(np.sign(np.sin(2 * np.pi * 110 * tt)), None, 1500) * np.minimum(1, tt / 0.01) * np.minimum(1, (0.45 - tt) / 0.02), FAIL + d, 0.10)
add(tone(41, 5, 2.2, h=(1, 2)), FAIL, 0.3)

# ---- 8. ruined city: fire crackle, wind, crows ----
ruin = seg(S["ruins"], S["snow"])
cr = (rng.random(N) < 0.002) * rng.standard_normal(N)
add(norm(filt(cr, 800, 7000)) * ruin, 0, 0.22, 0.2)
add(norm(filt(noise(), 60, 500)) * ruin, 0, 0.10)
for at in (S["ruins"] + 3.0, S["ruins"] + 3.4, S["ruins"] + 9.5):
    m = int(0.35 * SR); tt = np.arange(m) / SR
    add(filt(np.sign(np.sin(2 * np.pi * np.cumsum(500 - 200 * tt) / SR)) * np.sin(np.pi * tt / 0.35), 400, 2500), at, 0.025, -0.6)
# time-jump whooshes on the big year jumps
for at in (S["ruins"] + 0.5, S["ruins"] + 8.2, S["snow"] + 0.3, S["snow"] + 4.2):
    n = int(1.0 * SR); tt = np.arange(n) / SR
    add(norm(filt(rng.standard_normal(n), 400, 5000)) * np.sin(np.pi * tt / 1.0) ** 3, at - 0.5, 0.18)

# ---- 9. snow: cold wind, lantern hiss, then silence when it goes out ----
snw = seg(S["snow"], S["out"] + 2.0)
for pan in (-0.6, 0.6):
    add(norm(filt(noise(), 200, 1500)) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 7 + pan) ** 2) * snw, 0, 0.14, pan)
add(norm(filt(noise(), 2000, 6000)) * seg(S["snow"], S["out"] + 1.0), 0, 0.01, 0.3)
add(tone(mid(45), 7, 3.0), S["out"] + 0.6, 0.08)  # last low note as the lantern dies

# ---- end card: soft bell chord ----
for m, d in ((57, 0), (64, 0.1), (69, 0.2), (72, 0.3)):
    add(tone(mid(m), 6, 1.8), S["end"] + 0.2 + d, 0.05)

mix = np.stack([L, R], 1); mix *= np.minimum(1, t / 0.3)[:, None] * np.minimum(1, (S["END"] - t) / 1.5)[:, None]
sf.write(f"{out}/mix.wav", mix / (np.abs(mix).max() + 1e-9) * 0.9, SR)
print("ok", S["END"])
