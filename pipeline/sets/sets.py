"""Five sets, each in depth layers (sky, back, mid, fg). Light = two flat tones split by hard edges:
each surface is drawn once cool and once warm, the warm pass clipped to the light shaft (or the reverse outdoors)."""
import math
import numpy as np
from kit.ink import *
from kit.rig import limb_poly, shaded

SW, SH = 1600, 2400
PINK_LIT = '#f39a8c'      # night lit surfaces


def tone(c, mode):
    """mode: 'warm' sunlit, 'cool' day shadow, 'nlit' night lit, 'nshad' night shadow"""
    if mode == 'warm':
        return mix(light(c, .12), GOLD, .10)
    if mode == 'cool':
        return mix(shade(c, .55), INK, .08)
    if mode == 'nlit':
        return mix(c, PINK_LIT, .55)
    if mode == 'nshad':
        return mix(mix(c, COBALT, .62), COBALT_D, .38)
    return c


def lit_pass(d, fn, base_mode, lit_mode, region):
    fn(d, base_mode)
    cid = d.clip(region)
    mark = d.begin()
    fn(d, lit_mode)
    d.end_group(mark, clip=cid)


def grain(d, P, n, color, seed, length=24, angle=math.pi / 2, op=.6, spread=.12, specks=.5):
    """bold hand-drawn surface grain (strokes + specks), weights chosen to survive downscaling to 1080 wide"""
    ticks(d, P, n, length, angle, seed, 2.6, color, op=op, spread=spread)
    if specks:
        dots(d, P, int(n * specks), 3.0, seed + 'd', color, op)


def contact_shadow(d, cx, cy, rx, ry, color, seed, op=.75):
    """hard flat shadow pooled under an object"""
    d.fill(ellipse_pts(cx, cy, rx, ry, 24), color, seed, 3, op=op)


CAST = mix(COBALT_D, INK, .55)


def thrown_shadow(d, P, seed, op=.78, jag=6, color=None):
    """big hard-edged shadow thrown across a wall/floor by something (often off screen), slightly ragged edge"""
    d.fill(P, color or CAST, seed, jag, op=op)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def moon(d, x, y, r, sd='moon'):
    for k, op in ((3.2, .10), (2.3, .16), (1.6, .24)):     # soft halo
        d.path(path_d(ellipse_pts(x, y, r * k, r * k, 40)), '#f7e9d0', op)
    d.fill(ellipse_pts(x, y, r, r, 30), '#fbf3df', sd, 0.4)
    d.fill(ellipse_pts(x - r * .3, y + r * .2, r * .22, r * .18, 10), '#e9dcc4', sd + 'c1', .3)
    d.fill(ellipse_pts(x + r * .25, y - r * .25, r * .14, r * .12, 10), '#e9dcc4', sd + 'c2', .3)


def stars(d, n, box, sd='stars'):
    r = rng(sd)
    for _ in range(n):
        x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3])
        d.path(path_d(ellipse_pts(x, y, r.uniform(1.2, 2.6), r.uniform(1.2, 2.6), 6)), '#f6e7cf', r.uniform(.5, .95))


# ====================================================================== 1. LONGWOOD BEDROOM (night)
WIN = (980, 560, 1360, 1180)       # window opening in the back wall


def bed_sky(d):
    d.path(path_d(rect(0, 0, SW, SH)), COBALT_D)
    d.path(path_d(rect(0, 0, SW, 900)), mix(COBALT_D, INK, .25))
    stars(d, 90, (0, 0, SW, 1100))
    moon(d, 1230, 720, 56)
    # sea + cliffs of St Helena
    d.path(path_d(rect(0, 1000, SW, SH)), mix(COBALT, COBALT_D, .4))
    for i in range(14):
        y = 1020 + i * 14
        d.fine([(900 + i * 7, y), (1200 - i * 3, y + 2)], 2.0, 'sea%d' % i)
    cliff = [(820, 1200), (900, 980), (980, 940), (1060, 1000), (1130, 960), (1220, 1010), (1500, 1060), (1600, 1200)]
    d.shape(cliff, mix(COBALT_D, INK, .35), 'cliff', 3.4, jit=3)
    d.path(path_d([(1200, 1020), (1250, 1018), (1300, 1022), (1300, 1030), (1200, 1028)]), '#f7e9d0', .5)  # moon glint


