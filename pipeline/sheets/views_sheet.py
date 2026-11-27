"""Every character: front / three-quarter right / three-quarter left / back / four walk phases (python sheets/views_sheet.py)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from PIL import Image, ImageDraw, ImageFont
import config
from cast import napoleon as N, others as O
from edit.engine import Actor
from kit.compose import draw_character

OUT = config.OUT
f = ImageFont.truetype(config.font_path(), 18)
chars = [('nap', N.make()), ('gil', O.make_gillray()), ('doc', O.make_doctor()), ('gren', O.make_grenadier())]
chars += list(O.make_extras().items())
cols = [('front', {}), ('3/4 r', dict(turn='r')), ('profile r', dict(turn='pr')), ('3/4 l', dict(turn='l')), ('profile l', dict(turn='pl')), ('back', dict(view='back'))]
cols += [('walk %d' % k, dict(walk=True, _t=k * 0.13)) for k in range(3)]
TW, TH = 210, 330
sheet = Image.new('RGB', (len(cols) * (TW + 4), len(chars) * (TH + 4)), (40, 20, 14))
for r, (name, C) in enumerate(chars):
    for c, (lab, kw) in enumerate(cols):
        kw = dict(kw); t = kw.pop('_t', 0.4)
        arms = ('arm_l_down', 'arm_r_down') if 'arm_l_down' in C.parts else tuple(p for p in C.parts if p.startswith('arm_'))[:2]
        A = Actor(C, 0, 0, 1.0, head='neutral', arms=arms, darts=False, blink=False, **kw)
        tile = Image.new('RGBA', (TW, TH), (241, 226, 189, 255))
        H = 1900 if C.key == 'gren' else 1500
        s = (TH - 30) / H
        M = A.matrix(t, 0.0)
        from kit.compose import T, S
        place = T(TW / 2, TH - 8) @ S(s) @ T(-A.anchor[0], -A.anchor[1])
        draw_character(tile, C, A.parts(t, 0.0), place)
        A.feet(tile, t, place @ A.matrix(t, 0.0) if False else place, 0.0)
        ImageDraw.Draw(tile).text((4, 2), '%s %s' % (name, lab), font=f, fill=(23, 11, 8))
        sheet.paste(tile.convert('RGB'), (c * (TW + 4), r * (TH + 4)))
sheet.save(os.path.join(OUT, sys.argv[1] if len(sys.argv) > 1 else 'views_sheet.png'))
print('ok')
