"""Sculpts the heart (whole and cut open) and a glass body as distance fields, then meshes them. usage: sculpt.py <out dir>
Each .bin holds float32 position(3) normal(3) colour(3) squeeze-ventricles(3) squeeze-atria(3) spark(1) per vertex, then uint32 indices; sizes go in meshes.json."""
import sys, json, numpy as np
from skimage.measure import marching_cubes
from scipy import ndimage as nd
O = sys.argv[1] + '/'; INFO = {}; rng = np.random.default_rng(4)
def grid(lo, hi, h): return np.stack(np.meshgrid(*[np.arange(a, b, h, dtype=np.float32) for a, b in zip(lo, hi)], indexing='ij'), -1)
def ell(p, c, r, ang=0, squash=1):  # ellipsoid, turned in the picture plane
    q = p - np.float32(c); ca, sa = np.cos(ang), np.sin(ang); x = q[..., 0] * ca + q[..., 1] * sa; y = -q[..., 0] * sa + q[..., 1] * ca; r = np.float32(r)
    k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (q[..., 2] / r[2]) ** 2); k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (q[..., 2] / r[2] ** 2) ** 2); return k0 * (k0 - 1) / np.maximum(k1, 1e-5)
def cap(p, a, b, r0, r1=None):
    a, b = np.float32(a), np.float32(b); r1 = r0 if r1 is None else r1; d = b - a; h = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (r0 + (r1 - r0) * h)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def tube(p, pts, r): 
    d = None
    for i in range(len(pts) - 1): e = cap(p, pts[i], pts[i + 1], r); d = e if d is None else smin(d, e, .05)
    return d
C = dict(LV=((.36, -.55, 0), (.60, .98, .60), .36), RV=((-.33, -.42, .04), (.64, .86, .62), .16), RA=((-.74, .50, 0), (.50, .56, .50), 0), LA=((.50, .58, -.04), (.56, .44, .48), 0))
IN = dict(LV=((.37, -.47, 0), (.315, .70, .33), .36), RV=((-.42, -.36, .04), (.40, .64, .46), .12), RA=((-.74, .50, 0), (.405, .465, .42), 0), LA=((.50, .59, -.04), (.465, .345, .40), 0))
def heart(p):
    o = smin(smin(ell(p, *C['LV']), ell(p, *C['RV']), .14), smin(ell(p, *C['RA']), ell(p, *C['LA']), .10), .10)
    cav = {k: ell(p, *v) for k, v in IN.items()}; a = min
    holes = [cap(p, (-.60, .16, 0), (-.50, -.08, 0), .20), cap(p, (.44, .30, 0), (.40, .02, 0), .19),  # tricuspid, mitral
             cap(p, (.26, -.05, -.02), (.06, .42, -.06), .15), cap(p, (-.22, -.02, .02), (-.10, .40, .10), .15),  # ways out: aorta, lung artery
             cap(p, (-.80, .8, -.05), (-.84, 1.4, -.08), .16), cap(p, (-.80, .2, -.10), (-.95, -.75, -.32), .17), cap(p, (.8, .66, -.08), (1.4, .72, -.12), .11), cap(p, (.8, .5, -.12), (1.4, .42, -.16), .10)]
    c = np.minimum.reduce(list(cav.values()) + holes); return o, c, cav
def noise(shape, s, seed): n = nd.gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32), s); return n / n.std()
def save(name, f, lo, h, colour):
    v, i, n, _ = marching_cubes(f, 0, spacing=(h,) * 3); v = v + np.float32(lo); n = -n if (n * (v - v.mean(0))).sum() < 0 else n
    g = np.stack([nd.map_coordinates(x, ((v - lo) / h).T, order=1) for x in np.gradient(nd.gaussian_filter(f, .8))], -1); n = g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)
    col, sv, sa, sp = colour(v.astype(np.float32), n); D = np.concatenate([v, n, col ** 1.75, sv, sa, sp[:, None]], 1).astype('<f4'); i = i[:, ::-1].astype('<u4') if name else i
    a, b, c = v[i[0]]; 
    if np.dot(np.cross(b - a, c - a), n[i[0, 0]]) < 0: i = i[:, ::-1]
    open(O + name + '.bin', 'wb').write(D.tobytes() + np.ascontiguousarray(i).tobytes()); INFO[name] = [len(v), len(i) * 3]; print(name, INFO[name])
