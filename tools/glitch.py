#!/usr/bin/env python3
"""Find broken frames: short runs where most of the picture is suddenly pure black (a NaN pixel smeared by the glow pass).
Fades also show up, so look at what it lists.   usage: glitch.py video.mp4 ..."""
import subprocess, sys
import numpy as np
for v in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'scale=64:64:flags=area,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    q = (np.frombuffer(raw, np.uint8).reshape(-1, 4096) < 3).mean(1)
    runs, i = [], 1
    while i < len(q):
        if q[i] - q[i - 1] > .25:
            j = next((k for k in range(i + 1, min(i + 16, len(q))) if q[k] < q[i] - .25), None)
            if j: runs.append((i, j - 1)); i = j
        i += 1
    print(v, len(q), 'frames,', 'suspect: ' + ', '.join(f'{a}-{b} ({a / 30:.1f}s)' for a, b in runs) if runs else 'clean')
