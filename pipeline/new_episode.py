"""Start a new episode:  python new_episode.py <name> [--set house_night|night_street|<any SETS key>]
Creates cast/<name>.py (two starter characters) and edit/shots_<name>.py (4 starter shots using the camera tools),
then runs the QA so you start from a passing state. Then: replace the cast, write the shot list against the VO.
For a new location, copy sets/perspective.py's room()/night_street() pattern into sets/<name>_sets.py and register
it in SETS (see the end of sets/sets.py)."""
import os, sys, re, subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    name = re.sub(r'[^a-z0-9_]', '_', sys.argv[1].lower())
    set_name = sys.argv[sys.argv.index('--set') + 1] if '--set' in sys.argv else 'house_night'
    targets = {
        os.path.join(ROOT, 'cast', name + '.py'): os.path.join(ROOT, 'templates', 'cast_template.py'),
        os.path.join(ROOT, 'edit', 'shots_%s.py' % name): os.path.join(ROOT, 'templates', 'shots_template.py'),
    }
    for dst, src in targets.items():
        if os.path.exists(dst):
            print('exists, not overwriting:', os.path.relpath(dst, ROOT)); continue
        txt = open(src).read().replace('{name}', name).replace('{set}', set_name)
        open(dst, 'w').write(txt)
        print('created', os.path.relpath(dst, ROOT))
    env = dict(os.environ, SHOTS='shots_' + name)
    print('\nrunning QA ...')
    r = subprocess.run([sys.executable, 'qa.py'], cwd=ROOT, env=env)
    print('\nnext steps:\n  1. put the voiceover at audio/%s.mp3 and run: python edit/transcribe.py audio/%s.mp3'
          '  (then move edit/words.json to edit/words_%s.json)\n  2. redesign cast/%s.py (new cast per story)\n'
          '  3. write edit/shots_%s.py clause by clause\n  4. SHOTS=shots_%s python qa.py, then preview, then render'
          % (name, name, name, name, name, name))
    sys.exit(r.returncode)


if __name__ == '__main__':
    main()