def bed_room(d, m):
    # back wall with medallion wallpaper
    wall = rect(0, 0, SW, 1500)
    d.path(path_d(wall), tone(CREAM, m))
    r = rng('wp')
    for j in range(9):
        for i in range(7):
            x = 60 + i * 240 + (j % 2) * 120; y = 80 + j * 170
            d.fill(ellipse_pts(x, y, 26, 34, 12), tone(GOLD, m), 'wpm%d%d' % (i, j), 0.6, op=.55)
            d.ink([(x, y - 46), (x, y - 34)], 2, 'wpt%d%d' % (i, j), color=tone(RED, m), op=.6)
            d.fine([(x - 18, y), (x + 18, y)], 1.8, 'wpf%d%d' % (i, j))
    grain(d, rect(0, 0, SW, 1240), 380, tone(GOLD_D, m), 'bwg')
    # dado + skirting
    d.path(path_d(rect(0, 1240, SW, 1500)), tone(WOOD, m))
    planks(d, 0, 1240, SW, 1500, 6, vertical=True, seed='dado')
    wood_grain(d, rect(0, 1240, SW, 1500), 'dadog', 60, 22)
    d.ink([(0, 1240), (SW, 1238)], 4, 'dadol', taper=(0, 0))
    # window frame + curtains
    x0, y0, x1, y1 = WIN
    for P in (rect(x0 - 30, y0 - 30, x1 + 30, y0), rect(x0 - 30, y1, x1 + 30, y1 + 40), rect(x0 - 30, y0, x0, y1),
              rect(x1, y0, x1 + 30, y1), rect((x0 + x1) / 2 - 10, y0, (x0 + x1) / 2 + 10, y1), rect(x0, (y0 + y1) / 2 - 8, x1, (y0 + y1) / 2 + 8)):
        d.shape(P, tone(CREAM, m), 'wf%d' % int(P[0][0] + P[0][1]), 3.6, jit=.4, breaks=1)
    for sg, cx in ((-1, x0 - 70), (1, x1 + 70)):
        cur = [(cx - 70, y0 - 80), (cx + 70, y0 - 80), (cx + 60 + sg * 10, 1250), (cx - 80, 1260)]
        d.shape(cur, tone(RED, m), 'cur%d' % sg, 4, jit=2)
        for k in range(4):
            d.ink([(cx - 50 + k * 30, y0 - 60), (cx - 54 + k * 32, 1240)], 2.4, 'curf%d%d' % (sg, k), taper=(.1, .5))
    # gold-framed portrait (empty laurel)
    d.shape(rect(160, 380, 520, 800), tone(GOLD, m), 'pf', 4, jit=.6)
    d.shape(rect(195, 415, 485, 765), tone(COBALT, m), 'pi', 3, jit=.4)
    d.ink([(250, 700), (340, 520), (430, 700)], 5, 'laurel', color=tone(GOLD, m), taper=(.2, .2))
    # floor
    floor = rect(0, 1500, SW, SH)
    d.path(path_d(floor), tone(WOOD, m))
    for i in range(1, 12):
        x = -600 + i * 200
        d.ink([(800 + (x - 800) * .35, 1500), (800 + (x - 800) * 1.6, SH)], 2.6, 'fl%d' % i, taper=(0, 0))
    wood_grain(d, floor, 'flg', 120, 26, vertical=True)
    grain(d, floor, 220, tone(mix(WOOD_D, INK, .45), m), 'bfg', 34, math.pi / 2, .85, .05, .3)
    d.ink([(0, 1500), (SW, 1500)], 4.4, 'flline', taper=(0, 0))


def bed_back(d):
    # moon shaft through the window: hard diagonal patch, pink on cobalt
    x0, y0, x1, y1 = WIN
    shaft = [(x0, y0), (x1, y0), (x1 - 520, 2400), (x0 - 980, 2400)]
    lit_pass(d, bed_room, 'nshad', 'nlit', shaft)
    thrown_shadow(d, [(0, 0), (330, 0), (610, 1500), (0, 1500)], 'bwsh', .7)
    thrown_shadow(d, [(0, 1500), (610, 1500), (260, 2400), (0, 2400)], 'bfsh', .7)
    return


def bed_mid(d, m=None):
    """camp bed with blanket lump (Napoleon's body rests here), pillow"""
    for mm, reg in (('nshad', None), ('nlit', [(400, 1100), (1100, 1100), (600, 2400), (-300, 2400)])):
        if reg is not None:
            cid = d.clip(reg); mark = d.begin()
        contact_shadow(d, 720, 1790, 640, 70, tone(mix(COBALT_D, INK, .5), mm), 'bedsh')
        # iron camp bed frame
        d.shape(rect(180, 1420, 1260, 1480), tone(GOLD_D, mm), 'bedrail', 4, jit=.6)
        for x in (200, 1230):
            d.shape(rect(x - 14, 1300, x + 14, 1800), tone(GOLD_D, mm), 'bedleg%d' % x, 3.4, jit=.4)
            d.shape(ellipse_pts(x, 1290, 26, 26, 12), tone(GOLD, mm), 'bedknob%d' % x, 3, jit=.3)
        # mattress / blanket
        blanket = [(190, 1430), (300, 1330), (520, 1300), (760, 1330), (980, 1300), (1250, 1350), (1270, 1560), (1230, 1700),
                   (200, 1700), (170, 1560)]
        d.shape(blanket, tone(COBALT, mm) if mm == 'nlit' else tone(COBALT_L, mm), 'blanket', 4.4, jit=3)
        dash_rows(d, jitter_closed(blanket, rng('blanket'), 3), 18, 8, 10, 0.05, 'bldr', 1.6, color=tone(CREAM, mm), op=.45, tilt=0.6)
        d.ink([(200, 1600), (1250, 1610)], 3, 'blhem', color=tone(GOLD, mm), taper=(0, 0))
        for k in range(5):
            d.ink([(380 + k * 160, 1360), (360 + k * 170, 1500)], 2.4, 'blf%d' % k, taper=(.2, .6))
        # pillow
        pil = [(160, 1260), (440, 1230), (470, 1360), (420, 1440), (170, 1440), (140, 1350)]
        d.shape(pil, tone(CREAM, mm), 'pillow', 4, jit=2)
        d.ink([(200, 1300), (330, 1330), (410, 1300)], 2.4, 'pilf', taper=(.3, .5))
        if reg is not None:
            d.end_group(mark, clip=cid)


