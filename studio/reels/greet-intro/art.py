"""Prints the cut-outs: black and white, dotted, torn white edge; and the paper sheets"""
import numpy as np, os
from PIL import Image, ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); rng=np.random.default_rng(5)
def noise(h,w,s): return np.asarray(Image.fromarray((rng.random((h//s+2,w//s+2))*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
def cut(src,out,box=None,h=1000,cell=9,edge=16,gam=1.55):
    im=Image.open(src).convert('RGBA'); im=im.crop(box or im.getbbox()); im=im.crop(im.getbbox()); w=round(im.width*h/im.height); im=im.resize((w,h),Image.LANCZOS); p=50
    c=Image.new('RGBA',(w+2*p,h+2*p)); c.paste(im,(p,p)); a=np.asarray(c,float); al=a[...,3]/255; g=(a[...,:3]@[.3,.59,.11])/255
    v=g[al>.9]; lo,hi=np.percentile(v,[2,97]); g=np.clip((g-lo)/(hi-lo),0,1)**gam
    H,W=g.shape; y,x=np.mgrid[:H,:W]; u=(x+y)/cell*np.pi*.7071*1.0; q=(x-y)/cell*np.pi*.7071; dot=(np.cos(u)*np.cos(q)+1)/2          # 45 degree screen
    ink=np.clip((dot*.75+.12-g)*5+.5,0,1); line=np.clip(1-g*3.2,0,1); ink=np.maximum(ink*.86,line)
    rgb=np.stack([246-ink*(246-24),241-ink*(241-22),230-ink*(230-34)],-1)
    d=np.asarray(Image.fromarray((al*255).astype('uint8')).filter(ImageFilter.GaussianBlur(edge)),float)/255
    e=np.clip((d-(.10+.22*noise(H,W,14)+.06*noise(H,W,4)))*14,0,1); al2=np.clip(al*1.0,0,1)[...,None]
    pap=np.stack([250-8*noise(H,W,3)]*3,-1)-[0,3,10]; rgb=rgb*al2+pap*(1-al2)
    Image.fromarray(np.dstack([rgb,e*255]).clip(0,255).astype('uint8')).save(f'{D}/art/{out}.png')
C=D+'/cut/'
cut(C+'kissL.png','kissL',(0,0,1000,520),1050,11); cut(C+'kissR.png','kissR',(0,0,1000,520),1150,11)
cut(C+'star.png','star',(0,0,1000,640),1020,10); cut(C+'fan.png','fan',(0,0,1000,640),900,10); cut(C+'boss.png','boss',(0,0,1000,640),900,9); cut(C+'end.png','end',(0,0,1000,640),900,9); cut(C+'fan.png','fan2',(0,0,1000,640),800,9)
for n in ('1f91c','1f590-fe0f','1f48b'): cut(f'{D}/art/{n}.webp',n[:5],None,560 if n!='1f48b' else 300,9,16,1.1)
g=noise(1920,1080,2)*.5+noise(1920,1080,5)*.3+noise(1920,1080,60)*.6; g=(g-g.mean())/g.std(); a=np.zeros((1920,1080,4),'uint8'); a[...,:3]=np.where(g>0,255,0)[...,None]; a[...,3]=np.clip(abs(g)*11,0,60); Image.fromarray(a).save(D+'/art/grain.png')
