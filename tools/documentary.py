"""Turns speak.py recordings into the channel 4 documentary voice (VCTK p232) with Chatterbox voice conversion. The words and names keep their exact sounds; only the voice changes.
usage: documentary.py <dir with NNN_0.wav> ref.wav <out dir> <worker> <workers>     Resumable; run two in parallel."""
import sys, os, glob, torch, soundfile as sf
from pathlib import Path
from safetensors.torch import load_file
from chatterbox.vc import ChatterboxVC
from chatterbox.models.s3gen import S3Gen
src, ref, out, k, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); os.makedirs(out, exist_ok=True); torch.set_num_threads(2)
g = S3Gen(); g.load_state_dict(load_file(Path(glob.glob('/root/.cache/huggingface/hub/models--ResembleAI--chatterbox-turbo/snapshots/*')[0]) / 's3gen.safetensors'), strict=False); g.eval()
vc = ChatterboxVC(g, 'cpu'); vc.set_target_voice(ref)
for f in sorted(glob.glob(src + '/*.wav'))[k::n]:
    o = f'{out}/{os.path.basename(f)}'
    if not os.path.exists(o): torch.manual_seed(7); sf.write(o + '.tmp', vc.generate(f).squeeze().numpy(), vc.sr, format='WAV'); os.rename(o + '.tmp', o); print(o, flush=True)
