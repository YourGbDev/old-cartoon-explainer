"""Perspective helpers + two generic set templates (house interior, night street) built on them.
Everything stays flat-toned with ink lines; depth comes from vanishing points, not gradients.
Set units 1600x2400 (world 2000x3000 after the 1.25 raster)."""
import math
import numpy as np
from kit.ink import *
from sets.sets import tone, rect, grain, contact_shadow, thrown_shadow, lit_pass, moon, stars, SW, SH, PINK_LIT


# ------------------------------------------------------------------ helpers
def toward(p, vp, u):
    """point a fraction u of the way from p to the vanishing point vp"""
    return (p[0] + (vp[0] - p[0]) * u, p[1] + (vp[1] - p[1]) * u)


def recede(d, p0, p1, vp, n, seed, w=2.4, color=INK, op=.8):
    """n lines from points spread between p0 and p1 running to vp (floorboards, tiles, roof edges)"""
    for k in range(n + 1):
        u = k / n
        p = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
        d.ink([p, toward(p, vp, .92)], w, '%s%d' % (seed, k), color=color, op=op, taper=(.05, .4))


def depth_rows(d, vp, x0, x1, y0, y1, n, seed, w=2.0, color=INK, op=.7, k=1.6):
    """horizontal lines that bunch up toward the horizon (floor courses, road joints)"""
    for i in range(1, n):
        t = (i / n) ** k
        y = vp[1] + (y1 - vp[1]) * t
        if y < y0:
            continue
        xa = vp[0] + (x0 - vp[0]) * (y - vp[1]) / (y1 - vp[1])
        xb = vp[0] + (x1 - vp[0]) * (y - vp[1]) / (y1 - vp[1])
        d.ink([(xa, y), (xb, y)], w * (0.5 + t), '%s%d' % (seed, i), color=color, op=op, taper=(.05, .05))


def quad_on_wall(near_a, near_b, vp, u0, u1, h0, h1):
    """a rectangle (door, window, picture) on a receding side wall: near_a/near_b = wall's near bottom/top corner,
    u0..u1 = fraction toward vp, h0..h1 = fraction of wall height"""
    def at(u, h):
        bx, by = toward(near_a, vp, u); tx, ty = toward(near_b, vp, u)
        return (bx + (tx - bx) * h, by + (ty - by) * h)
    return [at(u0, h0), at(u1, h0), at(u1, h1), at(u0, h1)]


