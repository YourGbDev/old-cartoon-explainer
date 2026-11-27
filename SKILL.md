---
name: old-cartoon-explainer
description: Make short vertical (9:16) narrated story, history and "what if" videos that look like an old hand-inked cartoon cel, drawn fully in code. That means flat salmon-pink caricatures with crowded features, teeth drawn one by one, tick-and-dot textures, two-tone hard light, a warm film finish, fast whip-cut editing, sound effects and bold yellow captions. Use it whenever someone asks for an animated story, history short, explainer, Reel/TikTok/Short cartoon, a "what if" video, or more videos "in this art style" or "like the Napoleon one", even if they don't name the style.
---

# Old-cartoon explainer

`references/brief.md` is the **spec**: the original brief from the creator of the reference style, kept verbatim. Read it first, every time. This file says how `pipeline/` implements the brief, and what testing taught us. If they disagree, the brief wins (unless the user says otherwise).

The worked example is *How Napoleon Lost to a Cartoonist*: `pipeline/cast`, `pipeline/sets`, `pipeline/edit/shots.py` (the full 84 s episode, made before the structure rules were followed) and `pipeline/edit/shots_test.py` (a 15 s cut that **does** follow them; copy its patterns). Read `references/style-bible.md` before drawing and `references/pipeline.md` before writing shots.

## Self-improvement (do this every episode)

- **At the start:** read `references/preferences.md` (the user's taste and decisions) and `references/lessons.md`
  (what went wrong before and how it was fixed). They outrank defaults in this file.
- **During:** when the user corrects something, states a preference, or approves an approach, add it to
  `preferences.md` straight away, in their terms, with the reason.
- **At the end:** append one line per problem to `lessons.md` (date - episode - problem - fix - where the fix lives).
  If a fix belongs in code, put it in code and add a check that would catch it again. A lesson backed by a check
  beats a lesson as text. Then commit and push, so every agent starts from the improved skill.
- **Fix the class, not the instance:** when one example is wrong (one hand, one prop), search for every case of the
  same mistake before reporting.

## Quick start

```
cd pipeline
python new_episode.py <name> --set house_night      # creates cast/<name>.py + edit/shots_<name>.py, runs QA
SHOTS=shots_<name> python qa.py                     # one report: brief check, blank faces, arm/hand/view sheets
SHOTS=shots_<name> python edit/render.py preview    # one still per shot
SHOTS=shots_<name> python edit/render.py full 7     # render (master + upload copy)
```
Settings (font, fps, sizes, caption colours, VO path) live in `pipeline/config.py`; env vars `OCE_FONT`, `OCE_FPS`,
`OCE_VO` override. Caches are versioned by a hash of the drawing code, so editing a character, set or prop
re-renders it automatically (old versions: `python -c "import config; from kit.cachever import prune; print(prune(config.CACHE))"`).

## Workflow (the brief's `<start>`, with checks)

1. **Inputs:** story (or pitch 5 ideas), length, voice, SFX pack, reference frames. Ask in one message.
2. **Script and 3 titles.** Write to the brief's structure, fact-check, and list anything unconfirmed. **Wait for a yes.**
3. **Reference study** (if given): full size plus pixel zooms, and a contact sheet of the *whole* video. Judge cinematography, light and crowds, not just faces. Close-ups alone made us overestimate closeness (55% on faces, 35–40% on whole shots).
4. **Kit, cast and sets.** Every story gets a **new cast and new sets** (brief gotcha). Reuse the kit, never the characters.
5. **Design sheet** (`sheets/design_sheet.py`) plus a close-up next to the reference (`sheets/closeup.py`) with an honest percentage and the top gaps. **Wait for a yes.**
6. **VO timings:** `edit/transcribe.py`, then fix misheard names in `FIXES`.
7. **Shot list:** one shot per clause, each with a subject, expression, action and camera move. Then run `python edit/render.py check` until it prints OK, and `python edit/render.py preview` for the contact sheet. Look at every frame, fix, and re-check. **Show the contact sheet and wait for a yes.**
8. **Test cut first:** render about 15 s (`SHOTS=shots_test`), look at pulled frames *at the whips* and at the reactions, then render the full video. A 15 s render takes about 5 min on 8 cores; 85 s takes about 25 min.
9. **Report** what came out weaker than planned, honestly.

Run everything from `pipeline/`. Choose the shot module with the `SHOTS` env var. Caches refresh themselves when drawing code changes (`kit/cachever.py`); if you edit data a cache can't see (an image file, a config value read at draw time), delete the matching `cache/*` files.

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

## World logic: every set must make sense

A set is a real place, not a backdrop of shapes. The first true-crime templates broke this: a car drawn side-on on a
road running straight away from us, one floating streetlight with no base, a mailbox standing in the road, houses as
flat slabs with no doors or roofs, a moonlight patch that did not line up with the window. The cause was drawing
each object separately by eye. The rules:

1. **Plan the place as a map first.** Lay out the road, kerbs, pavements, gardens, houses, driveways, lamps and parked
   cars from above, plus the camera position and every light source. Then draw the camera view from that plan.
2. **One shared ground** (`kit/ground.py`). Place every object in real METRES (x right, y up, z depth) and draw it
   through one `Camera`; stand actors on the same ground with `cam.actor(x, z)`, which returns (x, y, s) for `Actor`.
   Scale, spacing and orientation then come out right by construction. Primitives: `face`, `box`, `ground`,
   `ground_ellipse`, `disc`, `line3`, `contact`. Register every object with `Scene.add(kind, box, draw, support=...,
   heading=..., source=...)` so the checks can read the layout. Put everything an actor can touch on ONE layer whose
   depth equals the shot's `cam_depth`, or feet will skate when the camera moves.
3. **Grounded:** every object touches the ground or declares what holds it (`support='wall'` on a registered wall
   plane, `support='on:table'`) and gets a contact shadow. Poles have bases; furniture stands on legs.
4. **Real scale:** measure against a 1.75 m person. Door about 2.1 m, window sill about 0.9 m, car 4.5 m long and
   1.45 m high, streetlamp 5-7 m, mailbox 1.1 m, sofa seat 0.45 m, house eaves 5-6 m.
5. **Faces the right way:** vehicles run along the road (on a road going away from the camera you see their back or
   front, never their side); furniture faces into the room; a sofa backs onto a wall.
6. **Placed where it belongs:** lamps and mailboxes on the pavement, a mailbox at the end of a driveway, cars at the
   kerb, a bedside lamp on a table, the TV facing the sofa.
7. **Repeated things recede:** lamps, telegraph poles, trees and fence posts at even spacing, shrinking toward the
   vanishing point.
8. **Buildings read as buildings:** doors with steps, windows on real floors, roofs with overhang, gaps and driveways
   between houses, varied heights, fences and front gardens. No flat slabs.
9. **Every light has a visible source:** a lamp throws a pool beneath it; a window's patch on the floor follows the
   direction from the moon or sun through that window; lit windows mean someone is home.
10. **Era and place are facts too:** a 1999 case gets 1999 cars, TVs, phones and clothes. Verify them like the story.

**Make-sense check:** `ground.check(scene)` flags floating objects, wrong scale, vehicles not aligned with the road or
off it, lamps and mailboxes off the pavement, a mailbox not at a driveway, unevenly spaced lamps or poles, light
patches with no source, and houses with no door. `ground.sense_sheet(scene, set_img, path)` saves the set with 1.75 m
person rulers at several depths, a top-down map with the camera's view cone, and the problem list. Open it for every
new set.

**Status:** the module and its rules are written, and the checks are unit-tested (they catch a side-on car and a
floating lamp). The street and house templates in `sets/perspective.py` were drawn BEFORE this system and still break
these rules. Rebuild them on `kit/ground.py` before using them, and wire the sense sheet into `qa.py` for ground sets.

## Casting step (new characters every episode)

The brief requires a new cast for every story; reusing one makes a channel look mass-produced.
1. Before drawing, write a casting table for the user's approval. For each person: who they are, their build (one
   huge, one thin, one short across the cast), the silhouette idea, the one feature you would recognise from across a
   room, era-correct clothes, and for real people a non-likeness note (invented look; respectful design for victims).
