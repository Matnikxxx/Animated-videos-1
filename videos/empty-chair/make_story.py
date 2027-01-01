"""Shot list for the empty chair. usage: make_story.py <project dir>  -> story.json, words.json, cast.json, sounds.json"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1]
W = json.load(open(H + '/timing.json'))['words']
json.dump({"speech_end": W[-1]['e'], "words": [{"w": w['w'], "t": w['s'], "end": w['e']} for w in W]}, open(OUT + '/words.json', 'w'))
FIRST = {}; [FIRST.setdefault(w['line'], i) for i, w in enumerate(W)]
I = lambda l, k=0: FIRST[l] + k  # word k of line l
def C(skin, hair, hc, torso, sl, legs): return {"skin": skin, "hair": {"style": hair, "color": hc}, "outfit": {"torso": torso, "sleeves": sl, "legs": legs}}
P = lambda c: {"kind": "plain", "color": c}; ST = lambda a, b, n=6: {"kind": "stripes", "color": a, "color2": b, "bands": n}; PL = lambda a, b: {"kind": "plaid", "color": a, "color2": b}; CO = lambda a, b: {"kind": "coat", "color": a, "trim": b}; VA = lambda a, b, c: {"kind": "varsity", "color": a, "strip": b, "trim": c}
S = lambda c, l=1, cuff=None, shoes=None: {"color": c, "length": l, **({"cuff": cuff} if cuff else {}), **({"shoes": shoes} if shoes else {})}
KID, PIP, DAD, FORGOT = "#e8b48c", "#ecb991", "#d9a27a", "#c7946e"; OR = "#d9602a"; JK, JT = "#c8862a", "#fff0c8"; kl = S("#2f5fa8", .5, None, "#ffffff"); ktop = VA("#ff8a2e", "#fff4e2", "#fff4e2"); ks = S("#ff8a2e", .28)
CAST = {
 "kid": C(KID, "spikyTop", OR, ktop, ks, kl), "kidjk": C(KID, "spikyTop", OR, CO(JK, JT), S(JK, 1, JT), kl), "kidsock": C(KID, "spikyTop", OR, ktop, ks, S("#2f5fa8", .5, None, KID)),
 "kidpj": C(KID, "spikyTop", OR, ST("#5fb8d8", "#f4fbff", 8), S("#5fb8d8", .28), S("#5fb8d8", 1, None, "#ffcf3a")),
 "pip": C(PIP, "ponytail", OR, VA("#ffcf3a", "#e8437a", "#fff4e2"), S("#e8437a", .28), S("#3fa08a", .9, None, "#8a3f7a")),
 "mom": C("#f0c29c", "long", "#8a3a1e", CO("#3f9a72", "#ffe9b0"), S("#3f9a72", 1, "#ffe9b0"), S("#5a3f6a", 1, None, "#e2604a")),
 "dad": C(DAD, "flatCap", "#7a5a3a", CO(JK, JT), S(JK, 1, JT), S("#40506e", 1, None, "#3a231c")), "dadshirt": C(DAD, "flatCap", "#7a5a3a", PL("#3f7fd0", "#ffd24a"), S("#3f7fd0"), S("#40506e", 1, None, "#3a231c")),
 "forgot": C(FORGOT, "flatCap", "#7a5a3a", PL("#3f7fd0", "#ffd24a"), S("#3f7fd0"), S("#40506e", 1, None, "#3a231c")),
 "gary": C("#f2c4a4", "tallHat", "#1f8a5a", CO("#1f8a5a", "#ffd24a"), S("#1f8a5a", 1, "#ffd24a"), S("#2e2a44", 1, None, "#141018")),
 "fire1": C("#8f5c3c", "rainHat", "#e8b82a", CO("#e8b82a", "#d8302a"), S("#e8b82a", 1, "#d8302a"), S("#2f3a5a", 1, None, "#17161c")), "fire2": C("#f4cba8", "rainHat", "#d8302a", CO("#d8302a", "#ffe14a"), S("#d8302a", 1, "#ffe14a"), S("#2a2f44", 1, None, "#17161c")),
 "ott": C("#f3d0b0", "bun", "#dcd6e6", PL("#8a5fc0", "#ffe0f0"), S("#ffe0f0"), S("#5a3a6a", 1, None, "#d0568f")), "steve": C("#a8714c", "bald", "#3a2a22", ST("#fff8ea", "#2f4f9a", 7), S("#2f4f9a", .7), S("#f2f2ee", 1, None, "#2a2018")),
 "baker": C("#7a4a30", "chefHat", "#fff8ea", P("#fff4e2"), S("#fff4e2", .6), S("#c0453f", 1, None, "#3a2a22")), "teach": C("#e0b088", "bob", "#1f1a2a", PL("#d0568f", "#ffd9a0"), S("#ffd9a0"), S("#3a3f66", 1, None, "#1c1a28")),
 "maya": C("#6b422b", "curly", "#1c1210", ST("#ff5f7a", "#ffe27a", 6), S("#ff5f7a", .5), S("#fff4e2", .8, None, "#ff5f7a")), "leo": C("#f6cfae", "tufts", "#f0c95a", P("#58b85a"), S("#58b85a", .5), S("#7a5a3a", .55, None, "#e2483d")),
 "biker": C("#caa07a", "aviator", "#5a3a2a", VA("#3a3f4a", "#e2483d", "#dfe4ec"), S("#3a3f4a", 1, "#e2483d"), S("#2a3040", 1, None, "#6a4030")),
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
def town(o, look="L_DAY", **p): return {"set": "lakeTown", "setParams": {"origin": o, **p}, "look": look}
def room(kind="home", look="L_ROOM", **p): return {"set": "room", "setParams": {"kind": kind, **p}, "look": look}
def item(kind, at=(0, 0, 0), **k): return {"type": "item", "kind": kind, "at": list(at), **k}
def say(text, at, w=5, hh=1.4, **k): return {"type": "bubble", "text": text, "at": at, "w": w, "hh": hh, **k}
ink = lambda **k: {"type": "ink", "skin": KID, **k}
fade = lambda skin, *ks, **k: {"type": "fade", "skin": skin, "keys": [{"f": f, "v": v} for f, v in ks], **k}
wall = lambda at=(0, 0, 0), **k: {"type": "fogwall", **({} if "keys" in k else {"at": list(at)}), **k}
mist = lambda **k: {"type": "mist", "color": "#dfe8ff", **k}
def rings(at, starts=(0,), **k): return {"type": "rings", "at": at, "starts": list(starts), **k}
fr = lambda i, cue: round(W[i]['s'] * 30) - round(W[cue]['s'] * 30)
shots = []
def shot(l, k, scene, actors, camera, vfx=(), crowds=(), sfx=(), sh=None):
    cue = I(l, k); t = camera["keys"][-1]["target"]; shots.append({"id": f"s{len(shots):02d}_{l}_{k}", "cue": cue, **scene, "actors": list(actors), "camera": camera, "vfx": list(vfx), "crowds": list(crowds), "shadow": {"focus": sh[0], "extent": sh[1]} if sh else {"focus": [t[0], 2, t[2]], "extent": 24}, "x_sfx": list(sfx)})
IN = [0, 2, -1], 22
# ---- the dinner table. bowls and people sit round it; the chair at the right end is the empty one
SD, SM, SK, SP = (-4.8, 0, 90), (2.1, -3.2, 0), (-2.1, -3.2, 0), (4.8, 0, -90); BP, ES = (2.9, 3.28, 0), dict(color="#4fa8d8", size=.85)
bowls = lambda e=None, sf=0, pip=True: [item("bowl", (-3.0, 3.28, 0), color="#58b85a", size=.85), item("bowl", (2.1, 3.28, -1.4), color="#e2604a", size=.85), item("bowl", (-2.1, 3.28, -1.4), color="#ff9a3a", size=.85)] + ([item("bowl", BP, yaw=-90, spoon=1, sf=sf, **ES, **({"eat": e} if e else {}))] if pip else [])
fam = lambda ch="kid", fk="neutralTalk", fd="neutralTalk", fm="neutralTalk", ck="sitEat", cd="sitEat", cm="sitEat", dad="dadshirt", **k: [A(dad, *SD, fd, cd), A("mom", *SM, fm, cm), A(ch, *SK, fk, ck, **k)]
def slide(f=0, back=7.2, s=4.9): return item("chair", keys=[{"f": f - 1, "at": [s, 0, 0, -90]}, {"f": f + 9, "at": [back, 0, .3, -106]}, {"f": f + 17, "at": [back, 0, .3, -84]}, {"f": f + 26, "at": [s, 0, 0, -90]}], jig=f + 27, cushion="#e2604a")
chair0 = lambda: item("chair", (4.9, 0, 0), yaw=-90, cushion="#e2604a")
PA = dict(seats=[0, 1, 2])

# 0 the rule, working
shot(0, 0, room(**PA), fam(fk="neutralTalk"), cam([2.5, 3.2, -.2], 18, 56, 17, .9), bowls(pip=False) + [item("bowl", BP, **ES), slide(-4)], sfx=[("scrape", 0), ("night", 0)], sh=IN)
NT = dict(night=1, moon=[-70, 150, -420, 34]); shot(0, 3, town([0, 0, -20], "L_NIGHT", lit=1, **NT), [], cam([0, 9, -10], 40, 8, 8, .86), [mist(at=[0, 0, 10], box=[40, 3, 40], opacity=.2)], [crowd(8, [-9, -50, 9, -8], 0, 5, walk=.6, bothWays=True)], sfx=[("night", 0)])
OT = lambda **p: room("ott", seats=[0], **p); shot(0, 6, OT(), [A("ott", -4.8, 0, 90, "happyArcs", "sitEat")], cam([.9, 3.2, 0], 19, 62, 15, .86), [item("bowl", (-3.0, 3.28, 0), size=.85, color="#8a5fc0"), item("bowl", (2.9, 3.28, 0), size=.85, color="#ffcf3a"), item("chair", (4.9, 0, 0), yaw=-90, color="#8a6ab0", cushion="#3f6fb0")], sfx=[("clock", 0)], sh=IN)
shot(0, 9, room(**PA), fam(fk="blank", ck="sit", fd="deadpan", fm="deadpan"), cam([4.6, 2.7, 0], 13, -34, 12, .84), bowls(pip=False) + [item("bowl", BP, **ES), slide(8), mist(at=[5, 0, 0], box=[7, 1, 7], size=6, opacity=.35, count=14)], sfx=[("scrape", 8), ("hum", 0), ("thud", 34)], sh=IN)
# 1-2 you see
K0 = lambda z, look="L_DAY", **p: town([0, 0, z], look, **p); k = A("kid", 0, 0, 0, ["neutralTalk", "smug"], "rest", talk=True)
shot(1, 0, K0(-4), [k], cam([0, 4.1, 0], 10.4, -12, 3, .88, whip=8), [ink()], [crowd(12, [-9, -60, 9, -10], 0, 61, walk=.9, bothWays=True)], sfx=[("whoosh", 0), ("day", 0)])
shot(1, 6, OT(), [A("ott", -4.8, 0, 90, ["deadpan", "blank"], "sit")], cam([3.4, 3.0, 0], 15, -40, 13, .86), [item("bowl", (-3.0, 3.28, 0), size=.85, color="#8a5fc0"), item("bowl", (2.9, 3.28, 0), size=.85, color="#ffcf3a"), item("chair", keys=[{"f": 2, "at": [4.9, 0, 0, -90]}, {"f": 10, "at": [7.2, 0, .4, -110]}, {"f": 18, "at": [7.0, 0, 0, -80]}, {"f": 27, "at": [4.9, 0, 0, -90]}], jig=28, color="#8a6ab0", cushion="#3f6fb0")], sfx=[("scrape", 2), ("scrape", 18)], sh=IN)
shot(1, 10, room(**PA), [A("mom", *SM, "deadpan", "sit"), A("kid", *SK, "blank", "sit")], cam([2.7, 3.9, -.2], 9, -38, 24, .84), bowls([0, 34], 2) + [chair0()], sfx=[("slurp", 8), ("slurp", 30)], sh=IN)
shot(2, 0, room(seats=[0, 1, 2]), fam(fk="deadpan", fd="deadpan", fm="deadpan", ck="sitTurnR", cm="sitTurnR"), cam([-2.4, 4.2, -2], 19, 12, 9, .9), bowls(pip=False) + [item("dishes", (-6.4, 3.55, -6.9)), item("chair", (6.6, 0, .5), cushion="#e2604a", yaw=-130)], sfx=[("wash", 0)], sh=IN)
SINK = lambda **k: item("dishes", (-6.4, 3.55, -6.7), **k); shot(2, 3, room(table=False), [], cam([-5.4, 4.9, -7], 8.6, 16, 10, .84), [SINK()], sfx=[("wash", 0), ("clink", 14)], sh=([-6, 3, -7], 14))
# 3 the rule
shot(3, 0, room(table=False), [A("mom", 0, -3, 0, ["angryTalk", "angryFrown"], "pointUp")], cam([0, 4.4, -3], 10.6, 8, 2, .88), sfx=[("hit", 0)], sh=IN)
shot(3, 4, room(**PA), [A("mom", *SM, ["neutralTalk", "worried"], ["sit", (I(3, 6), "shush")]), A("kid", *SK, ["bigHappy", "blank"], "sitLean")], cam([1.6, 4.2, -1.6], 14, -24, 12, .84), bowls(pip=False) + [item("bowl", BP, yaw=-90, spoon=1, sf=4, **ES), chair0(), say("Hi! What's your n—", [-.6, 7.4, -2], 5.6, 1.3, f0=2)], sfx=[("pop_a", 2), ("shh", 14)], sh=IN)
# 4 the fog
DUSK = dict(night=1, lit=1, moon=[60, 120, 420, 34]); shot(4, 0, town([0, 0, 34], "L_NIGHT", **DUSK), [A("leo", -2.6, -3, 0, "worried", "runLeaning", to=[-2.6, -3.1]), A("teach", 2.4, 2, 180, "worried", "runLeaning", to=[2.4, -14])], cam([0, 6, 6], 32, 180, 3, .9), [wall(keys=[{"f": 0, "at": [0, -1, 44]}, {"f": 50, "at": [0, -1, 24]}], w=110, h=16, d=20)], [crowd(8, [-12, -6, 12, 8], 180, 9, run=True, walk=1, oneWay=True, mood="worried")], sfx=[("fog", 0), ("bellfar", 0)], sh=([0, 2, 6], 30))
shot(4, 7, town([0, 0, 66], "L_NIGHT", **DUSK), [A("biker", 0, 0, 172, ["worried", "scream"], "armsUp")], cam([0, 4.6, 0], 14, 172, 4, .84), [wall((0, -1, 22), w=60, h=18, d=8, count=70), wall(keys=[{"f": 12, "at": [0, -1, 18]}, {"f": 40, "at": [0, -1, 2]}], w=24, h=9, d=5, count=30, size=9, opacity=.6), fade("#caa07a", (0, 1), (14, 1), (36, 0))], sfx=[("hum", 0), ("vanish", 8)])
# 5 the weird part
k = A("kid", 0, 0, 0, ["neutralTalk", "smug"], "rest", talk=True); shot(5, 0, K0(-40, "L_GOLD", lit=.6), [k], cam([0, 4.2, 0], 8.6, 12, 2, .88, whip=-8), [ink()], [crowd(9, [-9, -50, 9, -12], 0, 23, walk=.8, bothWays=True)], sfx=[("whoosh", 0)])
shot(5, 5, K0(-60, "L_GOLD"), [A("kid", -2, .6, 62, "neutralTalk", "point", talk=[I(5, 5), I(5, 9)]), A("baker", 2.4, 0, -44, ["happyArcs", "blank"], "rest")], cam([.2, 4.5, 0], 13, 4, 3, .88), [ink(), say("Who did it take?", [-1.4, 7.6, .4], 6, 1.5)], [crowd(8, [-9, -40, 9, -9], 0, 24, walk=.8, bothWays=True)], sfx=[("pop_a", 0)])
shot(5, 10, K0(-112, "L_GOLD"), [A("gary", 0, 0, 0, "neutralTalk", "shrugOut"), A("teach", -4.4, -1, 14, "worried", "shrugOut"), A("fire1", 4.4, -1, -14, "blank", "shrugOut"), A("baker", -2.4, -4.4, 6, "nervous", "shrugOut"), A("ott", 2.4, -4.4, -6, "deadpan", "shrugOut")], cam([0, 4.6, -1], 20, -4, 5, .84), [say("Uhhh...", [0, 9.4, 1], 5, 1.7, f0=8)], [crowd(16, [-16, -18, 16, -9], 0, 25)], sfx=[("tuba", 6)])
# 6-7 me
shot(6, 0, K0(-24), [A("kid", 0, 0, 0, ["bigHappy", "neutralTalk"], "wave", talk=[I(6), I(6, 3)])], cam([0, 4.2, 0], 11, 8, 3, .84), [ink()], [crowd(12, [-9, -60, 9, -10], 0, 31, walk=.9, bothWays=True)], sfx=[("day", 0), ("pop_b", 0)])
shot(6, 4, K0(-24), [A("kid", -2.1, 0, 58, "nervous", "rest"), A("maya", 2.1, 0, -58, ["bigHappy", "deadpan"], "wave")], cam([0, 4.4, 0], 11.6, -4, 2, .9), [ink(), say("Hi... Kevin?", [-1.6, 7.3, .4], 5, 1.4)], [crowd(6, [-9, -40, 9, -9], 0, 32, walk=.8)], sfx=[("pop_a", 0)])
shot(6, 5, K0(-60), [A("kidsock", 0, 0, 20, "dotSmile", "walk", to=[1, 2.4])], cam([.3, 2.2, 1], 9, 24, 8, .9), [ink()], [crowd(8, [-9, -40, 9, -9], 0, 33, walk=.8)], sfx=[("squish", 0), ("squish", 7)])
shot(6, 6, K0(-112), [A("kid", 0, -.4, 0, ["blank", "nervous"], "rest"), A("maya", -4, -2, 24, "bigHappy", "cheerLoop"), A("leo", 4, -2, -24, "bigHappy", "cheerLoop"), A("mom", -2.4, -4.6, 8, "happyArcs", "armsUp"), A("dad", 2.4, -4.6, -8, "happyArcs", "armsUp")], cam([0, 4.1, 0], 16, 4, 6, .84), [item("cake", (0, 0, 3.0)), ink(), say("Whose party is this?", [0, 8.4, 1], 7.4, 1.5, f0=12)], [crowd(14, [-14, -18, 14, -8], 0, 34, cheer=.6, mood="cheer")], sfx=[("party", 0), ("tuba", 22)])
shot(7, 0, K0(-96), [A("maya", 0, 0, 0, ["smug", "laugh"], "point"), A("leo", -3.2, -2, 12, "laugh", "point"), A("teach", 3.4, -3, -12, "smug")], cam([0, 4.2, 0], 12.4, -10, 1, .86, whip=8), [say("GOLDFISH!", [0, 8, .5], 6.6, 1.9, f0=14, bg="#ffb05a")], [crowd(12, [-12, -18, 12, -8], 0, 35)], sfx=[("laugh", 0), ("blub", 16)])
# 8-9 the arms
ARM = lambda lines, **k: item("arm", (0, 4, 0), skin=KID, lines=lines, **{"size": .62, **k})
N1 = [["EGGS", 86, .33, .2, -.06], ["left shoe = LEFT", 78, .66, .17, .03], ["MOM: green coat", 92, .52, .42, -.03], ["door: PULL", 82, .82, .6, .05], ["TUESDAY", 74, .3, .66, .08], ["do NOT lick that", 76, .58, .82, -.02]]
shot(8, 0, K0(-4), [A("kid", 0, 0, 10, ["deadpan", "dotSmile"], "writeArm")], cam([.4, 3.9, 0], 9.4, 24, 9, .86), [ink()], [crowd(8, [-9, -50, 9, -10], 0, 41, walk=.9, bothWays=True)], sfx=[("scribble", 0)])
shot(8, 5, K0(-4), [], cam([.4, 3.9, 0], 12.6, -6, 2, .84), [ARM(N1, pen=1, penY=.7)], [crowd(8, [-9, -40, 9, -12], 0, 42, walk=.9, bothWays=True)], sfx=[("scribble", 0)])
BED = lambda **p: room("bedroom", "L_ROOMDAY", night=0, **p); shot(8, 8, BED(), [A("kidpj", 5.2, -1.4, -20, ["eyesClosedTalk", "deadpan"], "writeArm")], cam([4.0, 4.4, -2], 14, 6, 5, .86), [ink()], sfx=[("rooster", 0), ("scribble", 8)], sh=([4, 2, -2], 22))
shot(8, 15, BED(), [A("kidpj", 0, -2, 0, ["blank", "worried"], "readArm")], cam([.3, 4.2, -2], 8.2, -14, 4, .86), [ink()], sfx=[("hum", 6)], sh=IN)
N2 = [["nice dad = DAD", 70, .3, .17, -.04], ["feed fish?", 66, .74, .17, .05], ["SAVE THE CRUSTS FOR PIP", 82, .53, .5, -.02], ["big hat", 66, .3, .84, .04], ["4 + 3 = 7", 66, .72, .84, -.03]]
shot(9, 0, BED(), [], cam([.2, 4.0, 0], 12, 4, 3, .9), [ARM(N2, mark=2, markAt=fr(I(9, 3), I(9)))], sfx=[("sparkle", 14)], sh=IN)
shot(10, 0, room(look="L_ROOMDAY", night=0, **PA), [A("kid", -.9, -2.9, -6, ["neutralTalk", "blank"], [(I(10, 1), "shrugOut")], talk=True)], cam([1.0, 4.6, -2], 12.4, -8, 6, .88), [ink(), item("crust", (3.2, 5.0, -2.4)), item("plate", (2.9, 3.35, 0)), chair0()], sfx=[("crunch", 10), ("crunch", 20)], sh=IN)
# 11 Mom
shot(11, 0, room(look="L_ROOMDAY", night=0, table=False), [A("kid", -2.2, -2.4, 62, "neutralTalk", "reachForward"), A("mom", 2.2, -2.6, -62, ["happyArcs", "blank"], "rest")], cam([0, 4.3, -2.4], 11.8, 6, 3, .88), [ink()], sfx=[("memory", 0)], sh=IN)
shot(11, 4, room(look="L_ROOMDAY", night=0, table=False), [A("mom", 0, -2.6, -10, ["worried"], "sad")], cam([0, 4.3, -2.6], 8, -8, 0, .78), [item("tears", (0, 4.45, -2.6), yaw=-10)], sfx=[("memory", 0)], sh=IN)
# 12 toothbrushes
BTH = lambda: room("bath", "L_ROOMDAY", night=0, table=False); shot(12, 0, BTH(), [], cam([0, 5.0, -5.6], 8.6, -12, 8, .8), [item("brushes", (0, 3.5, -5.0), size=.8)], sfx=[("sparkle", 16)], sh=([0, 3, -6], 14))
shot(12, 5, BTH(), [A("kidpj", 0, -3, 0, ["smug", "happyArcs"], "armsUp", talk=True)], cam([0, 4.9, -3], 10.6, 6, 1, .88), [ink(), item("marker", (-1.5, 6.3, -2.9), size=0.01)], sfx=[("chord", 24)], sh=IN)
# 13 the big fog
shot(13, 0, town([0, 0, 40], "L_NIGHT", **DUSK), [], cam([0, 13, 20], 46, 180, 1, .88), [wall(keys=[{"f": 0, "at": [0, 0, 70]}, {"f": 60, "at": [0, 0, 44]}], w=170, h=46, d=22, count=150, size=28)], [crowd(20, [-20, -6, 20, 8], 0, 51, mood="worried")], sfx=[("boom", 0), ("fog", 0)], sh=([0, 4, 8], 46))
shot(13, 5, town([0, 0, 30], "L_FOG", night=1, lit=1), [A("leo", -3, 2, 180, "scream", "runLeaning", to=[-3, -14]), A("baker", 3.6, 6, 180, "scream", "runLeaning", to=[3.6, -10]), A("maya", .6, 9, 180, "scream", "runLeaning", to=[.6, -7])], cam([0, 5.4, -2], 22, 178, 5, .96, t2=[0, 5.4, -12]), [wall(keys=[{"f": 0, "at": [0, -1, 24]}, {"f": 60, "at": [0, -1, 8]}], w=60, h=24, d=10, count=70, size=17)], [crowd(22, [-9, -14, 9, 8], 180, 52, run=True, walk=1, oneWay=True, mood="panic")], sfx=[("panic", 0), ("run", 0)])
# 14-15 the mayor's fan
FAN = lambda at=-60, **p: town([0, 0, 38], "L_FOG", night=1, lit=1, fan=1, fanZ=47, fanAt=at, **p)
shot(14, 0, FAN(20), [A("gary", 3.6, -2, 160, "smug", [(I(14, 2), "castForward")])], cam([1.8, 5.6, -1], 17, 166, 3, .88), [], sfx=[("clunk", 9), ("motor", 10)])
shot(14, 5, FAN(-10), [A("gary", 0, 0, 0, "bigHappy", "armsUp")], cam([0, 9, 4], 27, 176, 0, .86), [wall((0, 0, 30), w=80, h=26, d=12, count=70, size=20)], [crowd(10, [-12, -8, 12, -4], 0, 53, cheer=.7, mood="cheer")], sfx=[("motor", 0), ("cheer", 0)], sh=([0, 5, 6], 30))
shot(14, 7, FAN(-60), [A("gary", 0, -2, 176, ["bigHappy", "hollowShock"], "coverEars")], cam([0, 5.4, -2], 15, 168, 4, .9, shake=RUM(4, 40, .7)), [wall(keys=[{"f": 0, "at": [0, 0, 32]}, {"f": 22, "at": [0, 0, 13]}, {"f": 44, "at": [0, 0, 0]}], w=34, h=14, d=7, count=56, size=10), fade("#f2c4a4", (0, 1), (24, 1), (42, 0))], sfx=[("wind", 0), ("vanish", 24)])
HT = lambda: town([0, 0, 10], "L_FOG", night=1, lit=1, fan=1, fanZ=47, fanAt=-60); HATC = dict(color="#1f8a5a"); shot(15, 0, HT(), [A("teach", -3.6, -.6, 46, ["worried", "blank"], "lookDown"), A("baker", 3.6, -.8, -46, ["blank"], [(I(15, 3), "shrugOut")]), A("leo", 0, -4, 0, ["blank", "worried"], "lookDown")], cam([0, 3.9, -.6], 16, 4, 12, .86), [item("hat", (0, 0, 1), h=5, drop=0, size=1.1, **HATC), mist(at=[0, 0, 4], box=[24, 2, 14], size=8, opacity=.4)], [crowd(8, [-9, -14, 9, -8], 0, 54, mood="worried")], sfx=[("pop_b", 12), ("tuba", 30)])
shot(15, 9, HT(), [A("leo", 0, 0, 0, ["deadpan", "blank"], "rest")], cam([0, 3.4, 1], 10, -10, 6, .84), [item("hat", (0, 0, 3.0), size=1.35, spin=1, **HATC), mist(at=[0, 0, 4], box=[20, 2, 12], size=8, opacity=.4)], sfx=[("boing", 24)])
# 16 the firemen
TR = lambda look="L_FOG", **p: town([0, 0, 4], look, night=1, lit=1, truck=[-4.6, -5, .18], **p)
shot(16, 0, TR(), [A("fire1", 2.0, -4, 0, "grittedAngry", "runLeaning", to=[1.2, 14]), A("fire2", 5.2, -7, 0, "grittedAngry", "runLeaning", to=[4.0, 10])], cam([.6, 4.8, 4], 20, 174, 6, .9), [wall((0, -1, 28), w=60, h=22, d=10, count=70, size=17), fade("#8f5c3c", (0, 1), (26, 1), (40, 0)), fade("#f4cba8", (0, 1), (32, 1), (44, 0))], sfx=[("siren", 0), ("steps", 0), ("vanish", 32)])
shot(16, 5, TR(), [A("ott", 2.6, 2, -40, ["blank", "neutralTalk"], "cupEar"), A("teach", 6.2, 1, -50, "worried", [(I(16, 11), "shrugOut")])], cam([1, 5, 0], 21, 18, 5, .86), [say("Whose is this?", [2.4, 8.6, 2], 6, 1.5, f0=18), mist(at=[0, 0, 6], box=[30, 2, 18], size=9, opacity=.4)], sfx=[("siren", 0), ("pop_a", 18)])
# 17 Dad
d, k = A("dad", 0, -7, 0, "grittedAngry", "carry", to=[0, 3]), A("kid", 0, -5.5, 180, "worried", "carried", to=[0, 4.5]); shot(17, 0, K0(-8, "L_FOG", night=1, lit=1), [d, k], cam([0, 5.4, -3], 17, 14, 6, 1, t2=[0, 5.4, 3]), [wall((0, -1, -24), w=50, h=20, d=10, count=60, size=15), ink()], [crowd(10, [-9, -18, 9, -8], 0, 71, run=True, walk=1, oneWay=True, mood="panic")], sfx=[("run", 0), ("fog", 0)])
RF = lambda look="L_FOG", **p: town([-21, 21, 14], look, night=1, lit=1, **p); SEA = lambda y=-16, **k: wall((0, -16, 0), floor=-20, w=170, h=4, d=170, count=150, size=22, opacity=.9, **k)
shot(17, 4, RF(), [A("dad", 2.0, 0, -58, "worried", "rest"), A("kid", -2.0, 0, 58, "worried")], cam([0, 5, 0], 20, 34, 10, .84), [SEA(), ink()], sfx=[("wind", 0)])
shot(17, 7, RF(), [A("dadshirt", 1.8, 0, -62, ["happyArcs", "worried"], "reachForward"), A("kidjk", -1.9, 0, 62, ["worried", "blank"], "rest")], cam([0, 4.4, 0], 11.4, 6, 3, .86), [SEA()], sfx=[("cloth", 4), ("memory", 0)])
shot(17, 12, town([0, 0, 14], "L_FOG", night=1, lit=1), [A("dadshirt", -5, -4, 40, "grittedAngry", "runLeaning", to=[0, 4])], cam([-1.6, 4.6, 0], 17, 196, 6, .9), [wall((4, -1, 15), w=50, h=18, d=10, count=64, size=14), fade(DAD, (0, 1), (24, 1), (46, 0))], sfx=[("steps", 0), ("vanish", 28)])
# 18-20 the man in the fog
shot(18, 0, RF(), [A("kidjk", 3.4, 0, 80, "worried", "rest")], cam([0, 5, 0], 42, 50, 18, .84), [SEA()], sfx=[("wind", 0)], sh=([0, 2, 0], 34))
shot(18, 2, RF(), [A("kidjk", 4.6, 0, 90, ["worried", "blank"], "lookDownFar")], cam([4.6, 4.2, 0], 8.6, 66, -4, .88), [SEA(-17)], sfx=[("wind", 0)])
ROOFCAM = dict(az=-90, el=52); shot(19, 0, town([0, 0, 14], "L_FOG", night=1, lit=1), [A("forgot", 2.5, 0, -90, "scream", "waveBoth")], cam([2.4, 2.8, 0], 23, -84, 40, .74), [wall((0, 0, 0), w=30, h=3.4, d=44, count=46, size=9, opacity=.45), fade(FORGOT, (0, .75), (90, .8), flicker=1)], sfx=[("hum", 0), ("muffled", 0)])
shot(19, 9, RF(), [A("kidjk", 4.6, 0, 90, "blank", "lookDownFar")], cam([4.6, 4.5, 0], 6.2, 82, 0, .84), [SEA(-17)], sfx=[("heart", 0)])
shot(20, 0, RF(), [A("kidjk", 4.6, 0, 90, ["blank", (I(20, 5), "hollowShock")], "lookDown")], cam([4.6, 3.5, 0], 8.2, 90, 4, .74), [SEA(-17)], sfx=[("sting", 20)])
# 21-23 Dad
N3 = [["door: PULL", 66, .3, .15, .03], ["plaid shirt", 104, .42, .38, -.03], ["bad pancakes", 104, .58, .62, .02], ["= DAD", 130, .82, .86, -.05], ["TUES?", 60, .24, .84, .08]]
shot(21, 0, RF(), [], cam([.5, 3.7, 0], 14, 6, 3, .9), [SEA(-21), ARM(N3, sleeve=JK, cuff=JT)], sfx=[("cloth", 0), ("heart", 6)])
shot(21, 5, town([0, 0, 14], "L_FOG", night=1, lit=1), [A("forgot", 0, 0, 0, "scream", "waveBoth")], cam([0, 3.4, 0], 11, 6, 3, .8), [wall((0, -1, -9), w=40, h=18, d=8, count=50, size=12), fade(FORGOT, (0, .68), (30, .8), flicker=1)], sfx=[("heart", 0)])
shot(21, 7, room(look="L_ROOMDAY", night=0, **PA), [A("dadshirt", 0, -4.4, 0, "bigHappy", "presentPlate")], cam([0, 4.5, -3], 12.4, -8, 17, .86), [item("pancakes", (.4, 3.3, -.2), size=.62)], sfx=[("sizzle", 0), ("tuba", 0)], sh=IN)
shot(21, 9, RF(), [], cam([1.7, 3.1, 0], 9.4, 2, 2, .8), [SEA(-21), ARM(N3, sleeve=JK, cuff=JT, mark=3)], sfx=[("sparkle", 0)])
shot(22, 0, RF(), [A("kidjk", 4.6, 0, 90, "scream", "castUpBoth")], cam([4.6, 4.6, 0], 9, 74, -6, .8, shake=RUM(0, 20, .8)), [SEA(-17), rings([6.5, 4.6, 0], (0, 5, 10), axis="z", yaw=90, r1=12, color="#ffe27a")], sfx=[("shout", 0), ("rise", 4)])
shot(23, 0, town([0, 0, 14], "L_FOG", night=1, lit=1), [A("dadshirt", 0, 0, 0, ["scream", (I(23, 4), "bigHappy")], "waveBoth")], cam([0, 4, 0], 14.6, -6, 3, .8), [wall((0, -1, -12), w=44, h=18, d=8, count=50, size=12), fade(DAD, (0, .35), (22, 1)), rings([0, 3, 0], (6, 14), r1=11, color="#ffe27a")], sfx=[("reveal", 4)])
# 24-25 what the fog does
GH = [("maya", "#6b422b", -4, 2, 30), ("biker", "#caa07a", 4.2, 1, -30), ("fire1", "#8f5c3c", -2, -5, 10), ("fire2", "#f4cba8", 2.4, -6, -10), ("gary", "#f2c4a4", 0, 3, 0), ("steve", "#a8714c", -5.6, -9, 14)]
shot(24, 0, K0(-20, "L_FOG", night=1, lit=1), [A(c, x, z, y, "scream", "waveBoth" if i % 2 else "armsUp") for i, (c, s, x, z, y) in enumerate(GH)], cam([0, 5.4, -2], 29, -6, 9, .84), [fade(s, (i * 5, 0), (12 + i * 4, .78), flicker=1) for i, (c, s, x, z, y) in enumerate(GH)] + [wall((0, -1, -26), w=50, h=20, d=10, count=60, size=15), mist(at=[0, 0, 0], box=[24, 2, 22], size=9, opacity=.35)], sfx=[("hum", 0), ("muffled", 10)])
shot(24, 5, RF(), [A("kidjk", 0, 0, 20, ["neutralTalk", "worried"], "rest", talk=True)], cam([0, 4.3, 0], 9, 14, 2, .86), [SEA()], sfx=[("chordlow", 0)])
shot(24, 10, K0(-44, "L_FOG", night=1, lit=1), [A("fire1", 0, 0, 0, "worried", "rest"), A("teach", -3, -12, 0, "neutralTalk", "walk", to=[-2.6, 4]), A("baker", 3.2, -7, 0, "neutralTalk", "walk", to=[2.8, 7]), A("leo", -6, 6, 180, "dotSmile", "walk", to=[-5.6, -6])], cam([0, 4.6, 0], 16, 4, 4, .84), [fade("#8f5c3c", (0, 1), (20, 1), (62, .22)), mist(at=[0, 0, 0], box=[24, 2, 22], size=9, opacity=.3)], sfx=[("steps", 0), ("vanish", 24)])
shot(25, 0, K0(-44, "L_FOG", night=1, lit=1), [A("maya", -1.6, .2, 62, "scream", "waveBoth"), A("leo", 2.0, 0, -50, ["blank", "deadpan"], "rest")], cam([.2, 4.5, 0], 10.6, 4, 2, .82), [fade("#6b422b", (0, .74), (70, .6), flicker=1), rings([-.6, 4.5, .4], (0, 12, 24, 36), axis="z", yaw=62, r1=4, color="#cfe0ff", w=.03, opacity=.5), mist(at=[0, 0, -4], box=[24, 2, 12], size=9, opacity=.35)], sfx=[("muffled", 0), ("muffled", 40)])
# 26-29 Gary
shot(26, 0, K0(-70, "L_FOG", night=1, lit=1), [A("kidjk", 0, 6, 180, "grittedAngry", "runLeaning", to=[0, -10])], cam([0, 4.6, 3], 15, 168, 5, 1, t2=[0, 4.6, -12]), [wall((0, -1, 24), w=50, h=22, d=10, count=60, size=15)], sfx=[("run", 0), ("drum", 0)])
SCH = lambda: room("school", "L_ROOM", table=False); shot(26, 7, SCH(), [A("kidjk", -1.9, -5.0, 6, ["grittedAngry", (I(26, 11), "scream")], "reachForward", talk=[I(26, 11), I(26, 11)])], cam([-1.2, 5, -4], 12, 0, 4, .84), sfx=[("clunk", 4), ("feedback", 12)], sh=IN)
SKY = lambda look="L_FOG", **p: town([-44, 15.6, -150], look, night=1, lit=1, **p); shot(26, 12, HT(), [], cam([0, 1.8, 1], 12, 8, 8, .84), [item("hat", (0, 0, 1), size=1.3, **HATC), mist(at=[0, 0, 4], box=[24, 2, 14], size=8, opacity=.22)], sfx=[("wind", 0), ("cricket", 2)])
shot(27, 0, SCH(), [A("kidjk", -2.0, 0, 0, ["nervous", "bigHappy"], "elbow")], cam([-1.7, 4.8, 0], 9.4, -8, 4, .86), sfx=[("cloth", 0), ("sparkle", 24)], sh=IN)
N4 = [["do NOT lick", 66, .3, .17, .04], ["BIG HAT", 126, .5, .42, -.03], ["= GARY", 136, .62, .74, .02], ["soup?", 60, .22, .8, -.06]]
shot(27, 8, SCH(), [], cam([.3, 4, 0], 11.4, -4, 2, .86), [ARM(N4, sleeve=JK, cuff=JT, mark=2, markAt=10)], sfx=[("pop_b", 10)], sh=IN)
shot(28, 0, SKY(), [], cam([0, 6.4, -2], 19, 20, 4, .9, shake=RUM(0, 30, 1)), [rings([2, 5.6, 4], (0, 5, 10, 16, 22), axis="z", yaw=36, r1=26, color="#ffe27a", w=.04, k=1.8), wall((20, -12, 40), w=150, h=8, d=70, count=90, size=24)], sfx=[("horn", 0)], sh=([0, 3, 0], 26))
shot(29, 0, HT(), [A("gary", 0, 0, 0, ["hollowShock", "happyArcs"], "rest")], cam([0, 5.2, 0], 13, -6, 3, .84), [fade("#f2c4a4", (0, 0), (9, 1)), rings([0, 1, 0], (0, 7), r1=10, color="#ffe27a"), mist(at=[0, 0, 5], box=[24, 2, 12], size=8, opacity=.4)], sfx=[("reveal", 0), ("pop_a", 4)])
# 30 everybody
shot(30, 0, SCH(), [A("kid", -2.0, 0, 0, "scream", "readArm", talk=[I(30), I(30, 3)])], cam([-1.7, 4.8, 0], 10, 0, 4, .86), [ink()], sfx=[("names", 0)], sh=IN)
shot(30, 4, SCH(), [A("kid", 3.4, .6, 0, ["grittedAngry", "scream"], "floorSit", talk=[I(30, 4), I(30, 7)])], cam([3.4, 2.7, 1], 9.4, 10, 14, .86), [ink(legs=.5)], sfx=[("names", 0)], sh=IN)
OUTF = [A("maya", -3.4, -9, 0, "bigHappy", "walk", to=[-3.0, 2]), A("biker", 3.6, -11, 0, "happyArcs", "walk", to=[3.2, 0]), A("fire2", .2, -14, 0, "bigHappy", "walk", to=[.2, -3])]
shot(30, 8, K0(-6, "L_DAWN", lit=.5), OUTF, cam([0, 5, -2], 23, -4, 6, .86), [wall((0, -1, -26), w=50, h=18, d=10, count=60, size=15, color="#fff0e6", dark="#e0a8b0")], [crowd(20, [-9, -36, 9, -12], 0, 91, walk=1, oneWay=True, mood="happy")], sfx=[("chord", 0), ("steps", 0)])
shot(30, 15, K0(-6, "L_DAWN", lit=.5), [A("fire1", -2, -1, 8, "bigHappy", "wave"), A("fire2", 2, -1, -8, "happyArcs", "armsUp"), A("mom", 0, -4.4, 0, "bigHappy", "wave")], cam([0, 4.5, 0], 14, 4, 3, .86), [wall((0, -1, -20), w=50, h=16, d=10, count=50, size=15, color="#fff0e6", dark="#e0a8b0")], [crowd(12, [-9, -16, 9, -7], 0, 92, cheer=.6, mood="cheer")], sfx=[("cheer", 0)])
# 31-33 that night
shot(31, 0, room(**PA), fam(fk="happyArcs", fd="bigHappy", fm="happyArcs", dad="dad"), cam([0, 4, -1], 21, -6, 8, .88), bowls(pip=False) + [item("bowl", BP, **ES), chair0(), ink()], sfx=[("night", 0), ("clock", 0)], sh=IN)
shot(31, 6, room(**PA), [A("kid", *SK, ["happyArcs", "blank"], "sitLean"), A("mom", *SM, "blank", "sitTurn")], cam([1.6, 3.3, -.4], 16, 50, 15, .86), bowls(pip=False) + [item("bowl", BP, **ES), slide(fr(I(31, 9), I(31, 6)) - 2), ink()], sfx=[("scrape", 6), ("thud", 34)], sh=IN)
shot(32, 0, room(**PA), [A("kid", *SK, "blank", "sitLean")], cam([2.4, 4.0, -.4], 9.4, -40, 20, .86), bowls([0, 22], 0) + [chair0(), ink()], sfx=[("slurp", 8)], sh=IN)
shot(32, 4, room(**PA), [A("kid", *SK, "worried", "sitTurnR")], cam([-4.0, 4.9, -5], 12.6, 20, 9, .84), [SINK(), item("chair", (6.6, 0, .5), yaw=-130, cushion="#e2604a"), ink()], sfx=[("wash", 0), ("clink", 16)], sh=IN)
shot(33, 0, room(**PA), [A("kid", *SK, ["blank", "worried"], "sit", look=[-.04, 0])], cam([-2.3, 4.5, -3.2], 8.4, 8, 2, .78), [SINK(), ink()], sfx=[("wash", 0), ("heart", 30)], sh=IN)
# 34-36 Pip
shot(34, 0, room(**PA), [], cam([.2, 4.6, 2], 12.6, 5, 4, .88), [item("arm", (0, 4.4, 2), size=.62, skin=KID, lines=N2, mark=2, markAt=12), SINK()], sfx=[("sparkle", 12)], sh=IN)
shot(34, 6, room(table=False), [A("kid", -2.2, -5.2, 236, ["worried"], "walk", to=[-3.0, -5.6])], cam([-4.0, 4.9, -6], 12.6, 20, 6, .86), [SINK(), ink()], sfx=[("heart", 0)], sh=IN)
shot(35, 0, room(table=False), [A("kid", -3.0, -5.4, 268, "blank", "rest", talk=[I(35), I(35)])], cam([-4.4, 5.0, -6], 10.2, 2, 4, .84), [SINK(still=10), ink()], sfx=[("quiet", 0), ("drip", 26)], sh=IN)
SUDS = [item("suds", (-6.9, 4.2, -5.0), n=26, size=.9), item("suds", (-5.0, 4.2, -5.0), n=26, size=.9)]
shot(36, 0, room(table=False), [A("pip", -6.0, -4.9, 46, ["hollowShock", "worried"], "holdFront", blink=False)], cam([-5.6, 4.3, -5], 9.8, 30, 3, .82), [fade(PIP, (0, 0), (12, 1)), item("suds", (-5.7, 3.1, -3.2), n=34, size=1.2), item("suds", (-4.3, 3.1, -4.4), n=34, size=1.2), rings([-6, .2, -4.9], (2, 9), r1=8, color="#ffe27a")], sfx=[("reveal", 0), ("sparkle", 6)], sh=IN)
shot(36, 7, room(table=False), [A("pip", -1.5, -3, 70, ["bigHappy", "happyArcs"], "hug"), A("kid", 1.5, -3, -70, "happyArcs", "hug"), A("mom", 3.9, -6.6, -28, "hollowShock", "rest"), A("dad", -4.2, -6.4, 30, "hollowShock", "rest")], cam([0, 4.3, -3.4], 19, 2, 5, .9), [ink()], sfx=[("chord", 0)], sh=IN)
# 37 what we never saw
shot(37, 0, room(**PA), fam(fk="neutralTalk", fd="neutralTalk") + [A("pip", 7.4, -.4, -84, "worried", "sad")], cam([3.4, 3.8, -1], 19, -28, 9, .84), bowls(pip=False) + [item("bowl", BP, **ES), chair0(), ink()], sfx=[("memory", 0)], sh=IN)
shot(37, 2, K0(-6, "L_NIGHT", **NT), [A("pip", -2, -5, 14, "worried", "walk", to=[-.6, 2])], cam([-.8, 4.4, 1], 15, 8, 4, .86), [mist(at=[0, 0, -6], box=[30, 3, 12], opacity=.3)], [crowd(6, [-9, -30, 9, -8], 0, 95, walk=.7, bothWays=True)], sfx=[("steps", 0), ("memory", 0)])
shot(37, 8, room(**PA), fam(fk="blank", ck="sit", fd="deadpan", fm="deadpan") + [A("pip", *SP, ["worried", "dotSmile"], "sitEat")], cam([3.3, 3.8, -.8], 15, -30, 11, .84), bowls(pip=False) + [item("bowl", BP, **ES), chair0(), ink()], sfx=[("memory", 0), ("scrape", 0)], sh=IN)
shot(37, 15, room(**PA), [A("kid", *SK, ["neutralTalk", "blank"], "sit", look=[0, 0]), A("pip", 2.4, -3.2, -58, ["bigHappy", (I(37, 18), "worried")], ["sit", "wave"])], cam([.1, 4.4, -3.2], 15.5, -4, 8, .84), bowls() + [chair0(), ink()], sfx=[("memory", 0)], sh=IN)
# 38-39 all over town
shot(38, 0, town([0, 0, -8], "L_NIGHT", lit=1, **NT), [A("teach", -5.8, -3, 60, "neutralTalk", "sit"), A("baker", 5.8, 1, -60, "worried", "sit"), A("maya", 0, -11, 0, "neutralTalk", "sit")], cam([0, 6, -6], 31, 4, 9, .84), [item("chair", (-5.8, 0, -3), yaw=60, color="#58c0d8"), item("chair", (-2.6, 0, -1.2), yaw=-120, color="#ffcf5a"), item("chair", (5.8, 0, 1), yaw=-60, color="#ff8f7c"), item("chair", (2.6, 0, 2.8), yaw=120, color="#58b85a"), item("chair", (0, 0, -11), color="#c99be0"), item("chair", (0, 0, -6.8), yaw=180, color="#fff4e2"), say("Bob?", [-4.6, 7, -3], 2.8, 1.3), say("Carol?", [4.8, 6.6, 1], 3.6, 1.3, f0=8, bg="#ffe08a")], sfx=[("night", 0), ("pop_a", 0), ("pop_b", 8)])
shot(38, 9, K0(-100, "L_NIGHT", lit=1, **NT), [A("gary", -2.3, 0, 84, ["neutralTalk", "angryTalk"], "sit")], cam([.2, 4.6, 0], 13, 2, 4, .88), [item("chair", (-2.3, 0, 0), yaw=84, color="#58c0d8"), item("chair", (2.6, 0, 0), yaw=-90, color="#ffcf5a"), say("Linda? Keith?", [-.2, 5.7, .6], 5, 1.2), say("Big Keith?", [.6, 7.05, .6], 4.4, 1.2, f0=22, bg="#9fe8ff"), say("LITTLE Keith?", [-.3, 8.4, .6], 5.2, 1.2, f0=42, bg="#ffc0d0")], [crowd(8, [-10, -18, 10, -8], 0, 96, walk=.5)], sfx=[("pop_a", 0), ("pop_b", 22), ("pop_a", 42)])
shot(39, 0, OT(), [A("ott", -4.8, 0, 90, ["eyesClosedTalk", "worried"], "sitLean")], cam([-.6, 4.6, 0], 19, 36, 9, .84), [item("bowl", (-3.0, 3.28, 0), size=.85, color="#8a5fc0"), item("bowl", (2.9, 3.28, 0), size=.85, color="#ffcf3a"), item("chair", (4.9, 0, 0), yaw=-90, color="#8a6ab0", cushion="#3f6fb0"), say("...Steve?", [-3, 7.6, 1], 4.4, 1.5, f0=32)], sfx=[("clock", 0), ("pop_a", 32)], sh=IN)
shot(39, 9, OT(), [A("steve", 4.9, 0, -62, ["bigHappy", "happyArcs"], ["sit", "wave"])], cam([4.2, 4.2, 0], 11.6, -40, 6, .86), [item("bowl", (2.9, 3.28, 0), size=.85, color="#ffcf3a", empty=1), item("chair", (4.9, 0, 0), yaw=-90, color="#8a6ab0", cushion="#3f6fb0"), fade("#a8714c", (0, 0), (6, 1))], sfx=[("reveal", 0), ("chord", 0)], sh=IN)
# 40-41 the end
k = A("kid", 0, 0, 0, ["neutralTalk", "smug"], "shrugOut", talk=True); BR_ = dict(brow="PIP", browY=.66); shot(40, 0, K0(-4, lit=.3), [k], cam([0, 4.0, 0], 12.6, -10, 2, .86), [ink()], [crowd(14, [-9, -60, 9, -10], 0, 97, walk=.9, bothWays=True)], sfx=[("day", 0)])
shot(40, 4, K0(-4, lit=.3), [A("kid", -1.7, 0, 30, ["bigHappy"], "rest", talk=True), A("pip", 1.9, -.2, -30, ["bigHappy", "smug"], "rest")], cam([0, 4.3, 0], 12, 2, 3, .88), [ink(), item("marker", (1.4, 2.6, .8), size=1)], [crowd(10, [-9, -50, 9, -10], 0, 98, walk=.9, bothWays=True)], sfx=[("sparkle", 6)])
shot(41, 0, K0(-4, lit=.3), [A("pip", 2.0, -1.2, -30, ["smug", "laugh"], "rest"), A("kid", -.7, 0, 6, "dotSmile", "rest", talk=False)], cam([.2, 4.5, 0], 10.4, 3, 2, .74), [ink(**BR_), item("marker", (2.9, 3.0, .2), size=.8)], [crowd(8, [-9, -50, 9, -12], 0, 99, walk=.9, bothWays=True)], sfx=[("blub", 20)])

SND = []
for i, s in enumerate(shots):
    t0 = W[s["cue"]]['s'] if i else 0; t1 = W[shots[i + 1]["cue"]]['s'] if i + 1 < len(shots) else W[-1]['e'] + 1.07
    for n, f in s.pop("x_sfx"): SND.append([n, round(t0 + f / 30, 3), round(t1 - t0 - f / 30, 3)])
json.dump(SND, open(H + '/sounds.json', 'w')); json.dump(CAST, open(OUT + '/cast.json', 'w'))
json.dump({"audio": "", "width": 1080, "height": 1920, "names": ["Pip", "Gary", "Steve", "Goldfish", "Ott"], "shots": shots}, open(OUT + '/story.json', 'w'))
print(len(shots), 'shots', len(SND), 'sounds', 'longest', max(round((W[shots[i + 1]["cue"]]['s'] if i + 1 < len(shots) else W[-1]['e']) - W[s["cue"]]['s'], 2) for i, s in enumerate(shots)))
