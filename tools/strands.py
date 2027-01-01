#!/usr/bin/env python3
"""Grow real hair strands (and eyebrows) on a person made with human.py, for videos/_shared/hair.js.

usage: strands.py person.glb out.bin [settings.json]
Settings (metres): count, top, side (lengths), sweep [x, y, z] of the top hair, curl, line (front hairline, 0 = eyes, 1 = crown), brow_len, seed.
out.bin: one line of JSON, then float32 points: hair [n][k][3], hair root normals [n][3], brows [m][4][3], int32 nearest skin vertex of each brow [m], float32 hair cover of each skin vertex [v].
"""
import json, struct, sys
import numpy as np
from scipy.spatial import cKDTree

def glb(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(B, {5126: '<f4', 5125: '<u4', 5121: 'u1'}[a['componentType']], a['count'] * w, v['byteOffset']).reshape(-1, w)
    return {m['name']: (m['primitives'][0], acc) for m in J['meshes']}

nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def sample(P, T, n, r, w=None):
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * (1 if w is None else w); i = r.choice(len(T), n, p=ar / ar.sum()); u, v = r.random((2, n)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    return a[i] + u[:, None] * (b[i] - a[i]) + v[:, None] * (c[i] - a[i])

def main(src, out, cfg=None):
    O = dict(count=42000, top=.062, side=.02, sweep=[-.55, .25, .6], curl=.5, line=.6, brow_len=.0092, seed=5); O.update(json.load(open(cfg)) if cfg else {}); r = np.random.default_rng(O['seed']); M = glb(src)
    pr, acc = M['skin']; P = acc(pr['attributes']['POSITION']).astype('f8'); N = acc(pr['attributes']['NORMAL']).astype('f8'); T = acc(pr['indices']).reshape(-1, 3); e = acc(M['eyes'][0]['attributes']['POSITION']); ey, ez = (e.min(0) + e.max(0))[1:] / 2; top = P[:, 1].max()
    head = P[:, 1] > ey - .13; X = np.abs(P[head & (abs(P[:, 1] - ey) < .02)][:, 0]).max(); cz = (P[head & (P[:, 1] > ey + .03)][:, 2].min() + P[head & (P[:, 1] > ey + .03)][:, 2].max()) / 2; half = np.abs(P[P[:, 1] > ey + .055][:, 0]).max(); tree = cKDTree(P)
    near = lambda q: tree.query(q)[1]
    def cover(q):  # how much hair grows here (0..1): a hairline that is higher in front, runs down before the ear and low at the neck
        a = np.abs(np.arctan2(q[:, 0], q[:, 2] - cz)); h = (q[:, 1] - ey) / (top - ey); L = np.interp(a, [0, .45, .8, 1.12, 1.32, 1.55, 1.9, 2.3, 3.15], [O['line'], O['line'] - .01, O['line'] - .05, .30, -.10, .16, -.12, -.52, -.62]); w = .03 * np.sin(a * 23 + 1) + .02 * np.sin(a * 51)
        return ss(-.02, .09, h - L + w) * ~((np.abs(q[:, 0]) > half * 1.10) & (h < .2) & (a > 1.3) & (a < 2.0)), h, a
    tri = T[(P[T][:, :, 1] > ey - .12).all(1)]; q = sample(P, tri, O['count'] * 4, r); c, h, a = cover(q); keep = r.random(len(q)) < c ** .8; q, c, h, a = (v[keep][:O['count']] for v in (q, c, h, a)); n = len(q); nr = nz(N[near(q)])
    t = ss(.42, .74, h) * (1 - .25 * ss(2.2, 3.1, a)); L = (O['side'] * (.55 + .45 * ss(-.5, .4, h)) * (1 - t) + O['top'] * t) * (.35 + .65 * c) * r.uniform(.72, 1.08, n); K = 9
    side = np.stack([np.zeros(n), np.full(n, -1.), np.full(n, -.55)], 1); up = np.tile(np.array(O['sweep'], 'f8'), (n, 1)); flow = nz(side * (1 - t[:, None]) + up * t[:, None]); flow = nz(flow - nr * (flow * nr).sum(1, keepdims=True))
    lift = .0012 + (.004 * (1 - t) + .017 * t) * r.beta(1.6, 1.6, n); ph = r.random((n, 3)) * 6.28; pts = [q - nr * .0008]; d = nz(nr * (.55 + .7 * t[:, None]) + flow * .55)
    for k in range(1, K):
        s = k / (K - 1); w = np.stack([np.sin(ph[:, 0] + s * 5), np.sin(ph[:, 1] + s * 4.2), np.sin(ph[:, 2] + s * 6)], 1) * O['curl'] * .28 * (.3 + t[:, None]); d = nz(d * .62 + flow * (.42 + .12 * s) + w * .5 - np.array([0, 1, 0]) * .16 * s * t[:, None]); p = pts[-1] + d * (L / (K - 1))[:, None]
        j = near(p); nn = N[j]; gap = ((p - P[j]) * nn).sum(1); want = lift * np.sin(np.minimum(1, s * 1.6) * 1.57) * (1 - .35 * s); p = p + nn * np.clip(want - gap, 0, None)[:, None] - nn * np.clip(gap - want * 1.5, 0, None)[:, None] * .5; pts.append(p)
    H = np.stack(pts, 1); g = r.choice(n, 1500, replace=False); k = g[cKDTree(q[g]).query(q)[1]]; s = (np.linspace(0, 1, K) ** 1.4)[None, :, None] * r.uniform(.25, .8, n)[:, None, None] * (.25 + .75 * t[:, None, None]); off = (H[k] - H[k][:, :1]); H = H * (1 - s) + (H[k] * .9 + (H[:, :1] + off) * .1) * s
    # eyebrows: short hairs on the brow mesh area, drawn from its texture-free shape (thick at the nose end, thin at the temple)
    bp = acc(M['eyebrows'][0]['attributes']['POSITION']).astype('f8'); BR = []
    for sgn in (-1, 1):
        b = bp[bp[:, 0] * sgn > .004]; x0, x1 = np.abs(b[:, 0]).min(), np.abs(b[:, 0]).max(); m = 3200; u = r.beta(1.05, 1.25, m); xs = x0 + (x1 - x0) * (.06 + .88 * u); bins = np.array([np.median(b[np.argsort(np.abs(np.abs(b[:, 0]) - v))[:14], 1]) for v in xs]); arch = np.polyval(np.polyfit(xs, bins, 3), xs); th = .0036 * (1 - u) ** .5 * ss(-.05, .16, u) + .0009; off = r.normal(0, .5, m).clip(-1, 1); y = arch + off * th
        sk = P[(P[:, 2] > ez) & (abs(P[:, 1] - arch.mean()) < .025)]; z = np.array([sk[np.argsort((sk[:, 0] - sgn * a_) ** 2 + (sk[:, 1] - b_) ** 2)[:4], 2].mean() for a_, b_ in zip(xs, y)]); p = np.stack([sgn * xs, y, z], 1); j = near(p); nn = N[j]; p = p - nn * (((p - P[j]) * nn).sum(1))[:, None]
        dr = np.stack([sgn * (.25 + 1.1 * ss(0, .35, u)), 1.0 - 1.35 * ss(0, .6, u) - off * .55, np.zeros(m)], 1); dr = nz(dr + r.normal(0, .12, (m, 3))); dr = nz(dr - nn * (dr * nn).sum(1, keepdims=True)); ln = O['brow_len'] * r.uniform(.55, 1, m) * (1 - .35 * u); BR.append((np.stack([p + dr * (ln * f)[:, None] + nn * (.0002 + .0011 * np.sin(f * 2.2)) for f in (0, .35, .7, 1)], 1), j))
    C = cover(P)[0] * (P[:, 1] > ey - .12); B = np.concatenate([b for b, _ in BR]); J = np.concatenate([j for _, j in BR]); hd = dict(n=len(H), k=K, m=len(B), v=len(P)); f = open(out, 'wb'); j = json.dumps(hd).encode(); f.write(j + b' ' * ((-len(j) - 1) % 4) + b'\n'); [f.write(v.astype(t_).tobytes()) for v, t_ in ((H, '<f4'), (nr, '<f4'), (B, '<f4'), (J, '<i4'), (C, '<f4'))]; print(out, hd, f"eyes y {ey:.3f} z {ez:.3f} top {top:.3f} half {half:.3f} ear {X:.3f} cz {cz:.3f}")

if __name__ == '__main__': main(*sys.argv[1:4])
