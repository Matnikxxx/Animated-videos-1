import sys; sys.argv=['x','none']; sys.path.insert(0,'/home/user/Animated-videos-1/videos/_shared')
from doc import *; import doc
S='/tmp/claude-0/s/184413811886/scratchpad/gf/'; init(S+'ph',S+'st',S+'f','/home/user/Animated-videos-1/videos/gabriel-madrid/timing.json','#e8402a')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.random.default_rng(5)
def noise(s): return cv2.resize(r.random((max(2,H//s),max(2,W//s))).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
def fbm(): return sum(noise(s)*w for s,w in ((400,.5),(180,.27),(80,.14),(36,.09)))
def grade(im,c=1.15,t=(1,1,1)): f=im.astype(np.float32)/255; f=np.clip((f-.5)*c+.5,0,1)*np.array(t,np.float32); return (np.clip(f,0,1)*255).astype(np.uint8)
def rim(a,col,side): # coloured edge light on a cut-out
    m=a[...,3].astype(np.float32)/255; g=np.clip(m-np.roll(cv2.GaussianBlur(m,(0,0),14),side*16,1),0,1); a=a.copy(); a[...,:3]=np.clip(a[...,:3]+g[...,None]*np.array(col)*1.5,0,255); return a
def glowtext(im,s,x,y,p,col,an='l',ol=18):
    l=np.zeros_like(im); text(l,s,x,y,p,'head','#ffffff',1,an); m=l[...,0].astype(np.float32)/255; k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ol*2+1,)*2); o=cv2.GaussianBlur(cv2.dilate(m,k),(0,0),1.5); sh=cv2.GaussianBlur(np.roll(o,14,0),(0,0),16)*.7
    for q,c in ((sh,(0,0,0)),(o,(0,0,0)),(m,bgr(col))): im[:]=(im*(1-q[...,None])+np.array(c,np.float32)*q[...,None]).astype(np.uint8)
# A: a giant manager over a dark stadium, one small boy in the light
im=np.zeros((H,W,3),np.uint8); st=clip('43619' if 0 else '30312',1.,'dark'); im[:]=grade(st,1.2,(1.0,.75,.7)); im[:]=(im*(.35+.5*np.clip((yy-500)/500,0,1))[...,None]).astype(np.uint8)
n=fbm(); sm=np.clip((n-.42)*3,0,1)*np.clip(1-yy/900,0,1); im[:]=np.clip(im+sm[...,None]*np.array([40,22,120],np.float32),0,255).astype(np.uint8)
m=rim(cutout('mou',1080,'film'),(40,50,255),-1); m=rim(m,(255,140,40),1); q=m[...,:3].astype(np.float32)/255; m[...,:3]=np.clip((q*1.12)**1.0*255,0,255); fade=np.clip((1000-np.arange(m.shape[0]))/260,0,1); m[...,3]=(m[...,3]*fade[:,None]).astype(np.uint8); over(im,m,W*.69-m.shape[1]/2,10)
cone=np.clip(1-np.abs(xx-470)/(40+yy*.24),0,1)**1.4*(.15+.5*yy/H); im[:]=np.clip(im+cone[...,None]*np.array([190,225,255],np.float32)*.5,0,255).astype(np.uint8)
e=np.exp(-(((xx-470)/270)**2+((yy-985)/46)**2)); im[:]=np.clip(im+e[...,None]*120,0,255).astype(np.uint8)
b=cv2.imread(S+'ph/ode_nor9.cut.png',-1); h=330; b=cv2.resize(b,(int(b.shape[1]*h/b.shape[0]),h),interpolation=cv2.INTER_AREA); b[...,:3]=(b[...,:3]*.0+8).astype(np.uint8); b=np.pad(b,((8,8),(8,8),(0,0))); e_=cv2.dilate(b[...,3],np.ones((7,7))); hb=np.dstack([np.full(b.shape[:2]+(3,),235,np.uint8),cv2.GaussianBlur(e_,(0,0),2.5)]); over(im,hb,470-b.shape[1]/2,642); over(im,b,470-b.shape[1]/2,650)
glowtext(im,"HE'S 16.",70,70,300,'#ffe03a'); cv2.imwrite(S+'tA.jpg',cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA),[1,95])
# B: the last boy, the ground cracking open under him
im=grade(photo('be_air',W,g='film')[:H*9//9],1.25,(.95,.62,.75)).copy(); bg=np.zeros((H,W,3),np.uint8); put(bg,im,0,0,W,H,1.25,.4,.4); im=(bg*.8).astype(np.uint8)
def bolt(x,y,d,w,a=0):
    while y<H*.62 and w>1: nx,ny=x+r.normal(a,26),y+r.uniform(14,34); cv2.line(L_,(int(x),int(y)),(int(nx),int(ny)),1.,max(1,int(w)),cv2.LINE_AA); (r.random()<.14 and w>3) and bolt(nx,ny,d,w*.5,r.choice([-16,16])); x,y=nx,ny; w*=.985
L_=np.zeros((H,W),np.float32); bolt(620,0,0,9); bolt(180,0,0,6); G=cv2.GaussianBlur(L_,(0,0),28)*3+cv2.GaussianBlur(L_,(0,0),7)*1.2+L_; im=np.clip(im+G[...,None]*np.array([255,190,170],np.float32),0,255).astype(np.uint8)
g=np.clip((yy-800)/280,0,1); n=fbm(); fire=np.clip((n-.38)*3.4,0,1)*g; im=np.clip(im*(1-g[...,None]*.55)+fire[...,None]*np.array([20,90,255],np.float32),0,255).astype(np.uint8)
a=cv2.imread(S+'ph/ode_cas.cut.png',-1); a=a[:int(a.shape[0]*.74)]; s=1120/a.shape[0]; print('scale',s); a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4); a[...,:3]=grade(a[...,:3],1.15,(.95,.95,1)); a=rim(a,(30,90,255),-1); a=rim(a,(255,170,90),1); over(im,a,W*.79-a.shape[1]/2,0)
glowtext(im,'THEY SAID',60,230,190,'#ffffff'); glowtext(im,'THIS BEFORE',60,430,190,'#ffe03a'); cv2.imwrite(S+'tB.jpg',cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA),[1,95])
# C: Gabriel himself (a frame of his own farewell video, supplied by the user) and red glass smashing open onto white and gold light. Sparks are real footage from Mixkit
r=np.random.default_rng(11); k=1.17; OX,OY=-235,0; P=cv2.imread(S+'ph/jj.jpg'); M=np.float32([[k,0,OX],[0,k,OY]]); him=cv2.warpAffine(P,M,(W,H),flags=cv2.INTER_LANCZOS4)
cut=cv2.imread(S+'ph/jj.cut.png',-1); q=cv2.matchTemplate(P,cut[200:400,300:600,:3],cv2.TM_CCOEFF_NORMED); _,_,_,(px,py)=cv2.minMaxLoc(q); px-=300; py-=200; full=np.zeros(P.shape[:2],np.uint8); full[py:py+cut.shape[0],px:px+cut.shape[1]]=cut[...,3]; face=cv2.warpAffine(full,M,(W,H)).astype(np.float32)/255
pt=lambda L:np.array([(x*1.35*k+OX,y*1.35*k+OY) for x,y in L],np.int32); B=np.zeros((H,W),np.float32); cv2.fillPoly(B,[pt(((560,-20),(560,330),(385,500),(470,478),(560,500),(620,478),(700,470),(770,500),(812,575),(830,612),(905,640),(960,820),(1700,820),(1700,-20)))],1.); B=cv2.GaussianBlur(B,(0,0),9)*(1-face)
def fx(f,w,x,y,flip=0,g=1.): a=cv2.imread(S+'../jj/'+f); a=a[:,::-1] if flip else a; h=int(a.shape[0]*w/a.shape[1]); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32)*g; u,v=np.arange(w),np.arange(h); a*=(np.clip(np.minimum(u,w-1-u)/(w*.16),0,1)[None,:]*np.clip(np.minimum(v,h-1-v)/(h*.10),0,1)[:,None])[...,None]; return cv2.warpAffine(a,np.float32([[1,0,x],[0,1,y]]),(W,H))
scr=lambda a,b:255-(255-a)*(255-np.clip(b,0,255))/255
# red glass smashing open, white and gold light behind it
CX,CY=1400,330; dx,dy=xx-CX,yy-CY; rad=np.hypot(dx,dy); ang=np.arctan2(dy,dx); n1=fbm(); n2=fbm()
ray=sum(a*np.cos(ang*f+p_) for f,a,p_ in ((9,.5,1.),(23,.35,2.),(41,.25,.3),(67,.2,4.)))*.5+.5; core=np.exp(-rad/210); halo=np.exp(-rad/620); L_=np.clip(core*1.5+halo*(.45+.85*ray)*(.75+.5*n1),0,2)
bg=np.stack([255*np.clip(L_*1.0-.28,0,1),255*np.clip(L_*1.12-.10,0,1),255*np.clip(L_*1.35+.05,0,1)],-1).astype(np.float32)
spokes=np.sort(np.linspace(0,2*np.pi,27,endpoint=False)+r.uniform(-.09,.09,27)); rings=[150,250,390,590,880,1350]; P2=lambda a,q:np.array([CX+math.cos(a)*q,CY+math.sin(a)*q])
jit={(i_,k_):(spokes[i_]+r.uniform(-.05,.05),q*r.uniform(.84,1.16)) for i_ in range(27) for k_,q in enumerate(rings)}
def shard(im,pts,shade,th,dark):
    m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[(pts*16).astype(np.int32)],1.,cv2.LINE_AA,4); c_=pts.mean(0); v=(np.array([CX,CY])-c_); v=v/(np.linalg.norm(v)+1e-6)
    sh=np.zeros((H,W),np.float32); cv2.fillPoly(sh,[((pts-v*th*1.2+np.array([6,16]))*16).astype(np.int32)],1.,cv2.LINE_AA,4); im*=(1-.55*cv2.GaussianBlur(sh,(0,0),9)*(1-m))[...,None]
    side=np.zeros((H,W),np.float32); cv2.fillPoly(side,[((pts+v*th)*16).astype(np.int32)],1.,cv2.LINE_AA,4); cv2.fillConvexPoly(side,cv2.convexHull((np.vstack([pts,pts+v*th])*16).astype(np.int32)),1.,cv2.LINE_AA,4); side*=1-m; im[:]=im*(1-side[...,None])+side[...,None]*np.array([120,205,255],np.float32)*(.72+.28*n2[...,None])
    a_=r.uniform(0,6.28); g=((xx-c_[0])*math.cos(a_)+(yy-c_[1])*math.sin(a_))/(np.ptp(pts,0).max()+1); streak=np.exp(-((g-r.uniform(-.25,.25))/.07)**2)*.5+np.exp(-((g-r.uniform(-.3,.3))/.02)**2)*.35; lum_=shade*(1+.55*g)*(1+.25*(n1-.5)); col=np.stack([30*lum_,16*lum_,222*lum_],-1)+streak[...,None]*np.array([120,110,235],np.float32)*shade; near=np.exp(-rad/300)[...,None]; col=np.clip(col*(1-.35*near)+near*np.array([60,120,255],np.float32)*.8,0,255); al=m*(.93-.10*near[...,0]); im[:]=im*(1-al[...,None])+np.clip(col,0,255)*al[...,None]
    e=np.zeros((H,W),np.float32); cv2.polylines(e,[(pts*16).astype(np.int32)],True,1.,3,cv2.LINE_AA,4); im[:]=255-(255-im)*(1-np.clip(e*.9*np.exp(-rad/900),0,1)[...,None]*np.array([.62,.85,1.],np.float32))
