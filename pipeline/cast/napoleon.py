"""NAPOLEON - lead. Silhouette: sideways bicorne + barbed black forelock + round belly, hand in waistcoat.
Late-life build: jowls, double chin, deep folds, stacked eye bags."""
import math
import numpy as np
from kit.ink import *
from kit.face import *
from kit.hands import hand
from kit.rig import Character, limb_poly, shaded

W, H = 900, 1500
CX, CY = 450, 400           # face centre
SH_ANG = -1.1               # light from upper left: shadow lower right
HAT = '#21140f'             # hat felt = ink fill, cobalt streaks on top

EXPR = {
    #          eyes      brows     mouth     drop look
    'neutral': ('open',  'neutral', 'neutral', 0, (0.1, 0)),
    'blink':   ('blink', 'neutral', 'neutral', 0, (0, 0)),
    'anger':   ('angry', 'angry',  'shout',   34, (0, 0.1)),
    'smug':    ('smug',  'smug',   'smirk',    0, (0.6, 0)),
    'joy':     ('happy', 'happy',  'grin',    14, (0, 0)),
    'shock':   ('shock', 'shock',  'open',    46, (0, 0)),
    'grief':   ('sad',   'sad',    'frown',    0, (-0.2, 0.6)),
    'dead':    ('dead',  'dead',   'neutral',  0, (0, 0)),
    'tantrum': ('angry', 'angry',  'shout',   40, (0, 0)),
}


def head_outline(drop):
    P = [(300, 300), (330, 236), (CX, 214), (570, 236), (600, 300), (622, 382), (640, 460), (642, 530),
         (612, 584), (540, 624), (CX, 636), (360, 624), (288, 584), (258, 530), (260, 460), (278, 382)]
    return jaw_warp(P, 505, drop, 70, CX, 170)


