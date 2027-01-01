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
