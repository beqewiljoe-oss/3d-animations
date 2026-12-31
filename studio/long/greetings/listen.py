"""what does a model that has not seen the script hear? compare with the script, word by word"""
import sys,os,json,re,difflib; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/../../tools'); import gem
from concurrent.futures import ThreadPoolExecutor as P
C=json.load(open(D+'/vo/chunks.json')); n=lambda s:re.findall(r"[a-z0-9']+",s.lower().replace('-',' '))
def go(i):
    os.system(f'ffmpeg -v error -y -i {D}/vo/c{i}.flac -ac 1 -b:a 48k /tmp/claude-0/s/150813256647/scratchpad/c{i}.mp3')
    import base64
    try: t=gem.ask('gemini-3.1-flash-lite',[{'inlineData':{'mimeType':'audio/mp3','data':base64.b64encode(open(f'/tmp/claude-0/s/150813256647/scratchpad/c{i}.mp3','rb').read()).decode()}},{'text':'Write down word for word everything that is said, to the very end, numbers as words. Only the transcript.'}])
    except BaseException as e: return i,str(e)[:200]
    a,b=n(' '.join(C[i])),n(t); d=[(' '.join(a[i1:i2]),' '.join(b[j1:j2])) for o,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,False).get_opcodes() if o!='equal']; return i,len(a),len(b),d
with P(3) as p:
    for r in p.map(go,range(len(C))): print(r)
