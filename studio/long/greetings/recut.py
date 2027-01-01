"""recut.py : film.json (times, words) + real/cut.txt (line: shot / shot ..) -> film2.json.  '=' keeps the picture before it running"""
import json,re,os
D=os.path.dirname(os.path.abspath(__file__))+'/'; F=json.load(open(D+'film.json')); M=json.load(open(D+'real/media.json')); C={}
for l in open(D+'real/cut.txt'):
    m=re.match(r'(\d+): (.*)$',l.strip())
    if m: C[int(m[1])]=[x.split() for x in m[2].split(' / ')]
S=[]; n={}; miss=set(); cart=0
for s in F['s']: n.setdefault(s['li'],[]).append(s)
for li,L in n.items():
    c=C.get(li)
    if c and len(c)!=len(L): print('line',li,'has',len(L),'parts, cut has',len(c)); c=None
    for i,s in enumerate(L):
        if c:
            x=c[i]
            if x==['=']:
                p=S[-1]; p['e']=s['e']; p['st']+=s['st']; p['src']=s['src'] or p['src']; continue
            bad=[a for a in re.findall(r'@([\w]+)',' '.join(x)) if a not in M]
            if bad: miss.update(bad)
            else:  # w=New_words changes the paper strips (w=- removes them), 'new' clears the strips of the shots before
                w=[a[2:] for a in x if a.startswith('w=')]
                if w: s['st']=[] if w[0]=='-' else [[(s['st'] or [[s['t']+.1]])[0][0],w[0].replace('_',' ')]]
                if 'new' in x: s['ng']=1
                s['x']=[a for a in x if a!='new' and not a.startswith('w=')]
        S.append(s)
F['s']=S; json.dump(F,open(D+'film2.json','w'),ensure_ascii=False); r=sum(s['e']-s['t'] for s in S if '@' in ' '.join(s['x']) or re.search('map=|world=|doc=',' '.join(s['x'])))
print(len(S),'shots; real pictures %.0f%% of the time; lines without a cut: %d; missing media: %s'%(100*r/F['total'],len([l for l in n if l not in C]),sorted(miss)))
