"""Cache versioning: every cached raster's file name carries a short hash of the code that drew it, so editing a
drawing function automatically re-renders it (no more stale caches). Old versions are pruned with prune()."""
import os, glob, hashlib

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
_memo = {}


def code_hash(*groups):
    """groups: folder names ('kit', 'cast') or file paths relative to the pipeline root"""
    key = tuple(groups)
    if key not in _memo:
        h = hashlib.md5()
        for g in groups:
            p = os.path.join(ROOT, g)
            files = sorted(glob.glob(os.path.join(p, '*.py'))) if os.path.isdir(p) else [p]
            for f in files:
                if os.path.exists(f):
                    h.update(os.path.basename(f).encode())
                    h.update(open(f, 'rb').read())
        _memo[key] = h.hexdigest()[:8]
    return _memo[key]


def CHAR():
    return code_hash('kit', 'cast')


def SETS():
    return code_hash('kit', 'sets')


def PROPS():
    return code_hash('kit', 'edit/props.py', 'edit/sthelena.py', 'edit/deathbed.py', 'cast')


def prune(cache_dir):
    """delete cached rasters whose version tag is not current"""
    cur = {CHAR(), SETS(), PROPS()}
    n = 0
    for f in glob.glob(os.path.join(cache_dir, '*.png')) + glob.glob(os.path.join(cache_dir, '*.off')):
        stem = os.path.basename(f).split('.png')[0]
        tag = stem.rsplit('@', 1)[-1] if '@' in stem else None
        if tag is None or tag not in cur:
            if os.path.basename(f).startswith(('set_', 'prop_')) or '_' in os.path.basename(f):
                os.remove(f); n += 1
    return n
