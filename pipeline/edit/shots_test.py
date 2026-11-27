"""15-second test cut, v2 (0 - 15.45 s of the VO), built to the creator's brief AS READ FROM HIS REFERENCE:
one emotion per shot (changed only on a motivated word), faces alive inside it (blinks, eye darts, sweat),
bodies carrying every shot (walks, swings, flings, pumps), world events (tape, cannon, crown), ~2.2 s shots,
whips between shots, SFX under the voice. v1 (emotion flicker every 0.5 s) is kept in shots_test_v1.py."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np
from PIL import ImageDraw
from edit.engine import Actor, Shot
from edit import props, life as LF, sthelena, deathbed
from kit.compose import paste
from edit.shots import cast, crown_extra, NIGHT, WALL, captions as _all_captions

NAME = 'test15'
TITLE = 'Napoleon_test_15s_v2'
DURATION = 15.45
VO_START = 0.0

INKC = (23, 11, 8)
GOLDC = (230, 178, 46)


def tape_extra(t_pull, t_snap):
    """the doctor draws the tape out of its case between his hands (t_pull..t_snap), then it snaps taut and twangs"""
    def fn(layer, t, M):
        if t < t_pull:
            return
        a, b = np.array([62.0, 1112.0]), np.array([838.0, 1112.0])
        g = min(1.0, max(0.05, (t - t_pull) / (t_snap - t_pull)))
        g = g * g * (3 - 2 * g)
        dt = t - t_snap
        sag = (40 * g + 30) if dt < 0 else 70 * math.exp(-dt * 7) * math.cos(dt * 38)
        n = 24
        P = np.array([(a + (b - a) * (i / n) * g) + np.array([0.0, sag * math.sin(math.pi * i / n)]) for i in range(n + 1)])
        poly = np.vstack([P - [0, 11], (P + [0, 11])[::-1]])
        Q = (M @ np.c_[poly, np.ones(len(poly))].T).T[:, :2]
        s = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        dr = ImageDraw.Draw(layer)
        dr.polygon([tuple(q) for q in Q], fill=GOLDC + (255,), outline=INKC + (255,), width=max(2, int(4 * s)))
        for i in range(1, n):
            p = P[i]; L = 9 if i % 4 else 16
            q0 = M @ np.array([p[0], p[1] - 11, 1]); q1 = M @ np.array([p[0], p[1] - 11 + L, 1])
            dr.line([tuple(q0[:2]), tuple(q1[:2])], fill=INKC + (255,), width=max(1, int(2.5 * s)))
        # the tape case in the left hand
        c = M @ np.array([a[0], a[1], 1]); r = 34 * s
        dr.rounded_rectangle([c[0] - r, c[1] - r, c[0] + r, c[1] + r], radius=int(r * .35), fill=(194, 53, 42, 255),
                             outline=INKC + (255,), width=max(2, int(4 * s)))
    return fn


def build():
    c = cast()
    nap, doc, gren, mar = c['nap'], c['doc'], c['gren'], c['marshal']
    isl = props.island()
    head_bed = Actor(nap, 600, 1650, 0.55, head='dead', hat=False, rot=-math.pi / 2 + 0.12, only=('head',),
                     anchor=(450, 600), bob=0.25, sway=0.0, blink=False, darts=False)
    bed_img, sheet_img = deathbed.bedding(), deathbed.hands()
    head_bed.extra = lambda layer, t, M: paste(layer, sheet_img, M @ np.linalg.inv(head_bed.matrix(t, 0.0)))
    bedding = lambda frame, t, M: paste(frame, bed_img, M)
    sth = sthelena.image()
    hall_motes = LF.motes((500, 300, 1500, 2600), 50, seed=11)
    bed_motes = LF.motes((500, 900, 1600, 2400), 40, seed=12, color=(255, 205, 200))
    return [
        # 1 WIDE  "Napoleon is dead on a lonely island" - St Helena by moonlight: guard ship, Longwood's one lit
        #   window, clouds crossing the moon, grass in the wind; the camera pushes in on the window
        Shot(0.0, 1.40, cam0=(1000, 1520, 1680), cam1=(1040, 1330, 900), bg=sth, kind='wide',
             life=[LF.clouds(3, (420, 820), seed=4, speed=90), LF.sea((1330, 1840, 1680, 2900), 50, seed=6),
                   LF.flicker(1054, 1277, 34, seed=3), LF.flicker(360, 1945, 30, seed=5),
                   LF.smoke(889, 1135, seed=9, n=5, size=22, rise=40, color=(120, 120, 170)),
                   LF.grass([(150, 2330), (300, 2335), (450, 2400), (1600, 2560), (1800, 2525)], seed=3)]),
        # 2 CLOSE "...island," - the dead face on the pillow, blanket to the chin, his hat at his feet
        Shot(1.40, 2.68, 'bedroom', (600, 1640, 900), (480, 1650, 700), [head_bed], tint=NIGHT, kind='close',
             under=bedding, life=[bed_motes]),
        # 3 INSERT "and his doctor is reaching for a measuring tape." - he waddles in smug, draws the tape out,
        #   it snaps taut on "tape"; the camera pushes from the bed into the tape
        Shot(2.68, 5.30, 'bedroom', (1000, 2000, 1500), (1330, 2330, 980), kind='insert', under=bedding,
             actors=[head_bed,
                     Actor(doc, 1360, 2860, 1.05, head='smug', flip=True, arms=('arm_l_down', 'arm_r_down'),
                           armsched=[(3.55, ('arm_l_stretch', 'arm_r_stretch'))], heads=[(4.30, 'joy')],
                           enter=(2300, 0.85), shadow=WALL, seed=3, extra=tape_extra(3.6, 4.30))],
             tint=NIGHT, life=[bed_motes]),
        # 4 REACTION "He was the most feared man in Europe, Emperor of France," - he strides forward, fist to hip,
        #   hand into the waistcoat; the marshal flinches on "feared" (hands fly up, sweat); camera pushes in to
        #   a close-up for "Emperor", where smug finally breaks into joy
        Shot(5.30, 9.50, 'hall', (850, 1800, 1500), (1120, 1540, 840), kind='reaction',
             actors=[Actor(mar, 560, 2660, 0.85, head='neutral', heads=[(6.16, 'shock')], seed=10),
                     Actor(nap, 1180, 2600, 0.9, head='smug', arms=('arm_l_down', 'arm_r_down'),
                           armsched=[(5.75, ('arm_l_hip', 'arm_r_down')), (6.35, ('arm_l_hip', 'arm_r_waist'))],
                           heads=[(8.28, 'joy')], move=((1120, 2640), 0.0, 0.9), shadow=WALL, seed=5)],
             life=[hall_motes]),
        # 5 WIDE "winner of Austerlitz." - he points at the cannon on "winner", it fires on "Austerlitz";
        #   the grenadier pumps his fist; smoke billows, birds, flags
        Shot(9.50, 11.20, 'field', (1080, 2050, 1600), (1100, 1980, 1480), kind='wide',
             actors=[Actor(gren, 1790, 2650, 0.74, head='joy', arms=('arm_r_cheer',), heads=[(10.12, 'laugh')],
                           pump={'arm_r': (0.22, 2.4)}, seed=7),
                     Actor(nap, 1120, 2720, 0.9, head='joy', arms=('arm_l_hip', 'arm_r_down'),
                           armsched=[(9.70, ('arm_l_hip', 'arm_r_point'))], seed=8)],
             life=[LF.birds(5, (500, 1000), seed=7), LF.flags([(250 + k * 337, 1425) for k in range(5)]),
                   LF.burst(780, 2080, 10.08, seed=7)]),
        # 6 MEDIUM "He crowned himself." - he lifts the crown and lowers it onto his own head; joy as it lands
        Shot(11.20, 12.60, 'hall', (1000, 1620, 1150), (1000, 1580, 1000), kind='medium',
             actors=[Actor(nap, 1000, 2620, 0.95, head='smug', hat=False, arms=('arm_l_hip', 'arm_r_crown'),
                           shadow=WALL, seed=1, heads=[(11.85, 'joy')],
                           armsched=[(11.95, ('arm_l_hip', 'arm_r_waist'))],
                           extra=crown_extra(11.25, 11.85, (250, 95), (450, 190)))],
             life=[hall_motes]),
        # 7 REACTION "All he wanted was to look like a giant." - low angle, he swells and throws a fist up on
        #   "giant"; the marshal in the foreground gapes up, shock on "giant"
        Shot(12.60, DURATION, 'hall', (900, 2350, 1250), (980, 1780, 1520), kind='reaction', punch=(14.76, 0.08),
             actors=[Actor(nap, 1080, 2650, 0.82, head='smug', arms=('arm_l_hip', 'arm_r_waist'), shadow=WALL, seed=9,
                           armsched=[(14.76, ('arm_l_hip', 'arm_r_fist'))], scale_to=(1.3, 0.2, 1.9)),
                     Actor(mar, 420, 2980, 1.05, head='neutral', heads=[(14.76, 'shock')], seed=12)],
             life=[hall_motes]),
    ]


def events():
    # (impact time, effect); a whoosh on every whip is added automatically
    return [(4.30, 'snap'), (6.16, 'sting'), (10.08, 'boom'), (11.85, 'chime'), (14.76, 'rise')]


def captions():
    return [(s, min(e, DURATION), txt) for s, e, txt in _all_captions() if s < DURATION]
