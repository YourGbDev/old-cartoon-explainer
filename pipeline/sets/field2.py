"""Battlefield v2: Austerlitz (2 Dec 1805, the sun breaking through fog over the Pratzen Heights) and Waterloo
(rain, mud, a walled farm, redcoat lines). Same layout, two moods. Set units 1600x2400, horizon high (~y 960)
so the whole frame is world, not empty sky.
Layers: sky (0.15) / back (0.45: ridge, village, armies, fog) / mid (0.85: command post, ground) / fg (1.4)."""
import math
import numpy as np
from kit.ink import *
from sets.sets import tone, rect, grain, contact_shadow, SW, SH

SUN = 'sun'


def _m(mood):
    return 'warm' if mood == SUN else 'cool'


# ------------------------------------------------------------------ small parts
def soldier(d, x, y, h, coat, belt=CREAM, hat=INK, seed='s', bayonet=True, plume=None):
    """a tiny marching soldier: block body, cross belts, head, shako, musket tick"""
    w = h * 0.42
    d.fill([(x - w / 2, y - h * .78), (x + w / 2, y - h * .78), (x + w / 2, y - h * .2), (x - w / 2, y - h * .2)], coat, seed + 'b', .3,
           smooth=False)
    d.ink([(x - w / 2, y - h * .76), (x + w / 2, y - h * .3)], max(1.2, h * .06), seed + 'x', color=belt, taper=(0, 0))
    d.fill([(x - w * .35, y - h * .2), (x - w * .05, y - h * .2), (x - w * .1, y), (x - w * .4, y)], mix(CREAM, INK, .15), seed + 'l1', .2, smooth=False)
    d.fill([(x + w * .05, y - h * .2), (x + w * .35, y - h * .2), (x + w * .4, y), (x + w * .1, y)], mix(CREAM, INK, .15), seed + 'l2', .2, smooth=False)
    d.fill(ellipse_pts(x, y - h * .86, w * .32, w * .32, 8), SKIN, seed + 'h', .2)
    d.fill([(x - w * .34, y - h * .92), (x + w * .34, y - h * .92), (x + w * .3, y - h * 1.12), (x - w * .3, y - h * 1.12)], hat, seed + 'hat', .2,
           smooth=False)
    if plume:
        d.fill(ellipse_pts(x, y - h * 1.18, w * .12, h * .1, 6), plume, seed + 'pl', .2)
    if bayonet:
        d.ink([(x + w * .55, y - h * .25), (x + w * .6, y - h * 1.3)], max(1.0, h * .045), seed + 'm', taper=(0, .4))


def column(d, x0, y0, rows, cols, h, dx, dy, coat, seed, belt=CREAM, hat=INK, plume=None, banner=None, row_shift=0.0):
    """a marching column, rows going away from us (smaller, higher)"""
    for r in range(rows):
        k = 1 - r * 0.06
        for c in range(cols):
            x = x0 + c * dx * k + r * row_shift
            y = y0 - r * dy
            soldier(d, x, y, h * k, coat, belt, hat, '%s%d_%d' % (seed, r, c), plume=plume)
    if banner:
        bx, by = x0 + cols * dx * .5, y0 - h * 1.4
        d.ink([(bx, y0 - h * .3), (bx, by - h * .9)], max(1.4, h * .07), seed + 'pole', taper=(0, 0))
        colors = banner
        fw = h * .9
        for i, c in enumerate(colors):
            d.fill([(bx + i * fw / 3, by - h * .9), (bx + (i + 1) * fw / 3, by - h * .9 + 2), (bx + (i + 1) * fw / 3, by - h * .3 + 2),
                    (bx + i * fw / 3, by - h * .3)], c, seed + 'bn%d' % i, .3, smooth=False)
        d.outline(np.array([(bx, by - h * .9), (bx + fw, by - h * .88), (bx + fw, by - h * .28), (bx, by - h * .3)], float),
                  max(1.4, h * .06), seed + 'bno', 1)


