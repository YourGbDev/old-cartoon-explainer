# Stage 1: Case research (true stories)

## True crime and real cases

Use this when the story is a real crime, a real victim or a news case.
- **Facts from sources only.** Use court records and reputable news. List the sources for the user, and say what couldn't be confirmed (brief: check every fact).
- **Use the record's words:** "was convicted of", "police say", "pleaded guilty". Never call anyone a killer beyond what the record says.
- **Never draw a real living person (brief).** Perpetrators, family and witnesses who are alive get invented, non-likeness characters: change age, build, hair and clothes, and don't use real photos as reference. Victims get a respectful, softer design: no comedic ugliness, stubble, gold teeth or grotesque mouths. Keep the caricature for neutral side roles.
- **No graphic violence on screen.** Imply it: cut to the door closing, the porch light going out, the police tape. This also keeps the video monetisable.
- **Avoid real identifying details** that aren't in the public record (current addresses, minors' names). When in doubt, generalise.
- **The closing lesson** is about warning signs and awareness ("trust the pattern, not the performance"), never blaming the victim. A brief note on where to get help fits naturally at the end.
- The perspective templates `house_night` and `night_street` are the starting sets for this genre.


## Case research step (before any script)

1. **Gather at least 3 independent, reputable sources:** court records, appeal decisions, police or prosecutor
   statements, and established newspapers or broadcasters. Wikipedia only as a pointer to them. Never rely on forums,
   TikToks or YouTube recaps alone.
2. **Build `episodes/<name>/case.md`** from the template below. Every fact gets its sources, and a status:
   CONFIRMED (two or more sources agree), SINGLE (one source), DISPUTED (sources disagree; say how), or UNCONFIRMED (don't use it).
3. **Dated timeline:** what happened, when, who said what publicly. The "concerned" public behaviour versus what was
   later proven is usually the spine of the story.
4. **Outcome in the record's words:** charged with, convicted of, pleaded guilty to, acquitted, sentence, appeals.
   If there was no conviction, the script can't call anyone guilty.
5. **People list:** for each person, whether they are alive, a minor at the time, or a private person, so casting
   knows who gets an invented non-likeness design and whose name to leave out.
6. **Era details for the art:** year, place, typical cars, phones, TVs, clothes, house style. These are facts too.
7. **Show the user the case sheet** with the open questions, and wait for a yes before scripting.

### case.md template
```
# <Case title>  (year, place)
## Sources
1. <publication, title, date, URL>   2. ...   3. ...
## Timeline
- <date> - <event> - [CONFIRMED: 1, 3]
## Outcome (record's wording)
- <charge / verdict / sentence / appeal> - [sources]
## People
| Role | Name use (full / first only / omit) | Alive? | Minor? | Design note |
## Era and place details
- cars / phones / TV / clothes / housing - [source or "typical of era"]
## Open questions / could not confirm
- ...
## The lesson (awareness, never victim-blaming)
- ...
```
