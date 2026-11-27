"""Gillray (thin), Antommarchi (short), Grenadier (huge) and extras."""
import math
import numpy as np
from kit.ink import *
from kit.face import *
from kit.hands import hand
from kit.headgen import build_head, EXPR
from kit.rig import Character, limb_poly, shaded
from cast.napoleon import arm, SH_ANG, HAT

CX = 450


def quill(d, x, y, ang, s=1.0, sd='quill'):
    """feather quill held at (x,y) (nib end), pointing back along ang"""
    c, si = math.cos(ang), math.sin(ang)
    X = lambda u, v: (x + (u * c - v * si) * s, y + (u * si + v * c) * s)
    shaft = [X(0, 0), X(260, 0)]
    vane = [X(70, 0), X(120, -22), X(200, -34), X(275, -18), X(300, 0), X(250, 14), X(160, 16), X(90, 8)]
    Q = d.fill(vane, CREAM, sd + 'v', 1.0)
    for i in range(14):
        u = 90 + i * 14
        d.ink([X(u, 0), X(u + 16, -20 + abs(i - 7) * 1.2)], 1.5, sd + 't%d' % i, taper=(.2, .7))
    d.outline(Q, 3.0, sd + 'vo', 2)
    d.ink(shaft, 3.0, sd + 's', taper=(0.05, 0.4))
    d.fill([X(-4, 0), X(18, -5), X(22, 5)], INK, sd + 'nib', 0.2)


# =============================================================== GILLRAY
def gillray_hair_back(d, drop, expr, sd='gil'):
    for sg in (-1, 1):
        r = rng(sd + 'hair%d' % sg)
        base = [(CX + sg * 105, 230), (CX + sg * 175, 270), (CX + sg * 205, 340), (CX + sg * 190, 420), (CX + sg * 120, 440)]
        P = barbed_edge(base, 22, 9, r, inward=-sg)
        hp = np.vstack([[(CX + sg * 80, 240)], P, [(CX + sg * 100, 430)]])
        Q = d.fill(hp, CREAM, sd + 'hf%d' % sg, 1.2)
        light_split(d, Q, CREAM_D, SH_ANG, 30 * sg, sd + 'hsh%d' % sg)
        d.outline(Q, 3.4, sd + 'ho%d' % sg, 2)
        for i in range(10):
            a = math.pi / 2 - sg * 1.2 + r.uniform(-.4, .4)
            px, py = CX + sg * r.uniform(120, 185), r.uniform(270, 420)
            d.ink([(px, py), (px + math.cos(a) * 26 * sg, py - math.sin(a) * 18)], 1.8, r, taper=(.2, .8))


def gillray_front(d, drop, expr, sd='gil'):
    # wisps on the bald dome
    for i in range(3):
        d.ink([(CX - 30 + i * 22, 200), (CX - 10 + i * 26, 172 - i * 4), (CX + 16 + i * 30, 178)], 2.2, sd + 'w%d' % i,
              taper=(.2, .8))
    # small round spectacles perched on the long nose
    for sg, ex in ((-1, 406), (1, 494)):
        rim = ellipse_pts(ex, 412, 34, 30, 20)
        d.fill(rim, '#fff6e0', sd + 'lens%d' % sg, 0.3, op=0.18)
        d.ink(rim, 3.2, sd + 'rim%d' % sg, closed=True)
        d.path(path_d(ellipse_pts(ex - 12, 400, 6, 10, 8, .4)), '#fffbe8', 0.6)
    d.ink([(440, 408), (CX, 400), (460, 408)], 3.0, sd + 'bridge', taper=(.1, .1))
    d.ink([(372, 405), (340, 412)], 3.0, sd + 'arm1', taper=(.1, .3))
    d.ink([(528, 405), (560, 412)], 3.0, sd + 'arm2', taper=(.1, .3))


GILLRAY = dict(
    cx=CX, jaw_y=545, halfw=110,
    outline=[(345, 300), (368, 215), (CX, 182), (532, 215), (556, 300), (566, 400), (556, 480), (536, 560),
             (500, 622), (458, 660), (410, 622), (366, 560), (346, 480), (336, 400)],
    ears=[(338, 425, 20, 34, -1), (562, 425, 20, 34, 1)],
    highlights=[(400, 230, 40, 14, -.2), (385, 470, 16, 10, -.3)],
    lines=[([(400, 280), (CX, 270), (505, 282)], 2.4, FINE), ([(405, 300), (CX, 292), (498, 302)], 2.2, FINE),
           ([(376, 470), (384, 525), (400, 562)], 2.6, FINE), ([(522, 470), (515, 525), (500, 562)], 2.6, FINE),
           ([(430, 638), (458, 648), (486, 636)], 2.4)],
    pores=[[(360, 440), (400, 450), (400, 520), (360, 520)], [(500, 450), (545, 440), (545, 520), (500, 520)]],
    stubble=[(400, 590), (458, 610), (515, 590), (490, 640), (458, 655), (425, 640)], stub_n=28, stub_len=5,
    eyes=[(406, 412), (494, 412)], eye_s=19, brow_dy=1.7, brow_w=5, bags=2,
    nose=(456, 470, 66, 'long'), mouth=(456, 572, 28), fold_s=40,
    shade_band=[(300, 610), (CX, 660), (600, 610), (600, 700), (300, 700)],
    back=lambda d, dr, e: gillray_hair_back(d, dr, e), front=lambda d, dr, e: gillray_front(d, dr, e),
)