def poplar(d, x, y, h, color, seed):
    P = ellipse_pts(x, y - h * .55, h * .13, h * .5, 14)
    d.fill(P, color, seed, .8)
    ticks(d, P, 10, h * .12, math.pi / 2, seed + 't', 1.6, mix(color, INK, .35), op=.8, spread=.2)
    d.outline(P, 2.4, seed + 'o', 2)
    d.ink([(x, y - h * .06), (x, y)], 2.2, seed + 'tr', taper=(0, 0))


def puff(d, x, y, r, color, seed, op=1.0):
    for i, (ox, oy, rr) in enumerate(((0, 0, 1), (-.8, .25, .7), (.8, .2, .75), (-.3, -.45, .7), (.4, -.4, .6))):
        P = ellipse_pts(x + ox * r, y + oy * r, r * rr, r * rr * .85, 14)
        d.fill(P, color, '%sp%d' % (seed, i), .8, op=op)
    d.outline(ellipse_pts(x, y - r * .1, r * 1.55, r * 1.05, 22), 2.0, seed + 'o', 3, color=mix(INK, color, .4))


def onion_church(d, x, y, s, wall, roof, seed):
    d.shape([(x - 40 * s, y), (x + 40 * s, y), (x + 40 * s, y - 70 * s), (x - 40 * s, y - 70 * s)], wall, seed + 'n', 2.4, jit=.3)
    d.shape([(x + 40 * s, y), (x + 120 * s, y), (x + 120 * s, y - 50 * s), (x + 40 * s, y - 50 * s)], wall, seed + 'nave', 2.4, jit=.3)
    d.shape([(x + 36 * s, y - 50 * s), (x + 124 * s, y - 50 * s), (x + 80 * s, y - 80 * s)], roof, seed + 'nr', 2.4, jit=.3)
    d.shape([(x - 22 * s, y - 70 * s), (x + 22 * s, y - 70 * s), (x + 22 * s, y - 120 * s), (x - 22 * s, y - 120 * s)], wall, seed + 't', 2.2, jit=.2)
    bulb = [(x - 30 * s, y - 130 * s), (x - 20 * s, y - 150 * s), (x, y - 172 * s), (x + 20 * s, y - 150 * s), (x + 30 * s, y - 130 * s),
            (x + 18 * s, y - 120 * s), (x - 18 * s, y - 120 * s)]
    d.shape(bulb, roof, seed + 'b', 2.2, jit=.4)
    d.ink([(x, y - 172 * s), (x, y - 200 * s)], 2.2, seed + 'sp', taper=(0, 0))
    d.ink([(x - 8 * s, y - 190 * s), (x + 8 * s, y - 190 * s)], 2.0, seed + 'cr', taper=(0, 0))
    d.fill([(x - 8 * s, y - 108 * s), (x + 8 * s, y - 108 * s), (x + 8 * s, y - 88 * s), (x - 8 * s, y - 88 * s)], INK, seed + 'w', .1)


def cottage(d, x, y, s, wall, roof, seed):
    d.shape([(x, y), (x + 90 * s, y), (x + 90 * s, y - 40 * s), (x, y - 40 * s)], wall, seed + 'w', 2.2, jit=.3)
    d.shape([(x - 8 * s, y - 38 * s), (x + 98 * s, y - 38 * s), (x + 70 * s, y - 70 * s), (x + 20 * s, y - 70 * s)], roof, seed + 'r', 2.2, jit=.3)
    dash_rows(d, [(x - 4 * s, y - 40 * s), (x + 94 * s, y - 40 * s), (x + 68 * s, y - 68 * s), (x + 22 * s, y - 68 * s)], 7 * s, 8 * s, 5 * s,
              0, seed + 'th', 1.4, color=mix(roof, INK, .4), op=.8, tilt=0)
    d.fill([(x + 20 * s, y - 28 * s), (x + 34 * s, y - 28 * s), (x + 34 * s, y - 14 * s), (x + 20 * s, y - 14 * s)], INK, seed + 'wi', .1)


