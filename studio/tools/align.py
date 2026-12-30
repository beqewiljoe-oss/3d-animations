"""When is each word said:  python tools/align.py <reel folder> [take=1] [--approx] [--until=SEC]  -> <reel>/vo/words.json
Exact with torch + torchaudio (MMS_FA model, about 1.2 GB on first use, from dl.fbaipublicfiles.com). Without them, or with --approx, it finds
the pauses between lines and shares out the time by letters: good enough for a draft, about 0.1-0.2 s off inside long lines.
--until: ignore the file after this second (the voice model sometimes reads the script twice).
Write numbers in words in reel.json; Cyrillic is romanised here."""
import json, re, sys, numpy as np, soundfile as sf
A = [a for a in sys.argv[1:] if not a.startswith('--')]; UNTIL = next((float(a[8:]) for a in sys.argv if a.startswith('--until=')), None); R = A[0]; k = A[1] if len(A) > 1 else '1'; L = json.load(open(f'{R}/reel.json'))['lines']; wav = f'{R}/vo/take{k}.wav'
CY = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ', 'a b v g d e yo j z i y k l m n o p r s t u f x ts ch sh sh _ i _ e yu ya o q g h'.split()))
def norm(x): return re.sub(r"[^a-z']", '', ''.join(CY.get(c, c) for c in x.lower().replace('ʻ', "'").replace('’', "'").replace('‘', "'"))).strip("'")
W = [dict(line=l['id'], w=w) for l in L for w in l['text'].split() if norm(w)]
y, sr = sf.read(wav, dtype='float32'); y = y.mean(1) if y.ndim > 1 else y; y = y[:int(UNTIL * sr)] if UNTIL else y


def exact():
    import torch, torchaudio
    b = torchaudio.pipelines.MMS_FA; m = b.get_model(with_star=False); tok = b.get_tokenizer(); al = b.get_aligner(); w = torchaudio.functional.resample(torch.from_numpy(y)[None], sr, b.sample_rate)
    with torch.inference_mode(): em, _ = m(w)
    r = w.size(1) / em.size(1) / b.sample_rate
    for q, s in zip(W, al(em[0], tok([norm(q['w']) for q in W]))): q.update(s=round(s[0].start * r, 3), e=round(s[-1].end * r, 3), p=round(float(np.mean([x.score for x in s])), 2))


def approx():
    h = sr // 100; e = 20 * np.log10(np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6); on = e > max(-45, np.percentile(e, 95) - 28); runs = []; i = 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j:j + 12].any(): j += 1
            runs.append([i / 100, j / 100]); i = j
        i += 1
    runs = [r for r in runs if r[1] - r[0] > .06]; n = len(L); assert len(runs) >= n, f'{len(runs)} spoken parts for {n} lines: use the exact way'
    ln = np.array([sum(len(norm(w)) + 1 for w in l['text'].split()) for l in L], float); ln /= ln.sum(); gaps = sorted(range(len(runs) - 1), key=lambda i: runs[i][1] - runs[i + 1][0])   # longest pauses first
    # dynamic programming: cut the runs into n groups whose lengths fit the lines and whose borders are long pauses
    d = np.array([r[1] - r[0] for r in runs]); c = np.r_[0, np.cumsum(d)]; T = c[-1]; g = np.array([runs[i + 1][0] - runs[i][1] for i in range(len(runs) - 1)] + [9]); B = np.full((n + 1, len(runs) + 1), 1e9); B[0, 0] = 0; P = {}
    for a in range(1, n + 1):
        for j in range(a, len(runs) + 1):
            for i in range(a - 1, j):
                v = B[a - 1, i] + ((c[j] - c[i]) / T - ln[a - 1]) ** 2 / ln[a - 1] * 4 - min(g[j - 1], 1.2) * .3
                if v < B[a, j]: B[a, j] = v; P[a, j] = i
    j = len(runs); G = []
    for a in range(n, 0, -1): i = P[a, j]; G.append(runs[i:j]); j = i
    for l, rs in zip(L, G[::-1]):
        ws = [q for q in W if q['line'] == l['id']]; z = np.cumsum([0] + [len(norm(q['w'])) + .6 for q in ws]) ; D = sum(b - a for a, b in rs); z = z / z[-1] * D
        def at(x, end=False):
            for a, b in rs:
                if x < b - a - 1e-6 or (end and x <= b - a + 1e-6): return a + x
                x -= b - a
            return rs[-1][1]
        for q, a, b in zip(ws, z, z[1:]): q.update(s=round(at(a), 3), e=round(at(b, True), 3), p=0)


how = 'exact'
if '--approx' in sys.argv: approx(); how = 'approx'
else:
    try: exact()
    except Exception as x: print('exact alignment is not available here (', str(x)[:120], '), using pauses'); approx(); how = 'approx'
json.dump(dict(take=k, how=how, words=W), open(f'{R}/vo/words.json', 'w'), ensure_ascii=False, indent=0)
for l in L: ws = [q for q in W if q['line'] == l['id']]; print(l['id'], ws[0]['s'], '-', ws[-1]['e'], ' '.join(f"{q['w']}@{q['s']}" for q in ws))
low = [q['w'] for q in W if q['p'] and q['p'] < .35]; print(how, '| listen to these words, low score:', low)
long = [f"{q['w']} {q['s']}-{q['e']}" for q in W if q['e'] - q['s'] > 1.3]
if long: print('STOP: these words are far too long, so the take has something that is not in the script (often a second reading). Listen there, then use --until=SEC or another take:', long); sys.exit(1)
