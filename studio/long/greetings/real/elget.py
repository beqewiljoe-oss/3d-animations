import sys,json,collect_api as C
# titles from cand group: group idx idx ... -> lines for get.py (best size up to 1080p)
g=sys.argv[1]; R=json.load(open(f'cand/{g}.json')); T={R[int(i)]['title']:f'{g}{i}' for i in sys.argv[2:]}
j=C.api(titles='|'.join('File:'+x for x in T),prop='videoinfo',viprop='derivatives|size|url')
for p in j['query']['pages'].values():
    n=T.get(p['title'][5:]); d=[x for x in p['videoinfo'][0].get('derivatives',[]) if x['src'].split('?')[0].endswith('.webm') and x.get('transcodekey')]
    if d: b=max(d,key=lambda x:(x['width'] if x['width']<=1920 else 0)); print(n+'.webm',b['src'])
    else: print('#',n,'no small version'); 
