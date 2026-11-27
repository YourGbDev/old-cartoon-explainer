"""Shared ground: lay a location out in real-world METRES, then draw it through ONE camera.
Everything (sets, props, actors) goes through the same projection, so scale, spacing, orientation and
grounding come out right by construction, and the make-sense checks can read the layout.

World axes: x right, y up, z away from the camera (depth). The ground is y = 0.
Screen: set units 1600 x 2400 (the world image is x1.25 after rasterising)."""
import math
import numpy as np
from kit.ink import *

SW, SH = 1600, 2400
RASTER = 1.25                   # set units -> world px (sets/loader SCALE)
CHAR_H = 1000                   # character canvas units from feet to the top of the head (450,1440 -> ~440)


class Camera:
    """pinhole camera, level (verticals stay vertical: a cartoon one-point look)"""
    def __init__(self, x=0.0, h=1.6, z=0.0, f=900.0, horizon=1050.0):
        self.x, self.h, self.z, self.f, self.horizon = x, h, z, f, horizon

    def project(self, x, y, z):
        dz = max(z - self.z, 1e-3)
        return (SW / 2 + self.f * (x - self.x) / dz, self.horizon + self.f * (self.h - y) / dz)

    def scale(self, z):
        """set units per metre at depth z"""
        return self.f / max(z - self.z, 1e-3)

    def actor(self, x, z, height=1.75, char_h=CHAR_H):
        """(world_x, world_y, s) for edit.engine.Actor so a character of `height` metres stands at (x, z)"""
        u, v = self.project(x, 0.0, z)
        s = self.scale(z) * height * RASTER / char_h
        return u * RASTER, v * RASTER, s


# ------------------------------------------------------------------ geometry
NEAR = 0.35


def _clip_near(P, cz):
    """Sutherland-Hodgman against the plane z = cz + NEAR"""
    zc = cz + NEAR
    out = []
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        ina, inb = a[2] >= zc, b[2] >= zc
        if ina:
            out.append(a)
        if ina != inb:
            t = (zc - a[2]) / (b[2] - a[2])
            out.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(3)))
    return out


class Scene:
    """A location: camera + objects with metadata. Items draw back-to-front (ground first)."""
    def __init__(self, cam, name='scene'):
        self.cam, self.name = cam, name
        self.items = []          # dict(kind, box=(x0,x1,y0,y1,z0,z1), support, heading, layer, draw, zkey, meta)
        self.planes = []         # wall planes for support checks: ('x', value) / ('z', value) / ('y', value)

    # ---- registration
    def add(self, kind, box, draw, support='ground', heading=None, layer='back', **meta):
        x0, x1, y0, y1, z0, z1 = box
        zkey = -((z0 + z1) / 2) if kind not in GROUND_KINDS else 1e9 - z1   # ground first, then far -> near
        self.items.append(dict(kind=kind, box=box, support=support, heading=heading, layer=layer, draw=draw,
                               zkey=zkey, meta=meta))

    def plane(self, axis, value):
        self.planes.append((axis, value))

    def draw(self, d, layer='back'):
        its = [it for it in self.items if it['layer'] == layer]
        its.sort(key=lambda it: (it['kind'] not in GROUND_KINDS, it['zkey'] if it['kind'] not in GROUND_KINDS else -it['zkey']))
        for it in its:
            it['draw'](d)

    # ---- projection helpers used by the drawing functions
    def poly(self, P3):
        P3 = _clip_near([tuple(p) for p in P3], self.cam.z)
        return [self.cam.project(*p) for p in P3]


GROUND_KINDS = {'road', 'pavement', 'lawn', 'driveway', 'floor', 'rug', 'marking', 'light_pool', 'moonlight', 'kerb',
                'ceiling', 'wall'}


def face(d, S, P3, color, seed, w=3.0, line=True, op=1.0, edges=None):
    """one flat planar face with straight inked edges (never smoothed into a blob)"""
    P = S.poly(P3)
    if len(P) < 3:
        return
    d.fill(P, color, seed, 0.5, op=op, smooth=False)
    if line:
        n = len(P)
        for i in range(n):
            if edges is not None and i not in edges:
                continue
            d.ink([P[i], P[(i + 1) % n]], w, '%se%d' % (seed, i), taper=(.03, .03), wob=.4)


