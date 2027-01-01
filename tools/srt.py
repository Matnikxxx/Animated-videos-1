#!/usr/bin/env python3
"""timing.json -> .srt subtitles (upload beside the video). Shorts: 1-4 words a cue. Long-form: pass a bigger limit.

usage: srt.py timing.json out.srt [max_characters=24]        srt.py --test
"""
import json, sys

def ts(t): ms = round(max(0, t) * 1000); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'

def srt(words, limit):
    cues = [[]]
    for w in words:
        c = cues[-1]
        if c and (c[-1]['line'] != w['line'] or c[-1]['w'][-1] in '.?!' or len(' '.join(x['w'] for x in c)) + 1 + len(w['w']) > limit): cues.append([]); c = cues[-1]
        c.append(w)
    out = []
    for i, c in enumerate(cues):  # hold a cue through a short gap, never into the next one
        e = c[-1]['e'] + .4
        if i + 1 < len(cues): e = min(e, cues[i + 1][0]['s'])
        out.append(f"{i + 1}\n{ts(c[0]['s'])} --> {ts(e)}\n{' '.join(x['w'] for x in c)}\n")
    return '\n'.join(out)

if __name__ == '__main__':
    if sys.argv[1] == '--test':
        t = srt([dict(line=0, w='One', s=0, e=.3), dict(line=0, w='day.', s=.3, e=.6), dict(line=0, w='Then', s=.7, e=1), dict(line=1, w='rain', s=3661.5, e=3662)], 24)
        assert t == '1\n00:00:00,000 --> 00:00:00,700\nOne day.\n\n2\n00:00:00,700 --> 00:00:01,400\nThen\n\n3\n01:01:01,500 --> 01:01:02,400\nrain\n', t
        print('ok')
    else:
        tm = json.load(open(sys.argv[1])); words = sorted(tm['words'] + tm.get('clipwords', []), key=lambda w: w['s']); text = srt(words, int(sys.argv[3]) if len(sys.argv) > 3 else 24)
        open(sys.argv[2], 'w').write(text); print(text.count('-->'), 'cues')