def bed_fg(d):
    # side table, candle (sparkle), medicine bottles
    for mm in ('nshad',):
        d.shape([(1260, 1780), (1600, 1780), (1600, 1830), (1260, 1830)], tone(WOOD, 'nlit'), 'tbl', 4, jit=.8)
        d.shape([(1290, 1830), (1320, 1830), (1316, 2400), (1294, 2400)], tone(WOOD, mm), 'tblleg', 3.4, jit=.4)
        wood_grain(d, [(1260, 1785), (1600, 1785), (1600, 1825), (1260, 1825)], 'tblg', 12, 30, vertical=False)
    # candle
    d.shape([(1390, 1640), (1430, 1640), (1432, 1782), (1388, 1782)], CREAM, 'candle', 3.4, jit=.4)
    d.shape(ellipse_pts(1410, 1780, 70, 16, 16), GOLD, 'csaucer', 3.4, jit=.4)
    for k, op in ((4, .12), (2.6, .2), (1.6, .3)):
        d.path(path_d(ellipse_pts(1410, 1600, 30 * k, 36 * k, 30)), '#ffd98a', op)
    d.shape([(1410, 1560), (1428, 1600), (1418, 1632), (1402, 1632), (1394, 1600)], GOLD, 'flame', 2.6, jit=.6, breaks=1)
    d.fill([(1410, 1590), (1418, 1612), (1410, 1628), (1403, 1612)], '#fff4d0', 'flamei', .3)
    sparkle(d, 1440, 1700, 14)
    # bottles
    for i, x in enumerate((1500, 1556)):
        b = [(x - 18, 1700), (x - 8, 1660), (x - 8, 1630), (x + 8, 1630), (x + 8, 1660), (x + 18, 1700), (x + 20, 1780), (x - 20, 1780)]
        d.shape(b, mix(COBALT_L, CREAM, .3) if i == 0 else tone(RED, 'nlit'), 'bot%d' % i, 3, jit=.4)
        d.path(path_d(rect(x - 12, 1700, x - 6, 1760)), '#fff4e4', .5)


def win_frame(d, box, m, sd, bars_v=1, bars_h=1):
    x0, y0, x1, y1 = box
    Ps = [rect(x0 - 30, y0 - 30, x1 + 30, y0), rect(x0 - 40, y1, x1 + 40, y1 + 40), rect(x0 - 30, y0, x0, y1), rect(x1, y0, x1 + 30, y1)]
    for i in range(1, bars_v + 1):
        x = x0 + (x1 - x0) * i / (bars_v + 1); Ps.append(rect(x - 9, y0, x + 9, y1))
    for i in range(1, bars_h + 1):
        y = y0 + (y1 - y0) * i / (bars_h + 1); Ps.append(rect(x0, y - 7, x1, y + 7))
    for k, P in enumerate(Ps):
        d.shape(P, tone(CREAM, m), sd + str(k), 3.6, jit=.4, breaks=1)


def bedroom():
    return dict(sky=(bed_sky, 0.25), back=(bed_back, 0.6), frame=(lambda d: win_frame(d, WIN, 'nlit', 'bwf'), 0.6),
                mid=(bed_mid, 0.85), fg=(bed_fg, 1.25), hole=WIN)


# ====================================================================== 2. GILLRAY'S STUDIO (day interior)
GWIN = (180, 380, 600, 1050)


def studio_room(d, m):
    d.path(path_d(rect(0, 0, SW, 1560)), tone(CREAM, m))
    # vertical striped wallpaper with tiny florals
    for i in range(16):
        x = i * 100
        d.path(path_d(rect(x + 40, 0, x + 70, 1560)), tone(GOLD, m), .35)
        for j in range(12):
            d.fill(ellipse_pts(x + 20, 60 + j * 130 + (i % 2) * 65, 7, 7, 8), tone(RED, m), 'fw%d%d' % (i, j), .3, op=.55)
    grain(d, rect(0, 0, SW, 1560), 420, tone(GOLD_D, m), 'swg')
    # window frame
    x0, y0, x1, y1 = GWIN
    for P in (rect(x0 - 26, y0 - 26, x1 + 26, y0), rect(x0 - 40, y1, x1 + 40, y1 + 36), rect(x0 - 26, y0, x0, y1),
              rect(x1, y0, x1 + 26, y1), rect((x0 + x1) / 2 - 9, y0, (x0 + x1) / 2 + 9, y1),
              rect(x0, y0 + (y1 - y0) / 3 - 7, x1, y0 + (y1 - y0) / 3 + 7), rect(x0, y0 + 2 * (y1 - y0) / 3 - 7, x1, y0 + 2 * (y1 - y0) / 3 + 7)):
        d.shape(P, tone(CREAM, m), 'gwf%d' % int(P[0][0] + 3 * P[0][1]), 3.4, jit=.3, breaks=1)
    # pinned prints on the wall (tiny cartoons: scribbled figures)
    r = rng('prints')
    for k, (x, y) in enumerate(((760, 300), (1010, 260), (1260, 340), (820, 640), (1100, 600), (1360, 700))):
        P = rect(x, y, x + 200, y + 250)
        d.shape(P, tone(CREAM, m), 'pr%d' % k, 3.4, jit=.8)
        d.ink([(x + 30, y + 30), (x + 170, y + 30)], 2, 'prt%d' % k, taper=(.1, .1))
        cx = x + 100
        d.fill(ellipse_pts(cx, y + 110, 34, 30, 10), tone(SKIN, m), 'prh%d' % k, 1)
        d.fill([(cx - 60, y + 90), (cx + 60, y + 90), (cx, y + 60)], INK, 'prhat%d' % k, 1)
        d.ink([(cx - 20, y + 140), (cx - 30, y + 210)], 3, 'prl1%d' % k)
        d.ink([(cx + 20, y + 140), (cx + 30, y + 210)], 3, 'prl2%d' % k)
        d.fill([(cx - 30, y + 140), (cx + 30, y + 140), (cx + 26, y + 190), (cx - 26, y + 190)], tone(COBALT, m), 'prb%d' % k, 1)
        d.ink([(x + 100, y - 6), (x + 100, y + 8)], 4, 'pin%d' % k, color=RED, taper=(0, 0))
    # shelf with copper plates and jars
    d.shape(rect(700, 1000, 1600, 1030), tone(WOOD, m), 'shelf', 3.6, jit=.4)
    for k in range(5):
        x = 740 + k * 170
        d.shape(rect(x, 880, x + 120, 1000), tone(mix(GOLD, RED, .5), m), 'cu%d' % k, 3.2, jit=.5)
        d.fine([(x + 20, 900), (x + 100, 980)], 2, 'cus%d' % k)
    # floor
    floor = rect(0, 1560, SW, SH)
    d.path(path_d(floor), tone(WOOD, m))
    for i in range(1, 9):
        y = 1560 + (i ** 1.5) * 32
        d.ink([(0, y), (SW, y + 6)], 2.6, 'sfl%d' % i, taper=(0, 0))
    wood_grain(d, floor, 'sflg', 110, 30, vertical=False)
    grain(d, floor, 240, tone(mix(WOOD_D, INK, .45), m), 'sfg', 40, 0.0, .85, .05, .3)
    d.ink([(0, 1560), (SW, 1560)], 4.4, 'sfline', taper=(0, 0))