def gillray_body(d, sd='gil'):
    # thin legs: cobalt breeches, cream stockings, black shoes with gold buckles
    for sg in (-1, 1):
        x = CX + sg * 42
        leg = limb_poly([(x, 1000), (x + sg * 4, 1180), (x + sg * 2, 1400)], [74, 56, 46], cap=False)
        shaded(d, leg, COBALT if sg < 0 else COBALT_D, None, sd + 'br%d' % sg)
        st = limb_poly([(x + sg * 4, 1180), (x + sg * 2, 1400)], [50, 42], cap=False)
        shaded(d, st, CREAM if sg < 0 else CREAM_D, None, sd + 'st%d' % sg)
        shoe = [(x - 30, 1395), (x + 34 + sg * 20, 1400), (x + 50 + sg * 26, 1440), (x - 34, 1442)]
        shaded(d, shoe, HAT, None, sd + 'sh%d' % sg)
        d.shape([(x - 6, 1404), (x + 18, 1404), (x + 18, 1420), (x - 6, 1420)], GOLD, sd + 'bk%d' % sg, 2, jit=.2, breaks=1)
        sparkle(d, x + 10, 1408, 6)
    # coat tails
    shaded(d, [(CX - 120, 760), (CX + 120, 760), (CX + 150, 1150), (CX + 60, 1180), (CX - 60, 1180), (CX - 150, 1150)],
           RED_D, None, sd + 'tails')
    # brocade waistcoat (gold with scroll pattern)
    vest = [(CX - 70, 690), (CX + 70, 690), (CX + 90, 980), (CX, 1010), (CX - 90, 980)]
    Q = d.fill(vest, GOLD, sd + 'vest', 0.6)
    cid = d.clip(Q)
    mark = d.begin()
    for j in range(5):
        for i in range(3):
            scroll_motif(d, CX - 60 + i * 60 + (j % 2) * 30, 720 + j * 60, 22, sd + 'sc%d%d' % (i, j), color=RED_D, w=2.0)
    light_split(d, Q, GOLD_D, SH_ANG, 30, sd + 'vsh')
    d.end_group(mark, clip=cid)
    d.outline(Q, 3.6, sd + 'vo', 2)
    for i in range(5):
        d.shape(ellipse_pts(CX + 2, 720 + i * 55, 6, 6, 8), CREAM, sd + 'vb%d' % i, 2, jit=.2, breaks=1)
    # red coat fronts, narrow shoulders
    for sg in (-1, 1):
        front = [(CX + sg * 50, 650), (CX + sg * 128, 680), (CX + sg * 145, 800), (CX + sg * 140, 1020),
                 (CX + sg * 88, 1040), (CX + sg * 70, 900), (CX + sg * 72, 760)]
        if sg < 0: front = front[::-1]
        shaded(d, front, RED, RED_D if sg > 0 else None, sd + 'fr%d' % sg, SH_ANG, -20)
        for i in range(3):
            d.fine([(CX + sg * (118 - i * 6), 840 + i * 40), (CX + sg * (132 - i * 6), 866 + i * 40)], 2.2, sd + 'cf%d%d' % (sg, i))
        d.ink([(CX + sg * 72, 700), (CX + sg * 88, 840)], 2.4, sd + 'lap%d' % sg, taper=(.2, .4))
    # neck, adam's apple, cravat
    shaded(d, [(CX - 34, 600), (CX + 34, 600), (CX + 38, 690), (CX - 38, 690)], SKIN_D, None, sd + 'neck', w=3.4)
    d.ink([(CX - 4, 640), (CX + 6, 652), (CX - 2, 664)], 2.4, sd + 'adam', taper=(.3, .3))
    crav = [(CX - 52, 670), (CX + 52, 670), (CX + 40, 712), (CX + 16, 760), (CX - 16, 760), (CX - 40, 712)]
    shaded(d, crav, CREAM, CREAM_D, sd + 'crav', SH_ANG, 10, w=3.4)
    d.fine([(CX - 10, 690), (CX + 2, 750)], 2, sd + 'cv1'); d.fine([(CX + 14, 690), (CX + 12, 740)], 2, sd + 'cv2')
    # high collar
    for sg in (-1, 1):
        col = [(CX + sg * 44, 640), (CX + sg * 96, 660), (CX + sg * 128, 690), (CX + sg * 60, 700)]
        shaded(d, col, RED if sg < 0 else RED_D, None, sd + 'col%d' % sg, w=3.4)


GIL_ARMS = {
    'r_down':  ((CX - 120, 700), (CX - 150, 860), (CX - 140, 1010), 'relaxed', None),
    'l_down':  ((CX + 120, 700), (CX + 150, 860), (CX + 140, 1010), 'relaxed', None),
    'r_quill': ((CX - 120, 700), (CX - 200, 860), (CX - 60, 900), 'hold', 0.2),
    'r_up':    ((CX - 120, 700), (CX - 230, 640), (CX - 250, 500), 'hold', -1.5),
    'l_shrug': ((CX + 120, 700), (CX + 230, 760), (CX + 300, 660), 'open', -0.9),
    'r_shrug': ((CX - 120, 700), (CX - 230, 760), (CX - 300, 660), 'open', -2.2),
    'l_belly': ((CX + 120, 700), (CX + 170, 860), (CX + 30, 900), 'spread', 3.0),
    'r_point': ((CX - 120, 700), (CX - 260, 700), (CX - 400, 640), 'point', None),
}


