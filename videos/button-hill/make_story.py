"""Shot list for the hill that moves. usage: make_story.py <project dir>  -> story.json, words.json, cast.json, sounds.json"""
import json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
W = json.load(open(H + '/timing.json'))['words']
json.dump({"speech_end": W[-1]['e'], "words": [{"w": w['w'], "t": w['s'], "end": w['e']} for w in W]}, open(OUT + '/words.json', 'w'))
FIRST = {}; [FIRST.setdefault(w['line'], i) for i, w in enumerate(W)]
def I(l, k=0):  # word of line l: by number, or by its text ("bed", or "the2" for the second "the")
    if isinstance(k, int): return FIRST[l] + k
    m = re.match(r"(.*?)(\d?)$", k); hits = [i for i, w in enumerate(W) if w['line'] == l and re.sub("[^a-z']", "", w['w'].lower()) == m[1]]; return hits[int(m[2] or 1) - 1]
def C(skin, hair, hc, torso, sl, legs): return {"skin": skin, "hair": {"style": hair, "color": hc}, "outfit": {"torso": torso, "sleeves": sl, "legs": legs}}
P = lambda c: {"kind": "plain", "color": c}; ST = lambda a, b, n=6: {"kind": "stripes", "color": a, "color2": b, "bands": n}; PL = lambda a, b: {"kind": "plaid", "color": a, "color2": b}; CO = lambda a, b: {"kind": "coat", "color": a, "trim": b}; VA = lambda a, b, c: {"kind": "varsity", "color": a, "strip": b, "trim": c}
S = lambda c, l=1, cuff=None, shoes=None: {"color": c, "length": l, **({"cuff": cuff} if cuff else {}), **({"shoes": shoes} if shoes else {})}
KID, GM, MAY, ODE, DEN, COU, WRK = "#c98f66", "#efc3a0", "#8a5a3c", "#f4d0b2", "#6f452c", "#f8d8bc", "#d9a47c"
CAST = {
 "kid": C(KID, "tufts", "#4a1e14", PL("#3f9a58", "#fff0c8"), S("#3f9a58", .6), S("#4a62a8", .6, None, "#ff8f3a")),
 "gran": C(GM, "bun", "#f2eef2", CO("#a04fb0", "#ffd66b"), S("#a04fb0", 1, "#ffd66b"), S("#4a3a78", 1, None, "#2f2440")), "girl": C("#efc3a1", "ponytail", "#8a4a26", CO("#a04fb0", "#ffd66b"), S("#a04fb0", 1, "#ffd66b"), S("#f2e6d4", .6, None, "#c23b4e")),
 "dentist": C(DEN, "sidePart", "#1a1214", CO("#f4fbff", "#2fb5b0"), S("#f4fbff", 1, "#2fb5b0"), S("#2fb5b0", 1, None, "#ffffff")), "cousin": C(COU, "bob", "#f0c04a", ST("#ff6f61", "#fff4e0", 6), S("#ff6f61", .5), S("#3a7f9a", .5, None, "#ffd24a")),
 "ode": C(ODE, "flatCap", "#6a5a4a", VA("#4f6a9a", "#f2d9a8", "#e2483d"), S("#f2d9a8", 1, "#4f6a9a"), S("#6a4a34", 1, None, "#2a1c16")), "odepj": C(ODE, "nightcapGrey", "#3f78c8", ST("#3f78c8", "#eaf4ff", 9), S("#3f78c8", 1, "#eaf4ff"), S("#3f78c8", 1, None, "#e2483d")),
 "mayor": C(MAY, "tallHat", "#b3262a", CO("#b3262a", "#ffe08a"), S("#b3262a", 1, "#ffe08a"), S("#2a2440", 1, None, "#120e18")), "worker": C(WRK, "beanie", "#ffb41f", ST("#ff8a1f", "#fff2a8", 4), S("#2f4a78"), S("#2f4a78", 1, None, "#3a2a1c")), "worker2": C("#7a4a30", "beanie", "#ffffff", ST("#ff8a1f", "#fff2a8", 4), S("#5a3a2a"), S("#3a4a3a", 1, None, "#2a1c16")),
 "maya": C("#a8704a", "curly", "#1a1012", PL("#f2a93b", "#ffffff"), S("#ffffff", .6), S("#8a3f8f", .8, None, "#ffffff")), "leo": C("#f6cfb0", "spikyTop", "#d9562a", ST("#2f9ac0", "#ffffff", 7), S("#2f9ac0", .5), S("#3a3f5a", .55, None, "#58b85a")), "zed": C("#5a3624", "aviator", "#7a4a2a", VA("#e2483d", "#ffe08a", "#2a2440"), S("#ffe08a"), S("#2f4a3a", 1, None, "#f2f2ee")),
 "baker": C("#e6b48e", "chefHat", "#fffaf0", P("#ffe9ec"), S("#ffe9ec", .6), S("#d9653b", 1, None, "#3a2a22")), "teach": C("#b9805a", "long", "#2a1418", PL("#c95f8f", "#ffe6f2"), S("#c95f8f"), S("#3a2f5a", 1, None, "#1c1a28")),
}
r2 = math.radians
def cam(t, d, az=0, el=4, push=.88, t2=None, az2=None, el2=None, fov=47, ease="linear", shake=None, whip=0, d2=None):
    def pos(t, d, az, el): return [round(t[0] + d * math.sin(r2(az)) * math.cos(r2(el)), 3), round(t[1] + d * math.sin(r2(el)), 3), round(t[2] + d * math.cos(r2(az)) * math.cos(r2(el)), 3)]
    t2 = t2 or t; az2 = az if az2 is None else az2; el2 = el if el2 is None else el2; k = [{"u": 0, "pos": pos(t, d, az, el), "target": t}, {"u": 1, "pos": pos(t2, d2 or d * push, az2, el2), "target": t2, "ease": ease}]
    if whip: s = [t[0] + whip * math.cos(r2(az)), t[1], t[2] - whip * math.sin(r2(az))]; k = [{"f": -1, "pos": k[0]["pos"], "target": s}, {"f": 5, "pos": k[0]["pos"], "target": t, "ease": "easeOutCubic"}, k[1]]
    return {"fov": fov, "keys": k, **({"shake": shake} if shake else {})}
RUM = lambda a, n, v=.35: [{"f0": a, "f1": a + n, "ampDeg": [v * .6, v], "mode": "random", "decay": .93}]
def A(ch, x, z, yaw=0, faces="neutralTalk", clips=(), **k):
    if isinstance(faces, str): faces = [faces]
    fl = [{"f": 0, "v": faces[0]}] + [({"word": f[0], "v": f[1]} if isinstance(f, tuple) else {"f": 14, "v": f}) for f in faces[1:]]
    cl = [({"clip": c[1], "word": c[0]} if isinstance(c, tuple) else {"clip": c, "at": -60}) for c in ([clips] if isinstance(clips, str) else clips)]
    return {"character": ch, "pos": [x, z], "yaw": yaw, "faces": fl, "clips": cl, **k}