def studio_sky(d):
    d.path(path_d(rect(0, 0, SW, SH)), mix(COBALT_L, CREAM, .55))
    # rooftops seen through the window
    for k in range(6):
        x = 100 + k * 110
        d.shape(rect(x, 820 - (k % 3) * 60, x + 100, 1100), mix(RED, CREAM, .35), 'roof%d' % k, 3, jit=.6)
        d.shape(rect(x + 60, 760 - (k % 3) * 60, x + 80, 830 - (k % 3) * 60), mix(RED, INK, .2), 'chim%d' % k, 2.6, jit=.3)


def studio_back(d):
    x0, y0, x1, y1 = GWIN
    shaft = [(x0, y0), (x1, y0), (x1 + 1100, 2400), (x0 + 700, 2400)]
    lit_pass(d, studio_room, 'cool', 'warm', shaft)
    # the window bars cast across the light patch (same slant as the shaft)
    cid = d.clip(shaft); mark = d.begin()
    for t in (0.5,):                                   # vertical muntin, projected along the shaft
        xa = x0 + (x1 - x0) * t
        xb = (x0 + 700) + ((x1 + 1100) - (x0 + 700)) * t
        d.path(path_d([(xa - 9, y0), (xa + 9, y0), (xb + 40, 2400), (xb - 40, 2400)]), CAST, .55)
    for k in (1, 2):                                   # horizontal bars, thrown lower down the wall and floor
        yy = y0 + (y1 - y0) * k / 3
        off = 520 + k * 260
        d.path(path_d([(x0 + 300 + k * 120, yy + off), (x1 + 600 + k * 170, yy + off + 60), (x1 + 610 + k * 170, yy + off + 92),
                       (x0 + 300 + k * 120, yy + off + 30)]), CAST, .55)
    d.end_group(mark, clip=cid)
    thrown_shadow(d, [(1240, 0), (SW, 0), (SW, 1560), (1420, 1560), (1330, 760)], 'swsh', .72)


def studio_mid(d):
    # slanted drafting desk with a print in progress, ink pot, spare quills
    for mm, reg in (('cool', None), ('warm', [(180, 380), (600, 380), (1700, 2400), (880, 2400)])):
        if reg is not None:
            cid = d.clip(reg); mark = d.begin()
        contact_shadow(d, 890, 2300, 520, 60, tone(mix(WOOD_D, INK, .5), mm), 'desksh')
        top = [(520, 1500), (1260, 1420), (1320, 1620), (480, 1700)]
        d.shape(top, tone(WOOD, mm), 'desk', 4.4, jit=1)
        wood_grain(d, top, 'deskg', 40, 30, vertical=False)
        grain(d, top, 70, tone(mix(WOOD_D, INK, .45), mm), 'dkg', 36, -0.1, .8, .05, .2)
        for x in (540, 1240):
            d.shape(rect(x - 16, 1640, x + 16, 2300), tone(WOOD_D, mm), 'dleg%d' % x, 3.6, jit=.5)
        paper = [(640, 1480), (1080, 1440), (1110, 1600), (620, 1640)]
        d.shape(paper, tone(CREAM, mm), 'dpaper', 3.4, jit=.6)
        d.ink([(700, 1520), (790, 1500), (860, 1560)], 3, 'sk1', taper=(.2, .4))
        d.ink([(880, 1490), (960, 1560), (1020, 1500)], 3, 'sk2', taper=(.2, .4))
        d.fill(ellipse_pts(1180, 1450, 50, 22, 14), tone(INK, mm), 'inkpot', .4)
        d.shape([(1140, 1380), (1220, 1380), (1230, 1450), (1130, 1450)], tone(mix(COBALT_D, INK, .3), mm), 'inkpot2', 3.4, jit=.4)
        if reg is not None:
            d.end_group(mark, clip=cid)
    sparkle(d, 1160, 1395, 13)


def studio_fg(d):
    # stack of finished prints on a stool
    d.shape(rect(1250, 1980, 1600, 2030), WOOD, 'stool', 4, jit=.6)
    for k in range(5):
        d.shape(rect(1270 + k * 6, 1900 - k * 18, 1580 - k * 4, 1980 - k * 18), CREAM if k % 2 else shade(CREAM, .2), 'stk%d' % k, 3, jit=.6)


