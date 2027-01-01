"""Real music by Kevin MacLeod (incompetech.com, CC BY 4.0: free, also on YouTube, when credited). Downloads to music/ (not in git) and writes music-credits.txt.
One track per chapter: chapter -> title, start second in the track."""
import json,os,subprocess,urllib.parse
T={'intro':('Sneaky Snitch',0),'1':('George Street Shuffle',0),'2':('Bossa Antigua',0),'3':('Marty Gots a Plan',0),'4':('Lobby Time',0),'5':('Hidden Agenda',0),'6':('Funkorama',0),
   '7':('Sheep May Safely Graze - BWV 208',0),'8':('Covert Affair',0),'9':('Tiki Bar Mixer',0),'10':('Airport Lounge',0),'11':('Monkeys Spinning Monkeys',0),'12':('Carefree',0)}
D=os.path.dirname(os.path.abspath(__file__))
if __name__=='__main__':
    os.makedirs(D+'/music',exist_ok=True); get=lambda u,o:subprocess.run(['curl','-sfL','-m','60','-A','free-media-finder/1.0 (educational video)','-o',o,u],check=True)
    get('https://incompetech.com/music/royalty-free/pieces.json',D+'/music/pieces.json'); P={p['title']:p for p in json.load(open(D+'/music/pieces.json'))}; L=[]
    for t,_ in T.values():
        f=f'{D}/music/{t}.mp3'
        if not os.path.exists(f): get('https://incompetech.com/music/royalty-free/mp3-royaltyfree/'+urllib.parse.quote(P[t]['filename']),f)
        L.append(t); assert 'by/4.0' in P[t]['license']; print(t,os.path.getsize(f)//1024,'KB')
    open(D+'/music-credits.txt','w').write('Music by Kevin MacLeod (incompetech.com)\nLicensed under Creative Commons: By Attribution 4.0 License\nhttp://creativecommons.org/licenses/by/4.0/\nTracks: '+', '.join(f'"{t}"' for t in L)+'\n')
