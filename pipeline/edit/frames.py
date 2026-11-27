"""Still frames at given times -> one strip (checking without rendering a video).  python edit/frames.py out.png t1 t2 ..."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from PIL import Image
from edit.render import frame_at
out, ts = sys.argv[1], [float(x) for x in sys.argv[2:]]
ims = [frame_at(t).resize((360, 640), Image.LANCZOS) for t in ts]
s = Image.new('RGB', (366 * len(ims), 640))
for i, im in enumerate(ims):
    s.paste(im, (i * 366, 0))
s.save(out)
