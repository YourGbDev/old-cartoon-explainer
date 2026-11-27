import os as _os
_root = _os.path.join(_os.path.dirname(__file__), '..')
for _d in ('out', 'cache', 'audio'):
    _os.makedirs(_os.path.join(_root, _d), exist_ok=True)