def draw_head(d, expr='neutral', hat=True, sd='nap'):
    eyes, brows, mst, drop, look = EXPR[expr]
    # neck
    # ears
    for sg, ex in ((-1, 268), (1, 632)):
        E = ellipse_pts(ex, 430, 24, 38, 14, rot=sg * .2)
        d.shape(E, SKIN if sg < 0 else SKIN_D, sd + 'ear%d' % sg, 3.6, jit=0.8)
        d.ink([(ex + sg * 4, 408), (ex - sg * 8, 428), (ex + sg * 2, 452)], 2.6, sd + 'earin%d' % sg, taper=(.3, .5))
    # back hair at temples (solid black, barbed, cobalt streaks)
    for sg in (-1, 1):
        base = [(CX + sg * 150, 262), (CX + sg * 182, 330), (CX + sg * 196, 405)]
        Pb = barbed_edge(base, 14, 7, rng(sd + 'th%d' % sg), inward=-sg)
        hairP = np.vstack([[(CX + sg * 95, 250)], Pb, [(CX + sg * 150, 400), (CX + sg * 128, 270)]])
        d.fill(hairP, INK, sd + 'thf%d' % sg, 0.6)
        ticks(d, hairP, 55, 16, math.pi / 2 + sg * .3, sd + 'ths%d' % sg, 1.1, COBALT_L, op=.75, spread=.25)
    # head mass
    P = head_outline(drop)
    Q = d.fill(P, SKIN, sd + 'head', 1.4)
    light_split(d, Q, SKIN_D, -1.35, 150, sd + 'hs')          # turning-plane shade band
    if hat:   # the bicorne brim throws a band of shade across the brow
        cidh = d.clip(Q)
        d.path(path_d(jitter_closed([(200, 250), (700, 250), (700, 318), (560, 300), (CX, 326), (330, 304), (200, 320)], rng(sd + 'bs'), 2)), SKIN_D, clip=cidh)
    cidj = d.clip(Q)   # shade under the jowls where the chin overhangs
    d.path(path_d(jitter_closed(jaw_warp([(300, 600), (CX, 640), (600, 600), (640, 700), (260, 700)], 505, drop, 70), rng(sd + 'js'), 2)), SKIN_D, clip=cidj)
    # fat catching light: cheekbone + forehead + chin
    for sg, bx in ((-1, 340), (1, 560)):     # flat red blush, no gloss
        d.fill(jaw_warp(ellipse_pts(bx, 488, 44, 26, 12, sg * .2), 505, drop, 70), BLUSH, sd + 'bl%d' % sg, 1.4, op=.75)
    d.outline(Q, 4.6, sd + 'heado', 3)
    # double chin under the jaw
    chin2 = jaw_warp([(345, 628), (390, 660), (CX, 670), (555, 660), (600, 628)], 505, drop, 70)
    d.ink(chin2, 4.2, sd + 'c2', taper=(.3, .3))
    d.fine([(395, 690 + drop), (CX, 698 + drop), (505, 688 + drop)], 2.4, sd + 'c3')
    # jowls
    for sg in (-1, 1):
        J = jaw_warp([(CX + sg * 122, 500), (CX + sg * 150, 550), (CX + sg * 128, 606)], 505, drop, 70)
        d.ink(J, 3.4, sd + 'jw%d' % sg, taper=(.4, .4))
    # forehead wrinkles following the skull
    for i, y in enumerate((300, 318, 336)):
        d.fine([(CX - 70 + i * 6, y + 6), (CX, y - 4), (CX + 70 - i * 6, y + 6)], 2.4, sd + 'fw%d' % i,
               taper=(.4, .4))
    skin_specks(d, Q, 110, sd + 'spk')
    # pores and stubble
    cheekL = [(285, 450), (350, 470), (355, 560), (285, 560)]
    pores(d, cheekL, 40, sd + 'pl'); pores(d, [(545, 470), (612, 450), (615, 560), (545, 560)], 22, sd + 'pr')
    stubble(d, jaw_warp([(330, 560), (CX, 600), (570, 560), (600, 600), (CX, 628), (300, 600)], 505, drop, 70), 150, sd + 'st')
    stubble(d, [(CX - 70, 500), (CX + 80, 500), (CX + 90, 520), (CX - 80, 520)], 22, sd + 'stl', 5)   # upper lip shadow
    # eyes, brows (features crowded in the middle)
    for sg, ex in ((-1, 398), (1, 502)):
        eye(d, ex, 412, 29, eyes, sg, sd + 'e%d' % sg, look=look, skin=SKIN if sg < 0 else SKIN_D, bags=3)
        brow(d, ex, 372, 25, brows, sg, sd + 'b%d' % sg, thick=7)
    # nose
    nose_lump(d, CX + 6, 470, 34, sd + 'nose', SKIN, 'hook', 1)
    nasolabial(d, CX + 4, 488, 52, 1.0, sd + 'nl', smile=0.6 if mst in ('grin', 'smirk') else 0)
    # mouth
    mouth(d, CX + 4, 528, {'grin': 54, 'open': 44, 'shout': 50}.get(mst, 34), mst, sd + 'm' + expr, side=1)
    # forelock: one barbed black curl on the forehead
    fl = [(CX - 70, 236), (CX - 10, 228), (CX + 34, 252), (CX + 22, 300), (CX - 4, 350), (CX - 28, 372), (CX - 22, 330), (CX - 40, 296), (CX - 66, 268)]
    Pf = jitter_closed(fl, rng(sd + 'fl'), 3)
    d.fill(Pf, INK, sd + 'flf', 0)
    for i in range(14):
        x0 = CX - 58 + i * 6.5
        L = 1 - abs(i - 7) / 9
        d.ink([(x0, 238), (x0 + 6, 270 + 30 * L), (x0 - 2, 290 + 60 * L)], 1.1, sd + 'fls%d' % i, color=COBALT_L,
              op=.75, taper=(.2, .8))
    if hat:
        draw_bicorne(d, sd)
    elif expr == 'dead':
        pass