def make_gillray():
    C = Character('gil', 900, 1500)
    for e in ('neutral', 'blink', 'joy', 'laugh', 'smug', 'shock', 'focus', 'anger'):
        C.add('head_' + e, (lambda d, e=e: build_head(d, GILLRAY, e, 'gil')), (CX, 640), z=10)
    C.add('body', gillray_body, (CX, 1440), z=5)
    for k, (s, e, w, hp, ha) in GIL_ARMS.items():
        side = -1 if k[0] == 'r' else 1

        def fn(d, s=s, e=e, w=w, hp=hp, ha=ha, k=k, side=side):
            arm(d, [s, e, w], 'gil' + k, side, hp, ha, lit=side < 0, sleeve=RED, sleeve_d=RED_D, cuff=CREAM,
                width=(62, 54, 46), hand_scale=2.0)
            # ink-stained fingertips
            if k in ('r_quill', 'r_up'):
                quill(d, w[0] + math.cos(ha) * 70, w[1] + math.sin(ha) * 70, ha + math.pi + 0.5, 0.9, 'gilq' + k)
        C.add('arm_' + k, fn, s, z=(12 if k not in ('r_down', 'l_down') else 4))
    return C


# =============================================================== ANTOMMARCHI (doctor)
DCY = 760


def doc_hair(d, drop, expr, sd='doc'):
    for sg in (-1, 1):
        r = rng(sd + 'tuft%d' % sg)
        base = [(CX + sg * 130, 640), (CX + sg * 178, 700), (CX + sg * 184, 790)]
        P = barbed_edge(base, 16, 7, r, inward=-sg)
        hp = np.vstack([[(CX + sg * 120, 640)], P, [(CX + sg * 150, 800)]])
        d.fill(hp, INK, sd + 'tf%d' % sg, 0.6)
        ticks(d, hp, 10, 14, math.pi / 2, sd + 'tfs%d' % sg, 1.4, COBALT_L, op=.6)


def doc_front(d, drop, expr, sd='doc'):
    """huge black barbed moustache; corners lift on a grin so the teeth clear it"""
    lift = {'joy': 18, 'laugh': 22, 'smug': 8}.get(expr, 0)
    sag = {'grief': 10, 'shock': -4, 'anger': -6}.get(expr, 0)
    r = rng(sd + 'mous')
    top = [(CX - 130, 846 - lift + sag), (CX - 70, 826), (CX, 830), (CX + 70, 826), (CX + 130, 846 - lift + sag)]
    bot = barbed_edge([(CX + 128, 850 - lift + sag), (CX + 60, 872 - lift * .3), (CX, 868 - lift * .2),
                       (CX - 60, 872 - lift * .3), (CX - 128, 850 - lift + sag)], 14, 11, r, inward=1)
    P = np.vstack([catmull(top, 6), bot])
    d.fill(P, INK, sd + 'mf', 0)
    for i in range(16):
        x = CX - 110 + i * 14
        d.ink([(x, 836), (x + (x - CX) * .12, 860)], 1.5, sd + 'ms%d' % i, color=COBALT_L, op=.65, taper=(.2, .8))


DOCTOR = dict(
    cx=CX, jaw_y=880, halfw=165, drop_k=0.8,
    outline=[(300, 720), (322, 640), (380, 590), (CX, 575), (520, 590), (578, 640), (600, 720), (610, 800),
             (596, 880), (556, 930), (CX, 958), (344, 930), (304, 880), (290, 800)],
    ears=[(292, 780, 26, 34, -1), (608, 780, 26, 34, 1)],
    highlights=[(400, 610, 50, 18, -.25), (360, 820, 26, 16, -.3), (430, 640, 14, 8, -.2)],
    lines=[([(370, 940), (CX, 970), (530, 940)], 3.6), ([(330, 690), (340, 668)], 2.2, FINE),
           ([(420, 660), (CX, 652), (480, 660)], 2.2, FINE)],
    pores=[[(330, 800), (390, 800), (390, 870), (330, 870)], [(510, 800), (570, 800), (570, 870), (510, 870)]],
    eyes=[(404, 756), (496, 756)], eye_s=20, brow_dy=1.6, brow_w=8, bags=2,
    nose=(CX, 800, 40, 'bulb'), mouth=(CX, 892, 30), fold_s=56, grin_k=1.55,
    shade_band=[(CX - 220, 900), (CX, 950), (CX + 220, 900), (CX + 220, 1000), (CX - 220, 1000)],
    back=lambda d, dr, e: doc_hair(d, dr, e), front=lambda d, dr, e: doc_front(d, dr, e),
)


def tape(d, pts, sd='tape', w=26):
    """cloth measuring tape: cream strip with tick marks and numbers-as-dots"""
    P = limb_poly(pts, [w] * len(pts), cap=False)
    Q = d.fill(P, CREAM, sd + 'f', 0.3)
    d.outline(Q, 2.6, sd + 'o', 2)
    C = catmull(pts, 8)
    from kit.ink import _normals
    N = _normals(C)
    for i in range(0, len(C), 3):
        L = w * (0.45 if i % 12 == 0 else 0.25)
        a = C[i] + N[i] * w / 2
        d.ink([a, a - N[i] * L], 1.4, sd + 't%d' % i, taper=(0, .5))
        if i % 12 == 0:
            q = C[i] - N[i] * w * .15
            d.path(path_d(ellipse_pts(q[0], q[1], 2.2, 2.2, 6)), RED)


