"""get.py list.txt : lines 'name.ext url' -> src/name.ext ; one at a time, waits as long as the server asks, resumes"""
import sys,os,time,urllib.request,urllib.error
UA='free-media-finder/1.0 (educational video)'; D=os.path.dirname(os.path.abspath(__file__))+'/src/'; os.makedirs(D,exist_ok=True); bad=[]
for l in open(sys.argv[1]):
    if not l.strip(): continue
    n,u=l.split(None,1); u=u.strip().split('?utm')[0]; f=D+n
    if os.path.exists(f): continue
    for i in range(60):
        p=f+'.part'; s=os.path.getsize(p) if os.path.exists(p) else 0
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,**({'Range':f'bytes={s}-'} if s else {})}),timeout=40)
            with open(p,'ab' if r.status==206 else 'wb') as o:
                while b:=r.read(1<<18): o.write(b)
            os.rename(p,f); print('ok',n,os.path.getsize(f)//1024,'KB',flush=True); time.sleep(.5); break
        except urllib.error.HTTPError as e:
            if e.code==416: os.rename(p,f); break
            if e.code!=429: print('FAIL',e.code,n,u,flush=True); bad.append(n); break
            time.sleep(min(60,int(e.headers.get('retry-after') or 5)+1))
        except Exception as e: time.sleep(3)
    else: print('gave up',n,flush=True)
print('done, failed:',bad)
