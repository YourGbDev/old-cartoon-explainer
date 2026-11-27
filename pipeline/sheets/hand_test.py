import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit.ink import Doc, raster, CREAM
from kit.hands import hand
from kit.finish import old_cartoon
poses = ['open', 'relaxed', 'point', 'hold', 'fist', 'spread']
d = Doc(1200, 440)
d.path('M0,0 L1200,0 L1200,440 L0,440 Z', CREAM)
for i, p in enumerate(poses):
    hand(d, 80 + i * 195, 200, 2.2, -1.2 + 0 * i, p, True, seed='ht' + p, lw=4.0, ring=(p == 'relaxed'))
    hand(d, 175 + i * 195, 330, 2.2, 3.0, p, False, flip=True, seed='htf' + p, lw=4.0)
im = old_cartoon(raster(d, 1.0).convert('RGB'))
im.save(os.path.join(os.path.dirname(__file__), '..', 'out', sys.argv[1] if len(sys.argv) > 1 else 'hands_before.png'))
