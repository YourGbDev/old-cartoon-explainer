"""Parametric caricature head: one lumpy mass, small features crowded in the middle, expressions + jaw drop."""
import math
import numpy as np
from .ink import *
from .face import *

EXPR = {
    'neutral': ('open', 'neutral', 'neutral', 0, (0.1, 0)),
    'blink':   ('blink', 'neutral', 'neutral', 0, (0, 0)),
    'anger':   ('angry', 'angry', 'shout', 30, (0, 0.1)),
    'smug':    ('smug', 'smug', 'smirk', 0, (0.6, 0)),
    'joy':     ('happy', 'happy', 'grin', 16, (0, 0)),
    'shock':   ('shock', 'shock', 'open', 42, (0, 0)),
    'grief':   ('sad', 'sad', 'frown', 0, (-0.2, 0.6)),
    'fear':    ('fear', 'fear', 'gasp', 22, (0, 0)),
    'awe':     ('shock', 'shock', 'gasp', 18, (0, -0.4)),
    'focus':   ('angry', 'neutral', 'neutral', 0, (0.4, 0.5)),
    'laugh':   ('happy', 'happy', 'grin', 26, (0, 0)),
    'dead':    ('dead', 'dead', 'neutral', 0, (0, 0)),
}


def build_head(d, spec, expr, sd):
    eyes, brows, mst, drop, look = EXPR[expr]
    drop *= spec.get('drop_k', 1.0)
    cx = spec['cx']; jy = spec['jaw_y']
    J = lambda P: jaw_warp(P, jy, drop, 70, cx, spec.get('halfw', 160))
    if spec.get('back'):
        spec['back'](d, drop, expr)
    for (ex, ey, rx, ry, sg) in spec.get('ears', []):
        if far_ear(sg):
            continue
        ex += TURN[0] * 26
        E = ellipse_pts(ex, ey, rx, ry, 14, rot=sg * .2)
        d.shape(E, SKIN if sg < 0 else SKIN_D, sd + 'ear%d' % sg, 3.6, jit=0.8)
        d.ink([(ex + sg * rx * .2, ey - ry * .5), (ex - sg * rx * .35, ey), (ex + sg * rx * .1, ey + ry * .5)], 2.6,
              sd + 'earin%d' % sg, taper=(.3, .5))
    Q = d.fill(turn_outline(J(spec['outline']), cx), SKIN, sd + 'head', 1.4)
    light_split(d, Q, SKIN_D, -1.35, spec.get('sliver', 170) * 0.8, sd + 'hs')
    if spec.get('shade_band'):
        cidh = d.clip(Q)
        d.path(path_d(jitter_closed(J(spec['shade_band']), rng(sd + 'sb'), 2)), SKIN_D, clip=cidh)
    # no glossy highlights: cheek spots below the eye line become flat red blush, the rest are dropped
    eye_y = spec['eyes'][0][1]
    for (hx, hy, rx, ry, rot) in spec.get('highlights', []):
        if hy > eye_y + 10:
            d.fill(J(ellipse_pts(hx, hy + 10, rx * 1.5, ry * 1.4, 12, rot)), BLUSH, sd + 'hl%d' % hx, 1.2, op=.8)
            if spec['eyes'][1][0] - hx > 0:   # mirror onto the far cheek
                mx = 2 * spec['cx'] - hx
                d.fill(J(ellipse_pts(mx, hy + 10, rx * 1.4, ry * 1.3, 12, -rot)), BLUSH, sd + 'hm%d' % hx, 1.2, op=.8)
    skin_specks(d, Q, 70, sd + 'spk')
    if spec.get('under'):
        spec['under'](d, drop, expr)
    d.outline(Q, 4.6, sd + 'heado', 3)
    for P in spec.get('lines', []):          # structural folds: chins, jowls, skull wrinkles
        d.ink(J(P[0]), P[1], sd + 'ln%d' % int(P[0][0][0] + P[0][0][1]), taper=(.35, .35), color=P[2] if len(P) > 2 else INK,
              op=0.72 if (len(P) > 2 and P[2] == FINE) else 1)
    for P in spec.get('pores', []):
        pores(d, J(P), 18, sd + 'po%d' % int(P[0][0]))
    if spec.get('stubble'):
        stubble(d, J(spec['stubble']), int(spec.get('stub_n', 55) * 2.2), sd + 'st', spec.get('stub_len', 6))
    es = spec['eye_s']
    for i, (ex, ey) in enumerate(spec['eyes']):
        sg = -1 if i == 0 else 1
        eye(d, ex, ey, es, eyes, sg, sd + 'e%d' % sg, look=look, skin=SKIN if sg < 0 else SKIN_D, bags=spec.get('bags', 2))
        brow(d, ex, ey - es * spec.get('brow_dy', 1.6), es * 1.05, brows, sg, sd + 'b%d' % sg,
             color=spec.get('brow_color', INK), thick=spec.get('brow_w', 7), hair=spec.get('brow_hair', False))
    nx, ny, ns, nk = spec['nose']
    nose_lump(d, nx, ny, ns, sd + 'nose', SKIN, nk, 1)
    if spec.get('folds', True):
        mx, my, ms = spec['mouth']
        nasolabial(d, nx, ny + ns * .5, spec.get('fold_s', 50), 1.0, sd + 'nl', smile=0.6 if mst in ('grin', 'smirk') else 0)
    mx, my, ms = spec['mouth']
    mouth(d, mx, my, ms * (spec.get('grin_k', 1.2) * 1.15 if mst == 'grin' else 1.4 if mst in ('open', 'shout', 'gasp') else 1), mst, sd + 'm' + expr, gold=spec.get('gold'))
    if spec.get('front'):
        spec['front'](d, drop, expr)
