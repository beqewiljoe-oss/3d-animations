"""sheet.py name [start]: numbered picture sheet of cand/<name>.json -> scratch; thumbs are kept"""
import sys,os,json,io,time,urllib.request,hashlib
from concurrent.futures import ThreadPoolExecutor as P
from PIL import Image,ImageDraw
S='/tmp/claude-0/s/150813256647/scratchpad/th'; os.makedirs(S,exist_ok=True); UA={'User-Agent':'free-media-finder/1.0 (educational video)'}
def th(x):
    f=f"{S}/{hashlib.md5(x['url'].encode()).hexdigest()}.jpg"
    for i in range(12):
        if os.path.exists(f): break
        try: d=urllib.request.urlopen(urllib.request.Request(x['thumb'],headers=UA),timeout=25).read(); Image.open(io.BytesIO(d)).convert('RGB').save(f)
        except urllib.error.HTTPError as e:
            if e.code!=429: return None
            time.sleep(int(e.headers.get('retry-after') or 2)+1)
        except Exception: time.sleep(1)
    return Image.open(f) if os.path.exists(f) else None
for n in sys.argv[1:]:
    R=json.load(open(f'cand/{n}.json'))
    with P(3) as p: T=list(p.map(th,R))
    C=10; w,h=190,170
    for part in range(0,len(R),80):
        r=R[part:part+80]; im=Image.new('RGB',(C*w,-(-len(r)//C)*h),(20,20,20)); d=ImageDraw.Draw(im)
        for i,x in enumerate(r):
            X,Y=i%C*w,i//C*h; t=T[part+i]
            if t: t=t.copy(); t.thumbnail((w-4,h-26)); im.paste(t,(X+2,Y))
            d.text((X+3,Y+h-26),f"{part+i} {x['title'][:26]}",fill='yellow'); d.text((X+3,Y+h-14),f"{x['lic'][:12]} {x['w']}"+(f" VIDEO {x['dur']:.0f}s" if x['dur'] else ''),fill='white')
        im.save(f'{S}/../sh_{n}_{part//80}.png')
    print(n,len(R),sum(t is None for t in T),'missing')
