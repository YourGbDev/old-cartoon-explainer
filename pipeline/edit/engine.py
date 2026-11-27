"""Shot renderer: parallax camera over cached set layers, rigged actors, wall shadows, finish, captions."""
import os, sys, math, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from kit.compose import draw_character, place_matrix, T, S, R, paste
from kit.finish import old_cartoon
from sets.loader import SetLayers

import config as CFG
OW, OH = CFG.OW, CFG.OH
FPS = CFG.FPS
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


def spring(dt, k=9.0, w=26.0):
    """damped overshoot after a snap; 0 before the change"""
    if dt < 0 or dt > 0.9:
        return 0.0
    return math.exp(-dt * k) * math.sin(dt * w)


def recoil(dt):
    """fast kick then slow settle (head back on shock, forward on anger)"""
    if dt < 0:
        return 0.0
    return (1 - math.exp(-dt * 30)) * (0.35 + 0.65 * math.exp(-dt * 3))


def beats(t0, t1, seq, every=0.55, jitter=0.25, seed=0):
    """brief: faces change every 0.3-0.8 s. Cycle seq from t0 to t1 with uneven spacing."""
    out, t, i = [], t0, 0
    r = np.random.default_rng(seed)
    while t < t1:
        out.append((t, seq[i % len(seq)]))
        t += every * (1 + r.uniform(-jitter, jitter)); i += 1
    return out


def line_lw(M, target=4.0, outline=4.6):
    """brief: ink stays 3-5 px at 1080 wide at any zoom -> raster line multiplier, quantised for caching"""
    s_eff = math.sqrt(abs(np.linalg.det(M[:2, :2])))
    want = target / (outline * max(s_eff, 1e-3))
    steps = (0.5, 0.62, 0.78, 1.0, 1.25, 1.55)
    return min(steps, key=lambda v: abs(math.log(v / want)))


def pick(sched, t, default):
    """sched: list of (t_start, value) sorted"""
    v = default
    for ts, val in sched:
        if t >= ts:
            v = val
    return v


