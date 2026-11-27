import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from PIL import Image, ImageDraw, ImageFont
from kit.compose import draw_character, place_matrix
from kit.finish import old_cartoon
from kit import ink as K
from cast import napoleon as N, others as O
from sets.loader import SetLayers, SCALE
from sets.sets import SW, SH

import config as CFG
FONT = CFG.font_path()
BG = (28, 16, 11)
W = 3000
f_big = ImageFont.truetype(FONT, 64); f_mid = ImageFont.truetype(FONT, 40); f_sm = ImageFont.truetype(FONT, 28)


def finish(im):
    return old_cartoon(im.convert('RGB'), 0.0, grain=True)


def fit(im, w, h, bg=(241, 226, 189)):
    t = Image.new('RGBA', (w, h), bg + (255,))
    s = min(w / im.width, h / im.height) * 0.92
    r = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    t.alpha_composite(r, ((w - r.width) // 2, (h - r.height) // 2))
    return t


def head_row(C, names, tile=330, bg=(241, 226, 189)):
    row = Image.new('RGB', (len(names) * (tile + 12), tile + 46), BG)
    d = ImageDraw.Draw(row)
    for i, n in enumerate(names):
        im, _, _ = C.image('head_' + n)
        t = finish(fit(im, tile, tile, bg))
        row.paste(t, (i * (tile + 12), 0))
        d.text((i * (tile + 12) + tile // 2, tile + 8), n, font=f_sm, fill=(255, 226, 26), anchor='ma')
    return row


def main():
    nap = N.make(); boney = N.make_boney(); gil = O.make_gillray(); doc = O.make_doctor(); gren = O.make_grenadier()
    ex = O.make_extras()
    sheet = Image.new('RGB', (W, 5000), BG)
    d = ImageDraw.Draw(sheet)
    y = 40
    d.text((60, y), 'HOW NAPOLEON LOST TO A CARTOONIST  -  design sheet', font=f_big, fill=(255, 226, 26)); y += 110
    # palette
    sw = [('cobalt', K.COBALT), ('skin', K.SKIN), ('cream', K.CREAM), ('gold', K.GOLD), ('red', K.RED)]
    d.text((60, y), 'LOCKED PALETTE', font=f_mid, fill=(241, 226, 189)); y += 60
    x = 60
    for n, c in sw:
        d.rectangle([x, y, x + 230, y + 150], fill=c); d.text((x, y + 160), n + ' ' + c, font=f_sm, fill=(241, 226, 189)); x += 260
    x += 40
    for n, c in [('skin shade', K.SKIN_D), ('skin light', K.SKIN_L), ('eye whites', K.LILAC), ('ink', K.INK), ('fine line', K.FINE)]:
        d.rectangle([x, y + 40, x + 150, y + 150], fill=c); d.text((x, y + 160), n, font=f_sm, fill=(241, 226, 189)); x += 175
    y += 230
    # cast lineup at true relative scale
    d.text((60, y), 'CAST  (true relative heights: huge, thin, short)', font=f_mid, fill=(241, 226, 189)); y += 60
    line = Image.new('RGBA', (W - 120, 1000), (241, 226, 189, 255))
    s = 0.62
    base = 980
    draw_character(line, gren, [('arm_r_down', {}), ('body', {}), ('arm_l_musket', {}), ('epaulettes', {}), ('head_neutral', {})],
                   place_matrix((550, 1850), 300, base, s * 0.95))
    draw_character(line, nap, [('arm_l_down', {}), ('body', {}), ('arm_r_waist', {}), ('epaulettes', {}), ('head_smug', {})],
                   place_matrix((450, 1440), 760, base, s))
    draw_character(line, gil, [('arm_l_down', {}), ('body', {}), ('arm_r_quill', {}), ('head_joy', {})],
                   place_matrix((450, 1440), 1150, base, s))
    draw_character(line, doc, [('arm_r_down', {}), ('body', {}), ('arm_l_tape', {}), ('head_neutral', {})],
                   place_matrix((450, 1440), 1520, base, s))
    draw_character(line, boney, [('body', {}), ('arm_r_fist', {}), ('arm_l_fist', {}), ('head_tantrum', {})],
                   place_matrix((450, 1360), 1860, base, s * .8))
    draw_character(line, ex['woman'], [('body', {}), ('head_laugh', {})], place_matrix((450, 1440), 2160, base, s * .95))
    draw_character(line, ex['gent'], [('body', {}), ('head_laugh', {})], place_matrix((450, 1440), 2440, base, s))
    draw_character(line, ex['marshal'], [('body', {}), ('head_neutral', {})], place_matrix((450, 1440), 2700, base, s * .95))
    sheet.paste(finish(line), (60, y))
    labels = [(300, 'Imperial Grenadier'), (760, 'NAPOLEON'), (1150, 'James GILLRAY'), (1520, 'Dr ANTOMMARCHI'),
              (1860, "'Little Boney'"), (2160, 'London crowd'), (2440, 'London crowd'), (2700, 'Marshal')]
    for lx, t in labels:
        d.text((60 + lx, y + 1010), t, font=f_sm, fill=(255, 226, 26), anchor='ma')
    y += 1070
    # expression heads
    for C, title, names in (
            (nap, 'NAPOLEON heads', ['neutral', 'blink', 'anger', 'smug', 'joy', 'shock', 'grief', 'dead']),
            (gil, 'GILLRAY heads', ['neutral', 'blink', 'laugh', 'smug', 'shock', 'focus', 'anger']),
            (doc, 'ANTOMMARCHI heads', ['neutral', 'blink', 'focus', 'shock', 'joy', 'smug', 'fear'])):
        d.text((60, y), title, font=f_mid, fill=(241, 226, 189)); y += 56
        row = head_row(C, names)
        sheet.paste(row, (60, y)); y += row.height + 20
    d.text((60, y), 'GRENADIER heads                                                     LITTLE BONEY (Gillray\'s version)', font=f_mid,
           fill=(241, 226, 189)); y += 56
    r1 = head_row(gren, ['neutral', 'blink', 'laugh', 'shock'], 300)
    r2 = head_row(boney, ['tantrum', 'shock', 'neutral', 'blink'], 300)
    sheet.paste(r1, (60, y)); sheet.paste(r2, (60 + r1.width + 60, y)); y += r1.height + 30
    # sets
    d.text((60, y), 'SETS  (depth layers: sky / back / mid / fg)', font=f_mid, fill=(241, 226, 189)); y += 56
    tw = (W - 120 - 5 * 16) // 6; th = int(tw * 1.5)
    for i, (n, t) in enumerate((('bedroom', 'Longwood, St Helena (night)'), ('studio', "Gillray's studio"),
                                ('street', "Humphrey's print shop"), ('hall', 'Throne hall'), ('field', 'Austerlitz'),
                                ('waterloo', 'Waterloo'))):
        L = SetLayers(n)
        im = Image.new('RGBA', (int(SW * SCALE), int(SH * SCALE)), (0, 0, 0, 255))
        for k in L.layers():
            im.alpha_composite(L.img[k])
        im = finish(im.resize((tw, th), Image.LANCZOS))
        sheet.paste(im, (60 + i * (tw + 16), y))
        d.text((60 + i * (tw + 16) + tw // 2, y + th + 8), t, font=f_sm, fill=(255, 226, 26), anchor='ma')
    y += th + 70
    sheet = sheet.crop((0, 0, W, y))
    sheet.save(os.path.join(os.path.dirname(__file__), '..', 'out', 'design_sheet.png'))
    sheet.resize((W // 2, y // 2), Image.LANCZOS).save(os.path.join(os.path.dirname(__file__), '..', 'out', 'design_sheet_half.png'))
    print(sheet.size)


if __name__ == '__main__':
    main()
