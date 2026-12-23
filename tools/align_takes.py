"""Pick the best chatter.py take per line (right words, steady tone) -> voice.wav + timing.json with word times.
usage: align_takes.py <video dir with script.json> <work dir holding v/*.wav> [--asr]   (--asr only transcribes; resumable)"""
import json,sys,re,glob,os,difflib,numpy as np,soundfile as sf,librosa,torch
from transformers import pipeline
R=os.path.abspath(sys.argv[1])+'/'; os.chdir(sys.argv[2]); J=json.load(open(R+'script.json'))['lines']
torch.set_num_threads(int(os.environ.get('TH','2')))
cache=json.load(open('asr.json')) if os.path.exists('asr.json') else {}
NS=json.load(open('name_scores.json')) if os.path.exists('name_scores.json') else {}  # from check_names.py
p=None; norm=lambda s: re.sub(r'[^a-z0-9]','',s.lower())
NUM={'16':'sixteen','2':'two','9':'nine','11':'eleven','4':'four','5':'five','1':'one','3':'three','10':'ten','25':'twentyfive','19':'nineteen','22':'twentytwo','29':'twentynine','24':'twentyfour','17':'seventeen','117':'117','8':'eighth'}
todo=[f for f in sorted(glob.glob('v/*.wav')) if f not in cache]
for f in todo:
    if p is None: p=pipeline('automatic-speech-recognition','openai/whisper-base.en',device='cpu')
    a,_=librosa.load(f,sr=16000); r=p({'raw':a,'sampling_rate':16000},return_timestamps='word',chunk_length_s=30)
    f0,_,_=librosa.pyin(a[:16000*14],fmin=75,fmax=400,sr=16000); q=np.nanpercentile(f0,[10,50,90])
    cache[f]=dict(w=[[c['text'].strip(),c['timestamp'][0],c['timestamp'][1]] for c in r['chunks']],rng=float(12*np.log2(q[2]/q[0])),med=float(q[1]),dur=len(a)/16000); json.dump(cache,open('asr.json','w'))
if '--asr' in sys.argv: sys.exit()
MED,RNG=(float(np.median([c[k] for c in cache.values()])) for k in ('med','rng'))  # the speaker's normal tone; takes far from it sound excited or flat
wav=[];t=.35;lines=[];words=[];sr=24000;wav.append(np.zeros(int(.35*sr))); report=[]
for l in J:
    say=[norm(x) for x in l.get('say',l['text']).replace('-',' ').split()]; best=None
    for f in sorted(x for x in cache if x.startswith(f"v/{l['id']:03d}_")):  # only takes already transcribed
        c=cache[f]; h=[NUM.get(norm(x[0]),norm(x[0])) for x in c['w'] for x in [x]]; sim=difflib.SequenceMatcher(None,' '.join(say),' '.join(h)).ratio()
        wps=len(say)/c['dur']; sc=sim*30-abs(c['rng']-RNG)*.4-abs(c['med']-MED)*.08-(4 if wps<1.7 or wps>4.2 else 0)+12*min(NS.get(f,{}).get('n',{'':1}).values())
        if best is None or sc>best[0]: best=(sc,f,sim,c,h,wps)
    sc,f,sim,c,h,wps=best; a,_=sf.read(f); i=np.where(np.abs(a)>.008)[0]; o=max(0,i[0]-int(.04*sr)); a=a[o:i[-1]+int(.12*sr)]; o/=sr
    act=a[np.abs(a)>.01]; a=a*(.085/np.sqrt((act**2).mean())); n=int(.012*sr); a[:n]*=np.linspace(0,1,n); a[-n*4:]*=np.linspace(1,0,n*4)
    disp=l['text'].split(); T=len(a)/sr
    # anchor script words that whisper heard, interpolate the rest by letter count
    d=[norm(x) for x in disp]; anc={}
    for m in difflib.SequenceMatcher(None,d,h,autojunk=False).get_matching_blocks():
        for k in range(m.size): anc[m.a+k]=c['w'][m.b+k]
    st=[None]*len(d)
    for k,v in anc.items(): st[k]=max(0,v[1]-o)
    ks=[-1]+sorted(anc)+[len(d)]; tv=lambda k: 0 if k<0 else T if k>=len(d) else st[k]
    for x,y in zip(ks,ks[1:]):
        s0,s1=tv(x),tv(y); L=[max(1,len(d[k])) for k in range(max(x,0),y)] or [1]; cum=0
        for j,k in enumerate(range(max(x,0),y)):
            if st[k] is None: st[k]=s0+(s1-s0)*cum/sum(L)
            cum+=L[j]
    for k in range(1,len(d)): st[k]=max(st[k],st[k-1]+.04)
    for k,x in enumerate(disp): words.append(dict(line=l['id'],w=x,s=round(t+st[k],3),e=round(t+(st[k+1]-.02 if k+1<len(d) else T),3)))
    lines.append(dict(id=l['id'],s=round(t,3),e=round(t+T,3))); report.append((round(sim,2),l['id'],f,round(wps,2),round(c['rng'],1),round(c['med']),' '.join(x[0] for x in c['w'])))
    g=l['gap']+.12; wav+=[a,np.zeros(int(g*sr))]; t+=len(a)/sr+int(g*sr)/sr
v=np.concatenate(wav); sf.write('voice.wav',v,sr); json.dump(dict(duration=round(len(v)/sr,3),lines=lines,words=words),open(R+'timing.json','w'),ensure_ascii=False)
print('duration',len(v)/sr); [print(*r) for r in sorted(report)[:int(os.environ.get('N','16'))]]
