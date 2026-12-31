#!/usr/bin/env python3
"""Build a realistic, rigged, clothed person as a GLB from MakeHuman's CC0 data (npm package ara3d-data, assets folder: data files only).

usage: human.py <assets dir> <person.json> <out.glb>
person.json: {"race": "african", "gender": "female", "age": "young", "skin": "young_african_female", "outfit": "female_casualsuit01", "hair": "short02",
  "eyes": "brown", "brows": "eyebrow003", "shoes": "shoes01", "targets": {"nose/nose-scale-horiz-incr": .3}, "smooth": 1}   ("smooth": Catmull-Clark levels for the skin)
With "hand": "L" or "R", "smooth": 3 it writes only that forearm and hand, and a _finger attribute: finger 1-5, place along the last joint 0-1, place across (same scale), palm side 0-1.
Joints keep identity rest rotation, so a joint's rotation is about world axes in the rest pose. Expression units are morph targets on every part.
"""
import gzip, json, os, struct, sys, io
import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree
from PIL import Image

DT = {"Uint32Array": "u4", "Uint16Array": "u2", "Uint8Array": "u1", "Float32Array": "f4", "Int16Array": "i2", "Int8Array": "i1", "Int32Array": "i4"}


def pack(path):
    b = gzip.decompress(open(path, "rb").read()); n = struct.unpack("<I", b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n
    return h["meta"], {a["name"]: np.frombuffer(b, DT[a["type"]], a["length"], o + a["offset"]) for a in h["arrays"]}


def smooth(nv, q, uv):
    """One Catmull-Clark step on quads: sparse matrix (new points from old), new quads, new uv per corner."""
    nf = len(q); a, b = q.ravel(), np.roll(q, -1, 1).ravel(); e = np.sort(np.stack([a, b], 1), 1); E, ei, ec = np.unique(e, axis=0, return_inverse=True, return_counts=True); ei = ei.reshape(-1); ne = len(E); fi = np.repeat(np.arange(nf), 4)
    M = lambda r, c, v, sh: sp.csr_matrix((v, (r, c)), sh)
    F = M(fi, a, np.full(4 * nf, .25), (nf, nv)); mid = M(np.repeat(np.arange(ne), 2), E.ravel(), np.full(2 * ne, .5), (ne, nv)); ef = M(ei, fi, np.ones(4 * nf), (ne, nf)); inner = sp.diags((ec == 2).astype(float)); rim = sp.diags((ec != 2).astype(float))
    ed = inner @ (mid * .5 + ef @ F * .25) + rim @ mid
    vf = M(a, fi, np.ones(4 * nf), (nv, nf)); n = np.maximum(np.asarray(vf.sum(1)).ravel(), 1); ve = M(E.ravel(), np.repeat(np.arange(ne), 2), np.ones(2 * ne), (nv, ne)); val = np.maximum(np.asarray(ve.sum(1)).ravel(), 1)
    onrim = np.asarray((ve @ rim).sum(1)).ravel() > 0; d = lambda x: sp.diags(x); I = sp.eye(nv)
    vi = d(1 / n) @ (d(1 / n) @ vf @ F) + d(2 / n) @ (d(1 / val) @ ve @ mid) + d((n - 3) / n) @ I
    vn = d((~onrim).astype(float)) @ vi + d(onrim.astype(float)) @ (I * .5 + d(.5 / np.maximum(np.asarray((ve @ rim).sum(1)).ravel(), 1)) @ ve @ rim @ mid)
    used = np.zeros(nv, bool); used[a] = True; vn = d(used.astype(float)) @ vn + d((~used).astype(float))
    e4 = ei.reshape(-1, 4) + nv; f4 = np.arange(nf) + nv + ne; m = (uv + np.roll(uv, -1, 1)) / 2; c = uv.mean(1); Q, U = [], []
    for k in range(4): Q.append(np.stack([q[:, k], e4[:, k], f4, e4[:, k - 1]], 1)); U.append(np.stack([uv[:, k], m[:, k], c, m[:, k - 1]], 1))
    return sp.vstack([vn, ed, F]).tocsr(), np.concatenate(Q), np.concatenate(U)


def main(A, cfg, out):
    P = json.load(open(cfg)); cat = json.load(open(A + "/catalog.json")); bm, B = pack(A + "/base.pack"); tm, T = pack(A + "/targets.pack")
    base = B["positions"].reshape(-1, 3).astype("f8").copy(); nv = len(base)

    def delta(name):
        o, n, s = tm["targets"][name]; idx = np.cumsum(T["idx"][o:o + n].astype(int)); d = np.zeros((nv, 3))
        for k, ax in enumerate("xyz"):
            v = T[ax + "lo"][o:o + n].astype(int) | (T[ax + "hi"][o:o + n].astype(int) << 8); d[idx, k] = np.cumsum(np.where(v > 32767, v - 65536, v)) * s  # stored as running differences
        return d

    r, g, a = P.get("race", "caucasian"), P.get("gender", "male"), P.get("age", "young"); mu, we = P.get("muscle", "average"), P.get("weight", "average")
    want = {f"macrodetails/{r}-{g}-{a}": 1, f"macrodetails/universal-{g}-{a}-{mu}muscle-{we}weight": 1, **P.get("targets", {})}
    for k, w in want.items():
        if k not in tm["targets"]: sys.exit(f"no target {k}; similar: {[x for x in tm['targets'] if k.split('/')[-1][:8] in x][:12]}")
        base += w * delta(k)
    units = {k.split("/")[-1]: k for k in tm["targets"] if k.startswith(f"expression/units/{r}/")}
    if P.get("expressions"): units = {k: v for k, v in units.items() if k in P["expressions"]}
    morph = {k: delta(v) for k, v in units.items()}

    # skeleton
    jp = {k: base[v].mean(0) for k, v in bm["joints"].items()}; bones = bm["bones"]; names = [b["name"] for b in bones]; head = np.array([jp[b["head"]] for b in bones]); tail = {b["name"]: jp[b["tail"]].tolist() for b in bones}
    W = np.zeros((nv, len(bones)), "f4"); off = B["wOff"].astype(int)
    for i in range(nv): W[i, B["wBone"][off[i]:off[i + 1]]] = B["wVal"][off[i]:off[i + 1]]
    ground = base[:13380, 1].min()

    parts = []
    def add(name, pos, quads, quv, uv, wt, mor, mat): parts.append(dict(name=name, pos=pos, q=quads, quv=quv, uv=uv, w=wt, mor=mor, mat=mat))
    # clothes and other fitted parts
    hide = np.zeros(nv, bool); find = lambda grp, i: next(x for x in cat[grp] if x["id"] == i)
    side = P.get("hand"); plan = [] if side else [("outfits", P.get("outfit"), 1), ("shoes", P.get("shoes"), 1), ("hats", P.get("hat"), 1), ("hair", P.get("hair"), 0), ("eyebrows", P.get("brows", "eyebrow001"), 0), ("eyelashes", P.get("lashes", "eyelashes01"), 0), ("eyeMesh", "high-poly", 0), ("teeth", "teeth_base", 0), ("tongue", "tongue01", 0)]
    kind = {"outfits": "outfit", "shoes": "shoes", "hats": "hat", "hair": "hair", "eyebrows": "eyebrows", "eyelashes": "eyelashes", "eyeMesh": "eyes", "teeth": "teeth", "tongue": "tongue"}
    for grp, i, dele in plan:
        if not i: continue
        f = f"{A}/proxies/{kind[grp]}_{i}.pack"; m, X = pack(f)
        ref, w, of = X["refs"].reshape(-1, 3).astype(int), X["weights"].reshape(-1, 3), X["offsets"].reshape(-1, 3)
        sc = np.array([abs(base[s[0], k] - base[s[1], k]) / s[2] for k, s in enumerate(m["scale"])]) if m.get("scale") else np.ones(3)
        fit = lambda V: np.einsum("ijk,ij->ik", V[ref], w)
        pos = fit(base) + of * sc; wt = np.einsum("ijk,ij->ik", W[ref], np.abs(w)); wt /= wt.sum(1, keepdims=True)
        mat = dict(m.get("material") or {"teeth": {"diffuse": "teeth_teeth_base.png", "roughness": .25}, "tongue": {"diffuse": "tongue_tongue01.jpg", "roughness": .4}}.get(kind[grp], {"roughness": .12, "alpha": "mask"}))
        if grp == "eyeMesh": mat["diffuse"] = f"eyes_{P.get('eyes', 'brown')}.png"
        mat.update((P.get("materials") or {}).get(kind[grp], {}))
        mv = fit
        if grp in ("eyebrows", "eyelashes"):  # their own helper points carry no expressions, so follow the nearest skin
            dist, near = cKDTree(base[:13380]).query(pos, 3); nw = 1 / (dist + 1e-4); nw /= nw.sum(1, keepdims=True); mv = lambda d: np.einsum("ijk,ij->ik", d[near], nw)
        q, qu, uv, mor, sizes = X["faceVerts"].astype(int), X["faceUVs"], X["uvs"].reshape(-1, 2), {k: mv(d) for k, d in morph.items()}, X["faceSizes"]
        if grp in P.get("smooth_parts", []) and (sizes == 4).all():
            M, q, uv = smooth(len(pos), q.reshape(-1, 4), uv[qu].reshape(-1, 4, 2)); q, uv, qu = q.ravel(), uv.reshape(-1, 2), np.arange(q.size); pos, wt, mor, sizes = M @ pos, M @ wt, {k: M @ d for k, d in mor.items()}, None
        if grp == "outfits" and P.get("puff"):  # lift cloth off the skin (decimetres)
            t = q.reshape(-1, 4); fn = np.cross(pos[t[:, 1]] - pos[t[:, 0]], pos[t[:, 2]] - pos[t[:, 0]]); N = np.zeros_like(pos); [np.add.at(N, t[:, k], fn) for k in range(4)]; pos = pos + P["puff"] * N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
        add(kind[grp], pos, q, qu, uv, wt, mor, mat); parts[-1]["sizes"] = sizes
        if dele and "deleteVerts" in X: hide[X["deleteVerts"].astype(int)] = True
    fv = B["faceVerts"].reshape(-1, 4).astype(int); fu = B["faceUVs"].reshape(-1, 4).astype(int); keep = (fv < 13380).all(1) & ~hide[fv].all(1); long = np.linalg.norm(base[fv.clip(0, nv - 1)] - base[np.roll(fv, 1, 1).clip(0, nv - 1)], axis=2).max(1); print("stray faces", fv[keep & (long > 1)][:6].tolist(), int((keep & (long > 1)).sum())); keep &= long <= 1; sk = find("skins", P.get("skin", f"{a}_{r}_{g}"))["material"]
    if side:
        arm = W[:, [i for i, n in enumerate(names) if n.endswith("." + side) and n.split(".")[0].split("-")[0].rstrip("0123456789") in ("lowerarm", "wrist", "metacarpal", "finger")]].sum(1) > .5; hide[:] = False; keep = (fv < 13380).all(1) & arm[fv].all(1) & (long <= 1)
    q, uvq, X, Wq, mor = fv[keep], B["uvs"].reshape(-1, 2)[fu[keep]], base, W, morph if not side else {}
    for _ in range(P.get("smooth", 1)):
        M, q, uvq = smooth(len(X), q, uvq); X, Wq, mor = M @ X, M @ Wq, {k: M @ d for k, d in mor.items()}
    add("skin", X, q.ravel(), np.arange(q.size), uvq.reshape(-1, 2), Wq, mor, sk)
    if side:
        fin = np.zeros((len(X), 4)); at = lambda n: head[names.index(n)]; idx_ = lambda n: names.index(n); own = np.stack([Wq[:, [idx_(f"finger{f}-{k}.{side}") for k in (1, 2, 3)]].sum(1) for f in range(1, 6)], 1); fid = own.argmax(1)
        up = at(f"finger3-1.{side}") - at(f"wrist.{side}"); palm = np.cross(up, at(f"finger5-1.{side}") - at(f"finger2-1.{side}")) * (1 if side == "R" else -1)
        for f in range(1, 6):
            sel = (fid == f - 1) & (own[:, f - 1] > .5); a0 = at(f"finger{f}-3.{side}"); ax = np.array(tail[f"finger{f}-3.{side}"]) - a0; L = np.linalg.norm(ax); ax /= L
            hinge = np.cross(at(f"finger{f}-2.{side}") - at(f"finger{f}-1.{side}"), np.array(tail[f"finger{f}-3.{side}"]) - at(f"finger{f}-2.{side}")); pn = np.cross(ax, hinge) if f == 1 else palm - ax * (palm @ ax); pn = pn / np.linalg.norm(pn); pn = pn if pn @ palm > 0 or f == 1 else -pn; ac = np.cross(ax, pn)
            d = X[sel] - a0; r = np.sqrt((d @ pn) ** 2 + (d @ ac) ** 2) + 1e-6; fin[sel] = np.stack([np.full(sel.sum(), f), d @ ax / L, d @ ac / L, .5 + .5 * (d @ pn) / r], 1)
        parts[-1]["finger"] = fin

    # write GLB
    buf = bytearray(); G = dict(asset=dict(version="2.0", generator="human.py"), scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], skins=[], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[{}])
    def view(b, target=None):
        while len(buf) % 4: buf.append(0)
        G["bufferViews"].append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), **({"target": target} if target else {}))); buf.extend(b); return len(G["bufferViews"]) - 1
    def acc(x, typ, ct, target=None, mm=False):
        x = np.ascontiguousarray(x); G["accessors"].append(dict(bufferView=view(x.tobytes(), target), componentType=ct, count=len(x), type=typ, **({"min": x.min(0).tolist(), "max": x.max(0).tolist()} if mm else {}))); return len(G["accessors"]) - 1
    def tex(f, size):
        im = Image.open(f if os.path.isabs(f) else f"{A}/textures/{f}"); alpha = im.mode in ("RGBA", "LA", "P"); im = im.convert("RGBA" if alpha else "RGB"); im.thumbnail((size, size)); o = io.BytesIO(); im.save(o, "PNG" if alpha else "JPEG", **({} if alpha else {"quality": 93}))
        G["images"].append(dict(bufferView=view(o.getvalue()), mimeType="image/png" if alpha else "image/jpeg")); G["textures"].append(dict(source=len(G["images"]) - 1, sampler=0)); return len(G["textures"]) - 1
    lift = np.array([0, -ground, 0]); SC = .1  # decimetres to metres
    idx = {n: i + 1 for i, n in enumerate(names)}; G["nodes"].append(dict(name="person", children=[]))
    for i, b in enumerate(bones):
        p = b.get("parent"); hp = head[names.index(p)] if p else -lift; G["nodes"].append(dict(name=b["name"], translation=((head[i] - hp) * SC).tolist(), extras=dict(tail=((np.array(tail[b["name"]]) - head[i]) * SC).tolist())))
    for b in bones: par = G["nodes"][idx[b["parent"]] if b.get("parent") else 0]; par.setdefault("children", []).append(idx[b["name"]])
    ib = np.tile(np.eye(4, dtype="f4"), (len(bones), 1, 1)); ib[:, 3, :3] = -(head + lift) * SC; G["skins"].append(dict(joints=[idx[n] for n in names], inverseBindMatrices=acc(ib, "MAT4", 5126)))
    for p in parts:
        sizes = p.get("sizes"); q = p["q"].astype(int); qu = p["quv"].astype(int); tri = []
        if sizes is None: sizes = np.full(len(q) // 4, 4)
        o = 0
        for s in sizes:
            for k in range(1, int(s) - 1): tri += [o, o + k, o + k + 1]
            o += int(s)
        tri = np.array(tri); tri = tri.reshape(-1, 3); vv = q[tri]; tri = tri[(vv[:, 0] != vv[:, 1]) & (vv[:, 1] != vv[:, 2]) & (vv[:, 0] != vv[:, 2])].ravel()
        # smooth normals on shared positions, then split by uv
        pos = p["pos"]; t3 = q[tri].reshape(-1, 3); fn = np.cross(pos[t3[:, 1]] - pos[t3[:, 0]], pos[t3[:, 2]] - pos[t3[:, 0]]); N = np.zeros_like(pos); [np.add.at(N, t3[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        key, inv = np.unique(np.stack([q[tri], qu[tri]], 1), axis=0, return_inverse=True); vi, ui = key[:, 0], key[:, 1]
        wt = p["w"][vi]; top = np.argsort(-wt, 1)[:, :4]; tw = np.take_along_axis(wt, top, 1); tw = tw / (tw.sum(1, keepdims=True) + 1e-9)
        at = dict(POSITION=acc(((pos[vi] + lift) * SC).astype("f4"), "VEC3", 5126, 34962, True), NORMAL=acc(N[vi].astype("f4"), "VEC3", 5126, 34962), TEXCOORD_0=acc(np.stack([p["uv"][ui, 0], 1 - p["uv"][ui, 1]], 1).astype("f4"), "VEC2", 5126, 34962), JOINTS_0=acc(top.astype("u1"), "VEC4", 5121, 34962), WEIGHTS_0=acc(tw.astype("f4"), "VEC4", 5126, 34962))
        if "finger" in p: at["_FINGER"] = acc(p["finger"][vi].astype("f4"), "VEC4", 5126, 34962)
        m = p["mat"]; c = m.get("color", "#ffffff").lstrip("#"); pb = dict(baseColorFactor=[(int(c[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1], metallicFactor=0, roughnessFactor=m.get("roughness", .8))
        if m.get("diffuse"): pb["baseColorTexture"] = dict(index=tex(m["diffuse"], P.get("texture", 2048)))
        M = dict(name=p["name"], pbrMetallicRoughness=pb, doubleSided=bool(m.get("doubleSided")))
        if m.get("alpha") in ("mask", "blend"): M.update(alphaMode="MASK", alphaCutoff=.35)
        if m.get("normal"): M["normalTexture"] = dict(index=tex(m["normal"], P.get("texture", 2048)))
        G["materials"].append(M); use = [k for k in p["mor"] if np.abs(p["mor"][k][vi]).max() > 1e-4]
        prim = dict(attributes=at, indices=acc(inv.reshape(-1).astype("u4"), "SCALAR", 5125, 34963), material=len(G["materials"]) - 1)
        mesh = dict(name=p["name"], primitives=[prim])
        if use: prim["targets"] = [dict(POSITION=acc((p["mor"][k][vi] * SC).astype("f4"), "VEC3", 5126, 34962, True)) for k in use]; mesh["extras"] = dict(targetNames=use); mesh["weights"] = [0] * len(use)
        G["meshes"].append(mesh); G["nodes"].append(dict(name=p["name"] + "_mesh", mesh=len(G["meshes"]) - 1, skin=0)); G["scenes"][0]["nodes"].append(len(G["nodes"]) - 1)
    while len(buf) % 4: buf.append(0)
    G["buffers"] = [dict(byteLength=len(buf))]; j = json.dumps(G, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4)
    open(out, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(buf)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))
    print(out, f"{os.path.getsize(out) / 1e6:.1f} MB", len(parts), "parts,", len(morph), "expressions, height %.2f m" % ((base[:13380, 1].max() - ground) * SC))


if __name__ == "__main__": main(*sys.argv[1:4])
