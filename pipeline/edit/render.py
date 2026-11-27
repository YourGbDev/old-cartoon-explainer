"""Render an episode (or a test cut). Pick the shot module with env SHOTS (default: edit/shots.py).
  python edit/render.py preview            one frame per shot -> out/<name>_preview.png
  python edit/render.py frame 12.3         one full-size frame -> out/edit_frame.png
  python edit/render.py check              brief checker (pace, rhythm, reactions, inserts, whips)
  python edit/render.py full [workers]     all frames, parallel chunks, VO + SFX mix, master + upload copy
"""
import os, sys, math, subprocess, time, importlib
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from multiprocessing import Pool
import numpy as np
from PIL import Image
from kit.finish import old_cartoon
from edit.engine import render_shot_frame, draw_caption, caption_y, layout, OW, OH, FPS
from edit import sfx as SFX

SH = importlib.import_module('edit.' + os.environ.get('SHOTS', 'shots'))
ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'out')
NAME = getattr(SH, 'NAME', 'episode')
CHUNKS = os.path.join(ROOT, 'cache', 'chunks_' + NAME)
WHIP = 3          # frames each side of a cut -> 6-frame whip (brief: 4 to 6 frames, no hard cuts)
_state = {}


def state():
    if not _state:
        _state['shots'] = SH.build()
        _state['caps'] = SH.captions()
    return _state


def shot_at(t):
    shots = state()['shots']
    for i, s in enumerate(shots):
        if s.t0 <= t < s.t1:
            return i, s
    return len(shots) - 1, shots[-1]


def whip_kind(i):
    shots = state()['shots']
    if shots[i].whip:
        return shots[i].whip
    return 'zoom' if (i > 0 and shots[i - 1].set == shots[i].set) else 'blur'


def motion_blur(im, L, shift, steps=None):
    steps = steps or max(10, int(L / 10))           # ~10 px between copies so the smear reads as a streak, not ghosts
    a = np.asarray(im).astype(np.float32)
    acc = np.zeros_like(a)
    for k in range(steps):
        acc += np.roll(a, int(shift + L * k / (steps - 1) - L / 2), axis=1)
    return Image.fromarray((acc / steps).astype(np.uint8))