def studio():
    return dict(sky=(studio_sky, 0.3), back=(studio_back, 0.6), frame=(lambda d: win_frame(d, GWIN, 'warm', 'gwf', 1, 2), 0.6),
                mid=(studio_mid, 0.9), fg=(studio_fg, 1.3), hole=GWIN)


# ====================================================================== 3. ST JAMES'S STREET print shop (day exterior)
def street_sky(d):
    d.path(path_d(rect(0, 0, SW, SH)), mix(COBALT_L, CREAM, .5))
    d.path(path_d(rect(0, 0, SW, 500)), mix(COBALT_L, CREAM, .38))
    for k, (x, y, s) in enumerate(((300, 260, 1.0), (1100, 180, 1.3), (760, 420, .8))):
        for j in range(4):
            d.fill(ellipse_pts(x + j * 50 * s, y + (j % 2) * -16, 60 * s, 34 * s, 16), '#fbf3e4', 'cl%d%d' % (k, j), 2, op=.9)


def street_build(d, m):
    # Georgian brick terrace across the back
    d.path(path_d(rect(0, 520, SW, 1700)), tone(mix(RED, SKIN, .4), m))
    masonry(d, 0, 520, SW, 1700, 28, 62, 'brick', 2.0, color=tone(RED_D, m), op=.75)
    grain(d, rect(0, 540, SW, 1700), 300, tone(RED_D, m), 'stwg', 20, math.pi / 2, .5, .3, .8)
    for k in range(5):  # upper sash windows
        x = 80 + k * 310
        d.shape(rect(x, 640, x + 170, 940), tone(COBALT_D, m), 'uw%d' % k, 3.6, jit=.5)
        d.ink([(x + 85, 640), (x + 85, 940)], 3, 'uwm%d' % k, color=tone(CREAM, m), taper=(0, 0))
        for j in range(1, 3):
            d.ink([(x, 640 + j * 100), (x + 170, 640 + j * 100)], 3, 'uwh%d%d' % (k, j), color=tone(CREAM, m), taper=(0, 0))
        d.shape(rect(x - 14, 940, x + 184, 960), tone(CREAM, m), 'uws%d' % k, 3, jit=.3)
        cracks(d, (x + 200, 980), 1.3, 70, 'crk%d' % k, 2, 1.8)
    # roofline + chimneys
    d.path(path_d(rect(0, 500, SW, 540)), tone(CREAM, m))
    d.ink([(0, 540), (SW, 540)], 4, 'cornice', taper=(0, 0))
    for k in range(4):
        x = 140 + k * 400
        d.shape(rect(x, 380, x + 90, 520), tone(mix(RED, INK, .15), m), 'chm%d' % k, 3.6, jit=.6)


def street_shop(d, m):
    # Humphrey's shop: big bow window full of prints, door, painted sign
    d.shape(rect(240, 1080, 1360, 1720), tone(mix(COBALT, COBALT_D, .3), m), 'shopf', 4.4, jit=.6)
    d.shape(rect(220, 1000, 1380, 1090), tone(GOLD, m), 'sign', 4, jit=.6)
    # sign "lettering" as an emblem: quill crossed over a print
    d.ink([(700, 1015), (900, 1075)], 5, 'sgq', taper=(.1, .6))
    d.shape(rect(740, 1020, 820, 1075), tone(CREAM, m), 'sgp', 2.6, jit=.3)
    for k in range(6):
        d.fill(ellipse_pts(300 + k * 60, 1045, 14, 14, 8), tone(RED, m), 'sgd%d' % k, .3)
        d.fill(ellipse_pts(1020 + k * 55, 1045, 14, 14, 8), tone(RED, m), 'sge%d' % k, .3)
    win = rect(300, 1130, 1040, 1560)
    d.shape(win, tone(mix(COBALT_D, INK, .2), m), 'swin', 4, jit=.5)
    r = rng('swp')
    for j in range(3):
        for i in range(5):
            x = 320 + i * 144; y = 1146 + j * 138
            P = rect(x, y, x + 128, y + 124)
            d.shape(P, tone(CREAM, m), 'sp%d%d' % (i, j), 2.6, jit=.5)
            cx = x + 64
            big = (i + j) % 2 == 0
            d.fill(ellipse_pts(cx, y + 50, 22 if big else 14, 20 if big else 13, 10), tone(SKIN, m), 'sph%d%d' % (i, j), 1)
            d.fill([(cx - 40, y + 38), (cx + 40, y + 38), (cx, y + 14)], INK, 'spt%d%d' % (i, j), 1)
            d.fill(rect(cx - 16, y + 68, cx + 16, y + 108), tone(COBALT, m), 'spb%d%d' % (i, j), 1)
            d.ink([(cx - 30, y + 60), (cx - 44, y + 46)], 2.4, 'spa%d%d' % (i, j))
    for i in range(1, 5):
        d.ink([(300 + i * 148, 1130), (300 + i * 148, 1560)], 3.4, 'smul%d' % i, color=tone(CREAM, m), taper=(0, 0))
    d.ink([(300, 1560), (1040, 1560)], 6, 'ssill', color=tone(CREAM, m), taper=(0, 0))
    grain(d, rect(240, 1080, 1360, 1720), 90, tone(INK, m), 'shfg', 30, math.pi / 2, .45, .05, .2)
    door = rect(1100, 1130, 1320, 1720)
    d.shape(door, tone(RED_D, m), 'door', 4, jit=.5)
    d.shape(rect(1130, 1170, 1290, 1400), tone(RED, m), 'doorp', 3, jit=.4)
    d.shape(ellipse_pts(1290, 1450, 12, 12, 10), tone(GOLD, m), 'knob', 2.6, jit=.2)