def doctor_body(d, sd='doc'):
    for sg in (-1, 1):
        x = CX + sg * 60
        leg = limb_poly([(x, 1220), (x + sg * 6, 1400)], [100, 84], cap=False)
        shaded(d, leg, WOOD_D if sg > 0 else mix(WOOD, INK, .25), None, sd + 'leg%d' % sg)
        shoe = [(x - 46, 1392), (x + 46 + sg * 20, 1396), (x + 60 + sg * 22, 1442), (x - 50, 1442)]
        shaded(d, shoe, HAT, None, sd + 'sh%d' % sg)
    # round body: brown coat (wood tone), cream waistcoat
    body = [(CX - 150, 990), (CX + 150, 990), (CX + 215, 1100), (CX + 220, 1220), (CX + 160, 1270), (CX - 160, 1270),
            (CX - 220, 1220), (CX - 215, 1100)]
    shaded(d, body, WOOD, WOOD_D, sd + 'coat', SH_ANG, 30)
    vest = [(CX - 70, 980), (CX + 70, 980), (CX + 110, 1150), (CX + 70, 1250), (CX - 70, 1250), (CX - 110, 1150)]
    shaded(d, vest, CREAM, CREAM_D, sd + 'vest', SH_ANG, 40)
    for i in range(4):
        d.shape(ellipse_pts(CX, 1020 + i * 55, 6, 6, 8), GOLD, sd + 'b%d' % i, 2, jit=.2, breaks=1)
    # watch chain across the belly
    d.ink([(CX - 80, 1130), (CX - 20, 1160), (CX + 70, 1135)], 2.6, sd + 'chain', color=GOLD, taper=(0, 0))
    sparkle(d, CX + 70, 1135, 7)
    # belly stretch ticks
    for i in range(4):
        d.fine([(CX - 40 + i * 24, 1190), (CX - 30 + i * 24, 1200)], 2, sd + 'bt%d' % i)
    shaded(d, [(CX - 50, 950), (CX + 50, 950), (CX + 54, 1000), (CX - 54, 1000)], SKIN_D, None, sd + 'neck', w=3)
    shaded(d, [(CX - 60, 975), (CX + 60, 975), (CX + 30, 1030), (CX - 30, 1030)], CREAM, None, sd + 'crav', w=3)
    # measuring tape slung round the neck
    tape(d, [(CX - 100, 985), (CX - 120, 1080), (CX - 110, 1210)], sd + 'tL')
    tape(d, [(CX + 100, 985), (CX + 116, 1060), (CX + 104, 1160)], sd + 'tR')


DOC_ARMS = {
    'r_down':  ((CX - 175, 1020), (CX - 215, 1120), (CX - 210, 1220), 'relaxed', None),
    'l_down':  ((CX + 175, 1020), (CX + 215, 1120), (CX + 210, 1220), 'relaxed', None),
    'r_tape':  ((CX - 175, 1020), (CX - 290, 1060), (CX - 380, 990), 'hold', -2.85),
    'l_tape':  ((CX + 175, 1020), (CX + 290, 1060), (CX + 380, 990), 'hold', -0.3),
    'r_write': ((CX - 175, 1020), (CX - 230, 1140), (CX - 80, 1150), 'hold', 0.1),
    'l_book':  ((CX + 175, 1020), (CX + 220, 1140), (CX + 80, 1120), 'open', 3.3),
    'r_up':    ((CX - 175, 1020), (CX - 260, 960), (CX - 270, 830), 'point', -1.5),
    'r_stretch': ((CX - 175, 1020), (CX - 300, 1100), (CX - 395, 1120), 'hold', -2.85),   # tape held out at chest height
    'l_stretch': ((CX + 175, 1020), (CX + 300, 1100), (CX + 395, 1120), 'hold', -0.3),
}


def make_doctor():
    C = Character('doc', 900, 1500)
    for e in ('neutral', 'blink', 'focus', 'shock', 'joy', 'smug', 'fear'):
        C.add('head_' + e, (lambda d, e=e: build_head(d, DOCTOR, e, 'doc')), (CX, 960), z=10)
    C.add('body', doctor_body, (CX, 1440), z=5)
    for k, (s, e, w, hp, ha) in DOC_ARMS.items():
        side = -1 if k[0] == 'r' else 1

        def fn(d, s=s, e=e, w=w, hp=hp, ha=ha, k=k, side=side):
            arm(d, [s, e, w], 'doc' + k, side, hp, ha, lit=side < 0, sleeve=WOOD, sleeve_d=WOOD_D, cuff=CREAM,
                width=(84, 74, 64), hand_scale=2.1, ring=(k == 'l_book'))
            if k == 'r_write':
                quill(d, w[0] + 60, w[1] - 10, -2.2, 0.75, 'docq')
            if k == 'l_book':
                # ledger: open book, cream pages, "5 . 2" as ruled marks
                bk = [(w[0] - 150, w[1] - 70), (w[0] + 30, w[1] - 90), (w[0] + 40, w[1] + 40), (w[0] - 140, w[1] + 60)]
                shaded(d, bk, CREAM, None, 'docbk', w=3.4)
                d.ink([(w[0] - 55, w[1] - 80), (w[0] - 50, w[1] + 50)], 3, 'docbkm', taper=(.1, .1))
                for i in range(5):
                    d.fine([(w[0] - 135, w[1] - 50 + i * 20), (w[0] - 65, w[1] - 54 + i * 20)], 1.8, 'docl%d' % i)
        C.add('arm_' + k, fn, s, z=(12 if k not in ('r_down', 'l_down') else 4))
    return C


# =============================================================== GRENADIER (giant)
GCX = 550