def draw_bicorne(d, sd='nap', y0=0):
    """sideways bicorne with tricolour cockade"""
    P = [(150, 236 + y0), (175, 200 + y0), (250, 150 + y0), (340, 95 + y0), (CX, 72 + y0), (560, 95 + y0),
         (650, 150 + y0), (725, 200 + y0), (750, 238 + y0), (690, 262 + y0), (600, 272 + y0), (CX, 286 + y0),
         (300, 272 + y0), (210, 262 + y0)]
    Q = d.fill(P, HAT, sd + 'hat', 1.2)
    # brim fold band
    band = [(200, 248 + y0), (320, 236 + y0), (CX, 250 + y0), (580, 236 + y0), (700, 248 + y0)]
    d.ink(band, 3.0, sd + 'hb', color=COBALT, op=.9, taper=(.2, .2))
    ticks(d, Q, 110, 16, -0.4, sd + 'hst', 1.1, COBALT_L, op=.5, spread=.3)
    d.outline(Q, 4.6, sd + 'hato', 2)
    # cockade
    cx, cy = 600, 200 + y0
    for rr, c in ((24, COBALT), (16, CREAM), (8, RED)):
        d.shape(ellipse_pts(cx, cy, rr, rr * 1.15, 14), c, sd + 'ck%d' % rr, 2.2, jit=0.4, breaks=1)
    d.ink([(cx + 2, cy - 30), (cx - 4, cy + 30)], 3.4, sd + 'ckl', color=GOLD, taper=(.1, .1))


# ---------------------------------------------------------------- body
def coat_body(d, sd='nap', belly=1.0):
    # coat tails behind
    tails = [(320, 760), (580, 760), (620, 1060), (575, 1110), (325, 1110), (280, 1060)]
    shaded(d, tails, COBALT_D, None, sd + 'tails')
    # legs: cream breeches, black boots
    for sg in (-1, 1):
        x = CX + sg * 62
        leg = limb_poly([(x, 960), (x + sg * 8, 1130), (x + sg * 4, 1250)], [118, 96, 82], cap=False)
        shaded(d, leg, CREAM, CREAM_D if sg > 0 else None, sd + 'leg%d' % sg, SH_ANG, 0)
        boot = [(x - 46, 1200), (x + 46, 1200), (x + 44, 1400), (x + 86 * (1 if sg > 0 else .3), 1404),
                (x + 88 * (1 if sg > 0 else .3), 1442), (x - 52, 1442), (x - 50, 1300)]
        shaded(d, boot, HAT, None, sd + 'boot%d' % sg)
        d.ink([(x - 30, 1220), (x - 26, 1380)], 2.4, sd + 'bh%d' % sg, color=COBALT_L, op=.8, taper=(.2, .6))
        sparkle(d, x - 26, 1240, 8)
        for i in range(3):
            d.fine([(x - 30 + i * 18, 1120), (x - 20 + i * 18, 1132)], 2, sd + 'kn%d%d' % (sg, i))
    shaded(d, [(390, 560), (510, 560), (520, 660), (380, 660)], SKIN_D, None, sd + 'neck', w=3.5)
    # waistcoat + belly
    b = belly
    vest = [(360, 640), (540, 640), (560 + 30 * b, 820), (560 + 20 * b, 960), (CX, 990), (340 - 20 * b, 960), (340 - 30 * b, 820)]
    Qv = shaded(d, vest, CREAM, CREAM_D, sd + 'vest', SH_ANG, 70)
    cloth(d, Qv, 60, FINE, sd + 'clv', 9, 1.4, .35)
    for i in range(6):
        y = 700 + i * 46
        d.shape(ellipse_pts(CX + 4, y, 7, 7, 8), GOLD, sd + 'vb%d' % i, 2, jit=.2, breaks=1)
    d.fine([(CX + 4, 660), (CX + 6, 980)], 2.0, sd + 'vline')
    # belly fold ticks
    for i in range(4):
        d.fine([(400 + i * 10, 900 + i * 6), (420 + i * 10, 908 + i * 6)], 2, sd + 'bt%d' % i)
    # coat fronts (open), cobalt with cream lapels, red cuff piping
    for sg in (-1, 1):
        front = [(CX + sg * 72, 600), (CX + sg * 205, 640), (CX + sg * 240, 760), (CX + sg * 230, 980),
                 (CX + sg * 150, 1010), (CX + sg * 104, 900), (CX + sg * 112, 760)]
        if sg < 0:
            front = front[::-1]
        Qf = shaded(d, front, COBALT, COBALT_D if sg > 0 else None, sd + 'front%d' % sg, SH_ANG, -30)
        cloth(d, Qf, 70, COBALT_L if sg < 0 else '#101a4a', sd + 'cl%d' % sg)
        lapel = [(CX + sg * 72, 600), (CX + sg * 128, 615), (CX + sg * 132, 800), (CX + sg * 104, 860), (CX + sg * 96, 700)]
        shaded(d, lapel, CREAM if sg < 0 else CREAM_D, None, sd + 'lap%d' % sg, w=3.4)
        for i in range(4):
            d.shape(ellipse_pts(CX + sg * 116, 650 + i * 50, 6, 6, 8), GOLD, sd + 'lb%d%d' % (sg, i), 1.8, jit=.2, breaks=1)
        # cloth fold ticks
        for i in range(3):
            d.fine([(CX + sg * (180 - i * 8), 820 + i * 40), (CX + sg * (200 - i * 8), 850 + i * 40)], 2.2, sd + 'cf%d%d' % (sg, i))
    # collar
    col = [(340, 600), (CX, 640), (560, 600), (548, 560), (CX, 590), (352, 560)]
    shaded(d, col, COBALT, None, sd + 'collar', w=3.6)
    d.ink([(352, 590), (CX, 620), (548, 590)], 2.4, sd + 'colr', color=RED, taper=(.1, .1))
    # cravat
    shaded(d, [(400, 596), (500, 596), (486, 650), (414, 650)], CREAM, None, sd + 'crav', w=3)
    # sash/belt hint
