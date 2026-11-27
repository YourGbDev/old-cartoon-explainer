"""Props drawn with the same ink kit: crown, Gillray print paper."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from PIL import Image
from kit.ink import *

CACHE = os.path.join(os.path.dirname(__file__), '..', 'cache')


def _cached(name, w, h, fn, scale=2.0):
    fp = os.path.join(CACHE, 'prop_%s.png' % name)
    if os.path.exists(fp):
        im = Image.open(fp); im.load(); return im
    d = Doc(w, h)
    fn(d)
    im = raster(d, scale)
    im.save(fp)
    return im


def _crown(d):
    base = [(30, 150), (270, 150), (262, 200), (38, 200)]
    top = [(30, 150), (40, 50), (90, 110), (150, 30), (210, 110), (260, 50), (270, 150)]
    d.shape(top, GOLD, 'crt', 4.4, jit=.6)
    light_split(d, top, GOLD_D, -1.2, 40, 'crs')
    d.outline(np.array(top, float), 4.4, 'crto', 2)
    d.shape(base, GOLD_D, 'crb', 4.4, jit=.4)
    for k, x in enumerate((80, 150, 220)):
        d.shape(ellipse_pts(x, 175, 14, 12, 10), RED if k != 1 else COBALT, 'crj%d' % k, 2.4, jit=.2, breaks=1)
    for x, y in ((40, 50), (150, 30), (260, 50)):
        d.shape(ellipse_pts(x, y - 8, 10, 10, 10), CREAM, 'crp%d' % x, 2.4, jit=.2, breaks=1)
    sparkle(d, 110, 90, 16)


def crown():
    """RGBA, 300x220 units at 2x"""
    return _cached('crown', 300, 220, _crown)


def _paper(d, W=1080, H=1920):
    d.path(path_d([(0, 0), (W, 0), (W, H), (0, H)]), '#3a2014')
    P = [(40, 60), (W - 40, 40), (W - 30, H - 50), (50, H - 40)]
    d.fill(P, '#efdcb0', 'pap', 3)
    ticks(d, P, 500, 26, 0.0, 'papg', 2.4, '#c9a873', op=.55, spread=.3)
    dots(d, P, 300, 2.6, 'papd', '#b99464', .55)
    # double ruled border like an etched print
    d.outline(np.array([(90, 110), (W - 90, 96), (W - 84, H - 100), (96, H - 92)], float), 5, 'pb1', 4)
    d.outline(np.array([(112, 132), (W - 112, 118), (W - 106, H - 122), (118, H - 114)], float), 2.4, 'pb2', 4)
    # etched title band and scribbled caption lines (Gillray's speech-bubble era hand)
    for i in range(3):
        y = 1660 + i * 44
        d.ink([(220 + i * 30, y), (W - 230 - i * 40, y + 4)], 3, 'ptl%d' % i, taper=(.2, .3), wob=2)
    # cross-hatched ground under the figure
    for i in range(26):
        x = 160 + i * 30
        d.ink([(x, 1560), (x + 60, 1500)], 2.2, 'pgh%d' % i, op=.75, taper=(.3, .3))
    d.ink([(140, 1560), (W - 140, 1556)], 4, 'pgl', taper=(.05, .05))
    # coffee stain + fold crease: an old print
    for k, op in ((1.0, .14), (.86, .1)):
        d.path(path_d(ellipse_pts(860, 300, 120 * k, 110 * k, 30)), '#9b6b38', op)
    d.ink([(W / 2 + 6, 60), (W / 2 - 4, H - 40)], 2.2, 'pfold', color='#b99464', op=.6, taper=(.05, .05))


def paper():
    return _cached('paper', 1080, 1920, _paper, 1.0)