# ------------------------------------------------------------------ template 1: house interior (one-point room)
def room(d, m, vp=(800, 1150), wall=CREAM, floor=WOOD, back_w=(470, 1130, 760, 1560), window=True, door=True):
    """m: tone mode ('warm', 'cool', 'nlit', 'nshad'). back wall rect (x0, x1, y0, y1) around vp."""
    bx0, bx1, by0, by1 = back_w
    P = lambda c: tone(c, m)
    d.path(path_d(rect(0, 0, SW, SH)), P(mix(wall, COBALT, .15)))
    # ceiling, left wall, right wall, floor as flat planes
    d.path(path_d([(0, 0), (SW, 0), (bx1, by0), (bx0, by0)]), P(mix(wall, COBALT_D, .3)))
    L = [(0, 0), (bx0, by0), (bx0, by1), (0, SH)]
    R = [(SW, 0), (bx1, by0), (bx1, by1), (SW, SH)]
    d.path(path_d(L), P(mix(wall, COBALT, .22)))
    d.path(path_d(R), P(mix(wall, VIOLET, .12)))
    F = [(0, SH), (bx0, by1), (bx1, by1), (SW, SH)]
    d.path(path_d(F), P(floor))
    d.path(path_d(rect(bx0, by0, bx1, by1)), P(wall))
    # wallpaper pattern on the back wall + skirting, floorboards to the vanishing point
    for i in range(6):
        for j in range(7):
            x = bx0 + 40 + i * (bx1 - bx0 - 80) / 5; y = by0 + 50 + j * (by1 - by0 - 100) / 6
            d.fill(ellipse_pts(x, y, 7, 9, 8), P(mix(wall, RED, .35)), 'wp%d%d' % (i, j), .3, op=.7)
    recede(d, (0, SH), (SW, SH), vp, 14, 'board', 2.4, color=P(mix(floor, INK, .45)))
    depth_rows(d, vp, 0, SW, by1, SH, 7, 'boardx', 1.6, color=P(mix(floor, INK, .35)), op=.5)
    wood_grain(d, F, 'flg', 80, 22, vertical=False, color=P(mix(floor, INK, .4)))
    for poly, sd in ((L, 'lw'), (R, 'rw')):
        grain(d, poly, 160, P(mix(wall, INK, .25)), sd + 'g', 20, math.pi / 2, .35, .1, .3)
    for a, b in (((0, 0), (bx0, by0)), ((SW, 0), (bx1, by0)), ((0, SH), (bx0, by1)), ((SW, SH), (bx1, by1))):
        d.ink([a, b], 3.6, 'edge%d%d' % (a[0], a[1]), taper=(0, 0))
    for i, (a, b) in enumerate(zip(rect(bx0, by0, bx1, by1), rect(bx0, by0, bx1, by1)[1:] + rect(bx0, by0, bx1, by1)[:1])):
        d.ink([a, b], 3.8, 'backo%d' % i, taper=(.05, .05))
    d.ink([(bx0, by1 - 30), (bx1, by1 - 30)], 3.0, 'skirt', taper=(0, 0))
    if window and m != 'nlit':   # window on the left wall
        Q = quad_on_wall((0, SH), (0, 0), vp, 0.38, 0.62, 0.42, 0.72)
        d.shape(Q, P(mix(COBALT_D, INK, .3)), 'win', 3.6, jit=.4)
        mx = [((Q[0][0] + Q[1][0]) / 2, (Q[0][1] + Q[1][1]) / 2), ((Q[3][0] + Q[2][0]) / 2, (Q[3][1] + Q[2][1]) / 2)]
        d.ink(mx, 3.0, 'winm', color=P(CREAM), taper=(0, 0))
        d.ink([((Q[0][0] + Q[3][0]) / 2, (Q[0][1] + Q[3][1]) / 2), ((Q[1][0] + Q[2][0]) / 2, (Q[1][1] + Q[2][1]) / 2)], 3.0,
              'winh', color=P(CREAM), taper=(0, 0))
    if door:     # door on the right wall
        Q = quad_on_wall((SW, SH), (SW, 0), vp, 0.30, 0.55, 0.0, 0.55)
        d.shape(Q, P(mix(WOOD, INK, .25)), 'door', 3.6, jit=.4)
        k = ((Q[0][0] * .2 + Q[1][0] * .8), (Q[0][1] + Q[3][1]) / 2 * .5 + (Q[1][1] + Q[2][1]) / 2 * .5)
        d.shape(ellipse_pts(k[0], k[1], 9, 9, 8), GOLD, 'knob', 2.0, jit=.1, breaks=1)


def room_window(d, m, vp=(800, 1150)):
    Q = quad_on_wall((0, SH), (0, 0), vp, 0.38, 0.62, 0.42, 0.72)
    d.shape(Q, tone(mix(COBALT_D, INK, .3), m), 'win2', 3.6, jit=.4)
    a = ((Q[0][0] + Q[1][0]) / 2, (Q[0][1] + Q[1][1]) / 2); b = ((Q[3][0] + Q[2][0]) / 2, (Q[3][1] + Q[2][1]) / 2)
    d.ink([a, b], 3.0, 'win2m', color=CREAM, taper=(0, 0))
    d.ink([((Q[0][0] + Q[3][0]) / 2, (Q[0][1] + Q[3][1]) / 2), ((Q[1][0] + Q[2][0]) / 2, (Q[1][1] + Q[2][1]) / 2)], 3.0,
          'win2h', color=CREAM, taper=(0, 0))
    d.fill(ellipse_pts(Q[2][0] * .6 + Q[3][0] * .4, Q[3][1] * .7 + Q[0][1] * .3, 22, 22, 14), '#f7efd8', 'win2moon', .3)


