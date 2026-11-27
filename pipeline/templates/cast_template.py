"""Cast for episode {name}. Every story gets a NEW cast (brief). Characters are assembled from an archetype spec:
  build   'huge' | 'average' | 'thin' | 'short'      (vary across the cast: one huge, one thin, one short)
  hair    'short' | 'long' | 'bald' | 'bun' | 'mullet' | 'curly'   + hair colour
  hat     None | 'cap' | 'fedora' | 'beanie' | 'police'
  face    'beard' | 'moustache' | 'stubble' | 'clean';  glasses True/False;  gold teeth list e.g. [2, 3]
  nose    'bulb' | 'long' | 'hook';  age 0..2 (bags, jowl lines)
  top     'plaid' | 'knit' | 'plain' | 'suit' | 'uniform' + colours;  trousers colour;  arms_hair True/False
One silhouette idea and one feature you'd recognise from across a room per character.
TRUE CRIME: victims get gentle designs (age 0, clean, no gold teeth, soft colours); anyone real and alive gets an
invented, non-likeness design (brief: never draw a real living person)."""
import math
from kit.ink import *
from kit.headgen import build_head, EXPR
from kit.rig import Character, limb_poly, shaded
from cast.napoleon import arm, SH_ANG

CX = 450
BUILD = dict(huge=(1.45, 1.25), average=(1.0, 1.0), thin=(0.72, 0.9), short=(1.15, 0.92))   # (body width, head width)


# ------------------------------------------------------------------ head pieces (drawn in front of / behind the face)
def _hair(style, color, w, sd):
    dark = mix(color, INK, .45)

    def back(d, drop, expr):
        if style == 'long':
            P = [(CX - w * 1.15, 560), (CX - w * 1.05, 480), (CX, 440), (CX + w * 1.05, 480), (CX + w * 1.15, 560),
                 (CX + w * 1.2, 900), (CX + w * .7, 960), (CX - w * .7, 960), (CX - w * 1.2, 900)]
            d.shape(P, color, sd + 'lb', 4.0, jit=2)
            ticks(d, P, 60, 40, math.pi / 2, sd + 'lt', 1.8, dark, op=.7, spread=.15)
        elif style == 'mullet':
            P = [(CX - w * .95, 640), (CX + w * .95, 640), (CX + w * 1.05, 900), (CX - w * 1.05, 900)]
            d.shape(P, color, sd + 'mb', 3.6, jit=2)
        elif style == 'bun':
            d.shape(ellipse_pts(CX, 450, 60, 50, 16), color, sd + 'bun', 3.4, jit=1)

    def front(d, drop, expr):
        if style == 'bald':
            for sg in (-1, 1):                       # side fringe
                P = barbed_edge([(CX + sg * w * .9, 600), (CX + sg * w * 1.02, 660), (CX + sg * w * .98, 720)], 12, 6,
                                rng(sd + 'fr%d' % sg), inward=-sg)
                d.fill(np.vstack([P, [(CX + sg * w * .85, 700)]]), color, sd + 'frf%d' % sg, .5)
            return
        top = [(CX - w * 1.0, 600), (CX - w * 1.02, 520), (CX - w * .5, 470), (CX + w * .4, 462), (CX + w * 1.0, 505),
               (CX + w * 1.04, 600), (CX + w * .7, 545), (CX - w * .1, 530), (CX - w * .7, 555)]
        if style == 'curly':
            Q = jitter_closed(top, rng(sd + 'cj'), 2)
            d.fill(Q, color, sd + 'cf', 1)
            for i in range(26):
                a = i / 25 * math.pi
                cx, cy = CX - math.cos(a) * w * 1.0, 560 - math.sin(a) * 80
                d.shape(ellipse_pts(cx, cy, 22, 20, 10), color, sd + 'cc%d' % i, 2.2, jit=.4, breaks=1)
            return
        d.shape(top, color, sd + 'tf', 3.8, jit=1.5)
        ticks(d, top, 36, 24, math.pi / 2 + .5, sd + 'tt', 1.6, dark, op=.8, spread=.3)
        if style == 'long':
            for sg in (-1, 1):                       # curtains of hair down the sides of the face
                P = [(CX + sg * w * .95, 560), (CX + sg * w * 1.12, 600), (CX + sg * w * 1.1, 860), (CX + sg * w * .9, 820)]
                d.shape(P, color, sd + 'cur%d' % sg, 3.4, jit=1.2)
    return back, front


