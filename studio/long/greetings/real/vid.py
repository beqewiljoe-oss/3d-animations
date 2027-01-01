"""vid.py 'File title' ... : list ready-made sizes of Commons videos"""
import sys,json,collect_api as C
j=C.api(titles='|'.join('File:'+x for x in sys.argv[1:]),prop='videoinfo',viprop='derivatives|size|url')
for p in j['query']['pages'].values():
    print(p['title']); 
    for d in p.get('videoinfo',[{}])[0].get('derivatives',[]): print('  ',d.get('transcodekey','orig'),d.get('width'),d.get('bandwidth'),d['src'])
