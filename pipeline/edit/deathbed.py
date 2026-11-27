"""Napoleon's deathbed at Longwood: a body under the blanket, hands folded on the chest, the bicorne at his feet.
Two world-space images (2000x3000, set units x1.25) that line up with the bedroom set and the lying head
(head actor at world (600, 1650), scale 0.55, rotated -pi/2 + 0.12):
  bedding()  drawn UNDER the actors (blanket over the body, hat)
  hands()    drawn just AFTER the head (turned-down sheet across the chest, folded hands)"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np
from PIL import Image
from kit.ink import *
from kit.hands import hand

CACHE = os.path.join(os.path.dirname(__file__), '..', 'cache')
SHAFT = [(980, 560), (1360, 560), (840, 2400), (0, 2400)]       # the moon shaft from the bedroom window (set units)


def _two_tone(d, P, base, lit, seed, w=4.4, jit=2.0):
    """flat shadow fill + the moonlit part clipped to the shaft, then the ink outline"""
    from sets.sets import tone
    Q = d.fill(P, tone(base, 'nshad'), seed, jit)
    cid = d.clip(SHAFT)
    d.path(path_d(Q), tone(lit, 'nlit'), clip=cid)
    d.outline(np.asarray(Q), w, seed + 'o', 3)
    return Q


def _bedding(d):
    from sets.sets import tone
    from cast.napoleon import draw_bicorne
    # blanket over the body: chest rise, round belly, legs, toes; drape falls over the front of the camp bed
    top = [(470, 1262), (520, 1222), (600, 1196), (680, 1186), (740, 1150), (810, 1118), (880, 1120), (940, 1160),
           (990, 1232), (1060, 1262), (1130, 1258), (1180, 1226), (1210, 1180), (1238, 1186), (1258, 1236), (1290, 1300)]
    front = [(1300, 1440), (1290, 1600), (1180, 1640), (900, 1650), (600, 1640), (480, 1610), (460, 1440)]
    blanket = top + front
    Q = _two_tone(d, blanket, COBALT_L, COBALT, 'dbbl', 4.6, 2.0)
    dash_rows(d, Q, 20, 8, 12, 0.05, 'dbwool', 2.0, color=tone(CREAM, 'nshad'), op=.45, tilt=0.6)
    # where the drape breaks over the mattress edge + hanging folds
    d.ink([(462, 1440), (700, 1452), (1000, 1446), (1298, 1440)], 3.4, 'dbedge', taper=(.1, .1))
    for k, x in enumerate((560, 700, 860, 1020, 1170)):
        d.ink([(x, 1460), (x - 8, 1540), (x + 4, 1630)], 2.8, 'dbfold%d' % k, taper=(.2, .6))
    # body folds: under the chest, round the belly, between the legs
    d.ink([(640, 1232), (700, 1300), (720, 1400)], 2.6, 'dbf1', taper=(.4, .7))
    d.ink([(800, 1204), (860, 1290), (880, 1400)], 2.6, 'dbf2', taper=(.4, .7))
    d.ink([(940, 1246), (1050, 1320), (1150, 1300)], 2.4, 'dbf3', taper=(.4, .4))
    d.ink([(1200, 1240), (1220, 1330)], 2.4, 'dbf4', taper=(.3, .7))
    # his hat, left resting at his feet
    d.items.append('<g transform="translate(990,1160) rotate(7) scale(0.36)">')
    draw_bicorne(d, 'dbhat', 0)
    d.items.append('</g>')


def _hands(d):
    # turned-down sheet across the chest (lies over the neck end of the head)
    sheet = [(468, 1262), (530, 1222), (552, 1250), (562, 1440), (556, 1612), (476, 1606), (462, 1440)]
    _two_tone(d, sheet, CREAM, CREAM, 'dbsheet', 4.0, 1.0)
    for k in range(3):
        d.fine([(500 + k * 18, 1300), (504 + k * 18, 1420)], 2.2, 'dbsf%d' % k, taper=(.3, .3))


def _img(name, fn):
    from kit.cachever import PROPS
    fp = os.path.join(CACHE, 'prop_%s@%s.png' % (name, PROPS()))
    if os.path.exists(fp):
        im = Image.open(fp); im.load(); return im
    d = Doc(1600, 2400)
    fn(d)
    im = raster(d, 1.25)
    im.save(fp)
    return im


def bedding():
    return _img('db_bedding', _bedding)


def hands():
    return _img('db_hands', _hands)


if __name__ == '__main__':
    from sets.loader import SetLayers
    L = SetLayers('bedroom')
    im = Image.new('RGBA', (2000, 3000), (0, 0, 0, 255))
    for k in L.layers():
        if k != 'fg':
            im.alpha_composite(L.img[k])
    im.alpha_composite(bedding()); im.alpha_composite(hands())
    im.crop((200, 1200, 1800, 2200)).resize((800, 500), Image.LANCZOS).save(
        os.path.join(os.path.dirname(__file__), '..', 'out', '_bed.png'))
