# old-cartoon-explainer

A Claude Code skill and pure-Python pipeline for short vertical cartoon explainers in a hand-inked, old-TV-cartoon style. It covers flat salmon-pink caricatures, teeth drawn one by one, stubble, dirty textures, hard cel shadows and big thrown cast shadows, a warm film finish, and bold yellow captions, all cut to a voiceover.

Example episode: **How Napoleon Lost to a Cartoonist** (84 s, 25 shots). Its cast, sets and shot list are in `pipeline/`.

## Install as a skill

Copy or clone this folder into a skills directory:
- this project only: `<project>/.claude/skills/old-cartoon-explainer/`
- every project: `~/.claude/skills/old-cartoon-explainer/`

The agent reads `SKILL.md`, which points to `references/style-bible.md` (the look) and `references/pipeline.md` (the code).

## Run it yourself

```bash
pip install -r requirements.txt        # plus ffmpeg on PATH
cd pipeline
python sheets/design_sheet.py          # palette, cast, heads, sets -> out/design_sheet.png
cp /path/to/voiceover.mp3 audio/vo.mp3
python edit/transcribe.py              # word timings -> edit/words.json
python edit/render.py preview          # one frame per shot -> out/edit_preview.png
python edit/render.py full 7           # -> out/How_Napoleon_Lost_to_a_Cartoonist(_upload).mp4
```

For a new episode, write new cast and set modules (copy the Napoleon ones), then rewrite `edit/shots.py` against the new `words.json`.