def bearskin(d, sd='gren'):
    P = [(GCX - 190, 470), (GCX - 220, 300), (GCX - 180, 130), (GCX - 90, 50), (GCX + 20, 32), (GCX + 120, 60),
         (GCX + 200, 150), (GCX + 225, 310), (GCX + 195, 470)]
    r = rng(sd + 'fur')
    Q = jitter_closed(P, r, 6)
    d.path(path_d(Q), '#22150f')
    dash_rows(d, Q, spacing=13, dash=12, gap=8, angle=-1.45, seed=sd + 'dr', w=1.8, color=COBALT_L, op=0.55, tilt=0.2)
    # barbed silhouette
    edge = barbed_edge(Q[::3], 8, 40, r, inward=1)
    d.ink(np.vstack([edge, edge[:1]]), 3.2, sd + 'edge', taper=(0, 0))
    # gold plate with an eagle-ish emblem, red cords, red plume
    plate = [(GCX - 70, 330), (GCX + 70, 330), (GCX + 80, 450), (GCX - 80, 450)]
    shaded(d, plate, GOLD, GOLD_D, sd + 'plate', SH_ANG, 10, w=3.4)
    d.ink([(GCX - 40, 400), (GCX, 360), (GCX + 40, 400)], 4, sd + 'eagle', taper=(.2, .2))
    d.ink([(GCX, 362), (GCX, 430)], 4, sd + 'eagle2', taper=(.1, .4))
    sparkle(d, GCX - 40, 352, 9)
    plume = [(GCX + 170, 300), (GCX + 200, 160), (GCX + 230, 40), (GCX + 252, 150), (GCX + 236, 300)]
    shaded(d, plume, RED, RED_D, sd + 'plume', SH_ANG, 0, w=3.4)
    ticks(d, plume, 14, 16, -1.4, sd + 'pt', 1.6, spread=.2)
    d.ink([(GCX - 180, 420), (GCX - 60, 470), (GCX + 80, 470), (GCX + 190, 420)], 4, sd + 'cord', color=RED, taper=(0, 0))


def gren_front(d, drop, expr, sd='gren'):
    bearskin(d, sd)
    # handlebar moustache + mutton-chop whiskers, solid black barbed
    r = rng(sd + 'm')
    for sg in (-1, 1):
        P = [(GCX, 600), (GCX + sg * 60, 592), (GCX + sg * 120, 608), (GCX + sg * 170, 590), (GCX + sg * 190, 560),
             (GCX + sg * 176, 574), (GCX + sg * 150, 628), (GCX + sg * 80, 640), (GCX, 628)]
        P = jitter_closed(P, r, 2)
        d.path(path_d(P), INK)
        wh = barbed_edge([(GCX + sg * 168, 480), (GCX + sg * 180, 560), (GCX + sg * 170, 640)], 12, 6, r, inward=sg)
        d.fill(np.vstack([[(GCX + sg * 210, 470)], wh, [(GCX + sg * 210, 650)]]), INK, sd + 'wh%d' % sg, 0.5)


GRENADIER = dict(
    cx=GCX, jaw_y=640, halfw=190, drop_k=0.8,
    outline=[(GCX - 170, 470), (GCX + 170, 470), (GCX + 200, 560), (GCX + 215, 650), (GCX + 190, 720),
             (GCX + 110, 760), (GCX, 770), (GCX - 110, 760), (GCX - 190, 720), (GCX - 215, 650), (GCX - 200, 560)],
    ears=[],
    highlights=[(GCX - 120, 680, 30, 16, 0), (GCX - 60, 560, 20, 10, 0)],
    lines=[([(GCX - 70, 742), (GCX, 752), (GCX + 70, 742)], 3.6), ([(GCX - 30, 728), (GCX, 740), (GCX + 30, 728)], 2.4, FINE)],
    stubble=[(GCX - 190, 660), (GCX + 190, 660), (GCX + 160, 740), (GCX, 765), (GCX - 160, 740)], stub_n=80,
    eyes=[(GCX - 52, 520), (GCX + 52, 520)], eye_s=15, brow_dy=1.4, brow_w=9, bags=1,
    nose=(GCX, 562, 30, 'bulb'), mouth=(GCX, 668, 30), folds=False, grin_k=1.6,
    shade_band=[(GCX - 260, 440), (GCX + 260, 440), (GCX + 260, 500), (GCX, 512), (GCX - 260, 500)],
    front=lambda d, dr, e: gren_front(d, dr, e),
)


def gren_body(d, sd='gren'):
    for sg in (-1, 1):
        x = GCX + sg * 100
        leg = limb_poly([(x, 1300), (x + sg * 10, 1560), (x + sg * 6, 1800)], [190, 150, 128], cap=False)
        shaded(d, leg, CREAM if sg < 0 else CREAM_D, None, sd + 'leg%d' % sg)
        gait = [(x - 70, 1580), (x + 70, 1580), (x + 74, 1830), (x + 110 + sg * 10, 1850), (x - 76, 1860)]
        shaded(d, gait, HAT, None, sd + 'g%d' % sg)
        for i in range(5):
            d.shape(ellipse_pts(x + 50 * sg, 1610 + i * 44, 5, 5, 6), GOLD, sd + 'gb%d%d' % (sg, i), 1.6, jit=.1, breaks=1)
    torso = [(GCX - 260, 800), (GCX + 260, 800), (GCX + 300, 1000), (GCX + 290, 1340), (GCX - 290, 1340), (GCX - 300, 1000)]
    shaded(d, torso, COBALT, COBALT_D, sd + 'torso', SH_ANG, 60)
    for sg in (-1, 1):   # wide cream lapels
        lap = [(GCX + sg * 40, 790), (GCX + sg * 150, 800), (GCX + sg * 160, 1180), (GCX + sg * 40, 1200)]
        shaded(d, lap, CREAM if sg < 0 else CREAM_D, None, sd + 'lap%d' % sg, w=3.8)
        for i in range(6):
            d.shape(ellipse_pts(GCX + sg * 130, 830 + i * 64, 8, 8, 8), GOLD, sd + 'lb%d%d' % (sg, i), 2, jit=.2, breaks=1)
    # cross belt
    belt = [(GCX - 260, 820), (GCX - 190, 800), (GCX + 290, 1240), (GCX + 230, 1290)]
    shaded(d, belt, CREAM, None, sd + 'belt', w=3.4)
    d.shape(ellipse_pts(GCX + 10, 1030, 26, 22, 12), GOLD, sd + 'bp', 2.6, jit=.3, breaks=1)
    sparkle(d, GCX, 1022, 10)
    shaded(d, [(GCX - 300, 1280), (GCX + 300, 1280), (GCX + 300, 1340), (GCX - 300, 1340)], CREAM, None, sd + 'waist', w=3.4)
    # neck
    shaded(d, [(GCX - 110, 740), (GCX + 110, 740), (GCX + 120, 820), (GCX - 120, 820)], SKIN_D, None, sd + 'neck', w=3.6)
    shaded(d, [(GCX - 130, 790), (GCX + 130, 790), (GCX + 120, 830), (GCX - 120, 830)], RED, None, sd + 'stock', w=3.4)


