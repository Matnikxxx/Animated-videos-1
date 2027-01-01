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
