"""St Helena at night: the establishing shot (cliffs, Longwood House, gumwoods, guard ship, moon path)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np
from PIL import Image
from kit.ink import *

CACHE = os.path.join(os.path.dirname(__file__), '..', 'cache')


def _draw(d):
    from sets.sets import moon, stars, PINK_LIT
    W, H = 1600, 2400
    d.path(path_d([(0, 0), (W, 0), (W, H), (0, H)]), mix(COBALT_D, INK, .3))
    d.path(path_d([(0, 1060), (W, 1060), (W, 1440), (0, 1440)]), mix(mix(COBALT_D, INK, .3), COBALT, .22))   # flat glow band at the horizon
    stars(d, 120, (0, 0, W, 900), 'shstars')
    moon(d, 1190, 470, 64, 'shmoon')
    r = rng('shmain')
    # far headlands, hazy
    d.shape([(0, 1260), (90, 1180), (200, 1210), (330, 1130), (420, 1190), (420, 1480), (0, 1480)],
            mix(COBALT, COBALT_D, .45), 'shfar', 3.0, jit=3)
    d.shape([(1250, 1240), (1380, 1160), (1500, 1200), (1600, 1150), (1600, 1480), (1250, 1480)],
            mix(COBALT, COBALT_D, .45), 'shfar2', 3.0, jit=3)
    # sea with wave dashes and the moon path
    sea = [(0, 1440), (W, 1440), (W, H), (0, H)]
    d.path(path_d(sea), mix(COBALT, COBALT_D, .55))
    dash_rows(d, sea, 26, 18, 30, 0.0, 'shwave', 2.2, color=mix(COBALT_L, COBALT, .4), op=.7, tilt=0.0)
    for i in range(70):
        y = 1460 + i * 13 + r.uniform(-4, 4)
        w = 20 + i * 2.2 * r.uniform(.5, 1.4)
        x = 1190 + r.uniform(-1, 1) * (30 + i * 2.5)
        d.ink([(x - w / 2, y), (x + w / 2, y + r.uniform(-1, 1))], 3.0, r, color='#f7e9d0', op=.85, taper=(.3, .3))
    # the island: steep volcanic cliffs with a plateau on top
    isl = [(300, 1500), (330, 1300), (380, 1180), (430, 1120), (520, 1090), (600, 1060), (760, 1048), (900, 1052),
           (1040, 1060), (1120, 1090), (1180, 1140), (1230, 1240), (1270, 1360), (1300, 1500)]
    Q = d.fill(isl, mix(COBALT_D, INK, .4), 'shisl', 4)
    light_split(d, Q, mix(PINK_LIT, COBALT, .55), -1.95, 70, 'shlit')        # moon on the right lights the east face
    for k in range(9):                                                         # strata: broken course lines
        y = 1150 + k * 38
        x0 = 360 + k * 6 + r.uniform(-20, 20); x1 = 1240 - k * 4 + r.uniform(-30, 30)
        segs = int(r.integers(2, 4))
        for j in range(segs):
            a = x0 + (x1 - x0) * j / segs + r.uniform(0, 40); b = a + (x1 - x0) / segs * r.uniform(.4, .8)
            d.ink([(a, y + r.uniform(-6, 6)), (b, y + r.uniform(-6, 6))], 2.6, r, op=.8, taper=(.2, .3), wob=1.5)
    for k, x in enumerate((430, 560, 720, 880, 1010, 1150)):
        cracks(d, (x, 1110 + (k % 2) * 30), math.pi / 2 + r.uniform(-.25, .25), 260, 'shcr%d' % k, 2, 2.4)
    ticks(d, Q, 260, 18, math.pi / 2, 'shit', 2.4, mix(COBALT, INK, .1), op=.6, spread=.2)
    d.outline(np.asarray(Q), 4.6, 'shislo', 3)
    for i in range(26):                                                        # surf at the foot of the cliffs
        x = 300 + i * 39
        d.ink([(x, 1494 + r.uniform(-4, 4)), (x + 24, 1490 + r.uniform(-4, 4))], 3.2, r, color=CREAM, op=.85, taper=(.3, .3))
    for i in range(70):                                                        # plateau grass
        x = 450 + i * 10
        d.ink([(x, 1056), (x + r.uniform(-3, 3), 1040 - r.uniform(0, 14))], 2.0, r, color=mix(COBALT_D, INK, .2), taper=(.0, .9))
    # gumwood trees bent by the trade wind
    for k, (tx, ty, s) in enumerate(((520, 1084, 1.0), (1080, 1074, .85))):
        d.ink([(tx, ty), (tx + 10 * s, ty - 60 * s), (tx + 40 * s, ty - 110 * s), (tx + 70 * s, ty - 130 * s)], 9 * s, r,
              color=mix(WOOD_D, INK, .5), taper=(.0, .5))
        can = [(tx - 30 * s, ty - 120 * s), (tx + 40 * s, ty - 170 * s), (tx + 140 * s, ty - 160 * s),
               (tx + 170 * s, ty - 130 * s), (tx + 90 * s, ty - 110 * s), (tx + 20 * s, ty - 104 * s)]
        Pc = jitter_closed(can, rng('shtj%d' % k), 4)
        d.fill(Pc, mix(COBALT_D, INK, .25), 'shtc%d' % k, .5, smooth=False)
        ticks(d, Pc, 30, 10, 2.6, 'shtt%d' % k, 2.0, mix(COBALT, COBALT_D, .3), op=.8, spread=.4)
        d.outline(np.asarray(Pc), 3.4, 'shtco%d' % k, 2)
    # Longwood House: long low house, veranda, chimney, one lit window
    hx0, hx1, hy = 640, 990, 1052
    wall = [(hx0, hy), (hx1, hy), (hx1, hy - 62), (hx0, hy - 62)]
    d.shape(wall, mix(PINK_LIT, COBALT, .35), 'lwwall', 3.6, jit=.4)
    light_split(d, wall, mix(COBALT, COBALT_D, .3), -2.4, 40, 'lwws')
    roof = [(hx0 - 18, hy - 60), (hx1 + 18, hy - 60), (hx1 - 20, hy - 104), (hx0 + 20, hy - 104)]
    d.shape(roof, mix(COBALT_D, INK, .55), 'lwroof', 3.6, jit=.4)
    dash_rows(d, roof, 9, 10, 6, 0.0, 'lwtile', 1.6, color=mix(COBALT, INK, .3), op=.8, tilt=0.0)
    d.shape([(700, hy - 100), (722, hy - 100), (722, hy - 140), (700, hy - 140)], mix(COBALT_D, INK, .5), 'lwch', 3, jit=.2)
    for k in range(6):
        x = hx0 + 22 + k * 56
        lit = k == 3
        d.shape([(x, hy - 46), (x + 26, hy - 46), (x + 26, hy - 14), (x, hy - 14)],
                '#ffd98a' if lit else mix(COBALT_D, INK, .35), 'lwwin%d' % k, 2.2, jit=.15, breaks=1)
        d.ink([(x + 13, hy - 46), (x + 13, hy - 14)], 1.6, r, taper=(0, 0))
        if lit:
            for kk, op in ((3.4, .10), (2.2, .16)):
                d.path(path_d(ellipse_pts(x + 13, hy - 30, 16 * kk, 14 * kk, 20)), '#ffd98a', op)
    for k in range(8):                                                         # veranda posts
        x = hx0 + 6 + k * 49
        d.ink([(x, hy), (x, hy - 58)], 2.4, r, taper=(0, 0))
    # sentry box and the British flag: he is a prisoner here
    d.shape([(1010, hy + 4), (1036, hy + 4), (1036, hy - 44), (1010, hy - 44)], mix(RED, COBALT_D, .35), 'sentry', 2.6, jit=.2)
    d.ink([(1150, 1090), (1150, 920)], 3, r, taper=(0, 0))
    d.shape([(1150, 922), (1222, 930), (1214, 962), (1150, 958)], mix(RED, COBALT_D, .3), 'ukflag', 2.6, jit=.3)
    d.ink([(1150, 940), (1218, 946)], 3.4, r, color=mix(CREAM, COBALT, .3), taper=(0, 0))
    # British guard ship at anchor in the bay, stern lantern lit
    sx, sy = 170, 1590
    d.shape([(sx - 120, sy - 20), (sx + 130, sy - 20), (sx + 100, sy + 26), (sx - 96, sy + 26)], mix(COBALT_D, INK, .55),
            'shiph', 3.4, jit=.5)
    d.ink([(sx - 100, sy - 2), (sx + 110, sy - 2)], 2.4, r, color=mix(CREAM, COBALT, .4), taper=(0, 0))
    for k, (mx, mh) in enumerate(((sx - 50, 190), (sx + 40, 220))):
        d.ink([(mx, sy - 20), (mx, sy - 20 - mh)], 3.2, r, taper=(0, .1))
        for j in range(3):
            yy = sy - 60 - j * 55
            d.fill([(mx - 34 + j * 6, yy), (mx + 34 - j * 6, yy), (mx + 26 - j * 6, yy + 12), (mx - 26 + j * 6, yy + 12)],
                   mix(CREAM, COBALT, .45), 'shipsail%d%d' % (k, j), .5)
            d.ink([(mx - 40 + j * 6, yy), (mx + 40 - j * 6, yy)], 2.4, r, taper=(.1, .1))
    d.ink([(sx - 120, sy - 20), (sx + 150, sy - 210)], 1.6, r, op=.7, taper=(0, 0))
    d.fill(ellipse_pts(sx + 118, sy - 34, 7, 8, 8), '#ffd98a', 'shiplamp', .2)
    for kk, op in ((3.0, .12), (1.8, .2)):
        d.path(path_d(ellipse_pts(sx + 118, sy - 34, 12 * kk, 12 * kk, 16)), '#ffd98a', op)
    # foreground: dark rocks on our headland
    fg = [(0, 1900), (160, 1850), (330, 1880), (470, 1960), (560, 2080), (600, 2400), (0, 2400)]
    d.shape(fg, mix(COBALT_D, INK, .65), 'shfg', 4.4, jit=3)
    ticks(d, fg, 120, 22, 1.2, 'shfgt', 2.6, mix(COBALT, INK, .25), op=.7, spread=.5)
    fg2 = [(1180, 2400), (1260, 2120), (1380, 2040), (1520, 2010), (1600, 2030), (1600, 2400)]
    d.shape(fg2, mix(COBALT_D, INK, .65), 'shfg2', 4.4, jit=3)
    ticks(d, fg2, 90, 22, 1.9, 'shfg2t', 2.6, mix(COBALT, INK, .25), op=.7, spread=.5)


def image():
    """2000x3000 world image (set units x1.25)"""
    from kit.cachever import PROPS
    fp = os.path.join(CACHE, 'prop_sthelena@%s.png' % PROPS())
    if os.path.exists(fp):
        im = Image.open(fp); im.load(); return im
    d = Doc(1600, 2400)
    _draw(d)
    im = raster(d, 1.25)
    im.save(fp)
    return im


if __name__ == '__main__':
    image().resize((500, 750), Image.LANCZOS).save(os.path.join(os.path.dirname(__file__), '..', 'out', '_sth.png'))
