# Pipeline reference

All paths are relative to `pipeline/`. Run scripts from that folder.

```
kit/      ink.py (Doc, palette, ink + texture primitives, raster)   face.py (eyes, brows, noses, mouths, teeth, stubble)
          hands.py   rig.py (Character, Part, limb_poly, shaded, cache)   headgen.py (parametric heads for extras)
          compose.py (affine paste, draw_character, place_matrix)   finish.py (old_cartoon)
cast/     napoleon.py (a hand-built lead + its toddler caricature)   others.py (leads + extras built on headgen)
sets/     sets.py (each set = dict of layer -> (draw_fn, depth))   loader.py (rasterise + cache layers at 1.25x)
edit/     engine.py (Shot, Actor, camera, captions)   shots.py (THE EPISODE)   props.py   render.py   frames.py   transcribe.py
sheets/   design_sheet.py   closeup.py (compare against the reference)   hand_test.py
```

## Coordinate spaces

- **Character space:** each character is drawn on a canvas, typically 900×1500 (feet anchor `(450, 1440)`). The grenadier is 1100×1900 with anchor `(550, 1850)`. Parts are rasterised at 2× and cropped.
- **Set space:** drawn at 1600×2400 and rasterised at 1.25×, so the **world is 2000×3000 px**. Camera and actor positions are in world px. Floors start around y≈2000; put the actors' feet at y≈2600–2900.
- **Output:** 1080×1920, 24 fps.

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
      heads=[(t, 'shock'), ...],         # expression schedule (absolute seconds)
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
Blinks are automatic (every ~3.2 s, 3 frames) except on dead, joy, laugh and tantrum heads.

## Shot

```python
Shot(t0, t1, 'hall', cam0=(cx, cy, vw), cam1=(cx, cy, vw),   # eased move; vw = visible world width (1500 wide, 800 close-up)
     actors=[...], tint=(r, g, b),                             # tint the actors only (night, rain)
     bg=image, handheld=1.0,                                  # bg instead of a set, e.g. the paper print; world = image px
     punch=(t, 0.3),                                          # snap zoom-in at time t
     over=fn(frame, t, M), under=fn(frame, t, M))             # overlays (callouts) / underlays
```
Framing rule of thumb: a character's face sits at `y_feet - (1440 - 400) * s` in world px. For a head-and-shoulders shot, set `cy` about 150 px below the face and `vw` to 800–1000.

Set geometry (world px), for placing actors:
- **bedroom:** pillow x200–590 y1540–1800, bed to x1575, floor y>1875, side table x>1575
- **studio:** window 225–750 × 475–1312, desk top y1775–2125, floor y>1950
- **street:** shop front x300–1700 y1350–2150, cobbles y>2125, lamppost x≈1790
- **hall:** throne x800–1200 y1150–1950, floor y>2000
- **field / waterloo:** ground y>2000, cannon x300–800

## Captions

`edit/words.json` comes from `transcribe.py`. Put fixes in `shots.FIXES` (`{word_index: 'Corrected'}`, or `''` to drop a word). Chunks are at most 3 words or 16 characters and break at punctuation.

## Checking without rendering

```
python edit/render.py preview                     # out/edit_preview.png, one frame per shot at 70% through
python edit/frames.py out/check.png 11.4 11.9     # full-quality stills at chosen times
python sheets/closeup.py shock                    # close-up next to ref/frame.png
python sheets/hand_test.py                        # every hand pose, lit and shaded
```

## Rendering

`python edit/render.py full 7` renders the frames in parallel chunks (`cache/chunks`), concatenates them, muxes `audio/vo.mp3`, and writes `out/<title>.mp4` plus `_upload.mp4`. 84 s took about 21 minutes on 8 cores. Change the output title in `render.py` (`final = ...`).

## Gotchas

- **Stale caches** are the top cause of "my fix didn't show". Delete `cache/<key>_*` for the character, `cache/set_<name>_*` for the set, and `cache/prop_*` for props.
- faster-whisper's own decoder breaks with some PyAV versions, so `transcribe.py` decodes with ffmpeg first.
- The light direction of a set decides the sign of the shadow offset: a shaft from the upper right throws shadows to the left (`WALL`); a window on the left throws them right (`WALL_R`).
- Keep the user's reference video, voiceover and renders out of git (see `.gitignore`).