def zoom_blur(im, amount, steps=16):
    acc = np.zeros((OH, OW, 3), np.float32)
    for k in range(steps):
        z = 1 + amount * k / (steps - 1)
        w, h = int(OW * z), int(OH * z)
        r = im.resize((w, h), Image.BILINEAR).crop(((w - OW) // 2, (h - OH) // 2, (w - OW) // 2 + OW, (h - OH) // 2 + OH))
        acc += np.asarray(r).astype(np.float32)
    return Image.fromarray((acc / steps).astype(np.uint8))


def frame_at(t):
    st = state()
    i, shot = shot_at(t)
    im = render_shot_frame(shot, t).convert('RGB')
    # whip across the cut: outgoing frames smear away, incoming frames smear in
    shots = st['shots']
    for j in (i, i + 1):
        if 0 < j < len(shots):
            b = shots[j].t0
            d = t - b
            if -WHIP / FPS <= d < WHIP / FPS:
                u = 1 - abs(d + 0.5 / FPS) / (WHIP / FPS)
                u = max(0.0, min(1.0, u)) ** 0.8
                if whip_kind(j) == 'zoom':
                    im = zoom_blur(im, 0.35 * u)
                else:
                    sgn = -1 if d < 0 else 1
                    im = motion_blur(im, 420 * u, sgn * 240 * u * (1 if d < 0 else -1))
    im = old_cartoon(im, t, seed=7)
    for k, (s, e, txt) in enumerate(st['caps']):
        if s <= t < e:
            draw_caption(im, txt, t - s, cap_lane(k))
            break
    return im


def cap_lane(k):
    """one caption lane per chunk (no jumping mid-chunk), chosen clear of faces and hands at the chunk's middle"""
    st = state()
    lanes = st.setdefault('lanes', {})
    if k not in lanes:
        s, e, txt = st['caps'][k]
        tm = (s + e) / 2
        lanes[k] = caption_y(shot_at(tm)[1], tm, txt)[0]
    return lanes[k]


def preview():
    ims = []
    for s in state()['shots']:
        ims.append(frame_at(s.t0 + (s.t1 - s.t0) * 0.6).resize((270, 480), Image.LANCZOS))
    cols = min(9, len(ims)); rows = math.ceil(len(ims) / cols)
    sheet = Image.new('RGB', (cols * 276, rows * 486), (0, 0, 0))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 276, (i // cols) * 486))
    fp = os.path.join(OUT, '%s_preview.png' % NAME)
    sheet.save(fp); print('saved', fp)


def check():
    """brief checker: prints a report and returns the number of problems"""
    shots = state()['shots']; dur = SH.DURATION
    lens = [s.t1 - s.t0 for s in shots]
    probs = []
    avg = dur / len(shots)
    print('shots %d, average %.2fs (brief ~2.3s), longest %.2fs' % (len(shots), avg, max(lens)))
    if avg > 2.6:
        probs.append('average shot %.2fs is slower than ~2.3s' % avg)
    for s, L in zip(shots, lens):
        travel = abs(s.cam1[2] - s.cam0[2]) / s.cam0[2]
        if L > 4.0 and not s.punch and travel < 0.25:
            probs.append('shot at %.2fs holds %.2fs with no punch-in or big camera move' % (s.t0, L))
        if s.cam0 == s.cam1 and not s.punch and not s.handheld:
            probs.append('shot at %.2fs has a still camera' % s.t0)
    react = sum(1 for s in shots if s.kind == 'reaction' or len(s.actors) >= 2)
    print('reaction / two-character shots: %d of %d (brief: at least 25%%)' % (react, len(shots)))
    if react < 0.25 * len(shots):
        probs.append('too few reaction shots')
    inserts = sum(1 for s in shots if s.kind == 'insert')
    print('prop inserts: %d' % inserts)
    if inserts == 0:
        probs.append('no prop inserts')
    for a, b in zip(shots, shots[1:]):
        if a.kind == b.kind and a.set == b.set:
            probs.append('same framing twice in a row at %.2fs (%s)' % (b.t0, b.kind))
    # one emotion per shot (reference): the face lives through blinks/darts/sweat, the emotion changes rarely
    for s_ in shots:
        dur_ = s_.t1 - s_.t0
        for A in s_.actors:
            ch = [t for t, _ in A.heads if s_.t0 < t < s_.t1]
            if len(ch) > max(1, int(dur_ / 1.5)):
                probs.append('shot at %.2fs: %s switches emotion %d times (keep one, change on a motivated word)'
                             % (s_.t0, A.C.key, len(ch)))
    # every shot needs a body action (brief: subject, expression, ACTION, camera move)
    for s_ in shots:
        acting = False
        for A in s_.actors:
            if A.enter or A.move or A.scale_to or A.pump or A.stamp or A.shake or A.extra:
                acting = True
            if any(s_.t0 <= t < s_.t1 for t, _ in A.armsched):
                acting = True
            if any(s_.t0 < t < s_.t1 for t, _ in A.heads):
                acting = True          # a motivated reaction counts as an action
            if A.head == 'dead':
                acting = True          # a corpse is excused; the camera and the room carry the shot
        if s_.actors and not acting:
            probs.append('shot at %.2fs has no body action' % s_.t0)
    # captions clear of faces and hands
    from edit.engine import caption_y
    for (cs, ce, txt) in state()['caps']:
        tm = (cs + ce) / 2
        y, ov = caption_y(shot_at(tm)[1], tm, txt)
        if ov:
            probs.append('caption "%s" at %.2fs overlaps a face or hand in every lane' % (txt, cs))
    ev = SH.events() if hasattr(SH, 'events') else []
    n_sfx = len(ev) + len(shots) - 1
    print('sound effects: %d (%.1f per 10s; brief ~8)' % (n_sfx, n_sfx / dur * 10))
    for p in probs:
        print('  - ' + p)
    print('OK' if not probs else '%d problem(s)' % len(probs))
    return len(probs)


def worker(args):
    k, f0, f1 = args
    fp = os.path.join(CHUNKS, 'c%03d.mp4' % k)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (OW, OH), '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(__import__('config').CRF_MASTER), '-pix_fmt', 'yuv420p', fp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame_at(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    return fp


def soundtrack():
    shots = state()['shots']
    import config as CFG
    vo_path = getattr(SH, 'VO', CFG.VO)
    vo = SFX.load_audio(vo_path, getattr(SH, 'VO_START', 0.0), SH.DURATION)
    events = [(s.t0, 'whoosh') for s in shots[1:]] + (SH.events() if hasattr(SH, 'events') else [])
    pack = getattr(SH, 'SFX_PACK', None)
    mixdown = SFX.mix(vo, events, SH.DURATION, pack)
    wav = os.path.join(ROOT, 'cache', NAME + '_mix.wav')
    SFX.write_wav(wav, mixdown)
    return wav


def full(workers=7):
    os.makedirs(CHUNKS, exist_ok=True)
    n = int(round(SH.DURATION * FPS))
    per = max(1, math.ceil(n / (workers * 3)))
    jobs = [(k, f0, min(f0 + per, n)) for k, f0 in enumerate(range(0, n, per))]
    t = time.time()
    with Pool(workers) as pool:
        files = pool.map(worker, jobs, chunksize=1)
    lst = os.path.join(CHUNKS, 'list.txt')
    open(lst, 'w').write(''.join("file '%s'\n" % os.path.abspath(f).replace('\\', '/') for f in files))
    wav = soundtrack()
    final = os.path.join(OUT, getattr(SH, 'TITLE', NAME) + '.mp4')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav,
                           '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % SH.DURATION,
                           '-movflags', '+faststart', final])
    small = final.replace('.mp4', '_upload.mp4')     # film grain makes the master huge; this is the one to post
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', final, '-c:v', 'libx264', '-preset', 'slow', '-crf', str(__import__('config').CRF_UPLOAD),
                           '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', small])
    print('done', final, small, '%.0fs' % (time.time() - t))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    if mode == 'preview':
        preview()
    elif mode == 'frame':
        frame_at(float(sys.argv[2])).save(os.path.join(OUT, 'edit_frame.png'))
    elif mode == 'check':
        check()
    else:
        full(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
