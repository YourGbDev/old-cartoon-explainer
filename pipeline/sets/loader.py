"""Rasterise + cache set layers. Layer order: sky, back, frame, mid, fg."""
import os
import numpy as np
from PIL import Image, ImageFilter
from kit.ink import Doc, raster
from kit.cachever import SETS as SETS_VER
from sets.sets import SETS, SW, SH

CACHE = os.path.join(os.path.dirname(__file__), '..', 'cache')
ORDER = ('sky', 'back', 'frame', 'mid', 'fg')
SCALE = 1.25


class SetLayers:
    def __init__(self, name):
        self.name = name
        spec = SETS[name]()
        self.depth = {}
        self.img = {}
        self.blur = {}
        for k in ORDER:
            if k not in spec:
                continue
            fn, depth = spec[k]
            self.depth[k] = depth
            fp = os.path.join(CACHE, 'set_%s_%s@%s.png' % (name, k, SETS_VER()))
            if os.path.exists(fp):
                im = Image.open(fp); im.load()
            else:
                d = Doc(SW, SH)
                fn(d)
                im = raster(d, SCALE)
                if k == 'back' and 'hole' in spec:
                    x0, y0, x1, y1 = [int(v * SCALE) for v in spec['hole']]
                    a = np.array(im); a[y0:y1, x0:x1, 3] = 0; im = Image.fromarray(a)
                im.save(fp)
            self.img[k] = im

    def layers(self):
        return [k for k in ORDER if k in self.img]

    def blurred(self, k, rad):
        key = (k, rad)
        if key not in self.blur:
            fp = os.path.join(CACHE, 'set_%s_%s_b%d@%s.png' % (self.name, k, rad, SETS_VER()))
            if os.path.exists(fp):
                im = Image.open(fp); im.load()
            else:
                im = self.img[k].filter(ImageFilter.GaussianBlur(rad)); im.save(fp)
            self.blur[key] = im
        return self.blur[key]
