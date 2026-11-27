"""Faces: eyes with a hooded lid, brows, noses, mouths with individual teeth, jaw-drop warp."""
import math
import numpy as np
from .ink import (INK, FINE, SKIN, SKIN_D, SKIN_L, LILAC, MOUTH, TONGUE, GUM, TOOTH, RED, GOLD,
                  rng, catmull, ellipse_pts, path_d, ticks, dots, light_split, mix, NOSE)


def smoothstep(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def jaw_warp(P, y0, drop, ramp=60.0, cx=None, halfw=None):
    """Points below the mouth line move down with the jaw; chin, jowls and beard follow."""
    P = np.array(P, float)
    if drop == 0:
        return P
    k = smoothstep((P[:, 1] - y0) / ramp)
    if cx is not None and halfw:
        k = k * (1 - 0.35 * smoothstep((np.abs(P[:, 0] - cx) - halfw * 0.6) / (halfw * 0.6)))
    P[:, 1] += drop * k
    return P


# ---------------------------------------------------------------- eyes
LOOK_SHIFT = [0.0, 0.0]   # set by the engine while rasterising eye-dart head variants (head_x~l / ~r)


def eye(d, cx, cy, s, state='open', side=1, seed='eye', look=(0.0, 0.0), skin=SKIN, bags=2, lash=1.0):
    """s ~ half-width of the eye. side=+1 right eye (screen right), -1 left."""
    look = (look[0] + LOOK_SHIFT[0], look[1] + LOOK_SHIFT[1])
    r = rng(seed)
    W = 4.2 * lash
    if state in ('open', 'angry', 'smug', 'sad', 'fear'):
        h = s * 0.62
        white = [(cx - s, cy), (cx - s * .45, cy - h), (cx + s * .45, cy - h * 1.05), (cx + s, cy - h * .1),
                 (cx + s * .5, cy + h * .7), (cx - s * .5, cy + h * .7)]
        if side < 0:
            white = [(2 * cx - x, y) for x, y in white]
        cid = d.clip(catmull(white, 6, True))
        d.fill(white, LILAC, seed + 'w', 0.3)
        pr = s * (0.2 if state != 'fear' else 0.14)
        px, py = cx + look[0] * s * .45, cy + look[1] * s * .3 - h * .05
        d.fill(ellipse_pts(px, py, pr, pr * 1.1, 10), INK, seed + 'p', 0.2, clip=cid)
        d.fill(ellipse_pts(px - pr * .35, py - pr * .4, pr * .28, pr * .28, 6), '#fff4e4', seed + 'g', 0, clip=cid)
        # hooded lid: a skin flap over the top of the white
        lid = {'open': 0.38, 'angry': 0.55, 'smug': 0.62, 'sad': 0.45, 'fear': 0.12}[state]
        tilt = {'open': 0.0, 'angry': -0.55, 'smug': 0.08, 'sad': 0.5, 'fear': 0.0}[state] * side
        ly = cy - h + h * 2 * lid
        lidpoly = [(cx - s * 1.3, cy - h * 3), (cx + s * 1.3, cy - h * 3),
                   (cx + s * 1.2, ly - tilt * h), (cx, ly + h * .12), (cx - s * 1.2, ly + tilt * h)]
        d.fill(lidpoly, skin, seed + 'l', 0.3, clip=cid)
        # thick lash line along the lid edge
        lp = [(cx - s * 1.05, ly + tilt * h * .9 + h * .25), (cx - s * .4, ly + tilt * h * .3),
              (cx + s * .4, ly - tilt * h * .3), (cx + s * 1.05, ly - tilt * h * .9 + h * .25)]
        d.ink(lp, W * 1.25, r, taper=(0.25, 0.15), press=0.2)
        # hood crease above the lid
        d.ink([(cx - s * .85, ly - h * .55 + tilt * h * .5), (cx, ly - h * .85), (cx + s * .9, ly - h * .5 - tilt * h * .5)],
              W * .55, r, taper=(.4, .4))
        # lower lid line
        d.ink([(cx - s * .9, cy + h * .15), (cx, cy + h * .78), (cx + s * .9, cy + h * .1)], W * .55, r,
              taper=(.5, .5))
        _bags(d, cx, cy + h, s, bags, r)
        if state == 'fear':
            for i in range(5):
                a = math.pi + i * math.pi / 4.5 + .2
                d.ink([(cx + math.cos(a) * s * 1.02, cy - h * .1 + math.sin(a) * h * 1.15),
                       (cx + math.cos(a) * s * 1.3, cy - h * .1 + math.sin(a) * h * 1.6)], 2.2, r, taper=(0.1, 0.8))
    elif state == 'shock':
        R = s * 1.18
        disc = ellipse_pts(cx, cy - s * .1, R, R * 1.08, 22)
        d.shape(disc, LILAC, seed + 'sd', W * .8, jit=0.6, breaks=2)
        d.fill(ellipse_pts(cx + look[0] * 2, cy - s * .1, s * .11, s * .11, 8), INK, seed + 'pp', 0)
        for i in range(7):
            a = math.pi * (1.05 + i * .13)
            d.ink([(cx + math.cos(a) * R, cy - s * .1 + math.sin(a) * R * 1.08),
                   (cx + math.cos(a) * R * 1.32, cy - s * .1 + math.sin(a) * R * 1.4)], 2.4, r, taper=(0.05, 0.8))
        _bags(d, cx, cy + R * .95, s, bags, r)
    elif state in ('blink', 'dead'):
        sag = s * (0.22 if state == 'blink' else 0.12)
        P = [(cx - s * 1.0, cy - s * .05), (cx - s * .3, cy + sag), (cx + s * .3, cy + sag), (cx + s * 1.0, cy - s * .1)]
        d.ink(P, W * 1.15, r, taper=(.25, .2))
        d.ink([(cx - s * .8, cy - s * .5), (cx, cy - s * .62), (cx + s * .85, cy - s * .48)], W * .5, r, taper=(.4, .4))
        if state == 'blink':
            for i in range(4):
                x = cx - s * .6 + i * s * .4
                d.ink([(x, cy + sag * .8), (x - side * s * .08, cy + sag + s * .25)], 1.8, r, taper=(0.05, 0.8))
        _bags(d, cx, cy + s * .55, s, bags + (1 if state == 'dead' else 0), r)
    elif state == 'happy':      # squeezed upward arc
        P = [(cx - s * 1.0, cy + s * .2), (cx - s * .3, cy - s * .32), (cx + s * .3, cy - s * .32), (cx + s * 1.0, cy + s * .2)]
        d.ink(P, W * 1.2, r, taper=(.25, .25))
        for i in range(3):
            x = cx + side * s * (1.05 + i * .02)
            d.ink([(x, cy - s * .1 + i * s * .3), (x + side * s * .4, cy - s * .2 + i * s * .38)], 2.0, r, taper=(.1, .8))
        _bags(d, cx, cy + s * .4, s, bags, r)


def _bags(d, cx, cy, s, n, r):
    for i in range(n):
        y = cy + s * (0.18 + i * 0.3)
        wdt = s * (0.95 - i * .12)
        d.fine([(cx - wdt, y - s * .15), (cx - wdt * .2, y + s * .06), (cx + wdt * .6, y - s * .02)], 2.2, r,
               taper=(.4, .5))


def brow(d, cx, cy, s, state='neutral', side=1, seed='brow', color=INK, thick=6.0, hair=False):
    r = rng(seed)
    lift = {'neutral': 0, 'angry': 0, 'shock': -s * .7, 'sad': -s * .1, 'smug': -s * .25, 'fear': -s * .55,
            'happy': -s * .2, 'blink': 0, 'dead': s * .05}.get(state, 0)
    inner = {'angry': s * .55, 'sad': -s * .55, 'fear': -s * .45, 'smug': -s * .1}.get(state, 0)
    outer = {'angry': -s * .2, 'sad': s * .25, 'smug': (-s * .35 if side > 0 else 0)}.get(state, 0)
    xi, xo = cx - side * s * .9, cx + side * s * 1.1
    P = [(xi, cy + lift + inner), (cx, cy + lift - s * .25 + inner * .3), (xo, cy + lift + outer + s * .1)]
    if hair:
        D = catmull(P, 6)
        for i in range(0, len(D), 2):
            x, y = D[i]
            a = -math.pi / 2 + side * 0.9 + r.uniform(-.3, .3)
            d.ink([(x, y + s * .12), (x + math.cos(a) * s * .35, y + math.sin(a) * s * .35)], 2.4, r, color=color,
                  taper=(.2, .8))
    else:
        d.ink(P, thick, r, color=color, taper=(0.15, 0.6), press=0.35)


# ---------------------------------------------------------------- noses
def nose_lump(d, cx, cy, s, seed='nose', fill=SKIN, kind='bulb', side=1):
    """big lumpy nose with nostrils; kind: bulb, long, hook"""
    r = rng(seed)
    if kind == 'bulb':
        P = [(cx - s * .25, cy - s * 1.1), (cx + s * .25, cy - s * 1.1), (cx + s * .55, cy - s * .1),
             (cx + s * .85, cy + s * .35), (cx + s * .45, cy + s * .7), (cx, cy + s * .62),
             (cx - s * .45, cy + s * .7), (cx - s * .85, cy + s * .35), (cx - s * .55, cy - s * .1)]
    elif kind == 'long':
        P = [(cx - s * .2, cy - s * 1.5), (cx + s * .15, cy - s * 1.5), (cx + s * .45 * side, cy),
             (cx + s * .75 * side, cy + s * .55), (cx + s * .2 * side, cy + s * .75), (cx - s * .5 * side, cy + s * .55),
             (cx - s * .4 * side, cy + s * .1)]
    else:  # hook (Roman)
        P = [(cx - s * .2, cy - s * 1.4), (cx + s * .25, cy - s * 1.3), (cx + s * .6 * side, cy - s * .5),
             (cx + s * .7 * side, cy + s * .3), (cx + s * .25 * side, cy + s * .75), (cx - s * .45 * side, cy + s * .55),
             (cx - s * .35 * side, cy)]
    tint = NOSE if fill == SKIN else mix(NOSE, SKIN_D, 0.5)
    Q = d.fill(P, tint, seed + 'f', 0.6)
    # flat shade on the side away from the light (no glossy highlight)
    light_split(d, Q, mix(SKIN_D, '#b8402e', 0.3), -1.25, s * .22, seed + 'sh')
    # outline only the lower half + one side ridge, like a pen would
    D = catmull(P, 6, True)
    n = len(D)
    low = np.vstack([D[int(n * .25):], D[:int(n * .05)]]) if kind == 'bulb' else D[int(n * .3):]
    d.ink(low[::2], 4.0, r, taper=(.3, .3))
    d.ink([P[1], P[2], P[3]], 3.2, r, taper=(.5, .2))
    # nostrils
    for sg in (-1, 1):
        nx = cx + sg * s * .32 + (s * .15 * side if kind != 'bulb' else 0)
        d.fill(ellipse_pts(nx, cy + s * .48, s * .14, s * .08, 8, rot=sg * .4), INK, seed + 'n%d' % sg, 0.2)
    # one or two fine marks on the bridge, like the reference
    d.fine([(cx - s * .05, cy - s * .7), (cx + s * .02, cy - s * .35)], 1.8, r, taper=(.3, .6))
    return Q


# ---------------------------------------------------------------- teeth & mouths
def teeth_row(d, curve, n, h, down=True, seed='teeth', color=TOOTH, gaps=None, w=2.2, gold=None):
    """individual teeth hung from a curve (upper row: down=True)."""
    r = rng(seed)
    D = catmull(curve, 8)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    L = s[-1]
    for i in range(n):
        if gaps and i in gaps:
            continue
        a, b = L * (i + 0.06) / n, L * (i + 0.94) / n
        ia, ib = np.searchsorted(s, a), min(np.searchsorted(s, b), len(D) - 1)
        p, q = D[ia], D[ib]
        edge = abs(i - (n - 1) / 2) / max(1, (n - 1) / 2)
        hh = h * (1 - 0.35 * edge) * r.uniform(0.85, 1.1)
        sg = 1 if down else -1
        tip = sg * hh
        P = [p, q, (q[0] - (q[0] - p[0]) * .08, q[1] + tip * .85), ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + tip),
             (p[0] + (q[0] - p[0]) * .08, p[1] + tip * .85)]
        col = gold if (gold is not None and i in gold) else color
        d.shape(P, col, seed + str(i), w, jit=0.25, breaks=1)
        if r.random() < 0.6:
            m = ((p[0] + q[0]) / 2 + r.uniform(-2, 2), (p[1] + q[1]) / 2 + tip * .55)
            d.ink([m, (m[0] + r.uniform(-1, 1), m[1] + sg * 4)], 1.4, r, color=FINE, op=.8, taper=(.2, .6))


