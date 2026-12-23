"""Does every take say every name properly? Scores each name in names.json against the sounds heard in the recorded takes. Resumable.
usage: check_names.py <video dir with script.json> <work dir holding v/*.wav>   writes name_scores.json, which align_takes.py uses to choose takes. Re-record lines where even the best take is under 0.75, and read the heard sounds of every other name under 1: one wrong vowel in a long name ("Celta Vay-go") still scores 0.95"""
import json, sys, os, re, glob, librosa, phones
HERE = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(sys.argv[1] + '/script.json'))['lines']; NM = json.load(open(HERE + '/names.json')); os.chdir(sys.argv[2])
C = json.load(open('name_scores.json')) if os.path.exists('name_scores.json') else {}
for l in J:
    t, have = l['text'], []
    for n in sorted(NM, key=len, reverse=True):
        if re.search(rf"(?<!\w){re.escape(n)}(?!\w)", t): have.append(n); t = t.replace(n, ' ')
    if not have: continue
    for f in sorted(glob.glob(f"v/{l['id']:03d}_*.wav")):
        if C.get(f, {}).get('mt') == os.path.getmtime(f): continue
        h = phones.hear(librosa.load(f, sr=16000)[0]); C[f] = dict(mt=os.path.getmtime(f), heard=h, n={n: round(phones.score(NM[n][1], h), 2) for n in have}); json.dump(C, open('name_scores.json', 'w'), ensure_ascii=False)
    b = max((min(C[f]['n'].values()), f) for f in C if f.startswith(f"v/{l['id']:03d}_")); print('LOW ' if b[0] < .75 else 'ok  ', l['id'], b[1], C[b[1]]['n'], C[b[1]]['heard'] if b[0] < 1 else '')
