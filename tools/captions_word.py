#!/usr/bin/env python3
"""timing.json -> one-word-at-a-time pop captions (yellow, thick black outline), story-channel style.

usage: captions_word.py timing.json out.ass [y_centre_px]
"""
import json, sys

timing, out = sys.argv[1:3]
Y = int(sys.argv[3]) if len(sys.argv) > 3 else 1240
words = json.load(open(timing))["words"]


def ts(t):
    t = max(0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Montserrat ExtraBold,118,&H0033F5FF,&H0033F5FF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,9,5,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
lines = []
for i, w in enumerate(words):
    s = w["s"]
    nxt = words[i + 1]["s"] if i + 1 < len(words) else w["e"] + 0.6
    e = nxt if nxt - w["e"] < 0.5 else w["e"] + 0.3  # hold through short gaps, clear on pauses
    txt = w["w"].strip(",.:;?!\"")
    # pop: 70% -> 112% -> 100%
    lines.append(f"Dialogue: 0,{ts(s)},{ts(e)},W,,0,0,0,,{{\\pos(540,{Y})\\fscx70\\fscy70\\t(0,70,\\fscx112\\fscy112)\\t(70,150,\\fscx100\\fscy100)}}{txt}")
open(out, "w").write(head + "\n".join(lines) + "\n")
print(len(lines), "word captions")
