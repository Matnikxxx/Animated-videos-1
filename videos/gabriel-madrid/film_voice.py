"""voice -> film timeline: quiet the noise between words, cut the 3 s hole, leave room for the clips, write voice.wav + clips track + timing"""
import json,numpy as np,subprocess
S='/tmp/claude-0/s/184413811886/scratchpad/ga/'; SR=48000; y=np.load(S+'y3.npy').astype(np.float64); W=json.load(open(S+'v3.json')); L=json.load(open(S+'lines.json'))
n=len(y); e=np.sqrt(np.convolve(y**2,np.ones(960)/960,'same'))
for a,b in zip(W,W[1:]):  # between words more than .55 s apart: fade the noise down
    i,j=a[2]+.18,b[1]-.12
    if j-i<.2: continue
    i,j=int(i*SR),int(j*SR); g=np.full(j-i,.12); r=np.linspace(1,.12,int(.05*SR)); k=min(len(r),(j-i)//2); g[:k]=r[:k]; g[-k:]=np.minimum(g[-k:],r[::-1][-k:]); y[i:j]*=g
at=lambda i: L[i]['w'][0][1]; en=lambda i: L[i]['w'][-1][2]
def quiet(a,b): # quietest point between a and b
    a,b=int(a*SR),int(b*SR); return a+int(np.argmin(e[a:b]))
# (cut from, cut to, seconds inserted, clip id): clip lengths in film time
CL={1:9.0,2:5.2,3:4.15,4:9.0,5:6.9}; ops=[(327.25,330.42,.75,None),(48.95,49.98,.35,None)]
for i,l in enumerate(L):
    if 'clip' in l: a,b=en(i-1),at(i+1); q=quiet(a-.02,max(b,a+.05)+.02)/SR; ops.append((q,q,CL[l['clip']]+.55,l['clip']))
ops.sort(); out=[];M=[];T=0;p=0;C={}
for a,b,g,c in ops:
    s=y[int(p*SR):int(a*SR)].copy(); k=int(.02*SR)
    if len(out): s[:k]*=np.linspace(0,1,k)
    s[-k:]*=np.linspace(1,0,k); out.append(s); M.append((p,a,T-p)); T+=len(s)/SR
    if c: C[c]=round(T+.25,3)
    out.append(np.zeros(int(g*SR))); T+=int(g*SR)/SR; p=b
s=y[int(p*SR):].copy(); out.append(s); M.append((p,1e9,T-p)); T+=len(s)/SR; v=np.concatenate(out)
def mp(t):
    for a,b,d in M:
        if t<=b+.001: return round(max(t,a)+d,2)
words=[];lines=[]
k=-1
for l in L:
    if 'clip' in l: continue
    k+=1
    for w in l['w']: words.append(dict(line=k,w=w[0],s=mp(w[1]),e=round(min(mp(w[2]),mp(w[1])+w[2]-w[1]+.02),2)))
    lines.append(dict(s=mp(l['w'][0][1]),e=words[-1]['e'],text=l['text']))
json.dump(dict(duration=round(T,2),lines=lines,words=words,clips={str(a):[b,CL[a]] for a,b in C.items()}),open('/home/user/Animated-videos-1/videos/gabriel-madrid/timing.json','w'),ensure_ascii=False,indent=0)
v=(v/np.abs(v).max()*.8).astype(np.float32); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',S+'voice.wav'],input=v.tobytes(),check=True); print(T,C)
# clip sound track + clip captions
C2={1:[('k5',17.30,22.25),('k5',25.25,29.30)],3:[('k3',7.45,11.60)],4:[('k1',50.0,59.0)],5:[('k2',5.5,12.4)]}
tr=np.zeros(int((T+2)*SR))
for c,P in C2.items():
    t=C[c]
    for f,a,b in P:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f'{S}cl/{f}.mp4','-vn','-af','highpass=f=70','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
        q=x[:len(x)//4800*4800].reshape(-1,4800); r=np.sqrt((q**2).mean(1)); x=x*(.085/np.sqrt((r[r>r.max()*.25]**2).mean())); x=np.clip(x,-.6,.6); k=int(.03*SR); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k)
        i=int(t*SR); tr[i:i+len(x)]+=x; t+=b-a
r=np.sqrt(np.mean(v[np.abs(v)>.02]**2)); print('voice level',r); subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-',S+'clips.wav'],input=tr.astype(np.float32).tobytes(),check=True)
Q={1:[(.1,2.0,'“I have a feeling with my players,'),(2.0,4.9,'the ones I work with every day.'),(5.05,6.9,'I have no feelings for players'),(6.9,8.9,'who do not work with me.”')],
3:[(.1,1.6,"“I think we've got to be really careful"),(1.6,2.8,'of the whole situation.'),(2.8,4.1,"He's a young boy. He's 15.”")],
4:[(.1,2.2,'“From a point of view of duty of care'),(2.2,3.6,'for a 15-year-old…'),(3.6,7.2,'the back page of every newspaper in the country.'),(7.3,8.9,'How are you looking after that kid?”')],
5:[(.2,1.6,'“Dear Manchester United,'),(3.1,4.9,'I arrived in 2020 as a'),(4.9,6.8,'10-year-old boy with big dreams.”')]}
p='/home/user/Animated-videos-1/videos/gabriel-madrid/timing.json'; J=json.load(open(p)); J['clipwords']=[dict(line=1000+c*10+i,w=s,s=round(C[c]+a,2),e=round(C[c]+b-.35,2)) for c,L_ in Q.items() for i,(a,b,s) in enumerate(L_)]; J['clips']={str(a):[b,CL[a]] for a,b in C.items()}; json.dump(J,open(p,'w'),ensure_ascii=False,indent=0)
