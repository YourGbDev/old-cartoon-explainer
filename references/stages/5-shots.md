# Stage 5: Shot list, acting, camera and light

## How the pipeline meets the brief's structure

| Brief rule | Implementation | Use it like |
|---|---|---|
| 30 fps, 1080×1920 | `engine.FPS = 30` | — |
| No hard cuts; zoom- or blur-whip of 4–6 frames | `render.frame_at`: 3 frames each side of every cut. Same set uses a zoom-whip, a new location a blur-whip | `Shot(whip='zoom' \| 'blur')` to override |
| Picture changes ~every 2.3 s; cycle close / wide / insert / reaction; no repeated framing; reactions in ≥25% of shots | `render.py check` measures all of this | `Shot(kind='close' \| 'wide' \| 'insert' \| 'reaction' \| 'medium')` |
| Camera never still | default `handheld=0.35` drift, plus `cam0 → cam1` moves and `punch=(t, k)` punch-ins on reveal words | — |
| Every noun gets a visual | prop inserts: `edit/props.py` (crown, paper, island), `extra=` drawers (the tape) | one insert shot per key noun |
| Poses snap and overshoot on a spring | `engine.spring`, applied on every head or arm change | automatic |
| Shock recoils, anger leans in, smug chin-up chuckle, grief head-down | `engine.recoil` plus per-mood offsets in `Actor.parts` | automatic, from the head name |
| Faces change every 0.3–0.8 s | **Read as the creator's reference shows it: the face stays alive inside ONE emotion.** Automatic blinks, eye darts (`head_x~l / ~r` variants made on the fly) and a sweat drop on shock/fear/awe. The emotion itself changes only on a motivated word, at most 1–2 times per shot | `head='smug', heads=[(t_word, 'joy')]`. Do **not** cycle emotions with `beats()`: it reads as flicker |
| Every shot: subject, expression, **body action**, camera move; something new about every second | arms swing from the old pose to the new one with overshoot (`armsched`); `pump={'arm_r': (amp, hz)}` loops; `enter=` / `move=` waddle; shock flings the hands, grief drops the shoulders; prop drawers (`extra=`) for tapes and crowns; world events (`life.burst` cannon smoke) | the checker flags shots with no body action |
| Life in the background | `edit/life.py`: `motes`, `birds`, `smoke`, `burst`, `embers`, `sea`, `flicker`, `flags`, `clouds`, `grass` | `Shot(life=[...])`; every shot needs at least one |
| Clamp the camera to the set | `Shot.cam` clamps the view to the world (or `bg`) edges | automatic |
| Keep captions clear of faces and hands | `engine.layout` finds every face and hand on screen; `caption_y` picks the first clear lane per caption chunk (`CAPTION_YS`), skipping hands that are hidden (`HIDDEN_HANDS`) | the checker flags chunks with no clear lane; reframe the shot |
| Behind a close-up, set out of focus | automatic blur when `vw` < 1150 (4 px) or < 900 (7 px), stronger on `fg` | `Shot(blur=0)` to turn it off |
| Ink 3–5 px at 1080 wide | `engine.line_lw` picks the part's raster line weight from the camera zoom | automatic |
| Captions arrive dim for 3 frames | `engine.draw_caption` | automatic |
| SFX: one per event, peak on the impact frame, ~8 per 10 s, under the voice | `edit/sfx.py` makes whoosh, hit, boom, sting, chime, snap, pop, rise and crowd in code; a whoosh on every whip is automatic | `events()` in the shot module; a user's pack via `SFX_PACK = {'whoosh': 'path.wav', ...}` |


## Camera and light (beyond the brief, measured from the creator's reference)

| Tool | Use it like | Notes |
|---|---|---|
| Three-quarter head / profile | `turn='l' \| 'r'` three-quarter, `turn='pl' \| 'pr'` profile, or `turns=[(t, 'r')]` | the head outline turns too (far side flattens, back of the head bulges, jaw swings); in profile the far eye and brow hide and the nose grows from the face's front edge. Props drawn in a head's `front()` (hats, glasses, moustaches) stay frontal, so check the profiles of characters that have them |
| Back view | `Actor(..., view='back')` | head from behind (hair fills the face, hats kept) and body from behind (one coat colour, back seam). Built automatically for every character |
| Walk cycle | automatic while `enter=` / `move=` runs; `walk=True` to walk in place | the body is split at the hips; legs swing, arms counter-swing, body bobs. Long dresses (no real gap between the legs) glide: the skirt sways and the shoes step out from under the hem in turn |
| Over the shoulder | a second `Actor(..., view='back', blur=6)` large and low in the foreground | near-camera actors are drawn last and out of focus |
| Low / high angle | `Shot(..., angle=0.16)` (looking up, the subject looms) / `angle=-0.14` (looking down, small and alone) | a flat keystone tilt of the whole frame |
| Perspective sets | `sets/perspective.py`: `toward`, `recede`, `depth_rows`, `quad_on_wall`; templates `room()` → `house_night`, `night_street` | one-point perspective: floorboards, road joints, walls, telegraph wires to the vanishing point |
| Rim light | automatic per set (`edit/light.RIM`); `Shot(rim=False)` or `rim=((dx, dy), (r, g, b), width, opacity)` | a flat band on the lit side of every character, never a gradient |
| Haze | automatic per set (`edit/light.HAZE`); `Shot(haze=False)` | far layers step toward the sky colour, one flat shift per layer |

