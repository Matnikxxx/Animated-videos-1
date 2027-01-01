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
# C: Gabriel himself (a frame of his own farewell video, supplied by the user) and an empty red No. 10 shirt on fire. Fire is real footage from Mixkit
r=np.random.default_rng(11); k=1.17; OX,OY=-235,0; P=cv2.imread(S+'ph/jj.jpg'); M=np.float32([[k,0,OX],[0,k,OY]]); him=cv2.warpAffine(P,M,(W,H),flags=cv2.INTER_LANCZOS4)
cut=cv2.imread(S+'ph/jj.cut.png',-1); q=cv2.matchTemplate(P,cut[200:400,300:600,:3],cv2.TM_CCOEFF_NORMED); _,_,_,(px,py)=cv2.minMaxLoc(q); px-=300; py-=200; full=np.zeros(P.shape[:2],np.uint8); full[py:py+cut.shape[0],px:px+cut.shape[1]]=cut[...,3]; face=cv2.warpAffine(full,M,(W,H)).astype(np.float32)/255
pt=lambda L:np.array([(x*1.35*k+OX,y*1.35*k+OY) for x,y in L],np.int32); B=np.zeros((H,W),np.float32); cv2.fillPoly(B,[pt(((560,-20),(560,330),(385,500),(470,478),(560,500),(620,478),(700,470),(770,500),(812,575),(830,612),(905,640),(960,820),(1700,820),(1700,-20)))],1.); B=cv2.GaussianBlur(B,(0,0),9)*(1-face)
def fx(f,w,x,y,flip=0,g=1.): a=cv2.imread(S+'../jj/'+f); a=a[:,::-1] if flip else a; h=int(a.shape[0]*w/a.shape[1]); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32)*g; u,v=np.arange(w),np.arange(h); a*=(np.clip(np.minimum(u,w-1-u)/(w*.16),0,1)[None,:]*np.clip(np.minimum(v,h-1-v)/(h*.10),0,1)[:,None])[...,None]; return cv2.warpAffine(a,np.float32([[1,0,x],[0,1,y]]),(W,H))
scr=lambda a,b:255-(255-a)*(255-np.clip(b,0,255))/255
def sat(a,v): g=a.mean(2,keepdims=True); return np.clip(g+(a-g)*v,0,255)
bg=sat(fx('48288_62.png',2900,60,-330),1.35)*np.array([.55,.78,1.08],np.float32); bg=bg*np.clip(1.25-np.hypot((xx-1480)/1150,(yy-420)/850)*.75,.1,1)[...,None]; bg=255*(bg/255)**1.7*.95
# the shirt: a silhouette, folds as a height map, light from the normals, then a burnt, glowing edge
def spl(P_): # smooth closed outline through the points
    P_=np.array(P_,float); n=len(P_); out_=[]
    for i in range(n):
        a,b,c,d=P_[i-1],P_[i],P_[(i+1)%n],P_[(i+2)%n]
        for t in np.linspace(0,1,10,endpoint=False): out_.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(out_)
