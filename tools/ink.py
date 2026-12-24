"""Photo cut-out -> flat-colour ink drawing (out.webp) plus its lines only (out_l.webp, for sketch-on reveals).
usage: ink.py cut.webp out.webp [kit=barca y0=.22 y1=1] [crop=x0,y0,x1,y1] [k=colours] [m=smoothing] [lh=line height] [h=height]     y0/y1: where the shirt starts and ends
Line model: Informative Drawings (MIT), sk_model.pth and sk_model2.pth from the Hugging Face space carolineec/informativedrawings; folder in the INK_MODELS env. Needs torch, scipy, scikit-image."""
import os,sys,numpy as np,torch,torch.nn as nn
from PIL import Image
from scipy import ndimage as nd
torch.set_num_threads(1)
class R(nn.Module):
    def __init__(s,n): super().__init__(); s.conv_block=nn.Sequential(nn.ReflectionPad2d(1),nn.Conv2d(n,n,3),nn.InstanceNorm2d(n),nn.ReLU(),nn.ReflectionPad2d(1),nn.Conv2d(n,n,3),nn.InstanceNorm2d(n))
    def forward(s,x): return x+s.conv_block(x)
class G(nn.Module):
    def __init__(s,nb=3):
        super().__init__(); s.model0=nn.Sequential(nn.ReflectionPad2d(3),nn.Conv2d(3,64,7),nn.InstanceNorm2d(64),nn.ReLU())
        m=[];f=64
        for _ in range(2): m+=[nn.Conv2d(f,f*2,3,2,1),nn.InstanceNorm2d(f*2),nn.ReLU()];f*=2
        s.model1=nn.Sequential(*m); s.model2=nn.Sequential(*[R(f) for _ in range(nb)]); m=[]
        for _ in range(2): m+=[nn.ConvTranspose2d(f,f//2,3,2,1,1),nn.InstanceNorm2d(f//2),nn.ReLU()];f//=2
        s.model3=nn.Sequential(*m); s.model4=nn.Sequential(nn.ReflectionPad2d(3),nn.Conv2d(64,1,7),nn.Sigmoid())
    def forward(s,x): return s.model4(s.model3(s.model2(s.model1(s.model0(x)))))
def line(im,w='sk_model.pth'):
    n=G(); n.load_state_dict(torch.load(os.path.join(os.environ.get('INK_MODELS','.'),w),map_location='cpu',weights_only=True)); n.eval()
    a=torch.from_numpy(np.asarray(im).astype('f4')/255).permute(2,0,1)[None]
    with torch.no_grad(): return n(a)[0,0].numpy()
from skimage import color as C
def smooth(a,n=2):  # edge-keeping blur (Kuwahara): paint-like flat patches
    r=5
    for _ in range(n):
        g=a.mean(2); best=None
        for dy,dx in ((-1,-1),(-1,1),(1,-1),(1,1)):
            sh=(dy*r//2,dx*r//2); m=np.dstack([nd.uniform_filter(a[...,c],r+1) for c in range(3)]); v=nd.uniform_filter(g*g,r+1)-nd.uniform_filter(g,r+1)**2
            m=np.roll(m,sh,(0,1)); v=np.roll(v,sh,(0,1))
            if best is None: best,bv=m,v
            else: k=v<bv; best=np.where(k[...,None],m,best); bv=np.minimum(v,bv)
        a=best
    return a
def mode(i,k,s): return np.argmax(np.stack([nd.gaussian_filter((i==c).astype('f4'),s) for c in range(k)]),0)
def flat(im,A,k,kit):
    from scipy.cluster.vq import kmeans2,vq
    a=smooth(np.asarray(im).astype('f4'),5); L=C.rgb2lab(a/255); 
    sh=None
    if kit=='barca':  # drawing only: yellow shirt -> plain blue and garnet stripes
        h=np.degrees(np.arctan2(L[...,2],L[...,1]))%360; c=np.hypot(L[...,1],L[...,2]); l=L[...,0]; yy,xx=np.mgrid[0:L.shape[0],0:L.shape[1]]
        q=((h>76)&(h<118)&(c>24)&(l>45))|((l>68)&(c>28)&(h<118))|((h>165)&(h<245)&(c>6)&(l>22)&(l<90)); q&=(A>.5)&(yy>Y0*L.shape[0])&(yy<Y1*L.shape[0])
        q=nd.binary_closing(np.pad(nd.binary_opening(q,iterations=3),30),iterations=14)[30:-30,30:-30]; lab,n=nd.label(q); sz=nd.sum(q,lab,range(1,n+1)); q=np.isin(lab,1+np.where(sz>.08*sz.max())[0]); q=nd.binary_fill_holes(q)
        sh=nd.gaussian_filter(q.astype('f4'),5)>.5; skin=(h>25)&(h<72)&(l<62); sh&=~nd.binary_opening(skin&(A>.5),iterations=4); rest=(h>72)&(h<120)&(c>16)&(l>38)&(yy>Y0*L.shape[0])&(yy<Y1*L.shape[0]); pale=(l>78)&(c<18)&(yy>Y0*L.shape[0])&(yy<Y1*L.shape[0])&nd.binary_dilation(sh,iterations=16)&float(o.get('pale',1)).__bool__(); sh|=nd.binary_opening(rest,iterations=2); sh|=pale&(nd.distance_transform_edt(A>.5)<22); sh&=A>.02; holes=nd.binary_fill_holes(sh)&~sh; lab,n=nd.label(holes); sz=nd.sum(holes,lab,range(1,n+1)) if n else np.array([]); sh|=np.isin(lab,1+np.where(sz<.012*L.shape[0]*L.shape[1])[0]); YL=(h>72)&(h<125)&(c>14)&(l>40)&~sh
        deep=(h>235)&(h<300)&(c>22)&(yy>.4*L.shape[0]); BL=nd.binary_closing(nd.binary_opening(deep,iterations=2),iterations=6)&(A>.02)&~sh
    f=A>.5; P=L[f]; np.random.seed(3); cen,_=kmeans2(P[np.random.choice(len(P),20000)]*[1,1.3,1.3],k,minit='++',seed=3,iter=30); idx,_=vq(L.reshape(-1,3)*[1,1.3,1.3],cen); idx=idx.reshape(L.shape[:2])
    idx=mode(idx,k,float(o.get('m',7))); F=(cen/[1,1.3,1.3])[idx]; F=F*[1,1.14,1.14]+[3,0,0]; out=C.lab2rgb(F)
    if sh is not None:
        out=np.where(BL[...,None],np.array([.08,.16,.42])*np.where(L[...,0]<np.median(L[...,0][BL])-6 if BL.any() else False,.75,1.)[...,None],out)
        head=yy<Y0*L.shape[0]; skin=head&(c>15)&(h>20)&(h<80)&(l>35)&(l<70); out=np.where((nd.binary_dilation(head&(l>68)&(c<26),iterations=7)&head&(l>52))[...,None],np.median(out[skin],0) if skin.any() else out,out)
        out=np.where(YL[...,None],np.array([.66,.08,.24]),out)
        y,x=np.where(sh); x0,x1=x.min(),x.max(); X=np.arange(L.shape[1])[None]; per=(x1-x0)/STR; st=((X-x0-per*.25)//(per/2)).astype(int)%2; base=np.where(st[...,None]==0,np.array([.09,.22,.55]),np.array([.66,.08,.24])); base=np.broadcast_to(base,L.shape)
        l=L[...,0]; md=np.median(l[sh]); sd=np.where(l<md-9,.78,np.where(l>md+7,1.12,1.))[...,None]; out=np.where(sh[...,None],base*sd,out)
    return np.clip(out,0,1),sh
if __name__=='__main__':
    src,out=sys.argv[1:3]; o=dict(q.split('=') for q in sys.argv[3:]); k=int(o.get('k',11)); H=int(o.get('h',1400)); STR=float(o.get('str',4)); Y0=float(o.get('y0',.2)); Y1=float(o.get('y1',1)); wt=float(o.get('w',1.)); 
    im=Image.open(src).convert('RGBA')
    if 'crop' in o: c=[float(v) for v in o['crop'].split(',')]; im=im.crop((int(c[0]*im.width),int(c[1]*im.height),int(c[2]*im.width),int(c[3]*im.height)))
    im=im.resize((int(im.width*H/im.height)//8*8,H//8*8),Image.LANCZOS); A=np.asarray(im)[...,3]/255.
    # drop the white sticker edge of the photo cut-outs
    if src.endswith('webp'): A=np.clip(nd.gaussian_filter(nd.binary_erosion(A>.5,iterations=max(2,round(13*H/1264)),border_value=1).astype('f4'),1.),0,1)
    bg=Image.new('RGBA',im.size,(255,255,255,255)); fg=im.copy(); fg.putalpha(Image.fromarray((A*255).astype('u1'))); bg.alpha_composite(fg); im=bg.convert('RGB'); n=0 
    lh=int(o.get('lh',900)); sm=im.resize((int(im.width*lh/im.height)//8*8,lh//8*8),Image.LANCZOS); up=lambda q:np.asarray(Image.fromarray((q*255).astype('u1')).resize(im.size,Image.BICUBIC)).astype('f4')/255
    l0=up(line(sm)); l1=up(line(sm,'sk_model2.pth')); ln=np.maximum((1-l0)*float(o.get('a',1.25)),(1-l1)*float(o.get('b',.5))); ln=nd.gaussian_filter(ln,1.1); ln=np.clip((ln-float(o.get('t',.3)))*3.4,0,1)
    lab,n=nd.label(ln>.3,np.ones((3,3))); sz=nd.sum(ln>.3,lab,range(1,n+1)); keep=np.isin(lab,1+np.where(sz>float(o.get('sp',160)))[0]); ln*=nd.binary_dilation(keep,iterations=2)
    col,sh=flat(im,A,k,o.get('kit'))
    if sh is not None:  # strong shirt lines only at the edges, faint folds inside, no badges
        ins=nd.binary_erosion(sh,iterations=9); ln=np.where(ins,ln*(nd.gaussian_filter(1-l0,16)<.11),ln)
    D=nd.distance_transform_edt(A<.5); W=5*wt; edge=np.clip(W-np.minimum(D,99),0,1)*(A<.5); full=np.maximum(A,np.clip(W-D+1,0,1)); ink=np.maximum(ln,(1-A)*full)[...,None]; dark=np.array([.07,.06,.1])
    rgb=col*(1-ink)+dark*ink; arr=np.dstack([rgb,full]); arr=(arr.clip(0,1)*255).astype('u1'); Image.fromarray(arr,'RGBA').save(out,quality=93)
    Image.fromarray(np.dstack([np.zeros_like(rgb)+dark,np.maximum(ln*A,(1-A)*full)]).clip(0,1).__mul__(255).astype('u1'),'RGBA').save(out.replace('.webp','_l.webp'),quality=90)