def crowd(n, area, facing=0, seed=3, **k): return {"palette": k.pop("pal", "day"), "count": n, "area": area, "facing": facing, "seed": seed, **k}
def street(o, look="H_DAY", **p): return {"set": "hillStreet", "setParams": {"origin": o, **p}, "look": look}
def giant(o, look="H_DAY", **p): return {"set": "hillGiant", "setParams": {"origin": o, **p}, "look": look}
def item(kind, at=(0, 0, 0), **k): return {"type": "thing", "kind": kind, "at": list(at), **k}
def old(kind, at=(0, 0, 0), **k): return {"type": "item", "kind": kind, "at": list(at), **k}
def bits(at=(0, 8, 0), **k): return {"type": "bits", "at": list(at), **k}
def rings(at, **k): return {"type": "rings", "at": list(at), **k}
def say(text, at, w=5, hh=1.4, **k): return {"type": "bubble", "text": text, "at": at, "w": w, "hh": hh, **k}
mist = lambda **k: {"type": "mist", "color": "#dfe8ff", **k}
def rain(c=(0, 12, 0), box=(60, 34, 46), n=2600, **k): return {"type": "rain", "centre": list(c), "box": list(box), "count": n, "opacity": .42, "width": .035, **k}
fr = lambda i, cue: round(W[i]['s'] * 30) - round(W[cue]['s'] * 30)
shots = []
def shot(l, k, scene, actors, camera, vfx=(), crowds=(), sfx=(), sh=None):
    cue = I(l, k); t = camera["keys"][-1]["target"]; shots.append({"id": f"s{len(shots):03d}_{l}_{cue - FIRST[l]}", "cue": cue, **scene, "actors": list(actors), "camera": camera, "vfx": list(vfx), "crowds": list(crowds), "shadow": {"focus": sh[0], "extent": sh[1]} if sh else {"focus": [t[0], 2, t[2]], "extent": 24}, "x_sfx": list(sfx)})
IN = [0, 2, -2], 20; DEEP = lambda z: ([0, 4, z], 50); BIG = ([0, 30, 0], 190)
D = lambda z, look="H_DAY", x=0, **p: street([x, 0, z], look, **p); NT = dict(night=1, lit=.85)
CV = lambda look="H_GOLD", d=12, **p: giant([0, 0, 122 + d], look, **p)   # people on the grass in front of the cave, which is behind them
INS = lambda **p: giant([0, 0, 90], "H_CAVE", night=1, lit=.9, **p)        # inside: the wall is about 11 behind you
CL = 620; EDGE = lambda look="H_NIGHT", dz=0, **p: giant([0, 0, CL - 30 + dz], look, **{"cliff": CL, "head": 1, "up": 1, "eye": 1, "steps": 1, **p})
WID = lambda look="H_DAY", o=(0, 0, 0), **p: giant(list(o), look, **p)
BAG = lambda x=.75, y=2.5, z=.9, **k: item("basket", (x, y, z), size=.8, **k)
HEX = dict(split=1); FAR = dict(ease="easeInOutCubic")

