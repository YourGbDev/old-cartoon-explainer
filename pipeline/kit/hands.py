"""Hands: padded finger joints, knuckle crease ticks, short dark nails that stop at the tip, rings."""
import math
import numpy as np
from .ink import INK, FINE, SKIN, SKIN_D, SKIN_L, GOLD, rng, catmull, ellipse_pts, path_d, _normals, mix


def _xf(P, x, y, s, ang, flip):
    P = np.asarray(P, float).copy()
    if flip:
        P[:, 0] = -P[:, 0]
    c, si = math.cos(ang), math.sin(ang)
    return np.stack([x + s * (P[:, 0] * c - P[:, 1] * si), y + s * (P[:, 0] * si + P[:, 1] * c)], 1)


def finger_poly(base, ang, lens, bends, w):
    """centreline through joints; padded width (fat pads, pinched creases) + round tip."""
    pts = [np.array(base, float)]; joints = []
    a = ang
    for L, b in zip(lens, bends):
        a += b
        pts.append(pts[-1] + L * np.array([math.cos(a), math.sin(a)]))
        joints.append(pts[-1])
    C = catmull(pts, 8)
    n = len(C)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); tot = s[-1]
    bounds = np.concatenate([[0], np.cumsum(lens)]) / sum(lens)
    t = s / tot
    width = np.empty(n)
    for i, tt in enumerate(t):
        k = min(np.searchsorted(bounds, tt, side='right') - 1, len(lens) - 1)
        u = (tt - bounds[k]) / (bounds[k + 1] - bounds[k])
        pad = 0.96 + 0.06 * math.sin(math.pi * u)
        width[i] = w * pad * (1 - 0.16 * tt)
    N = _normals(C)
    L = C + N * (width / 2)[:, None]; R = C - N * (width / 2)[:, None]
    tipdir = C[-1] - C[-2]; tipdir /= np.linalg.norm(tipdir)
    a0 = math.atan2(N[-1, 1], N[-1, 0])
    cap = [C[-1] + width[-1] / 2 * np.array([math.cos(a0 - u), math.sin(a0 - u)]) for u in np.linspace(0, math.pi, 7)]
    return np.vstack([L, cap, R[::-1]]), C, joints, width