def epaulettes(d, sd='nap'):
    for sg in (-1, 1):
        ex = CX + sg * 190
        ep = [(ex - 62, 612), (ex + 62, 612), (ex + 70, 650), (ex - 70, 650)]
        shaded(d, ep, GOLD, GOLD_D if sg > 0 else None, sd + 'ep%d' % sg, w=3.2)
        for i in range(10):
            x = ex - 62 + i * 13.5
            d.ink([(x, 652), (x + sg * 2, 690)], 4.2, sd + 'fr%d%d' % (sg, i), color=GOLD_D if i % 2 else GOLD,
                  taper=(.0, .5))
            d.ink([(x + 1, 654), (x + 2 + sg * 2, 690)], 1.4, sd + 'fri%d%d' % (sg, i), taper=(.0, .5))
        sparkle(d, ex - sg * 30, 626, 7)


def arm(d, joints, sd, side=1, hand_pose='relaxed', hand_ang=None, lit=True, ring=False, sleeve=COBALT,
        sleeve_d=COBALT_D, cuff=RED, hand_scale=2.3, width=(100, 84, 70), flip=None):
    """joints: shoulder, elbow, wrist in char space"""
    P = limb_poly(joints, list(width))
    shaded(d, P, sleeve if lit else sleeve_d, sleeve_d if lit else None, sd + 'slv', SH_ANG, 10)
    # elbow crease ticks
    ex, ey = joints[1]
    for i in range(3):
        d.fine([(ex - 12 + i * 10, ey - 8 + i * 4), (ex + i * 10, ey + 6 + i * 4)], 2.2, sd + 'ec%d' % i)
    wx, wy = joints[2]; px, py = joints[1]
    a = math.atan2(wy - py, wx - px)
    cuffP = limb_poly([(wx - math.cos(a) * 26, wy - math.sin(a) * 26), (wx, wy)], [width[2] + 12, width[2] + 12], cap=False)
    shaded(d, cuffP, cuff, None, sd + 'cuff', w=3.4)
    if hand_pose:
        ha = a if hand_ang is None else hand_ang
        fl = (side < 0) if flip is None else flip
        # a mirrored (right) hand points back along -x, so turn it half a turn to keep the fingers going
        # out from the wrist in the direction `ha`; the mirror then only swaps which side the thumb is on
        hand(d, wx - math.cos(ha) * 4, wy - math.sin(ha) * 4, hand_scale, ha + (math.pi if fl else 0.0), hand_pose, lit,
             flip=fl, ring=ring, seed=sd + 'hand', lw=4.0)


