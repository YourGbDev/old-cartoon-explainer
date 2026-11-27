# Style bible: the old-cartoon look

The target is a late-80s/90s TV-cartoon cel look, re-captured off a screen: flat colour, confident hand-inked lines, dirty textures and warm, slightly soft video.

## Palette (locked per episode; all characters share one skin)

| Role | Value | Notes |
|---|---|---|
| Cobalt | `#2d47a6` | the main blue; coats, night, shadows mix toward it |
| Skin | `#ee8a80` | salmon-pink, **the whole cast** |
| Skin shade | `#d6604f` | warm orange-red, never magenta |
| Blush | skin mixed 38% with red | flat patches on both cheeks |
| Nose | skin mixed 32% with `#e0583a` | noses and ears run warmer |
| Cream | `#f1e2bd` | paper, waistcoats, light |
| Gold | `#e6b22e` | accents, light shafts, braid |
| Red | `#c2352a` | accent 2 |
| Eye whites | `#d8cdee` lilac | never pure white |
| Ink | `#170b08` | near-black brown |
| Fine line | `#4d140a` at 72% | wrinkles, pores, creases |

Shadows of any colour come from `shade(c)` (the colour pushed toward violet `#4a3f9a` plus a little cobalt). Lit surfaces come from `light(c)`. Pick a new episode palette by changing `PAL` in `kit/ink.py`; keep the structure (one blue, one skin, one pale, two accents).

## Line

- Every line is a **filled variable-width polygon** (`stroke_poly`) with Catmull-Rom smoothing, pressure noise, tapered ends and a slight wobble. Never use SVG `stroke`.
- Outlines are drawn as 2–3 overlapping tapered strokes with small breaks (`Doc.outline`), not one closed loop.
- Weights: outlines 4–4.6, features 2.4–3.8, fine detail 1.6–2.4 (character space, rasterised at 2×).
- Noses are outlined on the lower half and one side ridge only, the way a pen would draw them.

## Faces (crowded features, ugly-charming)

- One lumpy head mass with the features **crowded into the middle**.
- Hooded eyes: a skin lid over a lilac white, a thick lash line, a hood crease, a lower lid and 2–3 bags. For shock the eyes become a big disc with a pin pupil and radiating lines.
- Mouths: lip rim, dark interior, tongue, and **both rows of teeth drawn one by one** (uneven heights, a few small marks). Grins show gums.
- Jaw drop: open-mouth expressions stretch the whole lower face (`jaw_warp`).
- Stubble: dense short thick dashes, near-vertical, plus a few dots, including the upper lip. Specks and tiny hairs scattered across the whole face.
- Expressions per lead: neutral, blink, anger, smug, joy, shock, grief (plus dead or fear as the story needs). Blink is a separate head, swapped in automatically.

## Characters

- One **silhouette idea** per character, readable from across a room (sideways bicorne, wild cream hair, a giant black moustache, a fur bearskin).
- Builds differ a lot: huge / thin / short / round.
- Cut-out rig: body, swappable arms (named poses), and heads; parts sorted by `z`.
- Clothes get drawn-in cloth flecks (`cloth`), hard diagonal light splits (`shaded`) and fold ticks.

## Sets

- 4–5 depth layers: `sky`, `back`, `frame` (window frames over a hole cut in `back`), `mid`, `fg`.
- Light is **two flat tones split by hard edges**: each surface is drawn once cool and once warm, with the warm pass clipped to the light shaft (`lit_pass`).
- Every surface gets bold grain (`grain`, 2.4–2.8 wide), plus masonry, planks, wood grain or plaid where it fits.
- At least one **big thrown shadow** (`thrown_shadow`, dark cobalt-ink at about 70%, slightly ragged edge), and a contact shadow under furniture.
- Night sets: pink moonlight on cobalt shadow; actors tinted `(0.78, 0.74, 1.0)`.

## Finish (`kit/finish.old_cartoon`, applied to the whole frame before captions)

1. Soften the ink ~1 px, then an unsharp mask (r5, 60%) for a faint pale rim around strokes.
2. Slow, slight low-frequency mottling of flat fills.
3. Colour channels blurred more than brightness and shifted 2 px off-register (old video chroma).
4. Gentle bloom (0.09).
5. Warm tone, with the blacks lifted to deep brown.
6. Light vignette.
7. Fine brightness-only grain, re-seeded every frame.

## Focus

Backgrounds stay crisp in medium and wide shots. **Behind a close-up the set goes out of focus** (brief): the engine blurs the set layers automatically when the camera is tight, and blurs the foreground layer harder.

## Line weight on screen

Ink stays **3�5 px at 1080 wide at any zoom.** Parts are rasterised at a line multiplier chosen from the camera scale (`engine.line_lw`), so close-ups don't get fat sticker outlines and wide shots don't go hairline.

## Captions

Arial Rounded MT Bold (`ARLRDBD.TTF`) at 94 px, yellow `#ffe21a`, stroke 9 px `#260e08`, centred at y=1450 of 1920, 1–3 words per chunk, broken at punctuation, arriving **dim for 3 frames, then full** (brief). No size pop. Callouts for spoken numbers are 120–210 px at y≈500.
