# Worked example: a true-crime episode (FICTIONAL)

**Everything here is invented to show the format.** The town, people and events are made up. A real episode fills
the same five documents from real sources (stage 1) and follows every rule in `stages/`.

---

## 1. case.md

```
# The Porch Light Case  (fictional, 1998, the made-up town of Alder Creek)
## Sources (in a real case: court record + 2 newspapers + prosecutor statement)
1. [fictional] Alder Creek Courier, "Search for missing teen enters day 3", 14 Oct 1998
2. [fictional] State v. R. Dunmore, trial transcript summary, 1999
3. [fictional] County prosecutor press release, 22 Mar 1999
## Timeline
- 11 Oct 1998 - Lena (16) reported missing by her stepfather Ray - [CONFIRMED: 1, 2]
- 12 Oct - Ray leads volunteer searches, gives TV interviews - [CONFIRMED: 1, 2]
- 13 Oct - neighbour notices Ray's porch light off every night since the 10th, the first time in years - [SINGLE: 2]
- 19 Oct - phone records contradict Ray's account of the evening - [CONFIRMED: 2, 3]
- 22 Mar 1999 - jury convicts Ray of murder - [CONFIRMED: 2, 3]
## Outcome (record's wording)
- "convicted of second-degree murder", sentenced to 25 years to life; appeal denied 2001 - [2, 3]
## People
| Role | Name use | Alive? | Minor? | Design note |
| Victim, Lena | first name only | no | yes | gentle, respectful design; never caricatured |
| Stepfather, Ray | first name only | yes | no | invented non-likeness look |
| Neighbour, Mrs Ortiz | "a neighbour" | yes | no | invented; private person: no name |
| Detective | "the detective" | unknown | no | invented archetype |
## Era and place details
- 1998: CRT TVs, cordless home phones, pagers, sedans and pickups of the 90s, flannel shirts - [typical of era]
## Open questions
- the porch-light detail has one source: used as "a neighbour told the court..."
## The lesson
- grief has no single look; trust patterns over performances, and report what doesn't add up
```

## 2. Script (about 45 s) and titles

> A father is on the evening news, begging for his daughter to come home.
> His name is Ray. For three days he leads the search through Alder Creek.
> He hands out flyers. He hugs the volunteers. He cries on camera.
> But a neighbour notices something small. Ray's porch light, on every night for years, is off.
> Then the phone records come back. They don't match his story.
> In 1999, a jury convicted Ray of murdering his stepdaughter, Lena.
> The man leading the search knew where she was all along.
> Grief doesn't have one look. Watch the pattern, not the performance.

Claims check: every sentence maps to a CONFIRMED item, except the porch light (SINGLE), which is phrased as the
neighbour's observation. Titles: "He Led the Search for the Girl He Killed" / "How a Porch Light Gave Him Away" /
"The Stepfather Who Cried on Camera". All three are fine for platforms: no gore, no graphic thumbnail.

## 3. Casting table (approved before drawing)

| Character | Build | Silhouette idea | Recognisable feature | Era clothes | Notes |
|---|---|---|---|---|---|
| Ray | huge | broad shoulders, small head | thick moustache, thinning hair | flannel, jeans | invented non-likeness |
| Lena | thin | long hair | yellow cardigan | 90s school clothes | gentle design, appears only in a photo and a flyer |
| Neighbour | short | curly grey hair | big glasses | housecoat | unnamed private person |
| Detective | average | fedora-free 90s: short grey hair | tie loosened, notebook | suit | invented |
| News anchor | average | big 90s hair | microphone | blazer | appears on a CRT TV |

Build with `templates/cast_template.py`, for example
`make('ray', build='huge', hair='short', face='moustache', top='plaid', ...)`.

## 4. Sets (stage 4 blueprints)

Suburban street at night (search scene, porch light), house interior (the TV news moment, the photo on the wall),
police interview room (phone records), courtroom (verdict).

## 5. Shot list (first 12 s, one emotion per shot, an action in every shot)

| t | Clause | Shot | Who / what | Emotion | Action | Camera |
|---|---|---|---|---|---|---|
| 0.0 | "A father is on the evening news" | insert | CRT TV in a dark living room, Ray on screen | grief | TV glow flickers, his shoulders shake | slow push into the TV |
| 2.4 | "begging for his daughter" | close | Ray at the mic, reporters' mics in shot | grief | wipes his eye with his hand | punch-in on "begging" |
| 4.6 | "He leads the search" | wide | street at night, volunteers with torches | neutral | Ray walks toward camera, waving people on | low angle |
| 7.0 | "hands out flyers" | insert | a flyer with Lena's photo, gently drawn | - | a hand takes it | drift |
| 8.8 | "But a neighbour notices" | reaction | neighbour at her window, Ray's dark porch outside | fear | she pulls the curtain aside | over-the-shoulder from behind her |
| 11.0 | "the porch light is off" | insert | the porch light, dead bulb, moths | - | moth bumps the bulb | punch-in |

SFX: TV hum, camera shutter clicks, a sting on "notices", a low drone under the twist.