def windmill(d, x, y, s, wall, seed, ang=0.4):
    d.shape([(x - 30 * s, y), (x + 30 * s, y), (x + 20 * s, y - 110 * s), (x - 20 * s, y - 110 * s)], wall, seed + 'b', 2.4, jit=.4)
    d.shape([(x - 26 * s, y - 108 * s), (x + 26 * s, y - 108 * s), (x, y - 140 * s)], mix(wall, INK, .4), seed + 'r', 2.2, jit=.3)
    hx, hy = x, y - 118 * s
    for k in range(4):
        a = ang + k * math.pi / 2
        ex, ey = hx + math.cos(a) * 110 * s, hy + math.sin(a) * 110 * s
        nx, ny = -math.sin(a) * 16 * s, math.cos(a) * 16 * s
        d.shape([(hx + math.cos(a) * 20 * s, hy + math.sin(a) * 20 * s), (ex, ey), (ex + nx, ey + ny),
                 (hx + math.cos(a) * 20 * s + nx, hy + math.sin(a) * 20 * s + ny)], mix(CREAM, wall, .3), seed + 's%d' % k, 2.0, jit=.2)
        d.ink([(hx, hy), (ex, ey)], 2.2, seed + 'sl%d' % k, taper=(0, 0))


def wheel(d, x, y, r, color, seed):
    d.shape(ellipse_pts(x, y, r, r, 22), color, seed, 3.2, jit=.4)
    d.fill(ellipse_pts(x, y, r * .72, r * .72, 20), mix(color, INK, .25), seed + 'in', .3)
    for k in range(10):
        a = k * math.pi / 5
        d.ink([(x, y), (x + math.cos(a) * r * .9, y + math.sin(a) * r * .9)], 2.6, '%ss%d' % (seed, k), taper=(.1, .1))
    d.shape(ellipse_pts(x, y, r * .18, r * .18, 10), GOLD, seed + 'hub', 2.0, jit=.2)


def tricolour(d, x, y, w, h, seed, ripple=10):
    for i, c in enumerate((COBALT, CREAM, RED)):
        x0, x1 = x + i * w / 3, x + (i + 1) * w / 3
        d.fill([(x0, y + ripple * math.sin(i)), (x1, y + ripple * math.sin(i + 1)), (x1, y + h + ripple * math.sin(i + 1)),
                (x0, y + h + ripple * math.sin(i))], c, seed + 'c%d' % i, .4, smooth=False)
    P = np.array([(x, y), (x + w / 3, y + ripple * math.sin(1)), (x + 2 * w / 3, y + ripple * math.sin(2)), (x + w, y + ripple * math.sin(3)),
                  (x + w, y + h + ripple * math.sin(3)), (x + 2 * w / 3, y + h + ripple * math.sin(2)), (x + w / 3, y + h + ripple * math.sin(1)),
                  (x, y + h)], float)
    d.outline(P, 3.2, seed + 'o', 2)
    for k in range(3):
        d.fine([(x + w * (.2 + k * .3), y + 8), (x + w * (.25 + k * .3), y + h - 8)], 2.0, seed + 'f%d' % k)


