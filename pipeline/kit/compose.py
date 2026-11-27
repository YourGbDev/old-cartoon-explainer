"""Affine layer compositor: each layer goes straight to output size with one transform."""
import math
import numpy as np
from PIL import Image


def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def S(sx, sy=None):
    return np.array([[sx, 0, 0], [0, sx if sy is None else sy, 0], [0, 0, 1]], float)


def R(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def paste(out, img, M, resample=Image.BICUBIC):
    """out: PIL RGBA canvas. img: RGBA. M: 3x3 mapping img pixels -> out pixels."""
    W, H = out.size
    # bounding box of the transformed image in output
    w, h = img.size
    corners = M @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]], float)
    x0, y0 = np.floor(corners[:2].min(1)).astype(int) - 2
    x1, y1 = np.ceil(corners[:2].max(1)).astype(int) + 2
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0:
        return
    Mi = np.linalg.inv(T(x0, y0).__rmatmul__(np.eye(3)) @ np.eye(3))  # placeholder (identity)
    Mi = np.linalg.inv(M) @ T(x0, y0)
    tile = img.transform((x1 - x0, y1 - y0), Image.AFFINE, tuple(Mi[:2].ravel()), resample=resample)
    out.alpha_composite(tile, (x0, y0))


def part_matrix(char_img_off, scale):
    """image pixel -> char space"""
    ox, oy = char_img_off
    return np.array([[1 / scale, 0, ox / scale], [0, 1 / scale, oy / scale], [0, 0, 1]], float)


def pose_matrix(pivot, ang=0.0, dx=0.0, dy=0.0, sx=1.0, sy=1.0):
    return T(pivot[0] + dx, pivot[1] + dy) @ R(ang) @ S(sx, sy) @ T(-pivot[0], -pivot[1])


def draw_character(out, C, parts, place, lw=1.0):
    """parts: list of (part_name, dict(ang, dx, dy, sx, sy)) in draw order.
    place: 3x3 char space -> output pixels."""
    for name, p in parts:
        img, ox, oy = C.image(name, lw)
        piv = C.parts[name].pivot
        M = place @ pose_matrix(piv, p.get('ang', 0), p.get('dx', 0), p.get('dy', 0), p.get('sx', 1), p.get('sy', 1)) \
            @ part_matrix((ox, oy), C.scale)
        paste(out, img, M)


def place_matrix(anchor, x, y, scale, flip=False, rot=0.0):
    f = S(-scale, scale) if flip else S(scale)
    return T(x, y) @ R(rot) @ f @ T(-anchor[0], -anchor[1])


def thrown_silhouette(out, C, parts, place, dx=60, dy=-10, shear=0.25, sy=1.0, color=(20, 18, 52), op=0.62,
                      floor_y=None):
    """Hard cast shadow of a character thrown onto the wall behind it (drawn BEFORE the character).
    dx/dy: offset in output px; shear: horizontal lean per px of height above floor_y; sy: vertical stretch."""
    from PIL import ImageChops
    W, H = out.size
    tmp = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw_character(tmp, C, parts, place)
    a = tmp.getchannel('A').point(lambda v: 255 if v > 90 else 0)
    fy = H if floor_y is None else floor_y
    # x' = x + shear*(fy - y) + dx ; y' = fy - (fy - y)*sy + dy   (inverse map for PIL)
    # inverse: y = fy - (fy - y' + dy)/sy ; x = x' - dx - shear*(fy - y)
    inv_y = (0, 1 / sy, fy - fy / sy - dy / sy)
    # fy - y = (fy - y' + dy)/sy
    inv_x = (1, shear / sy, -dx - shear * (fy + dy) / sy)
    sh = a.transform((W, H), Image.AFFINE, inv_x + inv_y, resample=Image.NEAREST)
    layer = Image.new('RGBA', (W, H), color + (0,))
    layer.putalpha(sh.point(lambda v: int(v * op)))
    out.alpha_composite(layer)
