"""word times for every chunk with pocketsphinx (offline), then vo/words.json: [[line,word,start,end]..] in chunk time"""
import os,re,json,sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from multiprocessing import Pool
from pocketsphinx import Decoder,get_model_path
D=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(D+'/vo/chunks.json'))
X={'mwah':'M W AA','temur':'T EH M UH R','bryant':'B R AY AH N T','vaughn':'V AO N','glenville':'G L EH N V IH L','bise':'B IY Z','finistère':'F IH N IH S T EH R','corsica':'K AO R S IH K AH','brezhnev':'B R EH ZH N EH F','honecker':'HH OW N EH K ER','régis':'R EY ZH IY S','bossu':'B AO S UW','vrubel':'V R UW B EH L','dmitri':'D IH M IY T R IY','keanu':'K IY AA N UW','reeves':'R IY V Z','assyria':'AH S IH R IY AH','babylon':'B AE B AH L AA N','howie':'HH AW IY','mandel':'M AE N D EH L','aberystwyth':'AE B ER IH S T W IH TH','bacterium':'B AE K T IH R IY AH M','lebron':'L AH B R AA N','hongi':'HH AO NG IY','māori':'M AW R IY','langdarma':'L AA NG','darma':'D AA R M AH','lang':'L AA NG','hye':'HH EY','soo':'S UW','nam':'N AA M','woohyun':'W UW HH Y AH N','kpop':'K EY P AA P','nimoy':'N IY M OY','spock':'S P AA K','shin':'SH IY N','vulcan':'V AH L K AH N','celia':'S IY L Y AH','lovsky':'L AA V S K IY','bleh':'B L EH','horton':'HH AO R T AH N','wohl':'W OW L','parasocial':'P EH R AH S OW SH AH L','curtsies':'K ER T S IY Z','curtsy':'K ER T S IY','choreography':'K AO R IY AA G R AH F IY','ocd':'OW S IY D IY','nba':'EH N B IY EY','bc':'B IY S IY','diego':'D IY EY G OW','decaf':'D IY K AE F','unknow':'AH N N OW','museum':'M Y UW Z IY AH M','unscrewing':'AH N S K R UW IH NG','dodger':'D AA JH ER','cavemen':'K EY V M EH N','hellos':'HH AH L OW Z','dusty':'D AH S T IY'}
def norm(w): return re.sub(r"[^a-z'āèé]",'',w.lower()).strip("'")
def go(i):
    a,sr=sf.read(f'{D}/vo/c{i}.flac'); a=a if a.ndim==1 else a.mean(1); b=(resample_poly(a,2,3)*32000).clip(-32768,32767).astype('int16') if sr==24000 else None
    b=np.concatenate([np.zeros(4000,'int16'),b,np.random.default_rng(0).integers(-20,20,12000).astype('int16')]); dec=Decoder(lm=None,loglevel='FATAL',beam=1e-80,wbeam=1e-60,pbeam=1e-80,frate=100,samprate=16000); W=[]; miss=set()
    for li,l in enumerate(C[i]):
        for w in l.replace('-',' - ').split() if False else l.split():
            for k,q in enumerate([x for x in w.split('-') if norm(x)]):
                n=norm(q)
                if n in X: dec.add_word(n,X[n],False) if dec.lookup_word(n) is None else None
                elif dec.lookup_word(n) is None: miss.add(n); n='uh'
                W.append((li,q if k==0 else '-'+q,n))
    if i==-1: pass
    if miss: print(i,'NOT IN DICTIONARY',miss)
    dec.set_align_text(' '.join(x[2] for x in W)); dec.start_utt(); dec.process_raw(b.tobytes(),full_utt=True); dec.end_utt()
    S=[(re.sub(r'\(\d+\)','',s.word),max(0,s.start_frame/100-.25),(s.end_frame+1)/100-.25) for s in (dec.seg() or []) if s.word[0] not in '<[+(']
    ok=len(S)==len(W); print(i,'words',len(W),'aligned',len(S),'audio',round(len(a)/sr,1)); 
    if not ok: print([ (a[2],b[0]) for a,b in zip(W,S) if a[2]!=b[0]][:3])
    return [[w[0],w[1],s[1],s[2]] for w,s in zip(W,S)] if ok else None
if __name__=='__main__':
    I=[int(x) for x in sys.argv[1:]] or range(len(C))
    with Pool(4) as p: R=p.map(go,I,chunksize=1)
    json.dump(dict(zip(map(str,I),R)),open(D+'/vo/words.json','w'))
