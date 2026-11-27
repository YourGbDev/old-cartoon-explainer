"""15-second test cut (0 - 15.45 s of the VO), built to the creator's brief:
~1.5-2.3 s shots, cycle close / wide / insert / reaction, a reacting second character, faces changing every
0.3-0.8 s, spring overshoot, background life, whips instead of cuts, sound effects under the voice."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np
from PIL import Image, ImageDraw
from edit.engine import Actor, Shot, beats
from edit import props, life as LF
from edit.shots import cast, crown_extra, callout, NIGHT, WALL, FIXES, captions as _all_captions

NAME = 'test15_v1'
TITLE = 'Napoleon_test_15s_v1'
DURATION = 15.45
VO_START = 0.0

INKC = (23, 11, 8)
GOLDC = (230, 178, 46)


def tape_extra(t_snap):
    """measuring tape between the doctor's hands: slack, then snaps taut and twangs"""
    def fn(layer, t, M):
        a, b = np.array([62.0, 1112.0]), np.array([838.0, 1112.0])
        n = 24
        dt = t - t_snap
        if dt < 0:
            sag = 90 + 8 * math.sin(t * 5)
        else:
            sag = 70 * math.exp(-dt * 7) * math.cos(dt * 38)     # twang
        pts = []
        for i in range(n + 1):
            u = i / n
            p = a + (b - a) * u
            pts.append((p[0], p[1] + sag * math.sin(math.pi * u)))
        P = np.array(pts)
        N = np.array([0.0, 1.0])
        top = P - N * 11; bot = P + N * 11
        poly = np.vstack([top, bot[::-1]])
        Q = (M @ np.c_[poly, np.ones(len(poly))].T).T[:, :2]
        s = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        dr = ImageDraw.Draw(layer)
        dr.polygon([tuple(q) for q in Q], fill=GOLDC + (255,), outline=INKC + (255,), width=max(2, int(4 * s)))
        for i in range(1, n):
            p = P[i]; L = 9 if i % 4 else 16
            q0 = M @ np.array([p[0], p[1] - 11, 1]); q1 = M @ np.array([p[0], p[1] - 11 + L, 1])
            dr.line([tuple(q0[:2]), tuple(q1[:2])], fill=INKC + (255,), width=max(1, int(2.5 * s)))
    return fn


