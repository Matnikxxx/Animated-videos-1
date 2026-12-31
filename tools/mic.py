#!/usr/bin/env python3
"""Make a phone recording sound like a close studio microphone: noise and room echo out, voice tone and level evened out.

usage: mic.py recording.(m4a|mp3|wav|mp4) out.wav     needs ffmpeg; the first run downloads DeepFilterNet (free, offline afterwards)
       mic.py --test                                    checks the chain on a clean voice that was made noisy
It never changes pitch, speed or words. Recordings and results are private: do not commit them.
"""
import os, re, subprocess, sys, tempfile, urllib.request

BIN = os.path.expanduser('~/.cache/deep-filter')
URL = 'https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-unknown-linux-musl'
# rumble out, less boxiness, a little warmth, less harsh S, clearer words, even level
TONE = ('highpass=f=75,equalizer=f=320:t=q:w=1:g=-2.5,equalizer=f=130:t=q:w=.9:g=2,equalizer=f=4200:t=q:w=1:g=2.5,treble=g=2:f=9500,'
        'deesser=i=.35:f=.55,acompressor=threshold=-24dB:ratio=3:attack=8:release=140:makeup=2,acompressor=threshold=-14dB:ratio=4:attack=2:release=60')

def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-y', *a], capture_output=True, text=True, check=True).stderr

def clean(src, out):
    if not os.path.exists(BIN):
        os.makedirs(os.path.dirname(BIN), exist_ok=True); urllib.request.urlretrieve(URL, BIN + '.part'); os.rename(BIN + '.part', BIN); os.chmod(BIN, 0o755)
    with tempfile.TemporaryDirectory() as d:
        ff('-i', src, '-vn', '-ac', '1', '-ar', '48000', '-af', 'loudnorm=I=-20:TP=-3', '-ar', '48000', f'{d}/in.wav')
        subprocess.run([BIN, '-D', '-a', '40', '-o', f'{d}/o', f'{d}/in.wav'], check=True, capture_output=True)
        ff('-i', f'{d}/o/in.wav', '-af', TONE + ',loudnorm=I=-16:TP=-1.5:LRA=9', '-ar', '48000', '-ac', '1', out)

def levels(f):  # loudness in LUFS and the level of the quietest tenth of the file in dB
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32); w = x[:len(x) // 2400 * 2400].reshape(-1, 2400); r = 20 * np.log10(np.sqrt((w ** 2).mean(1)) + 1e-6)
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ff('-i', f, '-af', 'ebur128', '-f', 'null', '-'))[-1]), float(np.percentile(r, 10)), float(np.percentile(r, 90))

def report(a, b):
    for n, f in (('before', a), ('after', b)): l, q, v = levels(f); print(f'{n}: {l:.1f} LUFS, voice {v - q:.0f} dB above the background')

if __name__ == '__main__':
    if sys.argv[1] == '--test':
        with tempfile.TemporaryDirectory() as d:
            src = sys.argv[2]  # any clean speech file
            ff('-i', src, '-f', 'lavfi', '-i', 'anoisesrc=color=pink:amplitude=.035', '-filter_complex', '[0]aresample=48000,highpass=250,lowpass=6500,volume=.5,aecho=.8:.6:23|37|61:.35|.25|.18[v];[v][1]amix=duration=first:normalize=0', '-ac', '1', f'{d}/bad.wav')
            clean(f'{d}/bad.wav', f'{d}/good.wav'); report(f'{d}/bad.wav', f'{d}/good.wav')
            a, b = levels(f'{d}/bad.wav'), levels(f'{d}/good.wav'); assert b[2] - b[1] > a[2] - a[1] + 10 and -18 < b[0] < -14, 'the cleaner did not help'
            if len(sys.argv) > 3: [os.replace(f'{d}/{n}.wav', f'{sys.argv[3]}/{n}.wav') for n in ('bad', 'good')]
            print('ok')
    else: clean(*sys.argv[1:3]); report(*sys.argv[1:3])