# arm poses: (shoulder, elbow, wrist, hand pose, hand angle)
ARMS = {
    'r_down':   ((CX - 190, 650), (CX - 225, 830), (CX - 210, 990), 'relaxed', None),
    'r_waist':  ((CX - 186, 660), (CX - 226, 846), (CX + 2, 806), None, None),       # hand tucked in waistcoat
    'r_fist':   ((CX - 190, 650), (CX - 330, 560), (CX - 300, 390), 'fist', -1.6),
    'r_point':  ((CX - 190, 650), (CX - 360, 640), (CX - 520, 560), 'point', None),
    'r_up':     ((CX - 190, 650), (CX - 250, 470), (CX - 150, 300), 'hold', -1.2),
    'r_crown':  ((CX - 190, 650), (CX - 330, 470), (CX - 230, 175), 'hold', -1.35),     # holds a crown above his head
    'l_down':   ((CX + 190, 650), (CX + 225, 830), (CX + 205, 990), 'relaxed', None),
    'l_fist':   ((CX + 190, 650), (CX + 330, 560), (CX + 300, 390), 'fist', -1.6),
    'l_up':     ((CX + 190, 650), (CX + 250, 470), (CX + 150, 300), 'hold', -1.9),
    'l_hip':    ((CX + 190, 650), (CX + 320, 790), (CX + 230, 900), 'fist', 2.6),
    'l_scroll': ((CX + 190, 650), (CX + 260, 820), (CX + 120, 860), 'hold', 3.0),
}


def make():
    C = Character('nap', W, H)
    for e in EXPR:
        C.add('head_' + e, (lambda d, e=e: draw_head(d, e, True)), (CX, 600), z=10)
        C.add('headnh_' + e, (lambda d, e=e: draw_head(d, e, False)), (CX, 600), z=10)
    C.add('body', coat_body, (CX, 1440), z=5)
    C.add('epaulettes', epaulettes, (CX, 640), z=13)
    for k, (s, e, w, hp, ha) in ARMS.items():
        side = -1 if k.startswith('r') else 1
        lit = side < 0

        def fn(d, s=s, e=e, w=w, hp=hp, ha=ha, k=k, side=side, lit=lit):
            if k == 'r_waist':
                # upper arm hangs and bows out, forearm rises into the chest: a real bent elbow, not a stick
                sh_, el, wr = s, e, w
                up = limb_poly([sh_, (sh_[0] - 40, sh_[1] + 96), (el[0] + 4, el[1] - 6)], [104, 98, 96])
                Qu = shaded(d, up, COBALT, COBALT_D, 'napwu', SH_ANG, 6)
                fpts = [(el[0] + 6, el[1] - 4), (el[0] + 80, el[1] + 8), (el[0] + 160, el[1] - 4), wr]
                fa = limb_poly(fpts, [98, 88, 78, 70], cap=True)
                fc = catmull(fpts, 8)
                Qf = shaded(d, fa, COBALT, COBALT_D, 'napwf', -1.9, -14)
                # cloth bunching at the elbow + a fold pulled along the forearm
                for i in range(3):
                    d.fine([(el[0] - 8 + i * 12, el[1] - 34 + i * 6), (el[0] + 16 + i * 12, el[1] - 12 + i * 8)], 2.4, 'napwec%d' % i)
                d.ink([(el[0] + 30, el[1] - 20), (el[0] + 120, el[1] - 42), (wr[0] - 50, wr[1] - 16)], 2.6, 'napwff', taper=(.4, .6))
                d.ink([(el[0] + 40, el[1] + 26), (el[0] + 140, el[1] + 10)], 2.2, 'napwff2', taper=(.4, .6))
                # red cuff, half swallowed by the waistcoat
                n_ = len(fc); c0, c1 = fc[int(n_ * .80)], fc[int(n_ * .93)]
                cuffP = limb_poly([tuple(c0), tuple(c1)], [80, 78], cap=False)
                shaded(d, cuffP, RED, RED_D, 'napwcuff', -1.9, 0, w=3.4)
                # the waistcoat flap laps over the wrist: cream strip + its edge + buttons on top
                strip = [(CX - 18, 700), (CX + 26, 698), (CX + 34, 880), (CX - 12, 884), (CX - 22, 800)]
                d.fill(strip, CREAM, 'napwv', 0.4)
                d.ink([(CX - 18, 700), (CX - 22, 800), (CX - 12, 884)], 3.8, 'napwvo', taper=(.1, .1))
                for i in range(3):
                    d.shape(ellipse_pts(CX + 6, 730 + i * 46, 7, 7, 8), GOLD, 'napwb%d' % i, 2, jit=.2, breaks=1)
                # fabric strain lines radiating from where the hand pushes in
                for i, a in enumerate((-.5, 0, .5)):
                    d.fine([(CX - 26, 780 + i * 14), (CX - 26 - 36 * math.cos(a), 780 + i * 14 + 30 * math.sin(a))], 2.0, 'napwst%d' % i)
            else:
                arm(d, [s, e, w], 'nap' + k, side, hp, ha, lit=lit, ring=(k.startswith('l')))
        C.add('arm_' + k, fn, s, z=(7 if k in ('r_waist',) else 4 if k.endswith('down') else 12))
    return C


