"""Cut-out rig: parts drawn in character space, rasterised once (2x), cropped, posed per frame."""
import math, os, pickle, hashlib
import numpy as np
from PIL import Image
from .ink import Doc, raster, catmull, _normals, path_d, rng, INK, SKIN, SKIN_D, light_split, mix

CACHE = os.path.join(os.path.dirname(__file__), '..', 'cache')
PAD = 320     # character-space padding around every part canvas
os.makedirs(CACHE, exist_ok=True)


def limb_poly(pts, widths, cap=True):
    C = catmull(pts, 8)
    n = len(C)
    wk = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), widths)
    N = _normals(C)
    L = C + N * (wk / 2)[:, None]; R = C - N * (wk / 2)[:, None]
    if not cap:
        return np.vstack([L, R[::-1]])
    a1 = math.atan2(N[-1, 1], N[-1, 0])
    capE = [C[-1] + wk[-1] / 2 * np.array([math.cos(a1 - u), math.sin(a1 - u)]) for u in np.linspace(0, math.pi, 7)]
    a0 = math.atan2(-N[0, 1], -N[0, 0])
    capS = [C[0] + wk[0] / 2 * np.array([math.cos(a0 - u), math.sin(a0 - u)]) for u in np.linspace(0, math.pi, 7)]
    return np.vstack([L, capE, R[::-1], capS])


def shaded(d, P, color, shadow, seed, ang=-2.3, off=0.0, w=4.0, line=True, jit=0.8, breaks=2):
    """flat fill, hard diagonal shadow split, inked outline"""
    Q = d.fill(P, color, seed, jit)
    if shadow:
        light_split(d, Q, shadow, ang, off, seed + 'sh')
    if line:
        d.outline(Q, w, seed + 'o', breaks)
    return Q


class Part:
    def __init__(self, name, fn, pivot, z=0, derive=None):
        self.name, self.fn, self.pivot, self.z = name, fn, pivot, z
        self.derive = derive     # (source part name, f(img, ox, oy) -> (img, ox, oy)): built from another part's raster


class Character:
    """parts: dict name -> Part. canvas: (W,H) char space."""
    def __init__(self, key, W, H, scale=2.0):
        self.key, self.W, self.H, self.scale = key, W, H, scale
        self.parts = {}
        self._img = {}

    def add(self, name, fn, pivot, z=0, derive=None):
        self.parts[name] = Part(name, fn, pivot, z, derive)

    def image(self, name, lw=1.0):
        """returns (RGBA image, offset_x, offset_y) in char-space units*scale"""
        k = (name, round(lw, 2))
        if k in self._img:
            return self._img[k]
        part = self.parts[name]
        if part.derive:                           # derived parts (back views, split legs) live in memory only
            src, f = part.derive
            self._img[k] = f(*self.image(src, lw))
            return self._img[k]
        from .cachever import CHAR
        fp = os.path.join(CACHE, '%s_%s_%.2f@%s.png' % (self.key, name, lw, CHAR()))   # code-versioned: edits re-render
        meta = fp + '.off'
        if os.path.exists(fp) and os.path.exists(meta):
            im = Image.open(fp); im.load()
            ox, oy = map(int, open(meta).read().split())
        else:
            # brief: each part sits on a canvas padded left and right (and top), so reaching arms and
            # raised props are never clipped at the character's nominal edge
            P = PAD
            d = Doc(self.W + 2 * P, self.H + P, lw)
            d.items.append('<g transform="translate(%d,%d)">' % (P, P))
            self.parts[name].fn(d)
            d.items.append('</g>')
            im = raster(d, self.scale)
            bb = im.getbbox() or (0, 0, 1, 1)
            bb = (max(0, bb[0] - 4), max(0, bb[1] - 4), min(im.width, bb[2] + 4), min(im.height, bb[3] + 4))
            im = im.crop(bb)
            ox, oy = bb[0] - int(P * self.scale), bb[1] - int(P * self.scale)
            im.save(fp); open(meta, 'w').write('%d %d' % (ox, oy))
        self._img[k] = (im, ox, oy)
        return self._img[k]


def clear_cache(prefix):
    for f in os.listdir(CACHE):
        if f.startswith(prefix):
            os.remove(os.path.join(CACHE, f))
