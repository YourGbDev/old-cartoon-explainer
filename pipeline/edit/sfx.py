"""Sound effects synthesised in code (used when no SFX pack is supplied) + mixer under the voice.
Brief: one effect per event (whoosh on a whip, sting on a shock, hit under an impact, chime on a reveal),
each peak on its impact frame, about 8 per 10 seconds, all under the voice."""
import os, subprocess
import numpy as np

SR = 48000


def _env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1) * np.exp(-t / d)


def _lp(x, k):
    """one-pole low-pass, k in 0..1 (bigger = brighter); k may be an array"""
    y = np.empty_like(x); acc = 0.0
    kk = np.broadcast_to(k, x.shape)
    for i in range(len(x)):
        acc += kk[i] * (x[i] - acc); y[i] = acc
    return y


def whoosh(dur=0.32, seed=0):
    r = np.random.default_rng(seed); n = int(dur * SR)
    t = np.linspace(0, 1, n)
    sweep = 0.02 + 0.35 * np.sin(np.pi * t) ** 2
    x = _lp(r.standard_normal(n), sweep) * np.sin(np.pi * t) ** 1.5
    return x / (np.abs(x).max() + 1e-9), int(n * 0.55)       # (signal, peak sample)


def hit(seed=1):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 120 * np.exp(-t * 9) + 45
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .002, .12)
    x += 0.4 * _lp(np.random.default_rng(seed).standard_normal(n), 0.08) * _env(n, .001, .03)
    return x / np.abs(x).max(), int(0.004 * SR)


def boom(seed=2):
    n = int(1.3 * SR); t = np.arange(n) / SR
    x = _lp(np.random.default_rng(seed).standard_normal(n), 0.03) * _env(n, .004, .35)
    x += 0.6 * np.sin(2 * np.pi * (50 * np.exp(-t * 3) + 30) * t) * _env(n, .003, .4)
    return x / np.abs(x).max(), int(0.01 * SR)


def sting(seed=3):
    """brassy shock stab: minor-second cluster with a fast attack"""
    n = int(0.9 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f in (220, 233.1, 330, 466.2):
        x += np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t)
    x = _lp(x, 0.12) * _env(n, .004, .35)
    return x / np.abs(x).max(), int(0.01 * SR)


def chime(seed=4):
    n = int(1.4 * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f, a in ((1318.5, 1), (1975.5, .6), (2637, .35), (3951, .2)):
        x += a * np.sin(2 * np.pi * f * t) * np.exp(-t * (2.2 + f / 2000))
    x *= np.minimum(t / .002, 1)
    return x / np.abs(x).max(), int(0.003 * SR)


def snap(seed=5):
    """tape measure snapping taut: short bright click + rattle"""
    r = np.random.default_rng(seed); n = int(0.25 * SR); t = np.arange(n) / SR
    x = r.standard_normal(n) * _env(n, .0005, .012)
    x += 0.5 * np.sin(2 * np.pi * 2400 * t) * _env(n, .0005, .03)
    x += 0.25 * r.standard_normal(n) * (np.sin(2 * np.pi * 60 * t) > .6) * _env(n, .01, .08)
    return x / np.abs(x).max(), int(0.001 * SR)


def pop(seed=6):
    n = int(0.12 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (900 * np.exp(-t * 40) + 300) * t) * _env(n, .001, .03)
    return x / np.abs(x).max(), 0


def rise(dur=1.4, seed=7):
    """swelling riser into a reveal"""
    n = int(dur * SR); t = np.linspace(0, 1, n)
    x = np.zeros(n)
    for f in (110, 165, 220):
        x += np.sin(2 * np.pi * np.cumsum(f * (1 + t * .8)) / SR)
    x += 0.4 * _lp(np.random.default_rng(seed).standard_normal(n), 0.05 + 0.3 * t)
    x *= t ** 2
    return x / np.abs(x).max(), n - 1


def crowd(dur=1.6, seed=8):
    """distant cheer: band-passed noise with a swell"""
    r = np.random.default_rng(seed); n = int(dur * SR); t = np.linspace(0, 1, n)
    x = _lp(r.standard_normal(n), 0.2) - _lp(r.standard_normal(n), 0.02)
    x *= np.sin(np.pi * t) ** .7 * (1 + 0.3 * np.sin(2 * np.pi * 7 * t))
    return x / np.abs(x).max(), int(n * 0.3)


MAKERS = dict(whoosh=whoosh, hit=hit, boom=boom, sting=sting, chime=chime, snap=snap, pop=pop, rise=rise, crowd=crowd)
GAIN = dict(whoosh=.30, hit=.45, boom=.42, sting=.32, chime=.26, snap=.40, pop=.30, rise=.22, crowd=.20)


def load_audio(path, t0=0.0, dur=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(t0), '-i', path]
    if dur:
        cmd += ['-t', str(dur)]
    cmd += ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.check_output(cmd), np.float32).astype(np.float64)


def mix(vo, events, dur, pack=None):
    """vo: mono float array. events: [(time_of_impact, name)]. pack: optional dict name -> wav path (user SFX)."""
    out = np.zeros(int(dur * SR) + SR)
    out[:len(vo)] += vo[:len(out)]
    for i, (t, name) in enumerate(events):
        if pack and name in pack:
            sig = load_audio(pack[name]); peak = int(np.argmax(np.abs(sig)))
            sig = sig / (np.abs(sig).max() + 1e-9)
        else:
            sig, peak = MAKERS[name](seed=i) if name != 'whoosh' else MAKERS[name](seed=i)
        start = int(t * SR) - peak
        a, b = max(start, 0), min(start + len(sig), len(out))
        if b > a:
            out[a:b] += GAIN.get(name, .3) * sig[a - start:b - start]
    out = out[:int(dur * SR)]
    out /= max(1.0, np.abs(out).max() / 0.95)
    return out


def write_wav(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', path],
                   input=pcm, check=True)