def _hat(kind, color, w, sd):
    def f(d):
        if kind == 'cap':
            d.shape([(CX - w * 1.02, 560), (CX - w * .9, 455), (CX, 425), (CX + w * .9, 455), (CX + w * 1.02, 560)], color, sd + 'cap', 3.8, jit=.8)
            d.shape([(CX - w * .3, 560), (CX + w * 1.6, 548), (CX + w * 1.5, 585), (CX - w * .3, 590)], mix(color, INK, .3), sd + 'bill', 3.4, jit=.4)
            d.shape(ellipse_pts(CX, 432, 12, 8, 8), mix(color, INK, .4), sd + 'btn', 2, jit=.1, breaks=1)
        elif kind == 'beanie':
            P = [(CX - w * 1.04, 590), (CX - w * .95, 470), (CX, 420), (CX + w * .95, 470), (CX + w * 1.04, 590)]
            d.shape(P, color, sd + 'bea', 3.8, jit=1)
            dash_rows(d, P, 14, 10, 8, math.pi / 2, sd + 'knit', 1.8, color=mix(color, INK, .35), op=.8, tilt=0)
            d.shape([(CX - w * 1.06, 560), (CX + w * 1.06, 560), (CX + w * 1.06, 600), (CX - w * 1.06, 600)], mix(color, INK, .2), sd + 'cuff', 3, jit=.4)
        elif kind == 'fedora':
            d.shape([(CX - w * 1.7, 560), (CX + w * 1.7, 560), (CX + w * 1.5, 590), (CX - w * 1.5, 590)], color, sd + 'brim', 3.6, jit=.4)
            d.shape([(CX - w * .9, 562), (CX + w * .9, 562), (CX + w * .8, 420), (CX, 445), (CX - w * .8, 420)], color, sd + 'crown', 3.8, jit=.5)
            d.shape([(CX - w * .9, 530), (CX + w * .9, 530), (CX + w * .9, 560), (CX - w * .9, 560)], INK, sd + 'band', 2.4, jit=.2)
        elif kind == 'police':
            d.shape([(CX - w * 1.1, 470), (CX + w * 1.1, 470), (CX + w * 1.0, 560), (CX - w * 1.0, 560)], color, sd + 'pc', 3.8, jit=.4)
            d.shape([(CX - w * .9, 555), (CX + w * .9, 555), (CX + w * .7, 600), (CX - w * .7, 600)], INK, sd + 'peak', 3.2, jit=.3)
            d.shape(ellipse_pts(CX, 510, 22, 26, 10), GOLD, sd + 'badge', 2.4, jit=.2)
            sparkle(d, CX - 8, 500, 10)
    return f


def _face_extra(face, glasses, w, hair_color, sd):
    def f(d, drop, expr):
        if face == 'beard':
            P = barbed_edge([(CX - w * .92, 740), (CX - w * .6, 900 + drop), (CX, 950 + drop), (CX + w * .6, 900 + drop),
                             (CX + w * .92, 740)], 18, 12, rng(sd + 'bd'), inward=-1)
            Q = np.vstack([P, [(CX + w * .5, 800 + drop * .5), (CX, 830 + drop), (CX - w * .5, 800 + drop * .5)]])
            d.fill(Q, hair_color, sd + 'beard', 1)
            ticks(d, Q, 50, 16, math.pi / 2, sd + 'bt', 1.6, mix(hair_color, INK, .5), op=.8, spread=.3)
        elif face == 'moustache':
            for sg in (-1, 1):
                P = barbed_edge([(CX + 6, 742), (CX + 6 + sg * 50, 735), (CX + 6 + sg * 95, 768)], 10, 6, rng(sd + 'm%d' % sg))
                d.fill(np.vstack([P, [(CX + 6 + sg * 50, 760)]]), hair_color, sd + 'mf%d' % sg, .5)
        if glasses:
            for sg in (-1, 1):
                d.ink(ellipse_pts(CX + sg * 40, 640, 30, 24, 18).tolist() + [ellipse_pts(CX + sg * 40, 640, 30, 24, 18)[0].tolist()], 3.2,
                      sd + 'gl%d' % sg, closed=False, taper=(0, 0))
            d.ink([(CX - 10, 636), (CX + 10, 636)], 3.0, sd + 'glb', taper=(0, 0))
    return f