def drum(d, x, y, s, seed, lying=False):
    if lying:
        body = [(x - 50 * s, y - 34 * s), (x + 50 * s, y - 34 * s), (x + 50 * s, y + 34 * s), (x - 50 * s, y + 34 * s)]
        d.shape(body, COBALT, seed + 'b', 3.0, jit=.3)
        d.shape(ellipse_pts(x + 50 * s, y, 16 * s, 34 * s, 16), CREAM, seed + 'h', 2.6, jit=.2)
        for k in range(5):
            d.ink([(x - 46 * s + k * 22 * s, y - 32 * s), (x - 36 * s + k * 22 * s, y + 32 * s)], 2.0, seed + 'z%d' % k, color=GOLD, taper=(0, 0))
        return
    d.shape([(x - 40 * s, y), (x + 40 * s, y), (x + 40 * s, y - 60 * s), (x - 40 * s, y - 60 * s)], COBALT, seed + 'b', 3.0, jit=.3)
    d.shape(ellipse_pts(x, y - 60 * s, 40 * s, 12 * s, 16), CREAM, seed + 'h', 2.6, jit=.2)
    for k in range(4):
        d.ink([(x - 38 * s + k * 26 * s, y - 56 * s), (x - 26 * s + k * 26 * s, y - 4 * s)], 2.0, seed + 'z%d' % k, color=GOLD, taper=(0, 0))
    d.shape([(x - 42 * s, y - 8 * s), (x + 42 * s, y - 8 * s), (x + 42 * s, y), (x - 42 * s, y)], RED, seed + 'r', 2.0, jit=.1)


def barrel(d, x, y, s, seed):
    P = [(x - 30 * s, y), (x + 30 * s, y), (x + 36 * s, y - 40 * s), (x + 30 * s, y - 80 * s), (x - 30 * s, y - 80 * s), (x - 36 * s, y - 40 * s)]
    d.shape(P, WOOD, seed, 3.0, jit=.4)
    for k in (18, 62):
        d.ink([(x - 34 * s, y - k * s), (x + 34 * s, y - k * s)], 2.4, seed + 'h%d' % k, color=INK, taper=(0, 0))
    wood_grain(d, P, seed + 'g', 6, 16)


# ------------------------------------------------------------------ layers
def f_sky(d, mood=SUN):
    if mood == SUN:
        bands = ((0, 380, mix(COBALT_L, CREAM, .3)), (380, 700, mix(COBALT_L, CREAM, .55)), (700, 1000, mix(CREAM, GOLD, .28)))
    else:
        bands = ((0, 420, mix(COBALT_D, CREAM, .2)), (420, 760, mix(COBALT, CREAM, .28)), (760, 1000, mix(COBALT_L, CREAM, .35)))
    d.path(path_d(rect(0, 0, SW, SH)), bands[-1][2])
    for y0, y1, c in bands:
        d.path(path_d(rect(0, y0, SW, y1)), c)
    if mood == SUN:
        sx, sy = 1180, 760
        for k in range(14):                                  # flat sun rays: alternating wedges
            if k % 2:
                continue
            a0, a1 = -math.pi + k * math.pi / 14, -math.pi + (k + 1) * math.pi / 14
            d.path(path_d([(sx, sy), (sx + math.cos(a0) * 1500, sy + math.sin(a0) * 1500), (sx + math.cos(a1) * 1500, sy + math.sin(a1) * 1500)]),
                   '#fff6d8', .16)
        for k, op in ((3.2, .12), (2.2, .2), (1.5, .3)):
            d.path(path_d(ellipse_pts(sx, sy, 80 * k, 80 * k, 40)), '#fff0c8', op)
        d.shape(ellipse_pts(sx, sy, 80, 80, 30), '#fff4d6', 'sun', 3.0, jit=.4, breaks=2)
        clouds = ((260, 360, 300, 34), (620, 250, 220, 26), (1000, 470, 260, 30), (300, 600, 180, 22), (1420, 330, 200, 26))
        ccol = mix(CREAM, COBALT_L, .25)
    else:
        clouds = ((200, 200, 420, 90), (700, 340, 520, 110), (1300, 180, 420, 90), (400, 560, 380, 70), (1150, 620, 420, 80))
        ccol = mix(COBALT_D, CREAM, .32)
    for i, (cx, cy, w, h) in enumerate(clouds):              # long flat stratus with an ink rim
        P = [(cx - w, cy), (cx - w * .7, cy - h * .7), (cx - w * .2, cy - h), (cx + w * .3, cy - h * .8), (cx + w * .8, cy - h * .5),
             (cx + w, cy), (cx + w * .6, cy + h * .35), (cx - w * .6, cy + h * .35)]
        d.shape(P, ccol, 'cl%d%s' % (i, mood), 2.8, jit=3, breaks=2)
        if mood != SUN:
            dash_rows(d, P, 18, 14, 18, 0.0, 'clr%d' % i, 1.8, color=mix(COBALT_D, INK, .2), op=.5, tilt=0)
    # far blue hills, aerial perspective
    far = [(0, 960), (220, 900), (420, 930), (640, 880), (900, 920), (1150, 870), (1400, 910), (1600, 880), (1600, 1100), (0, 1100)]
    d.shape(far, mix(COBALT_L, CREAM, .45 if mood == SUN else .3), 'farh' + mood, 2.6, jit=3)