def street_ground(d, m):
    d.path(path_d(rect(0, 1700, SW, SH)), tone(mix(CREAM, COBALT_L, .25), m))
    r = rng('cobble')
    for j in range(16):
        y = 1720 + j * (24 + j * 3)
        x = -r.uniform(0, 60)
        while x < SW:
            w = 50 + j * 6
            d.ink([(x, y), (x + w * .5, y - 5), (x + w, y)], 2.0, 'cb%d%d' % (j, int(x)), taper=(.3, .3), op=.8)
            x += w + r.uniform(4, 16)
    grain(d, rect(0, 1740, SW, SH), 260, tone(INK, m), 'stgg', 18, 0.0, .45, .6, .8)
    d.path(path_d(rect(0, 1700, SW, 1740)), tone(CREAM, m))
    d.ink([(0, 1740), (SW, 1740)], 3.6, 'kerb', taper=(0, 0))


def street_back(d):
    sun = [(0, 520), (SW, 520), (SW, 1700), (0, 1700)]
    # the terrace is sunlit; the shop front sits in a diagonal shadow from the building opposite
    street_build(d, 'warm')
    shadow = [(0, 1250), (SW, 760), (SW, 2400), (0, 2400)]
    cid = d.clip(shadow); mark = d.begin(); street_build(d, 'cool'); d.end_group(mark, clip=cid)
    thrown_shadow(d, [(0, 520), (260, 520), (0, 1000)], 'bldsh', .7)   # opposite roof edge


def street_mid(d):
    shadow = [(0, 1250), (SW, 760), (SW, 2400), (0, 2400)]
    street_shop(d, 'warm'); street_ground(d, 'warm')
    cid = d.clip(shadow); mark = d.begin(); street_shop(d, 'cool'); street_ground(d, 'cool'); d.end_group(mark, clip=cid)
    sparkle(d, 1290, 1446, 10)
    thrown_shadow(d, [(1430, 2400), (1456, 2400), (420, 2000), (380, 1990)], 'lpsh', .75, 2)
    thrown_shadow(d, [(380, 1990), (420, 2000), (330, 1940), (300, 1900), (360, 1925)], 'lpsh2', .75, 2)


def street_fg(d):
    # iron lamppost with a glinting lantern
    d.shape(rect(1430, 1150, 1456, 2400), INK, 'lamp', 3, jit=.3)
    d.shape([(1395, 1060), (1490, 1060), (1476, 1160), (1410, 1160)], GOLD, 'lantern', 4, jit=.4)
    d.shape([(1385, 1040), (1500, 1040), (1442, 990)], INK, 'lantop', 3, jit=.3)
    sparkle(d, 1420, 1090, 14)


def street():
    return dict(sky=(street_sky, 0.2), back=(street_back, 0.55), mid=(street_mid, 0.85), fg=(street_fg, 1.35))


# ====================================================================== 4. THRONE HALL (coronation, war council)
def hall_room(d, m):
    d.path(path_d(rect(0, 0, SW, 1600)), tone(CREAM, m))
    masonry(d, 0, 0, SW, 1600, 46, 120, 'hallst', 2.2, color=tone(GOLD_D, m), op=.6, broken=.45)
    # arches
    for k, x in enumerate((60, 620, 1180)):
        arch = [(x, 1600), (x, 700), (x + 40, 520), (x + 180, 420), (x + 320, 520), (x + 360, 700), (x + 360, 1600)]
        Qa = d.shape(arch, tone(COBALT_D, m), 'arch%d' % k, 4.4, jit=.8)
        ticks(d, Qa, 130, 34, math.pi / 2, 'archt%d' % k, 2.8, INK, op=.75, spread=.06)
        cracks(d, (x + 360, 900), 0.3, 90, 'hcr%d' % k, 2, 2)
        # banner with gold bees
        ban = [(x + 110, 560), (x + 250, 560), (x + 250, 1100), (x + 180, 1040), (x + 110, 1100)]
        d.shape(ban, tone(COBALT, m), 'ban%d' % k, 3.6, jit=.6)
        for j in range(3):
            bx, by = x + 180, 640 + j * 130
            d.fill(ellipse_pts(bx, by, 14, 20, 10), tone(GOLD, m), 'bee%d%d' % (k, j), .3)
            d.fill(ellipse_pts(bx - 16, by - 10, 12, 7, 8, .5), tone(CREAM, m), 'bw1%d%d' % (k, j), .3)
            d.fill(ellipse_pts(bx + 16, by - 10, 12, 7, 8, -.5), tone(CREAM, m), 'bw2%d%d' % (k, j), .3)
    # plaster grain and hand-drawn scuffs over the wall
    ticks(d, rect(0, 0, SW, 1600), 420, 26, math.pi / 2, 'hallgr', 2.6, tone(GOLD_D, m), op=.6, spread=.12)
    dots(d, rect(0, 0, SW, 1600), 220, 3.0, 'halldt', tone(GOLD_D, m), .6)
    # red drapes with brocade along the sides
    for sg, x in ((-1, 0), (1, 1440)):
        dr = rect(x, 0, x + 160, 1620)
        Q = d.fill(dr, tone(RED, m), 'drape%d' % sg, 1)
        for j in range(8):
            scroll_motif(d, x + 80, 100 + j * 190, 34, 'dsc%d%d' % (sg, j), color=tone(GOLD, m), w=2.4)
        d.outline(Q, 4, 'drapeo%d' % sg, 2)
    # floor: checker tiles in perspective
    d.path(path_d(rect(0, 1600, SW, SH)), tone(CREAM, m))
    for j in range(8):
        y0 = 1600 + (j ** 1.35) * 70; y1 = 1600 + ((j + 1) ** 1.35) * 70
        for i in range(-6, 14):
            if (i + j) % 2:
                def X(x, y): return 800 + (x - 800) * (0.4 + (y - 1600) / 800 * .9)
                xa, xb = i * 130, (i + 1) * 130
                d.path(path_d([(X(xa, y0), y0), (X(xb, y0), y0), (X(xb, y1), y1), (X(xa, y1), y1)]), tone(COBALT, m), .9)
    # inked tile joints in perspective, broken like a pen would leave them
    def X(x, y): return 800 + (x - 800) * (0.4 + (y - 1600) / 800 * .9)
    for j in range(9):
        y = 1600 + (j ** 1.35) * 70
        d.ink([(0, y), (SW, y + 2)], 2.0 + j * .25, 'hfj%d' % j, op=.8, taper=(.05, .05))
    for i in range(-6, 15):
        d.ink([(X(i * 130, 1600), 1600), (X(i * 130, SH), SH)], 2.2, 'hfv%d' % i, op=.75, taper=(.05, .1))
    ticks(d, rect(0, 1600, SW, SH), 260, 30, 0.05, 'hfsc', 2.6, INK, op=.5, spread=.15)
    d.ink([(0, 1600), (SW, 1600)], 4.4, 'hfl', taper=(0, 0))


