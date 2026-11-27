"""Old-cartoon finish applied to the whole composed frame (captions go on after)."""
import numpy as np
from PIL import Image, ImageFilter

_cache = {}


def _noise_tex(h, w, cell, seed):
    key = (h, w, cell, seed)
    if key not in _cache:
        r = np.random.default_rng(seed)
        small = r.standard_normal((h // cell + 3, w // cell + 3)).astype(np.float32)
        im = Image.fromarray(small).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
        _cache[key] = np.asarray(im)
    return _cache[key]


def _vignette(h, w):
    key = ('v', h, w)
    if key not in _cache:
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        d = ((x - w / 2) / (w / 2)) ** 2 * 0.8 + ((y - h / 2) / (h / 2)) ** 2 * 0.6
        _cache[key] = (1 - 0.2 * np.clip(d, 0, 1.6) ** 1.4)[..., None]
    return _cache[key]


def old_cartoon(img, t=0.0, seed=7, grain=True):
    """img: PIL RGB. t: seconds (for slow mottling drift and grain)."""
    # 1. soften ink ~1px, then unsharp (r5, 60%) for the faint pale rim around strokes
    im = img.filter(ImageFilter.GaussianBlur(0.8))
    im = im.filter(ImageFilter.UnsharpMask(radius=5, percent=60, threshold=0))
    a = np.asarray(im).astype(np.float32) / 255.0
    h, w = a.shape[:2]

    # 2. slow, slight mottling of flat fills (low-freq luminance wobble)
    tex = _noise_tex(h, w, 90, seed)
    ox = int(30 + 20 * np.sin(t * 0.21)); oy = int(30 + 20 * np.cos(t * 0.17))
    m = tex[oy:oy + h, ox:ox + w] if tex.shape[0] >= oy + h and tex.shape[1] >= ox + w else tex[:h, :w]
    a = a * (1 + 0.028 * m[..., None])

    # 3. colour channels blurred more than brightness, shifted 2px off-register
    Y = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    Cb = a[..., 2] - Y; Cr = a[..., 0] - Y
    def blur(ch, rad):
        lo, hi = ch.min(), ch.max()
        u8 = Image.fromarray(np.clip((ch - lo) / (hi - lo + 1e-6) * 255, 0, 255).astype(np.uint8))
        return np.asarray(u8.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32) / 255 * (hi - lo) + lo
    Cb = np.roll(blur(Cb, 2.2), 2, axis=1)
    Cr = np.roll(blur(Cr, 2.2), -2, axis=1)
    R = Y + Cr; B = Y + Cb
    G = (Y - 0.299 * R - 0.114 * B) / 0.587
    a = np.stack([R, G, B], -1)

    # 4. gentle bloom
    bright = np.clip((a - 0.72) / 0.28, 0, 1)
    bim = Image.fromarray((bright * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
    a = a + np.asarray(bim).astype(np.float32) / 255 * 0.09

    # 5. warm tone, blacks lifted to deep brown
    a = a * np.array([1.03, 1.0, 0.95], np.float32)
    lift = np.array([30, 16, 11], np.float32) / 255
    a = lift + a * (1 - lift)

    # 6. light vignette
    a = a * _vignette(h, w)

    # 7. fine grain, brightness only
    if grain:
        g = np.random.default_rng(int(t * 1000) + seed).standard_normal((h, w)).astype(np.float32)
        a = a + (g * 0.018)[..., None]
    return Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