def head_spec(sd, build='average', hair='short', hair_color=INK, hat=None, hat_color=COBALT, face='stubble', glasses=False,
              nose='bulb', age=1, gold=None):
    hw = BUILD[build][1]
    w = 110 * hw
    back, front_hair = _hair(hair, hair_color, w, sd + 'h')
    hat_fn = _hat(hat, hat_color, w, sd + 'hat') if hat else None
    extra = _face_extra(face, glasses, w, hair_color if hair != 'bald' else mix(INK, CREAM, .2), sd)

    def front(d, drop, expr):
        if not hat or hair in ('long', 'curly', 'mullet', 'bald'):
            front_hair(d, drop, expr)
        if hat_fn:
            hat_fn(d)
        extra(d, drop, expr)

    lines = []
    if age >= 1:
        lines += [([(CX - 60, 705), (CX - 50, 765)], 2.4, FINE), ([(CX + 60, 705), (CX + 50, 765)], 2.4, FINE)]
    if age >= 2:
        lines += [([(CX - 50, 560), (CX, 552), (CX + 50, 560)], 2.2, FINE), ([(CX - 70, 880), (CX, 900), (CX + 70, 880)], 3.0, INK)]
    return dict(
        cx=CX, jaw_y=760, halfw=w,
        outline=[(CX - w * .86, 560), (CX - w * .55, 515), (CX, 505), (CX + w * .55, 515), (CX + w * .86, 560), (CX + w, 650),
                 (CX + w * .92, 740), (CX + w * .64, 830), (CX + w * .2, 880), (CX - w * .27, 872), (CX - w * .73, 810),
                 (CX - w * .95, 720), (CX - w, 640)],
        ears=[(CX - w, 650, 16, 26, -1), (CX + w, 650, 16, 26, 1)],
        highlights=[(CX - w * .45, 700, 18, 11, -.3)],
        lines=lines,
        stubble=[(CX - 70, 795), (CX + 70, 795), (CX + 30, 865), (CX - 30, 860)] if face in ('stubble', 'moustache') else None,
        stub_n=30,
        eyes=[(CX - 38, 640), (CX + 38, 640)], eye_s=15, brow_dy=1.8, brow_w=6, bags=age + 1,
        nose=(CX + 6, 695, 32, nose), mouth=(CX + 6, 775, 24), fold_s=36, grin_k=1.8 if face in ('beard', 'moustache') else 1.5,
        gold=gold, back=back, front=front,
    )


# ------------------------------------------------------------------ bodies
def body_fn(top, coat, trousers, build='average', shoes=INK, sd='body', pattern2=None):
    bw = BUILD[build][0]

    def f(d):
        w = 120 * bw
        short = build == 'short'
        hip = 1180 if not short else 1240
        for sg in (-1, 1):
            leg = limb_poly([(CX + sg * 44 * bw, hip - 20), (CX + sg * 46 * bw, 1420)], [70 * bw, 58 * bw], cap=False)
            shaded(d, leg, trousers if sg < 0 else mix(trousers, VIOLET, .35), None, sd + 'l%d' % sg)
            shaded(d, [(CX + sg * 44 * bw - 36, 1405), (CX + sg * 44 * bw + 46, 1408), (CX + sg * 44 * bw + 56, 1442),
                       (CX + sg * 44 * bw - 38, 1442)], shoes, None, sd + 's%d' % sg)
        torso = [(CX - w, 880), (CX + w, 880), (CX + w * 1.12, hip), (CX - w * 1.12, hip)]
        if build == 'huge':
            torso = [(CX - w, 880), (CX + w, 880), (CX + w * 1.2, 1040), (CX + w * 1.1, hip), (CX - w * 1.1, hip), (CX - w * 1.2, 1040)]
        Q = shaded(d, torso, coat, mix(coat, VIOLET, .4), sd + 'coat', SH_ANG, 30)
        if top == 'plaid':
            plaid(d, Q, coat, mix(coat, INK, .3), pattern2 or CREAM, 26, sd + 'pl', 2.4)
            d.outline(np.asarray(Q), 4.0, sd + 'plo', 2)
        elif top == 'knit':
            dash_rows(d, Q, 12, 8, 7, math.pi / 2, sd + 'knit', 1.8, color=mix(coat, INK, .35), op=.8, tilt=0)
        if top in ('suit', 'uniform'):
            shaded(d, [(CX - 34, 880), (CX + 34, 880), (CX + 26, 1040), (CX - 26, 1040)], CREAM, None, sd + 'shirt', w=3)
            d.ink([(CX, 900), (CX + 4, 1040)], 8, sd + 'tie', color=pattern2 or RED_D, taper=(.1, .4))
            for sg in (-1, 1):
                d.ink([(CX + sg * 36, 880), (CX + sg * 70, 1000), (CX + sg * 40, 1060)], 3.0, sd + 'lap%d' % sg, taper=(.1, .1))
            if top == 'uniform':
                d.shape(ellipse_pts(CX - w * .55, 960, 18, 22, 10), GOLD, sd + 'badge', 2.4, jit=.2)
                sparkle(d, CX - w * .55 - 6, 950, 9)
        else:
            shaded(d, [(CX - 40, 870), (CX + 40, 870), (CX + 30, 940), (CX - 30, 940)], mix(coat, CREAM, .5), None, sd + 'neck', w=3)
        if build == 'huge':                                   # belt + belly fold
            d.shape([(CX - w * 1.1, hip - 40), (CX + w * 1.1, hip - 40), (CX + w * 1.1, hip - 12), (CX - w * 1.1, hip - 12)],
                    mix(WOOD, INK, .4), sd + 'belt', 3.0, jit=.4)
            d.shape(ellipse_pts(CX, hip - 26, 34, 18, 12), mix(CREAM, COBALT, .2), sd + 'buckle', 2.6, jit=.2)
    return f


