"""Fixed test case: python selftest.py -> prints SELFTEST PASS or the failures. Re-run after every change."""
import os, sys, io, contextlib, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
fails = []


def brief(module):
    os.environ['SHOTS'] = module
    for m in [k for k in sys.modules if k.startswith('edit.')]:
        del sys.modules[m]
    import edit.render as R
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        n = R.check()
    if n:
        fails.append('%s fails the brief checker:\n%s' % (module, buf.getvalue()))
    return R


# 1-2 brief checker on the reference cuts
brief('shots_demo')
R = brief('shots_test')

# 3 the shared-ground checker
from kit import ground as G
nop = lambda d: None


def street():
    S = G.Scene(G.Camera())
    S.add('road', (-3.5, 3.5, 0, 0, 0, 80), nop, heading='z')
    S.add('pavement', (3.65, 5.5, 0, 0, 0, 80), nop)
    S.add('driveway', (3.65, 10, 0, 0, 20, 23), nop)
    return S


bad = street()
bad.add('car', (1.6, 6.1, 0, 1.45, 9, 10.8), nop, heading='x')            # side-on
bad.add('streetlamp', (4.0, 4.2, 0.3, 6.3, 10, 10.2), nop)                # floating
bad.add('mailbox', (0.0, 0.4, 0, 1.1, 40, 40.4), nop)                     # in the road, no driveway
bad.add('light_pool', (2, 6, 0, 0, 50, 54), nop)                           # no source
got = '\n'.join(G.check(bad))
for must in ('faces x', 'floats', 'not on a pavement', 'not next to a driveway', 'no light source'):
    if must not in got:
        fails.append('ground.check missed: %s' % must)
good = street()
good.add('car', (1.6, 3.4, 0, 1.45, 9, 13.5), nop, heading='z')
lamp_ids = []
for k, z in enumerate((10, 32, 54)):
    good.add('streetlamp', (4.0, 4.2, 0, 6.0, z, z + .2), nop, id='lamp%d' % k)
good.add('light_pool', (2, 6, 0, 0, 30, 34), nop, source='lamp1')
good.add('mailbox', (4.6, 5.0, 0, 1.1, 23.5, 23.9), nop)
gp = G.check(good)
if gp:
    fails.append('ground.check flags a correct street: %s' % gp)

# 4 characters still build and have faces
import qa
qa.R = R
faces = qa.blank_faces()
if faces:
    fails.append('blank faces: %s' % faces)
from cast import napoleon as N, others as O
from edit.engine import Actor
for C in [N.make(), O.make_gillray(), O.make_doctor(), O.make_grenadier()] + list(O.make_extras().values()):
    try:
        for n in [p for p in C.parts if p.startswith('arm_')]:
            C.image(n)
        for kw in (dict(turn='r'), dict(turn='pl'), dict(view='back'), dict(walk=True)):
            A = Actor(C, 0, 0, 1.0, **kw)
            for n, _ in A.parts(0.3, 0.0):
                C.image(n)
    except Exception as e:
        fails.append('%s does not build: %r' % (C.key, e))

print('SELFTEST PASS' if not fails else 'SELFTEST FAIL\n- ' + '\n- '.join(fails))
sys.exit(1 if fails else 0)
