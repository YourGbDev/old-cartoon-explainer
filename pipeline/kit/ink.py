"""Core ink kit: every line is a filled variable-width polygon. Never SVG stroke."""
import hashlib, io, math
import numpy as np

INK = '#170b08'
FINE = '#4d140a'

# ---------------------------------------------------------------- palette
# Locked palette for "How Napoleon Lost to a Cartoonist"
PAL = dict(
    cobalt='#2d47a6',      # the blue
    skin='#ee8a80',        # warm salmon-pink for the whole cast
    cream='#f1e2bd',       # the pale
    gold='#e6b22e',        # accent 1
    red='#c2352a',         # accent 2
)
def _h2r(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)
def _r2h(c):
    c = np.clip(np.round(c), 0, 255).astype(int); return '#%02x%02x%02x' % tuple(c)
def mix(a, b, t):
    return _r2h(_h2r(a) * (1 - t) + _h2r(b) * t)
VIOLET = '#4a3f9a'   # shadow hue (derived from cobalt + red)
def shade(c, t=0.42):   # blue-violet shadow of a locked colour
    return mix(mix(c, VIOLET, t), PAL['cobalt'], 0.12)
def light(c, t=0.35):
    return mix(c, '#fff4dc', t)

SKIN = PAL['skin']; SKIN_D = '#d6604f'; SKIN_L = '#f8b6a2'   # warm orange shade, as in the reference
BLUSH = mix(SKIN, PAL['red'], 0.38)   # red cheek patches, as in the reference
NOSE = mix(SKIN, '#e0583a', 0.32)   # noses/ears run warmer than the face
LILAC = '#d8cdee'            # eye whites (cream pushed into the shadow hue)
COBALT = PAL['cobalt']; COBALT_D = '#1d2f78'; COBALT_L = '#5a77cf'
CREAM = PAL['cream']; CREAM_D = shade(CREAM, 0.38)
GOLD = PAL['gold']; GOLD_D = mix(GOLD, '#8a3d1c', 0.45)
RED = PAL['red']; RED_D = mix(RED, VIOLET, 0.45)
WOOD = mix(GOLD, RED, 0.45); WOOD = mix(WOOD, INK, 0.18); WOOD_D = shade(WOOD, 0.5)
MOUTH = '#3a0e0c'; TONGUE = '#d9535a'; GUM = '#e2666e'; TOOTH = '#f6ecd0'


# ---------------------------------------------------------------- rng
def rng(name):
    """Fixed seed per body part, so the part redraws identically every frame."""
    return np.random.default_rng(int(hashlib.md5(str(name).encode()).hexdigest()[:12], 16))


# ---------------------------------------------------------------- geometry
def catmull(pts, n=10, closed=False):
    P = np.asarray(pts, float)
    if len(P) < 2:
        return P
    if len(P) == 2:
        t = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - t) + P[1] * t
    if closed:
        P = np.vstack([P[-1], P, P[0], P[1]])
    else:
        P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        seg = max(2, int(n * max(1.0, np.linalg.norm(p2 - p1) / 12)))
        t = np.linspace(0, 1, seg, endpoint=False)[:, None]
        t2, t3 = t * t, t * t * t
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-2][None])
    return np.vstack(out)


def smooth_noise(n, r, knots=6):
    k = r.uniform(-1, 1, knots + 3)
    x = np.linspace(0, knots, n)
    i = np.floor(x).astype(int); f = x - i
    f = f * f * (3 - 2 * f)
    return k[i] * (1 - f) + k[i + 1] * f


def _normals(D, closed=False):
    if closed:
        T = np.roll(D, -1, 0) - np.roll(D, 1, 0)
    else:
        T = np.gradient(D, axis=0)
    L = np.linalg.norm(T, axis=1, keepdims=True); L[L == 0] = 1
    T = T / L
    return np.stack([-T[:, 1], T[:, 0]], 1)


def _fmt(P):
    return ' '.join('%.1f,%.1f' % (x, y) for x, y in P)


def path_d(P, closed=True):
    P = np.asarray(P)
    return 'M' + _fmt(P[:1]) + ' L' + _fmt(P[1:]) + (' Z' if closed else '')


