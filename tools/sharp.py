"""Find blurry scenes in a finished video. Two frames a second; each frame is scored by how crisp its sharpest areas are, with the burned-in caption band ignored.
usage: sharp.py video.mp4 [sheet.jpg] [limit=9]     exits 1 and lists the time ranges when any frame is under the limit. Look at the sheet: fog, sky and fades can score low and be fine."""
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
f, sheet, lim = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, float(sys.argv[3]) if len(sys.argv) > 3 else 9
w, h = map(int, subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f], text=True).strip().split(','))
def score(a):  # 95th percentile, over 60 px tiles, of each tile's edge strength at full resolution
    e = np.abs(nd.laplace(a.astype('f4'))); H, W = a.shape[0] // 60 * 60, a.shape[1] // 60 * 60
    return float(np.percentile(np.sqrt((e[:H, :W] ** 2).reshape(H // 60, 60, W // 60, 60).mean((1, 3))), 95))
if __name__ == '__main__':
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'fps=2,format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE); S = []; low = []; n = w * h
    while len(b := p.stdout.read(n)) == n:
        a = np.frombuffer(b, 'u1').reshape(h, w)
        if h > w: a = np.vstack([a[:int(h * .55)], a[int(h * .72):]])
        s = score(a); S.append(s)
        if s < lim: low.append((s, len(S) / 2 - .5, a.copy()))
    print(f'{len(S)} frames, median {np.median(S):.1f}, lowest {min(S):.1f}, under {lim}: {len(low)}'); T = sorted(t for _, t, _ in low); r = []
    for t in T:
        if r and t - r[-1][1] <= .6: r[-1][1] = t
        else: r.append([t, t])
    print('check:', ', '.join(f'{a:.1f}-{b + .5:.1f}s' for a, b in r) or 'nothing')
    if sheet and low:
        M = Image.new('L', (200 * 8, 300 * 2))
        for i, (s, t, a) in enumerate(sorted(low, key=lambda x: x[0])[:16]): m = Image.fromarray(a); m.thumbnail((200, 300)); ImageDraw.Draw(m).text((4, 4), f'{t:.1f}s {s:.1f}', fill=255, stroke_width=2, stroke_fill=0); M.paste(m, (i % 8 * 200, i // 8 * 300))
        M.save(sheet)
    sys.exit(bool(low))
