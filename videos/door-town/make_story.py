"""Shot list for the door town. usage: make_story.py <project dir>  -> story.json, words.json, cast.json"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
T = json.load(open(H + '/timing.json')); W = T['words']
json.dump({"speech_end": W[-1]['e'], "words": [{"w": w['w'], "t": w['s'], "end": w['e']} for w in W]}, open(OUT + '/words.json', 'w'))
def C(skin, hair, hc, torso, sl, legs): return {"skin": skin, "hair": {"style": hair, "color": hc}, "outfit": {"torso": torso, "sleeves": sl, "legs": legs}}
P = lambda c: {"kind": "plain", "color": c}; ST = lambda a, b, n=6: {"kind": "stripes", "color": a, "color2": b, "bands": n}; PL = lambda a, b: {"kind": "plaid", "color": a, "color2": b}; CO = lambda a, b: {"kind": "coat", "color": a, "trim": b}; VA = lambda a, b, c: {"kind": "varsity", "color": a, "strip": b, "trim": c}
S = lambda c, l=1, cuff=None: {"color": c, "length": l, **({"cuff": cuff} if cuff else {})}
CAST = {
 "kid": C("#c98d63", "curly", "#2a1812", ST("#2fb5a8", "#fff1d2", 5), S("#2fb5a8", .5), S("#8a3140", .55) | {"shoes": "#ffcf3a"}),
 "kidpj": C("#c98d63", "curly", "#2a1812", ST("#5b86e0", "#eef4ff", 9), S("#5b86e0", 1, "#eef4ff"), S("#5b86e0") | {"shoes": "#ff8f3a"}),
 "mom": C("#c98d63", "long", "#7a2f1c", CO("#ffc22e", "#fff4d0"), S("#ffc22e", 1, "#fff4d0"), S("#3a5a7a") | {"shoes": "#8a3140"}),
 "mommud": C("#b98058", "long", "#5a2618", PL("#c99a35", "#6b4a2c"), S("#a87c34", 1, "#5e4128"), S("#43392f") | {"shoes": "#33241a"}),
 "dad": C("#d9a478", "sidePart", "#2f1d16", PL("#a83a34", "#ffd9a0"), S("#a83a34"), S("#3a4668") | {"shoes": "#3a231c"}),
 "dadpj": C("#d9a478", "sidePart", "#2f1d16", CO("#3f7a5a", "#e9dcb0"), S("#3f7a5a", 1, "#e9dcb0"), S("#d9cfae") | {"shoes": "#6a4030"}),
 "tess": C("#f0c8a0", "ponytail", "#f2c94c", VA("#8f3ac0", "#ffffff", "#ffcf3a"), S("#ffffff", 1, "#8f3ac0"), S("#2a2f55") | {"shoes": "#ff5f8f"}),
 "tesspj": C("#f0c8a0", "ponytail", "#f2c94c", ST("#c79af0", "#fff4ff", 7), S("#c79af0", 1, "#ffffff"), S("#c79af0") | {"shoes": "#ff5f8f"}),
 "ben": C("#e2b78e", "beanie", "#e2483d", PL("#7a5a3a", "#4a3a2a"), S("#6a5238"), S("#3a332c") | {"shoes": "#2a2018"}),
 "mayor": C("#efbf9c", "tallHat", "#7a3f78", CO("#7a3f78", "#ffd24a"), S("#7a3f78", 1, "#ffd24a"), S("#2e2440") | {"shoes": "#141018"}),
 "mayorpj": C("#efbf9c", "beanie", "#7a3f78", ST("#e8c9ea", "#7a3f78", 8), S("#e8c9ea", 1, "#7a3f78"), S("#e8c9ea") | {"shoes": "#ffd24a"}),
 "police": C("#8a5a3a", "flatCap", "#22386e", CO("#2f4f9a", "#ffd24a"), S("#2f4f9a", 1, "#ffd24a"), S("#22305a") | {"shoes": "#141018"}),
 "teacher": C("#f0d2b4", "bun", "#17120f", PL("#3f8f5a", "#ffe9b0"), S("#ffe9b0"), S("#5a3a5e") | {"shoes": "#2a1c22"}),
 "pizza": C("#a86f4a", "flatCap", "#e23b30", VA("#e23b30", "#fff4e0", "#fff4e0"), S("#fff4e0", .5, "#e23b30"), S("#2f3a4a") | {"shoes": "#ffffff"}),
 "granny": C("#e8c6a2", "bun", "#e6e2de", PL("#e77fa0", "#fff0f4"), S("#fff0f4"), S("#7a5a8a") | {"shoes": "#ff7fa8"}),
 "grandson": C("#e8c6a2", "bob", "#8a4a28", PL("#5a7a4a", "#3c4a30"), S("#5a7a4a"), S("#3f3a30") | {"shoes": "#2a2018"}),
 "boy": C("#6f452c", "spikyTop", "#1c1210", P("#ff8f3a"), S("#ff8f3a", .45), S("#2f5a8a", .55) | {"shoes": "#f4f4f4"}),
 "girl": C("#e8c6a2", "bob", "#17120f", ST("#ff5f8f", "#ffffff", 6), S("#ff5f8f", .5), S("#ffffff", .8) | {"shoes": "#ff5f8f"}),
}
r2 = math.radians
def cam(t, d, az=0, el=4, push=.86, t2=None, az2=None, el2=None, fov=47, ease="linear", shake=None, whip=0, d2=None):
    def pos(t, d, az, el): return [round(t[0] + d * math.sin(r2(az)) * math.cos(r2(el)), 3), round(t[1] + d * math.sin(r2(el)), 3), round(t[2] + d * math.cos(r2(az)) * math.cos(r2(el)), 3)]
    t2 = t2 or t; az2 = az if az2 is None else az2; el2 = el if el2 is None else el2; dd = d2 or d * push
    k = [{"u": 0, "pos": pos(t, d, az, el), "target": t}, {"u": 1, "pos": pos(t2, dd, az2, el2), "target": t2, "ease": ease}]
    if whip:  # already swinging when the shot starts
        s = [t[0] + whip * math.cos(r2(az)), t[1], t[2] - whip * math.sin(r2(az))]; k = [{"f": -1, "pos": k[0]["pos"], "target": s}, {"f": 5, "pos": k[0]["pos"], "target": t, "ease": "easeOutCubic"}, k[1]]
    return {"fov": fov, "keys": k, **({"shake": shake} if shake else {})}
RUM = lambda a, n, v=.35: [{"f0": a, "f1": a + n, "ampDeg": [v * .6, v], "mode": "random", "decay": .93}]
def A(ch, x, z, yaw=0, faces="neutralTalk", clips=(), **k):
    if isinstance(faces, str): faces = [faces]
    fl = [{"f": 0, "v": faces[0]}] + [({"word": f[0], "v": f[1]} if isinstance(f, tuple) else {"f": 14, "v": f}) for f in faces[1:]]
    cl = [({"clip": c[1], "word": c[0]} if isinstance(c, tuple) else {"clip": c, "at": -60}) for c in ([clips] if isinstance(clips, str) or (clips and isinstance(clips[0], int)) else clips)]
    return {"character": ch, "pos": [x, z], "yaw": yaw, "faces": fl, "clips": cl, **k}
def crowd(n, area, facing=0, seed=3, **k): return {"palette": k.pop("pal", "day"), "count": n, "area": area, "facing": facing, "seed": seed, **k}
def town(o, look="D_DAY", **p): return {"set": "doorTown", "setParams": {"origin": o, **p}, "look": look}
def hall(kind="home", look="D_ROOM", **p): return {"set": "hall", "setParams": {"kind": kind, **p}, "look": look}
def night(o, look="D_NIGHT", **p): return town(o, look, **{"night": 1, **p})
def aids(a, i): return {"type": "aids", "pos": a["pos"], "yaw": a.get("yaw", 0), "follow": i}
def caller(x, z, yaw=0, **k): return {"type": "caller", "at": [x, 0, z], "yaw": yaw, **k}
def say(text, at, w=5, hh=1.4, **k): return {"type": "bubble", "text": text, "at": at, "w": w, "hh": hh, **k}
def prop(kind, at, **k): return {"type": "prop", "kind": kind, "at": at, **k}
def fr(i, cue): return round(W[i]['s'] * 30) - round(W[cue]['s'] * 30)
def kn(cue, words=(144, 145, 146, 147)): return [fr(i, cue) for i in words]
mist = lambda **k: {"type": "mist", **k}
shots = []; pops = 0
def shot(cue, scene, actors, camera, vfx=(), crowds=(), sfx=(), sh=None, **k):
    d = W[min(cue + 1, len(W) - 1)]; shots.append({"id": f"s{len(shots):02d}_{cue}", "cue": cue, **scene, "actors": list(actors), "camera": camera, "vfx": list(vfx), "crowds": list(crowds), "shadow": {"focus": sh[0], "extent": sh[1]} if sh else {"focus": [camera["keys"][-1]["target"][0], 2, camera["keys"][-1]["target"][2]], "extent": 24}, "x_sfx": list(sfx), **k})
near = [0, 2, 0], 26
GATE = 64; PORCH = [-13.6, 0, 46]  # our house: number 3, yellow door, the last one before the woods. The door is at x = -3.4 and faces +x
porch = lambda look="D_NIGHT", **p: town(PORCH, look, **({"night": 1, "lights": [[-13, 7, 44, 60]]} if look in ("D_NIGHT", "D_WOODS") else {}) | p)
street = lambda z, look="D_DAY", **p: town([0, 0, z], look, **p)
woods = lambda z, look="D_WOODS", **p: town([0, 0, z], look, night=1, hills=False, gate=False, leaves=False, **p)
MOON = [40, 120, -330, 30]; WMOON = [-34, 96, 300, 26]

# 1 hook
shot(0, porch(), [], cam([-1, 6.6, 0], 23, 62, 1, .86, az2=70), [caller(0.2, 0, -90, dark=.55, call=1), say("It's Mom! Open up!", [2.4, 14.6, 1.8], 8, 2, tail=-1), mist(at=[0, 0, 0], box=[30, 2, 30], opacity=.14)], sfx=[("night", 0), ("knock3", 2)], sh=near)
a = [A("dadpj", 1.5, 0.6, 20, ["worried"], "holdFront", look=[-.05, 0]), A("kidpj", -1.4, 1.2, -6, "worried", "holdFront", look=[.05, 0])]
shot(4, hall(locks=2, knock=[2, 8, 14]), a, cam([0, 4.2, 0], 15.5, 0, 3, .86), sfx=[("knock3", 0)], sh=near)
shot(9, hall(locks=2), [A("kidpj", 0, 0, 8, ["worried", (12, "nervous")], "holdFront")], cam([0, 4.2, 0], 8.4, 8, 1, .88), [say("Sweetie?", [2.3, 6.9, -4.5], 4, 1.3, tail=-.6, f0=4)], sfx=[("hum", 0)], sh=near)
# you see
SUN = lambda z, **p: town([0, 0, z], "D_SUNSET", lit=.9, **p)
shot(15, SUN(-20, open={"1": [-1.3, -20], "3": 1.2, "12": 1.2, "14": 1.1}), [A("granny", -2.0, -2, 0, "worried", "runLeaning", to=[-2.2, 5]), A("boy", 1.9, -5, 0, "scream", "runLeaning", to=[2.0, 4]), A("teacher", 0, -11, 0, "worried", "runLeaning", to=[0, -1])], cam([0, 4.4, 2], 16, -8, 4, .92, t2=[0, 4.2, 4]), crowds=[crowd(14, [-8, -70, 8, -14], 0, 5, walk=1, run=True, mood="worried", bothWays=True)], sfx=[("bellfar", 0), ("steps", 0)], sh=near)
shot(19, woods(96, moon=WMOON), [], cam([0, 7.4, 0], 27, 180, -3, .82), [{"type": "caller", "dark": .5, "yaw": 180, "size": .95 + i * .05, "keys": [{"f": -10, "at": [x, 0, z + 9]}, {"f": 60, "at": [x * .9, 0, z]}]} for i, (x, z) in enumerate(((0, 0), (-5.4, 9), (5.6, 7), (-2.4, 20), (3.6, 24), (-8, 28)))] + [mist(at=[0, 0, 10], box=[50, 4, 50], opacity=.3, color="#7fc0e8")], sfx=[("callers", 0), ("hum", 0)], sh=([0, 4, 4], 34))
shot(26, woods(84, moon=WMOON), [], cam([0, 9.4, 0], 15.5, 176, 0, .88), [caller(0, 0, 180, dark=.42, call=1, tilt=.16), say("Hello, dear!", [-2.0, 14.0, -2], 5, 1.4, f0=0, bg="#ffe08a"), say("Woof! Woof!", [2.1, 9.0, -3], 4.4, 1.3, f0=12, bg="#9fe8ff"), say("Help me!", [-2.6, 6.6, -3], 4, 1.3, f0=24, bg="#ffa8b8"), mist(at=[0, 0, 6], box=[40, 3, 30], color="#7fc0e8")], sfx=[("pop_a", 2), ("woof", 12), ("pop_b", 24)], sh=([0, 6, 0], 22))
SCH = town([50, 0, -146], "D_DAY"); shot(31, SCH, [A("teacher", 0, 0, -58, ["bigHappy", "smug"], "point"), A("girl", 1.6, -5, -70, "happyArcs"), A("boy", 2.6, 4.4, -80, "dotSmile", "wave")], cam([0.6, 4.4, 0], 13.5, -66, 3, .88), [prop("note", [-1.7, 5.9, 1.6], yaw=-66, text="A+", w=1.5, hh=1.1)], sfx=[("day", 0), ("pop_a", 0)], sh=near)
shot(37, hall(), [A("kidpj", 0.2, -0.4, 14, ["nervous", (40, "blank")], [(38, "armsUp")])], cam([0.2, 4.6, -1], 11.8, 6, 3, .88), [say("Homework, please.", [0.3, 10.6, -6.6], 7, 1.7, bg="#ffe08a"), prop("note", [-0.25, 6.25, 1.2], yaw=6, text="2+2=5", w=1.4, hh=1)], sfx=[("knock3", 0), ("tuba", 14)], sh=near)
shot(42, hall(locks=2, knock=[0, 6]), [A("dadpj", 2.0, .4, -20, ["deadpan"], look=[-.05, 0]), A("kidpj", -1.6, .8, 14, ["deadpan", (47, "blank")], look=[.05, 0])], cam([0, 4.7, -1], 14.4, -8, 4, .88), [say("Pizza?", [0, 8.9, -6.4], 4.4, 1.7, bg="#ffd0c4")], sfx=[("ding", 0)], sh=near)
shot(49, hall(locks=2), [A("kidpj", -2.9, -5.0, 60, ["blank", "worried"], "lookDown")], cam([-.6, 3.2, -6.4], 10, 14, 12, .86), [say("Please...", [1.2, 6.3, -6.8], 3.8, 1.2, bg="#ffd0c4", tail=-.6), prop("pizzas", [0, 0.06, -6.7], n=1, size=.9)], sfx=[("slide", 0), ("tuba", 12)], sh=([0, 2, -5], 20))
# the rule
GT = town([0, 0, 58], "D_SUNSET", night=0); k = A("kid", 0, 0, 180, ["angryTalk", "deadpan"], (56, "pointUp"), talk=True); shot(53, GT, [k], cam([0, 5.6, 0], 13.5, 180, 0, .9), [aids(k, 0)], sfx=[("hit", 0)], sh=near)
shot(57, woods(82, moon=WMOON), [], cam([0, 8.6, 0], 18, 184, -2, .84), [caller(-3.4, 2, 172, dark=.5, call=1), caller(3.6, 6, 190, dark=.55, call=1), say("Tess...", [-2.0, 13.6, -1], 3.4, 1.2, bg="#ffe08a"), say("Mayor!", [2.4, 11.4, -1], 3.4, 1.2, f0=8, bg="#9fe8ff"), mist(at=[0, 0, 10], box=[40, 3, 30], color="#7fc0e8")], sfx=[("callers", 0)], sh=([0, 6, 0], 22))
shot(62, hall(locks=3), [], cam([.6, 4.3, -8], 8.2, 14, 2, .78), sfx=[("clunk", 0), ("clunk", 8), ("clunk", 16)], sh=([0, 3, -6], 16))
G8 = [13.6, 0, 37]; g8 = lambda look="D_NIGHT", **p: town(G8, look, **({"night": 1, "lights": [[12.5, 5, 37, 90]]} if look == "D_NIGHT" else {}) | p)
shot(66, g8(open={"11": 1.5}), [A("granny", 2.6, 0, -90, ["blank", "bigHappy"], "reachForward")], cam([0.6, 6, 0], 19, -52, 4, .86), [caller(-2.4, 0, 90, dark=.5, call=1, lean=.12), mist(at=[0, 0, 0], box=[30, 2, 30], opacity=.14)], sfx=[("creak", 0), ("hum", 0)], sh=near)
shot(70, g8("D_DAWN", open={"11": 1.4}), [], cam([1.4, 3.4, 0], 15, -58, 8, .82), [prop("slippers", [.6, 0.1, 0], yaw=-90)], sfx=[("wind", 0), ("creak", 4)], sh=near)
# weird part
k = A("kid", 0, 0, 0, ["neutralTalk", "smug"], talk=True); shot(74, SUN(16), [k], cam([0, 4.1, 0], 8.8, -10, 2, .9, whip=8), [aids(k, 0)], [crowd(6, [-8, -60, 8, -14], 0, 31, walk=1, run=True, bothWays=True, mood="worried")], sfx=[("whoosh", 0)], sh=near)
shot(79, porch(), [], cam([1.0, 7, 0], 24, 96, 2, .88), [mist(at=[0, 0, 0], box=[30, 2, 30], opacity=.18), {"type": "caller", "dark": .6, "yaw": 20, "keys": [{"f": 0, "at": [-1, 0, -13]}, {"f": 50, "at": [3, 0, -20]}]}], sfx=[("night", 0)], sh=near)
shot(84, hall(locks=2, knock=[2, 10, 16, 24]), [], cam([0, 4.6, -8], 11, 0, 1, .82), [{"type": "rings", "axis": "z", "at": [0, 3.6, -7.5], "starts": [2, 10, 16, 24], "r1": 3.6, "w": .06, "life": 18}], sfx=[("knock", 2), ("knock", 10), ("knock", 16), ("knock", 24)], sh=([0, 3, -6], 16))
# me
k = A("kid", 0, 0, 0, ["bigHappy", "neutralTalk"], "wave", talk=[87, 93]); ST1 = street(-6)
shot(86, ST1, [k], cam([0, 4.2, 0], 11, 12, 3, .86), [aids(k, 0)], [crowd(12, [-8, -70, 8, -12], 0, 61, walk=.9, bothWays=True)], sfx=[("pop_a", 0), ("day", 0)], sh=near)
shot(94, ST1, [A("kid", 0, 0, -52, "happyArcs")], cam([.2, 4.55, 0], 5.2, 14, 2, .88), [aids(A("kid", 0, 0, -52), 0)], [crowd(8, [-8, -70, 8, -16], 0, 62, walk=.9, bothWays=True)], sfx=[("beep", 0), ("beep", 8)], sh=near)
k = A("kid", 0, 0, 0, "dotSmile", "rest"); shot(99, ST1, [k, A("tess", -2.6, -4.4, 20, "scream", "wave"), A("girl", 2.6, -5, -16, "scream", "armsUp"), A("boy", 0, -7.4, 0, "scream", "armsUp")], cam([0, 4.5, 0], 13.2, -6, 5, .9), [aids(k, 0), say("HEY! HEYYY!", [-.3, 7.8, -3], 6, 1.6, bg="#ff9fb0")], sfx=[("shout", 0)], sh=near)
k = A("kid", 1.2, 0, -30, ["bigHappy", "neutralTalk"], "cupEar"); shot(102, street(-70), [k, A("mayor", -2.0, -.4, 40, "deadpan")], cam([-.2, 4.4, 0], 12.2, 4, 3, .88), [aids(k, 0), say("Pardon?", [1.0, 7.0, .5], 4.2, 1.4)], [crowd(8, [-8, -50, 8, -12], 0, 63, walk=.9, bothWays=True)], sfx=[("pop_b", 2)], sh=near)
a = [A("tess", 0, 0, 0, ["smug", "laugh"], "point", talk=[107, 110]), A("girl", -2.7, -2, 12, "laugh"), A("boy", 2.7, -2, -12, "laugh")]; shot(107, street(-104), a, cam([0, 4.2, 0], 11.4, -10, 1, .88, whip=-8), crowds=[crowd(12, [-10, -30, 10, -8], 0, 64)], sfx=[("laugh", 0)], sh=near)
# the bell
TOP = lambda look="D_SUNSET", **p: town([0, 40, -168], look, lit=.9, **p)
k = A("kid", -1.4, 9.8, 12, ["worried", "deadpan"], "sad"); shot(111, TOP(rail=False), [k], cam([0, 5.2, 9], 15, 14, -2, .9), [aids(k, 0)], sfx=[("day", 0)], sh=([0, 4, 8], 24))
k = A("kid", 0, 10.8, 180, ["grittedAngry", "bigHappy"], [(117, "push")]); shot(117, TOP(ram=20, bell=20), [k], cam([0, 5.6, 7], 18, 136, 2, .9), [aids(k, 0), {"type": "rings", "axis": "z", "yaw": 90, "at": [0, 7, 0], "starts": [20, 26, 33], "r1": 13, "w": .05, "color": "#ffd880", "life": 24}], sfx=[("bong", 20), ("rope", 2)], sh=([0, 4, 5], 26))
a = [A("mayor", 0, 0, 6, "scream", "coverEars"), A("teacher", -2.8, -1.6, 14, "grittedAngry", "coverEars"), A("police", 2.8, -1.6, -14, "worried", "coverEars")]; shot(122, town([0, 0, -140], "D_SUNSET"), a, cam([0, 4.6, 0], 13, 4, 1, .88, shake=[{"f0": 0, "f1": 60, "ampDeg": [.12, .2], "mode": "random"}]), crowds=[crowd(14, [-14, -16, 14, -5], 0, 66, mood="worried")], sfx=[("bongfar", 0)], sh=near)
# Mom's knock
shot(128, porch("D_SUNSET", night=0), [A("mom", -.9, -.4, -58, "happyArcs", "knockArm")], cam([-1.5, 4.4, 0], 12.5, 2, 3, .88, az2=-3), sfx=[("memory", 0)], sh=near)
WARM = lambda **p: hall(**{"night": 0, "locks": 1, **p}); shot(134, WARM(), [A("kid", 0, 1, 10, ["blank", "bigHappy"], "kneel")], cam([0, 3.2, .8], 9.6, 10, 8, .88), sfx=[("memory", 0)], sh=near)
shot(137, WARM(), [A("kid", -1.6, -1.2, 26, ["happyArcs"], "kneel")], cam([-.6, 1.9, -2.6], 11, -16, 16, .86), [{"type": "rings", "at": [0, .12, -6], "starts": [2, 12, 18, 28], "r1": 9, "w": .035, "life": 30}], sfx=[("thumpy", 2), ("thumpy", 12), ("thumpy", 18), ("thumpy", 28)], sh=([0, 2, -3], 22))
shot(144, WARM(knock=kn(144)), [], cam([0, 4.6, -8], 10.4, 0, 1, .84), [{"type": "rings", "axis": "z", "at": [0, 3.7, -7.5], "starts": kn(144), "r1": 3.8, "w": .06, "life": 18}], sfx=[("knock", f) for f in kn(144)], sh=([0, 3, -6], 16))
shot(148, WARM(open=1.6), [A("mom", 1.5, -4.8, -40, "happyArcs", "hug"), A("kid", -1.6, -3.9, 74, "bigHappy", "hug")], cam([0, 4.3, -4], 12.4, 10, 2, .84), sfx=[("chord", 0)], sh=([0, 2, -4], 20))
# the cat
shot(152, town([-6, 0, 50], "D_NIGHT", night=1, open={"0": 1.4}, lights=[[-12, 5, 46, 90]]), [], cam([-2.6, 2.2, 0], 12, 34, 9, 1, t2=[4.2, 2.0, 10]), [prop("cat", [0, 0, 0], size=1.35, yaw=36, keys=[{"f": 0, "at": [-4, 0, -2]}, {"f": 13, "at": [-2, 1, .6]}, {"f": 26, "at": [0, 0, 3.4]}, {"f": 39, "at": [2, 1, 6.4]}, {"f": 52, "at": [4, 0, 9.4]}, {"f": 65, "at": [6, 1, 12.4]}])], sfx=[("meow", 4)], sh=near)
m = A("mom", 0, -4, 0, "worried", "runLeaning", to=[0, 8]); shot(159, town([0, 0, 66], "D_NIGHT", night=1, moon=[40, 120, -330, 30]), [m], cam([0, 5.4, 0], 21, 8, 4, .84), [prop("lantern", [-1.2, 3.4, -1.8], follow=0, light=30), mist(at=[0, 0, 4], box=[40, 3, 24], opacity=.2, color="#7fc0e8")], sfx=[("steps", 0), ("wind", 0)], sh=near)
shot(164, town([0, 0, 58], "D_DAWN", leaves=False), [A("kid", 0, -2, 0, "blank", "sad")], cam([0, 4.9, 0], 20, 184, 5, .86), sfx=[("wind", 0)], sh=near)
# now
shot(169, porch(), [], cam([0, 7.2, 0], 22, 78, 1, .86), [caller(.4, .3, -90, dark=.5, call=1, tilt=-.14), say("Honey? It's Mom!", [2.6, 14.2, -1.2], 7.4, 1.9), mist(at=[0, 0, 0], box=[30, 2, 30], opacity=.16)], sfx=[("callers", 0), ("night", 0)], sh=near)
shot(178, hall(aids=True), [A("kidpj", -9.4, -5.6, -40, ["worried", "blank"], "reachForward")], cam([-10.6, 5.2, -6.2], 9, 20, 6, .86), sfx=[("beepoff", 10)], sh=([-10, 4, -6], 14))
RAD = prop("radio", [5.2, 3.35, -6.4], loud=1, size=1.15); shot(184, hall(knock=[]), [A("dadpj", 2.0, -4.6, 50, "grittedAngry", "reachForward")], cam([3.8, 4.7, -6], 11.6, -14, 4, .88), [RAD], sfx=[("radio", 0)], sh=([3, 3, -6], 16))
shot(190, hall(knock=[4, 14, 20, 30], aids=True), [A("dadpj", 4.0, -2.8, -20, "deadpan", "coverEars"), A("kidpj", -1.4, -1.4, 10, "deadpan", "rest")], cam([.8, 4.6, -4], 16, 4, 6, .9, shake=[{"f0": 0, "f1": 90, "ampDeg": [.22, .3], "mode": "random"}]), [RAD], sfx=[("radio", 0), ("rumble", 0)], sh=near)
# the longest night
SN = lambda o, look="D_NIGHT", **p: night(o, look, snow=True, lit=.9, **p)
shot(194, SN([0, 0, -20], moon=[-70, 150, -330, 40]), [], cam([0, 24, -30], 96, 6, 10, .84), sfx=[("wind", 0), ("boom", 0)], sh=([0, 4, -20], 80))
CL = [(0, 4), (-5.2, 6), (5.4, 5), (-10.6, 12), (10.2, 11), (-2.6, 14), (3.4, 16), (-7.4, 20), (8, 21), (0, 26), (-13, 24), (13.6, 25)]
WS = lambda z, **p: town([0, 0, z], "D_WOODS", night=1, hills=False, gate=False, snow=True, **p)
shot(202, WS(82, moon=WMOON), [], cam([0, 9, 4], 31, 180, 0, .84), [caller(x, z, 180, dark=.42, size=.9 + (i % 3) * .1) for i, (x, z) in enumerate(CL)] + [mist(at=[0, 0, 14], box=[60, 4, 40], color="#8fd0f0", opacity=.26)], sfx=[("hum", 0)], sh=([0, 5, 6], 36))
shot(207, WS(82, moon=WMOON), [], cam([0, 9.6, 4], 23, 172, -2, .8, shake=RUM(0, 60, .4)), [caller(x, z, 180, dark=.36, call=1, size=.9 + (i % 3) * .1) for i, (x, z) in enumerate(CL)] + [{"type": "rings", "axis": "z", "at": [x, 12, z - 2], "starts": [i * 3, i * 3 + 14, i * 3 + 28], "r1": 7, "w": .035, "color": "#7fe6ff", "life": 24, "k": 1.2} for i, (x, z) in enumerate(CL[:5])], sfx=[("chorus", 0)], sh=([0, 5, 6], 36))
a = [A("granny", -3.4, -1, 24, ["worried", "happyArcs"], "holdFront"), A("boy", 3.2, -1.4, -20, ["worried", "dotSmile"], "holdFront")]
shot(213, SN([0, 0, 24], open={"0": [1.4, 2], "1": [1.4, 8], "2": [1.4, 14], "11": [1.4, 5], "12": [1.4, 11]}, lights=[[-12, 6, 27, 60], [12, 6, 18, 60]]), a, cam([0, 5, 0], 18, 0, 6, .88), crowds=[crowd(12, [-9, -34, 9, -6], 0, 71, pal="pj", mood="calm")], sfx=[("chorus", 0), ("creak", 4)], sh=near)
shot(216, hall("tess", knock=[]), [A("tesspj", 0, 0, 10, ["worried", "happyArcs"], "holdFront")], cam([0, 4.6, 0], 9.4, 8, 1, .86), [say("Tess? It's Ben!", [.2, 7.4, -3], 5.6, 1.6, bg="#9fe8ff")], sfx=[("chorus", 0), ("sparkle", 0)], sh=near)
shot(223, hall("mayor", locks=6), [A("mayorpj", 2.4, -4.2, -20, ["smug", "blank"], look=[-.05, 0])], cam([.8, 4.8, -7], 13.4, 8, 3, .86), sfx=[("clunk", 0), ("clunk", 6), ("clunk", 12)], sh=([0, 3, -6], 18))
shot(228, hall("mayor", locks=6, unlock=2, open=[1.7, 22], snow=True), [A("mayorpj", 1.9, -5.2, 192, "happyArcs", "reachForward")], cam([.4, 4.6, -7], 12, 14, 3, .86), sfx=[("clunk", 2 + i * 3) for i in range(6)] + [("creak", 22)], sh=([0, 3, -6], 18))
PL_ = lambda **p: SN([0, 0, -138], lights=[[0, 8, -132, 90]], **p); BR = lambda: [prop("bread", [s * 1.2, 4.6, 0], size=.58) for s in (-1, 1)]
shot(232, PL_(), [A("police", 0, 0, 6, ["smug", "deadpan"], "rest")], cam([0, 4.4, 0], 9.6, 8, 2, .88), BR(), crowds=[crowd(8, [-12, -20, 12, -6], 0, 72, pal="pj", oneWay=True, walk=1)], sfx=[("squish", 0), ("squish", 9)], sh=near)
shot(239, PL_(), [A("police", 0, 0, -8, ["dotSmile", "happyArcs"], "bite")], cam([0, 4.3, .4], 7.6, -10, 1, .88), [prop("bread", [0, 4.25, 1.55], size=.7, bite=1)], sfx=[("munch", 0), ("munch", 10), ("munch", 20)], sh=near)
shot(244, hall("tess", locks=2), [A("teacher", 0, -1.4, 0, ["grittedAngry", "smug"], "rest")], cam([0, 4.2, -2], 13.6, 12, 4, .86), [prop("piano", [0, 0, -4.4]), prop("rope", [0, 0, -1.4], to=[2.6, 3, -2])], sfx=[("creak", 0), ("pianochord", 4)], sh=([0, 3, -3], 18))
t = A("teacher", 0, 0, 0, "happyArcs", "trance", to=[0, 7]); shot(251, SN([0, 0, 0]), [t], cam([0, 4.6, -1], 17, 26, 5, .88, t2=[0, 4.4, 5]), [prop("piano", [0, 0, -6], rattle=1, follow=0), prop("rope", [0, 0, 0], to=[0, 2.6, -4.6], follow=0)], [crowd(10, [-9, -44, 9, -14], 0, 73, pal="pj", oneWay=True, walk=1)], sfx=[("pianoroll", 0)], sh=near)
d, k = A("dadpj", 1.6, 1.6, 180, "happyArcs", "trance", to=[.6, -4.6]), A("kidpj", -2.0, -3.2, 34, ["blank", "worried"], look=[.05, 0]); shot(255, hall(open=1.5, snow=True, aids=True), [d, k], cam([-.4, 4.4, -2.4], 13.5, -8, 4, .9), sfx=[("steps", 0)], sh=near)
shot(261, SN([-9, 0, 46], open={"0": 1.4}, lights=[[-10, 7, 46, 60]]), [A("dadpj", 0, 0, 70, "bigHappy", "trance", blink=False)], cam([0, 4.5, 0], 6.8, 74, 0, .9), sfx=[("chorus", 0)], sh=near)
d, k = A("dadpj", 1.4, 0, 90, "happyArcs", "trance", to=[4.4, 0]), A("kidpj", -.9, 0, 90, "grittedAngry", "pull", to=[2.1, 0]); shot(262, SN([-9, 0, 46], open={"0": 1.4}, lights=[[-10, 7, 46, 60]]), [d, k], cam([1.2, 4, 0], 14, 14, 3, .9, t2=[3, 4, 0]), sfx=[("slide", 0)], sh=near)
shot(266, SN([-9, 0, 46], open={"0": 1.4}, lights=[[-10, 7, 46, 60]]), [A("kidpj", 0, 0, 40, "hollowShock")], cam([0, 4.4, 0], 7.4, 44, 1, .92), sfx=[("thud", 0)], sh=near)
shot(267, SN([0, 0, 58], lights=[[0, 7, 66, 110]]), [A("mayorpj", 0, -3, 0, "happyArcs", "trance", to=[0, 4]), A("granny", -3.4, -5, 0, "dotSmile", "trance", to=[-3.4, 2]), A("police", 3.4, -6, 0, "happyArcs", "trance", to=[3.4, 1]), A("tesspj", -1.8, -9, 0, "happyArcs", "trance", to=[-1.8, -2]), A("dadpj", 1.8, -10, 0, "bigHappy", "trance", to=[1.8, -3])], cam([0, 6.2, -2], 26, 4, 8, .9), crowds=[crowd(46, [-8.5, -70, 8.5, -12], 0, 81, pal="pj", oneWay=True, walk=1, mood="calm")], sfx=[("chorus", 0), ("march", 0)], sh=near)
shot(272, SN([0, 0, 66], "D_WOODS", hills=False, gate=False, moon=WMOON), [], cam([0, 7.4, 8], 31, 180, 9, .86), [caller(x, z + 22, 180, dark=.36, call=1) for x, z in CL[:7]] + [mist(at=[0, 0, 24], box=[60, 5, 36], color="#8fd0f0", opacity=.3)], [crowd(44, [-7, -10, 7, 22], 0, 82, pal="pj", oneWay=True, walk=1)], sfx=[("march", 0), ("chorus", 0)], sh=([0, 4, 6], 30))
shot(276, SN([0, 0, -30], open={str(i): 1.4 for i in (2, 3, 4, 5, 6, 13, 14, 15, 16, 17)}, lights=[[-12, 6, -30, 50], [12, 6, -40, 50]]), [A("kidpj", 0, 0, 6, ["blank", "worried"])], cam([0, 6, -4], 26, 4, 8, .8), sfx=[("wind", 0)], sh=near)
shot(279, hall(aids=True, open=1.4, snow=True), [], cam([-11.6, 6.4, -6.8], 7, 14, 10, .76), sfx=[("beep", 6), ("beep", 16)], sh=([-11, 5, -6], 12))
k = A("kidpj", 0, 4, 180, "grittedAngry", "runLeaning", to=[0, -10]); shot(285, SN([0, 0, 20]), [k], cam([0, 4.4, 2], 14, 176, 4, 1, t2=[0, 4.4, -12]), crowds=[crowd(26, [-8, 10, 8, 46], 0, 83, pal="pj", oneWay=True, walk=1)], sfx=[("run", 0), ("drum", 0)], sh=([0, 2, -3], 26))
shot(291, SN([0, 0, -150]), [], cam([0, 8, -10], 36, 6, -8, 1, t2=[0, 44, -14], az2=-14, el2=2, d2=36, ease="easeInOutQuad"), sfx=[("stairs", 0)], sh=([0, 20, -18], 60))
RAM = fr(305, 296); STOP = lambda **p: SN([0, 40, -168], moon=[-60, 60, -330, 36], lights=[[0, 46, -158, 90]], **p)
k = A("kidpj", 0, 10.8, 180, ["grittedAngry", (302, "scream")]); k["clips"] = [{"clip": "push", "at": RAM - 20}]; shot(296, STOP(ram=RAM), [k], cam([0, 5.2, 8], 15, 150, 2, .84, az2=138), sfx=[("rope", 0), ("rise", 10)], sh=([0, 4, 5], 24))
shot(305, STOP(ram=0, bell=0), [A("kidpj", 0, 10.6, 180, "scream", "coverEars")], cam([0, 7.4, 1], 25, 112, 2, 1.06, shake=RUM(0, 30, 1.6)), [{"type": "rings", "axis": "z", "yaw": 90, "at": [0, 8, 0], "starts": [0, 4, 9, 15, 22], "r1": 22, "w": .05, "color": "#ffe08a", "life": 26, "k": 1.8}], sfx=[("bigbong", 0)], sh=([0, 4, 5], 28))
shot(306, SN([-10, 0, 27], lights=[[-9, 7, 27, 50]]), [], cam([-7, 5.0, 3.2], 12, 72, 2, .9, shake=RUM(0, 30, .9)), [prop("shards", [-6.6, 0, s * 4.75], y=4.4, yaw=90, w=2.4, h=3.2, f0=3 + i * 5) for i, s in enumerate((-1, 1))] + [{"type": "rings", "axis": "z", "yaw": 90, "at": [-6, 6, 0], "starts": [0, 8], "r1": 14, "color": "#ffe08a", "w": .03}], sfx=[("glass", 3), ("glass", 8)], sh=([-6, 4, 0], 16))
shot(308, WS(82, moon=WMOON), [], cam([0, 9, 4], 26, 176, 1, .9, shake=RUM(0, 60, .9)), [caller(x, z, 180, dark=.36, shudder=1, lean=-.28 + (i % 3) * .24, tilt=.5 * (-1) ** i) for i, (x, z) in enumerate(CL)] + [{"type": "rings", "axis": "z", "at": [0, 10, -8], "starts": [0, 8, 16], "r1": 30, "color": "#ffe08a", "w": .02, "life": 24}], [crowd(12, [-8, -8, 8, -3], 0, 84, pal="pj", mood="stunned")], sfx=[("screech", 0)], sh=([0, 5, 6], 34))
shot(311, STOP(log=False), [A("kidpj", 0, 9.4, 180, ["worried", (313, "scream")], [(313, "dropBack")])], cam([0, 5.6, 6], 20, 128, 5, .9, shake=RUM(16, 20, 1.4)), [{"type": "caller", "face": 1, "dark": .5, "yaw": 180, "size": .8, "keys": [{"f": 0, "at": [0, 26, 4.6]}, {"f": 6, "at": [0, 20, 4.6]}, {"f": 15, "at": [0, 0, 4.6]}]}], sfx=[("fall", 0), ("boom", 15)], sh=([0, 4, 6], 24))
OFF = dict(log=False, rail=False); CF = dict(face=1, size=.8, dark=.05); shot(319, STOP(**OFF), [A("kidpj", 0, 9.4, 180, "hollowShock", "lookUp")], cam([0, 4.0, 6], 14, 20, 1, .9, t2=[0, 8.4, 5], el2=-6), [caller(0, 4.0, 0, **CF)], sfx=[("hum", 0), ("heart", 0)], sh=([0, 4, 6], 24))
shot(322, STOP(**OFF), [], cam([0, 10.2, 4], 12, 4, 0, .74), [caller(0, 4.0, 0, **CF, twitch=1, shudder=.3)], sfx=[("sting", 24), ("squish", 10)], sh=([0, 8, 4], 14))
shot(329, STOP(**OFF), [], cam([0, 7, 4], 15.5, -16, 1, .86), [caller(0, 4.0, 0, **CF)], sfx=[("heart", 0)], sh=([0, 6, 4], 18))
shot(334, STOP(**OFF), [A("kidpj", 0, 9.4, 0, ["blank", "hollowShock"])], cam([0, 4.3, 9.4], 7, 0, 1, .86), sfx=[("thud", 0)], sh=([0, 3, 9], 14))
shot(336, STOP(**OFF), [A("kidpj", 0, 9.4, 0, "hollowShock", talk=[336, 339])], cam([0, 4.45, 9.4], 5.2, 6, 0, .84), sfx=[("sting", 0)], sh=([0, 3, 9], 14))
shot(339, hall(locks=2, knock=[2, 10, 15, 24]), [], cam([0, 4.4, -8], 9, 0, 1, .8), [{"type": "rings", "axis": "z", "at": [0, 3.7, -7.5], "starts": [2, 10, 15, 24], "r1": 3.8, "w": .06, "life": 18}], sfx=[("knock", 2), ("knock", 10), ("knock", 15), ("knock", 24)], sh=([0, 3, -6], 16))
# home
shot(340, SN([0, 0, 36], open={"0": 1.3, "1": 1.3, "11": 1.3, "12": 1.3}), [A("granny", -3, 4, 180, "scream", "runLeaning", to=[-3, -5]), A("mayorpj", 1, 7, 180, "scream", "runLeaning", to=[1, -4]), A("police", 4, 2, 180, "scream", "runLeaning", to=[4, -8])], cam([0, 5, 0], 19, 178, 6, .9), crowds=[crowd(24, [-8, 6, 8, 30], 180, 85, pal="pj", oneWay=True, walk=1, run=True, mood="panic")], sfx=[("run", 0), ("panic", 0)], sh=near)
shot(346, hall(locks=2, snow=True), [A("dadpj", .6, -6.0, 176, "grittedAngry", "holdDoor"), A("kidpj", -2.6, -1.8, 30, ["worried"], look=[.03, 0])], cam([-.5, 4.4, -4], 14, 24, 5, .86), sfx=[("slam", 0), ("clunk", 10)], sh=([0, 3, -4], 20))
shot(351, hall(locks=2), [A("kidpj", 0, 0, 0, ["worried", (355, "hollowShock")], [(355, "feelFloor")])], cam([0, 4.2, 0], 7.6, 6, 2, .86), sfx=[("quiet", 0)], sh=near)
K1 = [2, 12, 18, 28]; shot(356, hall(locks=2), [A("kidpj", 0, 0, 0, "blank", "feelFloor")], cam([0, 2.2, -.6], 9, 12, 24, .84), [{"type": "rings", "at": [0, .1, -6.4], "starts": K1, "r1": 11, "w": .03, "life": 32}], sfx=[("thumpy", f) for f in K1], sh=near)
KN = [fr(i, 359) for i in (359, 360, 361, 362)]; shot(359, hall(locks=2, knock=KN), [A("kidpj", -2.0, -3.6, 172, "blank")], cam([0, 4.4, -7], 13, 10, 3, .8), [{"type": "rings", "axis": "z", "at": [0, 3.7, -7.5], "starts": KN, "r1": 4.4, "w": .06, "life": 20}], sfx=[("knock", f) for f in KN], sh=([0, 3, -6], 18))
shot(363, hall(locks=2), [A("dadpj", 0, -5.4, 6, ["scream", "worried"], "shrugOut", talk=[363, 369])], cam([0, 4.4, -5.4], 8.2, 4, 1, .88), sfx=[("quiet", 0)], sh=([0, 3, -5], 14))
shot(366, hall(locks=2), [A("dadpj", 1.7, -5.4, -36, "worried", "shrugOut", talk=[363, 369]), A("kidpj", -1.6, -3.4, 130, "blank")], cam([0, 4.3, -4.6], 11.4, 12, 3, .9), sfx=[("quiet", 0)], sh=([0, 3, -5], 16))
shot(370, hall(locks=2), [A("kidpj", 0, -1, 0, ["blank", "blank"], talk=[372, 375])], cam([0, 4.35, -1], 7.6, -8, 0, .72), sfx=[("quiet", 0)], sh=near)
shot(376, hall(locks=2, open=[.0, 0]), [A("kidpj", 1.2, -6.0, 190, "blank", "reachKnob")], cam([.6, 4.2, -7], 9.4, 24, 4, .86), sfx=[("clunk", 0), ("clunk", 8)], sh=([0, 3, -6], 16))
shot(379, hall(locks=2, open=[1.75, 2, 24], snow=True), [A("kidpj", -.9, -4.2, 180, "blank")], cam([0, 4.6, -7], 13.4, 6, 3, .84), sfx=[("creak", 2), ("wind", 6)], sh=([0, 3, -6], 18))
CATM = lambda x=0, z=-7.6, y=1.75, **k: prop("cat", [x, y, z], size=.85, **k)
shot(381, hall(open=1.75, snow=True), [A("mommud", 0, -9.0, 0, ["worried", "blank"], "holdFront")], cam([0, 4.4, -8.6], 13, 2, 2, .82), [CATM()], sfx=[("chord", 0), ("wind", 0)], sh=([0, 3, -7], 16))
shot(385, hall(open=1.75, snow=True), [A("mommud", 0, -9.0, 0, ["worried", "happyArcs"], "shiver")], cam([0, 4.6, -9], 7, -8, 1, .9), [CATM()], sfx=[("wind", 0)], sh=([0, 3, -8], 12))
shot(387, hall(open=1.75, snow=True), [A("mommud", 0, -9.0, 0, "happyArcs", "holdFront")], cam([0, 4.1, -7.8], 4.9, 10, 3, .9), [CATM(yaw=8)], sfx=[("meow", 4)], sh=([0, 3, -8], 12))
W2 = lambda z, **p: town([0, 0, z], "D_WOODS", night=1, hills=False, gate=False, leaves=False, **p)
shot(390, W2(92, moon=[-34, 96, 300, 26]), [A("mommud", 0, 3, 180, ["worried"], ["walk", "holdFront"], to=[0, -4])], cam([0, 5.4, 0], 19, 172, 3, .86, t2=[0, 5, -3]), [prop("cat", [0, 1.8, 1.6], size=.8, yaw=180, follow=0), caller(-7, 12, 180, dark=.6), caller(8, 16, 180, dark=.6), mist(at=[0, 0, 8], box=[44, 3, 34], color="#7fc0e8", opacity=.26)], sfx=[("steps", 0), ("memory", 0)], sh=near)
shot(398, porch(), [A("mommud", -.6, 0, -90, "worried", "knockArm")], cam([-.4, 5, 0], 16, 66, 4, .92), [prop("cat", [1.6, 0, 1.2], size=1, yaw=70)], sfx=[("knock", 4), ("knock", 12), ("knock", 17), ("knock", 25)], sh=near)
shot(401, porch(snow=True), [A("mommud", -.6, 0, -90, "worried", "knockArm")], cam([-.4, 5, 0], 15, 50, 4, .92), [prop("cat", [1.6, 0, 1.2], size=1, yaw=40)], sfx=[("knock", 4), ("knock", 12), ("knock", 17), ("knock", 25)], sh=near)
shot(404, porch(), [A("mommud", -.8, -.5, -56, "worried", "knockArm")], cam([-1.5, 4.5, 0], 8.6, 0, 2, .86), sfx=[("knock", 14), ("knock", 22), ("knock", 27), ("knock", 35), ("memory", 0)], sh=near)
shot(410, hall(knock=[6, 16, 22, 32], aids=True), [A("dadpj", 3.4, -2.6, 0, "deadpan", "coverEars"), A("kidpj", -1.4, -1.4, 6, "deadpan")], cam([.6, 4.6, -4], 15, -6, 5, .9, shake=[{"f0": 0, "f1": 90, "ampDeg": [.2, .28], "mode": "random"}]), [RAD, {"type": "rings", "axis": "z", "at": [0, 3.7, -7.5], "starts": [6, 16, 22, 32], "r1": 3, "w": .05, "life": 18}], sfx=[("radio", 0)], sh=near)
shot(414, porch(), [A("mommud", 0, 0, 74, "worried", "sad")], cam([.2, 4.5, 0], 10.4, 70, 2, 1.25), [prop("cat", [1.5, 0, 1.6], size=1, yaw=80)], sfx=[("radiofar", 0), ("memory", 0)], sh=near)
# doors open
OP = {str(i): [1.45, 4 + n * 5] for n, i in enumerate((0, 11, 1, 12, 2, 13, 3, 14, 4, 15, 5, 16))}
shot(418, SN([0, 0, 40], open=OP, lights=[[-13, 7, 27, 90]]), [A("teacher", -15, -13.4, 84, ["blank", "bigHappy"], [(422, "armsUp")]), A("ben", -5.2, -8.6, -112, "happyArcs", "walk", to=[-10.4, -11])], cam([-13, 5, -11.6], 22, 36, 5, .82, az2=30), [], [crowd(9, [-9, -36, -3, 6], 180, 86, walk=1, pal="day", mood="calm")], sfx=[("creak", 4), ("creak", 14), ("creak", 26), ("chordlow", 0)], sh=([0, 4, -14], 44))
shot(423, SN(G8, open={"11": 1.45}, lights=[[12, 6, 37, 80]]), [A("granny", 1.6, .2, -62, "bigHappy", "hug"), A("grandson", -1.8, 0, 70, "happyArcs", "hug")], cam([0, 4.6, 0], 14, -20, 3, .86), crowds=[crowd(5, [-9, -14, -4, -5], 40, 87, walk=.4)], sfx=[("chord", 0)], sh=near)
# coda
k, m = A("kid", -1.5, 0, 8, ["bigHappy"], "rest", talk=True), A("mom", 1.5, -.4, -8, "happyArcs", "wave"); shot(427, town([0, 0, 40], "D_DAY", open={"0": 1.4, "1": 1.3, "2": 1.3, "11": 1.4, "12": 1.3, "13": 1.3}), [k, m], cam([0, 4.6, 0], 14, 0, 4, .88), [aids(k, 0)], [crowd(18, [-8, -60, 8, -8], 0, 88, walk=.8, bothWays=True)], sfx=[("day", 0), ("click", 0)], sh=near)
shot(432, porch("D_SUNSET", night=0, open={"0": 1.4}), [A("dad", -1.9, 0, 80, "bigHappy", "wave")], cam([-1.8, 4.6, 0], 13, 70, 3, .86), [prop("note", [-3.1, 8.5, 0], yaw=90, text="KNOCK, PLEASE!", w=5.4, hh=1.3), prop("cat", [-1.6, 0, 2.2], size=1.1, yaw=80)], sfx=[("knock3", 0), ("meow", 26)], sh=near)
a = [A("tess", -1.7, 0, 58, "bigHappy", "hug"), A("ben", 1.7, .1, -58, "happyArcs", "hug")]; shot(438, town([0, 0, -138], "D_SUNSET"), a, cam([0, 4.5, 0], 11.6, 6, 3, .86), crowds=[crowd(16, [-14, -20, 14, -6], 0, 89, cheer=.5, mood="cheer")], sfx=[("cheer", 0)], sh=near)
t, k = A("tess", -1.6, 0, 40, ["bigHappy", "dotSmile"], "rest", talk=[443, 448]), A("kid", 1.6, 0, -40, "dotSmile"); shot(443, street(-88, "D_SUNSET"), [t, k], cam([0, 4.4, 0], 11.4, 0, 3, .88), [aids(k, 1), say("Thanks, M#%~?", [-1.0, 7.2, .4], 5.6, 1.5, tail=-.8)], [crowd(8, [-8, -40, 8, -10], 0, 90, walk=.9, bothWays=True)], sfx=[("mumble", 6)], sh=near)
k = A("kid", 0, 0, 0, ["bigHappy", "blank"], talk=[449, 450]); shot(449, street(-88, "D_SUNSET"), [k], cam([0, 4.3, 0], 7.6, 0, 1, .92), [aids(k, 0)], sfx=[("day", 0)], sh=near)
k = A("kid", 0, 0, 0, ["neutralTalk", (455, "happyArcs")], "cupEar", talk=[451, 455]); shot(451, street(-88, "D_SUNSET"), [k], cam([0, 4.4, 0], 8.6, -10, 3, .86), [aids(k, 0)], sfx=[("pop_b", 0)], sh=near)
PZ = lambda n: [prop("pizzas", [-1.8, 0, -3.2], n=n), prop("pizzas", [-1.4, 0, 3.0], n=n + 4)]
shot(456, porch("D_DAY", open={"0": 1.4}), [A("pizza", 0.2, 0, 80, ["deadpan", (459, "blank")], "holdFront")], cam([0, 4.4, 0], 12.4, 74, 2, .86), [prop("pizzas", [1.75, 2.7, .3], n=2, size=.75)], sfx=[("tuba", 0)], sh=near)
shot(460, porch("D_DAY", open={"0": 1.4}), [A("pizza", .2, 0, 80, ["worried", "dotSmile"], "holdFront")], cam([.2, 4.6, 0], 7.6, 82, 1, .9), [prop("pizzas", [1.75, 2.5, .3], n=1, size=.75)], sfx=[("ding", 0)], sh=near)
STK = [prop("pizzas", [x, 0, z], n=n, size=.8) for x, z, n in ((-1.2, -6.4, 40), (-2, -4.4, 26), (-1.8, 5.6, 30), (-.6, 7.4, 46), (1.6, -5.4, 12), (2.4, 5.8, 17), (4, -4.0, 5), (4.4, 4.2, 7))]
shot(466, porch("D_DAY", open={"0": 1.4}), [A("pizza", 1.6, 1.6, 80, "bigHappy", "wave"), A("dad", -1.6, -1.7, 76, ["hollowShock"], "armsUp"), A("kid", -1.8, 3.6, 84, "bigHappy")], cam([0, 5.4, 0], 20, 82, 6, 1.12, el2=8), STK, sfx=[("chord", 0), ("ding", 40)], sh=([0, 3, 0], 24))

SND = []
for i, s in enumerate(shots):
    t0 = W[s["cue"]]['s'] if i else 0; t1 = W[shots[i + 1]["cue"]]['s'] if i + 1 < len(shots) else W[-1]['e'] + 1.07
    for n, f in s.pop("x_sfx"): SND.append([n, round(t0 + f / 30, 3), round(t1 - t0 - f / 30, 3)])
json.dump(SND, open(H + '/sounds.json', 'w')); json.dump(CAST, open(OUT + '/cast.json', 'w'))
json.dump({"audio": "", "width": 1080, "height": 1920, "names": ["Tess", "Dad", "Mom"], "shots": shots}, open(OUT + '/story.json', 'w'))
print(len(shots), 'shots', len(SND), 'sounds')
