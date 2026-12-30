import numpy as np
from skimage.measure import marching_cubes
F=np.float32
def V(*a): return np.array(a,F)
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def ell(p,c,r,R=None):
    q=p-V(*c)
    if R is not None: q=q@R
    r=V(*r); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1)+1e-9
    return k0*(k0-1)/k1
def sph(p,c,r): return np.linalg.norm(p-V(*c),axis=-1)-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb; a=V(*a);b=V(*b);pa=p-a;ba=b-a
    h=np.clip((pa@ba)/(ba@ba+1e-9),0,1); return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def box(p,c,b,r,R=None):
    q=p-V(*c)
    if R is not None: q=q@R
    q=np.abs(q)-(V(*b)-r)
    return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def tor(p,c,R,r,sx=1,sy=1,tilt=0):
    q=p-V(*c); ct,st=np.cos(tilt),np.sin(tilt); y=q[...,1]*ct-q[...,2]*st; z=q[...,1]*st+q[...,2]*ct
    d=np.sqrt((q[...,0]/sx)**2+(y/sy)**2)-R; return np.sqrt(d*d+z*z)-r
def chain(p,pts,rs,k=0.0):
    d=None
    for i in range(len(pts)-1):
        e=cap(p,pts[i],pts[i+1],rs[i],rs[i+1]); d=e if d is None else (np.minimum(d,e) if k==0 else smin(d,e,k))
    return d
def rot(ax,a):
    c,s=np.cos(a),np.sin(a)
    return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax],F)
def bez(pts,n=14):
    """Catmull-Rom through pts"""
    P=np.array(pts,F); P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    m=len(P)-3
    for i in range(m):
        for t in np.linspace(0,1,n,endpoint=(i==m-1)):
            a,b,c,d=P[i:i+4]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o,F)
def mesh(f,lo,hi,h=.013):
    ax=[np.arange(l,u+h,h,dtype=F) for l,u in zip(lo,hi)]
    n=[len(a) for a in ax]; vol=np.empty(n,F)
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i in range(0,n[0],24):
        xs=ax[0][i:i+24]; p=np.empty((len(xs),)+Y.shape+(3,),F); p[...,0]=xs[:,None,None]; p[...,1]=Y; p[...,2]=Z
        vol[i:i+24]=f(p)
    v,t,_,_=marching_cubes(vol,0,spacing=(h,)*3); return (v+np.array(lo)).astype(F),t[:,::-1].copy()
def hexc(s):
    c=np.array([int(s[i:i+2],16) for i in (0,2,4)])/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(F)
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mesh(f,lo,hi,h=.013,B=12):
    """marching cubes on a grid that is only evaluated near the surface (blocks far from it get a constant)"""
    lo=np.array(lo,F); n=[int(np.ceil((u-l)/h))+1 for l,u in zip(lo,hi)]; nb=[-(-k//B) for k in n]
    vol=np.empty([k*B for k in nb],F)
    g=np.stack(np.meshgrid(*[np.arange(k) for k in nb],indexing='ij'),-1).reshape(-1,3)
    c=(lo+(g*B+(B-1)/2)*h).astype(F); d=f(c[None,None])[0,0]; R=B*h*.87
    near=np.abs(d)<R*1.9+.05
    for b,v in zip(g[~near],d[~near]): i,j,k=b*B; vol[i:i+B,j:j+B,k:k+B]=v
    o=np.stack(np.meshgrid(*[np.arange(B)]*3,indexing='ij'),-1).astype(F)*h; gn=g[near]
    for s in range(0,len(gn),96):
        q=gn[s:s+96]; p=(lo+q*B*h)[:,None,None,None]+o; r=f(p.reshape(len(q)*B,B,B,3).astype(F)).reshape(len(q),B,B,B)
        for b,v in zip(q,r): i,j,k=b*B; vol[i:i+B,j:j+B,k:k+B]=v
    v,t,_,_=marching_cubes(vol,0,spacing=(h,)*3); return (v+lo).astype(F),t[:,::-1].copy()