def f_back(d, mood=SUN):
    m = _m(mood)
    # Pratzen ridge (Austerlitz) / Mont-Saint-Jean ridge (Waterloo)
    ridge = [(0, 1010), (180, 960), (420, 940), (700, 970), (900, 940), (1150, 950), (1400, 930), (1600, 960), (1600, 1260), (0, 1260)]
    rc = tone(mix(GOLD, COBALT_L, .45), m) if mood == SUN else tone(mix(COBALT_L, WOOD, .3), m)
    Q = d.shape(ridge, rc, 'ridge' + mood, 3.2, jit=3)
    dash_rows(d, Q, 16, 10, 16, 0.0, 'ridgeg' + mood, 1.6, color=mix(rc, INK, .3), op=.6, tilt=-1.2)
    for k in range(9):                                       # poplar rows along the roads
        poplar(d, 520 + k * 34, 968 + (k % 2) * 4, 70, tone(mix(COBALT_D, GOLD, .25), m), 'pop%d%s' % (k, mood))
    if mood == SUN:
        onion_church(d, 1180, 948, 0.75, tone(CREAM, m), tone(mix(COBALT_D, INK, .2), m), 'church')
        for k, x in enumerate((1010, 1300, 1390, 940)):
            cottage(d, x, 958 + (k % 2) * 6, 0.7, tone(CREAM, m), tone(mix(WOOD, RED, .3), m), 'cot%d' % k)
        windmill(d, 260, 968, 0.75, tone(mix(CREAM, WOOD, .3), m), 'mill')
        enemy_coat, enemy_hat = tone(mix(CREAM, COBALT_L, .2), m), tone(INK, m)
    else:
        # walled farm (Hougoumont / La Haye Sainte): long wall, gate, barns, a smoking roof
        d.shape([(980, 965), (1460, 965), (1460, 920), (980, 920)], tone(mix(CREAM, WOOD, .35), m), 'farmw', 3.0, jit=.6)
        masonry(d, 980, 920, 1460, 965, 12, 30, 'farmm', 1.4, color=mix(INK, CREAM, .3), op=.7)
        for k, x in enumerate((1020, 1180, 1330)):
            cottage(d, x, 922, 0.9, tone(mix(CREAM, WOOD, .3), m), tone(mix(RED, INK, .4), m), 'barn%d' % k)
        d.shape([(1200, 965), (1250, 965), (1250, 930), (1200, 930)], tone(INK, m), 'gate', 2.4, jit=.2)
        puff(d, 1360, 850, 40, mix(COBALT_D, CREAM, .35), 'farmsmk')
        enemy_coat, enemy_hat = tone(RED, m), tone(INK, m)
    # the enemy lines on the far ridge
    for k in range(4):
        column(d, 90 + k * 380, 1004, 2, 9, 26, 18, 9, enemy_coat, 'en%d%s' % (k, mood), hat=enemy_hat)
    # fog banks lying in the valley (Austerlitz morning fog) / gun smoke drifting (Waterloo)
    fogc = mix(CREAM, COBALT_L, .2) if mood == SUN else mix(COBALT_L, CREAM, .4)
    for k, (x, y, w) in enumerate(((150, 1060, 260), (560, 1080, 320), (1000, 1050, 280), (1400, 1075, 260))):
        P = [(x - w, y + 20), (x - w * .6, y - 18), (x - w * .1, y - 26), (x + w * .5, y - 14), (x + w, y + 20), (x + w * .4, y + 32), (x - w * .5, y + 32)]
        d.fill(P, fogc, 'fog%d%s' % (k, mood), 3, op=.92)
        d.outline(np.asarray(jitter_closed(P, rng('fog%d%s' % (k, mood)), 3)), 2.0, 'fogo%d%s' % (k, mood), 3, color=mix(INK, fogc, .55))
    # nearer hills with our own army marching up them
    hills = [(0, 1150), (300, 1100), (640, 1150), (980, 1090), (1300, 1140), (1600, 1100), (1600, 1460), (0, 1460)]
    hc = tone(mix(GOLD, COBALT_L, .2), m) if mood == SUN else mix(mix(WOOD, COBALT_L, .45), GOLD, .12)
    Q = d.shape(hills, hc, 'hills' + mood, 3.6, jit=3)
    light_split(d, Q, tone(mix(GOLD, COBALT_L, .2), 'cool') if mood == SUN else tone(mix(WOOD, COBALT_D, .4), 'cool'), -0.3, 80, 'hillsh' + mood)
    d.outline(np.asarray(Q), 3.6, 'hillso' + mood, 3)
    dash_rows(d, Q, 22, 10, 16, -0.05, 'hillg' + mood, 1.8, color=mix(hc, INK, .35), op=.6, tilt=-1.2)
    for k, (x, y) in enumerate(((140, 1300), (520, 1260), (900, 1290), (1260, 1250))):   # roads/hedges
        d.ink([(x - 120, y + 30), (x + 160, y - 30)], 3.0, 'hedge%d%s' % (k, mood), color=mix(hc, INK, .45), taper=(.2, .2))
    own = tone(COBALT, m) if mood == SUN else tone(COBALT, m)
    for k, (x, y) in enumerate(((60, 1380), (560, 1350), (1060, 1370))):
        column(d, x, y, 3, 7, 62, 40, 22, own, 'fr%d%s' % (k, mood), hat=tone(INK, m), plume=RED,
               banner=(COBALT, CREAM, RED) if k != 1 else None, row_shift=10)
    # cannon smoke along the ridge
    for k, (x, y, r) in enumerate(((330, 1010, 34), (760, 1000, 40), (1260, 990, 30), (1480, 1170, 36))):
        puff(d, x, y, r, mix(CREAM, COBALT_L, .15) if mood == SUN else mix(COBALT_L, CREAM, .35), 'cs%d%s' % (k, mood), op=.95)


