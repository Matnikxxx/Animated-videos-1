"""Narration with Kokoro, where every name is given as exact sounds (third entry in names.json), so it is said the same way every time.
Writes one wav per line into <work dir>/v for check_names.py and align_takes.py. Voice am_puck, or set kokoro_voice and kokoro_lang in script.json.
usage: speak.py script.json <work dir> [worker workers]"""
import sys, os, re, json, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from narrate import Kokoro, MODELS, TOK
NM = {k: v[2] for k, v in json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/names.json')).items() if len(v) > 2}
PAT = re.compile(r"(?<!\w)(" + '|'.join(map(re.escape, sorted(NM, key=len, reverse=True))) + r")(?!\w)")
def sounds(text, lang='en-us'):
    out, name = [], False
    for p in map(str.strip, PAT.split(text)):
        if name and p.startswith("'s"): out[-1] += 'z' if out[-1][-1] not in 'ksptf' else 's'; p = p[2:].strip()  # "Raphinha's": the s belongs to the name
        name = p in NM
        if p: out.append(NM.get(p) or TOK.phonemize(p, lang))
    return re.sub(r'\s+([,.?!])', r'\1', ' '.join(out))
assert sounds("Raphinha's season, Raphinha.").startswith(NM['Raphinha'] + 'z ')
if __name__ == '__main__':
    J = json.load(open(sys.argv[1])); k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin"); os.makedirs(sys.argv[2] + '/v', exist_ok=True)
    n, m = (int(x) for x in (sys.argv[3:5] or (0, 1)))
    for l in J['lines'][n::m]:
        f = f"{sys.argv[2]}/v/{l['id']:03d}_0.wav"
        if os.path.exists(f): continue
        ph = sounds(l['text'], J.get('kokoro_lang', 'en-us')); a, sr = k.create(ph, voice=J.get('kokoro_voice', 'am_puck'), speed=J.get('kokoro_speed', 1.0), is_phonemes=True); sf.write(f, a, sr); print(l['id'], round(len(a) / sr, 1), ph, flush=True)
