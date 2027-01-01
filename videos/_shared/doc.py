"""Engine for the real-photo documentaries: photos, clips, cut-outs, type and boards on a 1920x1080 canvas, one frame at a time (OpenCV, no browser).
A film imports this, sets `init(...)`, adds shots with sh(line, word, fn) and calls main()."""
import json, math, os, re, subprocess, sys, unicodedata
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 30
cv2.setNumThreads(1)
C = {}  # paths and timing, set by init()
def init(photos, clips, fonts, timing, accent='#e8402a'):
    C.update(ph=photos, cl=clips, fo=fonts, T=json.load(open(timing)), acc=accent)
nz = lambda s: re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()))
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
out = lambda x: 1 - (1 - clamp(x)) ** 3
io = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))
lerp = lambda a, b, k: a + (b - a) * k
def bgr(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (4, 2, 0))
def Wt(l, w, n=0):
    L = [x for x in C['T']['words'] if x['line'] == l]; h = [x for x in L if nz(x['w']) == nz(w)] or [x for x in L if nz(x['w']).startswith(nz(w))]
    if len(h) <= n: raise SystemExit(f'no word {w!r} in line {l}: ' + ' '.join(x['w'] for x in L))
    return h[n]['s']
# ---------- pictures
GR = dict(none=None, film=(1.08, .90, (1.0, 1.0, 1.0), -4), cold=(1.12, .62, (1.07, 1.0, .93), -14), warm=(1.08, .95, (.93, 1.0, 1.05), -2), dark=(1.05, .5, (1.05, 1.0, .96), -60), bw=(1.18, 0., (1, 1, 1), -10), red=(1.15, .0, (.55, .6, 1.12), -30))
def grade(a, g):
    if not GR[g]: return a
    con, sat, t, br = GR[g]; b = a.astype(np.float32); m = b @ np.array([.114, .587, .299], np.float32); b = m[..., None] + (b - m[..., None]) * sat; b = (b - 128) * con + 128 + br; b *= np.array(t, np.float32); return np.clip(b, 0, 255).astype(np.uint8)
_ph = {}
def photo(k, w=2300, g='film', crop=None):
    key = (k, w, g, crop)
    if key not in _ph:
        if len(_ph) > 14: _ph.pop(next(iter(_ph)))
        a = cv2.imread(f"{C['ph']}/{k}.jpg")
        if a is None: raise SystemExit('missing photo ' + k)
        if crop: h, v = a.shape[:2]; a = a[int(crop[1] * h):int(crop[3] * h), int(crop[0] * v):int(crop[2] * v)]
        s = max(w / a.shape[1], w * .5625 / a.shape[0]); a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4); _ph[key] = grade(a, g)
    return _ph[key]
_v = {}
def clip(k, t, g='none'):
    if k not in _v:
        if len(_v) > 5: _v.pop(next(iter(_v)))[0].release()
        c = cv2.VideoCapture(f"{C['cl']}/{k}.mp4"); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT))
        if not n: raise SystemExit('missing clip ' + k)
        _v[k] = [c, -1, None, n]
    r = _v[k]; f = int(clamp(round(t * FPS), 0, r[3] - 2))
    if f != r[1]:
        if f < r[1] or f > r[1] + 40: r[0].set(cv2.CAP_PROP_POS_FRAMES, f); r[1] = f - 1
        while r[1] < f:
            ok, a = r[0].read(); r[1] += 1
            if ok: r[2] = a
    return grade(r[2], g) if GR[g] else r[2]