def _arms(build, coat, sd, hairy=False):
    bw = BUILD[build][0]
    sx = 112 * bw
    tbl = {   # shoulder, elbow, wrist, hand pose, finger direction (None = along the forearm)
        'r_down':  ((CX - sx, 905), (CX - sx - 25, 1015), (CX - sx - 18, 1120), 'relaxed', None),
        'l_down':  ((CX + sx, 905), (CX + sx + 25, 1015), (CX + sx + 18, 1120), 'relaxed', None),
        'r_point': ((CX - sx, 905), (CX - sx - 120, 925), (CX - sx - 240, 865), 'point', None),
        'l_hip':   ((CX + sx, 905), (CX + sx + 90, 1005), (CX + sx + 10, 1085), 'fist', 3.0),
        'r_up':    ((CX - sx, 905), (CX - sx - 80, 805), (CX - sx - 60, 665), 'open', -1.7),
        'l_fist':  ((CX + sx, 905), (CX + sx + 110, 830), (CX + sx + 90, 690), 'fist', -1.6),
        'r_face':  ((CX - sx, 905), (CX - sx - 40, 1010), (CX - 50, 880), 'open', -1.15),    # hand to the mouth (shock/grief)
    }
    wid = (66 * bw, 58 * bw, 50 * bw)

    def mk(k, s, e, w, hp, ha):
        side = -1 if k[0] == 'r' else 1

        def fn(d):
            arm(d, [s, e, w], sd + k, side, hp, ha, lit=side < 0, sleeve=coat, sleeve_d=mix(coat, VIOLET, .4), cuff=mix(coat, CREAM, .5),
                hand_scale=1.9 * min(1.15, bw ** .5), width=wid)
            if hairy:
                ticks(d, [(e[0] - 30, e[1]), (e[0] + 30, e[1]), (w[0] + 25, w[1]), (w[0] - 25, w[1])], 18, 10, 1.2, sd + k + 'hr', 1.6, INK, op=.8)
        return fn
    return {k: (mk(k, *v), v[0]) for k, v in tbl.items()}


def make(key, build='average', exprs=('neutral', 'blink', 'anger', 'smug', 'joy', 'shock', 'fear', 'grief'),
         top='plain', coat=COBALT, trousers=WOOD, pattern2=None, arms_hair=False, **head):
    C = Character(key, 900, 1500)
    spec = head_spec(key, build=build, **head)
    from kit import views as V                       # back view uses this character's own hair colour
    hc = head.get('hair_color', INK)
    V.BACK_HAIR[key] = 'bald' if head.get('hair') == 'bald' else tuple(int(hc.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    for e in exprs:
        C.add('head_' + e, (lambda d, e=e: build_head(d, spec, e, key)), (CX, 880), z=10)
    C.add('body', body_fn(top, coat, trousers, build, sd=key, pattern2=pattern2), (CX, 1440), z=5)
    for k, (fn, piv) in _arms(build, coat, key, arms_hair).items():
        C.add('arm_' + k, fn, piv, z=(4 if k.endswith('down') else 12))
    return C


def cast():
    """four contrasting starter archetypes: replace them with the story's own people"""
    return dict(
        lead=make('{name}_lead', build='huge', hair='mullet', hair_color=INK, hat='cap', hat_color=RED_D, face='beard',
                  nose='bulb', age=1, gold=[3], top='plaid', coat=mix(COBALT_L, CREAM, .2), pattern2=COBALT, trousers=mix(COBALT, INK, .2),
                  arms_hair=True),
        second=make('{name}_2nd', build='thin', hair='long', hair_color=mix(GOLD, WOOD, .35), face='clean', glasses=True,
                    nose='long', age=0, top='knit', coat=mix(GOLD, CREAM, .3), trousers=mix(COBALT, CREAM, .3)),
        detective=make('{name}_det', build='average', hair='short', hair_color=mix(INK, CREAM, .25), hat='fedora', hat_color=mix(WOOD, INK, .4),
                       face='moustache', nose='hook', age=2, top='suit', coat=mix(WOOD, CREAM, .25), trousers=mix(WOOD, INK, .35)),
        officer=make('{name}_cop', build='short', hair='bald', hair_color=mix(INK, CREAM, .3), hat='police', hat_color=mix(COBALT, INK, .35),
                     face='stubble', nose='bulb', age=1, top='uniform', coat=mix(COBALT, INK, .25), trousers=mix(COBALT, INK, .4)),
    )
