"""Shot renderer: parallax camera over cached set layers, rigged actors, wall shadows, finish, captions."""
import os, sys, math, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from kit.compose import draw_character, place_matrix, T, S, R, paste
from kit.finish import old_cartoon
from sets.loader import SetLayers

OW, OH = 1080, 1920
FPS = 24
WORLD_W, WORLD_H = 2000, 3000          # set layer pixel space
C0 = np.array([WORLD_W / 2, WORLD_H / 2])
_sets = {}


def get_set(name):
    if name not in _sets:
        _sets[name] = SetLayers(name)
    return _sets[name]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def cam_matrix(cam, depth):
    """cam=(cx, cy, vw) in world px. Parallax: far layers move/zoom less."""
    cx, cy, vw = cam
    s_full = OW / vw
    s0 = OW / 1600.0
    s = s0 * (s_full / s0) ** depth
    c = C0 + (np.array([cx, cy]) - C0) * depth
    return T(OW / 2, OH / 2) @ S(s) @ T(-c[0], -c[1])


def blink_on(t, seed):
    """blink ~every 3.2s, 3 frames long"""
    period = 3.2 + (seed % 7) * 0.23
    ph = (t + seed * 0.37) % period
    return ph < 0.12


def pick(sched, t, default):
    """sched: list of (t_start, value) sorted"""
    v = default
    for ts, val in sched:
        if t >= ts:
            v = val
    return v


class Actor:
    def __init__(self, C, x, y, s, flip=False, head='neutral', arms=('arm_l_down', 'arm_r_down'), heads=None,
                 armsched=None, hat=True, rot=0.0, bob=1.0, sway=1.0, shake=0.0, stamp=0.0, enter=None, move=None,
                 blink=True, shadow=None, only=None, seed=0, extra=None, anchor=None, scale_to=None):
        self.C, self.x, self.y, self.s, self.flip = C, x, y, s, flip
        self.head, self.heads, self.arms, self.armsched = head, heads or [], arms, armsched or []
        self.hat, self.rot, self.bob, self.sway, self.shake, self.stamp = hat, rot, bob, sway, shake, stamp
        self.enter, self.move, self.blink, self.shadow, self.only = enter, move, blink, shadow, only
        self.seed, self.extra, self.scale_to = seed, extra, scale_to
        self.anchor = anchor or ((550, 1850) if C.key == 'gren' else (450, 1440))

    def parts(self, t):
        hname = pick(self.heads, t, self.head)
        if self.blink and hname not in ('dead', 'blink', 'joy', 'laugh', 'tantrum') and blink_on(t, self.seed):
            hname = 'blink'
        pre = 'head_' if (self.hat or 'headnh_neutral' not in self.C.parts) else 'headnh_'
        if pre + hname not in self.C.parts:
            hname = 'neutral'
        arms = pick(self.armsched, t, self.arms)
        names = list(arms) + ['body', 'epaulettes', pre + hname]
        if self.only:
            names = [n for n in names if any(n.startswith(o) for o in self.only)]
        names = [n for n in names if n in self.C.parts]
        names.sort(key=lambda n: self.C.parts[n].z)
        ph = t * 2 * math.pi
        out = []
        for n in names:
            p = {}
            if n == 'body':
                p['sy'] = 1 + 0.008 * self.bob * math.sin(ph * 0.35 + self.seed)
                p['sx'] = 1 - 0.004 * self.bob * math.sin(ph * 0.35 + self.seed)
            if n.startswith('head'):
                p['ang'] = 0.025 * self.sway * math.sin(ph * 0.21 + self.seed) + self.shake * 0.06 * math.sin(ph * 4.5)
                p['dy'] = -6 * self.bob * math.sin(ph * 0.35 + self.seed) - abs(self.shake * 10 * math.sin(ph * 4.5))
            if n.startswith('arm'):
                p['ang'] = 0.02 * self.bob * math.sin(ph * 0.3 + self.seed + len(n))
            out.append((n, p))
        return out

    def matrix(self, t, t0):
        x, y, s = self.x, self.y, self.s
        if self.move:
            (x1, y1), d0, d1 = self.move
            u = ease((t - t0 - d0) / max(d1 - d0, 1e-3))
            x, y = x + (x1 - x) * u, y + (y1 - y) * u
        if self.enter:
            fx, dur = self.enter
            u = ease((t - t0) / dur)
            x = fx + (x - fx) * u
            # walk bounce while entering
            if u < 1:
                y -= abs(math.sin((t - t0) * 9)) * 18
        if self.scale_to:
            s1, d0, d1 = self.scale_to
            u = ease((t - t0 - d0) / max(d1 - d0, 1e-3))
            s = s + (s1 - s) * u
        if self.stamp:
            y -= abs(math.sin(t * 2 * math.pi * 2.2)) * 26 * self.stamp
        if self.shake:
            y -= abs(math.sin(t * 2 * math.pi * 2.2)) * 8 * self.shake
        return place_matrix(self.anchor, x, y, s, self.flip, self.rot)


