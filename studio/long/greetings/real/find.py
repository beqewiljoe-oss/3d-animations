"""find.py <group> 'query' 'query' ..   free-licence pictures (b:) or clips (v:) from Wikimedia Commons, o: = Openverse (Flickr). Writes cand/<group>.json and a numbered sheet"""
import sys,os,json,re,time,urllib.request,urllib.parse,io
from concurrent.futures import ThreadPoolExecutor as P
from PIL import Image,ImageDraw
import threading; LK=threading.Lock()
D=os.path.dirname(os.path.abspath(__file__)); UA={'User-Agent':'free-media-finder/1.0 (educational video; python-urllib)'}; S='/tmp/claude-0/s/150813256647/scratchpad/cand'; os.makedirs(S,exist_ok=True); os.makedirs(D+'/cand',exist_ok=True)
LAST={}
def get(u,n=5):
    for i in range(n):
        h=u.split('/')[2]; gap={'commons.wikimedia.org':1.5,'api.openverse.org':3}.get(h,.12)
        with LK: w=LAST.get(h,0)+gap-time.time(); LAST[h]=max(time.time(),LAST.get(h,0)+gap)
        if w>0: time.sleep(w)
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
        except Exception as e: err=e; time.sleep(int(e.headers.get('retry-after') or 0)+12*(i+1) if '429' in str(e) else 1.5*(i+1))
    raise err
strip=lambda h:re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',h or '')).strip()
OK=re.compile(r'public domain|^pd|cc0|^cc[ -]by([ -]sa)?([ -]|$)|no restrictions|attribution|ogl|kogl',re.I)
def commons(q,kind,n):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q+(' filetype:video' if kind=='v' else ' filetype:bitmap'),gsrnamespace=6,gsrlimit=n,prop='imageinfo',iiprop='url|size|extmetadata|mime|mediatype',iiurlwidth=330))
    r=[]
    for p in sorted(json.loads(get(u)).get('query',{}).get('pages',{}).values(),key=lambda p:p['index']):
        i=p['imageinfo'][0]; m=i['extmetadata']; lic=strip(m.get('LicenseShortName',{}).get('value','')); 
        if not OK.search(lic) or i['width']<500: continue
        r.append(dict(title=p['title'][5:],page=i['descriptionurl'],url=i['url'],thumb=i.get('thumburl'),w=i['width'],h=i['height'],dur=i.get('duration'),lic=lic,by=strip(m.get('Artist',{}).get('value',''))[:80],desc=strip(m.get('ImageDescription',{}).get('value',''))[:160],kind=kind))
    return r
def openv(q,n):
    r=[]
    for i in json.loads(get('https://api.openverse.org/v1/images/?'+urllib.parse.urlencode(dict(q=q,license='by,by-sa,cc0,pdm',page_size=min(n,20))))).get('results',[]):
        if 'staticflickr' in i['url'] or 'wikimedia' in i['url']: r.append(dict(title=i['title'] or '',page=i['foreign_landing_url'],url=i['url'],thumb=i['url'],w=i['width'] or 0,h=i['height'] or 0,dur=None,lic='CC '+i['license'].upper()+' '+(i['license_version'] or ''),by=i['creator'] or '',desc='',kind='b'))
    return r
def run(g,Q,n=14):
    R=[];seen=set()
    for q in Q:
        k,t=q.split(':',1)
        try: L=openv(t,n) if k=='o' else commons(t,k,n)
        except Exception as e: print(g,q,'ERR',e); L=[]
        for x in L:
            if x['url'] not in seen: seen.add(x['url']); x['q']=q; R.append(x)
    def th(x):
        try: return Image.open(io.BytesIO(get(x['thumb'],3))).convert('RGB')
        except Exception as e: return None
    with P(3) as p: T=list(p.map(th,R))
    C=8; w,h=236,196; im=Image.new('RGB',(C*w,-(-max(1,len(R))//C)*h),(20,20,20)); d=ImageDraw.Draw(im)
    for i,(x,t) in enumerate(zip(R,T)):
        X,Y=i%C*w,i//C*h
        if t: t.thumbnail((w-4,h-28)); im.paste(t,(X+2,Y))
        d.text((X+3,Y+h-27),f"{i} {x['title'][:33]}",fill='yellow'); d.text((X+3,Y+h-14),f"{x['lic'][:14]} {x['w']}x{x['h']}"+(f" {x['dur']:.0f}s" if x['dur'] else ''),fill='white')
    im.save(f'{S}/{g}.png'); json.dump(R,open(f'{D}/cand/{g}.json','w'),ensure_ascii=False,indent=0); print(g,len(R))
if __name__=='__main__':
    for l in open(sys.argv[1]):                                       # a list: group | query | query ..
        a=[x.strip() for x in l.split('|')]
        if len(a)>1 and not os.path.exists(f'{S}/{a[0]}.png'): run(a[0],a[1:])
