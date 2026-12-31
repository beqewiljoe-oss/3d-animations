"""voice + script -> film.json (every shot with its times), voice.wav, captions.srt, chapters.txt"""
import os,re,json,numpy as np,soundfile as sf
D=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(D+'/vo/chunks.json')); W=json.load(open(D+'/vo/words.json')); SR=24000
raw=[l.strip() for l in open(D+'/script.txt') if l.strip()]; lines=[];ch=-1;CH=[]
for l in raw:
    if l[0]=='#': ch+=1; n,t,c=[x.strip() for x in l[1:].split('|')]; CH.append(dict(n=n,title=t,c=c)); first=True; continue
    a,b=l.split(' ~ '); m=re.search(r' src=.*$',b); tail=m[0] if m else ''; b=b[:len(b)-len(tail)]; sg=a.split(' / '); sh=b.split(' / ')
    keep=[]                                                             # § = spoken in the recording, cut out of the film
    for q in sg: keep+=[q[0]!='§']*len([x for w in q.split() for x in w.split('-') if re.search(r"[A-Za-zāèé]",x)])
    ok=[i for i,q in enumerate(sg) if q[0]!='§']; lines.append(dict(a=' / '.join(sg[i] for i in ok),b=' / '.join(sh[i] for i in ok)+tail,ch=ch,first=first,keep=keep)); first=False
# one long voice track: pauses are shortened, chapters get air
out=[];pos=0.;g=0; k=0
def add(x):
    global pos; out.append(x); pos+=len(x)/SR
add(np.zeros(int(.12*SR)))
for i,c in enumerate(C):
    a,_=sf.read(f'{D}/vo/c{i}.flac'); a=a/np.sqrt(np.mean(a[np.abs(a)>.02]**2))*.12; w=W[str(i)]; assert w,i
    env=np.convolve(np.abs(a),np.ones(480)/480,'same'); cur=max(0,w[0][2]-.08); idx={}; w0=w; w=[]
    for q in w0:
        n=idx[q[0]]=idx.get(q[0],-1)+1
        if lines[k+q[0]]['keep'][n]: w.append(q)
        elif w and len(w[-1])==4: w[-1].append(q[2])                  # where the cut speech begins
    for j,(li,q,s,e,*cb) in enumerate(w):
        L=lines[k+li]; L.setdefault('w',[])
        if j and w[j-1][0]!=li or j==0:
            if L['first'] and k+li: 
                add(a[int(cur*SR):int((w[j-1][3]+.12)*SR)] if j else np.zeros(0)); add(np.zeros(int(1.5*SR))); cur=max(0,s-.08)
        gap=(w[j+1][2]-e) if j+1<len(w) else 0
        L['w'].append([q,pos+s-cur,pos+e-cur])
        want=.46 if j+1<len(w) and w[j+1][0]==li else .82
        if gap>want+.12: add(a[int(cur*SR):int(min(e+want*.6,cb[0]-.03 if cb else 1e9)*SR)]); cur=w[j+1][2]-want*.4
    add(a[int(cur*SR):min(len(a),int((w[-1][3]+.25)*SR))]); add(np.zeros(int(.15*SR))); k+=len(c)
add(np.zeros(int(1.6*SR))); v=np.concatenate(out); sf.write(D+'/voice.wav',v,SR); total=len(v)/SR
def strips(ws):
    n=len(' '.join(w for _,w in ws)); k=1 if n<=17 else 2 if n<=34 else 3; out=[[]]
    for a in ws:
        if out[-1] and len(' '.join(w for _,w in out[-1]))+len(a[1])*.5>n/k and len(out)<k: out.append([])
        out[-1].append(a)
    return [[round(o[0][0]-.05,3),re.sub(r'([,;]|(?<!\.[A-Z])(?<!\.)\.)$','',' '.join(w for _,w in o).strip('"').strip()).replace('--','')] for o in out if o]
