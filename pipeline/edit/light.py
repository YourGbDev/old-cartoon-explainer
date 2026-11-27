"""Flat-tone lighting passes (brief: light is flat tones with hard edges; no gradients on characters).
rim_light: a hard band of light colour on every edge of the actors that faces the light source.
haze: far set layers stepped toward the sky colour (aerial perspective), one flat shift per layer.
Per-set defaults below; a Shot can override with rim=(dir_x, dir_y, (r, g, b), width_px, opacity) / rim=False and
haze=((r, g, b), amount) / haze=False."""
import math
import numpy as np
from PIL import Image

# direction the light comes FROM (screen space, unit-ish), colour, band width px, opacity
RIM = {
    'hall':     ((0.7, -0.7), (255, 236, 176), 16, .8),     # shaft from the upper right
    'field':    ((0.8, -0.6), (255, 232, 170), 16, .8),     # low sun on the right
    'waterloo': ((-0.3, -1.0), (200, 206, 232), 12, .5),    # grey sky light from above
    'bedroom':  ((0.9, -0.45), (255, 176, 168), 14, .75),     # pink moonlight from the window
    'studio':   ((-0.9, -0.45), (255, 228, 170), 16, .8),   # window on the left
    'street':   ((-0.7, -0.7), (255, 236, 190), 14, .7),    # sun over the opposite roofs
}
HAZE = {
    'field':    ((214, 222, 240), .22),
    'waterloo': ((176, 182, 210), .30),
    'street':   ((226, 230, 244), .12),
    'bedroom':  ((70, 80, 150), .14),
}


def rim_light(layer, spec):
    """layer: RGBA actor layer (modified copy returned)"""
    if not spec:
        return layer
    (lx, ly), color, w, op = spec
    a = np.asarray(layer).astype(np.float32)
    alpha = a[..., 3] > 128
    H, W = alpha.shape

    def outside_toward(dx, dy):
        # True where the pixel (x + dx, y + dy) is outside the silhouette
        toward = np.zeros_like(alpha)
        ys = slice(max(0, -dy), H - max(0, dy)); yd = slice(max(0, dy), H - max(0, -dy))
        xs = slice(max(0, -dx), W - max(0, dx)); xd = slice(max(0, dx), W - max(0, -dx))
        toward[ys, xs] = alpha[yd, xd]
        return ~toward

    n = max(abs(lx), abs(ly)) or 1
    dx, dy = int(round(lx / n * w)), int(round(ly / n * w))
    sx = int(round(math.copysign(w, lx))) if abs(lx) > 0.2 else 0          # wrap the whole lit side, not one diagonal
    sy = int(round(math.copysign(w, ly))) if abs(ly) > 0.2 else 0
    rim = alpha & (outside_toward(dx, dy) | (outside_toward(sx, 0) if sx else False) | (outside_toward(0, sy) if sy else False))
    # don't light thin ink lines: only where the pixel itself is a fill (not near-black)
    lum = a[..., :3].mean(-1)
    rim &= lum > 70
    c = np.array(color, np.float32)
    a[rim, :3] = a[rim, :3] * (1 - op) + c * op
    return Image.fromarray(a.astype(np.uint8))


_haze_cache = {}


def hazed(img, depth, spec, tag):
    """flat aerial-perspective shift for a far set layer; strength grows with distance (depth < 0.7 only)"""
    if not spec or depth >= 0.7:
        return img
    color, amt = spec
    amt = amt * min(1.0, (0.7 - depth) / 0.5)
    key = (tag, id(img), color, round(amt, 3))
    if key not in _haze_cache:
        a = np.asarray(img).astype(np.float32)
        a[..., :3] = a[..., :3] * (1 - amt) + np.array(color, np.float32) * amt
        _haze_cache[key] = Image.fromarray(a.astype(np.uint8))
    return _haze_cache[key]
