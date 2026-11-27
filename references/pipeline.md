# Pipeline reference

All paths are relative to `pipeline/`. Run scripts from that folder.

```
config.py   new_episode.py   qa.py          settings / starter / one-command QA
templates/  cast_template.py, shots_template.py   (filled in by new_episode.py)
kit/        cachever.py (code-hash cache names)   views.py (back views, split legs for walking)
sets/       perspective.py (vanishing-point helpers, house_night, night_street)   field2.py (Austerlitz / Waterloo)
edit/       light.py (rim light, haze)   shots_demo.py (camera tools demo)
kit/      ink.py (Doc, palette, ink + texture primitives, raster)   face.py (eyes, brows, noses, mouths, teeth, stubble)
          hands.py   rig.py (Character, Part, limb_poly, shaded, cache)   headgen.py (parametric heads for extras)
          compose.py (affine paste, draw_character, place_matrix)   finish.py (old_cartoon)
cast/     napoleon.py (a hand-built lead + its toddler caricature)   others.py (leads + extras built on headgen)
sets/     sets.py (each set = dict of layer -> (draw_fn, depth))   loader.py (rasterise + cache layers at 1.25x)
edit/     engine.py (Shot, Actor, camera, springs, beats, captions)   shots.py (full episode)   shots_test.py (15 s cut built to the brief)
          life.py (background motion)   sfx.py (synth SFX + mixer)   props.py   render.py   frames.py   transcribe.py
sheets/   design_sheet.py   closeup.py (compare against the reference)   hand_test.py
```

## Coordinate spaces

- **Character space:** each character is drawn on a canvas, typically 900×1500 (feet anchor `(450, 1440)`). The grenadier is 1100×1900 with anchor `(550, 1850)`. Parts are rasterised at 2× and cropped.
- **Set space:** drawn at 1600×2400 and rasterised at 1.25×, so the **world is 2000×3000 px**. Camera and actor positions are in world px. Floors start around y≈2000; put the actors' feet at y≈2600–2900.
- **Output:** 1080×1920, 30 fps.

## Drawing a character part

```python
C = Character('key', 900, 1500)
C.add('head_smug', lambda d: draw_head(d, 'smug'), pivot=(450, 600), z=10)   # pivot = neck
C.add('body', body_fn, (450, 1440), z=5)
C.add('arm_r_point', fn, shoulder, z=12)          # arms: z 4 behind the body, 7 tucked, 12 in front
```
Head names must be `head_<expr>` (and `headnh_<expr>` for a hatless variant). Arms are `arm_l_*` / `arm_r_*`. `Actor` sorts parts by `z`.

## Actor (edit/engine.py)

```python
Actor(C, x, y, s,                # feet position in world px, scale (0.8–1.0 full body; heads get big via the camera, not s)
      flip=False, head='neutral',
      heads=[(t, 'shock')],              # ONE emotion per shot; change only on a motivated word (1-2 per shot)
      pump={'arm_r': (0.22, 2.4)},       # looping arm action (fist pump, wave)
      darts=True, sweat=None,            # eye darts on; sweat drop auto on shock/fear/awe
      arms=('arm_l_hip', 'arm_r_waist'), armsched=[(t, (...)), ...],
      hat=True,                           # False -> headnh_* parts
      rot=0.0, anchor=None,               # anchor defaults to the feet; use (450, 600) + rot for a head lying on a pillow
      only=('head',),                     # draw a subset of parts
      bob=1.0, sway=1.0,                  # breathing and head sway (automatic)
      shake=0.0, stamp=0.0,               # laughing jiggle / tantrum stomping
      enter=(from_x, seconds),            # walk in with a bounce
      move=((x1, y1), d0, d1), scale_to=(s1, d0, d1),   # relative to the shot start
      shadow=WALL,                        # (dx, dy, shear, sy, opacity): silhouette thrown on the back wall
      extra=fn(layer, t, M),              # draw props in character space via matrix M
      seed=n)                             # de-syncs blinks and breathing between actors
```
Blinks are automatic (every ~3.2 s, 3 frames) except on dead, joy, laugh and tantrum heads. Every head or arm change
snaps with a spring overshoot. Shock, fear and awe recoil (head back, body tilts back); anger and tantrum drive the
head forward and heave the chest; smug lifts the chin with a silent chuckle; grief drops the head. All of this is
automatic from the head name.

## Shot