def mouth(d, cx, cy, s, state='neutral', seed='mouth', lip=None, gold=None, side=1, clear=0.0):
    """s ~ half-width. Open mouths: lip rim, dark interior, tongue, both rows of teeth one by one, gums on a grin."""
    r = rng(seed)
    lip = lip or SKIN_D
    if state == 'neutral':
        d.ink([(cx - s, cy + s * .05), (cx - s * .3, cy - s * .04), (cx + s * .35, cy), (cx + s, cy - s * .02)], 4.2, r,
              taper=(.25, .25))
        d.fine([(cx - s * .35, cy + s * .3), (cx + s * .25, cy + s * .32)], 2.4, r)
        for sg in (-1, 1):
            d.ink([(cx + sg * s * 1.0, cy - s * .05), (cx + sg * s * 1.12, cy + s * .15)], 2.4, r, taper=(.1, .8))
    elif state == 'smirk':
        d.ink([(cx - s, cy + s * .05), (cx, cy + s * .08), (cx + s * .75 * side, cy - s * .12),
               (cx + s * 1.05 * side, cy - s * .38)], 4.4, r, taper=(.2, .25))
        d.ink([(cx + s * 1.0 * side, cy - s * .55), (cx + s * 1.2 * side, cy - s * .15)], 2.6, r, taper=(.3, .5))
        d.fine([(cx - s * .3, cy + s * .35), (cx + s * .3, cy + s * .32)], 2.4, r)
    elif state == 'frown':
        d.ink([(cx - s, cy + s * .3), (cx - s * .3, cy - s * .05), (cx + s * .3, cy - s * .05), (cx + s, cy + s * .32)],
              4.2, r, taper=(.25, .25))
        d.fine([(cx - s * .3, cy + s * .4), (cx + s * .3, cy + s * .42)], 2.2, r)
    elif state in ('open', 'shout', 'grin', 'gasp'):
        if state == 'grin':
            top = [(cx - s * 1.15, cy - s * .25), (cx - s * .5, cy - s * .05), (cx + s * .5, cy - s * .05), (cx + s * 1.15, cy - s * .25)]
            bot = [(cx + s * 1.15, cy - s * .25), (cx + s * .7, cy + s * .55), (cx, cy + s * .78), (cx - s * .7, cy + s * .55)]
        elif state == 'shout':
            top = [(cx - s * .95, cy - s * .15), (cx - s * .3, cy - s * .38), (cx + s * .3, cy - s * .38), (cx + s * .95, cy - s * .15)]
            bot = [(cx + s * .95, cy - s * .15), (cx + s * .8, cy + s * .95), (cx, cy + s * 1.15), (cx - s * .8, cy + s * .95)]
        elif state == 'gasp':
            top = [(cx - s * .55, cy), (cx - s * .2, cy - s * .35), (cx + s * .2, cy - s * .35), (cx + s * .55, cy)]
            bot = [(cx + s * .55, cy), (cx + s * .45, cy + s * .8), (cx, cy + s * .98), (cx - s * .45, cy + s * .8)]
        else:  # open (shock): tall
            top = [(cx - s * .7, cy - s * .05), (cx - s * .25, cy - s * .32), (cx + s * .25, cy - s * .32), (cx + s * .7, cy - s * .05)]
            bot = [(cx + s * .7, cy - s * .05), (cx + s * .6, cy + s * 1.1), (cx, cy + s * 1.35), (cx - s * .6, cy + s * 1.1)]
        P = top + bot
        rim = np.array(catmull(P, 6, True))
        c = rim.mean(0)
        outer = c + (rim - c) * 1.12
        d.fill(outer, lip, seed + 'lip', 0.4)               # lip rim
        cid = d.clip(rim)
        d.fill(rim, MOUTH, seed + 'in', 0.2)                # dark interior
        ys = [y for _, y in P]; ytop, ybot = min(ys), max(ys)
        xl, xr = min(x for x, _ in P), max(x for x, _ in P)
        mark = d.begin()
        # tongue
        d.fill(ellipse_pts(c[0], ybot - (ybot - ytop) * .12, (xr - xl) * .3, (ybot - ytop) * .28, 14), TONGUE, seed + 'tg', .4)
        d.fine([(c[0], ybot - (ybot - ytop) * .32), (c[0], ybot - (ybot - ytop) * .12)], 2.0, r)
        # gums + teeth
        nt = 8 if state == 'grin' else 6
        th = (ybot - ytop) * (0.32 if state == 'grin' else 0.22)
        if state in ('grin', 'shout'):
            gum = [(xl, ytop - 5), (xr, ytop - 5), (xr, ytop + th * .45), (xl, ytop + th * .45)]
            d.fill(gum, GUM, seed + 'gum', 0.3)
        ucurve = [(xl + (xr - xl) * .08, ytop + th * .25 + (s * .08 if state == 'grin' else 0)), (c[0], ytop + th * (.55 if state == 'grin' else .3)),
                  (xr - (xr - xl) * .08, ytop + th * .25 + (s * .08 if state == 'grin' else 0))]
        if state == 'grin':
            ucurve = [(xl + (xr - xl) * .06, ytop + s * .08), (c[0], ytop + s * .3), (xr - (xr - xl) * .06, ytop + s * .08)]
        teeth_row(d, ucurve, nt, th, True, seed + 'ut', gold=gold)
        lcurve = [(xl + (xr - xl) * .18, ybot - th * .2), (c[0], ybot - th * .1 - (ybot - ytop) * .05), (xr - (xr - xl) * .18, ybot - th * .2)]
        if state == 'grin':
            lcurve = [(xl + (xr - xl) * .2, cy + s * .55), (c[0], cy + s * .7), (xr - (xr - xl) * .2, cy + s * .55)]
        teeth_row(d, lcurve, nt - 2, th * .8, False, seed + 'lt', gold=gold)
        d.end_group(mark, clip=cid)
        d.ink(rim[::2], 3.8, r, closed=True, press=.4)
        # outer lip rim line (lower)
        d.fine([outer[int(len(outer) * .55)], outer[int(len(outer) * .7)], outer[int(len(outer) * .85)]], 2.4, r)
        if state in ('grin', 'shout'):
            for sg in (-1, 1):
                ex = xr if sg > 0 else xl
                d.ink([(ex + sg * 2, ytop - s * .1), (ex + sg * s * .22, ytop + s * .3)], 3.0, r, taper=(.1, .8))