def gren_epaul(d, sd='gren'):
    for sg in (-1, 1):
        ex = GCX + sg * 250
        ep = [(ex - 80, 790), (ex + 80, 790), (ex + 90, 840), (ex - 90, 840)]
        shaded(d, ep, RED, RED_D if sg > 0 else None, sd + 'ep%d' % sg, w=3.4)
        for i in range(12):
            x = ex - 80 + i * 14.5
            d.ink([(x, 842), (x + sg * 3, 892)], 5, sd + 'f%d%d' % (sg, i), color=RED_D if i % 2 else RED, taper=(0, .5))
            d.ink([(x + 1, 844), (x + 3, 892)], 1.4, sd + 'fi%d%d' % (sg, i), taper=(0, .5))


def musket(d, x, y, sd='musket'):
    stock = [(x - 18, y + 300), (x + 18, y + 300), (x + 26, y + 420), (x - 30, y + 430)]
    barrel = [(x - 9, y - 520), (x + 9, y - 520), (x + 14, y + 300), (x - 14, y + 300)]
    shaded(d, barrel, CREAM_D, None, sd + 'b', w=3)
    d.ink([(x - 2, y - 500), (x - 2, y + 280)], 2, sd + 'bl', color='#fffbe8', op=.7, taper=(0, 0))
    shaded(d, [(x - 16, y - 120), (x + 16, y - 120), (x + 20, y + 320), (x - 20, y + 320)], WOOD, WOOD_D, sd + 'w', SH_ANG, 0, w=3.2)
    wood_grain(d, [(x - 14, y - 110), (x + 14, y - 110), (x + 16, y + 300), (x - 16, y + 300)], sd + 'wg', 14, 30)
    shaded(d, stock, WOOD, None, sd + 's', w=3.2)
    bay = [(x + 4, y - 520), (x + 12, y - 520), (x + 9, y - 760)]
    shaded(d, bay, CREAM, None, sd + 'bay', w=2.6)
    sparkle(d, x + 9, y - 700, 12)


GREN_ARMS = {
    'r_down':   ((GCX - 270, 840), (GCX - 320, 1080), (GCX - 300, 1300), 'relaxed', None),
    'l_musket': ((GCX + 270, 840), (GCX + 330, 1060), (GCX + 380, 1240), 'hold', 1.4),
    'r_salute': ((GCX - 270, 840), (GCX - 420, 690), (GCX - 250, 500), 'open', -0.45),   # flat hand at the temple, fingers to the brim
    'r_cheer':  ((GCX - 270, 840), (GCX - 380, 640), (GCX - 360, 420), 'fist', -1.6),
}


def make_grenadier(key='gren'):
    C = Character(key, 1100, 1900)
    for e in ('neutral', 'blink', 'joy', 'laugh', 'shock', 'smug'):
        C.add('head_' + e, (lambda d, e=e: build_head(d, GRENADIER, e, key)), (GCX, 770), z=10)
    C.add('body', gren_body, (GCX, 1850), z=5)
    C.add('epaulettes', gren_epaul, (GCX, 840), z=13)
    for k, (s, e, w, hp, ha) in GREN_ARMS.items():
        side = -1 if k[0] == 'r' else 1

        def fn(d, s=s, e=e, w=w, hp=hp, ha=ha, k=k, side=side):
            if k == 'l_musket':
                musket(d, w[0] + 30, w[1] - 60, key + 'mk')
            arm(d, [s, e, w], key + k, side, hp, ha, lit=side < 0, sleeve=COBALT, sleeve_d=COBALT_D, cuff=RED,
                width=(150, 128, 108), hand_scale=3.0)
        C.add('arm_' + k, fn, s, z=(12 if k != 'r_down' else 4))
    return C


# =============================================================== EXTRAS (single body drawings + a few heads)
def bonnet_back(d, drop, expr, sd='wom'):
    P = [(CX - 200, 760), (CX - 190, 600), (CX - 110, 520), (CX, 500), (CX + 110, 520), (CX + 190, 600), (CX + 200, 760),
         (CX + 150, 720), (CX - 150, 720)]
    shaded(d, P, CREAM, CREAM_D, sd + 'bon', SH_ANG, 40, w=4)
    dash_rows(d, jitter_closed(P, rng('x'), 1), 16, 7, 9, 0.2, sd + 'bdr', 1.5, color=GOLD_D, op=.6, tilt=1.2)


def bonnet_front(d, drop, expr, sd='wom'):
    # brim edge + red ribbon tied under the chins
    d.ink([(CX - 175, 700), (CX - 120, 600), (CX, 570), (CX + 120, 600), (CX + 175, 700)], 5, sd + 'brim', taper=(.1, .1))
    for sg in (-1, 1):
        rb = jaw_warp([(CX + sg * 170, 700), (CX + sg * 150, 850), (CX + sg * 40, 900), (CX + sg * 30, 880),
                       (CX + sg * 130, 830), (CX + sg * 150, 700)], 860, drop * .8)
        shaded(d, rb, RED, None, sd + 'rib%d' % sg, w=3)
    d.shape(ellipse_pts(CX, 905 + drop * .8, 26, 18, 10), RED, sd + 'knot', 3, jit=.4, breaks=1)


