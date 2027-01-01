"""voice + own music + effects -> audio.wav (-14 LUFS)"""
import os,json,re,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
D=os.path.dirname(os.path.abspath(__file__)); SR=48000; F=json.load(open(D+'/film2.json')); N=int(F['total']*SR); rng=np.random.default_rng(3)
v,_=sf.read(D+'/voice.wav'); v=resample_poly(v,2,1)[:N]; v=np.pad(v,(0,N-len(v))); v=sosfilt(butter(2,75,'hp',fs=SR,output='sos'),v)
fx=np.zeros((N+SR*4,2),np.float32); mu=np.zeros((N+SR*8,2),np.float32); X={}
def load(n):
    if n not in X: a,r=sf.read(f'{D}/../../sfx/{n}.wav'); a=a.mean(1) if a.ndim>1 else a; a=resample_poly(a,SR,r) if r!=SR else a; X[n]=a/np.abs(a).max()
    return X[n]
def ply(n,t,db,pan=0,rate=1.):
    a=load(n)
    if rate!=1: a=np.interp(np.arange(0,len(a)-1,rate),np.arange(len(a)),a)
    i=max(0,int(t*SR)); a=a*10**(db/20); fx[i:i+len(a),0]+=(a*(1-max(0,pan)))[:len(fx)-i]; fx[i:i+len(a),1]+=(a*(1+min(0,pan)))[:len(fx)-i]
def tone(f0,f1,d): t=np.arange(int(d*SR))/SR; f=f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4/d)
X['boom']=tone(120,36,.9); X['down']=tone(700,140,.7)*.8; X['ding']=(tone(1318,1318,1.1)+.5*tone(2637,2637,.8).repeat(1)[:1].sum()*0+0)*.8
last=-9; prev=None
for s in F['s']:
    o=' '.join(s['x']); t=s['t']; d=s['e']-t
    for i,(a,w) in enumerate(s['st']): ply('tap',a,-19,(-.2,.2,0)[i%3],1+.05*rng.random()); ply('thud',a+.02,-21)
    if 'title' in s['x']: ply('whoosh',t,-13); ply('boom',t+.05,-13); ply('pop',t+.3,-17)
    elif prev is not None and s['li']!=prev and t-last>2.2: ply('whoosh_soft',t-.05,-21,rng.uniform(-.4,.4)); last=t
    real='@' in re.sub(r'bg=@\S+','',o) or re.search('map=|world=|doc=',o); ph=len(re.findall(r'(?:^| )@',o))
    if real and 'title' not in s['x']:
        if ph==1 and not 'rank=' in o: ply('tock',t+.01,-25,rng.uniform(-.3,.3),1.05+.1*rng.random()); ply('whoosh_soft',t-.04,-30,rng.uniform(-.5,.5)) if s['li']==prev else 0
        elif 'seq' in s['x']: [ply('tock',t+min(.5,max(.16,d/ph))*i,-21) for i in range(ph) if min(.5,max(.16,d/ph))*i<d-.05]
        elif ph>1: [ply('whoosh_soft',t+(.1+i*min(.3,d/ph*.55) if ph>2 else .1*i),-25,-.5+i/ph) for i in range(ph)]
        if re.search(r':o=',o): ply('marker',t+.4,-20)
        if 'flash' in s['x']: ply('tock',t,-13); ply('whoosh_up',t,-27)
        if 'map=' in o or 'world=' in o: ply('whoosh_soft',t,-21); ply('pop',t+.5,-20)
        if 'doc=' in o: ply('whoosh',t,-22); ply('thud',t+.22,-22)
    n=0 if real else len([x for x in s['x'] if not re.match(r'^[a-z]+(=|$)',x)])
    for i in range(min(n,5)): ply('pop',t+.03+.09*i,-25,rng.uniform(-.5,.5),.92+.09*i+.1*rng.random())
    if 'quake' in s['x']: ply('boom',t,-10); ply('thud',t,-12)
    if 'hit' in s['x']: ply('whoosh_up',t-.12,-19); ply('thud',t+.2,-11); ply('boom',t+.2,-18)
    if 'fall' in s['x']: ply('down',t+.3,-24)
    if 'no' in s['x']: ply('marker',t+.16,-19)
    if 'meter=' in o: [ply('tick',t+.12+.07*i,-21,0,1+.06*i) for i in range(6)]; ply('chime',t+.6,-23)
    if re.search(r'\bn=',o): [ply('tick',t+.05*i,-24) for i in range(int(min(.7,d)/.05))]
    if '📸' in o or '📷' in o: ply('tock',t+.08,-17)
    if 'rank=' in o: ply('whoosh',t,-17); ply('chime',t+.32,-19)
    prev=s['li']
