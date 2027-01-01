"""used.py : keeps small copies of the chosen search rows (cand.json) so prep.py can rebuild img/ in a new session"""
import json,re
U={}
for l in open('media.txt'):
    m=re.match(r'\w+ \| (\w+)#(\d+) ',l)
    if m: U.setdefault(m[1],set()).add(int(m[2]))
json.dump({g:{i:json.load(open(f'cand/{g}.json'))[i] for i in sorted(s)} for g,s in U.items()},open('cand.json','w'),ensure_ascii=False,indent=0)