WOMAN = dict(
    cx=CX, jaw_y=830, halfw=150,
    outline=[(CX - 140, 640), (CX - 70, 600), (CX, 592), (CX + 70, 600), (CX + 140, 640), (CX + 160, 740),
             (CX + 150, 830), (CX + 100, 880), (CX, 900), (CX - 100, 880), (CX - 150, 830), (CX - 160, 740)],
    highlights=[(CX - 90, 780, 26, 14, -.2)],
    lines=[([(CX - 110, 880), (CX, 922), (CX + 110, 880)], 3.6), ([(CX - 80, 905), (CX, 940), (CX + 80, 905)], 2.4, FINE)],
    pores=[[(CX - 130, 760), (CX - 70, 760), (CX - 70, 820), (CX - 130, 820)]],
    eyes=[(CX - 46, 715), (CX + 46, 715)], eye_s=17, brow_dy=1.7, brow_w=5, bags=2,
    nose=(CX, 760, 26, 'bulb'), mouth=(CX, 830, 26), fold_s=44, grin_k=1.5,
    shade_band=[(CX - 200, 560), (CX + 200, 560), (CX + 200, 640), (CX, 656), (CX - 200, 640)],
    back=lambda d, dr, e: bonnet_back(d, dr, e), front=lambda d, dr, e: bonnet_front(d, dr, e),
)


def woman_body(d, sd='wom'):
    body = [(CX - 150, 900), (CX + 150, 900), (CX + 260, 1150), (CX + 300, 1440), (CX - 300, 1440), (CX - 260, 1150)]
    shaded(d, body, RED, RED_D, sd + 'dress', SH_ANG, 60)
    shawl = [(CX - 180, 900), (CX + 180, 900), (CX + 230, 1040), (CX, 1160), (CX - 230, 1040)]
    plaid(d, jitter_closed(shawl, rng(sd + 'sj'), 1), GOLD, RED_D, CREAM, 30, sd + 'pl', 3)
    d.outline(jitter_closed(shawl, rng(sd + 'sj'), 1), 3.8, sd + 'so', 2)
    for i in range(9):   # fringe
        x = CX - 180 + i * 45
        d.ink([(x, 1040 + abs(i - 4) * -10 + 60), (x + 4, 1080 + abs(i - 4) * -10 + 60)], 3, sd + 'fr%d' % i, taper=(0, .6))
    # hands clasped on the belly
    hand(d, CX - 130, 1100, 2.0, 0.25, 'relaxed', True, flip=False, seed=sd + 'hL')
    hand(d, CX + 130, 1110, 2.0, math.pi - 0.25, 'relaxed', False, flip=True, seed=sd + 'hR')


GENT = dict(
    cx=CX, jaw_y=760, halfw=100,
    outline=[(CX - 95, 560), (CX - 60, 520), (CX, 512), (CX + 60, 520), (CX + 95, 560), (CX + 108, 650),
             (CX + 100, 740), (CX + 70, 820), (CX + 20, 870), (CX - 30, 860), (CX - 80, 800), (CX - 105, 720), (CX - 108, 640)],
    ears=[(CX - 108, 650, 16, 26, -1), (CX + 108, 650, 16, 26, 1)],
    highlights=[(CX - 50, 690, 16, 10, -.3)],
    lines=[([(CX - 60, 700), (CX - 50, 760)], 2.4, FINE), ([(CX + 60, 700), (CX + 50, 760)], 2.4, FINE)],
    stubble=[(CX - 70, 790), (CX + 70, 790), (CX + 30, 860), (CX - 30, 856)], stub_n=20,
    eyes=[(CX - 36, 640), (CX + 36, 640)], eye_s=14, brow_dy=1.8, brow_w=5, bags=2,
    nose=(CX + 6, 690, 30, 'long'), mouth=(CX + 6, 770, 22), fold_s=34, grin_k=1.5,
    shade_band=[(CX - 200, 500), (CX + 200, 500), (CX + 200, 590), (CX, 600), (CX - 200, 590)],
    front=lambda d, dr, e: tophat(d),
)


def tophat(d, sd='gent'):
    crown = [(CX - 90, 300), (CX + 90, 300), (CX + 100, 540), (CX - 100, 540)]
    shaded(d, crown, '#22150f', None, sd + 'th', w=4)
    ticks(d, crown, 16, 30, 1.57, sd + 'ths', 1.4, COBALT_L, op=.5, spread=.05)
    shaded(d, [(CX - 90, 500), (CX + 90, 500), (CX + 96, 530), (CX - 96, 530)], RED, None, sd + 'band', w=3)
    shaded(d, [(CX - 150, 530), (CX + 150, 530), (CX + 160, 560), (CX - 160, 560)], '#22150f', None, sd + 'brim', w=4)


def gent_body(d, sd='gent'):
    for sg in (-1, 1):
        leg = limb_poly([(CX + sg * 36, 1160), (CX + sg * 40, 1430)], [60, 50], cap=False)
        shaded(d, leg, CREAM if sg < 0 else CREAM_D, None, sd + 'l%d' % sg)
        shaded(d, [(CX + sg * 36 - 30, 1410), (CX + sg * 36 + 40, 1414), (CX + sg * 36 + 50, 1442), (CX + sg * 36 - 32, 1442)],
               '#22150f', None, sd + 's%d' % sg)
    coat = [(CX - 110, 870), (CX + 110, 870), (CX + 130, 1180), (CX - 130, 1180)]
    shaded(d, coat, GOLD_D, mix(GOLD_D, VIOLET, .4), sd + 'coat', SH_ANG, 30)
    shaded(d, [(CX - 40, 860), (CX + 40, 860), (CX + 30, 1000), (CX - 30, 1000)], CREAM, None, sd + 'shirt', w=3)
    for sg in (-1, 1):     # real sleeves down to the hands (no floating hands)
        arm(d, [(CX + sg * 100, 900), (CX + sg * 128, 1010), (CX + sg * 124, 1100)], sd + 'arm%d' % sg, sg, 'relaxed',
            None, lit=sg < 0, sleeve=GOLD_D, sleeve_d=mix(GOLD_D, VIOLET, .4), cuff=CREAM, hand_scale=1.8,
            width=(58, 52, 46))