half=[(0,-392),(70,-400),(128,-430),(240,-392),(330,-340),(392,-240),(452,-110),(470,-60),(400,-20),(330,12),(296,-60),(284,-110),(282,60),(292,260),(300,430),(296,470),(150,486),(0,490)]; out_=half+[(-x,y) for x,y in half[::-1][1:-1]]
an=-.075; R_=np.array([[math.cos(an),math.sin(an)],[-math.sin(an),math.cos(an)]]); SX,SY,SK=1478,355,.80; wp=spl(out_)@R_*SK+(SX,SY); m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[(wp*16).astype(np.int32)],1.,cv2.LINE_AA,4)
lx=((xx-SX)*math.cos(an)+(yy-SY)*math.sin(an)*1)/SK; ly=(-(xx-SX)*math.sin(an)+(yy-SY)*math.cos(an))/SK
hm=np.zeros((H,W),np.float32); w1=fbm(); w2=fbm()
for cx,sl,am,f in ((-210,.25,26,26),(-120,-.10,20,30),(30,.06,24,34),(150,-.18,26,28),(235,.12,22,24)): hm+=am*np.exp(-((lx-cx-sl*ly-60*(w1-.5))/f)**2)*np.clip((ly+330)/420,0,1)
for sg in (-1,1): hm+=18*np.sin((lx*sg*.9+ly*.55+70*w2)/24)*np.clip((lx*sg-180)/110,0,1)*np.clip((60-ly)/200,0,1); hm+=14*np.sin((ly+lx*sg*.5+50*w1)/21)*np.exp(-((lx*sg-235)/70)**2-((ly+150)/120)**2)
ds=cv2.distanceTransform((m>.5).astype(np.uint8),2,5); hm=cv2.GaussianBlur(hm*1.5+26*(1-np.exp(-ds/34)),(0,0),2.2); gx,gy=np.gradient(hm,axis=1),np.gradient(hm,axis=0); nz=1/np.sqrt(1+(gx*1.5)**2+(gy*1.5)**2); nx,ny=-gx*1.5*nz,-gy*1.5*nz
key=np.clip(nx*-.55+ny*-.45+nz*.70,0,1); back=np.clip(nx*.75+ny*.35+nz*.12,0,1); weave=1+.05*np.sin(lx*2.1)*np.sin(ly*2.1); col=np.zeros((H,W,3),np.float32)+np.array([26,18,196],np.float32)
L1=np.zeros((H,W,3),np.uint8); text(L1,'10',960,300,500,'head','#ffffff',1,'c'); ys_,xs_=np.where(L1[...,0]>128); cx_,cy_=xs_.mean(),ys_.mean(); num=cv2.remap(L1[...,0],(lx+cx_+gx*7).astype(np.float32),((ly+90)+cy_+gy*7).astype(np.float32),cv2.INTER_LINEAR).astype(np.float32)[...,None]/255; col=col*(1-num)+np.array([236,240,246],np.float32)*num
neck=np.exp(-(((lx)/118)**2+((ly+408)/26)**2)**2); cloth=col*(weave*(.10+1.25*key**1.5))[...,None]+col*(back**2)[...,None]*np.array([.25,.55,1.1],np.float32)*.9; cloth*=(1-.75*neck)[...,None]
bn=fbm(); eat=np.clip((ds+150*(bn-.52)-22*np.clip((ly-120)/100,0,3)+70*(bn-.5)*np.clip((ly-120)/100,0,3))/10,0,1)*m; hole=np.clip((bn-.60-.0*ly)*30,0,1)*np.clip((ly-40)/120,0,1); eat*=1-hole; rim_=np.clip(cv2.GaussianBlur(eat,(0,0),5)-.0,0,1); edge=4*rim_*(1-rim_)*(m>.02)*(.12+.88*np.clip((ly+40)/260,0,1)); char=np.clip(cv2.GaussianBlur(eat,(0,0),22)*1.9-.85,0,1); cloth=np.clip(cloth*(.06+.94*char)[...,None],0,255)
bg=bg*(1-.8*cv2.GaussianBlur(m,(0,0),45)[...,None]); bg=bg*(1-eat[...,None])+cloth*eat[...,None]; bg=scr(bg,(edge**1.5)[...,None]*np.array([40,150,255],np.float32)*1.1); bg=scr(bg,cv2.GaussianBlur(edge,(0,0),16)[...,None]*np.array([8,70,230],np.float32)*1.0)
fl=cv2.imread(S+'../jj/45676_100.png')[0:330,400:800].astype(np.float32); fl=cv2.resize(fl,(620,560),interpolation=cv2.INTER_CUBIC); fl*=np.clip(np.minimum(np.arange(620),619-np.arange(620))/60,0,1)[None,:,None]*np.clip(np.arange(560)/60,0,1)[:,None,None]; bg=scr(bg,cv2.warpAffine(fl,np.float32([[1,0,1190],[0,1,330]]),(W,H))*1.1); mf=np.clip((yy-430)/330,0,1)[...,None]; warm=np.array([.50,.80,1.05],np.float32); bg=scr(bg,fx('52304_134.png',1900,420,290)*warm*mf*.75); bg=scr(bg,fx('52304_344.png',1700,560,300,1)*warm*np.clip((yy-560)/200,0,1)[...,None]*.9)
bg=scr(bg,np.clip(fx('48299_193.png',2500,200,-60)-95,0,255)*1.5*(1-.8*cv2.GaussianBlur(m,(0,0),12))[...,None])
base=him.astype(np.float32)/255; lum=base.mean(2,keepdims=True); lit=255*base**.78*1.14; lit=lit+(lit-cv2.GaussianBlur(lit,(0,0),2.2))*.55+(lit-cv2.GaussianBlur(lit,(0,0),40))*.16; lit=np.clip(lit,0,255) # exposure, contrast and sharpness only: his face is not changed
rl=np.clip(face-np.roll(cv2.GaussianBlur(face,(0,0),18),-22,1),0,1)[...,None]; lit=scr(lit,rl*np.array([20,105,255],np.float32)*1.05)
im=lit*(1-B[...,None])+bg*B[...,None]; im=scr(im,cv2.GaussianBlur(bg*B[...,None],(0,0),45)*.16); im=np.clip(im,0,255).astype(np.uint8)
sp=fx('3463_154.png',620,700,-10)*1.3*np.clip((xx-900)/150,0,1)[...,None]; im=scr(im.astype(np.float32),sp).astype(np.uint8)
glowtext(im,'WHY',1880,555,265,'#ffffff','r',24); glowtext(im,'MADRID?!',1880,775,265,'#ffe21f','r',24)
cv2.imwrite(S+'tC.png',im); cv2.imwrite(S+'tC.jpg',im,[1,95])