class Actor:
    """A rigged character in a shot.
    ONE emotion per shot (head=...), changed only on a motivated word via heads=[(t, expr)], at most 1-2 times.
    The face stays alive inside that emotion: blinks, eye darts, a sweat drop on shock/fear.
    The body carries the shot: arms swing between poses (armsched), pump/wave loops, enter/move with a waddle,
    shock flings the hands, grief slumps the shoulders."""

    NO_DART = ('dead', 'blink', 'joy', 'laugh', 'tantrum')

    def __init__(self, C, x, y, s, flip=False, head='neutral', arms=('arm_l_down', 'arm_r_down'), heads=None,
                 armsched=None, hat=True, rot=0.0, bob=1.0, sway=1.0, shake=0.0, stamp=0.0, enter=None, move=None,
                 blink=True, shadow=None, only=None, seed=0, extra=None, anchor=None, scale_to=None,
                 pump=None, darts=True, sweat=None, view='front', turn=None, turns=None, walk=None, blur=0):
        self.C, self.x, self.y, self.s, self.flip = C, x, y, s, flip
        self.head, self.heads, self.arms, self.armsched = head, heads or [], arms, armsched or []
        self.hat, self.rot, self.bob, self.sway, self.shake, self.stamp = hat, rot, bob, sway, shake, stamp
        self.enter, self.move, self.blink, self.shadow, self.only = enter, move, blink, shadow, only
        self.seed, self.extra, self.scale_to = seed, extra, scale_to
        self.pump = pump or {}            # {'arm_r': (amp_rad, hz)} looping arm action (fist pump, wave, stir)
        self.darts, self.sweat = darts, sweat   # sweat: None = auto on shock/fear/awe, True/False to force
        self.view = view                   # 'front' | 'back' (over-the-shoulder, walking away)
        self.turn, self.turns = turn, turns or []   # three-quarter head: 'l' | 'r' | None, or a schedule
        self.walk = walk                   # None = walk while entering/moving; True = walk in place; False = never
        self.blur = blur                   # px: a near-camera foreground actor (over-the-shoulder) is out of focus
        self.anchor = anchor or ((550, 1850) if C.key == 'gren' else (450, 1440))
        r = np.random.default_rng(seed + 101)
        self._darts = []                   # (t_start, t_end, '~l'/'~r')
        t = r.uniform(0.2, 0.8)
        while t < 400:
            hold = r.uniform(0.35, 0.8)
            self._darts.append((t, t + hold, '~l' if r.random() < 0.5 else '~r'))
            t += hold + r.uniform(0.4, 1.0)

    # ---------- helpers
    @staticmethod
    def _last_change(sched, t):
        tc = None
        for ts, _ in sched:
            if ts <= t:
                tc = ts
        return tc

    def _dart(self, t):
        for a, b, k in self._darts:
            if a <= t < b:
                return k
            if a > t:
                break
        return ''

    def _variant(self, base, suffix):
        return head_variant(self.C, base, '', suffix)

    def walking(self, t, t0):
        if self.walk is not None:
            return bool(self.walk)
        if t0 is None:
            return False
        if self.enter and (t - t0) < self.enter[1]:
            return True
        if self.move:
            (_, _), d0, d1 = self.move
            return d0 <= (t - t0) < d1
        return False

    def mood(self, t):
        return pick(self.heads, t, self.head)

    # ---------- per-frame parts + local poses
    def parts(self, t, t0=None):
        mood = self.mood(t)
        hname = mood
        if self.blink and hname not in ('dead', 'blink', 'joy', 'laugh', 'tantrum') and blink_on(t, self.seed):
            hname = 'blink'
        pre = 'head_' if (self.hat or 'headnh_neutral' not in self.C.parts) else 'headnh_'
        if pre + hname not in self.C.parts:
            hname = 'neutral'
        head = pre + hname
        turn = pick(self.turns, t, self.turn)
        dart = self._dart(t) if (self.darts and hname not in self.NO_DART and self.view != 'back') else ''
        body = 'body'
        if self.view == 'back':
            head, body = back_parts(self.C, pre)
        elif turn or dart:
            head = head_variant(self.C, head, turn or '', dart)
        arms = pick(self.armsched, t, self.arms)
        walking = self.walking(t, t0)
        bodies = [body]
        if walking:
            legs = walk_parts(self.C, body)
            if legs:
                bodies = legs
        names = list(arms) + bodies + ['epaulettes', head]
        if self.only:
            names = [n for n in names if any(n.startswith(o) for o in self.only)]
        names = [n for n in names if n in self.C.parts]
        names.sort(key=lambda n: self.C.parts[n].z)

        ph = t * 2 * math.pi
        th = self._last_change(self.heads, t)
        ta = self._last_change(self.armsched, t)
        sh = spring(t - th) if th is not None else 0.0
        rc = recoil(t - th) if th is not None else 0.0
        fl = fling(t - th) if (th is not None and mood in ('shock', 'fear', 'awe')) else 0.0
        # arm in-betweens: the new arm starts at the old arm's direction and swings in with overshoot
        swing = {}
        if ta is not None and 0 <= t - ta < 0.6:
            old = pick(self.armsched, ta - 1e-4, self.arms)
            dt = t - ta
            for n in arms:
                side = n[:5]
                o = next((m for m in old if m[:5] == side), None)
                if o and o != n and o in self.C.parts and n in self.C.parts:
                    off = _wrap(arm_dir(self.C, o) - arm_dir(self.C, n))
                    swing[n] = off * math.exp(-dt * 11) * math.cos(dt * 15)
        out = []
        stride = (t - (t0 or 0)) * 2 * math.pi * 1.9
        for n in names:
            p = {}
            if n.endswith('^legL') or n.endswith('^legR'):
                p['ang'] = (0.34 if n.endswith('^legL') else -0.34) * math.sin(stride)
            if n.startswith('body') and '^leg' not in n:
                n_is_body = True
            else:
                n_is_body = False
            if n_is_body:
                p['sy'] = 1 + 0.008 * self.bob * math.sin(ph * 0.35 + self.seed) + 0.02 * sh
                p['sx'] = 1 - 0.004 * self.bob * math.sin(ph * 0.35 + self.seed) - 0.012 * sh
                if mood in ('shock', 'fear', 'awe'):
                    p['ang'] = -0.05 * rc
                elif mood in ('anger', 'tantrum'):
                    p['sy'] += 0.012 * math.sin(ph * 1.6)                  # chest heaving
                elif mood in ('grief', 'sad'):
                    p['sy'] -= 0.015                                       # shoulders drop
            if walking and (n_is_body or n.startswith('head') or n.startswith('arm') or n == 'epaulettes'):
                p['dy'] = p.get('dy', 0) - abs(math.sin(stride)) * 9        # body rises on each step
            if n.startswith('head'):
                p['ang'] = (0.025 * self.sway * math.sin(ph * 0.21 + self.seed)
                            + self.shake * 0.06 * math.sin(ph * 4.5) + 0.05 * sh)
                p['dy'] = p.get('dy', 0) - 6 * self.bob * math.sin(ph * 0.35 + self.seed) - abs(self.shake * 10 * math.sin(ph * 4.5))
                p['sy'] = 1 + 0.07 * sh
                p['sx'] = 1 - 0.045 * sh
                if mood in ('shock', 'fear', 'awe'):
                    p['dy'] -= 34 * rc
                    p['sx'] += 0.012 * math.sin(ph * 7) * (mood == 'fear')   # trembling
                elif mood in ('anger', 'tantrum'):
                    p['dy'] += 14 * rc
                elif mood == 'smug':
                    p['ang'] += -0.06
                    chuckle = math.sin(ph * 0.4 + self.seed) > 0.3
                    p['dy'] -= 4 + 3 * max(0.0, math.sin(ph * 2.6)) * chuckle
                elif mood in ('grief', 'sad'):
                    p['dy'] += 12
                    p['ang'] += 0.04
            if n.startswith('arm'):
                side = 1 if n.startswith('arm_r') else -1             # arm_r sits screen-left: + swings it outward
                a = 0.02 * self.bob * math.sin(ph * 0.3 + self.seed + len(n))
                a += swing.get(n, 0.0)
                if walking:
                    a += (0.22 if n.startswith('arm_r') else -0.22) * math.sin(stride)     # arms swing opposite the legs
                a += side * 0.55 * fl                                  # shock: hands fly off what they hold
                if mood in ('grief', 'sad'):
                    a -= side * 0.06
                for key, (amp, hz) in self.pump.items():
                    if n.startswith(key):
                        a += amp * math.sin(t * 2 * math.pi * hz)
                p['ang'] = a
            out.append((n, p))
        return out

    def matrix(self, t, t0):
        x, y, s = self.x, self.y, self.s
        rot = self.rot
        walking = False
        if self.move:
            (x1, y1), d0, d1 = self.move
            u = ease((t - t0 - d0) / max(d1 - d0, 1e-3))
            x, y = x + (x1 - x) * u, y + (y1 - y) * u
            walking = walking or (0 < u < 1)
        if self.enter:
            fx, dur = self.enter
            u = ease((t - t0) / dur)
            x = fx + (x - fx) * u
            walking = walking or u < 1
        if walking and not walk_parts(self.C, 'body' if self.view != 'back' else 'body^b'):
            st = (t - t0) * 2 * math.pi * 1.9                # long dress: a glide, the skirt sways with each step
            y -= abs(math.sin(st)) * 7
            rot += 0.022 * math.sin(st)
        elif walking:
            rot += 0.015 * math.sin((t - t0) * 2 * math.pi * 1.9)
        if self.scale_to:
            s1, d0, d1 = self.scale_to
            u = ease((t - t0 - d0) / max(d1 - d0, 1e-3))
            s = s + (s1 - s) * u
        if self.stamp:
            y -= abs(math.sin(t * 2 * math.pi * 2.2)) * 26 * self.stamp
        if self.shake:
            y -= abs(math.sin(t * 2 * math.pi * 2.2)) * 8 * self.shake
        return place_matrix(self.anchor, x, y, s, self.flip, rot)

    def feet(self, layer, t, M, t0):
        """long-dress walk: shoes peek out from under the hem in turn"""
        if not self.walking(t, t0) or walk_parts(self.C, 'body') or 'body' not in self.C.parts:
            return
        img, ox, oy = self.C.image('body')
        a = np.asarray(img.getchannel('A')) > 60
        ys, xs = np.nonzero(a)
        if not len(ys):
            return
        hem_y = (oy + ys.max()) / self.C.scale
        row = xs[ys > ys.max() - 6]
        cx = (ox + row.mean()) / self.C.scale
        st = (t - t0) * 2 * math.pi * 1.9
        k = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        dr = ImageDraw.Draw(layer)
        for side, ph in ((-1, 0.0), (1, math.pi)):
            fwd = max(0.0, math.sin(st + ph))                 # this foot is stepping forward
            fx = cx + side * 55
            fy = hem_y + 10 + 30 * fwd
            q = M @ np.array([fx, fy, 1.0])
            rx, ry = 56 * k, (22 + 8 * fwd) * k
            dr.ellipse([q[0] - rx, q[1] - ry, q[0] + rx, q[1] + ry], fill=(34, 21, 15, 255), outline=(23, 11, 8, 255),
                       width=max(2, int(4 * k)))

    def drops(self, layer, t, M, t0):
        """sweat drop sliding down the temple while in shock / fear / awe"""
        mood = self.mood(t)
        want = self.sweat if self.sweat is not None else mood in ('shock', 'fear', 'awe')
        if not want:
            return
        th = self._last_change(self.heads, t)
        start = th if th is not None else t0
        dt = t - start - 0.35
        if dt < 0:
            return
        pre = 'head_' if (self.hat or 'headnh_neutral' not in self.C.parts) else 'headnh_'
        hn = pre + (mood if pre + mood in self.C.parts else 'neutral')
        img, ox, oy = self.C.image(hn)
        sc = self.C.scale
        hx = (ox + img.width * 0.74) / sc
        hy = (oy + img.height * 0.42) / sc
        u = (dt % 1.4) / 1.4
        y = hy + 70 * u * u
        q = M @ np.array([hx, y, 1.0])
        k = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        r = 9 * k
        a = int(255 * min(1, (1 - u) * 3))
        dr = ImageDraw.Draw(layer)
        pts = [(q[0], q[1] - r * 2.2), (q[0] + r, q[1]), (q[0], q[1] + r), (q[0] - r, q[1])]
        dr.polygon(pts, fill=(214, 233, 246, a), outline=(23, 11, 8, a), width=max(2, int(3 * k)))


