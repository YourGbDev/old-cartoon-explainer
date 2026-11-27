"""Every arm pose AND every body (extras draw their hands inside the body) of every character on one sheet,
to catch bad hands (python sheets/arm_sheet.py [out.png])."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from PIL import Image, ImageDraw, ImageFont
from cast import napoleon as N, others as O

OUT = os.path.join(os.path.dirname(__file__), '..', 'out')
f = ImageFont.truetype(__import__('config').font_path(), 18)
chars = [N.make(), N.make_boney(), O.make_gillray(), O.make_doctor(), O.make_grenadier()] + list(O.make_extras().values())
tiles = []
for C in chars:
    for n in sorted(p for p in C.parts if p.startswith('arm_') or p == 'body'):
        img, ox, oy = C.image(n)
        t = Image.new('RGB', (230, 250), (241, 226, 189))
        im = img.copy(); im.thumbnail((220, 220), Image.LANCZOS)
        t.paste(im, ((230 - im.width) // 2, 26 + (220 - im.height) // 2), im)
        ImageDraw.Draw(t).text((6, 4), '%s %s' % (C.key, n[4:] if n.startswith('arm_') else n), font=f, fill=(23, 11, 8))
        tiles.append(t)
cols = 9
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 234, rows * 254), (40, 20, 14))
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * 234, (i // cols) * 254))
sheet.save(os.path.join(OUT, sys.argv[1] if len(sys.argv) > 1 else 'arm_sheet.png'))
print(len(tiles), 'arms')
