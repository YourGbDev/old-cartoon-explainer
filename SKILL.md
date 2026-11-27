---
name: old-cartoon-explainer
description: Make short vertical (9:16) narrated true-crime, history and "what if" videos that look like an old hand-inked cartoon cel, drawn fully in code. That means flat salmon-pink caricatures with crowded features, teeth drawn one by one, tick-and-dot textures, two-tone hard light, a warm film finish, fast whip-cut editing, sound effects and bold yellow captions. Use it whenever someone asks for an animated story, a true-crime or real-case short, a history short, an explainer, Reel/TikTok/Short cartoon, a "what if" video, or more videos "in this art style" or "like the Napoleon one", even if they don't name the style.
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

## Stages (open the file for the stage you are in; each one ends at a user approval)

| # | Stage | File | You show the user |
|---|---|---|---|
| 0 | Inputs: story or 5 pitches, length, voice, SFX pack, reference | `references/brief.md` `<inputs>` | the questions, in one message |
| 1 | Case research (true stories) | `references/stages/1-research.md` | `case.md` with sources and open questions |
| 2 | Script and three titles | `references/stages/2-script.md` | script + claims check + titles |
| 3 | Casting and characters | `references/stages/3-casting.md` | the casting table, then the design sheet |
| 4 | Sets (world logic, shared ground, blueprint library) | `references/stages/4-sets.md` | the sets with their sense sheets |
| 5 | Shot list, acting, camera, light | `references/stages/5-shots.md` | the shot list + contact sheet |
| 6 | QA, 15 s test, render, delivery | `references/stages/6-qa-render.md` | the video + what came out weaker |

Always open: `references/stages/rules.md` (rules learned the hard way), `references/preferences.md` and
`references/lessons.md`. The look: `references/style-bible.md`. The code: `references/pipeline.md`. A complete worked
example of a true-crime episode (fictional): `references/example-true-crime.md`. History example: the Napoleon
files in `pipeline/` (`edit/shots_test.py` is the model cut).

**After any change to the skill or pipeline:** `cd pipeline && python selftest.py` must print `SELFTEST PASS`.