def keystone(frame, k):
    """camera tilt as a flat keystone: k > 0 low angle (verticals converge upward, the subject looms),
    k < 0 high angle (verticals converge downward, the subject shrinks). |k| ~ 0.08-0.2."""
    W, H = frame.size
    b = abs(k) * W * 0.5
    if k > 0:   # source quad: top edge full width, bottom edge narrower -> bottom magnified
        quad = (0, 0, b, H, W - b, H, W, 0)
    else:
        quad = (b, 0, 0, H, W, H, W - b, 0)
    return frame.transform((W, H), Image.QUAD, quad, resample=Image.BICUBIC)


def head_variant(C, base, turn, dart):
    """head drawn with a three-quarter turn ('l'/'r') and/or eye dart ('~l'/'~r'): same drawing fn, globals set"""
    name = base + (('^' + turn) if turn else '') + dart
    if name not in C.parts and base in C.parts:
        import kit.face as KF
        src = C.parts[base]
        tv = {'r': 0.9, 'l': -0.9, 'pr': 1.6, 'pl': -1.6}.get(turn, 0.0)   # 'pr'/'pl' = profile
        lv = {'~l': -0.55, '~r': 0.55}.get(dart, 0.0)

        def fn(d, f=src.fn, tv=tv, lv=lv):
            KF.TURN[0], KF.LOOK_SHIFT[0] = tv, lv + tv * 0.5
            try:
                f(d)
            finally:
                KF.TURN[0], KF.LOOK_SHIFT[0] = 0.0, 0.0
        C.add(name, fn, src.pivot, src.z)
    return name if name in C.parts else base