# ---------------------------------------------------------------- the ink function
def stroke_poly(pts, w, r, taper=(0.3, 0.3), press=0.3, wob=0.5, closed=False, smooth=True, minw=0.08):
    """Point list -> filled variable-width polygon (Catmull-Rom, pressure, tapered points, wobble)."""
    D = catmull(pts, 6, closed) if smooth else np.asarray(pts, float)
    if len(D) < 2:
        return None
    n = len(D)
    seg = np.linalg.norm(np.diff(D, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)]); total = max(s[-1], 1e-6)
    t = s / total
    N = _normals(D, closed)
    knots = max(3, int(total / 60))
    # wobble: the line drifts a little off the drawn path
    D = D + N * (smooth_noise(n, r, knots) * wob)[:, None]
    width = w * (1 + press * smooth_noise(n, r, max(2, knots // 2 + 1)))
    if not closed:
        ta, tb = taper
        env = np.ones(n)
        if ta > 0: env = np.minimum(env, np.clip(t / ta, 0, 1) ** 0.65)
        if tb > 0: env = np.minimum(env, np.clip((1 - t) / tb, 0, 1) ** 0.65)
        width = width * np.maximum(env, minw if ta == 0 and tb == 0 else 0)
    hw = np.maximum(width, 0) / 2
    L = D + N * hw[:, None]; R = D - N * hw[:, None]
    if closed:
        return path_d(L) + ' ' + path_d(R[::-1])
    return path_d(np.vstack([L, R[::-1]]))


def densify(pts, step=10.0, closed=True):
    P = np.asarray(pts, float)
    Q = np.vstack([P, P[:1]]) if closed else P
    out = []
    for a, b in zip(Q[:-1], Q[1:]):
        k = max(1, int(np.linalg.norm(b - a) / step))
        t = np.linspace(0, 1, k, endpoint=False)[:, None]
        out.append(a * (1 - t) + b * t)
    return np.vstack(out)


def jitter_closed(pts, r, amt=1.2, n=8):
    if len(pts) <= 4:      # hard-cornered shapes stay hard-cornered (hand-cut edges, sharp corners)
        D = densify(pts, 10)
        N = _normals(D, True)
        return D + N * (smooth_noise(len(D), r, max(4, int(len(D) / 14))) * amt * 0.8)[:, None]
    D = catmull(pts, n, closed=True)
    N = _normals(D, True)
    k = max(4, int(len(D) / 14))
    return D + N * (smooth_noise(len(D), r, k) * amt)[:, None]


# ---------------------------------------------------------------- SVG doc
class Doc:
    def __init__(self, w, h, lw=1.0):
        self.w, self.h = w, h
        self.items = []
        self.defs = []
        self.lw = lw           # global line-width multiplier
        self._clip = 0

    # raw
    def path(self, d, fill, op=1.0, rule='nonzero', clip=None):
        if d is None: return
        a = ' fill-opacity="%.2f"' % op if op < 1 else ''
        c = ' clip-path="url(#%s)"' % clip if clip else ''
        self.items.append('<path d="%s" fill="%s"%s fill-rule="%s"%s/>' % (d, fill, a, rule, c))

    def group(self, inner_items, clip=None, op=1.0):
        c = ' clip-path="url(#%s)"' % clip if clip else ''
        a = ' opacity="%.2f"' % op if op < 1 else ''
        self.items.append('<g%s%s>' % (c, a) + ''.join(inner_items) + '</g>')

    def clip(self, P):
        self._clip += 1; cid = 'c%d' % self._clip
        self.defs.append('<clipPath id="%s"><path d="%s"/></clipPath>' % (cid, path_d(P)))
        return cid

    def begin(self):   # capture subsequent items
        mark = len(self.items); return mark

    def end_group(self, mark, clip=None, op=1.0):
        inner = self.items[mark:]; del self.items[mark:]
        self.group(inner, clip, op)

    def svg(self, scale=2.0):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
                % (self.w * scale, self.h * scale, self.w, self.h)
                + '<defs>' + ''.join(self.defs) + '</defs>' + ''.join(self.items) + '</svg>')

    # ---- drawing primitives
    def ink(self, pts, w=4.0, seed='x', color=INK, op=1.0, taper=(0.3, 0.3), press=0.3, wob=0.5,
            closed=False, clip=None):
        r = seed if isinstance(seed, np.random.Generator) else rng(seed)
        d = stroke_poly(pts, w * self.lw, r, taper, press, wob * self.lw ** 0.5, closed)
        self.path(d, color, op, clip=clip)

    def fine(self, pts, w=2.0, seed='f', **k):
        """finest strokes: dark red, slightly see-through"""
        self.ink(pts, w, seed, color=FINE, op=0.72, **k)

    def fill(self, pts, color, seed='s', jit=1.0, op=1.0, clip=None, smooth=True):
        r = rng(seed)
        P = jitter_closed(pts, r, jit) if smooth else np.asarray(pts, float)
        self.path(path_d(P), color, op, clip=clip)
        return P

    def shape(self, pts, color, seed='s', w=4.0, jit=1.0, line=True, breaks=2, clip=None, op=1.0):
        """flat fill + hand-inked outline drawn as a few overlapping tapered strokes"""
        P = self.fill(pts, color, seed, jit, op, clip)
        if line:
            self.outline(P, w, seed + 'o', breaks, clip=clip)
        return P

    def outline(self, P, w=4.0, seed='o', breaks=2, clip=None, color=INK):
        r = rng(seed)
        n = len(P)
        if breaks <= 1:
            self.ink(P, w, r, color=color, closed=True, press=0.35, clip=clip); return
        start = r.integers(0, n)
        cuts = np.sort((start + np.linspace(0, n, breaks, endpoint=False).astype(int)
                        + r.integers(-n // (breaks * 4) - 1, n // (breaks * 4) + 1, breaks)) % n)
        Pc = np.vstack([P, P])
        for i in range(breaks):
            a = cuts[i]; b = cuts[(i + 1) % breaks]
            if b <= a: b += n
            ov = max(2, int(n * 0.03))
            seg = Pc[a: min(b + ov, a + n) + 1]
            if len(seg) > 2:
                self.ink(seg[::2] if len(seg) > 40 else seg, w, r, color=color, taper=(0.12, 0.12),
                         press=0.35, clip=clip)


# ---------------------------------------------------------------- textures
def point_in_poly(x, y, P):
    P = np.asarray(P); xs, ys = P[:, 0], P[:, 1]
    j = np.roll(np.arange(len(P)), 1)
    x = np.atleast_1d(x)[:, None]; y = np.atleast_1d(y)[:, None]
    cond = ((ys > y) != (ys[j] > y)) & (x < (xs[j] - xs) * (y - ys) / (ys[j] - ys + 1e-9) + xs)
    return np.count_nonzero(cond, axis=1) % 2 == 1


def scatter(P, count, r, margin=0):
    P = np.asarray(P); x0, y0 = P.min(0); x1, y1 = P.max(0)
    pts = np.stack([r.uniform(x0, x1, count * 3), r.uniform(y0, y1, count * 3)], 1)
    ok = point_in_poly(pts[:, 0], pts[:, 1], P)
    return pts[ok][:count]


def ticks(doc, P, count, length=7, angle=None, seed='t', w=1.8, color=INK, op=1.0, spread=0.5, clip=None):
    """short ticks scattered inside polygon P"""
    r = rng(seed)
    for (x, y) in scatter(P, count, r):
        a = (r.uniform(0, math.pi) if angle is None else angle + r.uniform(-spread, spread))
        L = length * r.uniform(0.6, 1.25)
        dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
        doc.ink([(x - dx, y - dy), (x + dx, y + dy)], w, r, color=color, op=op, taper=(0.35, 0.45),
                wob=0.2, clip=clip)


def dots(doc, P, count, size=1.6, seed='d', color=INK, op=1.0, clip=None):
    r = rng(seed)
    for (x, y) in scatter(P, count, r):
        s = size * r.uniform(0.6, 1.3)
        ang = np.linspace(0, 2 * math.pi, 7, endpoint=False)
        Q = np.stack([x + np.cos(ang) * s * r.uniform(.7, 1.2, 7), y + np.sin(ang) * s * r.uniform(.7, 1.2, 7)], 1)
        doc.path(path_d(Q), color, op, clip=clip)


def dash_rows(doc, P, spacing=9, dash=6, gap=5, angle=0.0, seed='dr', w=1.7, color=INK, op=1.0, tilt=0.5):
    """rows of small dashes (fur, wool, knit) clipped to P"""
    r = rng(seed)
    P = np.asarray(P); c = P.mean(0); R = np.linalg.norm(P - c, axis=1).max() + 10
    ca, sa = math.cos(angle), math.sin(angle)
    cid = doc.clip(P)
    mark = doc.begin()
    v = -R
    while v < R:
        u = -R + r.uniform(0, dash + gap)
        while u < R:
            x = c[0] + u * ca - v * sa; y = c[1] + u * sa + v * ca
            if point_in_poly(x, y, P)[0]:
                L = dash * r.uniform(0.7, 1.2)
                ta = angle + tilt + r.uniform(-0.2, 0.2)
                doc.ink([(x, y), (x + math.cos(ta) * L, y + math.sin(ta) * L)], w, r, color=color, op=op,
                        taper=(0.3, 0.5), wob=0.15)
            u += dash + gap * r.uniform(0.7, 1.4)
        v += spacing
    doc.end_group(mark, clip=cid)


def bristles(doc, P, count, length=5, seed='b', w=1.5, color=INK, angle=math.pi / 2, spread=0.6):
    ticks(doc, P, count, length, angle, seed, w, color, spread=spread)


def barbed_edge(base_pts, depth=10, n_barbs=12, r=None, inward=1):
    """turn a polyline into a jagged barbed edge (facial hair, fur, flames)."""
    D = catmull(base_pts, 6)
    N = _normals(D)
    idx = np.linspace(0, len(D) - 1, n_barbs * 2 + 1).astype(int)
    out = []
    for k, i in enumerate(idx):
        d = depth * (r.uniform(0.6, 1.3) if r is not None else 1) if k % 2 else 0
        out.append(D[i] + N[i] * d * inward)
    return np.array(out)


def cracks(doc, start, angle, length, seed='cr', depth=3, w=2.2):
    r = rng(seed)

    def go(p, a, L, d, ww):
        pts = [p]
        steps = max(2, int(L / 10))
        for _ in range(steps):
            a += r.uniform(-0.5, 0.5)
            p = (p[0] + math.cos(a) * L / steps, p[1] + math.sin(a) * L / steps)
            pts.append(p)
        doc.ink(pts, ww, r, taper=(0.1, 0.9), wob=0.3)
        if d > 0:
            for _ in range(r.integers(1, 3)):
                k = r.integers(1, len(pts))
                go(pts[k], a + r.choice([-1, 1]) * r.uniform(0.5, 1.1), L * r.uniform(0.35, 0.6), d - 1, ww * 0.7)
    go(start, angle, length, depth, w)


def masonry(doc, x0, y0, x1, y1, course=26, brick=58, seed='m', w=2.0, color=INK, op=0.85, broken=0.35):
    """broken course lines + brick joints, never a full grid"""
    r = rng(seed)
    y = y0 + course
    row = 0
    while y < y1:
        x = x0
        while x < x1:
            L = r.uniform(brick * 1.2, brick * 4)
            if r.random() > broken:
                doc.ink([(x, y + r.uniform(-1, 1)), (min(x + L, x1), y + r.uniform(-1.5, 1.5))], w, r, color=color,
                        op=op, taper=(0.15, 0.2), wob=0.6)
            x += L + r.uniform(8, 40)
        xx = x0 + (row % 2) * brick / 2 + r.uniform(0, 10)
        while xx < x1:
            if r.random() > broken + 0.15:
                doc.ink([(xx, y - course + 3), (xx + r.uniform(-1, 1), y - 3)], w * 0.85, r, color=color, op=op,
                        taper=(0.2, 0.2), wob=0.2)
            xx += brick * r.uniform(0.9, 1.1)
        y += course; row += 1


def wood_grain(doc, P, seed='wg', count=30, length=16, vertical=True, w=1.6, color=INK, op=0.75):
    a = math.pi / 2 if vertical else 0
    ticks(doc, P, count, length, a, seed, w, color, op, spread=0.08)


def planks(doc, x0, y0, x1, y1, n, vertical=False, seed='pl', w=2.4):
    r = rng(seed)
    for i in range(1, n):
        if vertical:
            x = x0 + (x1 - x0) * i / n + r.uniform(-3, 3)
            doc.ink([(x, y0), (x + r.uniform(-2, 2), y1)], w, r, taper=(0.05, 0.05))
        else:
            y = y0 + (y1 - y0) * i / n + r.uniform(-3, 3)
            doc.ink([(x0, y), (x1, y + r.uniform(-2, 2))], w, r, taper=(0.05, 0.05))


def scroll_motif(doc, cx, cy, s, seed='sc', color=INK, w=1.8, op=0.9):
    """brocade scroll: two mirrored spirals with a leaf"""
    r = rng(seed)
    for sgn in (-1, 1):
        th = np.linspace(0, 3.6 * math.pi, 40)
        rad = s * (1 - th / (4.2 * math.pi))
        pts = np.stack([cx + sgn * (s * 0.6 - np.cos(th) * rad * 0.5), cy - np.sin(th) * rad * 0.5], 1)
        doc.ink(pts, w, r, color=color, op=op, taper=(0.1, 0.6), wob=0.2)
    doc.ink([(cx, cy + s * 0.2), (cx, cy - s * 0.7)], w, r, color=color, op=op, taper=(0.1, 0.8))


def medallion(doc, cx, cy, s, fill, seed='md', w=1.8):
    r = rng(seed)
    ang = np.linspace(0, 2 * math.pi, 9)[:-1]
    for a in ang:
        p = [(cx, cy), (cx + math.cos(a - .3) * s * .6, cy + math.sin(a - .3) * s * .6),
             (cx + math.cos(a) * s, cy + math.sin(a) * s), (cx + math.cos(a + .3) * s * .6, cy + math.sin(a + .3) * s * .6)]
        doc.shape(p, fill, seed + str(a), w * 0.8, jit=0.4, breaks=1)
    circ = [(cx + math.cos(a) * s * .32, cy + math.sin(a) * s * .32) for a in np.linspace(0, 2 * math.pi, 10)[:-1]]
    doc.shape(circ, GOLD, seed + 'c', w * 0.8, jit=0.3, breaks=1)


def plaid(doc, P, base, c1, c2, step=26, seed='pd', w=3.0, angle=0.0):
    """real plaid: two crossing band sets + fine pinstripes, clipped to P"""
    r = rng(seed)
    cid = doc.clip(P)
    P = np.asarray(P); x0, y0 = P.min(0) - 40; x1, y1 = P.max(0) + 40
    mark = doc.begin()
    doc.path(path_d(P), base)
    x = x0
    while x < x1:
        doc.ink([(x, y0), (x + r.uniform(-4, 4), y1)], w * 2.2, r, color=c1, op=0.55, taper=(0, 0), wob=1.5)
        doc.ink([(x + step * .45, y0), (x + step * .45, y1)], w * 0.6, r, color=c2, op=0.8, taper=(0, 0), wob=1)
        x += step * r.uniform(0.9, 1.1)
    y = y0
    while y < y1:
        doc.ink([(x0, y), (x1, y + r.uniform(-4, 4))], w * 2.2, r, color=c1, op=0.55, taper=(0, 0), wob=1.5)
        doc.ink([(x0, y + step * .45), (x1, y + step * .45)], w * 0.6, r, color=c2, op=0.8, taper=(0, 0), wob=1)
        y += step * r.uniform(0.9, 1.1)
    doc.end_group(mark, clip=cid)


def light_split(doc, P, color, angle, offset, seed='ls', op=1.0):
    """hard diagonal shadow over polygon P: everything on one side of a line gets `color`."""
    P = np.asarray(P); c = P.mean(0); R = np.linalg.norm(P - c, axis=1).max() * 2 + 50
    ca, sa = math.cos(angle), math.sin(angle)
    o = c + np.array([-sa, ca]) * offset
    Q = [o + np.array([ca, sa]) * R, o + np.array([ca, sa]) * R + np.array([-sa, ca]) * R,
         o - np.array([ca, sa]) * R + np.array([-sa, ca]) * R, o - np.array([ca, sa]) * R]
    cid = doc.clip(P)
    doc.path(path_d(Q), color, op, clip=cid)


def sparkle(doc, x, y, s, seed='sp', color='#fffbe8'):
    pts = []
    for i in range(8):
        a = i * math.pi / 4
        rr = s if i % 2 == 0 else s * 0.22
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    doc.path(path_d(pts), color)


def ellipse_pts(cx, cy, rx, ry, n=24, rot=0.0):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x = np.cos(a) * rx; y = np.sin(a) * ry
    cr, sr = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * cr - y * sr, cy + x * sr + y * cr], 1)


# ---------------------------------------------------------------- raster
def raster(doc, scale=2.0):
    import resvg_py
    from PIL import Image
    b = resvg_py.svg_to_bytes(svg_string=doc.svg(scale))
    return Image.open(io.BytesIO(bytes(b))).convert('RGBA')
