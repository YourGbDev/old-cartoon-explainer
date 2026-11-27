"""Background life (brief: something always moves behind the action). Each maker returns fn(frame, t, M),
where M maps world px -> output px. Drawn flat, in the same ink and palette."""
import math
import numpy as np
from PIL import Image, ImageDraw

INK = (23, 11, 8)
CREAM = (241, 226, 189)


def _pt(M, x, y):
    v = M @ np.array([x, y, 1.0])
    return v[0], v[1]


def _scale(M):
    return math.sqrt(abs(np.linalg.det(M[:2, :2])))


def _overlay(frame, draw_fn):
    ov = Image.new('RGBA', frame.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(ov))
    frame.alpha_composite(ov)


def motes(box, n=40, seed=1, color=(255, 240, 200), alpha=150):
    """dust drifting in a light shaft. box = world (x0, y0, x1, y1)"""
    r = np.random.default_rng(seed)
    P = r.uniform(0, 1, (n, 2)); V = r.uniform(-1, 1, (n, 2)) * [0.012, 0.02]; S_ = r.uniform(2, 5, n); ph = r.uniform(0, 6, n)
    x0, y0, x1, y1 = box

    def fn(frame, t, M):
        s = _scale(M)

        def d(dr):
            for i in range(n):
                u = (P[i] + V[i] * t + 0.01 * np.array([math.sin(t * .7 + ph[i]), math.cos(t * .5 + ph[i])])) % 1
                x, y = _pt(M, x0 + (x1 - x0) * u[0], y0 + (y1 - y0) * u[1])
                rr = S_[i] * s
                a = int(alpha * (0.5 + 0.5 * math.sin(t * 2 + ph[i])))
                dr.ellipse([x - rr, y - rr, x + rr, y + rr], fill=color + (a,))
        _overlay(frame, d)
    return fn


def birds(n=5, y=(500, 900), seed=2, speed=170, size=26):
    """small inked 'v' birds crossing the sky, wings flapping"""
    r = np.random.default_rng(seed)
    X = r.uniform(-400, 2400, n); Y = r.uniform(*y, n); ph = r.uniform(0, 6, n); sp = r.uniform(.7, 1.3, n)

    def fn(frame, t, M):
        s = _scale(M)

        def d(dr):
            for i in range(n):
                x = (X[i] + speed * sp[i] * t) % 2800 - 400
                yy = Y[i] + 20 * math.sin(t * 1.3 + ph[i])
                cx, cy = _pt(M, x, yy)
                w = size * s; f = math.sin(t * 9 + ph[i]) * 0.6
                pts = [(cx - w, cy - w * (0.2 + f)), (cx - w * .3, cy), (cx, cy + w * .1), (cx + w * .3, cy), (cx + w, cy - w * (0.2 + f))]
                dr.line(pts, fill=INK + (255,), width=max(2, int(4 * s)), joint='curve')
        _overlay(frame, d)
    return fn


def smoke(x, y, seed=3, n=7, color=(214, 204, 222), rise=90, life=3.2, size=60):
    """puffs rising and swelling from (x, y) world, flat fill + ink rim"""
    r = np.random.default_rng(seed)
    off = r.uniform(0, life, n); dx = r.uniform(-30, 30, n)

    def fn(frame, t, M):
        s = _scale(M)

        def d(dr):
            for i in range(n):
                a = ((t + off[i]) % life) / life
                px = x + dx[i] + 60 * a * math.sin(i)
                py = y - rise * life * a
                cx, cy = _pt(M, px, py)
                rr = (size * (0.4 + 1.4 * a)) * s
                al = int(230 * (1 - a) ** 1.3)
                dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=color + (al,), outline=INK + (int(al * .8),),
                           width=max(2, int(4 * s)))
        _overlay(frame, d)
    return fn


def embers(x, y, w=200, seed=4, n=18):
    r = np.random.default_rng(seed)
    off = r.uniform(0, 2, n); ox = r.uniform(-w / 2, w / 2, n)

    def fn(frame, t, M):
        s = _scale(M)

        def d(dr):
            for i in range(n):
                a = ((t + off[i]) % 2) / 2
                cx, cy = _pt(M, x + ox[i] + 40 * math.sin(t * 3 + i), y - 400 * a)
                rr = 4 * s
                dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 200, 90, int(255 * (1 - a))))
        _overlay(frame, d)
    return fn


def sea(box, n=60, seed=5, color=(247, 233, 208)):
    """moonlit glints drifting on water: short pale dashes"""
    r = np.random.default_rng(seed)
    P = r.uniform(0, 1, (n, 2)); ph = r.uniform(0, 6, n)
    x0, y0, x1, y1 = box

    def fn(frame, t, M):
        s = _scale(M)

        def d(dr):
            for i in range(n):
                u = (P[i, 0] + 0.01 * t) % 1
                x, y = _pt(M, x0 + (x1 - x0) * u, y0 + (y1 - y0) * P[i, 1])
                L = (14 + 16 * P[i, 1]) * s * (0.6 + 0.4 * math.sin(t * 2.2 + ph[i]))
                a = int(200 * (0.5 + 0.5 * math.sin(t * 2.2 + ph[i])))
                dr.line([(x - L, y), (x + L, y)], fill=color + (a,), width=max(2, int(3 * s)))
        _overlay(frame, d)
    return fn


