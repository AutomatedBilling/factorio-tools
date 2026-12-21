# Agent instructions

This folder is Spritemill, a Factorio tool for turning 3D models into entity sprites. It lives in the `factorio-tools` repo. `README.md` is the map. This file is how to work here.

The calibration renderer exists. Run `py -3 make.py` from this folder. Do not download a 3D generator or sign up for a paid API unless the user asks for that later phase.

## What this tool is for

Entity sprites: buildings, vehicles, shadows, and later turntables. Item icons stay in [iconographer](../iconographer). A whole machine is the wrong job for Pillow geometry.

Read these before proposing work:

- [PROJECT_PLAN.md](PROJECT_PLAN.md)
- [docs/RESEARCH.md](docs/RESEARCH.md)
- [docs/FACTORIO_SPRITE_SPEC.md](docs/FACTORIO_SPRITE_SPEC.md)
- [docs/AUTOMATION_PATH.md](docs/AUTOMATION_PATH.md)

Forest Crawler's art notes still apply when the subject is that vehicle:

- [visual-design.md](../../mods/forest-crawler/docs/visual-design.md)
- [picture-options.md](../../mods/forest-crawler/docs/picture-options.md)

## How to render

Blender 4.4 is installed at `C:\Program Files\Blender Foundation\Blender 4.4\blender.exe`. `make.py` drives it headless. Python on this PC is `py -3`.

The first proof is a static original crate, not a 64-facing walker. Color and shadow are separate files. Place the result with `/spritemill-preview` and look at it next to the wooden chest.

Prefer scripted hard-surface models for machines. Use an AI mesh generator only after the rig can make a crate look at home, and only after the user has approved any account or key.

## Sprite rules that do not wait for code

- PNG, RGBA, real transparency.
- High-definition art: 64 PNG pixels per tile, `scale = 0.5`.
- Shadow is its own file with `draw_as_shadow = true`.
- No baked black outline. The game draws one from the alpha.
- No mip strip packed on the right.
- Do not copy a Wube PNG into this repo or into a mod to recolor it.
- Judge the picture in-game at normal zoom. A gallery render is not the test.

## Things to avoid

- Starting with Forest Crawler's body sheet.
- Treating xQc's Roblox or Unreal pipeline as if Factorio loaded 3D meshes.
- Trusting a generator's "transparent" PNG without checking the alpha.
- Running many Blender renders at once on this machine.
- Overwriting a sprite the user has already accepted unless they asked for that file to change.
