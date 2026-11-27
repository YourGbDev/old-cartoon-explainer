"""One QA command: SHOTS=<module> python qa.py
Runs the brief checker, the arm/body sheet, the on-screen hand audit, the views sheet and a blank-face check,
and writes one report: out/<NAME>_qa.md (images next to it). Exit code = number of problems."""
import os, sys, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import config

os.environ.setdefault('SHOTS', 'shots')
import edit.render as R


def blank_faces():
    """every head part used in the cut must have dark ink (eyes, brows, mouth) in its middle third"""
    probs, seen = [], set()
    for s in R.state()['shots']:
        for A in s.actors:
            for t in (s.t0 + 0.01, (s.t0 + s.t1) / 2):
                for n, _ in A.parts(t, s.t0):
                    if not n.startswith('head') or n.endswith('back') or (A.C.key, n) in seen:
                        continue
                    seen.add((A.C.key, n))
                    img, _, _ = A.C.image(n)
                    a = np.asarray(img).astype(int)
                    H, W = a.shape[:2]
                    mid = a[int(H * .3):int(H * .75), int(W * .25):int(W * .75)]
                    ink = ((mid[..., 3] > 128) & (mid[..., :3].sum(-1) < 160)).mean()
                    if ink < 0.004:
                        probs.append('blank face: %s %s (ink %.3f%%)' % (A.C.key, n, ink * 100))
    return probs


def main():
    name = R.NAME
    lines = ['# QA report: %s' % name, '']
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        n_brief = R.check()
    lines += ['## Brief check (%s)' % ('OK' if not n_brief else '%d problem(s)' % n_brief), '```', buf.getvalue().strip(), '```', '']
    faces = blank_faces()
    lines += ['## Blank faces (%s)' % ('OK' if not faces else '%d' % len(faces))] + ['- ' + f for f in faces] + ['']
    os.system('"%s" sheets/arm_sheet.py %s_arms.png' % (sys.executable, name))
    os.system('"%s" sheets/views_sheet.py %s_views.png' % (sys.executable, name))
    os.system('"%s" sheets/hand_audit.py %s_hands.png' % (sys.executable, name))
    lines += ['## Look at these (an agent must open every image)',
              '- `%s_arms.png`: every arm pose and body; hands grow out of the wrist, no claws, no floating hands' % name,
              '- `%s_hands.png`: every on-screen hand at screen size; nothing over a face, no sleeve-folded hands' % name,
              '- `%s_views.png`: front / three-quarter / back / walk for every character; no faces on back views' % name,
              '- `%s_preview.png`: run `python edit/render.py preview`; one still per shot' % name, '']
    total = n_brief + len(faces)
    lines.insert(1, '**Automatic checks: %s**' % ('all passed' if total == 0 else '%d problem(s)' % total))
    fp = os.path.join(config.OUT, '%s_qa.md' % name)
    open(fp, 'w', encoding='utf-8').write('\n'.join(lines))
    print('\n'.join(lines))
    print('report ->', fp)
    return total


if __name__ == '__main__':
    sys.exit(main())