def hall_back(d):
    shaft = [(980, 0), (1240, 0), (900, 2400), (260, 2400)]
    lit_pass(d, hall_room, 'cool', 'warm', shaft)
    hall_shadows(d)


def hall_shadows(d):
    thrown_shadow(d, [(0, 0), (230, 0), (560, 1600), (380, 2400), (0, 2400)], 'hpsh', .62)
    thrown_shadow(d, [(1380, 0), (SW, 0), (SW, 2400), (1220, 2400), (1460, 1600)], 'hpsh2', .62)


def hall_mid(d):
    # gold throne on a dais
    for mm, reg in (('cool', None), ('warm', [(980, 0), (1240, 0), (900, 2400), (260, 2400)])):
        if reg is not None:
            cid = d.clip(reg); mark = d.begin()
        contact_shadow(d, 800, 1740, 470, 46, tone(mix(COBALT_D, INK, .5), mm), 'daissh')
        d.shape(rect(420, 1560, 1180, 1660), tone(RED_D, mm), 'dais', 4, jit=.6)
        d.shape(rect(380, 1660, 1220, 1720), tone(RED, mm), 'dais2', 4, jit=.6)
        back = [(640, 1560), (640, 1050), (700, 960), (800, 920), (900, 960), (960, 1050), (960, 1560)]
        d.shape(back, tone(GOLD, mm), 'throne', 4.4, jit=.8)
        d.shape([(680, 1080), (920, 1080), (920, 1400), (680, 1400)], tone(RED, mm), 'thronep', 3.4, jit=.5)
        medallion(d, 800, 1000, 34, tone(RED, mm), 'thm' + mm)
        if reg is not None:
            d.end_group(mark, clip=cid)
    sparkle(d, 760, 975, 16)


def hall_fg(d):
    # candelabra with flames and a sparkle
    for x in (130, 1470):
        d.shape(rect(x - 12, 1500, x + 12, 2400), GOLD_D, 'cand%d' % x, 3.2, jit=.3)
        d.shape([(x - 90, 1500), (x + 90, 1500), (x + 70, 1530), (x - 70, 1530)], GOLD, 'candb%d' % x, 3.4, jit=.3)
        for k in (-70, 0, 70):
            d.shape(rect(x + k - 9, 1420, x + k + 9, 1500), CREAM, 'cc%d%d' % (x, k), 2.6, jit=.2)
            d.path(path_d(ellipse_pts(x + k, 1395, 40, 48, 20)), '#ffd98a', .2)
            d.shape([(x + k, 1370), (x + k + 9, 1398), (x + k, 1420), (x + k - 9, 1398)], GOLD, 'cf%d%d' % (x, k), 2.2, jit=.3, breaks=1)
        sparkle(d, x + 20, 1515, 12)


def hall():
    return dict(sky=(lambda d: d.path(path_d(rect(0, 0, SW, SH)), CREAM), 0.3), back=(hall_back, 0.6), mid=(hall_mid, 0.9),
                fg=(hall_fg, 1.3))


# ====================================================================== 5. BATTLEFIELD (Austerlitz sun / Waterloo rain)
def field_sky(d, mood='sun'):
    if mood == 'sun':
        d.path(path_d(rect(0, 0, SW, SH)), mix(COBALT_L, CREAM, .5))
        d.path(path_d(rect(0, 900, SW, 1300)), mix(CREAM, GOLD, .25))
        for k, op in ((3.0, .12), (2.0, .2), (1.4, .3)):
            d.path(path_d(ellipse_pts(1150, 860, 90 * k, 90 * k, 40)), '#fff0c8', op)
        d.fill(ellipse_pts(1150, 860, 90, 90, 30), '#fff4d6', 'sun', .5)
    else:
        d.path(path_d(rect(0, 0, SW, SH)), mix(COBALT, CREAM, .25))
        for k in range(6):
            d.fill(ellipse_pts(150 + k * 280, 300 + (k % 2) * 120, 260, 120, 20), mix(COBALT_D, CREAM, .25), 'rcl%d' % k, 4, op=.9)


