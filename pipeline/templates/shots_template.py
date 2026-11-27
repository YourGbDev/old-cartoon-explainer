"""Episode {name}: shot list. Built to the brief (references/brief.md) and the reference's acting:
ONE emotion per shot (change it on a motivated word), the body/world carries the shot, ~2.3 s shots cycling
close / wide / insert / reaction, whips between shots (automatic), life in the background, SFX on events.
Check:   SHOTS=shots_{name} python qa.py
Preview: SHOTS=shots_{name} python edit/render.py preview
Render:  SHOTS=shots_{name} python edit/render.py full 7"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from edit.engine import Actor, Shot, caption_chunks
from edit import life as LF
from cast import {name} as CAST

NAME = '{name}'
TITLE = '{name}'
VO = os.path.join(os.path.dirname(__file__), '..', 'audio', '{name}.mp3')   # put the voiceover here
VO_START = 0.0
DURATION = 10.0           # set to the VO length after transcribing (edit/transcribe.py)
NIGHT = (0.78, 0.74, 1.0)
FIXES = {}                # word index -> corrected word for the captions
_c = {}


def cast():
    if not _c:
        _c.update(CAST.cast())
    return _c


def build():
    c = cast()
    lead, second = c['lead'], c['second']
    return [
        # 1 WIDE: establish the place; something walks in
        Shot(0.0, 2.5, '{set}', (1000, 1900, 1700), (1000, 1950, 1400), kind='wide', tint=NIGHT,
             actors=[Actor(lead, 1000, 2500, 0.6, head='neutral', move=((1000, 2750), 0.0, 2.5), walk=True, seed=1)]),
        # 2 OVER THE SHOULDER reaction: second character's back blurred in front, the lead turned toward them
        Shot(2.5, 5.0, '{set}', (1050, 2050, 1250), (1080, 2020, 1120), kind='reaction', tint=NIGHT,
             actors=[Actor(lead, 1200, 2760, 0.95, head='neutral', turn='l', heads=[(3.8, 'smug')], seed=2),
                     Actor(second, 560, 3350, 1.5, view='back', blur=6, seed=3)]),
        # 3 LOW ANGLE close: the lead looms
        Shot(5.0, 7.5, '{set}', (1000, 2100, 1250), (1000, 2000, 1100), kind='close', tint=NIGHT, angle=0.16,
             actors=[Actor(lead, 1000, 2760, 1.0, head='smug', armsched=[(5.8, ('arm_l_hip', 'arm_r_point'))], seed=4)]),
        # 4 HIGH ANGLE: the second character small and afraid
        Shot(7.5, DURATION, '{set}', (900, 2350, 1500), (900, 2400, 1350), kind='wide', tint=NIGHT, angle=-0.14,
             actors=[Actor(second, 900, 2760, 0.8, head='neutral', heads=[(8.2, 'fear')], turn='r', seed=5)]),
    ]


def captions():
    p = os.path.join(os.path.dirname(__file__), 'words_{name}.json')
    if not os.path.exists(p):
        return []
    import json
    return caption_chunks(json.load(open(p)), FIXES)


def events():
    # (impact time, effect): whoosh, hit, boom, sting, chime, snap, pop, rise, crowd. Whips get a whoosh automatically.
    return [(8.2, 'sting')]
