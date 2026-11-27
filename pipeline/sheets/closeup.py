"""Close-up test frame at the reference's framing, plus a side-by-side with the reference frame."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from PIL import Image
from kit.compose import draw_character, place_matrix, thrown_silhouette
from kit.finish import old_cartoon
from cast import napoleon as N
from sets.loader import SetLayers

OUT = os.path.join(os.path.dirname(__file__), '..', 'out')
REF = os.environ.get('REF_FRAME', os.path.join(os.path.dirname(__file__), '..', 'ref', 'frame.png'))   # a frame cropped from YOUR style reference


def frame(expr='shock', set_name='hall'):
    L = SetLayers(set_name)
    bg = Image.new('RGBA', L.img['sky' if 'sky' in L.img else L.layers()[0]].size, (0, 0, 0, 255))
    for k in L.layers():
        bg.alpha_composite(L.img[k])          # crisp background, no depth blur
    W, H = bg.size
    nap = N.make()
    parts = [('arm_l_down', {}), ('body', {}), ('arm_r_waist', {}), ('epaulettes', {}), ('head_' + expr, {})]
    place = place_matrix((450, 420), W / 2, H * 0.36, 2.15)
    # light shaft comes from the upper right: his shadow is thrown big across the wall to the left
    thrown_silhouette(bg, nap, parts, place, dx=-260, dy=-40, shear=-0.12, sy=1.05)
    draw_character(bg, nap, parts, place)
    # crop to the reference's 675x1102 aspect around the face
    cw = int(W * 0.78); ch = int(cw * 1102 / 675)
    x0 = (W - cw) // 2; y0 = int(H * 0.36 - ch * 0.42)
    im = bg.crop((x0, y0, x0 + cw, y0 + ch)).resize((675, 1102), Image.LANCZOS)
    return old_cartoon(im.convert('RGB'), 0.0)


if __name__ == '__main__':
    expr = sys.argv[1] if len(sys.argv) > 1 else 'shock'
    ours = frame(expr)
    ours.save(os.path.join(OUT, 'cmp_ours.png'))
    if not os.path.exists(REF):
        print('no reference frame at', REF, '- saved out/cmp_ours.png only'); sys.exit(0)
    ref = Image.open(REF).convert('RGB').resize((675, 1102), Image.LANCZOS)
    side = Image.new('RGB', (675 * 2 + 10, 1102), (0, 0, 0))
    side.paste(ref, (0, 0)); side.paste(ours, (685, 0))
    side.save(os.path.join(OUT, 'cmp_side.png'))
    # matching zooms: centre of face
    ours.crop((180, 330, 500, 570)).resize((640, 480), Image.LANCZOS).save(os.path.join(OUT, 'cmp_ours_zoom.png'))
