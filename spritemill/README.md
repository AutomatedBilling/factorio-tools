# Spritemill

An AI-first Factorio art tool. An agent takes a brief, writes or extends the programs that build the model, and renders the 2D sprites the game loads. The working proofs are an original iron crate and a 3×3 dark furnace, both placed by a tiny preview mod.

When a new entity needs a new builder, subject, check, or preview placement, add that program. Do not stop at a one-off picture, and do not hand-edit a PNG.

Spritemill lives in the `factorio-tools` repo, next to [iconographer](../iconographer). Iconographer draws 64×64 item icons. Spritemill is for entity sprites: buildings, vehicles, shadows, and later turntables.

## Render

From this folder:

```
py -3 make.py stone
py -3 make.py furnace
py -3 make.py crate
```

Each command runs Blender 4.4 headless, writes the color and shadow PNGs under `output/`, checks them, and copies them into the preview mod. Add a new subject the same way when the brief is a new entity.

## Review it in the game

The preview mod is [mods/spritemill-preview](../../mods/spritemill-preview). Enable **Spritemill Preview**, load a save, and run:

```
/spritemill-preview
```

That places the chest row, an electric furnace beside the dark furnace, the cobble furnace, then the stock stone furnace beside the kiln, dome, and hearth. Judge them at normal zoom. Restart Factorio after a sprite rebuild.

## Read these first

- [PROJECT_PLAN.md](PROJECT_PLAN.md) — goal, do-not list, success criteria, and the phased path
- [docs/RESEARCH.md](docs/RESEARCH.md) — Wube Friday Facts, modder Blender recipes, and xQc's AI 3D workflow
- [docs/FACTORIO_SPRITE_SPEC.md](docs/FACTORIO_SPRITE_SPEC.md) — the file contract a sprite has to meet
- [docs/AUTOMATION_PATH.md](docs/AUTOMATION_PATH.md) — what an agent can own, and what still needs a look in-game
- [GROK.md](GROK.md) — how to work in this folder

## Machine notes

- Blender 4.4: `C:\Program Files\Blender Foundation\Blender 4.4\blender.exe`
- Python: `py -3`
- Game install: `C:\Program Files (x86)\Steam\steamapps\common\Factorio`

Do not copy Wube PNGs into this folder. The preview comparison image reads the wooden chest from the local install and stays in `.preview/`.

## Related local notes

- [Forest Crawler visual design](../../mods/forest-crawler/docs/visual-design.md)
- [Forest Crawler picture options](../../mods/forest-crawler/docs/picture-options.md)
- [Icon creation](../../docs/icon-creation.md)
