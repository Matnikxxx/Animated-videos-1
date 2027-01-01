"""Shot list for the sleepwalking town. usage: make_story.py <project dir>  -> story.json, words.json, cast.json, sounds.json"""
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
KID, GP, MUM, DAD, BAK, TEA, MAY, STR = "#a06a46", "#b37d5a", "#8f5c3e", "#aa7350", "#f0c6a4", "#d9a47c", "#f6d2b6", "#7c4c30"
pj = lambda skin, hair, hc, a, b, tr=None, n=8: C(skin, hair, hc, ST(a, b, n), S(a, 1, b), S(tr or a, 1, None, skin)); cap = "nightcap"
CAST = {
 "kid": C(KID, "curly", "#1d1214", VA("#1f9a8c", "#ffd24a", "#fff4e0"), S("#ffd24a", 1, "#1f9a8c"), S("#3a4a8a", 1, None, "#e2483d")), "kidpj": pj(KID, "curly", "#1d1214", "#7a55c8", "#ffe79a"),
 "grandpa": pj(GP, "nightcapGrey", "#1f8fa0", "#1f8fa0", "#ffe9b8"), "mum": C(MUM, "long", "#2a1614", PL("#e0743a", "#fff0d0"), S("#fff0d0"), S("#2f5f6a", 1, None, "#7a2f3a")), "mumpj": pj(MUM, "long", "#2a1614", "#ff8f7c", "#fff4e0"),
 "dad": C(DAD, "sidePart", "#2a1a14", CO("#4f8a4a", "#ffe29a"), S("#4f8a4a", 1, "#ffe29a"), S("#4a3a5a", 1, None, "#2a1a1c")), "dadpj": pj(DAD, cap, "#3c8a5a", "#3c8a5a", "#eaffd8"),
 "baker": C(BAK, "chefHat", "#fffaf0", P("#fff4e2"), S("#fff4e2", .6), S("#c8502f", 1, None, "#3a2a22")), "bakerpj": pj(BAK, cap, "#f2a93b", "#f2a93b", "#fff6dc"),
 "teachpj": pj(TEA, "bun", "#7a3a22", "#e8609a", "#ffe6f2"), "teach": C(TEA, "bun", "#7a3a22", PL("#3f6fc0", "#ffe6a0"), S("#3f6fc0"), S("#5a3050", 1, None, "#1c1a28")),
 "mayor": C(MAY, "tallHat", "#5a3fa0", CO("#5a3fa0", "#ffd24a"), S("#5a3fa0", 1, "#ffd24a"), S("#2e2a44", 1, None, "#141018")), "mayorpj": C(MAY, "tallHat", "#5a3fa0", ST("#9a7fe0", "#ffe9b0", 8), S("#9a7fe0", 1, "#ffe9b0"), S("#9a7fe0", 1, None, MAY)),
 "strong": C(STR, "bald", "#1a1010", ST("#e2483d", "#fff4e2", 5), S("#e2483d", .1), S("#26345e", 1, None, STR)),
 "maya": C("#6a402a", "ponytail", "#1c1210", VA("#ff5f8a", "#fff4e0", "#ffd24a"), S("#fff4e0", .6), S("#4a8ad0", .8, None, "#fff4e0")), "leo": C("#f8d6bc", "tufts", "#e8b84a", PL("#58b85a", "#ffe27a"), S("#58b85a", .5), S("#7a5a3a", .55, None, "#e2483d")), "zed": C("#c48a60", "beanie", "#e2483d", ST("#2f6fb0", "#ffd24a", 5), S("#2f6fb0"), S("#3a3f4a", 1, None, "#f2f2ee")),
 "ana": pj("#e6b692", "bob", "#3a1f1a", "#3fa8d8", "#f2fbff"), "ben": pj("#caa184", cap, "#3c6fd0", "#3c6fd0", "#ffe9a0"),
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
def town(o, look="M_DAY", **p): return {"set": "damTown", "setParams": {"origin": o, **p}, "look": look}
def room(kind="attic", look="M_ROOM", **p): return {"set": "damRoom", "setParams": {"kind": kind, **p}, "look": look}
def item(kind, at=(0, 0, 0), **k): return {"type": "item", "kind": kind, "at": list(at), **k}
def say(text, at, w=5, hh=1.4, **k): return {"type": "bubble", "text": text, "at": at, "w": w, "hh": hh, **k}
mud = lambda skin, **k: {"type": "mud", "skin": skin, **k}
mist = lambda **k: {"type": "mist", "color": "#dfe8ff", **k}
def rain(c=(0, 12, 0), box=(60, 34, 46), n=2600, **k): return {"type": "rain", "centre": list(c), "box": list(box), "count": n, "opacity": .42, "width": .035, **k}
fr = lambda i, cue: round(W[i]['s'] * 30) - round(W[cue]['s'] * 30)
shots = []
def shot(l, k, scene, actors, camera, vfx=(), crowds=(), sfx=(), sh=None):
    cue = I(l, k); t = camera["keys"][-1]["target"]; shots.append({"id": f"s{len(shots):03d}_{l}_{cue - FIRST[l]}", "cue": cue, **scene, "actors": list(actors), "camera": camera, "vfx": list(vfx), "crowds": list(crowds), "shadow": {"focus": sh[0], "extent": sh[1]} if sh else {"focus": [t[0], 2, t[2]], "extent": 24}, "x_sfx": list(sfx)})
IN = [0, 2, -2], 20; DEEP = lambda z: ([0, 4, z], 46)
ZW = lambda ch, x, z, yaw=180, face="sleep", to=None, clip="sleepwalk": A(ch, x, z, yaw, face, clip, blink=False, **({"to": to} if to else {}))  # someone who walks or works fast asleep
D = lambda z, look="M_DAY", **p: town([0, 0, z], look, **p); NT = dict(night=1, lit=.35); LG = lambda look="M_STORM", x=-20, **p: town([x, 24, -161], look, **{"night": 1, "lit": .9, "crack": 1, "bridge": 0, "flood": 1.3, **p})  # LG: on the ledge, the wall is 9 behind you
LIE = lambda ch, x=0, face="sleep", clip="bedLie", z=-1.0, **k: A(ch, x, z, 0, face, clip, blink=False, **k)
BX = lambda ch, x, z, yaw, face, clip, **k: A(ch, x, z, yaw, face, clip, **k)

# 0 the rule, working
shot(0, 0, room(bed=dict(ropes=5, color="#d8502f", shake=1)), [LIE("bakerpj", clip="bedKick")], cam([0, 3.1, -3.2], 15, 20, 44, .86), [item("zzz", (.9, 4.6, -5.4))], sfx=[("snore", 0), ("creak", 4), ("rope", 20)], sh=IN)
shot(0, "sleep", room(bed=dict(ropes=5, color="#d8502f", shake=1)), [LIE("bakerpj", clip="bedKick")], cam([0, 3.4, -5.0], 7.4, -16, 36, .9), [item("zzz", (.9, 4.4, -5.4))], sfx=[("rope", 0), ("creak", 8)], sh=IN)
shot(0, "because", room(bed=dict(color="#d8502f", color2="#fff1da")), [], cam([0, 3.9, -2], 7.6, 0, 28, .8), [item("knot", (0, 3.9, -1.9), size=.62, f0=5, len=20, pitch=-28)], sfx=[("rope", 6), ("snapr", 24)], sh=IN)
shot(0, "slips", room(bed=dict(color="#d8502f")), [LIE("bakerpj", clip="bedRise", z=-2.4)], cam([0, 4.6, -3], 17, 24, 6, .84, t2=[0, 5.6, -3]), sfx=[("creak", 0), ("riser", 0)], sh=IN)
shot(0, "and", D(-60, "M_NIGHT", **NT), [ZW("bakerpj", -2.6, 3, to=[-2.6, -2]), ZW("teachpj", 1.6, -1, to=[1.6, -6]), ZW("ana", 4.4, 5, to=[4.4, 0]), ZW("ben", -5.6, -3, to=[-5.6, -8])], cam([0, 7, -14], 32, 176, 4, .88), [mist(at=[0, 0, -20], box=[40, 3, 60], opacity=.16)], [crowd(30, [-8, -60, 8, -6], 180, 5, pal="pj", mood="asleep", walk=1, oneWay=True, speed=.14)], sfx=[("night", 0), ("hitlow", 0), ("shuffle", 0)], sh=DEEP(-6))
# 1 grandpa
shot(1, 0, D(-4, "M_NIGHT", **NT), [ZW("grandpa", 0, 0, 0, to=[1.4, 4.4])], cam([.5, 4.2, 1], 13, 14, 2, .84), [], sfx=[("memory", 0), ("shuffle", 0)])
shot(1, "walked", D(-40, "M_NIGHT", **NT), [ZW("grandpa", -1, 2, 180, to=[-1, -4.4])], cam([0, 6, -3], 21, 168, 3, 1.02), [mist(at=[0, 0, -12], box=[30, 4, 40], opacity=.3)], sfx=[("shuffle", 0), ("night", 0)], sh=([0, 3, -4], 30))
shot(1, "and", D(-20, "M_DAWN", lit=.2), [A("kidpj", -4.6, 0, 36, ["worried"], "sad")], cam([-3.6, 3.5, .6], 12.5, 12, 6, .78), [item("slippers", (-1.4, 0, 2.2), yaw=24)], sfx=[("chordlow", 0), ("wind", 0)])
# 2 you see
shot(2, 0, D(-8), [A("kid", 0, 0, 0, ["neutralTalk", "smug"], "rest", talk=True)], cam([0, 3.7, 0], 11, -10, 2, .88, whip=8), [], [crowd(14, [-8, -70, 8, -10], 0, 61, walk=.9, bothWays=True)], sfx=[("whoosh", 0), ("day", 0)])
shot(2, "here", D(-90, "M_NIGHT", **NT), [], cam([0, 3.6, 0], 24, 168, 15, .86), [], [crowd(26, [-8, -30, 8, 8], 180, 7, pal="pj", mood="asleep", walk=1, oneWay=True, speed=.13)], sfx=[("night", 0), ("shuffle", 0)], sh=DEEP(-6))
shot(2, "the", D(-4, "M_NIGHT", **NT), [ZW("bakerpj", -2, -1, 24, to=[-.4, 2])], cam([-.6, 3.8, 1], 10.5, 8, 3, .88), [item("tray", (-1.1, 4.25, 1.0), yaw=24, follow=0)], sfx=[("pop_a", 0), ("snore", 0)])
shot(2, "the2", D(-76, "M_NIGHT", **NT), [ZW("teachpj", 1.6, -1, -20, "sleep2", to=[.4, 2])], cam([.7, 3.8, 1], 10.5, -10, 3, .88), [say("2 + 2... is... soup", [-.4, 7.6, 1], 6.6, 1.4, f0=3)], sfx=[("pop_b", 0)])
shot(2, "even", D(-28, "M_NIGHT", **NT), [], cam([0, 2.2, 1], 12, 30, 9, .84), [item("dog", keys=[{"f": 0, "at": [-1.6, 0, -2.4, 30]}, {"f": 50, "at": [1.0, 0, 2.2, 30]}])], [crowd(6, [-7, -40, 7, -12], 180, 9, pal="pj", mood="asleep", walk=1, oneWay=True, speed=.1)], sfx=[("pop_a", 0), ("pant", 6)])
# 3 before the ropes
DB = lambda **k: room("attic", "M_ROOMDAY", night=0, **k); BK = dict(color="#3f78c8")
shot(3, 0, DB(bed=dict(**BK, bz=-1.9, blen=3.3)), [A("kidpj", 0, -4.2, 0, ["blank", "worried"], "bedSit")], cam([0, 4.6, -3], 14, -14, 9, .86), sfx=[("rooster", 0)], sh=IN)
shot(3, "with", DB(bed=dict(**BK, blanket=0, foot=1.6)), [LIE("kidpj", face="blank", z=-.9)], cam([0, 2.9, -1.2], 8.2, 12, 22, .74), [mud(KID, feet=1, toes=1)], sfx=[("squish", 0), ("squish", 12)], sh=IN)
shot(3, "and", DB(bed=dict(x=-7, **BK)), [A("kidpj", 0, -1, 0, ["nervous", "blank"], [(I(3, "no"), "shrugOut")])], cam([0, 3.5, -1], 12, -10, 5, .9), [mud(KID, feet=1)], sfx=[("tuba", 8)], sh=IN)
KT = lambda look="M_ROOMDAY", **k: room("kitchen", look, **{"night": 0 if look == "M_ROOMDAY" else 1, **k})
shot(3, "and2", KT(drawer=0), [], cam([0, 2.6, -4.6], 9.6, 10, 40, .8), sfx=[("clink", 2), ("clink", 9)], sh=([0, 2, -5], 18))
shot(3, "disappearing", KT(), [A("mum", -2, -2, 24, ["angryTalk", "worried"], "shrugOut"), A("dad", 2.4, -2.4, -24, ["blank", "nervous"], "shrugOut")], cam([0, 3.8, -2], 14, 0, 5, .88), [say("Who took the SPOONS?", [-.6, 8.2, -1], 7.4, 1.5)], sfx=[("pop_a", 0)], sh=IN)
shot(3, "even", KT(), [A("kid", 0, -1, 0, ["worried", "nervous"], "hold1")], cam([0, 3.7, -1], 10.4, 12, 2, .9), [item("spoon", (-1.15, 5.5, .6), size=.42, bite=1)], sfx=[("pop_b", 0)], sh=IN)
shot(3, "with2", KT(), [], cam([0, 4.6, 0], 8.6, -8, 2, .78), [item("spoon", (0, 5.2, 0), size=1.25, bite=1, turn=.5, roll=-14)], sfx=[("crunch", 2), ("sparkle", 8)], sh=IN)
# 4 the one rule
shot(4, 0, room(bed=dict(color="#d8362f")), [A("kidpj", 4.6, -1, -36, ["worried"], "sad")], cam([2.6, 3.4, -2], 17, -8, 9, .84), [item("slippers", (.6, 0, 1.8), yaw=10)], sfx=[("chordlow", 0)], sh=IN)
shot(4, "so", D(-112), [A("mayor", 0, 0, 0, ["angryTalk", "deadpan"], "pointUp"), A("strong", -5, -1.4, 14, "deadpan"), A("mum", 5, -1.4, -14, "worried")], cam([0, 5.0, 0], 18, 6, 1, .84), [item("sign", (0, 3.6, -2.6), text="USE A ROPE")], [crowd(16, [-9, -16, 9, -6], 0, 25, mood="worried")], sfx=[("hit", 0), ("crowdlow", 0)])
shot(4, "nobody", D(-30), [A("maya", 1, 1, 0, "bigHappy", "walk", to=[1, 5])], cam([0, 4.4, 0], 18, -12, 7, .86), [item("wrap", (1, 2.4, 1), n=4, step=.42, rx=1.5, rz=.95, follow=0)], [crowd(14, [-8, -40, 8, -6], 0, 26, walk=.8, bothWays=True)], sfx=[("rope", 0), ("rope", 14)])
shot(4, "not", D(-58), [A("leo", 0, 0, 0, ["sleep3"], "sitNap", blink=False)], cam([0, 3.2, 0], 12, 16, 8, .86), [item("bench", (0, 0, -.2)), item("wrap", (0, 2.3, -.4), n=5, step=.34, rx=1.75, rz=1.2), item("zzz", (.8, 4.9, .2))], [crowd(8, [-8, -40, 8, -8], 0, 27, walk=.9, bothWays=True)], sfx=[("snore", 0), ("day", 0)])
# 5 the weird part
shot(5, 0, D(-20, "M_GOLD", lit=.6), [A("kid", 0, 0, 0, ["neutralTalk", "smug"], "rest", talk=True)], cam([0, 3.8, 0], 9, 12, 2, .88, whip=-8), [], [crowd(10, [-8, -60, 8, -12], 0, 23, walk=.8, bothWays=True)], sfx=[("whoosh", 0)])
NTS = lambda at, **k: item("notes", at, **k)
shot(5, "at", KT("M_ROOM", hum=1), [], cam([0, 5.2, -7], 13, 18, 8, .74), [NTS((0, 5, -5.6))], sfx=[("song", 0)], sh=([0, 4, -6], 14))
shot(5, "always", KT("M_ROOM", hum=1), [A("kidpj", -1.9, -4.6, 128, ["blank", "happyArcs"], "cupEar")], cam([-.6, 4.5, -5.4], 10.4, -28, 6, .86), [NTS((0, 5, -5.8), ns=1)], sfx=[("song2", 0)], sh=([0, 3, -5], 16))
shot(5, "dad", KT("M_ROOM", hum=1), [A("dad", 0, -2.6, 0, ["neutralTalk", "deadpan"], [(I(5, "air"), "shrugOut")], talk=True)], cam([0, 3.9, -2.4], 11, -8, 4, .88), [NTS((0, 5.4, -6), ns=.9), say("It's just air.", [.4, 7.4, -1.6], 5, 1.3, f0=6)], sfx=[("pop_a", 6), ("song", 0)], sh=IN)
# 6-7 me
shot(6, 0, D(-46), [A("kid", 0, 0, 0, ["neutralTalk", "deadpan"], [(I(6, "i've"), "shrugOut")], talk=True)], cam([0, 3.7, 0], 10.4, -12, 1, .84), [], [crowd(12, [-8, -60, 8, -10], 0, 31, walk=.9, bothWays=True)], sfx=[("day", 0), ("pop_b", 0)])
shot(6, "one", room(bed=dict(ropes=0, color="#3f78c8", shake=1)), [LIE("kidpj", clip="bedKick")], cam([0, 3.4, -2.8], 12.5, -18, 34, .84), [item("snap", (0, 4.3, -1.2), f0=12)], sfx=[("rope", 0), ("snapr", 12)], sh=IN)
shot(6, "i", D(-60, "M_NIGHT", **NT), [ZW("kidpj", 0, -2, 26, to=[2.2, 2.4])], cam([.4, 4.6, 0], 17, 4, 4, .86), [item("bed", (-1.2, .9, -4.5), pitch=90, yaw=26, blanket=0, ropes=3, rspan=2.1, color="#3f78c8", follow=0)], [crowd(6, [-7, -40, 7, -14], 0, 33, mood="stunned")], sfx=[("hitlow", 0), ("creak", 0), ("creak", 16)])
shot(6, "bed", D(-60, "M_NIGHT", **NT), [ZW("kidpj", 0, 3, 180, to=[0, -3]), A("mayor", -5, -1, 60, ["hollowShock"], "dropBack"), A("zed", 5, -2, -60, ["hollowShock"], "point")], cam([0, 5.0, 1], 17, 188, 8, .88), [item("bed", (0, .9, 5.75), pitch=90, yaw=180, blanket=0, ropes=3, rspan=2.1, color="#3f78c8", follow=0)], [crowd(8, [-8, -30, 8, -12], 0, 34, mood="stunned")], sfx=[("tuba", 4)])
NK = lambda **k: dict(color="#3f78c8", **k)
shot(7, 0, room(bed=NK(ropes=9)), [LIE("kidpj", face="deadpan")], cam([0, 3.2, -3], 13.6, 24, 38, .86), sfx=[("rope", 0), ("rope", 8), ("rope", 16)], sh=IN)
shot(7, "two", room(bed=NK(ropes=9, locks=2)), [LIE("kidpj", face="deadpan")], cam([0, 3.5, -2.0], 9, -14, 26, .84), sfx=[("clunk", 2), ("clunk", 9)], sh=IN)
shot(7, "and", room(bed=NK(ropes=9, locks=2, piano=1, pianoAt=0)), [LIE("kidpj", face="deadpan")], cam([0, 4.6, -3], 20, 30, 36, .88, shake=RUM(7, 18, .8)), sfx=[("pianodrop", 6)], sh=IN)
# 8 the nickname
shot(8, 0, D(-26), [A("maya", -2.6, 0, 20, ["laugh"], "point"), A("leo", 0, -1, 0, ["smug", "laugh"], "point"), A("zed", 2.7, 0, -20, ["laugh"], "point")], cam([0, 4.0, 0], 13.6, -8, 2, .88, whip=8), [], [crowd(10, [-8, -24, 8, -7], 0, 35)], sfx=[("laugh", 0), ("whoosh", 0)])
shot(8, "nine", D(-26), [A("kid", 0, 0, 0, ["worried", "blank"], "sad")], cam([0, 3.5, 0], 9.6, 8, 4, .82), [say("NINE KNOTS!", [0, 7.1, .6], 6.6, 1.7, bg="#ffd24a")], [crowd(8, [-8, -18, 8, -6], 0, 36, mood="cheer")], sfx=[("pop_a", 0), ("laugh", 2)])
# 9 grandpa's saying
GS = lambda: town([5, 0, -60], "M_GOLD", lit=.5)
shot(9, 0, GS(), [A("grandpa", -1.4, 0, 14, ["happyArcs", "neutralTalk"], "sit"), A("kid", 1.5, 0, -14, ["worried", "blank"], "sit")], cam([0, 3.6, 0], 13, 10, 6, .88), [item("bench", (0, 0, -.2))], [crowd(5, [-12, -40, -2, -10], 0, 38, walk=.8, bothWays=True)], sfx=[("memory", 0), ("river", 0)])
shot(9, "he", GS(), [A("grandpa", 0, 0, 8, ["neutralTalk", "happyArcs"], "sit", talk=True)], cam([0, 3.7, 0], 9, -6, 2, .84), [item("bench", (0, 0, -.2))], sfx=[("river", 0)])
shot(9, "something", GS(), [A("kid", 0, 0, 0, ["blank", "nervous"], ["sit", "lookDown"])], cam([0, 2.5, .6], 9.4, 18, 16, .8), [item("bench", (0, 0, -.2)), item("slippers", (2.2, 0, 1), yaw=-12)], sfx=[("sparkle", 6)])
# 10-11 the rain and the dam
RN = dict(night=1, lit=.55); shot(10, 0, D(-20, "M_RAIN", **RN, flood=.15), [], cam([0, 15, -30], 56, 6, 8, .86), [rain((0, 20, 10), (90, 50, 70), 3000, length=8)], [crowd(8, [-8, -30, 8, 6], 0, 51, walk=.8, run=True, bothWays=True, mood="worried")], sfx=[("thunder", 0), ("rain", 0)], sh=DEEP(-10))
shot(10, "eleven", D(-44, "M_RAIN", **RN, flood=[[0, .2], [50, 1.1]]), [A("teach", -2.4, 0, 20, ["worried", "nervous"], "holdUmb"), A("dad", 2.6, -1.4, -14, ["deadpan"], "holdUmb")], cam([0, 4.6, 0], 15, -8, 4, .88), [item("umbrella", (-3.1, 7.4, 1.0), color="#e2483d"), item("umbrella", (1.5, 7.4, -.6), color="#ffd24a"), rain((0, 10, 4), (40, 26, 30), 2200)], [crowd(8, [-8, -40, 8, -8], 0, 52, walk=.8, mood="worried")], sfx=[("rain", 0), ("river", 0)])
shot(11, 0, D(-110, "M_RAIN", **RN, flood=.3), [], cam([-6, 10, -30], 40, 4, -2, .86, t2=[-8, 44, -60]), [rain((0, 26, 0), (80, 60, 50), 2600, length=7)], sfx=[("rain", 0), ("hum", 0)], sh=([-10, 20, -50], 70))
shot(11, "it", town([0, 62, -176], "M_RAIN", **RN), [], cam([0, 2, -20], 84, 24, 32, .88, az2=14), [rain((0, 20, 20), (120, 70, 80), 2600, length=8)], sfx=[("rain", 0), ("hum", 0)], sh=([0, 4, 0], 80))
shot(11, "and2", town([-30, 24, -161], "M_RAIN", **RN), [], cam([0, 9, -8], 23, -12, 3, .8), [rain((0, 10, 4), (40, 34, 24), 1600)], sfx=[("drip", 4), ("drip", 22), ("rain", 0)], sh=([0, 8, -8], 30))
# 12 it cracked
shot(12, 0, D(-60, "M_STORM", **RN, flood=.5), [A("kid", 0, 0, 176, "blank", "lookUp")], cam([-2, 9, -2], 20, 10, -3, .86), [rain((0, 12, -6), (50, 34, 30), 2000)], sfx=[("rain", 0), ("belltoll", 0)], sh=DEEP(-6))
shot(12, "cracked", town([-30, 24, -161], "M_STORM", night=1, lit=.9, crack=[[2, 0], [20, 1]], jet=[[10, 0], [34, 1]]), [], cam([0, 21, -8], 52, 8, -6, .84, shake=RUM(2, 34, 1.3)), [rain((0, 20, 20), (70, 50, 30), 1600)], sfx=[("crackbig", 2), ("jet", 12)], sh=([0, 16, -8], 54))
# 13 the mayor
FL = dict(night=1, lit=.9, crack=1); shot(13, 0, D(-104, "M_STORM", **FL, flood=.35), [A("mayorpj", -2.9, 3, 26, ["smug", "bigHappy"], "pointUp")], cam([0, 6, 0], 23, -14, 5, .88), [item("truck", keys=[{"f": 0, "at": [2.5, 0, -18, 0]}, {"f": 34, "at": [2.5, 0, -1, 0]}]), rain((0, 12, 4), (60, 36, 36), 2000)], [crowd(8, [-8, -24, -1, -7], 0, 53, pal="pj", cheer=.7, mood="cheer")], sfx=[("motor", 0), ("honk", 8)], sh=([0, 3, -2], 32))
shot(13, "with", LG(), [A("mayorpj", 0, 0, 176, ["bigHappy"], "castForward")], cam([-3, 8, -4], 24, 14, 3, .86), [item("cement", (-7.5, 9, -8), hit=8, wash=99), rain((0, 10, 6), (50, 30, 24), 1400)], sfx=[("splat", 7), ("jet", 0)], sh=([0, 6, -4], 32))
shot(13, "the2", LG(), [A("mayorpj", 0, 0, 0, ["smug", "hollowShock"], "rest")], cam([-1.4, 5.6, -2], 17, 20, 2, .84), [item("cement", (-7.5, 9, -8), hit=-20, wash=-2), rain((0, 10, 6), (50, 30, 24), 1400)], sfx=[("jet", 0), ("slide", 6), ("tuba", 16)], sh=([0, 6, -4], 28))
# 14 the strongest man
shot(14, 0, LG(x=-23), [A("strong", 0, -6.6, 180, ["grittedAngry"], "holdDoor")], cam([-.6, 4.4, -6], 12.6, 72, 5, .86), [rain((0, 10, 0), (40, 30, 20), 1200)], sfx=[("strain", 0), ("jet", 0)], sh=([0, 4, -6], 24))
shot(14, "the2", LG(x=-22, crack=[[0, .55], [16, 1]], jet=[[0, .6], [14, 1.0]]), [A("strong", 0, -5.4, 20, ["grittedAngry", "scream"], "dropBack")], cam([-3.4, 9, -6], 25, 8, 2, .86, shake=RUM(2, 24, 1.1)), [rain((0, 10, 6), (50, 30, 24), 1200)], sfx=[("crackbig", 0), ("jet", 4)], sh=([0, 6, -6], 32))
# 15 run
shot(15, 0, D(-50, "M_STORM", **FL, flood=[[0, .5], [60, 1.1]], bridge=0), [A("mumpj", -2.6, 0, 0, "scream", "runLeaning", to=[-2.6, 12]), A("bakerpj", 2.8, -3, 0, "scream", "runLeaning", to=[2.8, 9]), A("kidpj", .2, 3, 0, "scream", "runLeaning", to=[.2, 15])], cam([0, 4.4, 6], 17, 6, 3, 1.0, t2=[0, 4.4, 14]), [rain((0, 12, 12), (60, 34, 40), 2000)], [crowd(26, [-8, -40, 8, -3], 0, 54, pal="pj", run=True, walk=1, oneWay=True, mood="panic")], sfx=[("panic", 0), ("run", 0)], sh=([0, 3, 8], 34))
shot(15, "but", town([7, 0, -28], "M_STORM", **FL, flood=.4, bridge=0), [A("kidpj", 0, 0, 84, ["scream", "hollowShock"], "dropBack"), A("dadpj", -2.4, 3, 84, ["hollowShock"], "dropBack"), A("mumpj", -2.4, -3, 92, ["hollowShock"], "dropBack")], cam([0, 3.9, 0], 15, 76, 7, .86), [rain((0, 12, 4), (50, 30, 36), 1600)], [crowd(8, [-12, -9, -5, 9], 90, 55, pal="pj", mood="panic")], sfx=[("jet", 0), ("gasp", 4)], sh=([2, 2, 0], 30))
shot(15, "already", town([18, 0, -28], "M_STORM", **FL, flood=.4, bridge=0), [], cam([0, 2.6, 0], 27, 4, 14, .84), [rain((0, 12, 4), (50, 30, 36), 1600)], sfx=[("creak", 0), ("jet", 0)], sh=([0, 2, 0], 30))
# 16-17 the spoon
shot(16, 0, LG(), [A("kidpj", 0, 2, 176, ["hollowShock"], "lookUp"), A("mumpj", -5, -3, 150, "worried", "coverEars"), A("dadpj", 5, -3, 200, "worried", "coverEars")], cam([-3, 9, -5], 27, 9, -5, .88), [rain((0, 12, 8), (50, 34, 22), 1400)], [crowd(8, [-14, -6, 14, -4.6], 180, 56, pal="pj", mood="worried")], sfx=[("jet", 0)], sh=([0, 6, -4], 32))
shot(16, "there", LG(x=-46, crack=0), [A("kidpj", 0, -3.6, 172, ["blank"], "lookUp")], cam([0, 6.2, -7], 17, 14, 0, .8), [item("wallSpoon", (.4, 8.4, -7.5), size=.62), rain((0, 12, 6), (40, 30, 16), 900)], sfx=[("hum", 0), ("drip", 6)], sh=([0, 6, -6], 26))
shot(16, "was", LG(x=-46, crack=0), [], cam([.4, 9.2, -8], 10, -10, 2, .74), [item("wallSpoon", (.4, 8.4, -7.5), size=.9)], sfx=[("sparkle", 2), ("riser", 0)], sh=([0, 8, -8], 16))
shot(17, 0, LG(x=-46, crack=0), [A("kidpj", 0, -2, 0, ["hollowShock"], "rest")], cam([0, 3.8, -2], 9.4, -10, 0, .76), [rain((0, 8, 4), (30, 24, 12), 700)], sfx=[("hit", 0)], sh=IN)
shot(17, "the", LG(x=-46, crack=0), [], cam([.4, 10.4, -7.5], 6.6, 6, 0, .8), [item("wallSpoon", (.4, 8.4, -7.5), size=.9)], sfx=[("crunch", 2)], sh=([0, 8, -8], 14))
# 18 the wall
shot(18, 0, LG(x=-46, crack=0), [A("kidpj", 0, -3, 180, "blank", "lookUp")], cam([0, 9, -8], 21, -8, -4, 1.75, t2=[0, 16, -8]), [item("wallSpoon", (.4, 8.4, -8.4), size=.62), item("patch", (0, 14, -8.6), n=34), item("patch", (-8, 12, -8.6), n=26, seed=8), item("patch", (8, 12, -8.6), n=26, seed=12), rain((0, 16, 8), (50, 40, 16), 900)], sfx=[("reveal", 0)], sh=([0, 10, -6], 40))
shot(18, "spoons", LG(x=-46, crack=0), [], cam([0, 9, -8], 14, 22, 2, .84), [item("patch", (0, 9, -8.5), n=30, big=1.5, seed=17)], sfx=[("clink", 0), ("clink", 6)], sh=([0, 8, -8], 18))
shot(18, "mud", LG(x=-46, crack=0), [A("kidpj", 0, -4.4, 172, "blank", "knockArm")], cam([-.4, 5, -7], 9.4, 36, 4, .86), [item("patch", (0, 6, -8.5), n=22, big=1.5, seed=31)], sfx=[("squish", 0)], sh=([0, 4, -6], 18))
shot(18, "little", LG(x=-46, crack=0), [], cam([0, 6, -8], 13, -14, 2, .78), [item("hands", (0, 5.6, -7.4), size=1.1)], sfx=[("memory", 0)], sh=([0, 6, -8], 18))
# 19-20 what really happened
NW = dict(night=1, lit=.3)
shot(19, 0, LG(), [A("kidpj", 0, 0, 0, ["blank", "bigHappy"], [(I(19, "got"), "pointUp")])], cam([0, 3.7, 0], 10, 20, 2, .78), [rain((0, 8, 4), (36, 24, 14), 800)], sfx=[("riser", 0), ("ding", 18)])
shot(19, "we", D(-30, "M_NIGHT", **NW), [ZW("grandpa", 0, 4, 180, to=[0, -2]), ZW("kidpj", -3, 1, 180, to=[-3, -5]), ZW("mumpj", 3.2, 0, 180, to=[3.2, -6])], cam([0, 6.4, -6], 25, 178, 3, .92), [mist(at=[0, 0, -20], box=[30, 2, 40], opacity=.08)], [crowd(22, [-8, -60, 8, -6], 180, 57, pal="pj", mood="asleep", walk=1, oneWay=True, speed=.14)], sfx=[("memory", 0), ("shuffle", 0)], sh=DEEP(-4))
WK = lambda *a, x=-30, **k: town([x, 24, -161], "M_NIGHT", **{**NW, **k}); WC = lambda s=58, n=8, a=(-26, -6.6, -8, -5): crowd(n, list(a), 180, s, pal="pj", mood="asleep")
shot(19, "we2", WK(), [ZW("kidpj", -2, -6, 176, clip="sleepwork"), ZW("grandpa", 2, -6, 184, clip="sleepwork2"), ZW("bakerpj", 6, -6, 180, clip="sleepwork")], cam([0, 8, -7], 26, -16, 4, .84), [item("patch", (0, 8, -8.5), n=26)], [WC(), WC(78, 7, (10, -6.6, 24, -5))], sfx=[("reveal", 0), ("slap", 4), ("slap", 15)], sh=([0, 5, -6], 32))
shot(20, 0, D(-70, "M_NIGHT", **NW), [], cam([0, 16, -30], 50, 4, 12, .88), [mist(at=[0, 0, -20], box=[40, 3, 70], opacity=.2)], [crowd(44, [-8, -75, 8, 6], 180, 59, pal="pj", mood="asleep", walk=1, oneWay=True, speed=.14)], sfx=[("shuffle", 0), ("night", 0)], sh=DEEP(-14))
shot(20, "fast", WK(), [ZW("teachpj", 1.4, -3.6, 128, clip="sleepwork"), ZW("dadpj", -1.6, -5.6, 136, "sleep2", clip="sleepwork2")], cam([0, 3.8, -4.6], 13, 58, 5, .88), [item("patch", (0, 6, -8.5), n=24), item("zzz", (.6, 5.2, -5))], [WC(60, 6, (-22, -6.6, -5, -4.6))], sfx=[("snore", 0), ("slap", 6)], sh=([0, 4, -5], 24))
shot(20, "and", WK(), [ZW("kidpj", 0, -5.9, 168, clip="sleepwork")], cam([.2, 5, -7.4], 10.5, 30, 5, .82), [item("patch", (0, 5.6, -8.6), n=18, big=1.3, seed=31), item("wallSpoon", (.9, 6.0, -8.3), size=.45)], sfx=[("slap", 0), ("clink", 8)], sh=([0, 4, -6], 20))
shot(20, "and2", town([-30, 24, -161], "M_RAIN", night=1, lit=.9), [], cam([0, 9, -8], 30, 14, 3, .86), [mist(at=[0, 0, 0], box=[50, 3, 14], opacity=.3)], sfx=[("wind", 0)], sh=([0, 8, -8], 40))
shot(20, "tied", room(bed=dict(ropes=7, color="#d8362f")), [LIE("ben", clip="bedKick")], cam([0, 3.4, -3], 13.5, -20, 36, .84), [item("wrap", (0, 30, 0), n=1)], sfx=[("rope", 0), ("rope", 8), ("creak", 4)], sh=IN)
# 21-22 the loudspeaker
shot(21, 0, LG(x=-24), [A("mumpj", -2, -5.8, 170, "worried", "push"), A("bakerpj", 2.2, -5.8, 190, "nervous", "push"), A("teachpj", 6, -4, 20, ["worried"], "shrugOut")], cam([.6, 4.6, -6], 15, 42, 5, .86), [item("patch", (0, 5, -8.5), n=10), rain((0, 10, 6), (40, 30, 20), 1000)], sfx=[("slap", 4), ("squish", 18), ("jet", 0)], sh=([0, 4, -5], 28))
shot(21, "so", LG(), [A("kidpj", 1.2, 0, -50, ["grittedAngry"], "reachForward"), A("mayorpj", -2.4, 0, 60, ["hollowShock"], "dropBack")], cam([0, 4.2, 0], 13, 20, 3, .84, whip=8), [item("mega", (-.7, 4.1, .7), yaw=40, size=.8), rain((0, 10, 6), (40, 30, 18), 900)], sfx=[("whoosh", 0), ("feedback", 16)])
shot(21, "and", LG(), [A("kidpj", 0, 0, 0, ["neutralTalk", "blank"], "mega")], cam([-.7, 3.8, 0], 11, 6, 0, .8), [item("mega", (-1.25, 4.1, 1.5), size=.75, yaw=-10), rain((0, 10, 5), (40, 30, 14), 900)], sfx=[("heart", 0), ("riser", 20)])
shot(21, "say", LG(), [A("mayorpj", 0, 0, 0, ["nervous"], "rest"), A("mumpj", -3.4, -1.6, 8, ["worried"], "rest"), A("strong", 3.6, -1.6, -8, ["worried"], "rest")], cam([0, 4, 0], 14, 20, 2, .86), [rain((0, 10, 5), (40, 30, 16), 900)], [crowd(12, [-14, -6, 14, -3.4], 0, 62, pal="pj", mood="worried")], sfx=[("heart", 0)])
shot(22, 0, LG(), [A("kidpj", 0, 0, 0, ["scream"], "mega")], cam([-.8, 3.8, 0], 10.6, 14, -2, .8, shake=RUM(0, 30, .8)), [item("mega", (-1.45, 4.1, 1.5), size=.95, yaw=-10), rain((0, 10, 5), (40, 30, 12), 800)], sfx=[("shouted", 0), ("echo", 0)])
shot(22, "everybody", LG(), [A("bakerpj", 0, 0, 0, ["hollowShock", "scream"], "dropBack"), A("mayorpj", -4, -1.4, 12, ["hollowShock"], "coverEars"), A("teachpj", 4, -1.4, -12, ["hollowShock"], "coverEars")], cam([0, 4.1, 0], 15, 20, 3, .84), [say("SLEEP?!", [0, 8.4, 1], 5.4, 1.8, f0=12, bg="#ffd24a"), rain((0, 10, 5), (40, 30, 16), 800)], [crowd(14, [-14, -6, 14, -3.4], 0, 63, pal="pj", mood="stunned")], sfx=[("gasp", 0), ("pop_a", 12)])
# 23-24 try to sleep
LW = lambda ch, x, z, face="sleep3", **k: A(ch, x, z, 0, face, "lieWet", blink=False, **k); WET = dict(flood=-9)
shot(23, 0, LG(), [LW("kidpj", 0, 3, "eyesClosedTalk"), LW("mayorpj", -4, 3, "sleep3"), LW("bakerpj", 4, 3, "nervous")], cam([0, 1.6, 0], 17, 14, 38, .88), [rain((0, 10, 4), (40, 26, 20), 1600)], [crowd(6, [-14, -6, 14, -4], 0, 64, pal="pj", mood="worried")], sfx=[("jet", 0), ("rain", 0)], sh=([0, 1, 0], 26))
shot(23, "fall", town([0, 0, -60], "M_STORM", **FL, flood=.9), [LW("dadpj", 0, 2, "eyesClosedTalk") | {"clips": [{"clip": "bedLie", "at": -60}]}], cam([0, 2.6, -1], 18, -22, 36, .86), [item("bed", (0, .0, 3.0), ropes=0, color="#3c8a5a"), item("fish", (-3.2, 1.4, 4), yaw=20), rain((0, 10, 4), (50, 30, 30), 1800)], sfx=[("blub", 4), ("blub", 22), ("rain", 0)], sh=([0, 2, 0], 26))
shot(23, "it's", LG(), [LW("kidpj", 0, 4, ["worried", "nervous"])], cam([0, 1.0, .6], 9.4, -8, 52, .86), [rain((0, 8, 2), (20, 22, 14), 900)], sfx=[("drip", 2), ("drip", 10), ("drip", 18)], sh=([0, 1, 0], 16))
shot(24, 0, town([0, 0, -50], "M_STORM", **FL, flood=.9), [], cam([0, 3.4, 0], 17, 12, 7, .88), [item("sheep", keys=[{"f": -14, "at": [-4.6, .4, .6, 66]}, {"f": 46, "at": [2.6, .4, .6, 60]}], n=1, ring=1), item("sheep", keys=[{"f": -14, "at": [-6, .4, -6, 66]}, {"f": 46, "at": [-.6, .4, -6, 60]}], n=2, ring=1), rain((0, 10, 4), (50, 30, 30), 1600)], sfx=[("baa", 2), ("blub", 10)])
shot(24, "nothing", LG(), [LW("kidpj", 0, 4, ["deadpan"])], cam([0, 1.0, .2], 7, 20, 56, .9), [rain((0, 8, 2), (20, 22, 14), 700)], sfx=[("tuba", 2)], sh=([0, 1, 0], 16))
# 25-27 the song
PH = lambda **k: LG(x=-19, **k)
shot(25, 0, PH(crack=0, jet=0), [], cam([0, 4.6, -8], 17, 24, 4, .74), [NTS((0, 4.4, -6.4), dir=[1.2, 3.4, 4], ns=1.3, n=8), rain((0, 10, 6), (36, 28, 14), 700)], sfx=[("song", 0)], sh=([0, 4, -7], 22))
shot(25, "song", PH(crack=0), [A("kidpj", 2.4, 1, 200, ["blank"], "cupEar")], cam([.8, 4.6, -3], 14, 24, 4, .84), [NTS((0, 4.4, -6), dir=[1.8, 1.4, 6], ns=1.1), rain((0, 10, 6), (36, 28, 14), 700)], sfx=[("song2", 0)], sh=([0, 4, -4], 24))
shot(26, 0, PH(crack=0), [A("kidpj", 0, 1, 0, ["blank", "bigHappy"], [(I(26, "knew"), "pointUp")])], cam([0, 3.8, 1], 9.4, -8, 2, .84), [NTS((2, 3.4, -5), ns=1), rain((0, 8, 5), (30, 24, 12), 600)], sfx=[("song", 0), ("ding", 10)])
shot(26, "it", room(bed=dict(color="#3f78c8", x=0)), [LIE("kidpj", face="sleep3"), A("grandpa", 4.6, -3.4, -62, ["eyesClosedTalk", "happyArcs"], "sit")], cam([1.7, 3.6, -3.6], 15, -10, 34, .86), [item("chairG", (4.8, 0, -3.5), yaw=-62), NTS((3.8, 5, -2.6), dir=[-2.6, 2.2, .5], ns=1)], sfx=[("memory", 0), ("song2", 0)], sh=IN)
shot(26, "and", PH(crack=0), [A("kidpj", 0, 1, 0, ["nervous", "eyesClosedTalk"], "faceRub")], cam([0, 3.7, 1], 9.4, 10, 2, .84), [NTS((0, 2.6, -3), ns=1), rain((0, 8, 5), (30, 24, 12), 600)], sfx=[("song", 0)])
shot(26, "in", PH(crack=0), [A("mayorpj", -3.6, 0, 20, ["nervous", "sleep3"], "faceRub", blink=False), A("bakerpj", 0, -1, 0, ["eyesClosedTalk", "sleep"], "rest", blink=False), A("teachpj", 3.6, 0, -20, ["blank", "sleep2"], "rest", blink=False)], cam([0, 3.9, 0], 13.4, -6, 4, .88), [NTS((0, 5, -2), ns=1), rain((0, 8, 6), (30, 24, 12), 600)], sfx=[("yawn", 0)])
shot(27, 0, PH(crack=0), [A("kidpj", 0, 0, 0, ["sleep3"], "rest", blink=False)], cam([0, 3.6, 0], 9.4, 0, 2, .94), [NTS((1, 3, -4), ns=1)], sfx=[("song2", 0)])
shot(27, 1, PH(crack=0), [A("kidpj", 0, -2, 0, ["sleep"], [(I(27, 1), "flop")], blink=False), A("mayorpj", -4.4, -2.6, 0, ["sleep"], [(I(27, 1), "flop")], blink=False), A("bakerpj", 4.4, -2.6, 0, ["sleep"], [(I(27, 1), "flop")], blink=False)], cam([0, 1.6, -1], 17, 12, 28, .9), [item("zzz", (.6, 2, 2.4)), item("zzz", (-3.8, 2, 2)), item("zzz", (5, 2, 2))], sfx=[("thud", 7), ("thud", 9), ("snore", 20)], sh=([0, 2, 0], 24))
# 28 morning
MG = lambda x=-30, **p: town([x, 24, -161], "M_DAWN", **{"lit": .2, "fixed": 1, "bridge": 0, "flood": -1.2, **p})
shot(28, 0, MG(), [LW("kidpj", 0, 3, ["sleep3", "blank"])], cam([0, 1, 0], 9, -12, 46, .84), [mud(KID)], sfx=[("day", 0), ("rooster", 2)], sh=([0, 1, 0], 16))
shot(28, "it", town([-10, 24, -140], "M_DAWN", lit=.2, fixed=1, flood=-1.2), [], cam([6, -2, 40], 62, 186, 9, .9), [mist(at=[0, -22, 50], box=[80, 5, 90], opacity=.25)], sfx=[("chord", 0), ("day", 0)], sh=([-10, 14, -20], 70))
shot(28, "the", MG(), [A("mayorpj", -4, 0, 20, ["blank", "nervous"], "lookToes"), A("bakerpj", 0, -2, 0, ["blank", "laugh"], "shrugOut"), A("mumpj", 4, 0, -20, ["happyArcs"], "rest")], cam([0, 5, -1], 19, 8, 4, .86), [mud(MAY), mud(BAK), mud(MUM)], [crowd(18, [-26, -6.4, 24, -3.6], 0, 65, pal="pj", mood="calm")], sfx=[("crowdlow", 0)], sh=([0, 3, -2], 32))
shot(28, "in", MG(), [A("dadpj", -2.2, 0, 24, ["hollowShock", "laugh"], "lookToes"), A("teachpj", 2.2, 0, -24, ["hollowShock", "bigHappy"], "lookToes")], cam([0, 3.5, 0], 13, -8, 5, .86), [mud(DAD, n=10), mud(TEA, n=10)], [crowd(8, [-18, -6.4, 18, -4], 0, 66, pal="pj")], sfx=[("squish", 0), ("squish", 16)])
shot(28, "and", MG(), [A("kidpj", 0, 0, 180, "blank", "lookUp")], cam([0, 11, -7], 31, 8, -4, .86), [mud(KID)], sfx=[("reveal", 0)], sh=([0, 10, -6], 44))
# 29 the door
DR = lambda **p: MG(x=-12, **p)
shot(29, 0, DR(), [A("kidpj", -2.4, -2, 160, "blank", "point"), A("mumpj", 3.4, -1, 200, "blank", "rest")], cam([0, 4, -6], 15, 14, 4, .82), [mud(KID), mud(MUM)], sfx=[("hum", 0), ("squish", 0)], sh=([0, 3, -5], 20))
shot(29, "iron", DR(door=[[2, 0], [34, 1]]), [A("kidpj", 1.6, -4, 190, "blank", "pull")], cam([0, 3.7, -7], 11.6, -14, 3, .84), [mud(KID)], sfx=[("creakbig", 2)], sh=([0, 3, -6], 18))
WR = lambda **p: room("wheel", "M_WHEEL", **p); shot(29, "behind", WR(), [], cam([0, 5.6, -4.6], 24, 20, 2, .78, az2=8), [mist(at=[0, 0, 2], box=[26, 2, 16], size=8, opacity=.16)], sfx=[("hitlow", 0), ("drip", 10)], sh=([0, 4, -4], 30))
shot(29, "and", WR(), [A("grandpa", 0, -2.2, 180, "sleep", "holdWheel", blink=False)], cam([0, 4.9, -3], 15, 14, 3, .8), [], sfx=[("heart", 0), ("riser", 0)], sh=IN)
shot(29, "grandpa", WR(), [A("grandpa", 0, -2.4, 0, ["eyesClosedTalk", "bigHappy"], "holdWheelBack")], cam([0, 3.8, -2.4], 9.6, -8, 1, .84), [mud(GP, n=3)], sfx=[("chord", 0), ("ding", 2)], sh=IN)
# 30 why
shot(30, 0, WK(x=-12, door=1), [ZW("grandpa", 0, 1, 180, to=[0, -5.4])], cam([0, 4.6, -4], 18, 16, 5, .86), [], [crowd(10, [-40, -6.4, -8, -4.4], 180, 67, pal="pj", mood="asleep")], sfx=[("shuffle", 0), ("memory", 0)], sh=([0, 3, -4], 24))
shot(30, "like", WR(), [A("grandpa", 0, -2.2, 180, "sleep", "holdWheel", blink=False)], cam([0, 5, -3], 18, -20, 4, .88), sfx=[("creak", 0)], sh=IN)
shot(30, "but", town([-30, 24, -161], "M_NIGHT", **NW), [], cam([0, 9, -6], 34, 20, 5, .88), [mist(at=[0, 0, -1], box=[50, 3, 12], opacity=.35)], sfx=[("wind", 0)], sh=([0, 6, -6], 44))
shot(30, "and", WR(turn=[[0, 0], [10, .25], [16, 0]]), [A("grandpa", 0, -2.2, 180, "grittedAngry", "holdWheel")], cam([0, 5.4, -4], 12, 30, 5, .84), sfx=[("creakbig", 0), ("strain", 2)], sh=IN)
shot(30, "the", WR(turn=[[0, 0], [8, .3], [13, .05]]), [A("grandpa", 0, -2.4, 0, ["scream", "nervous"], "holdWheelBack")], cam([0, 3.9, -2.4], 10, 6, 0, .84, shake=RUM(0, 30, .9)), [rain((0, 10, 2), (20, 16, 8), 160)], sfx=[("crackbig", 0), ("jet", 6)], sh=IN)
# 31 a year
shot(31, 0, WR(), [A("grandpa", 0, -2.4, 0, ["grittedAngry", "deadpan"], "holdWheelBack")], cam([0, 4.0, -2.4], 13, -14, 4, .86), sfx=[("creak", 2)], sh=IN)
shot(31, "for", WR(), [], cam([-10.5, 8.2, -8.4], 12.4, 14, 2, .8), sfx=[("scribble", 0)], sh=([-10, 6, -8], 16))
shot(31, "he2", WR(), [A("grandpa", 0, -2.4, 0, ["disgust", "dotSmile"], "holdWheelBack")], cam([0, 3.9, -2.4], 9.4, 12, 0, .88), [item("fish", (.1, 4.0, -1.1), size=.55)], sfx=[("blub", 0), ("crunch", 14)], sh=IN)
shot(31, "and", WR(), [A("grandpa", 1.6, -2.6, 40, ["eyesClosedTalk", "happyArcs"], "holdWheelBack", talk=True)], cam([2.6, 4.9, -3.4], 12.6, -20, 3, .84), [NTS((3.4, 5.2, -2.4), dir=[2.2, 2.4, -2], ns=1.1)], sfx=[("song", 0)], sh=IN)
# 32-33 the end
EV = dict(night=1, lit=1); shot(32, 0, D(-70, "M_NIGHT", **EV), [A("grandpa", 0, 1, 0, ["eyesClosedTalk", "happyArcs"], "armsUp", talk=True), A("kid", -2.9, .4, 16, ["happyArcs"], "rest"), A("mum", 3, .4, -16, ["happyArcs"], "rest")], cam([0, 4.3, 0], 16, -10, 3, .86), [NTS((0, 5.4, 1.6), ns=1.2, n=9)], [crowd(18, [-8, -20, 8, -4], 0, 68, cheer=.4, mood="calm")], sfx=[("songbig", 0)])
shot(32, "every", D(-60, "M_NIGHT", **EV), [], cam([0, 14, -30], 58, 5, 12, .86), [NTS((0, 8, 0), dir=[-10, 20, 0], ns=4, n=9, T=90)], [crowd(30, [-8, -60, 8, 0], 180, 69, pal="pj", mood="asleep", walk=1, oneWay=True, speed=.13)], sfx=[("shuffle", 0), ("songbig", 0)], sh=DEEP(-10))
shot(33, 0, town([-30, 24, -161], "M_DAY", fixed=1), [A("kid", 0, 0, 0, ["neutralTalk", "deadpan"], [(I(33, "dam"), "shrugOut")], talk=True)], cam([0, 5.4, -2], 17, 10, 1, .84), [item("patch", (0, 9, -8.5), n=20, seed=17)], [crowd(6, [-22, -6, -6, -4], 0, 70)], sfx=[("day", 0), ("clink", 12)], sh=([0, 4, -3], 26))
shot(33, "so", KT(table=1), [A("kid", -3.1, 1, 70, ["neutralTalk", "deadpan"], "sitFork", talk=True), A("grandpa", 0, -2.2, 0, ["deadpan"], "sitFork"), A("mum", 3.1, 1, -70, ["worried"], "sitFork")], cam([0, 3.9, 0], 15.5, 0, 15, .86), [item("bowl", (-1.9, 3.2, 1.2), yaw=70, f0=0, size=.85), item("bowl", (-.2, 3.2, -.5), yaw=0, fx=-.9, f0=8, size=.85, color="#58b85a"), item("bowl", (1.9, 3.2, 1.2), yaw=-70, f0=16, size=.85, color="#ffb04a"), item("chairG", (-3.3, 0, 1), yaw=70), item("chairG", (3.3, 0, 1), yaw=-70)], sfx=[("clink", 2), ("drip", 14), ("clink", 24)], sh=([0, 3, 0], 18))
shot(33, "you", KT(table=1), [A("kid", 0, -.4, 0, ["neutralTalk", "deadpan"], "sitFork", talk=True)], cam([0, 3.9, 0], 10, -4, 8, .76), [item("chairG", (0, 0, -.5)), item("bowl", (-.5, 3.2, 1.1), size=.95, f0=4, fx=-.75)], sfx=[("drip", 10), ("slurp", 16), ("drip", 30)], sh=([0, 3, 0], 16))

SND = []
for i, s in enumerate(shots):
    t0 = W[s["cue"]]['s'] if i else 0; t1 = W[shots[i + 1]["cue"]]['s'] if i + 1 < len(shots) else W[-1]['e'] + 1.07
    for n, f in s.pop("x_sfx"): SND.append([n, round(t0 + f / 30, 3), round(t1 - t0 - f / 30, 3)])
json.dump(SND, open(H + '/sounds.json', 'w')); json.dump(CAST, open(OUT + '/cast.json', 'w'))
json.dump({"audio": "", "width": 1080, "height": 1920, "names": ["Grandpa"], "shots": shots}, open(OUT + '/story.json', 'w'))
print(len(shots), 'shots', len(SND), 'sounds', 'longest', max((round((W[shots[i + 1]["cue"]]['s'] if i + 1 < len(shots) else W[-1]['e']) - W[s["cue"]]['s'], 2), s["id"]) for i, s in enumerate(shots)))
