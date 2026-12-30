"""Frames + captions + sound -> video:  python tools/comp.py <reel folder> <frames folder> <out.mp4> [step=1]
720x1280 frames become 1080x1920, sharpened, with fine grain (hides colour bands in dark gradients). step 2 = quick preview.
reel.json "captions": {"size":78, "y":1432, "color":"#FFB25C", "group":{"hook":[2,2,1]}, "show":{"tooka":"took a"}, "off":["clip"]}"""
import json, os, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R, D, OUT = sys.argv[1:4]; step = int(sys.argv[4]) if len(sys.argv) > 4 else 1; ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = json.load(open(f'{R}/timeline.json')); K = json.load(open(f'{R}/reel.json')).get('captions', {}); N = round(T['total'] * 24); W = T['words']
FS, Y, GR, SH, OFF = K.get('size', 78), K.get('y', 1432), K.get('group', {}), K.get('show', {}), set(K.get('off', [])); HI = tuple(int(K.get('color', '#FFB25C').lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)); F = ImageFont.truetype(os.environ.get('R_FONT', f'{ROOT}/assets/font.ttf'), FS); SP = F.getlength(' '); MW = 880
assert FS >= 54, 'captions under 54 px are hard to read on a phone'


def chunks():
    C = []
    for c in T['clips']:
        if c['id'] in OFF: continue
        ws = [dict(w, w=SH.get(w['w'], w['w'])) for w in W if w['id'] == c['id']]; g = GR.get(c['id'])
        if g: assert sum(g) == len(ws), f"captions.group {c['id']}: {sum(g)} words given, the clip has {len(ws)}"
        else:   # at most 3 words and about 20 letters, a new group after a punctuation mark
            g = []; n = l = 0
            for w in ws:
                if n and (n == 3 or l + len(w['w']) > 20): g.append(n); n = l = 0
                n += 1; l += len(w['w']) + 1
                if w['w'][-1] in '.,!?:;': g.append(n); n = l = 0
            if n: g.append(n)
        i = 0
        for n in g: C.append(dict(ws=ws[i:i + n], s=ws[i]['s'] - .03)); i += n
    for a, b in zip(C, C[1:] + [None]):
        e = a['ws'][-1]['e'] + .35; a['e'] = min(e, b['s']) if b else min(e, T['total'] - .1)
        if b and b['s'] - a['e'] < .25: a['e'] = b['s']
    return C


C = chunks(); cache = {}
def draw(c, k):
    if (id(c), k) in cache: return cache[id(c), k]
    L = [[]]; x = 0
    for i, w in enumerate(c['ws']):
        l = F.getlength(w['w'])
        if L[-1] and x + l > MW: L.append([]); x = 0
        L[-1].append((i, w['w'], l)); x += l + SP
    wide = max(sum(a[2] for a in r) + SP * (len(r) - 1) for r in L); H = int(len(L) * FS * 1.16) + 60; im = Image.new('RGBA', (1080, H)); d = ImageDraw.Draw(im)
    for r, row in enumerate(L):
        x = (1080 - sum(a[2] for a in row) - SP * (len(row) - 1)) / 2
        for i, w, l in row: d.text((x, 24 + r * FS * 1.16), w, font=F, fill=(HI if i == k else (250, 246, 238)) + (255,)); x += l + SP
    b = Image.new('RGBA', (1080, H)); q = im.getbbox(); ImageDraw.Draw(b).rounded_rectangle(((1080 - wide) / 2 - 38, q[1] - 26, (1080 + wide) / 2 + 38, q[3] + 26), 34, fill=(12, 18, 44, 238)); b.alpha_composite(im); cache[id(c), k] = b; return b


def cap(im, t):
    for c in C:
        if c['s'] <= t < c['e']:
            b = draw(c, max([i for i, w in enumerate(c['ws']) if w['s'] - .04 <= t] + [0])); a = min(1, (t - c['s']) / .10)
            if a < 1: b = b.copy(); b.putalpha(b.getchannel('A').point(lambda v: int(v * a)))
            im.paste(b, (0, Y - b.height // 2 + int((1 - a) ** 2 * 22)), b)
    return im


p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '24', '-i', '-', '-i', f'{R}/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium' if step == 1 else 'veryfast', '-crf', '17' if step == 1 else '25', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', '-t', str(T['total']), OUT], stdin=subprocess.PIPE)
rng = np.random.default_rng(1); G = [rng.normal(0, 2., (1920, 1080, 1)).astype(np.float32) for _ in range(6)]; last = base = None; miss = 0
for n in range(N):
    fn = f'{D}/{n // step * step:04d}.png'
    if os.path.exists(fn):
        if fn != last: base = Image.open(fn).convert('RGB').resize((1080, 1920), Image.LANCZOS); base = base.filter(ImageFilter.UnsharpMask(1.6, 45, 0)) if step == 1 else base; last = fn
    else: miss += 1
    assert base is not None, f'no frame {fn}'; p.stdin.write(np.clip(np.asarray(cap(base.copy(), n / 24), np.float32) + G[n % 6] + .5, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); r = p.wait(); print('ffmpeg', r, '|', N, 'frames,', miss, 'missing (the one before was held)'); sys.exit(r or (miss > 0 and step == 1))