class Shot:
    def __init__(self, t0, t1, set_name=None, cam0=(1000, 1500, 1500), cam1=None, actors=(), tint=None,
                 under=None, over=None, bg=None, handheld=0.0, punch=None, cam_depth=0.88):
        self.t0, self.t1, self.set, self.cam0, self.cam1 = t0, t1, set_name, cam0, cam1 or cam0
        self.actors, self.tint, self.under, self.over, self.bg = list(actors), tint, under, over, bg
        self.handheld, self.punch, self.cam_depth = handheld, punch, cam_depth

    def cam(self, t):
        u = ease((t - self.t0) / max(self.t1 - self.t0, 1e-3))
        cx, cy, vw = lerp(self.cam0, self.cam1, u)
        if self.punch:            # snap zoom at time tp
            tp, k = self.punch
            if t >= tp:
                vw *= 1 - k * (1 - math.exp(-(t - tp) * 14))
        if self.handheld:
            cx += self.handheld * (math.sin(t * 1.3) * 6 + math.sin(t * 2.9) * 3)
            cy += self.handheld * (math.cos(t * 1.1) * 5 + math.sin(t * 2.3) * 3)
        return cx, cy, vw


def silhouette(frame, A, parts, M, sh, floor_y):
    dx, dy, shear, sy, op = sh
    tmp = Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
    draw_character(tmp, A.C, parts, M)
    a = tmp.getchannel('A').point(lambda v: 255 if v > 90 else 0)
    fy = floor_y
    inv = (1, shear / sy, -dx - shear * (fy + dy) / sy, 0, 1 / sy, fy - fy / sy - dy / sy)
    m = a.transform((OW, OH), Image.AFFINE, inv, resample=Image.BILINEAR)
    layer = Image.new('RGBA', (OW, OH), (20, 18, 52, 0))
    layer.putalpha(m.point(lambda v: int(v * op)))
    frame.alpha_composite(layer)


def render_shot_frame(shot, t):
    frame = Image.new('RGBA', (OW, OH), (0, 0, 0, 255))
    cam = shot.cam(t)
    if shot.bg is not None:
        bg = shot.bg() if callable(shot.bg) else shot.bg
        cx, cy, vw = cam
        s = OW / vw
        M = T(OW / 2, OH / 2) @ S(s) @ T(-cx, -cy)
        paste(frame, bg, M)
        mid_M = M
        layers = []
    else:
        L = get_set(shot.set)
        layers = L.layers()
        mid_M = cam_matrix(cam, shot.cam_depth)
    act_layer = Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
    posed = [(A, A.parts(t), mid_M @ A.matrix(t, shot.t0)) for A in shot.actors]

    def draw_actors():
        for A, parts, M in posed:
            draw_character(act_layer, A.C, parts, M)
            if A.extra:
                A.extra(act_layer, t, M)

    for k in layers:
        if k == 'fg':
            break
        img = L.img[k]
        M = cam_matrix(cam, L.depth[k]) @ S(1)
        paste(frame, img, M)
        if k in ('back', 'frame') and (k == 'frame' or 'frame' not in layers):
            for A, parts, M2 in posed:          # thrown wall shadows land on the back wall
                if A.shadow:
                    feet = M2 @ np.array([A.anchor[0], A.anchor[1], 1.0])
                    silhouette(frame, A, parts, M2, A.shadow, feet[1])
    if shot.bg is not None:
        for A, parts, M2 in posed:
            if A.shadow:
                feet = M2 @ np.array([A.anchor[0], A.anchor[1], 1.0])
                silhouette(frame, A, parts, M2, A.shadow, feet[1])
    if shot.under:
        shot.under(frame, t, mid_M)
    draw_actors()
    if shot.tint is not None:
        a = np.asarray(act_layer).astype(np.float32)
        a[..., :3] *= np.array(shot.tint, np.float32)
        act_layer = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    frame.alpha_composite(act_layer)
    if 'fg' in layers:
        paste(frame, L.img['fg'], cam_matrix(cam, L.depth['fg']))
    if shot.over:
        shot.over(frame, t, mid_M)
    return frame


# ---------------------------------------------------------------- captions
FONT = 'C:/Windows/Fonts/ARLRDBD.TTF'
_fonts = {}


def font(sz):
    if sz not in _fonts:
        _fonts[sz] = ImageFont.truetype(FONT, sz)
    return _fonts[sz]


def caption_chunks(words, fixes):
    chunks, cur = [], []
    for i, w in enumerate(words):
        txt = fixes.get(i, w['w'])
        if txt == '':
            continue
        cur.append(dict(w=txt, s=w['s'], e=w['e']))
        end_punct = txt[-1] in '.,?!'
        if len(cur) >= 3 or end_punct or len(' '.join(c['w'] for c in cur)) > 16:
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        s = c[0]['s']
        e = c[-1]['e'] + 0.25
        if i + 1 < len(chunks):
            e = min(max(e, c[-1]['e']), chunks[i + 1][0]['s'])
        out.append((s, e, ' '.join(x['w'] for x in c)))
    return out


def draw_caption(im, text, age, y=1450):
    d = ImageDraw.Draw(im)
    pop = 1 + 0.18 * math.exp(-age * 22)
    f = font(int(94 * pop))
    d.text((OW / 2, y), text, font=f, fill=(255, 226, 26), anchor='mm', stroke_width=int(9 * pop),
           stroke_fill=(38, 14, 8))


def draw_callout(im, text, age, y=520, size=210, color=(255, 226, 26)):
    d = ImageDraw.Draw(im)
    pop = 1 + 0.35 * math.exp(-age * 16)
    f = font(int(size * pop))
    d.text((OW / 2, y), text, font=f, fill=color, anchor='mm', stroke_width=int(14 * pop), stroke_fill=(38, 14, 8))