def wob(v): return sum(np.sin(v @ np.float32(k) + p) for k, p in (((1.1, .7, -.4), 0), ((-.6, 1.3, .8), 1.7), ((.9, -.5, 1.4), 4.1), ((-1.9, -1.1, .3), 2.6), ((.4, 2.3, -1.6), 5.2))) / 3.2  # soft uneven blotches
def paint(cut):
    def f(v, n):
        _, c, cav = heart(v); q = wob(v * 5.) * .5 + .5; d = v[:, 1] * .62 + v[:, 0] * .72 + .35 * v[:, 2] + .10 * wob(v * 3.) + .02 * wob(v * 13.); st = .5 + .5 * np.sin(d * 120); col = np.float32([[.60, .085, .075]]) * (.72 + .38 * q[:, None] + .20 * st[:, None] ** 2)  # fine slanted muscle strands
        fat = np.clip(1 - np.abs(v[:, 1] - .10 - .12 * v[:, 0]) / .13, 0, 1) * np.clip(wob(v * 7.) * .8 + .45, 0, 1); col = col * (1 - .75 * fat[:, None]) + np.float32([.86, .60, .26]) * .75 * fat[:, None]
        face = (v[:, 2] > -.006) if cut else np.zeros(len(v), bool); fib = .5 + .5 * np.sin((np.hypot(v[:, 0] - .3, v[:, 1] + .3)) * 95 + 5 * q); col[face] = (np.float32([.80, .27, .24]) * (.82 + .3 * fib[:, None]))[face]
        inn = (c < .012) & ~face; col[inn] = (np.float32([.46, .045, .06]) * (.7 + .7 * q[:, None]))[inn]
        def sq(ks, amp): 
            s = np.zeros_like(v)
            for k in ks:
                ce = np.float32(IN[k][0]); w = np.exp(-(np.maximum(cav[k], 0) / .21) ** 2)[:, None]; d = ce - v; 
                if k in ('LV', 'RV'): d = d * np.float32([1, .42, .9])  # ventricles close sideways like a wrung towel
                s += amp * w * d
            return s
        ven = np.clip((.22 - v[:, 1]) / .2, 0, 1); sa = np.linalg.norm(v - np.float32([-.95, .85, 0]), axis=1); av = np.linalg.norm(v - np.float32([-.05, .12, 0]), axis=1)
        return np.clip(col, 0, 1), sq(('LV', 'RV'), .40), sq(('RA', 'LA'), .30), np.where(ven > .5, 2.4 + av, sa)
    return f
lo, h = np.float32([-1.45, -1.72, -.86]), .0125
if len(sys.argv) < 3 or 'heart' in sys.argv[2]:
    p = grid(lo, (1.5, 1.22, .02), h); o, c, cav = heart(p); tr = noise(c.shape, 3.2, 1) * .012 * np.exp(-(np.minimum(cav['LV'], cav['RV']) / .08) ** 2); f = smax(o + noise(c.shape, 5, 2) * .005, -(c + tr), .02); f = np.maximum(f, p[..., 2]).astype(np.float32); f[..., -1] = .02
    save('cut', f, lo, h, paint(1)); p = grid(lo, (1.5, 1.22, .86), h * 1.2); o, c, cav = heart(p)
    rib = np.minimum.reduce([tube(p, a, r) for a, r in [(((-.98, .15, .42), (-.72, .02, .60), (-.42, -.25, .66), (-.25, -.7, .60), (-.05, -1.1, .42)), .042), (((.0, .2, .56), (.10, -.2, .66), (.2, -.65, .64), (.42, -1.1, .46), (.62, -1.38, .2)), .048), (((.10, -.2, .66), (.45, -.45, .62), (.72, -.85, .42)), .032), (((.0, .2, .56), (.45, .2, .56), (.85, .0, .36), (.95, -.4, .1)), .042), (((-.42, -.25, .66), (-.62, -.6, .5), (-.55, -.95, .3)), .028), (((.2, -.65, .64), (-.02, -.85, .6), (-.1, -1.15, .36)), .026)]])
    f = smin(o + noise(o.shape, 4, 2) * .006, rib, .035).astype(np.float32)
    def full(v, n):
        col, a, b, s = paint(0)(v, n); d = np.minimum.reduce([tube(v, t, r) for t, r in [(((-.98, .15, .42), (-.72, .02, .60), (-.42, -.25, .66), (-.25, -.7, .60), (-.05, -1.1, .42)), .055), (((.0, .2, .56), (.10, -.2, .66), (.2, -.65, .64), (.42, -1.1, .46), (.62, -1.38, .2)), .06), (((.0, .2, .56), (.45, .2, .56), (.85, .0, .36), (.95, -.4, .1)), .055)]]); col[d < .01] = [.80, .10, .08]; return col, a, b, s
    save('whole', f, lo, h * 1.2, full)
# glass body: 1.8 units tall, feet at y = 0
if len(sys.argv) < 3 or 'body' in sys.argv[2]:
    lo = np.float32([-.75, -.05, -.32]); h = .0105; p = grid(lo, (.75, 1.95, .36), h); m = p.copy(); m[..., 0] = np.abs(m[..., 0]); K = lambda *a: cap(m, *a)
    f = ell(m, (0, 1.70, .01), (.088, .122, .105)); f = smin(f, K((0, 1.50, -.01), (0, 1.62, 0), .055), .04); f = smin(f, ell(m, (0, 1.27, 0), (.185, .25, .115)), .06); f = smin(f, ell(m, (0, 1.0, 0), (.155, .16, .10)), .08); f = smin(f, ell(m, (.03, .90, -.01), (.15, .11, .115)), .06)
    f = smin(f, K((.10, 1.45, -.01), (.20, 1.43, -.01), .055), .05); f = smin(f, K((.205, 1.42, -.01), (.30, 1.14, -.02), .052, .038), .03); f = smin(f, K((.30, 1.14, -.02), (.385, .90, .05), .038, .026), .015); f = smin(f, ell(m, (.41, .835, .07), (.032, .062, .024)), .02)
    f = smin(f, K((.095, .86, 0), (.115, .48, .01), .088, .052), .04); f = smin(f, K((.115, .48, .01), (.125, .09, -.02), .050, .032), .02); f = smin(f, ell(m, (.13, .035, .04), (.042, .036, .115)), .03)
    save('body', f.astype(np.float32), lo, h, lambda v, n: (np.ones_like(v), np.zeros_like(v), np.zeros_like(v), np.zeros(len(v))))
try: old = json.load(open(O + 'meshes.json'))
except FileNotFoundError: old = {}
json.dump({**old, **INFO}, open(O + 'meshes.json', 'w'))