def shake(t, a=2.2): return a * (math.sin(t * 1.7) + .6 * math.sin(t * 3.1 + 1)), a * (math.sin(t * 1.3 + 2) + .5 * math.sin(t * 2.7))
def put(im, a, x, y, w, h, z=1., cx=.5, cy=.5, t=0., wob=0.):
    """draw picture a so that it covers the box x,y,w,h, zoomed by z around the point cx,cy"""
    ah, aw = a.shape[:2]; s = max(w / aw, h / ah) * z; dx, dy = shake(t, wob) if wob else (0, 0)
    ox = clamp(w / 2 - cx * aw * s + dx, w - aw * s, 0); oy = clamp(h / 2 - cy * ah * s + dy, h - ah * s, 0)
    r = cv2.warpAffine(a, np.float32([[s, 0, ox], [0, s, oy]]), (int(w), int(h)), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    paste(im, r, x, y); return im
def paste(im, r, x, y):
    x, y = int(round(x)), int(round(y)); h, w = r.shape[:2]; a, b, c, d = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if c > a and d > b: im[b:d, a:c] = r[b - y:d - y, a - x:c - x]
def over(im, r, x, y, al=1.):
    """RGBA layer (straight alpha) over the canvas"""
    x, y = int(round(x)), int(round(y)); h, w = r.shape[:2]; a, b, c, d = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if c <= a or d <= b or al <= .004: return
    s = r[b - y:d - y, a - x:c - x]; m = cv2.merge([s[..., 3]] * 3).astype(np.float32) * (al / 255); D = im[b:d, a:c]; D[:] = (D * (1 - m) + s[..., :3] * m + .5).astype(np.uint8)
_cut = {}
def cutout(k, h, g='film'):
    if (k, h, g) not in _cut:
        a = cv2.imread(f"{C['ph']}/{k}.cut.png", cv2.IMREAD_UNCHANGED); s = h / a.shape[0]; a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); a[..., :3] = grade(a[..., :3], g); _cut[(k, h, g)] = a
    return _cut[(k, h, g)]
# ---------- grounds, boxes, lines
_bg = {}
def ground(c='#101214', lift=14):
    if c not in _bg:
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.clip(1 - np.hypot((x - W * .5) / W, (y - H * .42) / H) * 1.25, 0, 1); a = np.array(bgr(c), np.float32) + r[..., None] * lift + np.random.default_rng(1).normal(0, 1.1, (H, W, 1)); _bg[c] = np.clip(a, 0, 255).astype(np.uint8)
    return _bg[c].copy()
def dim(im, k): cv2.convertScaleAbs(im, im, 1 - k)
def rect(im, x, y, w, h, col, al=1.):
    a, b, c, d = [int(round(v)) for v in (max(0, x), max(0, y), min(W, x + w), min(H, y + h))]
    if c <= a or d <= b or al <= 0: return
    if al >= 1: im[b:d, a:c] = bgr(col)
    else: D = im[b:d, a:c]; D[:] = cv2.addWeighted(D, 1 - al, np.full_like(D, bgr(col)), al, 0)
def line(im, x0, y0, x1, y1, col, w=4): cv2.line(im, (int(x0 * 16), int(y0 * 16)), (int(x1 * 16), int(y1 * 16)), bgr(col), w, cv2.LINE_AA, 4)
def dot(im, x, y, r, col, fill=-1): cv2.circle(im, (int(x * 16), int(y * 16)), int(r * 16), bgr(col), fill, cv2.LINE_AA, 4)
def shadow(im, x, y, w, h, k=.45, s=34):
    a, b, c, d = int(max(0, x - s * 2)), int(max(0, y - s)), int(min(W, x + w + s * 2)), int(min(H, y + h + s * 3)); m = np.zeros((d - b, c - a), np.float32); m[int(y + s * .7) - b:int(y + h + s * .7) - b, int(x) - a:int(x + w) - a] = k; m = cv2.GaussianBlur(cv2.resize(m, None, fx=.25, fy=.25), (0, 0), s / 5); m = cv2.resize(m, (c - a, d - b)); D = im[b:d, a:c]; D[:] = (D * (1 - m[..., None])).astype(np.uint8)
# ---------- type
_f, _t = {}, {}
def font(n, px):
    if (n, px) not in _f: _f[(n, px)] = ImageFont.truetype(f"{C['fo']}/{n}.ttf", px)
    return _f[(n, px)]