def house_night():
    """a family home at night: one lamp, cool moonlight from the window, a hard door-crack of light"""
    def back(d):
        room(d, 'nshad')
        cid = d.clip([(0, 900), (420, 700), (900, 2400), (0, 2400)])     # moonlight patch from the window
        mark = d.begin(); room(d, 'nlit', window=False, door=False); d.end_group(mark, clip=cid)
        room_window(d, 'nshad')
        thrown_shadow(d, [(1500, 0), (SW, 0), (SW, SH), (1330, SH), (1240, 1200)], 'hnsh', .55)

    def mid(d):
        # sofa, side table with a lamp, a framed family photo
        contact_shadow(d, 980, 1890, 330, 30, mix(COBALT_D, INK, .5), 'sofash')
        sofa = [(660, 1880), (1300, 1880), (1320, 1700), (1260, 1600), (700, 1600), (640, 1700)]
        d.shape(sofa, tone(RED_D, 'nshad'), 'sofa', 4.0, jit=.8)
        d.shape([(660, 1760), (1300, 1760), (1300, 1880), (660, 1880)], tone(RED, 'nshad'), 'sofas', 3.4, jit=.5)
        for x in (870, 1090):
            d.ink([(x, 1762), (x, 1878)], 2.4, 'seam%d' % x, taper=(0, 0))
        d.shape([(380, 1900), (520, 1900), (520, 1760), (380, 1760)], tone(WOOD, 'nshad'), 'stable', 3.4, jit=.3)
        d.shape([(420, 1760), (480, 1760), (470, 1640), (430, 1640)], tone(CREAM, 'nshad'), 'lampb', 2.6, jit=.2)
        d.shape([(380, 1640), (520, 1640), (490, 1540), (410, 1540)], GOLD, 'lamps', 3.0, jit=.3)
        for k, op in ((3.2, .10), (2.2, .16), (1.4, .24)):
            d.path(path_d(ellipse_pts(450, 1600, 90 * k, 80 * k, 30)), '#ffd98a', op)
        d.shape([(820, 1300), (980, 1300), (980, 1460), (820, 1460)], GOLD_D, 'frame', 3.0, jit=.3)
        d.shape([(838, 1318), (962, 1318), (962, 1442), (838, 1442)], tone(mix(COBALT_L, CREAM, .4), 'nlit'), 'photo', 2.2, jit=.2)
        for k, x in enumerate((870, 910, 935)):                 # three little figures in the photo
            d.fill(ellipse_pts(x, 1380 - (k == 2) * -20, 12 - (k == 2) * 4, 12 - (k == 2) * 4, 8), SKIN, 'ph%d' % k, .2)
        sparkle(d, 440, 1560, 12)

    return dict(sky=(lambda d: d.path(path_d(rect(0, 0, SW, SH)), COBALT_D), 0.3), back=(back, 0.6), mid=(mid, 0.9))


