---
name: old-cartoon-explainer
description: Make short vertical (9:16) narrated history and "what if" explainer videos in a hand-inked, old-TV-cartoon style. It covers flat salmon-pink caricatures with crowded features, teeth drawn one by one, stubble and grain textures, hard cel shadows and big thrown cast shadows, a warm film finish, and bold yellow captions. The pipeline is pure Python: every line is a filled ink polygon, characters are cut-out rigs, sets are parallax layers, and the edit is cut to word-level voiceover timings. Use it whenever someone asks for an animated story, history short, explainer, Reel/TikTok/Short cartoon, a "what if" video, or more videos "in this art style", even if they don't name the style.
---

# Old-cartoon explainer

This skill builds a 60–90 second vertical cartoon in one specific look, from story to finished MP4. Everything is drawn in code, so a character redraws identically on every frame. It uses no image models, no stock art and no SVG strokes.

The full pipeline is in `pipeline/`. *How Napoleon Lost to a Cartoonist* is the worked example episode: its cast, sets and shot list are the reference for every API. Read `references/style-bible.md` before drawing anything, and `references/pipeline.md` before writing shots.

## 1. Intake (ask before drawing)

Ask for all of this in one message:
1. **Story:** a true event, a legend, a "what if", or just a topic. For a topic or a bare "what if", pitch 5 one-line ideas and let them pick.
2. **Length:** 60–90 s by default, or a 10 s test scene.
3. **Voice:** they upload their own voiceover, you write a script for them to record (e.g. in ElevenLabs), or captions only with no VO.
4. **Extras:** sound effects, music, and a **style reference** (a screen recording or video of the look they want).

Write scripts to about 3.5 words per second, with a cold-open first line (the hook) and a twist two-thirds of the way in. Offer 3 title options. A recorded voiceover usually runs 20–30% longer than the word count suggests, so always cut to the real audio, never to the script.

## 2. Study the reference (if given)

Crop the video out of the screen recording (`ffmpeg cropdetect`), pull one frame every 4 s, and zoom to pixel level on mouths, hair and textures. List what makes the look: line colour and weight, how shadows are shaped, texture density, caption style. Save one frame as `pipeline/ref/frame.png`. Keep the user's reference out of the repo.

## 3. Build in this order, checking pictures at each step

| Step | Files | Check |
|---|---|---|
| Kit: ink, palette, face, hands, finish | `kit/*.py` | `sheets/hand_test.py`, a kit sheet |
| Cast: one silhouette idea per character, 6–8 heads each | `cast/*.py` (copy `napoleon.py` / `others.py` patterns; `kit/headgen.py` for quick extras) | design sheet |
| Sets: 4 depth layers, thrown shadows | `sets/sets.py` | `sets_all` strip at video size |
| Design sheet | `sheets/design_sheet.py` | **show the user and get a yes** |
| Close-up against the reference | `sheets/closeup.py` (`REF_FRAME=...`) | be honest: "about N% close" plus the top 3 gaps |
| Transcribe the VO | `edit/transcribe.py` | fix misheard names in `FIXES` |
| Shot list | `edit/shots.py` | `python edit/render.py preview` (one frame per shot) |
| Stills of the risky moments | `python edit/frames.py out/x.png 11.4 11.9 ...` | look at every one |
| Full render | `python edit/render.py full 7` | ~1.3 s per frame per core; pull 6–8 frames from the MP4 and look |

Run every script from `pipeline/` (for example `cd pipeline && python edit/render.py preview`). The caches live in `pipeline/cache/`. **Delete a character's cached PNGs after editing its drawing code** (`cache/<key>_*`), and `cache/set_<name>_*` after editing a set. Otherwise you'll be looking at the old art.

## 4. Rules that matter most (each one learned the hard way)

- **No glossy highlights on skin.** Flat red blush patches on the cheeks, noses a tone warmer than the face, and a flat shadow on the side away from the light.
- **Shadows are warm on skin** (orange-red, `#d6604f`), **and cobalt-violet everywhere else.** Add at least one **big thrown shadow** per set (from an off-screen pillar, wardrobe or window bars) plus characters' silhouettes on the wall behind them. Flat pools under objects alone look weak.
- **Texture must survive the downscale.** The sets render at 2000×3000 and are seen at 1080 wide, so grain strokes need to be 2.4–2.8 units wide. Anything at 1.4 disappears.
- **Never blur the background.** The reference keeps backgrounds crisp; depth comes from parallax, not depth of field.
- **Hands:** draw the fingers first, lay the palm fill over their roots, and ink only the palm's outer sides. Use one soft crease per finger, small pale nails, and a fist that is a knuckle ridge with splits. Tick marks on every joint make hands look like stacked boxes.
- **Placed props and parts** (cuffs, crowns, hats on heads) go **along the actual path** (sample the limb's centreline) and need checking in a still. Offsets guessed by eye land on the forehead.
- **Pose for the line being read:** a raised fist beside the head reads as scratching, so use a point. A raised hand should never cover the face.
- **Captions:** 1–3 words, bold rounded font, yellow `#ffe21a` with a thick dark-brown stroke, a small pop on entry, placed lower-middle. Big callouts ("5' 2\"") for numbers the narrator says.
- **Don't re-render the video to check a fix.** Use `preview` and `frames.py`, and only render the full video once the stills look right, or when the user asks for it.

## 5. Delivering

Render the master (CRF 16, large because of the grain) plus an `_upload.mp4` copy (CRF 22, about 160 MB for 84 s). Report: the shot count, what you checked (the frames you actually looked at), and what's missing (SFX/music not supplied, no lip sync, hard cuts only). Tell them which file to edit (`edit/shots.py`) to change timing, framing or expressions.