def layer(s, px, f, col, track=0, glow=0):
    k = (s, px, f, col, track, glow)
    if k not in _t:
        if len(_t) > 600: _t.clear()
        F = font(f, px); L = s.split('\n'); lh = int(px * (1.04 if f == 'head' else 1.2)); w = int(max(sum(F.getlength(c) + track for c in l) if track else F.getlength(l) for l in L)) + 8; p = 4 + glow * 3; im = Image.new('L', (w + 2 * p, lh * len(L) + int(px * .35) + 2 * p)); d = ImageDraw.Draw(im)
        for i, l in enumerate(L):
            if track:
                x = p
                for c in l: d.text((x, p + i * lh), c, 255, F); x += F.getlength(c) + track
            else: d.text((p, p + i * lh), l, 255, F)
        a = np.asarray(im); r = np.zeros(a.shape + (4,), np.uint8); r[..., :3] = bgr(col); r[..., 3] = a
        if glow: g = cv2.GaussianBlur(a, (0, 0), glow).astype(np.float32) * .85; A = a.astype(np.float32) / 255; B = np.clip(g, 0, 255) / 255; O = A + B * (1 - A); r[..., :3] = (r[..., :3] * (A / np.maximum(O, 1e-4))[..., None]).astype(np.uint8); r[..., 3] = (O * 255).astype(np.uint8)
        _t[k] = (r, w - 8, p)
    return _t[k]
def tw(s, px, f='head', track=0): return layer(s, px, f, '#ffffff', track)[1]
def text(im, s, x, y, px, f='head', col='#ffffff', al=1., an='l', track=0, glow=0):
    r, w, p = layer(s, px, f, col, track, glow); over(im, r, x - p - (0 if an == 'l' else w / 2 if an == 'c' else w), y - p, al); return w
def rise(im, s, x, y, px, u, **k):
    """a line of type that comes up into place"""
    if u > 0: q = out(u / .35); text(im, s, x, y + (1 - q) * px * .35, px, al=q * k.pop('al', 1.), **k)
def say(im, s, x, y, px, times, f='serif-normal', col='#ffffff', wmax=1200, lh=1.14, hot=(), hotc=None, t=0., an='l'):
    """a quote that appears word by word: times = seconds for each word, or (start, step)"""
    ws = s.split(' '); sp = tw('a a', px, f) - tw('aa', px, f); L = [[]]; x0 = 0
    for i, w in enumerate(ws):
        n = tw(w, px, f)
        if x0 + n > wmax and L[-1]: L.append([]); x0 = 0
        L[-1].append((i, w, x0, n)); x0 += n + sp
    for j, l in enumerate(L):
        off = -(l[-1][2] + l[-1][3]) / 2 if an == 'c' else 0
        for i, w, dx, n in l:
            a = times[i] if isinstance(times, list) else times[0] + i * times[1]
            if t >= a: text(im, w, x + dx + off, y + j * px * lh, px, f, (hotc or C['acc']) if nz(w) in hot else col, out((t - a) / .18))
    return len(L) * px * lh
def tag(im, a, b='', u=1., x=96, y=846, dark=True):
    """name tag: who or where we are looking at"""
    if u <= 0: return
    q = out(u / .4); fg, bg = ('#ffffff', '#0d0f11') if dark else ('#14171a', '#ffffff'); w = max(tw(a, 34, 'text'), tw(b, 25, 'body') if b else 0) + 46; h = 92 if b else 58
    rect(im, x, y, w * q, h, bg, .82); rect(im, x, y, 6, h, C['acc'])
    if q > .55: k = (q - .55) / .45; text(im, a, x + 26, y + 7, 34, 'text', fg, k); b and text(im, b, x + 26, y + 51, 25, 'body', fg, k * .82)
# ---------- shots
SH, EV = [], []
def sh(l, w, f, d=0., name=''):
    t = l if isinstance(l, float) else (Wt(l, *(w if isinstance(w, tuple) else (w,))) if w else C['T']['lines'][l]['s']) - .07
    SH.append(dict(t=max(0, t + d), f=f, name=name or str(l)))
