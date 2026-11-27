"""Shot list for 'How Napoleon Lost to a Cartoonist', cut to audio/vo.mp3 (83.5s)."""
import os, sys, math, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np
from PIL import Image
from kit.compose import paste, T, S, R
from cast import napoleon as N, others as O
from edit.engine import Actor, Shot, draw_callout, caption_chunks, OW, OH
from edit import props, life as LF

HERE = os.path.dirname(__file__)
NIGHT = (0.78, 0.74, 1.0)      # actors in moonlight
RAIN = (0.84, 0.84, 0.96)
WALL = (-170, -30, -0.18, 1.04, .55)     # thrown shadow on the wall: dx, dy, shear, sy, opacity
WALL_R = (170, -30, 0.18, 1.04, .55)

_c = {}


def cast():
    if not _c:
        _c.update(nap=N.make(), boney=N.make_boney(), gil=O.make_gillray(), doc=O.make_doctor(), gren=O.make_grenadier())
        _c.update(O.make_extras())
    return _c


def crown_extra(t0, t1, start, end):
    """crown held in the raised hand, lowered onto the head between t0..t1 (char-space points)"""
    im = props.crown()

    def fn(layer, t, M):
        u = min(max((t - t0) / (t1 - t0), 0), 1)
        u = u * u * (3 - 2 * u)
        x = start[0] + (end[0] - start[0]) * u
        y = start[1] + (end[1] - start[1]) * u - math.sin(u * math.pi) * 40
        # crown image is 600x440 px (2x); place its centre-bottom at (x, y) in char space
        Mc = M @ T(x, y) @ S(0.5 * 0.75) @ T(-300, -400)
        paste(layer, im, Mc)
    return fn


def callout(text, t_on, t_off, y=520, size=200):
    def fn(frame, t, M):
        if t_on <= t < t_off:
            draw_callout(frame, text, t - t_on, y, size)
    return fn


def both(*fns):
    def fn(frame, t, M):
        for f in fns:
            f(frame, t, M)
    return fn