# ---- Little Boney: Gillray's version. Toddler body, enormous hat, tantrum.
def boney_body(d, sd='boney'):
    # gown-like coat on a tiny barrel body, stubby legs stamping
    for sg, up in ((-1, 0), (1, -40)):
        x = CX + sg * 50
        leg = limb_poly([(x, 1180), (x + sg * 6, 1300 + up)], [80, 70], cap=False)
        shaded(d, leg, CREAM, None, sd + 'leg%d' % sg)
        boot = [(x - 40, 1290 + up), (x + 40, 1290 + up), (x + 60, 1360 + up), (x - 44, 1360 + up)]
        shaded(d, boot, HAT, None, sd + 'boot%d' % sg)
    body = [(CX - 150, 940), (CX + 150, 940), (CX + 200, 1110), (CX + 160, 1200), (CX - 160, 1200), (CX - 200, 1110)]
    shaded(d, body, COBALT, COBALT_D, sd + 'body', SH_ANG, 20)
    shaded(d, [(CX - 60, 940), (CX + 60, 940), (CX + 70, 1180), (CX - 70, 1180)], CREAM, CREAM_D, sd + 'vest', SH_ANG, 10)
    for i in range(4):
        d.shape(ellipse_pts(CX, 980 + i * 50, 6, 6, 8), GOLD, sd + 'b%d' % i, 2, jit=.2, breaks=1)
    # tiny sword dragging
    d.ink([(CX + 150, 1150), (CX + 330, 1330)], 7, sd + 'sw', color=CREAM_D, taper=(.0, .8))
    d.ink([(CX + 150, 1150), (CX + 330, 1330)], 2.0, sd + 'swi', taper=(.0, .8))


def make_boney():
    C = Character('boney', W, H)
    for e in ('tantrum', 'anger', 'shock', 'neutral', 'blink'):
        def fn(d, e=e):
            # same Napoleon face, squashed onto a toddler, with a giant hat
            d.items.append('<g transform="translate(99,448) scale(0.78)">')
            mark = len(d.items)
            draw_head(d, e, False, 'boney')
            d.items.append('</g>')
            d.items.append('<g transform="translate(-225,212) scale(1.5)">')
            draw_bicorne(d, 'boneyhat', 0)
            d.items.append('</g>')
        C.add('head_' + e, fn, (CX, 960), z=10)
    C.add('body', boney_body, (CX, 1360), z=5)
    for k, s, e, w, hp, ha in (('r_fist', (CX - 140, 970), (CX - 250, 900), (CX - 250, 780), 'fist', -1.6),
                               ('l_fist', (CX + 140, 970), (CX + 250, 900), (CX + 250, 780), 'fist', -1.6),
                               ('r_down', (CX - 140, 970), (CX - 200, 1060), (CX - 190, 1150), 'fist', 1.6),
                               ('l_down', (CX + 140, 970), (CX + 200, 1060), (CX + 190, 1150), 'fist', 1.6)):
        C.add('arm_' + k, (lambda d, s=s, e=e, w=w, hp=hp, ha=ha, k=k:
                           arm(d, [s, e, w], 'boney' + k, -1 if k[0] == 'r' else 1, hp, ha, lit=k[0] == 'r',
                               width=(70, 60, 52), hand_scale=1.7)), s, z=12)
    return C
