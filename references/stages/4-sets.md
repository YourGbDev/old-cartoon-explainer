# Stage 4: Sets and the world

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


## Set library: true-crime blueprints on the shared ground

Each blueprint is a layout in metres (x right, y up, z depth; camera at z = 0). Build it with `kit/ground.py`:
register every object with `Scene.add`, run `ground.check`, and open the `ground.sense_sheet`. The current
`house_night` / `night_street` drawings in `sets/perspective.py` predate this; rebuild them from these blueprints.

**Suburban street (night or day).** Camera x 0, height 1.6, on the road centre. Road |x| < 3.5 (heading z, dashed
centre line). Kerbs 0.15 high at |x| 3.5. Pavements |x| 3.65-5.5 with joints every 1.5 m. Lawns 5.5-10, picket
fence 0.9 m at |x| 5.6 with gaps for driveways. Houses from |x| 10, 8 m wide with 3 m gaps, eaves 5-6 m, pitched
roofs. Each house has a door (2.1 m) with two steps, ground and upper windows (sill 0.9 m), and a driveway (3 m wide)
from the kerb. Mailbox (1.1 m) at the pavement edge beside each driveway; trash cans at the kerb. Streetlamps (6 m,
arm over the road) every 22 m at |x| 4.0, each with a ground pool of light. Telegraph poles (8 m) every 30 m on one
side, with sagging wires. Parked cars at the kerb, x 1.6-3.4, running along z (you see their rear). Trees in some
lawns.

**House interior (living room).** Camera height 1.45, f about 700. Room x -2.6..2.6, z 0.3..6.5, ceiling 2.7.
Window on the left wall (sill 0.9, z 2.2-3.6); the moonlight patch is projected from the window corners along the
moon direction onto the floor. Door on the right wall (2.1 m, z 3.6-4.5), with warm light under it if the hall is
lit. Sofa against the back wall (seat 0.45, back 0.9). Side table (0.55) with a lamp on it, plus its glow pool. CRT TV
on a cabinet against the left wall facing the sofa. A rug, skirting boards, floorboards along z. Family photo and
calendar on the wall (support='wall').

**Police interview room.** Box room 3 x 4 m with a table (0.75) in the centre and two chairs, a two-way mirror on
one wall, one overhead light (a pool on the table), a door with a small window, a camera in a top corner.

**Courtroom.** The judge's bench raised 0.6 m at the back, witness box beside it, counsel tables in front, a gallery
rail, rows of benches toward the camera, flags, high windows throwing light shafts.

**Newsroom / TV studio.** A desk with two anchors, a backdrop screen showing the case photo, studio lights.
Shoot it as a TV inside a living room for "on the evening news" moments.

**Woods at night (search scene).** Ground with leaf litter, tree trunks at random but non-overlapping (x, z) with
varied girth, searchers' torch beams as flat cones, police tape between two trunks at 1 m.

**Motel / diner exterior.** A single-storey row of doors with numbers, a parking lot with cars nose-in (perpendicular
to the building), a tall neon sign on a pole, a payphone for pre-2005 cases.

Era pack: pick cars, phones, TVs and clothes for the case year from the case sheet's era section.
