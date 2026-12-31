"""props.py <emoji folder>: every emoji in the script -> a printed paper cut-out in art/"""
import re,sys,os,glob,numpy as np
from PIL import Image,ImageFilter,ImageFont,ImageDraw
from multiprocessing import Pool
D=os.path.dirname(os.path.abspath(__file__)); SRC=sys.argv[1]
def toks():
    T=set()
    for l in open(D+'/script.txt'):
        if ' ~ ' in l:
            b=re.sub(r' src=.*$','',l.strip().split(' ~ ')[1])
            for t in b.replace(' / ',' ').split():
                if t.startswith('rank='): t=(t.split(':')+[''])[1]
                if t and not re.match(r'^[A-Za-z0-9.\-=,:]+$',t): T.add(t)
    return T
code=lambda e:'-'.join('%x'%ord(c) for c in e)
def find(e):
    c=code(e)
    for k in (c,c.replace('-fe0f',''),c+'-fe0f'):
        if os.path.exists(f'{SRC}/{k}.webp'): return f'{SRC}/{k}.webp'
rng=np.random.default_rng(5)
def noise(h,w,s,r): return np.asarray(Image.fromarray((r.random((h//s+2,w//s+2))*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255
def paper(im,h,out,cell,edge,colour,gam=1.1,spot=None):
    if spot: sm=spot[0].crop(im.getbbox())
    r=np.random.default_rng(abs(hash(out))%9999); im=im.crop(im.getbbox()); w=round(im.width*h/im.height)
    if w>h*1.35: w=round(h*1.35); h=round(im.height*w/im.width)
    im=im.resize((w,h),Image.LANCZOS); p=40; c=Image.new('RGBA',(w+2*p,h+2*p)); c.paste(im,(p,p)); a=np.asarray(c,float); al=a[...,3]/255; rgb=a[...,:3]/255; g=rgb@[.3,.59,.11]
    if spot: q=Image.new('L',c.size); q.paste(sm.resize((w,h),Image.LANCZOS),(p,p)); q=np.asarray(q.filter(ImageFilter.GaussianBlur(1.2)),float)[...,None]/255
    v=g[al>.9]; lo,hi=np.percentile(v,[2,97]); gg=np.clip((g-lo)/max(.12,hi-lo),0,1)**gam; H,W=g.shape; y,x=np.mgrid[:H,:W]; k=np.pi*.7071/cell; dot=(np.cos((x+y)*k)*np.cos((x-y)*k)+1)/2
    ink=np.clip((dot*.75+.12-gg)*5+.5,0,1); line=np.clip(1-gg*3.2,0,1); ink=np.maximum(ink*.86,line)
    if colour:                                                          # flat colour under the dots, like a cheap four-colour print
        m=rgb.max(-1,keepdims=True)+1e-6; base=rgb/m; sat=1-rgb.min(-1,keepdims=True)/m; base=np.clip(base*(.80+.2*gg[...,None]),0,1); base=base*np.minimum(1,sat*2.2)+np.array([.965,.945,.90])*(1-np.minimum(1,sat*2.2)); ink=ink*.62
    else: base=np.ones((H,W,3))*[.965,.945,.90]
    if spot: base=base*(1-q)+np.array(spot[1])/255*q; ink=ink*(1-.5*q[...,0])
    o=(base*(1-ink[...,None])+np.array([.094,.087,.135])*ink[...,None])*255
    d=np.asarray(Image.fromarray((al*255).astype('uint8')).filter(ImageFilter.GaussianBlur(edge)),float)/255; e=np.clip((d-(.10+.22*noise(H,W,14,r)+.06*noise(H,W,4,r)))*14,0,1)
    A=al[...,None]; pap=np.stack([250-8*noise(H,W,3,r)]*3,-1)-[0,3,10]; o=o*A+pap*(1-A); im=Image.fromarray(np.dstack([o,e*255]).clip(0,255).astype('uint8')); im.crop(im.getbbox()).save(out)
def prop(t):
    f=find(t); o=f'{D}/art/{code(t)}.png'
    if f: im=Image.open(f).convert('RGBA')
    else:
        F=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109); im=Image.new('RGBA',(160,160)); ImageDraw.Draw(im).text((10,10),t,font=F,embedded_color=True)
        if not im.getbbox(): return t,'EMPTY'
    paper(im,460,o,7,13,True); return t,'' if f else 'noto'
NECK={'T':372,'L':405,'B':345,'N':380}; SPOT={'T':(255,138,31),'L':(155,123,232),'B':(70,176,110),'N':(236,76,140)}   # clothes in one flat colour each
EY={'T':205,'L':258,'B':193,'N':215}
def char(f):
    n=os.path.basename(f)[:-4]; im=Image.open(f).convert('RGBA').crop((0,0,1000,640)); bb=im.getbbox(); s=1.5
    a=np.asarray(im,float)/255; R,G,B=a[...,0],a[...,1],a[...,2]; y,x=np.mgrid[:im.height,:1000]; mx=a[...,:3].max(-1)+1e-6; sat=1-a[...,:3].min(-1)/mx; w=n[0]; far=(y>NECK[w])|((np.abs(x-500)>150)&(y>150))|((np.abs(x-500)>95)&(y>290))
    m={'T':(G-B>1.05*(R-G))&(R>.5)|(G>R)&(y>NECK[w]),'L':(B>R*1.03),'B':(G>R*1.12)&(y>NECK[w]-15),'N':((sat<.17)|(G>R*1.05))&~((y<330)&(np.abs(x-500)<150))}[w]&far&(a[...,3]>.5)
    k=Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MedianFilter(7)); paper(im,round((bb[3]-bb[1])*s),f'{D}/art/{n}.png',9,14,False,1.45,(k,SPOT[w])); return n,bb
if __name__=='__main__':
    import json
    with Pool(4) as p:
        if len(sys.argv)<3: r=p.map(prop,sorted(toks())); print(len(r),[x for x in r if x[1]])
        cs=p.map(char,sorted(glob.glob(D+'/cut/*.png')))
    M={}
    for f in glob.glob(D+'/art/*.png'): im=Image.open(f); M[os.path.basename(f)[:-4]]=dict(w=im.width,h=im.height)
    for n,bb in cs:
        dx,rot={'think':(14,-7),'point':(18,0),'wave':(6,6)}.get(n[2:],(0,0)); m=M[n]; pad=(m['w']-(bb[2]-bb[0])*1.5)/2; pt=(m['h']-(bb[3]-bb[1])*1.5)/2; m['eye']=[round((500+dx-bb[0])*1.5+pad),round((EY[n[0]]-bb[1])*1.5+pt),rot]
    json.dump(M,open(D+'/art/sizes.json','w'))