S=[]
lines=[L for L in lines if L['a']]
for li,L in enumerate(lines):
    src=None
    m=re.search(r' src=(.*)$',L['b']); b=L['b']
    if m: src=m[1]; b=b[:m.start()]
    segs=L['a'].split(' / '); shots=b.split(' / '); assert len(segs)==len(shots),L['a']; p=0; star=False; n=len(L['w'])
    for si,(sg,sh) in enumerate(zip(segs,shots)):
        st=[]; cur=None; t0=None
        for q in sg.split():
            for part in [x for x in q.split('-') if re.search(r"[A-Za-zāèé]",x)] or []:
                pass
            o=q; op=star
            if o.startswith('*') or o.startswith('"*') or o.startswith('*"'): star=True; o=o.replace('*','',1)
            cl='*' in o; txt=o.replace('*','')
            cnt=len([x for x in txt.split('-') if re.search(r"[a-zA-Zāèé]",x)]); t=L['w'][min(p,n-1)][1]; p+=cnt
            if t0 is None: t0=t
            if star:
                if cur is None: cur=[t,[]]; st.append(cur)
                cur[1].append((t,txt))
            if cl: star=False; cur=None
        S.append(dict(t=round(t0-.07,3),li=li,ch=L['ch'],first=L['first'] and si==0,x=sh.split(),st=[x for q in st for x in strips(q[1])],src=src if si==len(segs)-1 or (src and si>=len(segs)-2) else None))
    if p!=n: print('count',li,p,n,L['a'][:60])
NUM=set('one two three four five six seven eight nine ten eleven twelve thirteen eighteen fourteen fifteen nineteen twenty thirty thirtieth fifty sixty seventy ninety oh hundred thousand million millions and a in number percent people b.c'.split()); WEAK=set('in do not all can so first more really back fro see much more never nothing better two his'.split())-{'nothing','never','back','his','two','better'}
for s in S:                                                             # a number that is already on the picture is not written again
    has=any(re.match(r'(n|y|meter|rank|bars)=',x) for q in S if q['li']==s['li'] for x in q['x'])
    s['st']=[q for q in s['st'] if q[1].lower().strip('.,?!') not in WEAK and not (has and all(w in NUM for w in q[1].lower().replace('-',' ').replace(',','').split()))]
for a,b in zip(S,S[1:]): a['e']=b['t']
S[-1]['e']=total; S[0]['t']=0
for c in range(len(CH)):
    CH[c]['t']=next(s['t'] for s in S if s['ch']==c)
    if c: CH[c]['t']-=1.3
    q=next(s for s in S if s['ch']==c); i=S.index(q)
    if c: q['t']=round(CH[c]['t'],3); S[i-1]['e']=q['t']
json.dump(dict(total=round(total,3),ch=CH,s=S),open(D+'/film.json','w'),ensure_ascii=False)
def ts(t): return '%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,t*1000%1000)
f=open(D+'/captions.srt','w');n=0
for L in lines:
    ws=L['w']; cur=[]
    for i,w in enumerate(ws):
        cur.append(w)
        if len(' '.join(x[0] for x in cur))>42 or i==len(ws)-1 or (w[0][-1] in '.?!,' and len(cur)>4):
            n+=1; f.write(f"{n}\n{ts(cur[0][1])} --> {ts(cur[-1][2]+.15)}\n{' '.join(x[0] for x in cur).replace(' -','-')}\n\n"); cur=[]
open(D+'/chapters.txt','w').write('\n'.join('%d:%02d %s'%((c['t'] if i else 0)//60,(c['t'] if i else 0)%60,c['title'] or 'Intro') for i,c in enumerate(CH)))
d=[s['e']-s['t'] for s in S]; print('total %.1f min'%(total/60),len(S),'shots; shortest',sorted(d)[:6],'longest',sorted(d)[-6:]); print(open(D+'/chapters.txt').read())
