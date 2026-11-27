"""Derived views built from a character's existing rasters (so every character gets them for free):
  back_head  : the head from behind: hair colour fills the face, the hat (large dark areas) is kept, ink rim
  back_body  : the body from behind: colours simplified to the main tones (buttons/lapels vanish), a back seam
  split_legs : the body split at the hips into upper body + left leg + right leg, for the walk cycle"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK = (23, 11, 8)
BACK_HAIR = {           # per character key; 'bald' = skin back of the head with a dark fringe low down
    'nap': (36, 24, 20), 'boney': (36, 24, 20), 'gil': (226, 214, 190), 'doc': 'bald', 'gren': (36, 24, 20),
    'wom': (150, 96, 60), 'gent': (90, 60, 40), 'mar': (60, 40, 30),
}
SKIN = (238, 138, 128)


def _edge(alpha, w):
    m = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(w))
    return alpha & ~(np.asarray(m) > 127)


def _open(mask, w):
    im = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(w)).filter(ImageFilter.MaxFilter(w))
    return np.asarray(im) > 127


def back_head(key):
    hair = BACK_HAIR.get(key, (58, 36, 24))

    def f(img, ox, oy):
        a = np.asarray(img).astype(np.int16)
        alpha = a[..., 3] > 60
        lum = a[..., :3].mean(-1)
        ys0 = np.nonzero(alpha.any(1))[0]
        upper = np.zeros_like(alpha)
        if len(ys0):                                          # hats live in the top half; moustaches/beards don't count
            upper[: ys0.min() + int((ys0.max() - ys0.min()) * 0.5)] = True
        hat = _open(alpha & (lum < 75) & upper, 11)          # big dark fills = hat / bearskin; thin ink lines drop out
        # light hats too (bonnets, top-hat bands): any big non-skin area in the top 40% of the head
        rgb = a[..., :3]
        skinish = (np.abs(rgb - np.array(SKIN)).sum(-1) < 120) | ((rgb[..., 0] > 170) & (rgb[..., 1] < 150))
        top = np.zeros_like(alpha)
        ys_ = np.nonzero(alpha.any(1))[0]
        if len(ys_):
            top[: ys_.min() + int((ys_.max() - ys_.min()) * 0.4)] = True
        hat |= _open(alpha & ~skinish & (lum > 75) & top, 15)
        out = np.zeros_like(a)
        H, W = alpha.shape
        if hair == 'bald':
            # the moustache wings stick out past the skull: from behind, keep only the skull's width
            ys_ = np.nonzero(alpha.any(1))[0]
            ref = ys_.min() + int((ys_.max() - ys_.min()) * 0.3)
            xs_ = np.nonzero(alpha[ref])[0]
            if len(xs_):
                pad = int((xs_.max() - xs_.min()) * 0.06)
                low = np.zeros_like(alpha); low[ref:] = True
                outside = np.zeros_like(alpha); outside[:, :max(0, xs_.min() - pad)] = True; outside[:, xs_.max() + pad:] = True
                alpha = alpha & ~(low & outside)
            out[alpha] = SKIN + (255,)
            ys = np.nonzero(alpha.any(1))[0]
            y0 = ys.min() + int((ys.max() - ys.min()) * 0.42)            # fringe at ear height
            band = alpha.copy(); band[:y0] = False; band[ys.min() + int((ys.max() - ys.min()) * 0.6):] = False
            # horseshoe fringe: hair only near the left and right edges of each row, bald in the middle
            for y in np.nonzero(band.any(1))[0]:
                xs_r = np.nonzero(band[y])[0]
                wdt = xs_r.max() - xs_r.min()
                mid = (xs_r > xs_r.min() + wdt * 0.2) & (xs_r < xs_r.max() - wdt * 0.2)
                band[y, xs_r[mid]] = False
            out[band] = (40, 28, 22, 255)
            band_rows = band
        else:
            out[alpha] = tuple(hair) + (255,)
        out[hat] = a[hat]
        im = Image.fromarray(out.astype(np.uint8))
        d = ImageDraw.Draw(im)
        r = np.random.default_rng(len(key))
        ys, xs = np.nonzero(alpha & ~hat)
        if len(xs):
            dark = tuple(max(0, c - 40) for c in (hair if hair != 'bald' else (40, 28, 22)))
            for i in r.choice(len(xs), min(220, len(xs)), replace=False):  # hair ticks
                x, y = xs[i], ys[i]
                d.line([(x, y), (x + r.integers(-3, 4), y + r.integers(6, 14))], fill=dark + (255,), width=2)
        rim = _edge(alpha, 7)
        o = np.asarray(im).copy()
        o[rim] = INK + (255,)
        o[~alpha] = 0
        return Image.fromarray(o.astype(np.uint8)), ox, oy
    return f


def back_body():
    """from behind: everything above the hips becomes the coat colour (the front of a waistcoat, buttons and lapels
    disappear), a back seam, legs keep their colours (simplified)"""
    def f(img, ox, oy):
        a = np.asarray(img)
        alpha = a[..., 3] > 60
        rgb = a[..., :3].astype(np.int16)
        H = alpha.shape[0]
        hips = find_hips(img, 0, 0, 1)
        hip_row = int(hips[0]) if hips else int(H * 0.68)      # legs too close to detect: assume hips at ~2/3
        up = alpha.copy(); up[hip_row:] = False
        lum = rgb.mean(-1)
        cand = up & (lum > 60) & (lum < 200) & ~((rgb[..., 0] > 200) & (rgb[..., 1] < 160) & (rgb[..., 2] < 150))
        if cand.sum() < 50:
            cand = up
        cols, counts = np.unique((rgb[cand] // 16) * 16 + 8, axis=0, return_counts=True)
        coat = cols[np.argmax(counts)] if len(cols) else np.array([60, 70, 150])
        q = np.asarray(Image.fromarray(a[..., :3]).quantize(colors=5, method=Image.Quantize.MEDIANCUT).convert('RGB')).copy()
        out = np.zeros_like(a)
        out[..., :3] = q
        out[up, :3] = coat
        out[..., 3] = np.where(alpha, 255, 0)
        im = Image.fromarray(out)
        d = ImageDraw.Draw(im)
        ys, xs = np.nonzero(up)
        if len(xs):
            cx = int(np.median(xs)); y0, y1 = ys.min(), ys.max()
            d.line([(cx, y0 + 10), (cx + 2, y1)], fill=INK + (255,), width=4)                   # back seam
            d.line([(cx - 60, y1 - 6), (cx + 60, y1 - 6)], fill=tuple(max(0, c - 50) for c in coat) + (255,), width=6)   # hem
        o = np.asarray(im).copy()
        o[_edge(alpha, 7)] = INK + (255,)
        o[~alpha] = 0
        return Image.fromarray(o.astype(np.uint8)), ox, oy
    return f


# ------------------------------------------------------------------ walk: split the body at the hips
def find_hips(img, ox, oy, scale):
    """char-space (hip_y, left_leg_x, right_leg_x, split_x) or None if the legs never separate (long dress)"""
    alpha = np.asarray(img.getchannel('A')) > 60
    H, W = alpha.shape
    minw = max(12, int(W * 0.06))                     # a leg is a real width, not a sliver of outline
    hip, rows = None, 0
    for y in range(H - 1, int(H * 0.35), -1):
        xs = np.nonzero(alpha[y])[0]
        if len(xs) == 0:
            continue
        runs = [r for r in np.split(xs, np.nonzero(np.diff(xs) > 6)[0] + 1) if len(r) >= minw]
        if len(runs) >= 2:
            hip = (y, runs); rows += 1
        elif hip is not None and y < hip[0] - 3:
            break
    if hip is None or rows < H * 0.06:              # legs must stay apart over a real height
        return None
    y, runs = hip
    runs = sorted(runs, key=len, reverse=True)[:2]
    runs.sort(key=lambda r: r[0])
    lx, rx = runs[0].mean(), runs[1].mean()
    split = (runs[0][-1] + runs[1][0]) / 2
    return ((oy + y) / scale, (ox + lx) / scale, (ox + rx) / scale, (ox + split) / scale)


def split_part(which, hips, scale, overlap=14):
    """which: 'up' | 'legL' | 'legR'"""
    hip_y, lx, rx, sx = hips

    def f(img, ox, oy):
        a = np.asarray(img).copy()
        yy = int(hip_y * scale - oy); xs = int(sx * scale - ox)
        if which == 'up':
            a[yy:, :, 3] = 0
        else:
            a[:max(0, yy - overlap), :, 3] = 0
            if which == 'legL':
                a[:, xs:, 3] = 0
            else:
                a[:, :xs, 3] = 0
        im = Image.fromarray(a)
        bb = im.getbbox() or (0, 0, 1, 1)
        return im.crop(bb), ox + bb[0], oy + bb[1]
    return f