2. Build them with the archetype builder (`templates/cast_template.py`) or with bespoke heads for leads.
3. Keep a cast registry (planned: `casts.json`). Record each approved character's spec per episode (build, hair, hair
   colour, hat, face, glasses, nose, top, colours), and reject a new character that matches an old one on most fields.
   Never import a character module from another episode; only the kit carries over.

## Building a new cast

`templates/cast_template.py` assembles characters from an archetype spec: build ('huge' | 'average' | 'thin' |
'short'), hair ('short' | 'long' | 'bald' | 'bun' | 'mullet' | 'curly'), hat (None | 'cap' | 'fedora' | 'beanie' |
'police'), face ('beard' | 'moustache' | 'stubble' | 'clean'), glasses, nose ('bulb' | 'long' | 'hook'), age 0-2,
gold teeth, top ('plaid' | 'knit' | 'plain' | 'suit' | 'uniform'), colours and hairy arms. Each character gets 8
expressions, 7 arm poses (including hand-to-mouth), and back, three-quarter, profile and walk views automatically.

## True crime and real cases

Use this when the story is a real crime, a real victim or a news case.
- **Facts from sources only.** Use court records and reputable news. List the sources for the user, and say what couldn't be confirmed (brief: check every fact).
- **Use the record's words:** "was convicted of", "police say", "pleaded guilty". Never call anyone a killer beyond what the record says.
- **Never draw a real living person (brief).** Perpetrators, family and witnesses who are alive get invented, non-likeness characters: change age, build, hair and clothes, and don't use real photos as reference. Victims get a respectful, softer design: no comedic ugliness, stubble, gold teeth or grotesque mouths. Keep the caricature for neutral side roles.
- **No graphic violence on screen.** Imply it: cut to the door closing, the porch light going out, the police tape. This also keeps the video monetisable.
- **Avoid real identifying details** that aren't in the public record (current addresses, minors' names). When in doubt, generalise.
- **The closing lesson** is about warning signs and awareness ("trust the pattern, not the performance"), never blaming the victim. A brief note on where to get help fits naturally at the end.
- The perspective templates `house_night` and `night_street` are the starting sets for this genre.

