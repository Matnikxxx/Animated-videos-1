"""Phoneme recogniser shared by pronounce.py and check_names.py: what sounds are really in the recording?"""
import json, glob, difflib, torch
from transformers import AutoFeatureExtractor, Wav2Vec2ForCTC
N = 'facebook/wav2vec2-lv-60-espeak-cv-ft'; torch.set_num_threads(2)
fe = AutoFeatureExtractor.from_pretrained(N); net = Wav2Vec2ForCTC.from_pretrained(N).eval()
V = {i: t for t, i in json.load(open(glob.glob('/root/.cache/huggingface/hub/models--facebook--wav2vec2-lv-60-espeak-cv-ft/snapshots/*/vocab.json')[0])).items()}
def hear(a):
    with torch.no_grad(): p = net(**fe(a, sampling_rate=16000, return_tensors='pt')).logits[0].argmax(-1).tolist()
    return ''.join(V[x] for i, x in enumerate(p) if x != p[i - 1] or i == 0 if V[x][0] not in '<|')
SAME = str.maketrans({'ɾ': 'r', 'ɹ': 'r', 'ʁ': 'r', 'ɚ': 'r', 'ɐ': 'a', 'ɑ': 'a', 'æ': 'a', 'ʌ': 'a', 'ə': 'a', 'ɒ': 'ɔ', 'ɪ': 'i', 'ʊ': 'u', 'ɛ': 'e', 'ᵻ': 'i', 'ː': None, 'ɡ': 'g'})
def score(target, heard):  # best matching stretch of the recording, 0..1
    t, h = target.translate(SAME), heard.translate(SAME)
    return max(difflib.SequenceMatcher(None, t, h[i:i + len(t) + d]).ratio() for i in range(max(1, len(h) - len(t) + 1)) for d in (-1, 0, 1))