def f_mid(d, mood=SUN):
    m = _m(mood)
    ground = [(0, 1440), (500, 1420), (1000, 1450), (1600, 1430), (1600, SH), (0, SH)]
    gc = tone(mix(GOLD, RED, .32), m) if mood == SUN else mix(WOOD, COBALT_D, .28)      # Waterloo: brown mud
    Q = d.shape(ground, gc, 'ground' + mood, 4.4, jit=3)
    light_split(d, Q, tone(mix(GOLD, RED, .32), 'cool') if mood == SUN else mix(WOOD, COBALT_D, .5), -0.55,
                380 if mood == SUN else 700, 'gsh' + mood)
    # furrows running to a vanishing point on the horizon
    vx, vy = 820, 1300
    for k in range(-9, 10):
        x = 800 + k * 230
        d.ink([(vx + (x - vx) * .12, 1470), (x, SH)], 2.4, 'furrow%d%s' % (k, mood), color=mix(gc, INK, .45), op=.75, taper=(.6, .05))
    dash_rows(d, Q, 34, 12, 26, 0.0, 'gtex' + mood, 2.0, color=tone(GOLD_D, m) if mood == SUN else mix(gc, INK, .4), op=.6, tilt=-1.3)
    if mood == SUN:
        # the frozen Satschan pond: lilac ice, cracks, reeds
        pond = [(0, 1480), (260, 1470), (480, 1500), (520, 1560), (380, 1610), (0, 1620)]
        Pp = d.shape(pond, mix(LILAC, COBALT_L, .3), 'pond', 3.4, jit=2)
        for k, x in enumerate((80, 200, 330, 440)):
            cracks(d, (x, 1540), -0.2 + k * .3, 90, 'ice%d' % k, 2, 1.8)
        sparkle(d, 300, 1520, 12)
        ticks(d, [(0, 1590), (520, 1560), (520, 1640), (0, 1660)], 40, 26, -math.pi / 2, 'reeds', 2.2, mix(WOOD_D, INK, .3), spread=.3)
    else:
        for k, (x, y, w) in enumerate(((300, 1700, 160), (1100, 1820, 200), (700, 2050, 240))):   # muddy puddles
            P = ellipse_pts(x, y, w, w * .22, 20)
            d.shape(P, mix(COBALT_L, CREAM, .3), 'pud%d' % k, 2.6, jit=1)
            d.ink([(x - w * .5, y), (x + w * .3, y - 2)], 2.0, 'pudr%d' % k, color=CREAM, op=.8, taper=(.3, .3))
    # fence along the field edge
    for k in range(9):
        x = 20 + k * 60; y = 1600 + k * 4
        d.shape([(x - 6, y), (x + 6, y), (x + 6, y - 70), (x - 6, y - 70)], tone(WOOD, m), 'fp%d%s' % (k, mood), 2.2, jit=.2)
    d.ink([(10, 1555), (560, 1580)], 3.2, 'fr1' + mood, color=tone(WOOD_D, m), taper=(0, 0))
    d.ink([(10, 1585), (560, 1610)], 3.2, 'fr2' + mood, color=tone(WOOD_D, m), taper=(0, 0))
    # command post: striped tent, drums, the big tricolour, a supply wagon
    tent = [(640, 1760), (720, 1520), (820, 1450), (920, 1520), (1000, 1760)]
    contact_shadow(d, 820, 1770, 220, 26, tone(mix(COBALT_D, INK, .5), m), 'tentsh' + mood)
    Qt = d.shape(tent, tone(CREAM, m), 'tent' + mood, 3.8, jit=1)
    cid = d.clip(Qt); mark = d.begin()
    for k in range(6):
        x = 650 + k * 64
        d.path(path_d([(x, 1760), (x + 30, 1760), (820 + (x + 15 - 820) * .12 + 6, 1450), (820 + (x + 15 - 820) * .12 - 6, 1450)]), tone(COBALT, m))
    d.end_group(mark, clip=cid)
    light_split(d, Qt, tone(mix(CREAM, COBALT, .3), 'cool'), -1.2, 40, 'tentl' + mood)
    d.outline(np.asarray(Qt), 3.8, 'tento' + mood, 3)
    d.shape([(790, 1760), (850, 1760), (840, 1620), (800, 1620)], tone(INK, m), 'tentdoor' + mood, 2.6, jit=.3)
    d.ink([(820, 1450), (820, 1400)], 3.0, 'tentpole' + mood, taper=(0, 0))
    for k, (x, y) in enumerate(((1040, 1800), (1100, 1812), (1068, 1744))):
        drum(d, x, y, .8, 'drum%d%s' % (k, mood))
    d.ink([(1180, 1830), (1180, 1240)], 4.4, 'flagpole' + mood, color=tone(WOOD_D, m), taper=(0, 0))
    tricolour(d, 1182, 1250, 230, 140, 'flag' + mood, ripple=14)
    sparkle(d, 1180, 1236, 12)
    # supply wagon behind the grenadier
    wag = [(1300, 1690), (1590, 1690), (1600, 1620), (1290, 1620)]
    d.shape(wag, tone(WOOD, m), 'wag' + mood, 3.6, jit=.6)
    wood_grain(d, wag, 'wagg' + mood, 14, 24, vertical=False)
    cover = [(1300, 1620), (1340, 1540), (1450, 1500), (1560, 1540), (1600, 1620)]
    Qc = d.shape(cover, tone(CREAM, m), 'wagc' + mood, 3.4, jit=1)
    for k in range(3):
        d.ink([(1360 + k * 80, 1620), (1380 + k * 70, 1520)], 2.4, 'wagr%d%s' % (k, mood), taper=(.2, .2))
    wheel(d, 1350, 1700, 52, tone(WOOD_D, m), 'wagw1' + mood)
    wheel(d, 1550, 1700, 52, tone(WOOD_D, m), 'wagw2' + mood)
    # the cannon (left), shot pile and powder barrels
    contact_shadow(d, 420, 1880, 300, 34, tone(mix(WOOD_D, INK, .55), m), 'cansh2' + mood)
    d.shape([(200, 1760), (620, 1690), (640, 1740), (220, 1820)], tone(COBALT_D, m), 'barrel2' + mood, 4.4, jit=.8)
    d.shape(ellipse_pts(624, 1716, 22, 30, 12), INK, 'muzzle2' + mood, 3, jit=.3)
    d.shape([(230, 1790), (440, 1770), (460, 1850), (200, 1870)], tone(WOOD, m), 'carr2' + mood, 4, jit=.8)
    wheel(d, 360, 1860, 96, tone(WOOD, m), 'cwheel' + mood)
    sparkle(d, 520, 1708, 13)
    for k, (x, y) in enumerate(((640, 1880), (690, 1880), (665, 1846), (740, 1884))):
        d.shape(ellipse_pts(x, y, 24, 24, 14), tone(COBALT_D, m), 'ball%d%s' % (k, mood), 3.0, jit=.3)
    barrel(d, 80, 1900, .9, 'pb1' + mood)
    barrel(d, 150, 1910, .8, 'pb2' + mood)
    grain(d, [(0, 1950), (1600, 1950), (1600, SH), (0, SH)], 220, mix(gc, INK, .4), 'gground' + mood, 22, 0.1, .5, .3, .6)