def flicker(x, y, r=120, seed=6, color=(255, 217, 138)):
    """candle / lamp glow pulsing"""
    def fn(frame, t, M):
        s = _scale(M)
        cx, cy = _pt(M, x, y)
        k = 0.75 + 0.15 * math.sin(t * 13 + seed) + 0.1 * math.sin(t * 29)

        def d(dr):
            for m, a in ((1.0, 40), (0.6, 50), (0.35, 70)):
                rr = r * m * k * s
                dr.ellipse([cx - rr, cy - rr * 1.15, cx + rr, cy + rr * 1.15], fill=color + (a,))
        _overlay(frame, d)
    return fn


def flags(points, seed=7, colors=((194, 53, 42), (241, 226, 189))):
    """little pennants rippling on poles at world points"""
    def fn(frame, t, M):
        s = _scale(M)

        def d(dr):
            for i, (x, y) in enumerate(points):
                cx, cy = _pt(M, x, y)
                L = 46 * s
                w1 = math.sin(t * 6 + i) * 8 * s
                pts = [(cx, cy), (cx + L * .5, cy + 6 * s + w1), (cx + L, cy + 12 * s - w1 * .5), (cx, cy + 26 * s)]
                dr.polygon(pts, fill=colors[i % len(colors)] + (255,), outline=INK + (255,))
        _overlay(frame, d)
    return fn


def burst(x, y, start, seed=9, n=9, color=(214, 204, 222), size=70):
    """a cannon-shot smoke burst that starts at `start` and billows out, plus a 3-frame muzzle flash"""
    r = np.random.default_rng(seed)
    ang = r.uniform(-2.6, -0.4, n); spd = r.uniform(120, 320, n)

    def fn(frame, t, M):
        dt = t - start
        if dt < 0 or dt > 3.5:
            return
        s = _scale(M)

        def d(dr):
            if dt < 0.1:
                cx, cy = _pt(M, x, y)
                rr = 90 * s
                dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(255, 236, 150, 230))
            for i in range(n):
                k = 1 - math.exp(-dt * 2.2)
                px = x + math.cos(ang[i]) * spd[i] * k
                py = y + math.sin(ang[i]) * spd[i] * k - 40 * dt
                cx, cy = _pt(M, px, py)
                rr = size * (0.5 + 1.2 * k) * s
                al = int(235 * max(0.0, 1 - dt / 3.5))
                dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=color + (al,), outline=INK + (int(al * .8),),
                           width=max(2, int(4 * s)))
        _overlay(frame, d)
    return fn


def clouds(n=3, y=(300, 700), seed=10, speed=40, color=(52, 58, 120)):
    """flat night clouds drifting (across the moon), ink rim"""
    r = np.random.default_rng(seed)
    X = r.uniform(-300, 2000, n); Y = r.uniform(*y, n); S = r.uniform(.8, 1.4, n)
    lobes = [r.uniform(-1, 1, (5, 2)) * [120, 30] for _ in range(n)]

    def fn(frame, t, M):
        s = _scale(M)

        def d(dr):
            for i in range(n):
                x = (X[i] + speed * t) % 2600 - 300
                for lx, ly in lobes[i]:
                    cx, cy = _pt(M, x + lx * S[i], Y[i] + ly * S[i])
                    rx, ry = 110 * S[i] * s, 46 * S[i] * s
                    dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color + (235,), outline=INK + (200,),
                               width=max(2, int(3 * s)))
        _overlay(frame, d)
    return fn


def grass(points, seed=11, color=(30, 36, 80), h=70):
    """foreground grass tufts swaying in the wind (world points = tuft roots)"""
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 6, len(points))

    def fn(frame, t, M):
        s = _scale(M)

        def d(dr):
            for i, (x, y) in enumerate(points):
                for j in range(5):
                    lean = 0.35 * math.sin(t * 2.1 + ph[i] + j * .4) + (j - 2) * 0.18
                    bx, by = _pt(M, x + j * 9, y)
                    L = h * (0.7 + 0.3 * ((j * 7) % 3) / 2) * s
                    tx, ty = bx + math.sin(lean) * L, by - math.cos(lean) * L
                    dr.line([(bx, by), ((bx + tx) / 2 + 4 * s, (by + ty) / 2), (tx, ty)], fill=color + (255,),
                            width=max(2, int(5 * s)))
        _overlay(frame, d)
    return fn


def rain(n=140, seed=12, angle=0.28, speed=2600, length=70, color=(205, 210, 235), alpha=150):
    """falling rain: slanted pale streaks over the whole frame (screen space, so it never shows set edges)"""
    r = np.random.default_rng(seed)
    X = r.uniform(0, 1, n); Y = r.uniform(0, 1, n); S = r.uniform(.7, 1.3, n)

    def fn(frame, t, M):
        W, H = frame.size
        dx, dy = math.sin(angle), math.cos(angle)

        def d(dr):
            for i in range(n):
                y = (Y[i] * (H + 200) + speed * S[i] * t) % (H + 200) - 100
                x = (X[i] * (W + 300) + dx / dy * speed * S[i] * t) % (W + 300) - 150
                L = length * S[i]
                dr.line([(x, y), (x + dx * L, y + dy * L)], fill=color + (alpha,), width=3)
        _overlay(frame, d)
    return fn