def marshal_back(d, drop, expr, sd='mar'):
    pass


def marshal_front(d, drop, expr, sd='mar'):
    # bicorne worn front-to-back with a red plume and gold trim (different silhouette from Napoleon's)
    P = [(CX - 120, 600), (CX - 100, 470), (CX - 40, 400), (CX + 40, 400), (CX + 100, 470), (CX + 120, 600)]
    shaded(d, P, '#22150f', None, sd + 'hat', w=4)
    d.ink([(CX - 112, 590), (CX - 90, 470), (CX - 38, 408), (CX + 38, 408), (CX + 90, 470), (CX + 112, 590)], 5, sd + 'tr',
          color=GOLD, taper=(0, 0))
    plume = [(CX - 60, 420), (CX - 20, 340), (CX + 50, 300), (CX + 90, 330), (CX + 40, 400)]
    shaded(d, plume, RED, RED_D, sd + 'pl', SH_ANG, 0, w=3.4)
    ticks(d, plume, 14, 14, -0.6, sd + 'plt', 1.6, spread=.3)
    # big black walrus moustache
    r = rng(sd + 'mo')
    bot = barbed_edge([(CX + 90, 770), (CX, 800), (CX - 90, 770)], 16, 9, r, inward=1)
    d.fill(np.vstack([[(CX - 80, 740), (CX, 730), (CX + 80, 740)], bot]), INK, sd + 'mf', 0.3)


MARSHAL = dict(
    cx=CX, jaw_y=780, halfw=150,
    outline=[(CX - 120, 600), (CX + 120, 600), (CX + 160, 680), (CX + 170, 760), (CX + 140, 840), (CX, 880),
             (CX - 140, 840), (CX - 170, 760), (CX - 160, 680)],
    ears=[(CX - 168, 700, 18, 28, -1), (CX + 168, 700, 18, 28, 1)],
    highlights=[(CX - 100, 740, 22, 12, -.2)],
    lines=[([(CX - 90, 860), (CX, 900), (CX + 90, 860)], 3.4)],
    pores=[[(CX - 150, 720), (CX - 90, 720), (CX - 90, 800), (CX - 150, 800)]],
    eyes=[(CX - 46, 660), (CX + 46, 660)], eye_s=15, brow_dy=1.5, brow_w=9, bags=3,
    nose=(CX, 705, 30, 'bulb'), mouth=(CX, 805, 24), fold_s=48, grin_k=1.7,
    shade_band=[(CX - 200, 580), (CX + 200, 580), (CX + 200, 630), (CX, 640), (CX - 200, 630)],
    front=lambda d, dr, e: marshal_front(d, dr, e),
)


def marshal_body(d, sd='mar'):
    for sg in (-1, 1):
        leg = limb_poly([(CX + sg * 60, 1180), (CX + sg * 64, 1430)], [96, 80], cap=False)
        shaded(d, leg, CREAM if sg < 0 else CREAM_D, None, sd + 'l%d' % sg)
        shaded(d, [(CX + sg * 60 - 44, 1300), (CX + sg * 60 + 44, 1300), (CX + sg * 60 + 50 + sg * 10, 1442), (CX + sg * 60 - 50, 1442)],
               '#22150f', None, sd + 'b%d' % sg)
    coat = [(CX - 200, 900), (CX + 200, 900), (CX + 240, 1120), (CX + 220, 1220), (CX - 220, 1220), (CX - 240, 1120)]
    shaded(d, coat, COBALT_D, None, sd + 'coat', w=4.2)
    # gold oak-leaf embroidery (scrolls) down the front
    for i in range(5):
        scroll_motif(d, CX - 60, 940 + i * 55, 22, sd + 'sc%d' % i, color=GOLD, w=2.4)
        scroll_motif(d, CX + 60, 940 + i * 55, 22, sd + 'scr%d' % i, color=GOLD, w=2.4)
    sash = [(CX - 220, 1100), (CX + 220, 1100), (CX + 220, 1150), (CX - 220, 1150)]
    shaded(d, sash, RED, None, sd + 'sash', w=3.4)
    for sg in (-1, 1):     # sleeves down to the hands
        arm(d, [(CX + sg * 190, 930), (CX + sg * 236, 1060), (CX + sg * 226, 1165)], sd + 'arm%d' % sg, sg, 'relaxed',
            None, lit=sg < 0, ring=sg > 0, sleeve=COBALT_D, sleeve_d=mix(COBALT_D, INK, .25), cuff=RED, hand_scale=2.1,
            width=(84, 76, 66))


def make_extra(key, spec, body_fn, exprs, neck_anchor):
    C = Character(key, 900, 1500)
    C.add('body', body_fn, (CX, 1440), z=5)
    for e in exprs:
        C.add('head_' + e, (lambda d, e=e: build_head(d, spec, e, key)), neck_anchor, z=10)
    return C


def make_extras():
    return dict(
        woman=make_extra('wom', WOMAN, woman_body, ('neutral', 'laugh', 'shock', 'blink'), (CX, 900)),
        gent=make_extra('gent', GENT, gent_body, ('neutral', 'laugh', 'shock', 'blink'), (CX, 860)),
        marshal=make_extra('mar', MARSHAL, marshal_body, ('neutral', 'awe', 'shock', 'blink', 'laugh'), (CX, 880)),
    )