def build():
    c = cast()
    nap, doc, gren, mar = c['nap'], c['doc'], c['gren'], c['marshal']
    isl = props.island()
    rot_lying = -math.pi / 2 + 0.12
    head_bed = Actor(nap, 600, 1650, 0.55, head='dead', hat=False, rot=rot_lying, only=('head',), anchor=(450, 600),
                     bob=0.25, sway=0.0, blink=False)
    hall_motes = LF.motes((500, 300, 1500, 2600), 50, seed=11)
    bed_motes = LF.motes((500, 900, 1600, 2400), 40, seed=12, color=(255, 205, 200))
    shots = [
        # 1  Napoleon is dead on a lonely island,                     WIDE establishing (prop: the island)
        Shot(0.0, 1.40, cam0=(1330, 1230, 1000), cam1=(1320, 1190, 780), bg=isl, kind='wide',
             life=[LF.sea((0, 1320, 2000, 1900), 70)]),
        # 2  ...lonely island                                          CLOSE: dead face on the pillow, set out of focus
        Shot(1.40, 2.68, 'bedroom', (540, 1640, 820), (600, 1650, 700), [head_bed], tint=NIGHT, kind='close',
             life=[bed_motes]),
        # 3  and his doctor is reaching                                REACTION: doctor creeps in, grinning
        Shot(2.68, 3.90, 'bedroom', (950, 2000, 1350), (1010, 1960, 1220),
             [head_bed, Actor(doc, 1330, 2700, 0.85, head='smug', flip=True, arms=('arm_l_down', 'arm_r_tape'),
                              heads=beats(2.95, 3.9, ['smug', 'joy', 'smug'], .5, seed=3), enter=(2250, 0.7),
                              shadow=WALL, seed=3)], tint=NIGHT, kind='reaction', life=[bed_motes]),
        # 4  for a measuring tape.                                     INSERT: the tape snaps taut
        Shot(3.90, 5.30, 'bedroom', (1000, 2300, 980), (1000, 2290, 880), punch=(4.30, 0.14), kind='insert',
             actors=[Actor(doc, 1000, 2700, 0.95, head='focus', arms=('arm_l_stretch', 'arm_r_stretch'),
                           heads=beats(4.30, 5.3, ['joy', 'smug', 'joy'], .45, seed=4), seed=4,
                           extra=tape_extra(4.30))], tint=NIGHT, life=[bed_motes]),
        # 5  He was the most feared man in Europe,                     REACTION: a marshal flinches
        Shot(5.30, 7.55, 'hall', (1000, 1800, 1550), (1000, 1640, 1300), punch=(6.16, 0.12), kind='reaction',
             actors=[Actor(mar, 560, 2660, 0.85, head='neutral', heads=[(5.3, 'neutral'), (6.16, 'shock'), (6.75, 'awe'),
                                                                        (7.15, 'shock')], seed=10),
                     Actor(nap, 1180, 2660, 0.9, head='smug', arms=('arm_l_hip', 'arm_r_waist'),
                           heads=beats(5.3, 7.55, ['smug', 'neutral', 'smug', 'joy'], .6, seed=5), shadow=WALL, seed=5)],
             life=[hall_motes]),
        # 6  Emperor of France,                                        CLOSE: smug to joy, set out of focus
        Shot(7.55, 9.50, 'hall', (1000, 1470, 950), (975, 1440, 790), kind='close',
             actors=[Actor(nap, 1000, 2620, 0.95, head='smug', arms=('arm_l_hip', 'arm_r_waist'),
                           heads=beats(7.55, 9.5, ['smug', 'joy', 'smug', 'joy'], .5, seed=6), seed=6)],
             life=[hall_motes]),
        # 7  winner of Austerlitz.                                     WIDE: cheering guard, cannon smoke, birds, flags
        Shot(9.50, 11.20, 'field', (1100, 1900, 1500), (1160, 1800, 1300), kind='wide',
             actors=[Actor(gren, 560, 2750, 0.8, head='joy', arms=('arm_r_cheer',),
                           heads=beats(9.5, 11.2, ['joy', 'laugh', 'joy'], .45, seed=7), seed=7, shake=.4),
                     Actor(nap, 1360, 2720, 0.92, head='joy', arms=('arm_l_hip', 'arm_r_point'),
                           heads=beats(9.5, 11.2, ['joy', 'smug', 'joy'], .55, seed=8), seed=8)],
             life=[LF.birds(5, (500, 1000), seed=7), LF.flags([(250 + k * 337, 1425) for k in range(5)]),
                   LF.smoke(790, 2075, seed=7, size=70)]),
        # 8  He crowned himself.                                       MEDIUM: crown lowered onto his own head
        Shot(11.20, 12.60, 'hall', (1000, 1620, 1150), (1000, 1580, 1000), kind='medium',
             actors=[Actor(nap, 1000, 2620, 0.95, head='smug', hat=False, arms=('arm_l_hip', 'arm_r_crown'), shadow=WALL,
                           seed=1, heads=[(11.2, 'smug'), (11.55, 'neutral'), (11.85, 'joy'), (12.25, 'smug')],
                           armsched=[(11.95, ('arm_l_hip', 'arm_r_waist'))],
                           extra=crown_extra(11.25, 11.85, (250, 95), (450, 190)))],
             life=[hall_motes]),
        # 9  All he wanted was to look like                            WIDE low angle: he swells
        Shot(12.60, 14.10, 'hall', (1000, 2350, 1050), (1000, 1800, 1300), kind='wide',
             actors=[Actor(nap, 1000, 2700, 0.85, head='smug', arms=('arm_l_hip', 'arm_r_waist'), shadow=WALL, seed=9,
                           heads=beats(12.6, 14.1, ['smug', 'joy', 'smug'], .5, seed=9), scale_to=(1.4, 0.2, 1.3))],
             life=[hall_motes]),
        # 10 a giant.                                                  REACTION: marshal gapes up at him
        Shot(14.10, DURATION, 'hall', (620, 1900, 900), (600, 1880, 780), punch=(14.76, 0.12), kind='reaction',
             actors=[Actor(mar, 600, 2660, 0.85, head='neutral', flip=True,
                           heads=[(14.1, 'neutral'), (14.4, 'awe'), (14.76, 'shock'), (15.15, 'awe')], seed=12)],
             life=[hall_motes]),
    ]
    return shots


def events():
    # (impact time, effect) — whooshes on every whip are added automatically
    return [(4.30, 'snap'), (6.16, 'sting'), (10.10, 'boom'), (11.85, 'chime'), (14.76, 'rise')]


def captions():
    return [(s, min(e, DURATION), txt) for s, e, txt in _all_captions() if s < DURATION]