for k_ in range(4,-1,-1):
    for i_ in range(27):
        i2=(i_+1)%27; q=[jit[i_,k_],jit[i2,k_],jit[i2,k_+1],jit[i_,k_+1]]; pts=np.array([P2(a,b) for a,b in q]); c_=pts.mean(0); d_=c_-np.array([CX,CY]); u_=d_/np.linalg.norm(d_); push=(95,62,34,16,7)[k_]*r.uniform(.5,1.5); f=(.72,.80,.90,.95,.975)[k_]; t_=r.normal(0,(.30,.16,.06,.02,.008)[k_]); rt=np.array([[math.cos(t_),math.sin(t_)],[-math.sin(t_),math.cos(t_)]]); pts=(pts-c_)@rt*f+c_+u_*push
        if c_[0]<380 or c_[1]>1500: continue
        shard(bg,pts.astype(np.float32),r.uniform(.55,1.08),(15,13,11,9,7)[k_],0)
for _ in range(34): # loose splinters flying at the viewer
    a=r.uniform(0,6.28); q=r.uniform(120,760); c_=P2(a,q); z=r.uniform(9,34)*(1+q/900); b=np.sort(r.uniform(0,6.28,3)); shard(bg,np.stack([c_[0]+np.cos(b)*z*1.5,c_[1]+np.sin(b)*z],-1).astype(np.float32),r.uniform(.7,1.2),5,0)
