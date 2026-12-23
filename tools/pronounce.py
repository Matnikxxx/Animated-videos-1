"""Test how the Chatterbox voice says hard names. Speaks each spelling in a carrier sentence, writes down the sounds a phoneme recogniser hears, and ranks them.
usage: pronounce.py words.json ref.wav outdir <worker> <workers>     words.json = {"Mbappé": ["embapeɪ", "Em-bappay", "Em-bah-pay"]}  (target sounds, then spellings to try)
       pronounce.py words.json ref.wav outdir report                 prints the ranking; copy the best spelling into the script's `say` text"""
import sys, json, os, glob, random, difflib, re, numpy as np
words, ref, out, mode = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3], sys.argv[4]; os.makedirs(out, exist_ok=True)
jobs = [(w, s, f"{out}/{re.sub(r'[^A-Za-z]', '_', w)}__{re.sub(r'[^A-Za-z]', '_', s)}.wav") for w, v in words.items() for s in v[1:]]
if mode != 'report':
    import torch, soundfile as sf
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    torch.set_num_threads(2); m = ChatterboxTurboTTS.from_local(glob.glob('/root/.cache/huggingface/hub/models--ResembleAI--chatterbox-turbo/snapshots/*')[0], 'cpu')
    n = m.norm_loudness; m.norm_loudness = lambda *a, **q: n(*a, **q).astype('float32'); m.prepare_conditionals(ref)
    for w, s, f in jobs[int(mode)::int(sys.argv[5])]:
        if os.path.exists(f): continue
        torch.manual_seed(7); np.random.seed(7); random.seed(7); sf.write(f, m.generate(f"People talk about {s} every week.", temperature=.7).squeeze().numpy(), m.sr); print(s, flush=True)
    sys.exit()
import torch, librosa, phones
for w in words:
    r = []
    for w2, s, f in jobs:
        if w2 != w or not os.path.exists(f): continue
        h = phones.hear(librosa.load(f, sr=16000)[0]); r.append((phones.score(words[w][0], h), s, h))
    print(f"\n{w}  target {words[w][0]}"); [print(f"  {a:.2f}  {s:28} {h}") for a, s, h in sorted(r, reverse=True)]