# music: plucked bass, soft keys, brushes; every chapter has its own key, speed and chords
def pl(f,d,b,seed=0):
    n=int(SR/f); r=np.random.default_rng(seed); buf=r.uniform(-1,1,n); buf=np.convolve(np.r_[buf,buf],np.ones(b)/b,'same')[:n]; L=int(d*SR); out=np.zeros(L); k=0
    while k<L: m=min(n,L-k); out[k:k+m]=buf[:m]; buf=.4985*(buf+np.roll(buf,1)); k+=n
    out*=np.exp(-np.arange(L)/SR*2.2/d); out[-400:]*=np.linspace(1,0,400); return out/ (np.abs(out).max()+1e-9)
def key(f,d): t=np.arange(int(d*SR))/SR; o=np.sin(2*np.pi*f*t+1.1*np.exp(-t*7)*np.sin(2*np.pi*f*2*t))+.25*np.sin(2*np.pi*f*2*t)*np.exp(-t*3); o*=np.exp(-t*3.2/d)*np.minimum(1,t/.006); o[-600:]*=np.linspace(1,0,600); return o
cache={}
def get(k,*a):
    q=(k.__name__,)+a
    if q not in cache: cache[q]=k(*a)
    return cache[q]
def put(a,t,g,p=0):
    i=int(t*SR); e=min(len(mu),i+len(a)); a=a[:e-i]*g; mu[i:e,0]+=a*(1-max(0,p)); mu[i:e,1]+=a*(1+min(0,p))
hz=lambda m:440*2**((m-69)/12); br=sosfilt(butter(2,[3500,9500],'bp',fs=SR,output='sos'),rng.normal(0,1,int(.13*SR)))*np.exp(-np.arange(int(.13*SR))/SR*38)
PR=[[(0,'M'),(9,'m'),(2,'m'),(7,'7')],[(0,'m'),(8,'M'),(3,'M'),(10,'M')],[(0,'M'),(4,'m'),(5,'M'),(7,'7')],[(0,'m'),(5,'m'),(7,'7'),(0,'m')]]; Q={'M':(0,4,7,11),'m':(0,3,7,10),'7':(0,4,7,10)}
ends=[c['t'] for c in F['ch'][1:]]+[F['total']-.6]
for ci,c in enumerate(F['ch']):
    a,b=(0 if ci==0 else c['t']+.35),ends[ci]; bpm=[104,112,96,88,108,118,114,92,100,90,116,106,110][ci%13]; root=[48,50,45,46,48,52,50,43,45,48,50,53,48][ci%13]; P=PR[[0,2,0,1,3,2,0,2,1,0,1,2,0][ci%13]]; be=60/bpm; bar=0; t=a; r=np.random.default_rng(ci); mel=root+24
    while t+be*4<b+.2:
        d,q=P[bar%4]; rt=root+d; rt-=12 if rt>root+7 else 0; ch=[rt+12+x for x in Q[q]]; full=bar%8<6
        for bt,m in ((0,rt-12),(1.67,rt-5),(2,rt-12),(3,rt-12+Q[q][1])): put(get(pl,round(hz(m),2),.9,7),t+bt*be,.30)
        for bt in (1,3) if bar%2 else (1,2.67): [put(get(key,round(hz(m),2),.55),t+bt*be+.004*i,.055,(-.35,.2,.35,-.1)[i]) for i,m in enumerate(ch)]
        for bt in (0,1,1.67,2,3,3.67): put(br,t+bt*be,.035 if bt%1==0 else .02,.25)
        if full and bar>=4:
            for bt in (0,.67,1,2,2.67,3):
                if r.random()<.33: mel=min(max(mel+int(r.choice([-3,-2,2,3,5,-5])),root+22),root+38); sc=min((x+12*o for o in (1,2) for x in ch),key=lambda z:abs(z-mel)); put(get(key,round(hz(sc),2),.8),t+bt*be,.05,r.uniform(-.5,.5))
        t+=be*4; bar+=1
fx=fx[:N]; mu=mu[:N]; f=int(1.5*SR); mu[-f:]*=np.linspace(1,0,f)[:,None]
env=np.sqrt(np.maximum(1e-12,fftconvolve(v*v,np.ones(SR//4)/(SR//4),'same'))); duck=1-.45*np.clip(env/.06,0,1); mu*=duck[:,None]
rm=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9); vr=rm(v[np.abs(v)>.01]); mu*=10**((vr-19-rm(mu))/20); fx*=10**(1/20)
m=np.repeat(v[:,None],2,1)*1.+mu+fx; pk=np.abs(m).max(); m=m/pk*.9; sf.write('/tmp/mix_long.wav',m.astype(np.float32),SR,subtype='FLOAT')
j=subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/mix_long.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mix_long.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar','48000','-ac','2',D+'/audio.wav']); os.remove('/tmp/mix_long.wav')
print('voice',round(vr,1),'music',round(rm(mu),1),'effects',round(rm(fx),1),'dB | in',j['input_i'],'out',subprocess.run(['ffmpeg','-hide_banner','-i',D+'/audio.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1].replace('\n',' ')[:260])