def back_parts(C, pre='head_'):
    """register head^b / body^b (built from the neutral head and the body) and return their names"""
    from kit import views as V
    hb, bb = pre + 'back', 'body^b'
    src = pre + 'neutral' if pre + 'neutral' in C.parts else 'head_neutral'
    if hb not in C.parts:
        C.add(hb, None, C.parts[src].pivot, C.parts[src].z, derive=(src, V.back_head(C.key)))
    if bb not in C.parts and 'body' in C.parts:
        C.add(bb, None, C.parts['body'].pivot, C.parts['body'].z, derive=('body', V.back_body()))
    return hb, bb


_walk = {}


def walk_parts(C, body='body'):
    """split `body` at the hips once; returns [legL, legR, upper] part names, or None if the legs never separate"""
    key = (C.key, body)
    if key not in _walk:
        from kit import views as V
        if body not in C.parts:
            _walk[key] = None
            return None
        img, ox, oy = C.image(body)
        hips = V.find_hips(img, ox, oy, C.scale)
        if hips is None:
            _walk[key] = None
        else:
            hy, lx, rx, sx = hips
            z = C.parts[body].z
            C.add(body + '^legL', None, (lx, hy), z - 0.4, derive=(body, V.split_part('legL', hips, C.scale)))
            C.add(body + '^legR', None, (rx, hy), z - 0.4, derive=(body, V.split_part('legR', hips, C.scale)))
            C.add(body + '^up', None, C.parts[body].pivot, z, derive=(body, V.split_part('up', hips, C.scale)))
            _walk[key] = [body + '^legL', body + '^legR', body + '^up']
    return _walk[key]


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


