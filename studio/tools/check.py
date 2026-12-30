"""Technical check of the rendered frames:  python tools/check.py <reel folder> <frames folder>
missing/blank frames, single-frame glitches, frozen picture, and how long the picture goes without a big change."""
import json, os, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
R, D = sys.argv[1:3]; N = round(json.load(open(f'{R}/timeline.json'))['total'] * 24)
def g(i):
    try: return np.asarray(Image.open(f'{D}/{i:04d}.png').convert('RGB').resize((90, 160)), dtype=np.float32)
    except Exception: return None
with ThreadPoolExecutor(4) as p: a = list(p.map(g, range(N)))
bad = [i for i, x in enumerate(a) if x is None or x.std() < 8]; print('missing or blank:', bad or 'none')
if any(x is None for x in a): sys.exit(1)
d = [abs(a[i] - a[i - 1]).mean() for i in range(1, N)]; cuts = [i + 1 for i, x in enumerate(d) if x > 14 and x > 2.2 * max(d[i - 1] if i else 0, d[i + 1] if i + 2 < N else 0)]; print('hard cuts (s):', [round(c / 24, 2) for c in cuts])
gl = [i for i in range(1, N - 1) if d[i - 1] > 6 and d[i] > 6 and abs(a[i - 1] - a[i + 1]).mean() < .6 * min(d[i - 1], d[i])]; print('one-frame glitches:', gl or 'none'); print('frozen frames:', [i + 1 for i, x in enumerate(d) if x < .08] or 'none')
slow = []; i = 0      # windows of 2 s in which the picture hardly changes
while i + 48 < N:
    if abs(a[i] - a[i + 48]).mean() < 7: slow.append(round(i / 24, 1)); i += 48
    else: i += 6
print('2-second stretches where almost nothing changes, look at them:', slow or 'none'); sys.exit(bool(bad or gl))
