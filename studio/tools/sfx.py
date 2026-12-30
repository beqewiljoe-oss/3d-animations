#!/usr/bin/env python3
"""Synthesized UI sound effects for the reel (original, no samples). Writes sfx/<name>.wav, 48 kHz stereo,
and prints each file's 'hit' offset (where its main moment is) for placing it on an event."""
import json, os, sys

import numpy as np
import scipy.signal as ss
import soundfile as sf

SR = 48000
OUT = sys.argv[1] if len(sys.argv) > 1 else "sfx"; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(11)


def sos(kind, fc, order=2):
    return ss.butter(order, fc, kind, fs=SR, output="sos")


def tt(d):
    return np.arange(int(d * SR)) / SR


def norm(x, peak_db=-1.0):
    return x / (np.abs(x).max() + 1e-12) * 10 ** (peak_db / 20)


def stereo(x, pan=0.0, width=0.0):
    a = (pan + 1) * np.pi / 4
    l, r = x * np.cos(a) * np.sqrt(2), x * np.sin(a) * np.sqrt(2)
    if width:
        d = int(0.0006 * SR)
        r = np.concatenate([np.zeros(d), r[:-d]]) * (1 - width) + r * width
    return np.vstack([l, r])


def room(x, rt=0.35, wet=0.18):
    n = int(rt * 1.6 * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((2, n)) * np.exp(-6.91 * t / rt)
    ir = ss.sosfilt(sos("low", 6000), ir, axis=1)
    ir /= np.sqrt((ir ** 2).sum(axis=1, keepdims=True))
    m = x.mean(0) if x.ndim == 2 else x
    w = np.vstack([ss.fftconvolve(m, ir[0]), ss.fftconvolve(m, ir[1])])
    dry = x if x.ndim == 2 else np.vstack([x, x])
    out = np.zeros((2, w.shape[1]))
    out[:, :dry.shape[1]] += dry
    return out + w * wet


out = {}


def save(name, x, hit=0.0):
    if x.ndim == 1:
        x = np.vstack([x, x])
    x = norm(x)
    sf.write(f"{OUT}/{name}.wav", x.T.astype(np.float32), SR, subtype="PCM_24")
    out[name] = {"dur": round(x.shape[1] / SR, 3), "hit": hit}


# clock tick / tock: a resonant wooden click
for name, f0, f1 in (("tick", 2350, 4100), ("tock", 1750, 3100)):
    t = tt(0.09)
    click = ss.sosfilt(sos("bandpass", [f0 * 0.7, f1]), rng.standard_normal(len(t))) * np.exp(-t / 0.0028)
    ping = (np.sin(2 * np.pi * f0 * t) * 0.6 + np.sin(2 * np.pi * f0 * 2.31 * t) * 0.25) * np.exp(-t / 0.012)
    body = np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.008) * 0.5
    save(name, room(stereo(click + ping + body), rt=0.18, wet=0.12))

# highlighter marker stroke on paper (felt tip): band-passed noise with a stroke envelope and a little grain
t = tt(0.34)
nz = rng.standard_normal(len(t))
grain = 1 + 0.35 * ss.sosfilt(sos("low", 90), rng.standard_normal(len(t))) * 6
x = ss.sosfilt(sos("bandpass", [1600, 7200]), nz) * grain
env = np.minimum(1, t / 0.035) * np.exp(-np.maximum(0, t - 0.2) / 0.05) * (0.75 + 0.25 * np.sin(np.pi * t / 0.34))
x *= env
save("marker", room(stereo(x, pan=-0.1, width=0.5), rt=0.2, wet=0.08), hit=0.02)

# pop: a soft rounded up-blip for a figure or chip landing
t = tt(0.16)
f = 380 + 520 * (1 - np.exp(-t / 0.018))
x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.045) * np.minimum(1, t / 0.002)
x += np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * np.exp(-t / 0.02) * 0.18
save("pop", room(stereo(x), rt=0.25, wet=0.15))

# tap: a phone-glass tap (tiny click + soft thump)
t = tt(0.08)
x = ss.sosfilt(sos("bandpass", [2200, 7000]), rng.standard_normal(len(t))) * np.exp(-t / 0.0016) * 0.8
x += np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.012) * 0.6
save("tap", room(stereo(x), rt=0.15, wet=0.08))

# chime: two soft bell notes (success / found it); inharmonic bell partials
t = tt(1.6)


def bell(f, decay=0.9):
    y = np.zeros(len(t))
    for ratio, amp, dk in ((1.0, 1.0, 1.0), (2.0, 0.35, 0.6), (2.76, 0.3, 0.45), (5.4, 0.12, 0.25), (8.93, 0.05, 0.15)):
        y += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / (decay * dk))
    return y * np.minimum(1, t / 0.0015)


x = bell(1318.5)
d = int(0.085 * SR)
x[d:] += bell(1975.5)[: len(t) - d] * 0.8
save("chime", room(stereo(x, width=0.4), rt=0.6, wet=0.22))

# thud: a muted low 'no' for an x mark (soft, not an error buzzer)
t = tt(0.3)
f = 150 + 90 * np.exp(-t / 0.02)
x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07) * np.minimum(1, t / 0.002)
x += ss.sosfilt(sos("low", 900), rng.standard_normal(len(t))) * np.exp(-t / 0.012) * 0.3
save("thud", room(stereo(x), rt=0.2, wet=0.1))


# whooshes: noise through a sweeping band-pass, panned across, bell-shaped envelope; 'hit' = loudest point
def whoosh(dur, f_lo, f_hi, peak_at, pan_from, pan_to, q=1.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    y = np.zeros(n)
    zi = np.zeros(2)
    blk = 128
    for s in range(0, n, blk):
        p = s / n
        fc = f_lo * (f_hi / f_lo) ** (np.sin(np.pi * min(1, p / (peak_at / dur) * 0.5)) if p < peak_at / dur else
                                      1 - 0.6 * (p - peak_at / dur) / (1 - peak_at / dur))
        w0 = 2 * np.pi * fc / SR
        al = np.sin(w0) / (2 * q)
        c = np.cos(w0)
        b = np.array([al, 0, -al]) / (1 + al)
        a = np.array([1, -2 * c / (1 + al), (1 - al) / (1 + al)])
        y[s:s + blk], zi = ss.lfilter(b, a, nz[s:s + blk], zi=zi)
    env = np.where(t < peak_at, (t / peak_at) ** 2.2, np.exp(-(t - peak_at) / ((dur - peak_at) * 0.35)))
    y *= env
    pan = pan_from + (pan_to - pan_from) * np.clip(t / dur, 0, 1)
    a = (pan + 1) * np.pi / 4
    st = np.vstack([y * np.cos(a), y * np.sin(a)]) * np.sqrt(2)
    return room(st, rt=0.4, wet=0.12)


save("whoosh", whoosh(0.55, 350, 4200, 0.26, -0.6, 0.6), hit=0.26)
save("whoosh_soft", whoosh(0.5, 300, 2400, 0.25, 0.5, -0.4, q=1.0), hit=0.25)
save("whoosh_up", whoosh(0.7, 250, 5200, 0.42, -0.2, 0.2, q=1.6), hit=0.42)

json.dump(out, open(f"{OUT}/index.json", "w"), indent=1)
print(json.dumps(out))
