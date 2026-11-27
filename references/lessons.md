# Lessons log (read at the start; append after every episode)

Format: date - episode - what went wrong - the fix - where the fix now lives (code or rule). Keep each entry short.
When a lesson is fixed in code and covered by a check, mark it "(checked)", so agents know a check will catch it.

- 2026-11-27 - Napoleon - Face close-ups suggested 55% closeness to the reference; whole shots were 35-40%. Fix: always
  compare whole shots and a contact sheet of the full reference, not just faces. (rule: SKILL.md workflow step 3)
- 2026-11-27 - Napoleon - The first cut followed the art rules but skipped the brief's structure (hard cuts, 3.4 s
  shots, no inserts, no SFX). Fix: engine whips, 30 fps, the brief checker. (checked: render.py check)
- 2026-11-27 - Napoleon - Read "faces change every 0.3-0.8 s" as switching emotions, which looked like flicker. Fix:
  one emotion per shot, life inside it. (checked: the checker flags emotion switching)
- 2026-11-27 - Napoleon - Mirrored right hands folded back over their sleeves across the whole cast. Fix: hand()
  angle = finger direction for both sides. (checked: sheets/arm_sheet.py, sheets/hand_audit.py)
- 2026-11-27 - Napoleon - Texture strokes under about 2.4 units disappeared at 1080 wide. Fix: the grain width rule.
- 2026-11-27 - Napoleon - Stale caches hid fixes. Fix: code-hash cache names. (checked: kit/cachever.py)
- 2026-11-27 - Napoleon - Battlefield and other sets were mostly empty sky. Fix: "fill the world, not the sky".
- 2026-11-27 - templates - The street and house sets broke world logic (side-on car on a receding road, floating
  lamp, mailbox in the road, slab houses). Fix: kit/ground.py and the world-logic rules. (checked: ground.check;
  the templates still need rebuilding)
- 2026-11-27 - extras - A woman's dress hem was read as legs, which broke the walk. Fix: stricter leg detection and a
  glide walk for long dresses.
- 2026-11-27 - skill - Instructions grew into one long file. Fix: split by stage (references/stages/), fixed self-test (pipeline/selftest.py). (checked: selftest)