_arm_dirs = {}


def arm_dir(C, name):
    """direction from the arm's shoulder pivot to its ink mass (char space); used for in-between swings"""
    key = (C.key, name)
    if key not in _arm_dirs:
        img, ox, oy = C.image(name)
        a = np.asarray(img.getchannel('A')).astype(np.float32)
        ys, xs = np.nonzero(a > 40)
        if len(xs) == 0:
            _arm_dirs[key] = 0.0
        else:
            cx = (ox + xs.mean()) / C.scale; cy = (oy + ys.mean()) / C.scale
            px, py = C.parts[name].pivot
            _arm_dirs[key] = math.atan2(cy - py, cx - px)
    return _arm_dirs[key]


def fling(dt):
    """arms thrown out on a shock, then drifting back"""
    if dt < 0:
        return 0.0
    return (1 - math.exp(-dt * 25)) * math.exp(-dt * 2.2)


class Shot:
    def __init__(self, t0, t1, set_name=None, cam0=(1000, 1500, 1500), cam1=None, actors=(), tint=None,
                 under=None, over=None, bg=None, handheld=0.35, punch=None, cam_depth=0.88, kind='medium',
                 life=None, blur=None, whip=None, rim=None, haze=None, angle=0.0):
        self.t0, self.t1, self.set, self.cam0, self.cam1 = t0, t1, set_name, cam0, cam1 or cam0
        self.actors, self.tint, self.under, self.over, self.bg = list(actors), tint, under, over, bg
        self.handheld, self.punch, self.cam_depth = handheld, punch, cam_depth
        self.kind = kind          # close / medium / wide / insert / reaction  (shot-rhythm check)
        self.life = life or []    # background life: fn(frame, t, M) drawn behind the actors
        self.blur = blur          # px blur on the set behind the action; None = automatic for close-ups
        self.whip = whip          # transition INTO this shot: 'blur' or 'zoom' (None = auto)
        self.rim = rim            # None = the set's default rim light (edit/light.RIM), False = off
        self.haze = haze          # None = the set's default haze (edit/light.HAZE), False = off
        self.angle = angle        # camera tilt: >0 low angle (looking up), <0 high angle (looking down)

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
        # brief: clamp the camera so it never shows past the edge of a set
        if self.bg is not None:
            bg = self.bg() if callable(self.bg) else self.bg
            W, H = bg.size
        else:
            W, H = WORLD_W, WORLD_H
        vw = min(vw, W, H * OW / OH)
        vh = vw * OH / OW
        cx = min(max(cx, vw / 2), W - vw / 2)
        cy = min(max(cy, vh / 2), H - vh / 2)
        return cx, cy, vw