# 0 the rule, working
shot(0, 0, D(-16), [A("kid", -2.2, 0, 24, ["neutralTalk", "smug"], "dig", talk=True)], cam([-.6, 3.4, .4], 15, -14, 9, .82), [item("hole", (.6, 0, 2.2)), item("spade", (-.7, 2.2, 1.7), pitch=26, yaw=20), item("lettuce", (.6, .2, 2.2), size=.5)], [crowd(8, [-8, -50, 8, -12], 0, 11, walk=.8, bothWays=True)], sfx=[("dig", 2), ("dig", 24), ("day", 0)])
shot(0, "anything", D(-16), [], cam([0, 1.6, 0], 9.4, 8, 26, .8), [item("mound", (0, 0, 0), size=1.1, cross="HAT"), item("sprout", (1.9, 0, 1.1), size=.5)], sfx=[("thud", 2)], sh=([0, 1, 0], 14))
shot(0, "comes", D(-16, "H_DAWN"), [A("kid", -6.4, 2, 60, ["hollowShock", "bigHappy"], "dropBack")], cam([-.6, 4.4, 0], 20, 6, 8, .9), [item("lettuce", (1.6, -.4, -1), size=1, size2=[[0, .2], [10, 5.6], [14, 5.0]]), item("bits", (0, 0, 0))], sfx=[("grow", 0), ("rooster", 2)], sh=([0, 3, 0], 26))
shot(0, "bigger", D(-16, "H_DAWN"), [A("kid", -1.4, 5.4, 158, "hollowShock", "lookUp"), A("cousin", 2.6, 5.6, 190, "hollowShock", "lookUp")], cam([.2, 6.2, 0], 27, -16, 4, .78), [item("lettuce", (0, -.5, -3), size=8)], [crowd(10, [-9, -30, 9, -14], 0, 12, mood="cheer", cheer=.5)], sfx=[("boom", 0), ("chord", 4)], sh=([0, 5, 0], 34))
# 1 grandma
shot(1, 0, CV("H_NIGHT", night=1), [A("gran", 0, 0, 0, ["neutralTalk", "worried"], "basketArm")], cam([0, 4.0, 0], 13, 12, 3, .84), [BAG(-1.15, 2.2, 1.2), {"type": "mist", "color": "#ffd9b0", "at": [0, 0, -9], "box": [24, 4, 10], "opacity": .22}], sfx=[("memory", 0), ("night", 0)], sh=([0, 4, -4], 30))
shot(1, "buried", giant([-150, 0, 330], "H_NIGHT", hill=0, night=1, lit=.9, cottage=[-164, 296, .25], cliff=620), [A("girl", 0, 0, 30, ["worried"], "dig")], cam([.4, 2.9, .6], 13.5, -18, 9, .8), [item("mound", (1.7, 0, 2.2), size=.9), rain((0, 10, 2), (40, 26, 24), 900)], sfx=[("rain", 0), ("dig", 4), ("hitlow", 18)], sh=([0, 2, 0], 22))
# 2 you see
shot(2, 0, D(-12, lit=.9), [A("kid", -3.4, 2.4, 12, ["neutralTalk", "smug"], "rest", talk=True), A("dentist", 2.2, 1.4, -14, ["deadpan", "nervous"], "hold1")], cam([-.5, 3.9, 1.4], 14, 8, 2, .88, whip=8), [], [crowd(8, [-8, -50, 8, -14], 0, 61, walk=.9, bothWays=True)], sfx=[("whoosh", 0), ("day", 0)])
shot(2, "dentist", D(-12), [A("dentist", 0, 0, 10, ["neutralTalk", "happyArcs"], "dig")], cam([.2, 3.2, .8], 11.5, -18, 8, .84), [item("mound", (1.3, 0, 2), size=.8, cross="TOOTH")], sfx=[("dig", 2), ("pop_a", 12)])
shot(2, "now", D(-34), [A("dentist", -6.4, 2.6, 44, ["bigHappy"], "presentPlate"), A("teach", -1.2, -1.2, 0, "blank", "sit"), A("leo", 1.3, -1.2, 0, "happyArcs", "sit")], cam([1, 5.8, 0], 29, 10, 5, .86), [item("tooth", (0, 0, 0))], [crowd(8, [-9, -40, 9, -14], 0, 62, walk=.8, bothWays=True)], sfx=[("boing", 0), ("ding", 10)], sh=([0, 4, 0], 28))
# 3 the fry
shot(3, 0, D(-40), [A("cousin", 0, 0, 0, ["bigHappy"], "hold1")], cam([-.3, 4.2, .4], 9.6, 12, 2, .84), [item("fry1", (-1.1, 5.4, 1.0), size=1)], [crowd(6, [-8, -40, 8, -10], 0, 63, walk=.8)], sfx=[("pop_b", 0)])
shot(3, "one", D(-40), [], cam([0, 1.7, 0], 7.6, -12, 30, .82), [item("hole"), item("fry1", keys=[{"f": 0, "at": [0, 3.2, 0, 0]}, {"f": 12, "at": [0, .5, 0, 90]}], size=1.1)], sfx=[("slideup", 0), ("thud", 12)], sh=([0, 1, 0], 12))
shot(3, "we", D(-40), [A("cousin", -6.4, -3.2, 10, "bigHappy", "cheerLoop"), A("leo", -2.2, -3.2, 4, "laugh", "cheerLoop"), A("gran", 2.2, -3.2, -4, "happyArcs", "cheerLoop"), A("kid", 6.4, -3.2, -10, ["neutralTalk", "smug"], "cheerLoop")], cam([0, 4.6, -1.6], 25, -6, 15, .84), [item("table", (0, 0, 0)), item("fry", (0, 3.2, 0), size=.72)], sfx=[("crunch", 2), ("crunch", 9), ("day", 0)], sh=([0, 3, 0], 30))
shot(3, "for", D(-40, "H_GOLD"), [A("cousin", -2.2, -3.2, 8, ["disgust"], "rest"), A("kid", 2.2, -3.2, -8, ["nervous", "deadpan"], "rest", talk=True)], cam([0, 4.1, -2.2], 13.5, 8, 7, .88), [item("table", (0, 0, 0)), item("fry", (-3.5, 3.2, 0), size=.72)], sfx=[("tuba", 2), ("crunch", 14)])
# 4 the rule
shot(4, 0, D(-58), [A("ode", -3.6, 0, 26, ["blank", "worried"], "shrugOut"), A("kid", 2.4, 1, -14, ["neutralTalk", "nervous"], "shrugOut", talk=True)], cam([-.5, 4.3, 0], 20, -8, 4, .88), [], [crowd(8, [-8, -40, 8, -10], 0, 64, walk=.7, bothWays=True)], sfx=[("whoosh", 0)])
shot(4, "one", D(-72), [A("mayor", 0, 1, 0, ["angryTalk", "deadpan"], "pointUp"), A("worker", -5, 0, 14, "deadpan"), A("teach", 5, 0, -14, "worried")], cam([0, 5.8, 0], 20, 6, 2, .84), [item("sign", (0, 3.6, -3.4), text="ONE RULE", size=.72)], [crowd(14, [-10, -18, 10, -7], 0, 65, mood="worried")], sfx=[("hit", 0), ("crowdlow", 0)])
shot(4, "never2", D(-72), [], cam([0, 7.9, -3], 17.5, -6, 1, .84), [item("sign", (0, 3.4, -3.4), size=.72, text="NOTHING ALIVE", bg="#a8261f", fg="#fff1cf")], sfx=[("hit", 0), ("hitlow", 10)], sh=([0, 6, -3], 18))
# 5 weird part
shot(5, 0, CV("H_GOLD", 14), [A("kid", 0, 0, 0, ["eyesClosedTalk", "neutralTalk"], "shush", talk=True)], cam([0, 3.9, 0], 10.4, -10, 2, .84), sfx=[("riser", 0), ("hum", 0)])
shot(5, "one", giant([-150, 0, 330], "H_DAWN", hill=0, cottage=[-164, 296, .25], cliff=620), [], cam([0, 1.9, 0], 10, 14, 15, .8), [item("mound", (0, 0, 0), size=1.1, cross="BUTTON"), bits((0, 5, 0), box=[18, 10, 10], n=24, colors=["#ffffff", "#ffd7e2"])], sfx=[("wind", 0), ("chordlow", 0)], sh=([0, 1, 0], 16))
shot(5, "grandma's", D(-6, "H_GOLD"), [A("gran", 0, -.4, 0, ["worried", "blank"], "holdLow")], cam([0, 4.2, .6], 9.6, 10, 2, .8), [item("photo", (0, 3.2, 1.8), pitch=-26, size=.72)], sfx=[("memory", 0)])
# 6 button
GD = lambda look="H_DAY", **p: giant([-150, 0, 330], look, hill=0, cottage=[-164, 296, .25], cliff=620, **p)
shot(6, 0, GD(), [A("girl", -2.6, -.6, 30, ["bigHappy"], "kneel")], cam([-.6, 2.3, .4], 11, -10, 8, .8), [item("button", (1.2, 0, 1), yaw=-30), bits((0, 6, 0), box=[22, 12, 14], n=20, colors=["#fff", "#ffe066", "#ffb0c8"])], sfx=[("day", 0), ("ding", 8)], sh=([0, 2, 0], 20))
shot(6, "one", GD("H_GOLD", autumn=1), [A("girl", 0, 0, 0, ["neutralTalk", "worried"], "holdLow")], cam([0, 3.5, .4], 12, 10, 4, .84), [item("button", (0, 2.5, 1.8), size=.55), bits((0, 8, 0), box=[30, 18, 18], n=70)], sfx=[("wind", 0)], sh=([0, 2, 0], 20))
shot(6, "he", GD("H_GOLD", autumn=1), [], cam([0, 1.2, .6], 8.4, 26, 12, .8), [item("button", (0, 0, 0), cold=1, yaw=10), bits((0, 5, 0), box=[16, 10, 12], n=40)], sfx=[("chordlow", 0), ("wind", 0)], sh=([0, 1, 0], 14))
shot(6, "stopped", GD("H_GOLD", autumn=1), [A("girl", 0, 0, 0, ["worried", "worried"], "hug")], cam([0, 3.6, 0], 9, -8, 2, .84), [item("button", (0, 2.9, 1.5), size=.5, cold=1), bits((0, 8, 0), box=[26, 18, 14], n=50)], sfx=[("heartstop", 0)], sh=([0, 2, 0], 18))
shot(6, "so", GD("H_NIGHT", night=1, autumn=1, lit=1), [A("girl", -2.2, -.4, 40, ["worried"], "dig")], cam([-.4, 2.4, .6], 13, 12, 10, .84), [item("mound", (1, 0, 1.2), cross="BUTTON"), item("spade", (-.6, 2, 1), pitch=26, yaw=40)], sfx=[("dig", 2), ("dig", 20), ("night", 0)], sh=([0, 2, 0], 20))
shot(6, "cried", GD("H_NIGHT", night=1, autumn=1, lit=1), [A("girl", 0, 0, 0, ["worried"], "sad")], cam([.2, 3.0, 0], 10, -14, 3, .84), [item("mound", (2.9, 0, -.4), cross="BUTTON"), rain((0, 10, 2), (36, 26, 20), 900)], sfx=[("rain", 0), ("sadv", 0)], sh=([0, 2, 0], 18))
# 7 the river
OLD = dict(night=1, houses=0, cliff=620, glow=0)
shot(7, 0, giant([-150, 0, 200], "H_STORM", hill=0, night=1, lit=1, cottage=[-164, 166, .2], flood=[[0, -215], [40, -168]]), [A("girl", 0, 2, 0, ["hollowShock"], "dropBack")], cam([-10, 7, -10], 42, 22, 9, .86), [rain((0, 14, 0), (70, 40, 50), 2400)], sfx=[("thunder", 0), ("river", 0), ("rain", 0)], sh=([-6, 4, -6], 50))
shot(7, "river", giant([-150, 0, 200], "H_STORM", hill=0, night=1, lit=1, cottage=[-164, 166, .2], flood=[[0, -175], [26, -142]]), [A("girl", 3, 4, 20, ["scream"], "runLeaning", to=[6, 9]), A("maya", -2, 2, 20, "scream", "runLeaning", to=[1, 8])], cam([0, 4, 3], 18, 10, 5, .96), [rain((0, 12, 4), (50, 30, 34), 2000)], sfx=[("river", 0), ("panic", 0), ("run", 0)], sh=([0, 3, 4], 30))
shot(7, "everybody", giant([-40, 0, 178], "H_STORM", **OLD), [], cam([24, 16, -40], 78, 14, 6, .86), [rain((0, 20, 10), (90, 50, 60), 2600)], [crowd(34, [-20, -18, 44, 22], 180, 13, run=True, walk=1, oneWay=True, mood="panic")], sfx=[("panic", 0), ("run", 0), ("thunder", 10)], sh=([0, 10, -10], 80))
shot(7, "in", giant([-70, 0, 160], "H_STORM", **OLD), [A("girl", 0, 0, 180, "scream", "runLeaning", to=[0, -7]), A("baker", -4, 2, 180, "scream", "runLeaning", to=[-4, -5]), A("teach", 4, 3, 180, "scream", "runLeaning", to=[4, -4])], cam([0, 5, -4], 20, 14, 4, .92), [rain((0, 12, 4), (50, 30, 34), 2000)], [crowd(14, [-14, -12, 14, 6], 180, 14, run=True, walk=1, oneWay=True, mood="panic")], sfx=[("run", 0), ("rain", 0)], sh=([0, 4, -4], 34))
shot(7, "and", WID("H_DAWN", houses=0, glow=0), [], cam([0, 30, 0], 400, 34, 13, .88), [], sfx=[("memory", 0)], sh=BIG)
shot(7, "that's", WID("H_DAY"), [], cam([0, 34, 0], 400, 28, 13, .74), [], sfx=[("chord", 0), ("day", 0)], sh=BIG)
# 8 no hill
shot(8, 0, D(-26), [A("gran", 0, 0, 0, ["neutralTalk", "deadpan"], [(I(8, "no"), "pointUp")], talk=True)], cam([0, 4.1, 0], 11, -10, 2, .84), [], [crowd(10, [-8, -50, 8, -10], 0, 66, walk=.8, bothWays=True)], sfx=[("day", 0)])
shot(8, "there", D(-26, "H_GOLD"), [], cam([0, 4, 0], 7.4, 4, 4, .78), [item("photo", (0, 4, 0), size=1, turn=.14)], sfx=[("sparkle", 2), ("riser", 0)], sh=([0, 4, 0], 12))
shot(8, "people", D(-26), [A("baker", -3, 0, 16, ["smug", "laugh"], "shrugOut", talk=True), A("teach", 1, -.6, -4, ["happyArcs"], "rest"), A("ode", 4.4, 0, -18, ["laugh"], "shrugOut")], cam([.4, 4.3, 0], 16, 6, 3, .86), [say("You were SIX!", [-1, 8.6, 1], 6, 1.6, f0=8)], sfx=[("laugh", 4), ("pop_a", 8)])
# 9 every evening
shot(9, 0, D(20, "H_GOLD"), [A("gran", -1.8, -2, 0, ["happyArcs"], "walk", to=[-1.8, 3]), A("kid", 2, -4, 0, ["deadpan"], "walk", to=[2, 1])], cam([0, 5, -2], 20, 12, 7, .9), [BAG(2, 1, 1.2, follow=0, keys=[{"f": 0, "at": [2, 2.4, -2.9, 0]}, {"f": 50, "at": [2, 2.4, 2.1, 0]}])], [crowd(6, [-9, -40, 9, -14], 0, 67, walk=.6)], sfx=[("steps", 0), ("day", 0)])
shot(9, "she", CV("H_GOLD", 26), [A("gran", -2.4, 2, 180, "happyArcs", "walk", to=[-2.4, -4]), A("kid", 2.4, 5, 180, "blank", "walk", to=[2.4, -1])], cam([0, 12, -14], 50, 10, 4, .84), [{"type": "mist", "color": "#ffe0b8", "at": [0, 1, -24], "box": [30, 6, 14], "opacity": .3}], sfx=[("memory", 0), ("steps", 0)], sh=([0, 10, -12], 64))
shot(9, "cave", CV("H_GOLD", 5), [A("gran", -2.4, 0, 168, ["happyArcs"], "holdLow")], cam([-1, 4.6, -4], 17, -26, 4, .84), [item("lettuce", (-2, 2.3, -1.9), size=.95), {"type": "mist", "color": "#ffdcb0", "at": [0, 1, -8], "box": [26, 5, 10], "opacity": .32}], sfx=[("hum", 0)], sh=([0, 4, -4], 30))
shot(9, "in", CV("H_GOLD", 5), [A("gran", 0, 0, 0, ["neutralTalk", "happyArcs"], "rest", talk=True)], cam([0, 4.1, 0], 9.8, 8, 2, .84), [{"type": "mist", "color": "#ffdcb0", "at": [0, 1, -8], "box": [26, 5, 8], "opacity": .3}], sfx=[("memory", 0)], sh=([0, 4, -3], 26))
shot(9, "and", CV("H_GOLD", 12), [A("kid", 0, 0, 0, ["deadpan"], "holdLow")], cam([0, 3.8, .3], 10, -6, 3, .84), [BAG(0, 2.6, 1.8)], sfx=[("tuba", 2)], sh=([0, 4, -3], 26))
# 10 salad
shot(10, 0, D(8, lit=.9), [A("maya", -3.6, .6, 30, ["laugh", "bigHappy"], "point"), A("leo", 3.8, .4, -30, ["bigHappy", "laugh"], "point"), A("zed", 1, -2.4, -4, ["laugh"], "cheerLoop"), A("kid", 0, 2.6, 0, ["deadpan"], "rest")], cam([0, 4.3, .6], 14.5, 6, 4, .84), [item("lettuce", (0, 5.35, 2.5), size=.62), say("SALAD!", [0, 8.9, 1], 5.4, 1.8, f0=12, bg="#8fdc4a")], [crowd(8, [-8, -20, 8, -7], 0, 68, mood="cheer")], sfx=[("laugh", 2), ("pop_a", 12)])
# 11 warm
shot(11, 0, CV("H_NIGHT", 12, night=1), [A("kid", -2.6, .4, 30, ["neutralTalk", "worried"], "rest", talk=True), A("gran", 2.4, -.4, -24, ["blank", "deadpan"], "rest")], cam([0, 4.2, 0], 18.5, -8, 3, .86), [{"type": "mist", "color": "#ffcf9a", "at": [0, 1, -10], "box": [26, 5, 8], "opacity": .3}], sfx=[("night", 0)], sh=([0, 4, -3], 30))
shot(11, "she", CV("H_NIGHT", 12, night=1), [A("gran", 0, 0, 0, ["deadpan", "neutralTalk"], "rest", talk=True)], cam([0, 4.3, 0], 9.2, 10, 1, .8), sfx=[("hum", 0)], sh=([0, 4, -3], 26))
shot(11, "why", CV("H_NIGHT", 24, night=1, heart=1), [A("kid", -2, 1, 180, "blank", "lookUp"), A("gran", 2.2, 1, 180, "blank", "rest")], cam([0, 11, -16], 46, 0, 2, .74), [{"type": "mist", "color": "#ffc98a", "at": [0, 1, -20], "box": [30, 7, 16], "opacity": .42}], sfx=[("breath", 0), ("hitlow", 6)], sh=([0, 10, -12], 60))
# 12 monday
shot(12, 0, D(-50, "H_DAWN"), [], cam([0, 12, -30], 62, 6, 10, .86), [], [crowd(16, [-8, -60, 8, 0], 0, 69, walk=.9, bothWays=True)], sfx=[("belltoll", 0), ("day", 0)], sh=DEEP(-10))
shot(12, "mister", D(-50, "H_NIGHT", **NT), [A("odepj", 0, 0, 0, ["angryTalk", "grittedAngry"], "holdFront")], cam([0, 3.9, .5], 11, -12, 3, .84), [item("clock", (0, 2.5, 2.1), size=.62, ring=0)], sfx=[("ringsmall", 0), ("night", 0)])
shot(12, "alarm", D(-50, "H_NIGHT", **NT), [A("odepj", -2.2, -.6, 40, ["grittedAngry", "smug"], "dig")], cam([-.2, 2.6, .8], 12.4, 14, 10, .84), [item("hole", (1.2, 0, 1.2)), item("clock", keys=[{"f": 0, "at": [1.2, 1.1, 1.2, 0]}, {"f": 34, "at": [1.2, -2.2, 1.2, 0]}], size=.6, ring=0), item("spade", (-.5, 2.1, .8), pitch=26, yaw=40)], sfx=[("ringsmall", 0), ("dig", 6), ("dig", 24)])
shot(12, "because", D(-50, "H_NIGHT", **NT), [A("odepj", 0, 0, 0, ["smug", "deadpan"], "rest")], cam([0, 3.9, 0], 9.6, 8, 2, .86), [item("mound", (3.1, 0, -.6), cross="CLOCK")], sfx=[("slap", 2)])
# 13 seven
TK = dict(x=0); shot(13, 0, D(-50, "H_DAWN", lit=.3), [], cam([0, 1.8, 0], 11, -10, 12, .82, shake=RUM(6, 24, 1.3)), [item("mound", (0, 0, 0), cross="CLOCK", size=1.2), bits((0, 2, 0), box=[8, 6, 6], n=40, up=1, speed=.03, size=.2, colors=["#8d6244", "#6b4630"])], sfx=[("rumble", 0), ("riser", 0)], sh=([0, 1, 0], 16))
shot(13, "as", street([0, 0, -60], "H_DAWN", lit=.3), [A("odepj", -2, 7, 176, "hollowShock", "dropBack"), A("kid", 3, 8, 186, "hollowShock", "lookUp")], cam([0, 17, -8], 48, 8, 1, .9), [item("clock", keys=[{"f": 0, "at": [0, -40, -18, 0]}, {"f": 16, "at": [0, 1, -18, 0]}], size=9.5)], sfx=[("grow", 0), ("boom", 14)], sh=([0, 14, -10], 60))
shot(13, "and", street([0, 0, -60], "H_DAWN", lit=.3), [], cam([0, 20, -18], 44, -12, -4, .7, shake=RUM(0, 60, 1.2)), [item("clock", (0, 1, -18), size=9.5, ring=0), rings((0, 18, -10), axis="z", starts=[0, 7, 14, 21, 28], r0=6, r1=40, w=.03, color="#ffe066", life=18)], sfx=[("ringbig", 0), ("boom", 0)], sh=([0, 16, -18], 60))
# 14 windows, ground
shot(14, 0, D(-20, "H_DAWN", broken=1, lit=0), [A("baker", -3, 0, 10, ["scream"], "earsShut"), A("teach", 2.6, .6, -10, ["scream"], "earsShut")], cam([0, 5.6, 0], 18, 12, 2, .84, shake=RUM(0, 30, 1.1)), [{"type": "prop", "kind": "shards", "at": [-9, 7, -2], "f0": 0, "size": 1.5}, {"type": "prop", "kind": "shards", "at": [9, 7, 1], "f0": 2, "size": 1.5}], sfx=[("glassbreak", 0), ("ringbig", 0)])
shot(14, "and", D(-20, "H_SHAKE", broken=1, lit=0, tilt=1), [A("kid", 0, 0, 0, ["hollowShock", "nervous"], "wobble")], cam([0, 3.4, 0], 12, -8, 3, .86, shake=RUM(4, 40, 1.4)), [], [crowd(10, [-8, -30, 8, -8], 0, 15, mood="panic")], sfx=[("silence", 0), ("rumble", 4), ("crackbig", 8)])
shot(14, "moved", D(-20, "H_SHAKE", broken=1, lit=0, split=[[0, 0], [24, .6]]), [], cam([0, 0, -4], 26, 20, 34, .84, shake=RUM(0, 40, 1)), [bits((0, 3, -4), box=[24, 8, 24], n=60, up=1, speed=.02, size=.2, colors=["#c9a27a", "#a87a4e"])], sfx=[("crackbig", 0), ("rumble", 0)], sh=([0, 1, -4], 34))
# 15 plates
SH = dict(broken=1, lit=0)
shot(15, 0, D(-36, "H_SHAKE", **SH, split=[[0, .3], [50, 1.3]]), [], cam([0, 0, -6], 44, 8, 48, .84, shake=RUM(0, 30, .8)), [], sfx=[("crackbig", 0), ("rumble", 0)], sh=([0, 1, -6], 50))
shot(15, "perfect", D(-36, "H_SHAKE", **SH, split=1.2), [A("leo", 0, 0, 0, ["hollowShock"], "wobble")], cam([0, 1.0, 0], 20, -20, 40, .84), [], sfx=[("creakbig", 0), ("sparkle", 6)], sh=([0, 1, 0], 30))
shot(15, "houses", D(-36, "H_SHAKE", **SH, split=[[0, .8], [30, 2.1]], tilt=1), [A("baker", -2.4, 2, 0, "scream", "runLeaning", to=[-2.4, 8]), A("maya", 2.6, 0, 0, "scream", "runLeaning", to=[2.6, 7])], cam([0, 6, -2], 24, 6, 5, .96, shake=RUM(0, 40, 1)), [], [crowd(12, [-8, -40, 8, -8], 0, 16, run=True, walk=1, oneWay=True, mood="panic")], sfx=[("creakbig", 0), ("panic", 0)], sh=([0, 4, 0], 40))
shot(15, "the2", WID("H_SHAKE", (0, 0, 150), z=[[0, 0], [60, 34]], up=[[0, .2], [40, 1]], steps=1), [], cam([0, 40, -140], 420, 62, 7, .88, shake=RUM(0, 60, .5)), [], sfx=[("step", 2), ("rumble", 0), ("chordlow", 0)], sh=([0, 30, -140], 190))
shot(15, "straight", WID("H_SHAKE", (0, 0, 560), z=[[0, 190], [60, 210]], up=1, steps=1, cliff=620), [], cam([0, 0, -150], 700, 62, 7, .9), [], sfx=[("hit", 0), ("wind", 0)], sh=([0, 20, -60], 190))
# 16 ropes
RP = lambda look="H_SHAKE", **p: giant([0, 0, 168], look, **{"up": .5, "steps": 1, "z": [[0, 0], [60, 10]], **p})
shot(16, 0, RP(), [A("mayor", 0, 14, 20, ["angryTalk", "grittedAngry"], "pointUp", talk=True)], cam([0, 9, 8], 30, 24, 3, .86), [item("cables", (0, 0, 0), n=7, gap=26)], [crowd(12, [-26, 2, 26, 8], 180, 17, mood="worried")], sfx=[("rope", 0), ("crowdlow", 0)], sh=([0, 8, 0], 60))
shot(16, "steel", RP(), [A("worker", -2.4, 30, 180, "grittedAngry", "pull"), A("worker2", 2.6, 30, 180, "grittedAngry", "pull")], cam([0, 12, 10], 62, 18, 6, .86), [item("cables", (0, 0, 0), n=7, gap=26)], sfx=[("creakbig", 0), ("strain", 0)], sh=([0, 10, 4], 70))
shot(16, "they", RP(), [A("mayor", 0, 30, 180, "hollowShock", "dropBack")], cam([0, 16, 4], 60, -14, 5, .88, shake=RUM(3, 24, 1.1)), [item("cables", (0, 0, 0), n=7, gap=26, f0=3, gapF=3)], sfx=[("snapr", 2), ("snapr", 7), ("snapr", 12), ("snapr", 17)], sh=([0, 12, 0], 70))
shot(16, "like", D(-60, "H_SHAKE", **SH), [A("mayor", 0, 0, 0, ["hollowShock", "nervous"], "holdLow")], cam([0, 3.9, .4], 11.4, 8, 2, .86), [item("limp", (0, 3.3, 2.1))], sfx=[("tuba", 2)])
# 17 diggers
shot(17, 0, giant([0, 0, 176], "H_SHAKE", up=1, steps=1, head=.25, z=[[0, 0], [60, 14]], headY=30), [], cam([0, 10, 4], 78, 24, 9, .84), [item("digger", (0, 0, 6), n=20, gap=10.5, size=1)], sfx=[("motor", 0), ("honk", 6)], sh=([0, 10, 0], 90))
shot(17, "pushed", giant([88, 0, 112], "H_SHAKE", up=1, steps=1, z=0), [A("worker", -7, 30, 176, ["grittedAngry"], "push")], cam([0, 11, 14], 46, 40, 5, .86, shake=RUM(0, 30, .7)), [item("digger", (0, 0, 24), n=2, gap=12)], sfx=[("motor", 0), ("strain", 0)], sh=([0, 8, 10], 54))
shot(17, "it", giant([88, 0, 112], "H_SHAKE", up=1, steps=1, z=[[0, 0], [40, 34]]), [], cam([0, 18, 20], 72, 30, 8, .9), [item("digger", keys=[{"f": 0, "at": [0, 0, 26, 0]}, {"f": 18, "at": [26, 4, 40, 70]}, {"f": 30, "at": [40, 1, 52, 110]}], n=2, gap=12)], sfx=[("step", 6), ("crash", 10)], sh=([0, 10, 14], 80))
# 18 grandma
shot(18, 0, D(10, "H_SHAKE", **SH, tilt=1), [A("dentist", -2.8, 0, 0, "scream", "runLeaning", to=[-2.8, 9]), A("teach", 2.6, -2, 0, "scream", "runLeaning", to=[2.6, 7]), A("ode", 0, -5, 0, "scream", "runLeaning", to=[0, 4])], cam([0, 4.8, 3], 19, 6, 3, 1.0, t2=[0, 4.8, 9]), [], [crowd(24, [-8, -40, 8, -7], 0, 18, run=True, walk=1, oneWay=True, mood="panic")], sfx=[("panic", 0), ("run", 0)], sh=([0, 3, 2], 34))
shot(18, "but", D(-6, "H_SHAKE", **SH), [A("kid", 0, 0, 0, ["hollowShock", "scream"], "dropBack")], cam([0, 3.9, 0], 11, -10, 2, .76), [], [crowd(10, [-8, -24, 8, -6], 0, 19, run=True, walk=1, oneWay=True, mood="panic")], sfx=[("gasp", 0), ("heart", 0)])
shot(18, "still", giant([0, 0, 150], "H_STORM", night=1, lit=.2, heart=1, up=.02), [A("kid", 0, 10, 180, "scream", "runLeaning", to=[0, 0])], cam([0, 12, -14], 50, 8, 3, .8, shake=RUM(0, 30, .6)), [{"type": "mist", "color": "#ffc98a", "at": [0, 1, -20], "box": [30, 7, 16], "opacity": .4}], sfx=[("hitlow", 0), ("run", 0), ("rumble", 0)], sh=([0, 10, -10], 60))
# 19 the wall
shot(19, 0, INS(heart=1), [A("kid", 2.6, 8, 190, "blank", "walk", to=[2.2, 1]), A("gran", -1.2, -8.2, 172, "blank", "earWall")], cam([0, 6.4, -6], 25, 12, 4, .82), [], sfx=[("steps", 0), ("heart", 0)], sh=([0, 4, -4], 30))
shot(19, "with", INS(heart=1), [A("gran", 0, -8.0, 120, ["sleep3", "happyArcs"], "earWall", blink=False)], cam([.2, 4.5, -8.6], 10, 44, 2, .82), [], sfx=[("heart", 0)], sh=([0, 4, -8], 18))
shot(19, "listen", INS(heart=1), [A("gran", -1.6, -7.4, 30, ["happyArcs", "neutralTalk"], "shush", talk=True), A("kid", 2.4, -5.8, 210, ["blank"], "cupEar")], cam([0, 4.2, -7], 12.6, 10, 2, .86), [], sfx=[("memory", 0)], sh=([0, 4, -7], 20))
# 20 boom
shot(20, 0, INS(heart=2.4), [], cam([0, 7, -11], 21, 0, 0, .8), [rings((0, 6, -9), axis="z", starts=[3], r0=2, r1=17, w=.05, color="#ffb05a", life=16)], sfx=[("heartbig", 2)], sh=([0, 6, -10], 26))
shot(20, 1, INS(heart=2.4), [A("kid", 0, -4, 0, ["hollowShock"], "rest")], cam([0, 4.0, -4], 9.4, -6, 0, .84), [rings((0, 5, -9), axis="z", starts=[2], r0=2, r1=17, w=.05, color="#ffb05a", life=16)], sfx=[("heartbig", 1)], sh=([0, 4, -5], 20))
# 21 not a cave
shot(21, 0, CV("H_STORM", 30, night=1, lit=.15, heart=1), [A("kid", -2, 2, 0, ["hollowShock"], "dropBack"), A("gran", 2.4, 2, 0, ["happyArcs"], "rest")], cam([0, 9, -8], 30, 4, 2, 2.3, t2=[0, 24, -30], ease="linear"), [{"type": "mist", "color": "#ffc98a", "at": [0, 1, -26], "box": [30, 7, 12], "opacity": .36}], sfx=[("reveal", 0), ("boom", 4)], sh=([0, 14, -14], 80))
# 22 tortoises
shot(22, 0, INS(heart=1), [A("gran", 0, -4, 0, ["neutralTalk", "happyArcs"], "rest", talk=True)], cam([0, 4.2, -4], 10, 8, 2, .84), sfx=[("memory", 0), ("heart", 0)], sh=([0, 4, -5], 20))
shot(22, "they", GD("H_GOLD", autumn=1), [], cam([0, 1.3, .2], 8, 22, 12, .8), [item("button", (0, 0, 0), cold=1, yaw=14), old("zzz", (1.2, 2.6, 1.4)), bits((0, 5, 0), box=[16, 10, 12], n=36)], sfx=[("snore", 2), ("ding", 0)], sh=([0, 1, 0], 14))
# 23 he did come back
shot(23, 0, GD("H_NIGHT", night=1, autumn=1, lit=1), [], cam([0, 1.7, 0], 12, 10, 12, .84, shake=RUM(4, 24, 1)), [item("mound", (0, 0, 0), cross="BUTTON", size=1.2), rain((0, 10, 2), (36, 26, 20), 700)], sfx=[("rumble", 0), ("memory", 0)], sh=([0, 1, 0], 16))
shot(23, "that", giant([0, 0, 0], "H_STORM", night=1, houses=0, glow=0), [], cam([0, 26, 0], 380, 36, 10, .82), [rain((0, 60, 150), (200, 140, 60), 1600)], sfx=[("grow", 0), ("thunder", 6)], sh=BIG)
shot(23, "bigger", giant([0, 0, 0], "H_SHAKE", up=[[0, 0], [14, 1]], head=[[0, 0], [16, 1]], eye=[[8, 0], [22, 1]]), [], cam([0, 34, 60], 330, 24, 3, .84), [], sfx=[("boom", 0), ("chord", 6)], sh=([0, 30, 40], 210))
# 24 button
shot(24, 0, D(-20, "H_GOLD", **SH), [A("kid", 0, 0, 0, ["neutralTalk", "hollowShock"], "rest", talk=True)], cam([0, 3.9, 0], 10, 8, 2, .86), sfx=[("riser", 0)])
shot(24, "we2", giant([0, 0, 230], "H_GOLD", up=1, head=1, eye=[[0, .2], [14, 1]], headY=36), [A("kid", 0, 46, 180, "hollowShock", "lookUp"), A("gran", 6, 46, 184, "bigHappy", "armsUp")], cam([0, 40, -40], 250, 15, 1, .74, t2=[0, 40, -30]), [], sfx=[("reveal", 0), ("chord", 2), ("roarlow", 8)], sh=([0, 34, -30], 220))
# 25 awake, hungry, cliff
shot(25, 0, giant([0, 0, 195], "H_GOLD", up=1, head=1, eye=[[0, 0], [12, 1]], headY=34), [], cam([13, 42, -28], 52, 36, 2, .8), [], sfx=[("breath", 0), ("sparkle", 8)], sh=([0, 36, -30], 90))
shot(25, "he", giant([0, 0, 200], "H_GOLD", up=1, head=1, eye=1, headY=28, mouth=[[0, 0], [14, 1], [34, .2], [48, .9]]), [A("gran", 0, 26, 180, "worried", "lookUp")], cam([0, 24, -10], 92, 10, 0, .84), [say("SEVENTY YEARS", [0, 62, 10], 46, 11, f0=14, bg="#ffd24a")], sfx=[("stomach", 4), ("pop_a", 14)], sh=([0, 26, -20], 110))
shot(25, "and", WID("H_NIGHT", (0, 0, 560), night=1, z=[[0, 270], [90, 306]], up=1, head=1, eye=1, steps=1, cliff=620), [], cam([0, -6, -120], 640, 62, 6, .86), [], sfx=[("step", 2), ("step", 34), ("wind", 0)], sh=([0, 30, -150], 220))
# 26 one lettuce
shot(26, 0, EDGE("H_NIGHT", night=1, z=200), [A("kid", 0, 0, 0, ["neutralTalk", "worried"], "holdLow", talk=True)], cam([0, 3.7, .6], 10.4, -8, 3, .84), [item("lettuce", (0, 2.5, 1.9), size=.8)], sfx=[("night", 0), ("pop_b", 2)], sh=([0, 3, 0], 24))
shot(26, "for", EDGE("H_NIGHT", -60, night=1, z=[[0, 190], [60, 206]], headY=40), [A("kid", 0, 0, 180, "blank", "lookUp")], cam([0, 44, -90], 210, 10, 1, .84), [item("lettuce", (1.2, 2.4, -.6), size=.8)], sfx=[("step", 4), ("chordlow", 0)], sh=([0, 40, -80], 200))
# 27 bury
shot(27, 0, EDGE("H_NIGHT", -46, night=1, z=170, headY=40), [A("kid", 0, -4, 0, ["grittedAngry", "scream"], "runLeaning", to=[0, 8])], cam([0, 5.4, 0], 24, 16, 5, .98, t2=[0, 5.4, 10]), [], sfx=[("run", 0), ("step", 10)], sh=([0, 4, 2], 40))
shot(27, "to", EDGE("H_NIGHT", 16, night=1, z=170), [A("kid", 0, 4, 20, ["hollowShock"], "dropBack")], cam([0, 2, 4], 28, 58, 24, .86), [], sfx=[("wind", 0), ("rocks", 2)], sh=([0, 2, 0], 40))
shot(27, "and", EDGE("H_NIGHT", night=1, z=200), [A("kid", -2.2, -.6, 40, ["grittedAngry", "worried"], "dig")], cam([-.3, 2.5, .8], 12, 14, 9, .82), [item("hole", (1.2, 0, 1.2)), item("lettuce", keys=[{"f": 0, "at": [1.2, 1.2, 1.2, 0]}, {"f": 26, "at": [1.2, -1.2, 1.2, 0]}], size=.8)], sfx=[("dig", 2), ("dig", 16), ("hitlow", 24)], sh=([0, 2, 0], 20))
# 28 all night
shot(28, 0, WID("H_NIGHT", (0, 0, 560), night=1, z=[[0, 250], [60, 300]], up=1, head=1, eye=1, steps=1, cliff=620), [], cam([0, -6, -110], 620, 66, 3, .86), [], sfx=[("step", 2), ("step", 26), ("night", 0)], sh=([0, 30, -100], 220))
shot(28, "a", EDGE("H_NIGHT", 0, night=1, z=[[0, 290], [44, 310]], headY=40), [A("kid", 0, 4, 0, ["worried", "nervous"], "rest")], cam([0, 14, 0], 62, 10, 0, .84), [item("mound", (-4, 0, 2), size=1.2)], sfx=[("step", 8), ("heart", 0)], sh=([0, 14, -10], 90))
shot(28, "then", EDGE("H_NIGHT", 0, night=1, z=[[0, 336], [30, 350]], headY=30), [A("kid", 0, 4, 0, ["hollowShock"], "dropBack")], cam([0, 12, 0], 44, -8, 0, .86, shake=RUM(6, 20, .9)), [item("mound", (-4, 0, 2), size=1.2)], sfx=[("step", 6), ("heart", 0)], sh=([0, 12, -10], 80))
shot(28, "then2", giant([88, 0, CL - 4], "H_NIGHT", night=1, z=[[0, 470], [22, 498]], up=1, head=1, steps=1, cliff=CL), [], cam([0, 8, -6], 84, 54, 4, .84, shake=RUM(8, 20, 1.6)), [], sfx=[("step", 8), ("rocks", 9), ("riser", 0)], sh=([0, 6, -8], 80))
# 29 sunrise
shot(29, 0, EDGE("H_DAWN", 0, z=363, headY=32, eye=.9, lettuce=0), [A("kid", 4.6, 10, 14, ["worried", "blank"], "lookUp")], cam([3, 7, 2], 32, 10, 1, .84), [item("mound", (0, 0, 2), size=1.3)], sfx=[("chord", 0), ("day", 0)], sh=([0, 12, -4], 60))
shot(29, "so", EDGE("H_DAWN", 0, z=356, headY=34, lettuce=[[0, 1], [12, 30], [17, 27]], turn=0), [], cam([0, 18, -28], 270, 76, 6, .88, shake=RUM(2, 18, 1)), [bits((0, 10, 0), box=[70, 50, 60], n=80, up=1, speed=.03, size=1.1, colors=["#8d6244", "#97d45c", "#6b4630"])], sfx=[("grow", 0), ("boom", 11), ("chord", 14)], sh=([0, 20, -30], 150))
# 30 bite
shot(30, 0, EDGE("H_DAWN", 0, z=346, headY=34, lettuce=27, steps=None, eye=1.15), [], cam([0, 24, -28], 230, 72, 3, .8), [], sfx=[("silence", 0), ("breath", 4)], sh=([0, 20, -30], 130))
shot(30, "and", EDGE("H_DAWN", 0, z=[[0, 346], [14, 360]], headY=32, lettuce=27, steps=None, mouth=[[0, 0], [8, 1], [16, .1], [22, .6], [28, .1]], bite=[[12, 0], [16, .6]], eye=.8), [], cam([0, 24, -32], 205, 78, 2, .74), [bits((0, 24, -24), box=[24, 22, 24], n=50, up=0, speed=.02, size=1.0, colors=["#97d45c", "#79c24a", "#dcf3a0"])], sfx=[("crunchbig", 13), ("crunchbig", 25)], sh=([0, 20, -36], 110))
# 31 late
NS = lambda **p: giant([0, 0, 408], "H_DAWN", **{"z": 210, "up": .35, "head": 1, "headY": 7, "eye": .75, "cliff": 620, **p})
shot(31, 0, NS(), [A("gran", 0, 0, 180, ["happyArcs"], "walk", to=[0, -4.2])], cam([0, 15, -14], 62, 24, 3, .8), [], sfx=[("steps", 0), ("memory", 0)], sh=([0, 12, -12], 80))
shot(31, "hand", NS(), [A("gran", 0, -4.6, 172, ["happyArcs"], "noseHand")], cam([.4, 7, -6.4], 24, 64, 2, .8), [], sfx=[("breath", 0), ("chord", 0)], sh=([0, 6, -6], 34))
shot(31, "you're", NS(eye=.35), [A("gran", 0, -3.6, 20, "happyArcs", "rest")], cam([0, 4.5, -3.6], 10.6, 14, 1, .8), [], sfx=[("memory", 0), ("ding", 16)], sh=([0, 5, -5], 26))
# 32 summer
shot(32, 0, WID("H_DAY", (0, 0, 200), z=[[0, 0], [80, 40]], up=1, head=1, eye=1, steps=1, cliff=900, headY=38), [], cam([0, 36, -110], 400, 46, 7, .84), [], sfx=[("step", 4), ("step", 36), ("home", 0), ("day", 0)], sh=([0, 30, -130], 220))
BE = lambda dz=0, **p: giant([0, 0, 190 + dz], "H_DAY", **{"beach": 1, "cliff": 240, "up": .08, "head": 1, "headY": 14, "eye": .3, **p})
shot(32, "some", D(18, "H_DAWN"), [A("odepj", 0, 0, 0, ["sleep3", "hollowShock"], "armsUp", blink=False)], cam([0, 4.3, 0], 11, -12, 2, .88), sfx=[("yawn", 0), ("sea", 0)])
shot(32, "wake", BE(18), [A("odepj", -5, 4, 30, ["bigHappy"], "cheerLoop"), A("kid", 1.4, 6, 0, ["bigHappy", "neutralTalk"], "wave", talk=True), A("gran", 6, 3, -14, "happyArcs", "rest")], cam([2, 14, -4], 78, 56, 6, .84), [], [crowd(14, [-30, -6, 30, 2], 0, 20, mood="cheer", cheer=.7)], sfx=[("sea", 0), ("cheer", 0), ("chord", 0)], sh=([0, 12, -8], 70))
# 33 snooze
shot(33, 0, WID("H_GOLD", autumn=1, night=0, head=[[0, .8], [40, 0]], up=[[6, .3], [46, 0]], eye=[[0, .5], [20, 0]], headY=22), [], cam([0, 30, 40], 330, 26, 6, .84), [bits((0, 60, 190), box=[160, 110, 60], n=90, size=1.8)], sfx=[("yawnbig", 2), ("wind", 0)], sh=([0, 30, 30], 200))
shot(33, "so", CV("H_GOLD", 14, autumn=1), [A("kid", 0, 0, 0, ["neutralTalk", "smug"], [(I(33, "snooze"), "shrugOut")], talk=True), A("ode", -4, -1, 14, ["deadpan"], "rest"), A("gran", 3.8, -1, -12, ["happyArcs"], "rest")], cam([0, 4.0, 0], 12.6, -6, 3, .8), [old("zzz", (1.6, 8.6, -3), size=1.6), bits((0, 8, 2), box=[30, 18, 12], n=40)], sfx=[("snore", 0), ("tuba", 24), ("ding", 40)], sh=([0, 4, -3], 28))

SND = []
for i, s in enumerate(shots):
    t0 = W[s["cue"]]['s'] if i else 0; t1 = W[shots[i + 1]["cue"]]['s'] if i + 1 < len(shots) else W[-1]['e'] + 1.07
    for n, f in s.pop("x_sfx"): SND.append([n, round(t0 + f / 30, 3), round(t1 - t0 - f / 30, 3)])
json.dump(SND, open(H + '/sounds.json', 'w')); json.dump(CAST, open(OUT + '/cast.json', 'w'))
json.dump({"audio": "", "width": 1080, "height": 1920, "names": ["Button"], "shots": shots}, open(OUT + '/story.json', 'w'))
print(len(shots), 'shots', len(SND), 'sounds', 'longest', max((round((W[shots[i + 1]["cue"]]['s'] if i + 1 < len(shots) else W[-1]['e']) - W[s["cue"]]['s'], 2), s["id"]) for i, s in enumerate(shots)))
