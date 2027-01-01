"""voice + music (music.py) + effects -> audio.wav (-14 LUFS)"""
import os,json,re,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
D=os.path.dirname(os.path.abspath(__file__)); SR=48000; F=json.load(open(D+'/film2.json')); POP=os.environ.get('POP','A'); END=float(os.environ.get('END',0)); OUT=os.environ.get('OUT',D+'/audio.wav')  # POP: A soft pop, B soft swipe, C words silent
if END: F.update(total=END,s=[s for s in F['s'] if s['t']<END],ch=[c for c in F['ch'] if c['t']<END])
N=int(F['total']*SR); rng=np.random.default_rng(3)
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
X['down']=tone(700,140,.7)*.8
R=json.load(open(D+'/../../sfx/real/index.json')); last1={}
def r(n,t,db,pan=0,rate=None,peak=0):
    """a real recording (studio/sfx/real); n='place' takes one of place1..n, never the same twice; peak=1 puts its loudest moment on t"""
    c=[k for k in R if re.fullmatch(n+r'\d*',k)]; c=[k for k in c if k!=last1.get(n)] or c; k=c[int(rng.integers(len(c)))]; last1[n]=k; rate=rate or rng.uniform(.96,1.05)
    if 'r:'+k not in X: q,_=sf.read(f'{D}/../../sfx/real/{k}.wav'); X['r:'+k]=q/np.abs(q).max()
    ply('r:'+k,t-(R[k]['peak']/rate if peak else 0),db,pan,rate)
last=lastp=-9; prev=None
def p2(t):
    n=('swipe' if POP=='B' else 'pop')+str(int(rng.integers(1,6 if POP=='B' else 5)))
    if 'p:'+n not in X: q,_=sf.read(f'{D}/../../sfx/pops/{n}.wav'); X['p:'+n]=q/np.sqrt(np.mean(q**2))*.18
    ply('p:'+n,t-(.045 if POP=='B' else .01),-17 if POP=='B' else -15,rng.uniform(-.15,.15),rng.uniform(.95,1.06))
for s in F['s']:
    o=' '.join(s['x']); t=s['t']; d=s['e']-t; new=s['li']!=prev
    for i,(a,w) in enumerate(s['st']):   # words popping up: very soft, never two within 1.5 s
        if POP!='C' and a-lastp>1.5: p2(a); lastp=a
    real='@' in re.sub(r'bg=@\S+','',o) or re.search('map=|world=|doc=',o); ph=len(re.findall(r'(?:^| )@',o)); seen=0
    if 'title' in s['x']: r('whoosh_deep',t+.05,-19,0,1,1); r('impact_low',t+.25,-15,0,1); seen=1
    elif real:
        if 'flash' in s['x']: r('shutter',t,-15); seen=1
        elif 'seq' in s['x']:
            q=min(.5,max(.16,d/ph)); [r('shutter',t+q*i,-22,rng.uniform(-.3,.3)) for i in range(ph) if q*i<d-.05]; seen=1
        elif 'rank=' in o: pass
        elif ph>2 or 'prints' in s['x']: [r('slide',t+i*min(.3,d/ph*.55),-21,-.5+i/ph) for i in range(ph)]; seen=1
        elif ph==2: r('shove',t+.1,-23,.3); seen=1
        if re.search(r':o=',o): r('scratch',t+.42,-25)
        if 'map=' in o or 'world=' in o: r('flip',t,-18); r('drop',t+.5,-19); seen=1
        if 'doc=' in o: r('bookplace',t+.2,-15); seen=1
    if new and prev is not None and not seen and t-last>7 and 'rank=' not in o: r('whoosh',t,-23,rng.uniform(-.4,.4),None,1); last=t   # few whooshes: only when a new thought starts
    n=0 if real else len([x for x in s['x'] if not re.match(r'^[a-z]+(=|$)',x)])
    if n and new and POP!='C' and t-lastp>1.5: p2(t+.05); lastp=t   # cartoon scene: only the first picture of a sentence
    if 'quake' in s['x']: r('boom_bright',t,-11,0,1)
    if 'hit' in s['x']: r('whoosh',t+.14,-19,0,None,1); r('punch',t+.2,-12); r('soft',t+.21,-15)
    if 'fall' in s['x']: ply('down',t+.3,-24)
    if 'no' in s['x']: r('scratch',t+.16,-22); r('scratch',t+.3,-22)
    if 'meter=' in o: [r('tick',t+.12+.07*i,-20,0,1+.05*i) for i in range(6)]; r('bell',t+.6,-24)
    if re.search(r'\bn=',o): [r('tick',t+.05*i,-24) for i in range(int(min(.7,d)/.05))]
    if '📸' in o or '📷' in o: r('shutter',t+.08,-13)
    if 'rank=' in o: r('shove',t,-15); r('soft',t+.05,-14); r('bell',t+.35,-21)
    prev=s['li']
# music: real tracks (music.py), one per chapter, looped with a soft join, each brought to the same loudness, a little room left for the voice
import music
hp=butter(2,90,'hp',fs=SR,output='sos'); mid=butter(1,[1200,4200],'bp',fs=SR,output='sos')
ends=[c['t'] for c in F['ch'][1:]]+[F['total']-.3]; X1=int(1.5*SR)
for ci,c in enumerate(F['ch']):
    nm,st=music.T[c['n']]; a,b=(0 if ci==0 else c['t']+.1),ends[ci]-.1; n=int((b-a)*SR)
    q=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(st),'-i',f'{D}/music/{nm}.mp3','-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
    loud=np.abs(q).max(1)>.01; q=q[np.argmax(loud):len(q)-np.argmax(loud[::-1])]; w=np.linspace(0,1,X1)[:,None]
    while len(q)<n+SR: q=np.concatenate([q[:-X1],q[-X1:]*(1-w)+q[:X1]*w,q[X1:]])
    q=q[:n]; q=sosfilt(hp,q,axis=0)-.35*sosfilt(mid,q,axis=0); q=q/np.sqrt(np.mean(q**2)); k=int(.05*SR); q[:k]*=np.linspace(0,1,k)[:,None]; k=int((.5 if ci<len(ends)-1 else 3)*SR); q[-k:]*=np.linspace(1,0,k)[:,None]**1.5
    i=int(a*SR); mu[i:i+n]+=q*.1
fx=fx[:N]; mu=mu[:N]; f=int(1.5*SR); mu[-f:]*=np.linspace(1,0,f)[:,None]
env=np.sqrt(np.maximum(1e-12,fftconvolve(v*v,np.ones(SR//4)/(SR//4),'same'))); duck=1-.5*np.clip(fftconvolve(env,np.ones(SR//3)/(SR//3),'same')/.05,0,1); mu*=duck[:,None]
rm=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9); vr=rm(v[np.abs(v)>.01]); mu*=10**((vr-19-rm(mu))/20); fx*=10**(1/20)
m=np.repeat(v[:,None],2,1)*1.+mu+fx; pk=np.abs(m).max(); m=m/pk*.9; sf.write('/tmp/mix_long_'+POP+'.wav',m.astype(np.float32),SR,subtype='FLOAT')
j=subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/mix_long_'+POP+'.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(j[j.rindex('{'):])
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/mix_long_'+POP+'.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}",'-ar','48000','-ac','2',OUT]); os.remove('/tmp/mix_long_'+POP+'.wav')
print('voice',round(vr,1),'music',round(rm(mu),1),'effects',round(rm(fx),1),'dB | in',j['input_i'],'out',subprocess.run(['ffmpeg','-hide_banner','-i',OUT,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary')[-1].replace('\n',' ')[:260])
