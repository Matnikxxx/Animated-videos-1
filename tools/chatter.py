"""Narration takes with Chatterbox Turbo (MIT), one wav per line and take. Resumable; run two in parallel.
usage: chatter.py script.json ref.wav outdir <worker> <workers>"""
import sys,json,os,glob,random,time,numpy as np,torch,soundfile as sf
from chatterbox.tts_turbo import ChatterboxTurboTTS
script,ref,out,k,n=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
torch.set_num_threads(2)
m=ChatterboxTurboTTS.from_local(glob.glob('/root/.cache/huggingface/hub/models--ResembleAI--chatterbox-turbo/snapshots/*')[0],'cpu')
_n=m.norm_loudness; m.norm_loudness=lambda *a,**q:_n(*a,**q).astype('float32')  # numpy 2 returns float64
m.prepare_conditionals(ref)
jobs=[(l,t,tag) for t,tag in ((0,'[surprised] '),(1,'')) for l in json.load(open(script))['lines']]
only=set(map(int,os.environ['ONLY'].split(','))) if os.environ.get('ONLY') else None
base=int(os.environ.get('SEED','0'))
for l,t,tag in jobs[k::n]:
    f=f"{out}/{l['id']:03d}_{t+base*2}.wav"
    if os.path.exists(f) or (only and l['id'] not in only): continue
    seed=l['id']*10+t+base*1000; torch.manual_seed(seed); np.random.seed(seed); random.seed(seed); t0=time.time()
    a=m.generate(tag+l.get('say',l['text']),temperature=.8).squeeze().numpy(); sf.write(f+'.tmp',a,m.sr,format='WAV'); os.rename(f+'.tmp',f)
    print(f,round(len(a)/m.sr,1),round(time.time()-t0),flush=True)
