"""prep.py : media.txt -> img/<id>.jpg + <id>.b.jpg (blurred) , clip/<id>/0001.jpg.. , media.json (focus, tag, credit)
media.txt: id | group#n  or  v:src/file@start+seconds[xspeed] | focus x,y | Name|detail (_ = space) | crop=x0,y0,x1,y1 small credit=..."""
import os,re,sys,json,io,time,hashlib,subprocess,urllib.request,urllib.error
from PIL import Image,ImageFilter,ImageOps
Image.MAX_IMAGE_PIXELS=None
D=os.path.dirname(os.path.abspath(__file__))+'/'; UA={'User-Agent':'free-media-finder/1.0 (educational video)'}; [os.makedirs(D+x,exist_ok=True) for x in('img','clip','src/o')]
G={}; M={}; miss=[]
def grp(g):  # full search list, or the saved rows of cand.json in a new session
    if g not in G: G[g]=json.load(open(f'{D}cand/{g}.json')) if os.path.exists(f'{D}cand/{g}.json') else {int(k):v for k,v in json.load(open(D+'cand.json'))[g].items()}
    return G[g]
def fetch(x):
    f=D+'src/o/'+hashlib.md5(x['url'].encode()).hexdigest()
    if os.path.exists(f): return f
    t=x['thumb'].split('?')[0]; u=[t.replace('330px-',f'{s}px-') for s in (1920,1280,960) if x['w']>s] if '330px-' in t else []
    if not x['url'].split('?')[0].lower().endswith('.tif'): u.append(x['url'].split('?')[0])
    if x['w']>500: u.append(t.replace('330px-','500px-'))
    for U in u:
        for i in range(40):
            try: d=urllib.request.urlopen(urllib.request.Request(U,headers=UA),timeout=40).read(); open(f,'wb').write(d); print('small',x['title'][:50]) if '/500px-' in U else 0; return f
            except urllib.error.HTTPError as e:
                if e.code!=429 or int(e.headers.get('retry-after') or 1)>100: break
                time.sleep(int(e.headers.get('retry-after') or 2)+1)
            except Exception: time.sleep(2)
    return None
def cred(x):
    b=re.sub(r'\s*(from|,).*$','',x['by']) if len(x['by'])>34 else x['by']; b=re.sub(r'No machine.*','',b)[:34] or 'Wikimedia Commons'; l=x['lic']; l='public domain' if re.search('public|pd|no restr',l,re.I) else l
    return f'{b} / {l}'
for l in open(D+'media.txt'):
    l=l.strip()
    if not l or l[0]=='#': continue
    a=[x.strip() for x in re.split(r' \|(?= |$)',l)]+['']*3; i,ref,foc,tag,op=a[:5]; fx,fy=map(float,(foc or '.5,.4').split(',')); o=dict(q.split('=',1) if '=' in q else (q,1) for q in op.split())
    if ref.startswith('v:'):
        m=re.match(r'v:(\S+)@([\d.]+)\+([\d.]+)(?:x([\d.]+))?$',ref); p=f'{D}clip/{i}'; st=m[0]+op
        if not(os.path.exists(p+'/ok') and open(p+'/ok').read()==st):
            subprocess.run(['rm','-rf',p]); os.makedirs(p); cr=o.get('crop'); vf='setpts=PTS/'+(m[4] or '1')+',fps=24'
            if cr: x0,y0,x1,y1=map(float,cr.split(',')); vf+=f',crop=iw*{x1-x0}:ih*{y1-y0}:iw*{x0}:ih*{y0}'
            subprocess.run(['ffmpeg','-v','error','-y','-ss',m[2],'-t',m[3],'-i',D+m[1],'-vf',vf+",scale='min(1920,max(1440,iw))':-2:flags=lanczos,unsharp=5:5:.5",'-q:v','4',p+'/%04d.jpg'],check=True); Image.open(p+'/0001.jpg').convert('RGB').resize((96,54)).filter(ImageFilter.GaussianBlur(3)).resize((960,540),Image.BICUBIC).save(f'{D}img/{i}.b.jpg',quality=80); open(p+'/ok','w').write(st)
        n=len([x for x in os.listdir(p) if x.endswith('.jpg')]); w,h=Image.open(p+'/0001.jpg').size; M[i]=dict(w=w,h=h,n=n,fx=fx,fy=fy,credit=o.get('credit','').replace('_',' ')); 
    else:
        g,n=ref.split('#'); x=grp(g)[int(n)]; f=D+f'img/{i}.jpg'; st=ref+op; k=D+f'src/o/{i}.ok'
        if not(os.path.exists(f) and os.path.exists(k) and open(k).read()==st):
            s=fetch(x)
            if not s: print('MISSING',i,x['title']); miss.append(i); continue
            im=ImageOps.exif_transpose(Image.open(s)).convert('RGB')
            if 'crop' in o: x0,y0,x1,y1=map(float,o['crop'].split(',')); im=im.crop((int(im.width*x0),int(im.height*y0),int(im.width*x1),int(im.height*y1)))
            if max(im.size)>2200: im.thumbnail((2200,2200),Image.LANCZOS)
            im.save(f,quality=86); im.resize((96,54)).filter(ImageFilter.GaussianBlur(3)).resize((960,540),Image.BICUBIC).save(f'{D}img/{i}.b.jpg',quality=80); open(k,'w').write(st)
        w,h=Image.open(f).size; M[i]=dict(w=w,h=h,n=1,fx=fx,fy=fy,credit=o.get('credit','').replace('_',' ') or cred(x),page=x['page'],title=x['title'],by=x['by'],lic=x['lic'])
    if tag: M[i]['tag']=tag
    if 'small' in o or (w<900 and w/h>=1.18): M[i]['small']=1
json.dump(M,open(D+'media.json','w'),ensure_ascii=False,indent=0); print(len(M),'ready; missing',miss)
