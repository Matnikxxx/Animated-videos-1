#!/usr/bin/env python3
"""Sound design for "What if the Sun exploded?" (no narration). Everything is synthesised here.

usage: audio.py out_dir  -> out_dir/mix.wav (44.1 kHz stereo, not yet loudness-normalised)
Times must match T in scene.js.
"""
import sys
import numpy as np, soundfile as sf

SR = 44100
T = dict(boom=7.0, light=26.2, heat=34.5, boil=38.7, blast=46.5, hit=58.0, dark=58.4, end=62.0, END=68.0)
N = int(T["END"] * SR); t = np.arange(N) / SR
rng = np.random.default_rng(11)
out = sys.argv[1]


def filt(x, lo=None, hi=None, order=4):  # FFT band filter for long signals
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if hi: X *= 1 / (1 + (f / hi) ** order)
    if lo: X *= 1 / (1 + (lo / np.maximum(f, 1)) ** order)
    return np.fft.irfft(X, len(x))

def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)
def norm(x): return x / (np.abs(x).max() + 1e-9)
L = np.zeros(N); R = np.zeros(N)
def add(x, at=0.0, g=1.0, pan=0.0):
    i = int(at * SR); j = min(N, i + len(x))
    if i < N: L[i:j] += g * (1 - pan) * x[: j - i]; R[i:j] += g * (1 + pan) * x[: j - i]

calm = 1 - ramp(T["light"], T["light"] + 0.05)          # world before the light arrives
# ---- sea: two decorrelated swells of filtered noise ----
for pan, ph in ((-0.5, 0.0), (0.5, 2.1)):
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * t / 6.5 + ph) ** 2
    add(norm(filt(rng.standard_normal(N), 150, 1800)) * swell * calm, 0, 0.35, pan)
add(norm(filt(rng.standard_normal(N), None, 400)) * calm, 0, 0.25)  # low wash
# ---- gulls ----
for at in (1.2, 3.9, 9.5, 15.8, 20.6):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    f = 1500 + 900 * np.exp(-tt / 0.08) * np.sin(2 * np.pi * 5 * tt) ** 2
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.25) * np.minimum(1, tt / 0.02)
    add(x * 0.6 + 0.3 * filt(x, 1200, 5000), at, 0.08, rng.uniform(-0.7, 0.7))
# ---- calm pad (A major-ish), fades at the flash ----
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
pad = sum(np.sin(2 * np.pi * mid(m) * (1 + d) * t) for m in (57, 64, 69, 73) for d in (-0.002, 0.002))
add(filt(pad, None, 1500) * np.minimum(1, t / 3) * calm * (0.6 + 0.4 * ramp(T["boom"], T["light"])), 0, 0.03)
# ---- countdown: clock ticks synced to the counter's last ten seconds + soft ticks before ----
def tick(f=3000):
    n = int(0.04 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.5 * filt(rng.standard_normal(n), 2000, 8000)) * np.exp(-tt / 0.006)
k = T["boom"]
while k < 22.8: add(tick(2600), k, 0.10); k += 0.5
for i in range(10): add(tick(3400), 22.8 + i * (T["light"] - 22.8) / 10, 0.22)
riser = np.sin(2 * np.pi * np.cumsum(60 + 140 * ramp(T["boom"], T["light"])) / SR)
add(riser * ramp(T["boom"] + 3, T["light"]) ** 2 * calm, 0, 0.12)
# ---- the flash: silence beat, then a huge whoomp, sub boom and ear ring ----
n = int(6 * SR); tt = np.arange(n) / SR
whoomp = filt(rng.standard_normal(n), None, 2500) * np.exp(-tt / 1.2) * np.minimum(1, tt / 0.01)
sub = np.sin(2 * np.pi * (28 + 50 * np.exp(-tt / 0.3)) * tt) * np.exp(-tt / 2.0)
ring = np.sin(2 * np.pi * 3600 * tt) * np.exp(-tt / 3.5) * np.minimum(1, tt / 0.3)
add(norm(whoomp), T["light"], 0.9); add(sub, T["light"], 0.9); add(ring, T["light"], 0.025)
# ---- after the flash: low rumble bed that grows to the end ----
heat = ramp(T["light"], T["blast"]); doom = ramp(T["blast"], T["hit"])
rumble = norm(filt(rng.standard_normal(N), 20, 140)) * (0.25 + 0.4 * heat + 1.0 * doom ** 1.5) * (1 - calm)
add(rumble, 0, 0.6)
# fire crackle as the town heats
cr = (rng.random(N) < 0.0015) * rng.standard_normal(N)
add(norm(filt(cr, 800, 7000)) * ramp(T["heat"] + 2, T["boil"] + 3) * (1 - ramp(T["hit"], T["hit"] + 0.01)), 0, 0.25, 0.3)
# boiling sea: bubbling pops + hiss
bub = np.zeros(N); idx = np.nonzero(rng.random(N) < 0.004 * ramp(T["boil"] - 1, T["boil"] + 3))[0]
for i in idx:
    n = int(0.03 * SR); tt = np.arange(n) / SR; f = rng.uniform(250, 900)
    x = np.sin(2 * np.pi * f * (1 + 2 * tt / 0.03) * tt) * np.exp(-tt / 0.01); j = min(N, i + n); bub[i:j] += x[: j - i]
boilOn = ramp(T["boil"] - 1, T["boil"] + 3) * (1 - ramp(T["hit"], T["hit"] + 0.01))
add(norm(bub) * boilOn, 0, 0.25, -0.3)
add(norm(filt(rng.standard_normal(N), 2500, 9000)) * boilOn * (0.5 + 0.5 * doom), 0, 0.08)
# dark drone (minor) from the heat onwards
drone = sum(np.sin(2 * np.pi * mid(m) * t) for m in (33, 40, 45, 48))
add(filt(drone, None, 600) * ramp(T["heat"], T["heat"] + 4) * (1 - ramp(T["hit"], T["hit"] + 0.01)), 0, 0.05)
# blast approach: rising noise riser into the hit, then hard cut
rz = filt(rng.standard_normal(N), 200, 3000) * doom ** 3 * (1 - ramp(T["hit"], T["hit"] + 0.02))
add(norm(rz), 0, 0.5)
# ---- after the hit: near silence, distant wind + embers, then a soft low tail ----
after = ramp(T["dark"], T["dark"] + 1.0) * (1 - ramp(T["END"] - 1.5, T["END"]))
add(norm(filt(rng.standard_normal(N), 100, 600)) * after * (0.6 + 0.4 * np.sin(2 * np.pi * t / 4) ** 2), 0, 0.12)
em = (rng.random(N) < 0.0008) * rng.standard_normal(N)
add(norm(filt(em, 1500, 8000)) * after, 0, 0.12, 0.2)
n = int(4 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * 36 * tt) * np.exp(-tt / 1.5), T["dark"], 0.5)
# end card: soft bell chord
for m, d in ((57, 0), (64, 0.08), (69, 0.16)):
    n = int(5 * SR); tt = np.arange(n) / SR
    add(sum(np.sin(2 * np.pi * mid(m) * h * tt) / h ** 1.5 for h in (1, 2, 3.01)) * np.exp(-tt / 1.6) * np.minimum(1, tt / 0.01), T["end"] + 0.2 + d, 0.05)

mix = np.stack([L, R], 1); mix *= np.minimum(1, t / 0.5)[:, None] * np.minimum(1, (T["END"] - t) / 1.0)[:, None]
sf.write(f"{out}/mix.wav", mix / (np.abs(mix).max() + 1e-9) * 0.9, SR)
print("ok", T["END"])
