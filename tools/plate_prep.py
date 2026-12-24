"""plates -> 2x upscale (1536x2688 → 1296x2304 jpg) + depth map. usage: prep.py <src dir> <out dir> [ids]"""
import sys,os,glob,json,torch,torch.nn as nn,torch.nn.functional as F,numpy as np; from PIL import Image; from scipy import ndimage as nd
S=os.environ.get('PLATE_MODELS','.')+'/' # PLATE_MODELS folder holds wi/depth (Depth-Anything-V2-Small) and anime/up/x4plus.pth (Real-ESRGAN)
src,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True)
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
torch.set_num_threads(int(os.environ.get('TH','2'))); P=AutoImageProcessor.from_pretrained(S+'wi/depth'); M=AutoModelForDepthEstimation.from_pretrained(S+'wi/depth')
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__(); s.conv1=nn.Conv2d(n,g,3,1,1); s.conv2=nn.Conv2d(n+g,g,3,1,1); s.conv3=nn.Conv2d(n+2*g,g,3,1,1); s.conv4=nn.Conv2d(n+3*g,g,3,1,1); s.conv5=nn.Conv2d(n+4*g,n,3,1,1)
    def forward(s,x):
        L=[x]
        for c in (s.conv1,s.conv2,s.conv3,s.conv4): L.append(F.leaky_relu(c(torch.cat(L,1)),.2))
        return s.conv5(torch.cat(L,1))*.2+x
class RRDB(nn.Module):
    def __init__(s): super().__init__(); s.rdb1=RDB(); s.rdb2=RDB(); s.rdb3=RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s):
        super().__init__(); c=lambda a,b: nn.Conv2d(a,b,3,1,1); s.conv_first=c(3,64); s.body=nn.Sequential(*[RRDB() for _ in range(23)]); s.conv_body=c(64,64); s.conv_up1=c(64,64); s.conv_up2=c(64,64); s.conv_hr=c(64,64); s.conv_last=c(64,3)
    def forward(s,x):
        l=lambda v:F.leaky_relu(v,.2); f=s.conv_first(x); f=f+s.conv_body(s.body(f)); f=l(s.conv_up1(F.interpolate(f,scale_factor=2))); f=l(s.conv_up2(F.interpolate(f,scale_factor=2))); return s.conv_last(l(s.conv_hr(f)))
net=Net(); net.load_state_dict(torch.load(S+'anime/up/x4plus.pth',map_location='cpu',weights_only=True)['params_ema']); net.eval(); pass
def up(im):
    a=torch.from_numpy(np.asarray(im)).permute(2,0,1)[None].float()/255; H,W=a.shape[2:]; o=np.zeros((H*4,W*4,3),np.uint8); T=256; p=12
    with torch.inference_mode(), torch.autocast('cpu',torch.bfloat16):
        for y in range(0,H,T):
            for x in range(0,W,T):
                y0,x0=max(0,y-p),max(0,x-p); r=net(a[:,:,y0:y+T+p,x0:x+T+p])[0].float().clamp(0,1).permute(1,2,0).numpy(); h,w=min(T,H-y),min(T,W-x); r=r[(y-y0)*4:(y-y0+h)*4,(x-x0)*4:(x-x0+w)*4]; o[y*4:(y+h)*4,x*4:(x+w)*4]=(r*255+.5).astype(np.uint8)
    return Image.fromarray(o)
for f in sorted(glob.glob(src+'/*.png')):
    k=os.path.basename(f)[:-4]
    if (sys.argv[3:] and k not in sys.argv[3:]) or os.path.exists(f'{out}/{k}_d.png') and os.path.getmtime(f'{out}/{k}_d.png')>os.path.getmtime(f): continue
    a=Image.open(f).convert('RGB'); b=up(a).resize((1512,round(1512*a.height/a.width)),Image.LANCZOS); x=np.asarray(b).astype(np.float32); x=x+.35*(x-nd.gaussian_filter(x,(1.2,1.2,0))); Image.fromarray(x.clip(0,255).astype(np.uint8)).save(f'{out}/{k}.jpg',quality=95)
    with torch.inference_mode(): d=M(**P(images=a,return_tensors='pt')).predicted_depth[0].numpy()
    d=(d-np.percentile(d,1))/(np.percentile(d,99)-np.percentile(d,1)); d=nd.zoom(d.clip(0,1),(672/d.shape[0],384/d.shape[1]),order=1); d=nd.gaussian_filter(nd.maximum_filter(d,5),2.2); Image.fromarray((d.clip(0,1)*255).astype(np.uint8)).save(f'{out}/{k}_d.png'); print(k,flush=True)