bg=scr(bg,np.stack([255*np.exp(-rad/95)*.9,255*np.exp(-rad/120),255*np.exp(-rad/150)],-1)); bg=scr(bg,(halo*np.clip(ray-.35,0,1)*.55)[...,None]*np.array([120,205,255],np.float32)); bg=255*np.clip(bg/255,0,1)**np.array([1.75,1.75,1.3],np.float32)*(1-.35*np.clip(rad/1300,0,1))[...,None]; bg=scr(bg,np.clip(fx('48299_193.png',2500,200,-60)-110,0,255)*1.3)
base=him.astype(np.float32)/255; lum=base.mean(2,keepdims=True); lit=255*base**.78*1.14; lit=lit+(lit-cv2.GaussianBlur(lit,(0,0),2.2))*.55+(lit-cv2.GaussianBlur(lit,(0,0),40))*.16; lit=np.clip(lit,0,255) # exposure, contrast and sharpness only: his face is not changed
rl=np.clip(face-np.roll(cv2.GaussianBlur(face,(0,0),18),-22,1),0,1)[...,None]; lit=scr(lit,rl*np.array([90,175,255],np.float32)*1.0)
im=lit*(1-B[...,None])+bg*B[...,None]; im=scr(im,cv2.GaussianBlur(bg*B[...,None],(0,0),45)*.16); im=np.clip(im,0,255).astype(np.uint8)
sp=fx('3463_154.png',620,700,-10)*1.3*np.clip((xx-900)/150,0,1)[...,None]; im=scr(im.astype(np.float32),sp).astype(np.uint8)
glowtext(im,'WHY',1880,555,265,'#ffffff','r',24); glowtext(im,'MADRID?!',1880,775,265,'#ffe21f','r',24)
cv2.imwrite(S+'tC.png',im); cv2.imwrite(S+'tC.jpg',im,[1,95])
