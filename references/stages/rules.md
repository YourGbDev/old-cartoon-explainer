# Rules learned the hard way (apply at every stage)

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

