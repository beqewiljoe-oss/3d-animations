"""credits.py : media used in film2.json -> credits.txt (author, licence, page) for the YouTube description / pinned comment"""
import json,re,html
F=json.load(open('film2.json')); M=json.load(open('real/media.json')); use=[]
for s in F['s']:
    for i in re.findall(r'@(\w+)',' '.join(s['x'])):
        if i not in use: use.append(i)
V={'v_1892':'https://commons.wikimedia.org/wiki/Category:Dickson_Experimental_Films'}
pd=re.compile(r'public|^pd|no restr|cc0',re.I); A={}; P={}
for i in use:
    m=M[i]
    if 'title' not in m: A.setdefault(m['credit'],[]); continue
    if pd.search(m['lic']): P.setdefault(re.sub(r'\.\w+$','',m['title'])[:60],1); continue
    A.setdefault(re.sub(r'\s+',' ',m['by'])[:60]+' / '+m['lic'],[]).append(m['page'].split('File:')[-1])
import collections
# short version for a pinned comment (limit 10 000 signs): names grouped by licence
g=collections.defaultdict(list)
for k in sorted(A,key=str.lower):
    n,l=(k.rsplit(' / ',1)+[''])[:2]; n=re.sub(r' from .*| derivative work.*','',n).strip(' /') or 'Wikimedia Commons user'; g[l].append(n)
c=html.unescape('PHOTO AND CLIP CREDITS (from Wikimedia Commons; pictures were cropped. Each name is also on screen with its picture.)\n\n'+'\n\n'.join(l.strip()+': '+', '.join(dict.fromkeys(v)) for l,v in sorted(g.items()))+'\n\nLicences: creativecommons.org/licenses\n').replace('Unknown authorUnknown author','unknown photographer')
open('credits-comment.txt','w').write(c); print(len(c),'characters in the comment version')
o='Photos and clips (Wikimedia Commons, commons.wikimedia.org). Pictures were cropped.\n\n'
o+='\n'.join(f'{k}: '+', '.join(f'File:{x}' for x in v) if v else k for k,v in sorted(A.items()))+f'\n\nAlso {len(P)} public-domain pictures (White House, NASA, national archives and others).\n'
open('credits.txt','w').write(o); print(len(use),'media;',len(A),'authors;',len(o),'characters')
