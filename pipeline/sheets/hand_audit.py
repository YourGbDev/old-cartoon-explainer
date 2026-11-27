"""Crop every visible hand out of every shot, at screen size, onto one sheet (SHOTS=<module> python sheets/hand_audit.py out.png).
Hands on arm parts come from engine.layout; extras draw their hands inside the body, listed in BODY_HANDS."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import edit.render as R
from edit.engine import cam_matrix, T, S, OW, OH, HIDDEN_HANDS
from kit.compose import pose_matrix, part_matrix

OUT = os.path.join(os.path.dirname(__file__), '..', 'out')
BODY_HANDS = {'wom': [(320, 1100), (580, 1110)]}     # char-space hand centres drawn inside a body part
f = ImageFont.truetype(__import__('config').font_path(), 16)


def hand_boxes(shot, t):
    cam = shot.cam(t)
    if shot.bg is not None:
        cx, cy, vw = cam
        mid = T(OW / 2, OH / 2) @ S(OW / vw) @ T(-cx, -cy)
    else:
        mid = cam_matrix(cam, shot.cam_depth)
    out = []
    for A in shot.actors:
        M = mid @ A.matrix(t, shot.t0)
        k = math.sqrt(abs(np.linalg.det(M[:2, :2])))
        for n, p in A.parts(t):
            if n.startswith('arm') and n not in HIDDEN_HANDS:
                img, ox, oy = A.C.image(n)
                piv = A.C.parts[n].pivot
                Mf = M @ pose_matrix(piv, p.get('ang', 0), p.get('dx', 0), p.get('dy', 0), p.get('sx', 1), p.get('sy', 1)) \
                    @ part_matrix((ox, oy), A.C.scale)
                # the hand = the ink farthest from the shoulder
                a = np.asarray(img.getchannel('A'))
                ys, xs = np.nonzero(a > 60)
                if len(xs) == 0:
                    continue
                P = Mf @ np.vstack([xs, ys, np.ones_like(xs)]).astype(float)
                pv = M @ np.array([piv[0], piv[1], 1.0])
                dd = (P[0] - pv[0]) ** 2 + (P[1] - pv[1]) ** 2
                far = P[:, dd > np.percentile(dd, 93)]
                out.append(('%s %s' % (A.C.key, n[4:]), far[0].mean(), far[1].mean(), 150 * k))
        for (hx, hy) in BODY_HANDS.get(A.C.key, []):
            q = M @ np.array([hx, hy, 1.0])
            out.append(('%s body' % A.C.key, q[0], q[1], 130 * k))
    return out


def main(name):
    shots = R.state()['shots']
    tiles = []
    for i, s in enumerate(shots):
        for u in (0.35, 0.8):
            t = s.t0 + (s.t1 - s.t0) * u
            boxes = [b for b in hand_boxes(s, t) if -50 < b[1] < OW + 50 and -50 < b[2] < OH + 50]
            if not boxes:
                continue
            fr = R.frame_at(t)
            for lab, x, y, r in boxes:
                r = max(r, 40)
                crop = fr.crop((int(x - r), int(y - r), int(x + r), int(y + r))).resize((180, 180), Image.LANCZOS)
                tile = Image.new('RGB', (184, 206), (20, 10, 8))
                tile.paste(crop, (2, 24))
                ImageDraw.Draw(tile).text((4, 4), 'S%d %.1fs %s' % (i + 1, t, lab), font=f, fill=(255, 226, 26))
                tiles.append(tile)
    cols = 10
    rows = max(1, math.ceil(len(tiles) / cols))
    sheet = Image.new('RGB', (cols * 186, rows * 208), (0, 0, 0))
    for j, tl in enumerate(tiles):
        sheet.paste(tl, ((j % cols) * 186, (j // cols) * 208))
    sheet.save(os.path.join(OUT, name))
    print(len(tiles), 'hand crops ->', name)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'hand_audit.png')
