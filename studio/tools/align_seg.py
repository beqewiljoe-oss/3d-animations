"""Word times without torch, better than --approx: the lines are cut where the reader really paused (after . , ? ! :), and each piece is tied to its own sound.
venv/bin/python tools/align_seg.py <reel folder> [take=1]   (reel.json "joins": punctuation without a pause, e.g. ["narrow,"])"""
import json, os, re, shutil, subprocess, sys, tempfile
R = sys.argv[1]; k = sys.argv[2] if len(sys.argv) > 2 else '1'; C = json.load(open(f'{R}/reel.json')); J = set(C.get('joins', [])); d = tempfile.mkdtemp(); os.makedirs(d + '/vo'); L = []
for l in C['lines']:
    p = []; n = 0; W = l['text'].split()
    for i, w in enumerate(W):
        p.append(w)
        if i == len(W) - 1 or (re.search(r'[.,?!:]$', w) and w not in J): L.append(dict(id=f"{l['id']}~{n}", text=' '.join(p))); p = []; n += 1
json.dump(dict(lines=L), open(d + '/reel.json', 'w')); shutil.copy(f'{R}/vo/take{k}.wav', d + '/vo/')
print(subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'align.py'), d, k, '--approx'], capture_output=True, text=True).stdout)
w = json.load(open(d + '/vo/words.json')); w['how'] = 'pauses'
for q in w['words']: q['line'] = q['line'].split('~')[0]
json.dump(w, open(f'{R}/vo/words.json', 'w'), ensure_ascii=False, indent=0); shutil.rmtree(d)