def field_back(d, mood='sun'):
    m = 'warm' if mood == 'sun' else 'cool'
    hills = [(0, 1250), (300, 1140), (600, 1200), (900, 1100), (1250, 1180), (1600, 1120), (1600, 1500), (0, 1500)]
    d.shape(hills, tone(mix(GOLD, COBALT_L, .55), m), 'hill1', 3.6, jit=3)
    # distant troop lines as rows of ticks with tiny flags
    for row in range(3):
        y = 1200 + row * 40
        ticks(d, rect(100 + row * 80, y - 20, 1400 - row * 60, y), 80, 18, math.pi / 2, 'troops%d' % row, 2.2,
              color=tone(COBALT_D, m), spread=.05)
    for k in range(5):
        x = 200 + k * 270
        d.ink([(x, 1140), (x, 1220)], 2.4, 'fp%d' % k, taper=(0, 0))
        d.fill([(x, 1140), (x + 40, 1150), (x, 1165)], RED if k % 2 else CREAM, 'fg%d' % k, .3)
    hills2 = [(0, 1420), (400, 1330), (800, 1400), (1200, 1310), (1600, 1380), (1600, 1700), (0, 1700)]
    d.shape(hills2, tone(mix(GOLD, RED, .2), m), 'hill2', 4, jit=3)
    light_split(d, hills2, tone(mix(GOLD, RED, .2), 'cool'), -0.35, 60, 'h2sh')
    d.outline(np.array(hills2, float), 4, 'hill2o', 2)
    dash_rows(d, hills2, 26, 10, 18, -0.1, 'grass2', 1.8, color=tone(GOLD_D, m), op=.6, tilt=-1.2)
    grain(d, hills, 140, tone(mix(COBALT_D, GOLD_D, .4), m), 'hgr', 18, 0.0, .45, .2, .6)


def field_mid(d, mood='sun'):
    m = 'warm' if mood == 'sun' else 'cool'
    ground = [(0, 1640), (500, 1600), (1000, 1660), (1600, 1610), (1600, SH), (0, SH)]
    d.shape(ground, tone(mix(GOLD, RED, .35), m), 'ground', 4.4, jit=3)
    light_split(d, ground, tone(mix(GOLD, RED, .35), 'cool'), -0.6, 260, 'gsh')
    dash_rows(d, ground, 30, 12, 22, 0.0, 'grass', 2.0, color=tone(GOLD_D, m), op=.7, tilt=-1.3)
    grain(d, ground, 260, tone(mix(WOOD_D, INK, .3), m), 'fgr', 26, 0.05, .6, .25, .7)
    contact_shadow(d, 470, 1905, 330, 40, tone(mix(WOOD_D, INK, .55), m), 'cansh')
    if mood == 'sun':   # low sun behind: shadows rake toward the viewer
        thrown_shadow(d, [(260, 1900), (680, 1880), (760, 2400), (60, 2400)], 'canlong', .55, 4, tone(mix(WOOD_D, INK, .6), m))
    # cannon on its carriage
    d.shape([(240, 1700), (620, 1640), (640, 1690), (260, 1760)], tone(COBALT_D, m), 'barrel', 4.4, jit=.8)
    d.shape(ellipse_pts(620, 1664, 22, 30, 12), INK, 'muzzle', 3, jit=.3)
    d.shape([(260, 1740), (440, 1720), (460, 1800), (220, 1820)], tone(WOOD, m), 'carriage', 4, jit=.8)
    wh = ellipse_pts(380, 1820, 100, 100, 26)
    d.shape(wh, tone(WOOD, m), 'wheel', 4.4, jit=.8)
    for k in range(10):
        a = k * math.pi / 5
        d.ink([(380, 1820), (380 + math.cos(a) * 92, 1820 + math.sin(a) * 92)], 4, 'sp%d' % k, taper=(.1, .1))
    d.shape(ellipse_pts(380, 1820, 22, 22, 12), tone(GOLD, m), 'hub', 3, jit=.2)
    sparkle(d, 520, 1662, 13)
    # cannonballs
    for k in range(3):
        d.shape(ellipse_pts(700 + k * 50, 1800 - (k == 1) * 40, 24, 24, 14), tone(COBALT_D, m), 'ball%d' % k, 3.4, jit=.3)


def field_fg(d, mood='sun'):
    m = 'warm' if mood == 'sun' else 'cool'
    # broken wheel + tall grass tufts in the foreground corner
    for k in range(9):
        x = 1100 + k * 55
        base = 2400
        d.fill([(x - 14, base), (x + 4, base - 220 - (k % 3) * 60), (x + 16, base)], tone(mix(GOLD, RED, .4), m), 'tuft%d' % k, 1)
        d.ink([(x - 4, base), (x + 4, base - 210 - (k % 3) * 60)], 2.6, 'tufti%d' % k, taper=(.0, .9))
    d.shape([(1300, 2080), (1600, 2000), (1600, 2400), (1260, 2400)], tone(WOOD_D, m), 'fgmound', 4, jit=3)


def battlefield(mood='sun'):
    return dict(sky=(lambda d: field_sky(d, mood), 0.15), back=(lambda d: field_back(d, mood), 0.45),
                mid=(lambda d: field_mid(d, mood), 0.85), fg=(lambda d: field_fg(d, mood), 1.4))


SETS = dict(bedroom=bedroom, studio=studio, street=street, hall=hall, field=lambda: battlefield('sun'),
            waterloo=lambda: battlefield('rain'))
