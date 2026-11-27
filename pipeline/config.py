"""One place for the settings that change per machine or per episode.
An episode's shot module can override TITLE / VO / VO_START / FPS by defining them; env vars override everything
(OCE_FONT, OCE_FPS, OCE_VO)."""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

# output
OW, OH = 1080, 1920
FPS = int(os.environ.get('OCE_FPS', 30))          # brief: 30 fps
CRF_MASTER, CRF_UPLOAD = 17, 22                   # brief: CRF 17 master; upload copy is smaller

# captions (brief: bold rounded yellow with a dark outline)
_FONT_CANDIDATES = [
    os.environ.get('OCE_FONT', ''),
    'C:/Windows/Fonts/ARLRDBD.TTF',                                   # Arial Rounded MT Bold (Windows)
    '/Library/Fonts/Arial Rounded Bold.ttf',                           # macOS
    '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',           # Linux fallback
    'C:/Windows/Fonts/arialbd.ttf',
]
FONT = next((f for f in _FONT_CANDIDATES if f and os.path.exists(f)), None)
CAPTION_SIZE = 94
CAPTION_FILL = (255, 226, 26)          # #ffe21a
CAPTION_STROKE = (38, 14, 8)
CAPTION_STROKE_W = 9

# audio
VO = os.environ.get('OCE_VO', os.path.join(ROOT, 'audio', 'vo.mp3'))

# folders
CACHE = os.path.join(ROOT, 'cache')
OUT = os.path.join(ROOT, 'out')
for _d in (CACHE, OUT, os.path.join(ROOT, 'audio')):
    os.makedirs(_d, exist_ok=True)


def font_path():
    if FONT is None:
        raise SystemExit('No caption font found. Set OCE_FONT to a bold rounded .ttf (e.g. Arial Rounded MT Bold).')
    return FONT
