"""python voice.py [chunk numbers]: the narration in 9 parts, one voice"""
import sys,re,os,json; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/../../tools'); import gem
from concurrent.futures import ThreadPoolExecutor as P
L=[re.sub(r'\s+',' ',re.sub(r'[*/§]','',l.split(' ~ ')[0])).strip() for l in open(D+'/script.txt') if l.strip() and l[0]!='#']; N=9; tot=sum(len(l.split()) for l in L); C=[[]]; w=0
for l in L:
    if w>=tot/N*len(C) and len(C)<N: C.append([])
    C[-1].append(l); w+=len(l.split())
os.makedirs(D+'/vo',exist_ok=True); json.dump(C,open(D+'/vo/chunks.json','w'),indent=0)
def go(i):
    p=f"""# AUDIO PROFILE: a young male narrator of a funny, smart documentary channel. Same voice, same distance to the microphone, same energy from start to end.
### DIRECTOR'S NOTES
Read the transcript exactly as written, word for word, one time only, then stop. Dry, playful, deadpan humour, as if telling a friend a ridiculous true story. Lively pace, about 165 words a minute, clear words, natural American English. Let short sentences land. Short pause between paragraphs. No laughing, no shouting, no advert voice. O.C.D. and N.B.A. are said letter by letter. Mwah is a kissing sound word.
#### TRANSCRIPT
"""+'\n\n'.join(C[i])
    for k in range(3):
        try: n=gem.tts(p,'Charon',f'{D}/vo/c{i}.wav'); return i,round(n[0],1),sum(len(l.split()) for l in C[i])
        except SystemExit as e: r=str(e)[:200]; break
        except Exception as e: r=str(e)[:200]
    return i,r,0
if __name__=='__main__':
    with P(3) as p:
        for r in p.map(go,[int(a) for a in sys.argv[1:]] or range(N)): print(r,flush=True)
