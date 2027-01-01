"""collect.py jobs.txt : patient reader of Wikimedia Commons. job = name | c:Category | s:search | t:File title ; t:..   -> cand/<name>.json (free licences only). Done jobs are kept."""
import sys,os,json,re,time,urllib.request,urllib.parse,urllib.error
D=os.path.dirname(os.path.abspath(__file__)); UA={'User-Agent':'free-media-finder/1.0 (educational video)'}; os.makedirs(D+'/cand',exist_ok=True)
strip=lambda h:re.sub(r'\s+',' ',re.sub(r'<[^>]+>','',h or '')).strip(); OK=re.compile(r'public domain|^pd|cc0|^cc[ -]by([ -]sa)?([ -]|$)|no restrictions|attribution|ogl|kogl',re.I)
def api(**k):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',maxlag=5,**k)); w=6
    for i in range(90):
        try:
            j=json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read())
            if 'error' not in j: time.sleep(3); return j
            e=j['error'].get('code')
        except urllib.error.HTTPError as x: e=str(x); w=int(x.headers.get('retry-after') or 5)+1
        except Exception as x: e=str(x); w=5
        time.sleep(w)
    print('  gave up',e,flush=True); return {}
II=dict(prop='imageinfo',iiprop='url|size|extmetadata|mime',iiurlwidth=330,iiextmetadatafilter='LicenseShortName|Artist|ImageDescription')
def rows(j):
    r=[]
    for p in j.get('query',{}).get('pages',{}).values():
        if 'imageinfo' not in p: continue
        i=p['imageinfo'][0]; m=i.get('extmetadata',{}); g=lambda k:strip(m.get(k,{}).get('value','') if isinstance(m,dict) else ''); lic=g('LicenseShortName')
        if OK.search(lic) and i['mime'].split('/')[0] in('image','video') and 'svg' not in i['mime'] and i['width']>=480: r.append(dict(title=p['title'][5:],page=i['descriptionurl'],url=i['url'],thumb=i.get('thumburl'),w=i['width'],h=i['height'],dur=i.get('duration'),lic=lic,by=g('Artist')[:90],desc=g('ImageDescription')[:200],kind=i['mime'][0]))
    return r
for l in open(sys.argv[1]):
    a=[x.strip() for x in l.strip().split('|')]
    if len(a)<2 or os.path.exists(f'{D}/cand/{a[0]}.json'): continue
    R={}
    for q in a[1:]:
        k,t=q.split(':',1)
        if k=='c': j=api(generator='categorymembers',gcmtitle='Category:'+t,gcmtype='file',gcmlimit=50,**II)
        elif k=='s': j=api(generator='search',gsrsearch=t,gsrnamespace=6,gsrlimit=30,**II)
        else: j=api(titles='|'.join('File:'+x.strip() for x in t.split(';')),**II)
        L=rows(j); print(a[0],q[:60],len(L),flush=True)
        for x in L: R.setdefault(x['url'],x)
    json.dump(list(R.values()),open(f'{D}/cand/{a[0]}.json','w'),ensure_ascii=False,indent=0)