def layout(shot, t):
    """screen rects (x0, y0, x1, y1) of every face and hand in the frame at time t"""
    from kit.compose import pose_matrix, part_matrix
    cam = shot.cam(t)
    if shot.bg is not None:
        cx, cy, vw = cam
        mid_M = T(OW / 2, OH / 2) @ S(OW / vw) @ T(-cx, -cy)
    else:
        mid_M = cam_matrix(cam, shot.cam_depth)
    rects = []
    for A in shot.actors:
        M = mid_M @ A.matrix(t, shot.t0)
        for n, p in A.parts(t, shot.t0):
            if not (n.startswith('head') or n.startswith('arm')) or n in HIDDEN_HANDS:
                continue
            img, ox, oy = A.C.image(n)
            piv = A.C.parts[n].pivot
            Mf = M @ pose_matrix(piv, p.get('ang', 0), p.get('dx', 0), p.get('dy', 0), p.get('sx', 1), p.get('sy', 1)) \
                @ part_matrix((ox, oy), A.C.scale)
            w, h = img.size
            C = Mf @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], float)
            if n.startswith('head'):
                rects.append((C[0].min(), C[1].min(), C[0].max(), C[1].max()))
            else:                    # the hand: the box corner farthest from the shoulder
                pv = M @ np.array([piv[0], piv[1], 1.0])
                d = (C[0] - pv[0]) ** 2 + (C[1] - pv[1]) ** 2
                k = int(np.argmax(d))
                rr = 75 * math.sqrt(abs(np.linalg.det(M[:2, :2])))
                hx = C[0, k] * 0.8 + pv[0] * 0.2; hy = C[1, k] * 0.8 + pv[1] * 0.2
                rects.append((hx - rr, hy - rr, hx + rr, hy + rr))
    return rects


HIDDEN_HANDS = {'arm_r_waist'}      # arm poses whose hand is out of sight (tucked in a waistcoat, behind the back)
CAPTION_YS = (1450, 1590, 1310, 1720, 1800, 1180)


