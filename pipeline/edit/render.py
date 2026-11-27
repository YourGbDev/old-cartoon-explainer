"""Render: `python edit/render.py preview` (one frame per shot -> out/edit_preview.png)
          `python edit/render.py frame 12.3` (one full-size frame -> out/edit_frame.png)
          `python edit/render.py full [workers]` (all frames, parallel chunks, mux with VO, plus an upload-size copy)"""
import os, sys, math, subprocess, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from multiprocessing import Pool
from PIL import Image
from kit.finish import old_cartoon
from edit.engine import render_shot_frame, draw_caption, OW, OH, FPS
from edit import shots as SH

ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'out')
CHUNKS = os.path.join(ROOT, 'cache', 'chunks')
_state = {}


def state():
    if not _state:
        _state['shots'] = SH.build()
        _state['caps'] = SH.captions()
    return _state


def frame_at(t):
    st = state()
    shot = next((s for s in st['shots'] if s.t0 <= t < s.t1), st['shots'][-1])
    im = render_shot_frame(shot, t).convert('RGB')
    im = old_cartoon(im, t, seed=7)
    for (s, e, txt) in st['caps']:
        if s <= t < e:
            draw_caption(im, txt, t - s)
            break
    return im


def preview():
    st = state()
    ims = []
    for s in st['shots']:
        t = s.t0 + (s.t1 - s.t0) * 0.7
        ims.append(frame_at(t).resize((270, 480), Image.LANCZOS))
    cols = 9
    rows = math.ceil(len(ims) / cols)
    sheet = Image.new('RGB', (cols * 276, rows * 486), (0, 0, 0))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 276, (i // cols) * 486))
    sheet.save(os.path.join(OUT, 'edit_preview.png'))
    print('saved preview', len(ims))


def worker(args):
    k, f0, f1 = args
    fp = os.path.join(CHUNKS, 'c%03d.mp4' % k)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (OW, OH), '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', fp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame_at(f / FPS).tobytes())
    p.stdin.close(); p.wait()
    return fp


def full(workers=7):
    os.makedirs(CHUNKS, exist_ok=True)
    n = int(round(SH.DURATION * FPS))
    per = math.ceil(n / (workers * 3))
    jobs = [(k, f0, min(f0 + per, n)) for k, f0 in enumerate(range(0, n, per))]
    t = time.time()
    with Pool(workers) as pool:
        files = pool.map(worker, jobs, chunksize=1)
    lst = os.path.join(CHUNKS, 'list.txt')
    open(lst, 'w').write(''.join("file '%s'\n" % os.path.abspath(f).replace('\\', '/') for f in files))
    final = os.path.join(OUT, 'How_Napoleon_Lost_to_a_Cartoonist.mp4')
    vo = os.path.join(ROOT, 'audio', 'vo.mp3')
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', vo,
                           '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-af', 'apad', '-t', '%.3f' % SH.DURATION,
                           '-movflags', '+faststart', final])
    small = final.replace('.mp4', '_upload.mp4')     # film grain makes the master huge; this is the one to post
    subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', final, '-c:v', 'libx264', '-preset', 'slow', '-crf', '22',
                           '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', small])
    print('done', final, small, '%.0fs' % (time.time() - t))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    if mode == 'preview':
        preview()
    elif mode == 'frame':
        frame_at(float(sys.argv[2])).save(os.path.join(OUT, 'edit_frame.png'))
    else:
        full(int(sys.argv[2]) if len(sys.argv) > 2 else 7)
