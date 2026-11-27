"""Cast for episode {name}. Every story gets a NEW cast (brief). Start from these two characters and change them:
one silhouette idea and one feature you'd recognise across a room per character; vary build (huge / thin / short).
Faces: kit.headgen spec (outline, eyes, nose kind 'bulb'|'long'|'hook', mouth, stubble...). Bodies: coat + legs + arms
through cast.napoleon.arm() (never bare hand() calls). True crime: no comedic ugliness on victims; invented
non-likeness characters for real living people (brief: never draw a real living person)."""
import math
from kit.ink import *
from kit.headgen import build_head, EXPR
from kit.rig import Character, limb_poly, shaded
from cast.napoleon import arm, SH_ANG

CX = 450


def head_spec(build=1.0, hair=INK, nose='bulb', jaw=760, top=None):
    """a caricature head; build >1 widens it. top(d, drop, expr) draws hair or a hat in front."""
    w = 110 * build
    return dict(
        cx=CX, jaw_y=jaw, halfw=w,
        outline=[(CX - w * .86, 560), (CX - w * .55, 515), (CX, 505), (CX + w * .55, 515), (CX + w * .86, 560), (CX + w, 650),
                 (CX + w * .92, 740), (CX + w * .64, 830), (CX + w * .2, 880), (CX - w * .27, 872), (CX - w * .73, 810),
                 (CX - w * .95, 720), (CX - w, 640)],
        ears=[(CX - w, 650, 16, 26, -1), (CX + w, 650, 16, 26, 1)],
        highlights=[(CX - w * .45, 700, 18, 11, -.3)],
        lines=[([(CX - 60, 705), (CX - 50, 765)], 2.4, FINE), ([(CX + 60, 705), (CX + 50, 765)], 2.4, FINE)],
        stubble=[(CX - 70, 795), (CX + 70, 795), (CX + 30, 865), (CX - 30, 860)], stub_n=24,
        eyes=[(CX - 38, 640), (CX + 38, 640)], eye_s=15, brow_dy=1.8, brow_w=6, bags=2,
        nose=(CX + 6, 695, 32, nose), mouth=(CX + 6, 775, 24), fold_s=36, grin_k=1.5,
        front=top,
    )


def hair_cap(color):
    def f(d, drop, expr, sd='hair'):
        P = [(CX - 112, 600), (CX - 118, 520), (CX - 60, 470), (CX + 40, 462), (CX + 110, 500), (CX + 118, 600), (CX + 70, 540),
             (CX - 10, 530), (CX - 80, 548)]
        d.fill(P, color, sd + 'f', 1.5)
        ticks(d, P, 40, 22, math.pi / 2 + .4, sd + 't', 1.6, mix(color, INK, .4), op=.8, spread=.3)
        d.outline(jitter_closed(P, rng(sd + 'j'), 1.5), 3.6, sd + 'o', 2)
    return f


def body_fn(coat, trousers, shoes=INK, width=1.0, sd='body'):
    def f(d):
        w = 120 * width
        for sg in (-1, 1):
            leg = limb_poly([(CX + sg * 40 * width, 1160), (CX + sg * 44 * width, 1420)], [64 * width, 54 * width], cap=False)
            shaded(d, leg, trousers if sg < 0 else mix(trousers, VIOLET, .35), None, sd + 'l%d' % sg)
            shaded(d, [(CX + sg * 40 * width - 34, 1405), (CX + sg * 40 * width + 44, 1408), (CX + sg * 40 * width + 54, 1442),
                       (CX + sg * 40 * width - 36, 1442)], shoes, None, sd + 's%d' % sg)
        shaded(d, [(CX - w, 880), (CX + w, 880), (CX + w * 1.1, 1180), (CX - w * 1.1, 1180)], coat, mix(coat, VIOLET, .4),
               sd + 'coat', SH_ANG, 30)
        shaded(d, [(CX - 36, 870), (CX + 36, 870), (CX + 28, 980), (CX - 28, 980)], CREAM, None, sd + 'shirt', w=3)
    return f


ARMS = {   # shoulder, elbow, wrist, hand pose, finger direction (None = along the forearm)
    'r_down':  ((CX - 110, 900), (CX - 135, 1010), (CX - 128, 1110), 'relaxed', None),
    'l_down':  ((CX + 110, 900), (CX + 135, 1010), (CX + 128, 1110), 'relaxed', None),
    'r_point': ((CX - 110, 900), (CX - 230, 920), (CX - 350, 860), 'point', None),
    'l_hip':   ((CX + 110, 900), (CX + 200, 1000), (CX + 120, 1080), 'fist', 3.0),
    'r_up':    ((CX - 110, 900), (CX - 190, 800), (CX - 170, 660), 'open', -1.7),
}


def make(key, coat, trousers, head, exprs=('neutral', 'blink', 'anger', 'smug', 'joy', 'shock', 'fear', 'grief')):
    C = Character(key, 900, 1500)
    for e in exprs:
        C.add('head_' + e, (lambda d, e=e: build_head(d, head, e, key)), (CX, 880), z=10)
    C.add('body', body_fn(coat, trousers, sd=key), (CX, 1440), z=5)
    for k, (s, e, w, hp, ha) in ARMS.items():
        side = -1 if k[0] == 'r' else 1
        C.add('arm_' + k, (lambda d, s=s, e=e, w=w, hp=hp, ha=ha, k=k, side=side:
                           arm(d, [s, e, w], key + k, side, hp, ha, lit=side < 0, sleeve=coat, sleeve_d=mix(coat, VIOLET, .4),
                               cuff=CREAM, hand_scale=1.9, width=(60, 54, 48))), s, z=(4 if k.endswith('down') else 12))
    return C


def cast():
    return dict(
        lead=make('{name}_lead', mix(COBALT, INK, .2), mix(WOOD, INK, .3), head_spec(1.15, nose='hook', top=hair_cap(INK))),
        second=make('{name}_2nd', RED_D, mix(CREAM, COBALT, .3), head_spec(0.9, nose='long', top=hair_cap(mix(GOLD, WOOD, .5)))),
    )
