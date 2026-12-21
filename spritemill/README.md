# Spritemill

A Factorio art tool that turns 3D models into the 2D sprites the game loads. The first working proof is an original iron crate, rendered in Blender and placed by a tiny preview mod.

Spritemill lives in the `factorio-tools` repo, next to [iconographer](../iconographer). Iconographer draws 64×64 item icons. Spritemill is for entity sprites: buildings, vehicles, shadows, and later turntables.

## Render the crate

From this folder:

```
py -3 make.py
```

That runs Blender 4.4 headless, writes `output/iron-crate.png` and `output/iron-crate-shadow.png`, checks the PNGs, and copies them into the preview mod.

## Review it in the game

The preview mod is [mods/spritemill-preview](../../mods/spritemill-preview). Enable **Spritemill Preview**, load a save, and run:

```
/spritemill-preview
```

That places a wooden chest, an iron chest, and the iron crate in a row. Judge them at normal zoom. Restart Factorio after a sprite rebuild.

## Read these first

- [PROJECT_PLAN.md](PROJECT_PLAN.md) — goal, non-goals, success criteria, and the phased path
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
