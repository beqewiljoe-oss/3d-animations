"""Sound effects and the final sound:  python tools/sound.py <reel folder>  -> <reel>/audio.wav, -14 LUFS, peak under -1 dBFS
sounds.json is a list of [name, when, dB, pan(-1..1)=0, rate=1]. when = seconds, or "clip" / "clip:3" / "clip:3+0.1" = start of that word.
Files: tick tock marker pop tap chime thud whoosh whoosh_soft whoosh_up. Made here: boom riser down clang clang_low steam heart.
A riser ends at its time; a whoosh is loudest at its time. No music: pick a library track in the app when you publish."""
import json, os, re, subprocess, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = sys.argv[1]; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; T = json.load(open(f'{R}/timeline.json')); N = int(T['total'] * SR); rng = np.random.default_rng(4); C = json.load(open(f'{R}/reel.json')); voice = sf.read(f'{R}/vo/voice.wav')[0][:N]; voice = np.pad(voice, (0, N - len(voice))); mix = np.zeros((N, 2), np.float32)
tm = lambda d: np.arange(int(d * SR)) / SR
def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
def boom(d=1.2): t = tm(d); return np.sin(2 * np.pi * (48 * t + 22 * (1 - np.exp(-t * 18)) / 18)) * np.exp(-t * 3.2)
def riser(d=.45): t = tm(d); x = rng.standard_normal(len(t)); k = t / d; return (bp(x, 200, 900) * (1 - k) + bp(x, 1500, 6000) * k * .8) * k ** 2.2 + .35 * np.sin(2 * np.pi * np.cumsum(60 + 220 * k ** 2) / SR) * k ** 2
def down(d=.9): t = tm(d); return np.sin(2 * np.pi * np.cumsum(240 * np.exp(-t * 3)) / SR) * np.exp(-t * 2.5)
def clang(f=520, d=1.1): t = tm(d); return sum(k * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, k, q in ((1, .5, 5), (2.76, .35, 8), (5.4, .2, 13), (.5, .4, 6)))
def steam(d=.7): t = tm(d); return bp(rng.standard_normal(len(t)), 1800, 9000) * np.minimum(1, t / .02) * np.exp(-t * 5)
def heart(): t = tm(.45); f = lambda q: np.where(t > q, np.sin(2 * np.pi * 52 * (t - q)) * np.exp(-np.maximum(t - q, 0) * 16), 0); return f(0) + .7 * f(.17)
MADE = dict(boom=boom, riser=riser, down=down, clang=clang, clang_low=lambda: clang(300, .8), steam=steam, heart=heart); LEAD = dict(whoosh=.26, whoosh_soft=.25, whoosh_up=.42, riser=.45); L = {}


def when(x):
    if not isinstance(x, str): return float(x)
    m = re.fullmatch(r'([^:+-]+)(?::(\d+))?([+-][\d.]+)?', x); W = [w for w in T['words'] if w['id'] == m[1]]; assert W, f'sounds.json: no clip {m[1]!r}'; return W[int(m[2] or 0)]['s'] + float(m[3] or 0)


for e in (json.load(open(f'{R}/sounds.json')) if os.path.exists(f'{R}/sounds.json') else []):
    n, t, db, pan, rate = list(e) + [0, 1][len(e) - 3:]
    if n not in L:
        if n in MADE: L[n] = MADE[n]()
        else: y, sr = sf.read(f'{ROOT}/sfx/{n}.wav'); y = y.mean(1) if y.ndim > 1 else y; L[n] = np.interp(np.arange(0, len(y), sr / SR), np.arange(len(y)), y)
    y = L[n]; y = np.interp(np.arange(0, len(y), rate), np.arange(len(y)), y) if rate != 1 else y; s = int(max(0, when(t) - LEAD.get(n, 0) / rate) * SR); y = y[:max(0, N - s)] * 10 ** (db / 20); mix[s:s + len(y), 0] += y * (1 - max(0, pan)); mix[s:s + len(y), 1] += y * (1 + min(0, pan))
sf.write(f'{R}/vo/mix.wav', np.clip(np.repeat(voice[:, None], 2, 1) + mix, -1.5, 1.5) / 1.5, SR, subtype='FLOAT')


def meas(f, x=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', x + 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; return json.loads(r[r.rindex('{'):r.rindex('}') + 1])


silent = np.abs(voice).max() < 1e-4
if silent: subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{R}/vo/mix.wav', '-ar', '48000', f'{R}/audio.wav'], check=True); print('no voice yet: effects only, loudness not set'); raise SystemExit
pre = 'acompressor=threshold=-20dB:ratio=2.6:attack=6:release=100:makeup=4dB,alimiter=limit=0.7:level=0,'; m = meas(f'{R}/vo/mix.wav', pre)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{R}/vo/mix.wav', '-af', pre + f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", '-ar', '48000', f'{R}/audio.wav'], check=True)
q = meas(f'{R}/audio.wav'); print('loudness', q['input_i'], 'LUFS, peak', q['input_tp'], 'dBFS'); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print('voice', round(db(voice[np.abs(voice) > .01]), 1), 'dB | effects per 2 s', [round(db(mix[i * SR * 2:(i + 1) * SR * 2])) for i in range(int(T['total'] / 2))], '(keep them 10 dB or more under the voice)')
assert abs(float(q['input_i']) + 14) < 1 and float(q['input_tp']) <= -1, 'loudness or peak is off'
