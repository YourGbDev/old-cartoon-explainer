"""Camera-tools demo (no VO): walk-in, three-quarter turn, over-the-shoulder, low angle, high angle, rim light,
on the house_night and night_street perspective templates. SHOTS=shots_demo python edit/render.py preview"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from edit.engine import Actor, Shot
from edit import life as LF
from edit.shots import cast

NAME = 'demo'
TITLE = 'camera_tools_demo'
DURATION = 12.0
NIGHT = (0.78, 0.74, 1.0)


def build():
    c = cast()
    doc, gent, wom = c['doc'], c['gent'], c['woman']
    return [
        # 1 WIDE: a figure walks down the night street toward us (real walk cycle)
        Shot(0.0, 2.4, 'night_street', (1000, 1900, 1700), (1000, 1950, 1400), kind='wide', tint=NIGHT,
             actors=[Actor(gent, 1000, 2500, 0.55, head='neutral', move=((1000, 2800), 0.0, 2.4), walk=True, seed=1)],
             life=[LF.flicker(412, 1855, 60, seed=2)]),
        # 2 OVER THE SHOULDER: the visitor's back in the blurred foreground, the doctor facing us, turned toward him
        Shot(2.4, 4.8, 'house_night', (1050, 2050, 1250), (1080, 2020, 1120), kind='reaction', tint=NIGHT,
             actors=[Actor(doc, 1200, 2760, 0.95, head='neutral', turn='l', heads=[(3.6, 'smug')], seed=3),
                     Actor(gent, 560, 3350, 1.55, view='back', blur=6, seed=4)]),
        # 3 LOW ANGLE: the doctor looms (keystone tilt up)
        Shot(4.8, 7.2, 'house_night', (1000, 2100, 1300), (1000, 2000, 1150), kind='insert', tint=NIGHT, angle=0.16,
             actors=[Actor(doc, 1000, 2760, 1.0, head='smug', armsched=[(5.6, ('arm_l_down', 'arm_r_up'))], seed=5)]),
        # 4 HIGH ANGLE: the woman looks small and alone (keystone tilt down), turned away
        Shot(7.2, 9.6, 'house_night', (900, 2350, 1500), (900, 2400, 1350), kind='reaction', tint=NIGHT, angle=-0.14,
             actors=[Actor(wom, 900, 2760, 0.8, head='neutral', heads=[(8.0, 'shock')], turn='r', seed=6)]),
        # 5 BACK VIEW: the doctor walks away from us toward the door
        Shot(9.6, DURATION, 'house_night', (1000, 2100, 1500), (1100, 2050, 1300), kind='medium', tint=NIGHT,
             actors=[Actor(doc, 1000, 2850, 0.95, view='back', move=((1250, 2550), 0.0, 2.4), walk=True, seed=7,
                           scale_to=(0.75, 0.0, 2.4))]),
    ]


def captions():
    return []


def events():
    return []
