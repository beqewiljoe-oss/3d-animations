"""Cut the take tight and make the timeline:  python tools/mix.py <reel folder> [--estimate]
-> <reel>/vo/voice.wav (48 kHz) and <reel>/timeline.json {total, clips:[{id,s,e}], words:[{id,w,s,e}]}
--estimate: no voice yet, silent track with guessed times, to draft the pictures first.
reel.json "clips" (optional): [{"id":"hook","line":"l1","from":0,"to":3,"gap":0.1,"speed":1.15}, ...]; gap = silence before it, from/to = word numbers.
Without "clips" every line is one clip, gap 0.25, speed 1.12."""
import json, subprocess, sys, os, numpy as np
R = sys.argv[1]; C = json.load(open(f'{R}/reel.json')); SR = 48000; FPS = 24; est = '--estimate' in sys.argv; tail = C.get('tail', .9)
P = C.get('clips') or [dict(id=l['id'], line=l['id'], gap=.1 if i == 0 else .25, speed=1.12) for i, l in enumerate(C['lines'])]
if est:
    W = []; t = 0
    for l in C['lines']:
        for w in l['text'].split(): d = .11 + .052 * len(w); W.append(dict(line=l['id'], w=w, s=t, e=t + d)); t += d
        t += .6
else:
    import soundfile as sf
    J = json.load(open(f'{R}/vo/words.json')); W = J['words']; src = f"{R}/vo/take{J['take']}.wav"; y, sr = sf.read(src); y = y.mean(1) if y.ndim > 1 else y; h = sr // 100
    e = 20 * np.log10(np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)) + 1e-6)
    def edge(a, b):   # snap to where the sound really starts and stops
        i, k = int(a * 100), int(b * 100); s = i
        while s > 0 and i - s < 30 and e[max(0, s - 4):s].max() > -42: s -= 1
        j = k
        while k < len(e) - 1 and k - j < 30 and e[k:k + 4].max() > -42: k += 1
        while s < i + 25 and e[s] < -45: s += 1
        return max(0, (s - 2) / 100), (k + 2) / 100
t = 0; out = np.zeros(SR * 180, 'f4'); cl = []; ow = []
for p in P:
    ws = [w for w in W if w['line'] == p['line']][p.get('from', 0):p.get('to')]; assert ws, f"clip {p['id']}: no words"; sp = p.get('speed', 1.12); t += p.get('gap', .25)
    if est: a, b = ws[0]['s'], ws[-1]['e']; n = int((b - a) / sp * SR)
    else:
        a, b = edge(ws[0]['s'], ws[-1]['e']); q = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', src, '-af', f'highpass=f=75,atempo={sp}', '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout
        v = np.frombuffer(q, '<f4').copy(); h2 = 480; r = np.sqrt((v[:len(v) // h2 * h2].reshape(-1, h2) ** 2).mean(1)); v *= min(10 ** (-6 / 20) / np.percentile(r, 97), 4)
        m = int(.006 * SR); v[:m] *= np.linspace(0, 1, m); v[-2 * m:] *= np.linspace(1, 0, 2 * m); s = int(t * SR); out[s:s + len(v)] += v; n = len(v)
    cl.append(dict(id=p['id'], s=round(t, 3), e=round(t + n / SR, 3))); ow += [dict(id=p['id'], w=w['w'], s=round(t + max(0, w['s'] - a) / sp, 3), e=round(t + (w['e'] - a) / sp, 3)) for w in ws]; t += n / SR
tot = round(np.ceil((t + tail) * FPS) / FPS, 4); os.makedirs(f'{R}/vo', exist_ok=True); out = np.tanh(out[:int(tot * SR)])
import wave
with wave.open(f'{R}/vo/voice.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype('<i2').tobytes())
json.dump(dict(total=tot, clips=cl, words=ow, estimate=est), open(f'{R}/timeline.json', 'w'), ensure_ascii=False, indent=0)
print('total', tot, 's,', round(tot * FPS), 'frames', '(estimate)' if est else ''); [print(c['id'], c['s'], c['e'], ' '.join(w['w'] for w in ow if w['id'] == c['id'])) for c in cl]
