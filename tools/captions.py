#!/usr/bin/env python3
"""words.json + script.json -> centre-screen animated ASS captions (1-3 words, keywords yellow, pop-in).

usage: captions.py timing.json script.json out.ass [y_centre_px]
"""
import json, sys

timing, script, out = sys.argv[1:4]
Y = int(sys.argv[4]) if len(sys.argv) > 4 else 1270
words = json.load(open(timing))["words"]
hi = {w.lower() for w in json.load(open(script)).get("highlight", [])}


def ts(t):
    t = max(0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


chunks, cur = [], []
for w in words:  # break after punctuation, at line changes, or at 3 words / 16 chars
    if cur and (cur[-1]["line"] != w["line"] or len(cur) == 3 or sum(len(x["w"]) for x in cur) + len(w["w"]) > 16):
        chunks.append(cur); cur = []
    cur.append(w)
    if w["w"][-1] in ",.:;?!": chunks.append(cur); cur = []
if cur: chunks.append(cur)

head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat ExtraBold,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,4,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines = []
for i, c in enumerate(chunks):
    s = c[0]["s"]
    nxt = chunks[i + 1][0]["s"] if i + 1 < len(chunks) else c[-1]["e"] + 0.6
    e = min(nxt, c[-1]["e"] + 0.45) if nxt - c[-1]["e"] > 0.45 else nxt
    parts = []
    for w in c:
        a, b = int((w["s"] - s) * 1000), int((w["e"] - s) * 1000)
        col = "&H1FD2FF&" if w["w"].lower() in hi else "&HFFFFFF&"  # yellow (BGR) for keywords
        # spoken word swells slightly, then settles: word-by-word emphasis
        parts.append(f"{{\\1c{col}\\alpha&H50&\\fscx88\\fscy88\\t({a},{a + 90},\\alpha&H00&\\fscx110\\fscy110)\\t({b},{b + 140},\\fscx100\\fscy100)}}"
                     + w["w"].upper().rstrip(",.:;"))
    txt = f"{{\\pos(540,{Y})\\fad(40,80)}}" + " ".join(parts)
    lines.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{txt}")
open(out, "w").write(head + "\n".join(lines) + "\n")
print(len(lines), "caption chunks")