def build():
    c = cast()
    nap, boney, gil, doc, gren = c['nap'], c['boney'], c['gil'], c['doc'], c['gren']
    wom, gent, mar = c['woman'], c['gent'], c['marshal']
    paper = props.paper()
    P = dict(bg=paper, cam0=(540, 960, 1080))
    rot_lying = -math.pi / 2 + 0.12
    nap_bed = lambda **k: Actor(nap, 600, 1650, 0.55, head='dead', hat=False, rot=rot_lying, only=('head',),
                                anchor=(450, 600), bob=0.3, sway=0.0, blink=False, **k)
    shots = [
        # 1 Napoleon is dead on a lonely island
        Shot(0.0, 2.68, 'bedroom', (560, 1640, 980), (600, 1650, 760), [nap_bed()], tint=NIGHT),
        # 2 ...and his doctor is reaching for a measuring tape
        Shot(2.68, 5.3, 'bedroom', (950, 2000, 1300), (1000, 1950, 1120),
             [nap_bed(), Actor(doc, 1330, 2700, 0.85, head='smug', flip=True, arms=('arm_l_down', 'arm_r_tape'),
                               heads=[(4.2, 'focus')], enter=(2300, 1.1), shadow=WALL, seed=3)], tint=NIGHT),
        # 3 the most feared man in Europe
        Shot(5.3, 8.0, 'hall', (1000, 1750, 1550), (1000, 1520, 1150),
             [Actor(nap, 1000, 2620, 0.95, head='smug', arms=('arm_l_hip', 'arm_r_waist'), shadow=WALL, seed=1)]),
        # 4 Emperor of France, winner of Austerlitz
        Shot(8.0, 11.0, 'field', (1050, 1900, 1500), (1150, 1800, 1350),
             [Actor(gren, 560, 2750, 0.8, head='joy', arms=('arm_r_cheer',), heads=[(9.6, 'laugh')], seed=5, shake=.4),
              Actor(nap, 1350, 2720, 0.92, head='joy', arms=('arm_l_hip', 'arm_r_point'), seed=2)]),
        # 5 He crowned himself
        Shot(11.0, 12.6, 'hall', (1000, 1600, 1150), (1000, 1580, 1000),
             [Actor(nap, 1000, 2620, 0.95, head='smug', hat=False, arms=('arm_l_hip', 'arm_r_crown'), shadow=WALL, seed=1,
                    heads=[(11.75, 'joy')], armsched=[(11.95, ('arm_l_hip', 'arm_r_waist'))], extra=crown_extra(11.25, 11.85, (226, 62), (450, 190)))]),
        # 6 All he wanted was to look like a giant
        Shot(12.6, 15.45, 'hall', (1000, 2500, 1350), (1000, 1650, 1600),
             [Actor(nap, 1000, 2700, 0.85, head='smug', arms=('arm_l_hip', 'arm_r_waist'), shadow=WALL, seed=4,
                    scale_to=(1.25, 0.6, 2.6))]),
        # 7 across the channel, James Gillray dipped his pen
        Shot(15.45, 20.5, 'studio', (900, 2050, 1350), (720, 2000, 1000),
             [Actor(gil, 620, 2800, 0.95, head='focus', arms=('arm_l_down', 'arm_r_quill'), heads=[(18.2, 'smug')],
                    shadow=WALL_R, seed=6)]),
        # 8 He drew Napoleon tiny ... Little Boney stamping his feet
        Shot(20.5, 27.4, cam0=(540, 1000, 1080), cam1=(540, 1060, 900), bg=paper, handheld=1.0,
             actors=[Actor(boney, 540, 1560, 0.95, head='anger', arms=('arm_l_fist', 'arm_r_fist'),
                           heads=[(22.5, 'tantrum')], stamp=1.0, seed=7,
                           armsched=[(t, ('arm_l_fist', 'arm_r_down') if i % 2 else ('arm_l_down', 'arm_r_fist'))
                                     for i, t in enumerate(np.arange(22.5, 27.4, 0.3))])]),
        # 9 The prints sold everywhere. London laughed.
        Shot(27.4, 30.5, 'street', (1000, 2000, 1500), (1000, 1950, 1250),
             [Actor(wom, 760, 2900, 0.95, head='neutral', heads=[(29.5, 'laugh')], seed=8, shake=0),
              Actor(gent, 1260, 2880, 0.95, head='neutral', flip=True, heads=[(29.55, 'laugh')], seed=9)],
             over=None),
        # 10 What if Napoleon had been taller? towered over every general
        Shot(30.5, 34.85, 'hall', (1000, 1900, 1500), (1000, 1450, 1650),
             [Actor(mar, 600, 2650, 0.85, head='neutral', heads=[(32.9, 'awe')], seed=10),
              Actor(nap, 1250, 2700, 0.85, head='neutral', arms=('arm_l_hip', 'arm_r_waist'), heads=[(32.8, 'smug')],
                    scale_to=(1.45, 2.2, 3.4), shadow=WALL, seed=11)]),
        # 11 Would Britain still laugh?
        Shot(34.85, 36.45, 'street', (1000, 1950, 1250), (1000, 1950, 1150),
             [Actor(wom, 760, 2900, 0.95, head='neutral', seed=8),
              Actor(gent, 1260, 2880, 0.95, head='neutral', flip=True, seed=9)]),
        # 12 Would we still joke about a Napoleon complex?
        Shot(36.45, 39.5, 'hall', (1000, 1500, 1000), (1000, 1450, 820),
             [Actor(nap, 1000, 2620, 0.95, head='grief', arms=('arm_l_down', 'arm_r_down'), heads=[(38.1, 'anger')],
                    shadow=WALL, seed=12)]),
        # 13 Here's the twist. He already was taller.
        Shot(39.5, 42.25, 'hall', (1000, 1520, 1100), (1000, 1520, 1100), punch=(40.84, 0.3),
             actors=[Actor(nap, 1000, 2620, 0.95, head='neutral', arms=('arm_l_hip', 'arm_r_waist'), heads=[(40.84, 'smug')],
                    shadow=WALL, seed=13)]),
        # 14 The doctor writes, five feet two
        Shot(42.25, 44.85, 'bedroom', (1100, 2250, 1200), (1100, 2200, 1050),
             [Actor(doc, 1100, 2700, 0.95, head='focus', arms=('arm_l_book', 'arm_r_write'), shadow=WALL, seed=14)],
             tint=NIGHT, over=callout("5' 2\"", 43.64, 44.85)),
        # 15 But those are French inches, longer than English ones
        Shot(44.85, 48.95, 'bedroom', (1100, 2120, 950), (1100, 2080, 800),
             [Actor(doc, 1100, 2700, 0.95, head='neutral', arms=('arm_l_book', 'arm_r_down'), heads=[(45.68, 'shock')],
                    shadow=WALL, seed=15)],
             tint=NIGHT, over=callout('FRENCH INCHES', 45.68, 48.95, 470, 120)),
        # 16 In English, Napoleon stood about five foot seven, average for his day
        Shot(48.95, 55.95, 'hall', (1000, 1900, 1750), (1000, 1850, 1600),
             [Actor(mar, 520, 2650, 0.85, head='neutral', heads=[(53.0, 'laugh')], seed=16),
              Actor(nap, 1000, 2650, 0.85, head='neutral', arms=('arm_l_hip', 'arm_r_waist'), heads=[(51.3, 'joy'), (53.2, 'smug')],
                    seed=17),
              Actor(gent, 1480, 2650, 0.85, head='neutral', flip=True, heads=[(53.1, 'laugh')], seed=18)],
             over=callout("5' 7\"", 51.26, 55.95, 470)),
        # 17 So where did the tiny man come from?
        Shot(55.95, 58.7, cam0=(540, 1100, 1000), cam1=(540, 1150, 820), bg=paper, handheld=.7,
             actors=[Actor(boney, 540, 1560, 0.95, head='shock', arms=('arm_l_down', 'arm_r_down'), seed=19)]),
        # 18 His soldiers called him the little corporal, out of love, not size
        Shot(58.7, 63.75, 'field', (1000, 1900, 1550), (1050, 1800, 1350),
             [Actor(gren, 640, 2760, 0.82, head='joy', arms=('arm_r_salute',), heads=[(60.3, 'laugh'), (62.0, 'smug')], seed=20),
              Actor(nap, 1330, 2730, 0.85, head='neutral', arms=('arm_l_down', 'arm_r_waist'), heads=[(60.6, 'joy')],
                    seed=21)]),
        # 19 His imperial guard was picked for height, so he always stood next to giants
        Shot(63.75, 68.35, 'hall', (1000, 1250, 1500), (1000, 1950, 1700),
             [Actor(gren, 470, 2750, 0.95, head='neutral', arms=('arm_r_down', 'arm_l_musket'), seed=22, shadow=WALL),
              Actor(gren, 1530, 2750, 0.95, head='neutral', flip=True, arms=('arm_r_down', 'arm_l_musket'), seed=23, shadow=WALL),
              Actor(nap, 1000, 2700, 0.78, head='neutral', arms=('arm_l_hip', 'arm_r_waist'), heads=[(66.4, 'grief')], seed=24)]),
        # 20 And British cartoonists never stopped drawing him small
        Shot(68.35, 72.6, 'studio', (800, 2050, 1200), (720, 2000, 1000),
             [Actor(gil, 620, 2800, 0.95, head='focus', arms=('arm_l_belly', 'arm_r_quill'), heads=[(69.9, 'laugh')],
                    shadow=WALL_R, seed=25, shake=0)]),
        # 21 Napoleon conquered half of Europe
        Shot(72.6, 74.75, 'field', (1100, 1800, 1300), (1150, 1750, 1150),
             [Actor(nap, 1150, 2720, 0.92, head='joy', arms=('arm_l_hip', 'arm_r_point'), seed=26)]),
        # 22 ...and lost it all at Waterloo
        Shot(74.75, 76.65, 'waterloo', (1100, 1700, 1150), (1100, 1600, 950),
             [Actor(nap, 1150, 2720, 0.92, head='grief', arms=('arm_l_down', 'arm_r_down'), seed=27, bob=.4)], tint=RAIN, life=[LF.rain()]),
        # 23 But his longest defeat came from a cartoonist's pen
        Shot(76.65, 80.25, 'studio', (680, 1900, 950), (650, 1850, 780),
             [Actor(gil, 620, 2800, 0.95, head='neutral', arms=('arm_l_down', 'arm_r_quill'), heads=[(78.0, 'smug')],
                    shadow=WALL_R, seed=28)]),
        # 24 He didn't need to be taller.
        Shot(80.25, 81.6, 'waterloo', (1150, 1640, 960), (1150, 1620, 880),
             [Actor(nap, 1150, 2720, 0.92, head='grief', arms=('arm_l_down', 'arm_r_down'), seed=27, bob=.4)], tint=RAIN, life=[LF.rain()]),
        # 25 He needed a better cartoonist.
        Shot(81.6, 84.2, cam0=(540, 1050, 1080), cam1=(540, 1000, 1180), bg=paper, handheld=.6,
             actors=[Actor(boney, 540, 1560, 0.95, head='tantrum', arms=('arm_l_fist', 'arm_r_fist'), stamp=.8, seed=29)]),
    ]
    return shots


FIXES = {51: 'Gillray', 66: 'Little', 67: 'Boney', 72: 'prints'}


def captions():
    words = json.load(open(os.path.join(HERE, 'words.json')))
    return caption_chunks(words, FIXES)


DURATION = 84.2

NAME = 'napoleon'
TITLE = 'How_Napoleon_Lost_to_a_Cartoonist'
VO_START = 0.0