def nasolabial(d, cx, cy, s, depth=1.0, seed='nl', smile=0.0):
    """deep nose-to-jowl folds"""
    r = rng(seed)
    for sg in (-1, 1):
        P = [(cx + sg * s * .55, cy - s * .2), (cx + sg * s * (1.0 + smile * .25), cy + s * .45),
             (cx + sg * s * (1.05 + smile * .2), cy + s * (1.0 - smile * .2))]
        d.ink(P, 3.6 * depth, r, taper=(.2, .7))


def pores(d, P, count, seed='pores', op=0.7):
    dots(d, P, count, 1.4, seed, FINE, op)


def stubble(d, P, count, seed='stub', length=6):
    """dense short thick dashes, mostly near-vertical, like the reference"""
    ticks(d, P, int(count * 1.7), length * 1.1, math.pi / 2 + .15, seed, 2.5, spread=.45)
    dots(d, P, int(count * .25), 1.4, seed + 'd', INK, 0.8)


def skin_specks(d, P, count, seed='spk'):
    """sparse dark specks and tiny hairs over the whole face (the reference's 'dirty' skin)"""
    dots(d, P, count, 1.3, seed, FINE, 0.55)
    ticks(d, P, count // 3, 4, None, seed + 't', 1.3, FINE, op=.55)


def cloth(d, P, count, color, seed='cl', length=10, angle=1.25, op=.55):
    """fine drawn-in cloth texture: loose parallel hatch flecks"""
    ticks(d, P, count, length, angle, seed, 1.5, color, op=op, spread=.18)


# ---------------------------------------------------------------- three-quarter turn
# TURN[0] in [-1, 1]: >0 the face turns toward screen right, <0 toward screen left. Set by the engine while it
# rasterises head variants (head_x^r / ^l). Features slide toward the turn; the far eye and brow narrow; the nose
# leads the turn and points that way; the mouth narrows a little. Callers hide the far ear (see far_ear()).
TURN = [0.0]
_SHIFT = dict(eye=48, brow=48, nose=68, mouth=54, nl=46)


def far_ear(sg):
    """True if the ear on side sg (-1 screen-left, +1 screen-right) is hidden by the turn"""
    return sg * TURN[0] > 0.3


def turn_outline(P, cx):
    """turn the head mass itself: the far side flattens, the back of the head bulges out, the lower face (jaw/chin)
    swings toward the turn. TURN 0.9 = three-quarter, 1.6 = profile."""
    t = TURN[0]
    if not t:
        return P
    P = np.asarray(P, float).copy()
    ys = P[:, 1]; y0, y1 = ys.min(), ys.max()
    sg = 1 if t > 0 else -1
    a = min(abs(t), 1.6)
    for i, (x, y) in enumerate(P):
        dx = x - cx
        v = (y - y0) / max(y1 - y0, 1)                 # 0 crown .. 1 chin
        if dx * sg > 0:                                # far side: flatten
            dx *= 1 - 0.28 * a
        else:                                          # back of the head: bulge, most at mid-height
            dx *= 1 + 0.10 * a * (1 - abs(v - .45) * 1.4)
        P[i, 0] = cx + dx + sg * a * 26 * v           # lower face swings toward the turn
    EDGE[0] = P
    return P


EDGE = [None]      # the last turned head outline (profile features attach to its front edge)


def front_edge(y, sg):
    P = EDGE[0]
    if P is None:
        return None
    from .ink import catmull
    D = catmull(P, 6, True)
    near = D[np.abs(D[:, 1] - y) < 14]
    if len(near) == 0:
        return None
    return near[:, 0].max() if sg > 0 else near[:, 0].min()


def _squash(d, cx, cy, k, fn):
    d.items.append('<g transform="translate(%.1f,%.1f) scale(%.3f,1) translate(%.1f,%.1f)">' % (cx, cy, k, -cx, -cy))
    try:
        return fn()
    finally:
        d.items.append('</g>')


_eye0, _brow0, _nose0, _mouth0, _nl0 = eye, brow, nose_lump, mouth, nasolabial


def eye(d, cx, cy, s, state='open', side=1, *a, **k):
    t = TURN[0]
    if not t:
        return _eye0(d, cx, cy, s, state, side, *a, **k)
    cx = cx + t * _SHIFT['eye']
    if side * t > 0 and abs(t) > 1.2:                  # profile: the far eye is hidden behind the nose
        return None
    if side * t > 0:                                   # the far eye narrows
        return _squash(d, cx, cy, 1 - 0.3 * abs(t), lambda: _eye0(d, cx, cy, s, state, side, *a, **k))
    return _eye0(d, cx, cy, s, state, side, *a, **k)


def brow(d, cx, cy, s, state='neutral', side=1, *a, **k):
    t = TURN[0]
    if not t:
        return _brow0(d, cx, cy, s, state, side, *a, **k)
    cx = cx + t * _SHIFT['brow']
    if side * t > 0 and abs(t) > 1.2:
        return None
    if side * t > 0:
        return _squash(d, cx, cy, 1 - 0.3 * abs(t), lambda: _brow0(d, cx, cy, s, state, side, *a, **k))
    return _brow0(d, cx, cy, s, state, side, *a, **k)


def nose_lump(d, cx, cy, s, seed='nose', fill=SKIN, kind='bulb', side=1):
    t = TURN[0]
    if not t:
        return _nose0(d, cx, cy, s, seed, fill, kind, side)
    if abs(t) > 1.2:                                   # profile: the nose grows out of the face's front edge
        sg = 1 if t > 0 else -1
        ex = front_edge(cy, sg)
        nx = (ex - sg * s * 0.15) if ex is not None else cx + t * _SHIFT['nose']
        return _nose0(d, nx, cy, s * 1.1, seed, fill, 'hook' if kind == 'bulb' else kind, sg)
    return _nose0(d, cx + t * _SHIFT['nose'], cy, s, seed, fill, kind, 1 if t > 0 else -1)


def mouth(d, cx, cy, s, state='neutral', *a, **k):
    t = TURN[0]
    if not t:
        return _mouth0(d, cx, cy, s, state, *a, **k)
    cx = cx + t * _SHIFT['mouth']
    return _squash(d, cx, cy, 1 - 0.14 * min(abs(t), 1.0) - (0.25 if abs(t) > 1.2 else 0),
                   lambda: _mouth0(d, cx, cy, s, state, *a, **k))


def nasolabial(d, cx, cy, s, *a, **k):
    return _nl0(d, cx + TURN[0] * _SHIFT['nl'], cy, s, *a, **k)