```python
Shot(t0, t1, 'hall', cam0=(cx, cy, vw), cam1=(cx, cy, vw),   # eased move; vw = visible world width (1500 wide, 800 close-up)
     actors=[...], tint=(r, g, b),                             # tint the actors only (night, rain)
     bg=image, handheld=1.0,                                  # bg instead of a set, e.g. the paper print; world = image px
     punch=(t, 0.3),                                          # snap zoom-in at time t
     over=fn(frame, t, M), under=fn(frame, t, M),             # overlays (callouts) / underlays
     kind='close',                                             # close | medium | wide | insert | reaction (rhythm check)
     life=[LF.motes(box), LF.birds(), ...],                    # background motion, drawn behind the actors
     blur=None,                                                # None = auto out-of-focus set behind close-ups
     whip=None,                                                # transition INTO this shot: 'zoom' | 'blur' (auto)
     handheld=0.35)                                            # default drift so the camera is never still
```
Framing rule of thumb: a character's face sits at `y_feet - (1440 - 400) * s` in world px. For a head-and-shoulders shot, set `cy` about 150 px below the face and `vw` to 800–1000.

Set geometry (world px), for placing actors:
- **bedroom:** pillow x200–590 y1540–1800, bed to x1575, floor y>1875, side table x>1575
- **studio:** window 225–750 × 475–1312, desk top y1775–2125, floor y>1950
- **street:** shop front x300–1700 y1350–2150, cobbles y>2125, lamppost x≈1790
- **hall:** throne x800–1200 y1150–1950, floor y>2000
- **field / waterloo:** ground y>2000, cannon x300–800

## Background life (`edit/life.py`, all in world px)

`motes(box)` dust in a light shaft · `birds(n, (y0, y1))` · `smoke(x, y)` rising puffs · `embers(x, y)` ·
`sea(box)` moonlit glints on water · `flicker(x, y)` lamp/candle glow · `flags([(x, y), ...])` pennants.

## Sound (`edit/sfx.py`)

Each shot module defines `events()` → `[(impact_time, name), ...]` with names whoosh, hit, boom, sting, chime, snap,
pop, rise, crowd. A whoosh on every whip is added automatically. Each effect's peak lands on its time. The mix sits under the
voice and is normalised to −0.5 dB peak. To use the user's pack, set `SFX_PACK = {'whoosh': 'pack/whoosh1.wav', ...}`
in the shot module. Aim for about 8 effects per 10 s (the checker reports it).

## Captions

`edit/words.json` comes from `transcribe.py`. Put fixes in `shots.FIXES` (`{word_index: 'Corrected'}`, or `''` to drop a word). Chunks are at most 3 words or 16 characters and break at punctuation.

## Action strip (review motion, not single stills)

```python
# SHOTS=shots_test python - <<'EOF'   ->  out/actions.png : 4 frames across every shot
import sys; sys.path.insert(0, '.')
from PIL import Image
import edit.render as R
shots = R.state()['shots']; tw, th = 216, 384
sheet = Image.new('RGB', (4 * tw, len(shots) * th))
for r, s in enumerate(shots):
    for k in range(4):
        t = s.t0 + (s.t1 - s.t0) * (0.12 + 0.76 * k / 3)
        sheet.paste(R.frame_at(t).resize((tw, th)), (k * tw, r * th))
sheet.save('out/actions.png')
```

## Checking without rendering

```
python edit/render.py check                       # brief checker: pace, rhythm, reactions, inserts, held faces, SFX rate
python edit/render.py preview                     # out/<NAME>_preview.png, one frame per shot
python edit/frames.py out/check.png 11.4 11.9     # full-quality stills at chosen times
python sheets/closeup.py shock                    # close-up next to ref/frame.png
python sheets/hand_test.py                        # every hand pose, lit and shaded
```

## Rendering

`SHOTS=shots_test python edit/render.py full 7` renders the frames in parallel chunks, mixes the VO (from `VO_START` for `DURATION`) with the SFX, and writes `out/<TITLE>.mp4` plus `_upload.mp4`. A shot module defines `NAME`, `TITLE`, `DURATION`, `VO_START`, `build()`, `captions()` and `events()`. A 15 s test at 30 fps takes about 5 min on 8 cores.

## Gotchas

- **Stale caches** are the top cause of "my fix didn't show". Delete `cache/<key>_*` for the character, `cache/set_<name>_*` for the set, and `cache/prop_*` for props.
- faster-whisper's own decoder breaks with some PyAV versions, so `transcribe.py` decodes with ffmpeg first.
- The light direction of a set decides the sign of the shadow offset: a shaft from the upper right throws shadows to the left (`WALL`); a window on the left throws them right (`WALL_R`).
- Keep the user's reference video, voiceover and renders out of git (see `.gitignore`).