def hand(d, x, y, s, ang=0.0, pose='open', lit=True, flip=False, ring=False, seed='hand', skin=None,
         skin_d=None, lw=3.6):
    """Local hand space: wrist at (0,0), fingers point toward +x. s = scale (1 ~ 60px long hand).
    ang = the screen direction the FINGERS point, for lit and mirrored (flip=True) hands alike."""
    if flip:
        ang += math.pi      # mirroring local x reverses the finger direction; turn it back so `ang` keeps its meaning
    r = rng(seed)
    fill = (skin or SKIN) if lit else (skin_d or SKIN_D)
    X = lambda P: _xf(P, x, y, s, ang, flip)
    up = -1  # back-of-hand side

    # palm
    palm = [(0, -14), (12, -18), (34, -19), (44, -14), (46, 2), (42, 16), (28, 19), (10, 17), (0, 12)]
    if pose == 'fist':
        palm = [(0, -13), (12, -17), (32, -20), (46, -16), (52, 0), (48, 16), (30, 20), (10, 17), (0, 12)]

    def finger(base, a, lens, bends, w, nail=True, sd='f'):
        P, C, J, W = finger_poly(base, a, lens, bends, w)
        d.shape(X(P), fill, seed + sd, lw, jit=0.25, breaks=2)
        # one soft crease at the middle joint (not a tick on every joint: that read as boxes)
        if len(J) >= 2:
            jp = J[0]
            k = np.argmin(np.linalg.norm(C - jp, axis=1))
            nn = _normals(C)[k]
            p0 = C[k] + nn * W[k] * 0.42
            p1 = C[k] + nn * W[k] * 0.08
            d.fine(X([p0, p1]), 1.6 * s ** .3, r, taper=(.2, .8))
        if nail:
            k = int(len(C) * 0.86)
            dirv = C[-1] - C[k]; Ln = np.linalg.norm(dirv); dirv /= Ln
            nn = np.array([-dirv[1], dirv[0]]) * up
            ww = W[k] * 0.5
            centre = C[k] + dirv * Ln * 0.3 + nn * W[k] * 0.14
            nl = Ln * 0.7    # stops short of the fingertip
            ang_n = math.atan2(dirv[1], dirv[0])
            E = ellipse_pts(centre[0], centre[1], nl / 2, ww / 2, 10, ang_n)
            d.fill(X(E), mix(fill, '#fff0e0', .35), seed + sd + 'n', 0.1)
            d.fine(X(E[2:8]), 1.4 * s ** .3, r, taper=(.2, .2))
        return C

    if pose in ('open', 'point', 'hold', 'relaxed', 'spread', 'claw'):
        specs = [  # base, angle, lens, w
            ((38, -14), -0.12, (16, 12, 9), 10),
            ((40, -4.5), -0.02, (18, 13, 10), 10.5),
            ((40, 5), 0.06, (17, 12, 9), 10),
            ((37, 13.5), 0.18, (13, 10, 8), 8.6),
        ]
        if pose == 'spread':
            specs = [(b, a * 3.2 - 0.05, L, w) for b, a, L, w in specs]
        for i, (b, a, L, w) in enumerate(specs):
            if pose == 'point' and i > 0:
                bends = (0.9, 1.3, 1.1)
            elif pose == 'hold':
                bends = (0.7, 1.0, 0.9)
            elif pose == 'relaxed':                 # calm hand: fingers together, gently curled (not a fan)
                bends = (0.18 + i * 0.05, 0.28, 0.22)
                a = a * 0.4
            elif pose == 'claw':
                bends = (0.2, 0.7, 0.6)
            else:
                bends = (0.0, 0.08, 0.06)
            finger(b, a, L, bends, w, sd='f%d' % i)
        # palm laps over the finger roots: fill everywhere, ink only the wrist-to-knuckle sides
        Pp = d.fill(X(palm), fill, seed + 'palm', 0.3, smooth=False)
        d.ink(X(palm[:4]), lw, r, taper=(.15, .5))
        d.ink(X(palm[5:]), lw, r, taper=(.5, .15))
        # knuckle dimples on the back of the hand (fine, not boxed)
        for i, (b, a, L, w) in enumerate(specs[:3]):
            d.fine(X([(b[0] - 4, b[1] - 2), (b[0] - 1, b[1] - 3.5), (b[0] + 2, b[1] - 2)]), 1.6 * s ** .3, r, taper=(.3, .3))
        d.fine(X([(12, 4), (22, 8), (30, 6)]), 1.6 * s ** .3, r, taper=(.4, .4))   # palm crease
        # thumb
        ta = -0.95 if pose != 'hold' else -0.35
        finger((14, -14), ta, (14, 11), (0.0, 0.35 if pose != 'spread' else 0.1), 12, sd='th')
    elif pose == 'fist':
        d.shape(X(palm), fill, seed + 'palm', lw, jit=0.3, breaks=2)
        # curled fingers seen from the back: a knuckle ridge with four rounded bumps, splits in the valleys
        ys = np.linspace(-18, 18, 4 * 6 + 1)
        edge = [(56 + 5 * abs(math.sin((y + 18) / 36 * 4 * math.pi / 2 * 1.0 * 1)) * (1 - 0.15 * abs(y) / 18), y) for y in ys]
        curl = [(34, -19)] + edge + [(34, 19)]
        d.shape(X(curl), fill, seed + 'curl', lw * .9, jit=0.15, breaks=2)
        for i in range(1, 4):
            yy = -18 + i * 9
            d.fine(X([(57, yy), (51, yy + .3), (46, yy + .8)]), 1.8 * s ** .3, r, taper=(.1, .8))
        # second finger segments tucked under: a soft line parallel to the ridge
        d.fine(X([(44, -15), (46, 0), (44, 15)]), 1.6 * s ** .3, r, taper=(.3, .3))
        finger((22, -14), 0.75, (14, 15), (0.0, 0.7), 12.5, sd='th')
    if ring:
        rp = (40, 7)
        E = ellipse_pts(rp[0] + 4, rp[1] + 1, 4.5, 6.5, 10, 0.1)
        d.shape(X(E), GOLD, seed + 'ring', 2.0, jit=0.1, breaks=1)
        from .ink import sparkle
        q = X([(rp[0] + 3, rp[1] - 4)])[0]
        sparkle(d, q[0], q[1], 5 * s)