## Rules learned the hard way

- **One emotion per shot. The body and the world carry the shot, not the face.** Measured on the creator's reference: real shots run about 2–3 s (holding 5–7 s while an action plays out), a character keeps one emotion for the whole shot and changes once on the key word, and faces stay alive with tears, quivers and blinks. What changes every second is an action: a step, a sip, a raised hand, a fire spreading, a crowd filling in. Our first test cycled emotions every 0.5 s and read as repetitive flicker.
- **Fill the world, not the sky.** At the usual framing nearly the whole 1600×2400 set is on screen, so put the horizon high (about y 960) and give every band of the frame content. Use the place's real history as the dressing list. Austerlitz (`sets/field2.py`): sun rays through fog, a village with an onion-domed church, a windmill, poplars, enemy lines on the ridge, our columns with banners, a frozen pond, the command tent, the tricolour, a wagon, the cannon. Waterloo is the same layout with rain, mud, a walled farm and redcoats. Interiors get the objects of the trade: the throne hall's carpet, eagle standards, N wreath and chandelier; the studio's drying prints, etching press and crumpled sketches; a crowd at the print-shop window. Little figures need either a face turned to us or the back of a head, never a blank oval.
- **Establishing and opening shots need the most detail.** They're the hook. A blob island and a floating head on a bed looked "too poor". Draw the place as a story (St Helena: cliffs, Longwood with one lit window, a British guard ship, a flag), and draw the body under the blanket rather than just a head on a pillow (`edit/sthelena.py`, `edit/deathbed.py`).
- **Follow the structure rules, not just the art rules.** The first Napoleon cut nailed the drawing but ignored the structure (hard cuts, 3.4 s shots, faces held for seconds, no inserts, no sound) and felt staged. The 15 s test, built to the brief, feels alive with the same art.
- **No glossy highlights on skin.** Use flat blush patches, noses a tone warmer, and a flat shade on the side away from the light. In warm light skin shade is orange-red; in cool or night scenes, tint the actors (`tint=`) rather than mixing magenta into the skin.
- **Texture must survive the downscale.** The sets are 2000×3000 world px seen at 1080 wide, so grain strokes need to be 2.4–2.8 units wide.
- **At least one big thrown shadow per set,** plus the character's silhouette on the wall (`shadow=WALL`).
- **Hands:** draw the fingers first, lay the palm fill over their roots, and ink only the palm's outer sides. Use one soft crease per finger, small pale nails, and a fist that is a knuckle ridge. **`hand(..., ang)` means the screen direction the fingers point, for lit and mirrored hands alike.** `hand()` handles the mirror itself, so never add `+π` anywhere. That bug once flipped every right hand back over its sleeve, and the extras' right hands too. The relaxed pose keeps the fingers together and gently curled; a fan of fingers reads as a claw.
- **No floating hands:** every hand hangs from a sleeve. Extras get real arms through `arm()`, not bare `hand()` calls beside the body.
- **`python qa.py` runs every check below in one go and writes `out/<NAME>_qa.md`.** Open every image it lists.
- **Two hand checks after any change to hands, arms or bodies:**
  - `python sheets/arm_sheet.py` shows every arm pose and every body of every character.
  - `SHOTS=<module> python sheets/hand_audit.py` crops every visible hand from every shot, at screen size.

  Look at both. One bad hand usually means a whole side or a whole character is wrong. Salutes, waves and raised hands must not cover the face.
- **Part canvases are padded** (`kit/rig.PAD`, 320 units), so pointing arms and raised props aren't clipped at the character's nominal edge.
- **Props held or placed** (cuffs, crowns, tapes) go along the real limb path or just below the hands. Check them in a still: a tape at hand height crossed the doctor's mouth.
- **Pose for the line being read.** A raised fist beside the head reads as scratching it, so use a point.
- **Tight close-ups hide acting:** pull wider when the body does something.
- **Review motion with a strip, not one still:** render 4 frames across every shot (see the snippet in `references/pipeline.md`), because a single still can't show whether a shot acts or flickers.
- **Don't re-render the whole video to check a fix.** Use `check`, `preview` and `edit/frames.py`, then a 15 s test, and only then the full render.

## Delivering

The master (CRF 17) plus an `_upload.mp4` (CRF 22, about 28 MB per 15 s). Report: shot count, the `check` numbers, which frames you looked at, and what's weaker than planned (for example: no lip sync, synthesised SFX instead of a pack, smoke hidden behind an actor). Tell them `edit/shots*.py` is where timing, framing and expressions live.