def caption_y(shot, t, text):
    """brief: keep captions clear of faces and hands. Pick the first lane that doesn't overlap any."""
    w = font(CFG.CAPTION_SIZE).getlength(text) + 30
    rects = layout(shot, t)
    best, best_ov = CAPTION_YS[0], None
    for y in CAPTION_YS:
        box = (OW / 2 - w / 2, y - 58, OW / 2 + w / 2, y + 58)
        ov = sum(max(0, min(box[2], r[2]) - max(box[0], r[0])) * max(0, min(box[3], r[3]) - max(box[1], r[1]))
                 for r in rects)
        if ov <= 0.04 * (box[2] - box[0]) * (box[3] - box[1]):    # a sliver of bounding-box padding is fine
            return y, 0
        if best_ov is None or ov < best_ov:
            best, best_ov = y, ov
    return best, best_ov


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
    posed = [(A, A.parts(t, shot.t0), mid_M @ A.matrix(t, shot.t0)) for A in shot.actors if not A.blur]
    near = [(A, A.parts(t, shot.t0), mid_M @ A.matrix(t, shot.t0)) for A in shot.actors if A.blur]

    def draw_actors():
        for A, parts, M in posed:
            draw_character(act_layer, A.C, parts, M, lw=line_lw(M))
            A.feet(act_layer, t, M, shot.t0)
            A.drops(act_layer, t, M, shot.t0)
            if A.extra:
                A.extra(act_layer, t, M)

    # brief: behind a close-up, throw the set out of focus
    blur = shot.blur
    if blur is None:
        vw = cam[2]
        blur = 0 if vw >= 1150 else (4 if vw >= 900 else 7)
    for k in layers:
        if k == 'fg':
            break
        img = L.blurred(k, blur) if blur else L.img[k]
        from edit import light as LT
        hz = LT.HAZE.get(shot.set) if shot.haze is None else shot.haze
        img = LT.hazed(img, L.depth[k], hz, (shot.set, k, blur))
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
    for fn in shot.life:
        fn(frame, t, mid_M)
    if shot.under:
        shot.under(frame, t, mid_M)
    draw_actors()
    if shot.tint is not None:
        a = np.asarray(act_layer).astype(np.float32)
        a[..., :3] *= np.array(shot.tint, np.float32)
        act_layer = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    from edit import light as LT
    rim = LT.RIM.get(shot.set) if shot.rim is None else shot.rim
    act_layer = LT.rim_light(act_layer, rim)
    frame.alpha_composite(act_layer)
    if 'fg' in layers:
        fg = L.blurred('fg', int(blur * 1.6)) if blur else L.img['fg']
        paste(frame, fg, cam_matrix(cam, L.depth['fg']))
    # near-camera actors (over-the-shoulder): drawn last, out of focus, same tint
    for A, parts, M in near:
        lay = Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
        draw_character(lay, A.C, parts, M, lw=line_lw(M))
        if shot.tint is not None:
            a_ = np.asarray(lay).astype(np.float32); a_[..., :3] *= np.array(shot.tint, np.float32)
            lay = Image.fromarray(np.clip(a_, 0, 255).astype(np.uint8))
        frame.alpha_composite(lay.filter(ImageFilter.GaussianBlur(A.blur)))
    if shot.over:
        shot.over(frame, t, mid_M)
    if shot.angle:
        frame = keystone(frame, shot.angle)
    return frame


# ---------------------------------------------------------------- captions
FONT = CFG.font_path()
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
    """brief: each chunk arrives dim for 3 frames, then goes full"""
    d = ImageDraw.Draw(im)
    dim = age < 3 / FPS
    fill = tuple(c // 2 for c in CFG.CAPTION_FILL) if dim else CFG.CAPTION_FILL
    stroke = tuple(c // 2 for c in CFG.CAPTION_STROKE) if dim else CFG.CAPTION_STROKE
    d.text((OW / 2, y), text, font=font(CFG.CAPTION_SIZE), fill=fill, anchor='mm', stroke_width=CFG.CAPTION_STROKE_W,
           stroke_fill=stroke)


def draw_callout(im, text, age, y=520, size=210, color=(255, 226, 26)):
    d = ImageDraw.Draw(im)
    pop = 1 + 0.35 * math.exp(-age * 16)
    f = font(int(size * pop))
    d.text((OW / 2, y), text, font=f, fill=color, anchor='mm', stroke_width=int(14 * pop), stroke_fill=(38, 14, 8))