# ------------------------------------------------------------------ template 2: night street, one-point
def night_street():
    vp = (800, 1100)

    def sky(d):
        d.path(path_d(rect(0, 0, SW, SH)), mix(COBALT_D, INK, .35))
        d.path(path_d(rect(0, 820, SW, 1140)), mix(COBALT_D, COBALT, .3))
        stars(d, 80, (0, 0, SW, 800), 'nsst')
        moon(d, 1180, 380, 50, 'nsmoon')

    def back(d):
        # road, pavements, house fronts on both sides receding to vp
        d.path(path_d([(0, SH), (vp[0] - 10, vp[1]), (vp[0] + 10, vp[1]), (SW, SH)]), mix(COBALT_D, INK, .2))
        for sg in (-1, 1):
            curb = [(800 + sg * 500, SH), (vp[0] + sg * 14, vp[1]), (vp[0] + sg * 24, vp[1]), (800 + sg * 800, SH)]
            d.path(path_d(curb), mix(COBALT_D, COBALT, .45))
            xs = [0, 200, 380, 520, 630, 710] if sg < 0 else [SW, 1400, 1220, 1080, 970, 890]
            for i in range(len(xs) - 1):
                xa, xb = xs[i], xs[i + 1]
                ya = vp[1] + (SH - vp[1]) * abs(xa - vp[0]) / 800 * 0.62
                yb = vp[1] + (SH - vp[1]) * abs(xb - vp[0]) / 800 * 0.62
                ta = vp[1] - (vp[1] - 300) * abs(xa - vp[0]) / 800
                tb = vp[1] - (vp[1] - 300) * abs(xb - vp[0]) / 800
                wallc = mix(PINK_LIT if (i + (sg > 0)) % 2 else CREAM, COBALT_D, .55)
                d.shape([(xa, ya), (xb, yb), (xb, tb), (xa, ta)], wallc, 'hs%d%d' % (sg, i), 3.2, jit=.4)
                rf = [(xa, ta), (xb, tb), (xb + (vp[0] - xb) * .02, tb - (yb - tb) * .22), (xa, ta - (ya - ta) * .22)]
                d.shape(rf, mix(COBALT_D, INK, .45), 'hr%d%d' % (sg, i), 3.0, jit=.3)
                lit = (i * 7 + (sg > 0) * 3) % 4 == 0
                wx0, wx1 = xa + (xb - xa) * .3, xa + (xb - xa) * .7
                wy0 = ta + (ya - ta) * .25; wy1 = ta + (ya - ta) * .5
                d.shape([(wx0, wy0), (wx1, wy0 + (yb - ya) * .1), (wx1, wy1 + (yb - ya) * .1), (wx0, wy1)],
                        '#ffd98a' if lit else mix(COBALT_D, INK, .4), 'hw%d%d' % (sg, i), 2.4, jit=.2)
        depth_rows(d, vp, 300, 1300, vp[1] + 20, SH, 9, 'roadj', 2.0, color=mix(COBALT, INK, .3), op=.6)
        d.ink([vp, (800, SH)], 6, 'centre', color=mix(CREAM, COBALT, .4), op=.7, taper=(.9, .0))
        # telegraph poles and sagging wires to the vanishing point
        for k, u in enumerate((0.0, 0.45, 0.7, 0.84)):
            base = toward((1450, 2300), vp, u); top = toward((1450, 500), vp, u)
            d.ink([base, top], 9 * (1 - u * .8), 'pole%d' % k, color=mix(WOOD_D, INK, .5), taper=(0, 0))
            d.ink([(top[0] - 50 * (1 - u), top[1] + 20 * (1 - u)), (top[0] + 50 * (1 - u), top[1] + 20 * (1 - u))], 5 * (1 - u * .8),
                  'arm%d' % k, color=mix(WOOD_D, INK, .5), taper=(0, 0))
        for j in range(3):
            pts = [toward((1400 + j * 50, 520), vp, u) for u in np.linspace(0, .92, 12)]
            pts = [(x, y + 26 * math.sin(i / 11 * math.pi * 4) ** 2) for i, (x, y) in enumerate(pts)]
            d.ink(pts, 2.0, 'wire%d' % j, op=.8, taper=(0, .6))

    def mid(d):
        # a streetlamp pool of light on the pavement, a parked car, a mailbox
        lx, ly = 330, 1500
        d.ink([(lx, 2250), (lx, ly)], 10, 'lamp', color=mix(COBALT_D, INK, .5), taper=(0, 0))
        d.shape([(lx - 40, ly), (lx + 40, ly), (lx + 26, ly - 50), (lx - 26, ly - 50)], GOLD, 'lamph', 3.0, jit=.3)
        for k, op in ((3.4, .09), (2.2, .14), (1.4, .2)):
            d.path(path_d(ellipse_pts(lx, ly - 20, 60 * k, 60 * k, 30)), '#ffd98a', op)
        d.path(path_d([(lx - 60, ly), (lx + 60, ly), (lx + 330, 2300), (lx - 280, 2300)]), '#ffd98a', .16)
        sparkle(d, lx + 14, ly - 34, 12)
        car = [(980, 2100), (1500, 2100), (1520, 1980), (1420, 1960), (1340, 1860), (1120, 1860), (1050, 1960), (970, 1990)]
        contact_shadow(d, 1240, 2112, 300, 26, mix(COBALT_D, INK, .6), 'carsh')
        d.shape(car, mix(RED_D, COBALT_D, .35), 'car', 4.0, jit=.6)
        d.shape([(1140, 1876), (1330, 1876), (1390, 1956), (1080, 1956)], mix(COBALT_L, CREAM, .3), 'carw', 2.6, jit=.3)
        d.ink([(1230, 1876), (1230, 1956)], 3, 'carp', taper=(0, 0))
        for x in (1080, 1400):
            d.shape(ellipse_pts(x, 2100, 54, 54, 18), INK, 'tyre%d' % x, 3, jit=.3)
            d.shape(ellipse_pts(x, 2100, 22, 22, 12), mix(CREAM, COBALT, .4), 'hub%d' % x, 2, jit=.1)
        d.shape([(560, 2200), (640, 2200), (640, 2060), (560, 2060)], COBALT, 'mailb', 3.0, jit=.3)
        d.shape([(552, 2066), (648, 2066), (600, 2020)], mix(COBALT, INK, .3), 'mailt', 2.4, jit=.2)

    return dict(sky=(sky, 0.15), back=(back, 0.55), mid=(mid, 0.9))