def box(d, S, x0, x1, y0, y1, z0, z1, front, side=None, top=None, seed='box', w=3.0, back_face=None):
    """visible faces of an axis-aligned box: the camera-facing side faces, top (if seen from above), then front"""
    cam = S.cam
    side = side or mix(front, VIOLET, .3)
    top = top or mix(front, CREAM, .15)
    if cam.x < x0:
        face(d, S, [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], side, seed + 'L', w)
    if cam.x > x1:
        face(d, S, [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], side, seed + 'R', w)
    if cam.h > y1:
        face(d, S, [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], top, seed + 'T', w)
    if cam.h < y0:
        face(d, S, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], mix(front, INK, .3), seed + 'B', w)
    if z0 > cam.z + NEAR:
        face(d, S, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], front, seed + 'F', w)


def ground(d, S, x0, x1, z0, z1, color, seed, y=0.0, line=False, op=1.0):
    face(d, S, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], color, seed, 2.4, line, op)


def ground_ellipse(d, S, x, z, rx, rz, color, seed, op=1.0, y=0.0, n=28):
    P3 = [(x + rx * math.cos(a), y, z + rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    P = S.poly(P3)
    if len(P) >= 3:
        d.path(path_d(P), color, op)


def disc(S, x, y, z, r, n=18):
    """a vertical disc facing the camera (tree canopies, lamp globes): screen polygon"""
    u, v = S.cam.project(x, y, z); k = S.cam.scale(z) * r
    return [(u + k * math.cos(a), v + k * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def line3(d, S, a, b, w, seed, color=INK, op=1.0):
    P = S.poly([a, b, b])
    if len(P) >= 2:
        d.ink([P[0], P[1]], w, seed, color=color, op=op, taper=(.05, .05))


def contact(d, S, x0, x1, z0, z1, seed, op=.55, color=None):
    """flat contact shadow on the ground under an object"""
    ground_ellipse(d, S, (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) * .62, (z1 - z0) * .62, color or mix(COBALT_D, INK, .6), seed, op)


# ------------------------------------------------------------------ make-sense rules
# sizes in metres: kind -> {dimension: (min, max)}; h = y1 - y0, w = x1 - x0, l = z1 - z0
SIZES = {
    'door': dict(h=(1.9, 2.3)), 'window': dict(h=(0.8, 1.7)), 'car': dict(h=(1.25, 1.75), l=(3.6, 5.3)),
    'streetlamp': dict(h=(4.0, 8.5)), 'mailbox': dict(h=(0.9, 1.45)), 'trashcan': dict(h=(0.8, 1.25)),
    'house': dict(h=(3.0, 9.5)), 'fence': dict(h=(0.6, 1.6)), 'tree': dict(h=(2.5, 14)), 'pole': dict(h=(6, 12)),
    'sofa': dict(h=(0.7, 1.05)), 'table': dict(h=(0.4, 0.85)), 'lamp': dict(h=(0.35, 0.8)), 'tv': dict(h=(0.35, 0.8)),
    'cabinet': dict(h=(0.4, 1.0)), 'picture': dict(h=(0.2, 1.2)), 'shoes': dict(h=(0.05, 0.25)), 'person': dict(h=(1.4, 2.0)),
}
SIZE_KEY = dict(h=lambda b: b[3] - b[2], w=lambda b: b[1] - b[0], l=lambda b: b[5] - b[4])


def check(S):
    """returns a list of problems (strings). Empty = the layout makes sense."""
    probs = []
    items = S.items

    def of(kind):
        return [it for it in items if it['kind'] == kind]

    for it in items:
        k, b = it['kind'], it['box']
        name = '%s at x=%.1f z=%.1f' % (k, (b[0] + b[1]) / 2, (b[4] + b[5]) / 2)
        # 1 grounded: anything not on the ground must say what holds it up, and that thing must be there
        sup = it['support']
        if k in GROUND_KINDS:
            pass
        elif sup == 'ground':
            if abs(b[2]) > 0.05:
                probs.append('%s floats %.2f m above the ground' % (name, b[2]))
        elif sup == 'wall':
            if not any((ax == 'x' and (abs(b[0] - v) < .06 or abs(b[1] - v) < .06)) or
                       (ax == 'z' and (abs(b[4] - v) < .06 or abs(b[5] - v) < .06)) for ax, v in S.planes):
                probs.append('%s is wall-mounted but touches no wall' % name)
        elif isinstance(sup, str) and sup.startswith('on:'):
            host = [h for h in items if h['kind'] == sup[3:] and h is not it]
            ok = any(abs(h['box'][3] - b[2]) < .06 and h['box'][0] - .05 <= b[0] and b[1] <= h['box'][1] + .05
                     and h['box'][4] - .05 <= b[4] and b[5] <= h['box'][5] + .05 for h in host)
            if not ok:
                probs.append('%s should sit on a %s but none is under it' % (name, sup[3:]))
        elif sup is None:
            probs.append('%s has nothing holding it up' % name)
        # 2 real scale
        for dim, (lo, hi) in SIZES.get(k, {}).items():
            v = SIZE_KEY[dim](b)
            if not (lo <= v <= hi):
                probs.append('%s: %s = %.2f m, expected %.1f-%.1f m' % (name, dim, v, lo, hi))
        # 3 orientation: vehicles run along a road
        if k == 'car':
            roads = of('road')
            if roads and it['heading'] not in [r['heading'] for r in roads]:
                probs.append('%s faces %s but the road runs along %s' % (name, it['heading'], roads[0]['heading']))
            if roads and not any(r['box'][0] - .05 <= b[0] and b[1] <= r['box'][1] + .05 for r in roads):
                probs.append('%s is not on the road' % name)
    # 4 placement
    pav = of('pavement')
    for it in of('streetlamp') + of('mailbox') + of('trashcan'):
        b = it['box']; xm = (b[0] + b[1]) / 2
        if pav and not any(p['box'][0] - .3 <= xm <= p['box'][1] + .3 for p in pav):
            probs.append('%s at x=%.1f is not on a pavement' % (it['kind'], xm))
    for it in of('mailbox'):
        b = it['box']
        if not any(min(abs(dw['box'][4] - b[5]), abs(dw['box'][5] - b[4]), 0 if dw['box'][4] <= b[4] <= dw['box'][5] else 9) < 2.5
                   and (dw['box'][0] < 0) == (b[0] < 0) for dw in of('driveway')):
            probs.append('mailbox at z=%.1f is not next to a driveway' % b[4])
    # 5 repeated street furniture is evenly spaced
    for k in ('streetlamp', 'pole'):
        for side in (-1, 1):
            zs = sorted((it['box'][4] for it in of(k) if (it['box'][0] > 0) == (side > 0)))
            if len(zs) >= 3:
                gaps = np.diff(zs)
                if gaps.std() > 0.25 * gaps.mean():
                    probs.append('%ss on the %s are unevenly spaced (%s m)' % (k, 'right' if side > 0 else 'left',
                                                                              ', '.join('%.0f' % g for g in gaps)))
    # 6 every light patch has a source; buildings have doors
    srcs = of('streetlamp') + of('lamp') + of('window') + of('tv')
    for it in of('light_pool') + of('moonlight'):
        src = it['meta'].get('source')
        if src is None or src not in [id(s_) for s_ in srcs] + [s_['meta'].get('id') for s_ in srcs]:
            probs.append('%s at z=%.1f has no light source' % (it['kind'], it['box'][4]))
    for h in of('house'):
        if not h['meta'].get('doors'):
            probs.append('house at z=%.1f has no door' % h['box'][4])
    return probs


# ------------------------------------------------------------------ the make-sense sheet
def sense_sheet(S, set_img, out_path):
    """the set with person rulers at several depths + a top-down map of the layout + the problem list"""
    from PIL import Image, ImageDraw, ImageFont
    import config
    font = ImageFont.truetype(config.font_path(), 22)
    W, H = set_img.size
    view = set_img.convert('RGB').copy()
    dv = ImageDraw.Draw(view)
    cam = S.cam
    xs = sorted({(b['box'][0] + b['box'][1]) / 2 for b in S.items if b['kind'] in ('pavement', 'road', 'floor', 'rug')} or {0.0})
    for z in (2.5, 4, 7, 12, 20, 35):
        for x in (xs[0], xs[-1]):
            u0, v0 = cam.project(x, 0, z); u1, v1 = cam.project(x, 1.75, z)
            if not (0 < u0 < SW and 0 < v1 < SH):
                continue
            k = RASTER
            dv.line([(u0 * k, v0 * k), (u1 * k, v1 * k)], fill=(255, 226, 26), width=5)
            r = (v0 - v1) * k * .12
            dv.ellipse([u1 * k - r, v1 * k - 2 * r, u1 * k + r, v1 * k], outline=(255, 226, 26), width=4)
            dv.text((u0 * k + 6, v0 * k - 20), '1.75 m @ %gm' % z, font=font, fill=(255, 226, 26))
    view = view.resize((W // 2, H // 2), Image.LANCZOS)
    # top-down map
    M = Image.new('RGB', (900, H // 2), (241, 226, 189))
    dm = ImageDraw.Draw(M)
    allb = [it['box'] for it in S.items]
    xmin = min(b[0] for b in allb); xmax = max(b[1] for b in allb)
    zmax = min(max(b[5] for b in allb), 80)
    sx = 860 / (xmax - xmin); sz = (H // 2 - 80) / (zmax - cam.z)
    s_ = min(sx, sz)
    P = lambda x, z: (20 + (x - xmin) * s_, H // 2 - 40 - (z - cam.z) * s_)
    COL = dict(road=(70, 70, 110), pavement=(170, 170, 190), lawn=(120, 160, 110), driveway=(150, 140, 130), house=(200, 120, 110),
               car=(190, 60, 60), streetlamp=(240, 200, 60), pole=(120, 90, 60), tree=(70, 130, 70), floor=(200, 160, 110),
               sofa=(150, 60, 70), table=(120, 90, 60), door=(90, 60, 40))
    for it in sorted(S.items, key=lambda i: i['kind'] not in GROUND_KINDS):
        b = it['box']
        if b[4] > zmax:
            continue
        a, c = P(b[0], b[4]), P(b[1], min(b[5], zmax))
        dm.rectangle([min(a[0], c[0]), min(a[1], c[1]), max(a[0], c[0]), max(a[1], c[1])],
                     fill=COL.get(it['kind'], (160, 140, 200)), outline=(23, 11, 8))
    cx, cy = P(cam.x, cam.z)
    fov = (SW / 2) / cam.f
    dm.polygon([(cx, cy), P(cam.x - fov * 30, cam.z + 30), P(cam.x + fov * 30, cam.z + 30)], outline=(23, 11, 8), width=3)
    dm.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(23, 11, 8))
    dm.text((20, 10), 'TOP-DOWN MAP (camera at bottom)', font=font, fill=(23, 11, 8))
    probs = check(S)
    T = Image.new('RGB', (W // 2 + 900, 60 + 30 * max(1, len(probs))), (40, 20, 14))
    dt = ImageDraw.Draw(T)
    dt.text((10, 10), 'make-sense check: %s' % ('OK' if not probs else '%d problem(s)' % len(probs)), font=font,
            fill=(140, 230, 140) if not probs else (255, 120, 100))
    for i, p in enumerate(probs):
        dt.text((10, 44 + 30 * i), '- ' + p, font=font, fill=(241, 226, 189))
    sheet = Image.new('RGB', (W // 2 + 900, H // 2 + T.height), (0, 0, 0))
    sheet.paste(view, (0, 0)); sheet.paste(M, (W // 2, 0)); sheet.paste(T, (0, H // 2))
    sheet.save(out_path)
    return probs