def f_fg(d, mood=SUN):
    m = _m(mood)
    # a fallen drum and a dropped shako framing the bottom corners, grass tufts
    drum(d, 150, 2290, 1.6, 'fgdrum' + mood, lying=True)
    sh = [(1380, 2330), (1500, 2330), (1490, 2240), (1390, 2240)]
    d.shape(sh, tone(INK, m), 'shako' + mood, 3.6, jit=.4)
    d.shape([(1370, 2330), (1520, 2330), (1530, 2350), (1360, 2350)], tone(INK, m), 'shakob' + mood, 3.0, jit=.3)
    d.shape([(1420, 2270), (1460, 2270), (1450, 2300), (1430, 2300)], GOLD, 'shakop' + mood, 2.0, jit=.1)
    d.shape(ellipse_pts(1440, 2230, 10, 20, 8), RED, 'shakopl' + mood, 2.0, jit=.1)
    for k in range(14):
        x = (30 + k * 38) if k < 7 else (1180 + (k - 7) * 60)
        base = 2400
        hgt = 160 + (k % 3) * 60
        d.fill([(x - 12, base), (x + 4, base - hgt), (x + 14, base)], tone(mix(GOLD, RED, .45), m) if mood == SUN else tone(mix(WOOD, COBALT_D, .3), m),
               'tuft%d%s' % (k, mood), 1)
        d.ink([(x - 3, base), (x + 4, base - hgt * .95)], 2.6, 'tufti%d%s' % (k, mood), taper=(.0, .9))


def battlefield2(mood=SUN):
    return dict(sky=(lambda d: f_sky(d, mood), 0.15), back=(lambda d: f_back(d, mood), 0.45),
                mid=(lambda d: f_mid(d, mood), 0.85), fg=(lambda d: f_fg(d, mood), 1.4))
