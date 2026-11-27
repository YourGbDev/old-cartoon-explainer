# Stage 6: QA, render and delivery

## Delivering

The master (CRF 17) plus an `_upload.mp4` (CRF 22, about 28 MB per 15 s). Report: shot count, the `check` numbers, which frames you looked at, and what's weaker than planned (for example: no lip sync, synthesised SFX instead of a pack, smoke hidden behind an actor). Tell them `edit/shots*.py` is where timing, framing and expressions live.

## Checks before showing anything

- `SHOTS=shots_<name> python qa.py`: the brief check, blank faces, the arm/body sheet, the hand audit and the views
  sheet, all in one report. Open every image it lists.
- For each shared-ground set: `ground.check(scene)` must be empty, and open the sense sheet.
- `python edit/render.py preview`: one still per shot. Show it and wait for a yes.
- Render a 15 s test before the full video.

## Fixed test case (re-run after EVERY change to the skill or pipeline)

`python selftest.py` (in `pipeline/`) must print `SELFTEST PASS`. It checks that:
1. the camera demo (`edit/shots_demo.py`: walk, over-the-shoulder, low and high angle, back view) passes the brief checker;
2. the 15 s Napoleon test (`edit/shots_test.py`) passes the brief checker;
3. the shared-ground checker still catches a side-on car, a floating lamp, a mailbox off the pavement and a light
   pool with no source, and passes a correct mini street;
4. every character's arm poses and views still rasterise, and no face is blank.
If a change breaks it, fix the change, not the test. When you learn a new lesson, add a case for it here.
