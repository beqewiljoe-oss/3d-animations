"""Build the characters' meshes once: python engine/cast.py [who ...]  -> cast/<who>_{hd,stand,sit,m_<mouth>}.npz
Slow (minutes), so it runs in parallel and skips what is on disk. After a change in fchars.py delete that character's files and run again."""
import os, sys, numpy as np, scipy.sparse as sp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
CAST = os.environ.get('R_CAST', os.path.join(os.path.dirname(HERE), 'cast'))
# o = jaw opening, w = width, k = how much the corners go up, up = lift of the upper lip
MOUTHS = dict(smile=None, shut=dict(o=.004, w=.72, k=.18, up=.010), grin=dict(o=.004, w=.95, k=.75, up=.012), sad=dict(o=.004, w=.62, k=-.45, up=.012),
              e1=dict(o=.028, w=.80, k=.30, up=.026), e2=dict(o=.058, w=.86, k=.32, up=.032), a=dict(o=.100, w=.88, k=.28, up=.036),
              o1=dict(o=.050, w=.46, k=.1, up=.042), o2=dict(o=.085, w=.50, k=.05, up=.055), shock=dict(o=.135, w=.52, k=-.05, up=.045))
HEAD = {'head', 'teeth', 'tongue'}; HAIR = {'eye', 'glint', 'brow', 'hair', 'glasses', 'pony', 'strand', 'bun', 'earring'}
SIT = {'pants', 'hood', 'cord', 'shirt', 'lapel', 'tie', 'button', 'collar', 'dress'}


def lap(t, N):
    i = np.r_[t[:, 0], t[:, 1], t[:, 2]]; j = np.r_[t[:, 1], t[:, 2], t[:, 0]]
    A = sp.coo_matrix((np.ones(len(i) * 2, np.float32), (np.r_[i, j], np.r_[j, i])), shape=(N, N)).tocsr(); A.data[:] = 1
    d = np.asarray(A.sum(1)).ravel(); d[d == 0] = 1; return A, d


def smooth(v, t, n, f=.5):
    if n == 0: return v
    A, d = lap(t, len(v))
    for _ in range(n): v = v * (1 - f) + f * (A @ v) / d[:, None]
    return v.astype(np.float32)


def soft_lids(v, t, eyes):
    """round off the lower eyelid, which marching cubes leaves with teeth"""
    A, d = lap(t, len(v)); w = np.zeros(len(v), np.float32)
    for c in eyes: r = np.linalg.norm(v - c, axis=1); w = np.maximum(w, np.clip((.225 - r) / .03, 0, 1) * np.clip((.03 - (v[:, 2] - c[2])) / .05, 0, 1))
    for _ in range(14):
        L = (A @ v) / d[:, None]; v = v + (L - v) * (.55 * w)[:, None]; L = (A @ v) / d[:, None]; v = v - (L - v) * (.30 * w)[:, None]
    return v.astype(np.float32)


def job(a):
    from fchars import build, HZ
    who, kind = a; fn = f'{CAST}/{who}_{kind}.npz'
    if os.path.exists(fn): return f'{who} {kind}: there'
    if kind.startswith('m_'): o, h = build(who, only=HEAD, M=MOUTHS[kind[2:]])
    elif kind == 'hd': o, h = build(who, only=HAIR | ({'tie'} if who == 'malika' else set()))
    elif kind == 'sit': o, h = build(who, only=SIT - ({'tie'} if who == 'malika' else set()), SIT=True, PACK=False, GRIP=False, CLIP=False)
    else:
        o, h = build(who); drop = HEAD | HAIR | ({'tie'} if who == 'malika' else set()); o = [x for x in o if x[0] not in drop]
    D = {}
    for i, (n, v, t, c, m) in enumerate(o):
        v = smooth(v, t, 0 if n in ('eye', 'glint', 'teeth') else 3 if n in ('head', 'hand', 'glasses', 'brow') else 4)
        if n == 'head': v = soft_lids(v, t, [np.array((s * .205, -.345, .05 + HZ)) for s in (-1, 1)])
        D[f'v{i}'], D[f't{i}'], D[f'c{i}'] = v, t.astype(np.int32), c
    tmp = f'{fn[:-4]}.{os.getpid()}.npz'; np.savez(tmp, h=h, names=[x[0] for x in o], mats=[x[4] for x in o], **D); os.replace(tmp, fn); return f'{who} {kind}: {len(o)} parts'


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor, as_completed
    from fchars import CFG
    os.makedirs(CAST, exist_ok=True); W = sys.argv[1:] or list(CFG)
    J = [(w, k) for k in ['hd', 'stand', 'sit'] + ['m_' + m for m in MOUTHS] for w in W]
    with ProcessPoolExecutor(int(os.environ.get('R_JOBS', max(1, min(os.cpu_count() or 2, 8))))) as p:
        for f in as_completed([p.submit(job, j) for j in J]): print(f.result(), flush=True)
