# Stage 3: Casting and characters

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