def ev(t, k): EV.append((round(t, 2), k))
y_, x_ = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (np.clip(1.06 - np.hypot((x_ / W - .5) * 1.05, (y_ / H - .5) * .95) ** 2.2 * .75, .45, 1) * 255).astype(np.uint8); VIG = cv2.merge([VIG] * 3)
rg = np.random.default_rng(7); GRAIN = [cv2.merge([cv2.GaussianBlur(rg.normal(0, 7.5, (H, W)).astype(np.float32), (0, 0), .7)] * 3) for _ in range(5)]; GP = [np.clip(g, 0, 20).astype(np.uint8) for g in GRAIN]; GN = [np.clip(-g, 0, 20).astype(np.uint8) for g in GRAIN]
CAP = []
def captions(limit=40):
    ws = sorted(C['T']['words'] + C['T'].get('clipwords', []), key=lambda w: w['s']); cu = []
    for w in ws:
        c = cu[-1] if cu else None
        if c and c['line'] == w['line'] and len(c['s']) + 1 + len(w['w']) <= limit and c['s'].rstrip('"”')[-1] not in '.?!' and not (c['s'][-1] == ',' and len(c['s']) > 22): c['s'] += ' ' + w['w']; c['b'] = w['e']
        else: cu.append(dict(line=w['line'], s=w['w'], a=w['s'], b=w['e']))
    for i, c in enumerate(cu): c['b'] = min(c['b'] + .35, cu[i + 1]['a']) if i + 1 < len(cu) else c['b'] + .5
    CAP[:] = cu
def frame(t):
    i = max(j for j, s in enumerate(SH) if s['t'] <= t + 1e-6); s = SH[i]; e = SH[i + 1]['t'] if i + 1 < len(SH) else C['T']['duration'] + C.get('tail', 2.); u = t - s['t']
    im = np.zeros((H, W, 3), np.uint8); r = s['f'](im, u, max(.1, e - s['t']), t); im = im if r is None else r
    im = cv2.multiply(im, VIG, scale=1 / 255) if im.mean() < 150 else im
    n = int(t * FPS) % 5; im = cv2.subtract(cv2.add(im, GP[n]), GN[n])
    for c in [c for c in CAP if c['a'] - .02 <= t < c['b']][-1:]:  # never two at once
            w = tw(c['s'], 44, 'text'); rect(im, W / 2 - w / 2 - 26, 972, w + 52, 66, '#0b0c0e', .80); text(im, c['s'], W / 2, 976, 44, 'text', '#ffffff', 1, 'c')
    left = C['T']['duration'] + C.get('tail', 2.) - t
    if left < .8: dim(im, 1 - clamp(left / .8))
    return im
def check(minlen=.55, maxlen=6.5):
    SH.sort(key=lambda s: s['t'])
    for a, b in zip(SH, SH[1:]):
        d = b['t'] - a['t']
        if d < minlen or d > maxlen: print(f"shot {a['name']} at {a['t']:.1f}: {d:.1f} s")
def end(): return C['T']['duration'] + C.get('tail', 2.)
def main():
    check(); captions(); a = sys.argv[1:]
    if a[0] == 'board':  # film.py board out.jpg [from to]: the middle of every shot
        A, B = (int(a[2]), int(a[3])) if len(a) > 2 else (0, len(SH)); T = []
        for i in range(A, min(B, len(SH))):
            e = SH[i + 1]['t'] if i + 1 < len(SH) else end(); t = lerp(SH[i]['t'], e, .72); f = cv2.resize(frame(t), (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(f, f'{i} {SH[i]["name"]} {t:.1f}', (6, 20), 0, .55, (0, 255, 255), 1, cv2.LINE_AA); T.append(f)
        while len(T) % 5: T.append(np.zeros((270, 480, 3), np.uint8))
        cv2.imwrite(a[1], np.vstack([np.hstack(T[i:i + 5]) for i in range(0, len(T), 5)]))
    elif a[0] == 'still': cv2.imwrite(a[1], frame(float(a[2])))
    elif a[0] == 'cues': json.dump(dict(cuts=[round(s['t'], 2) for s in SH], ev=sorted(EV), end=round(end(), 2)), open(a[1], 'w'))
    else:  # film.py render out.mp4 part parts
        n = int(end() * FPS); k, m = int(a[2]), int(a[3]); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-threads', '1', '-pix_fmt', 'yuv420p', a[1]], stdin=subprocess.PIPE)
        for f in range(n * k // m, n * (k + 1) // m): p.stdin.write(frame(f / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
