# Spritemill

Run commands from this directory. Shared paths, rendering and sprite validation live in [core](core/). Browse [buildings](buildings/README.md), [vehicles](vehicles/README.md), [doodads](doodads/README.md), [textures](textures/README.md) and [regression checks](tests/).

Spritemill turns scripted Blender models into original Factorio entity sprites. It supports static bundles, the south-facing Auger cycle and the Forest Crawler vehicle exporter. Change the builder, not the PNG. Standalone item icons belong in [Iconographer](../iconographer).

**Start here:** [current designs and open decisions](PROJECT_PLAN.md) · [art direction and approval steps](AGENTS.md) · [sprite contract](docs/standards/FACTORIO_SPRITE_SPEC.md). A saved image is not evidence of approval.

## Development workflows

Choose [buildings](docs/workflows/BUILDINGS.md), [textures](docs/workflows/TEXTURES.md), [doodads](docs/workflows/DOODADS.md) or [vehicles](docs/workflows/VEHICLES.md) by the deliverable. The [agent guide](AGENTS.md) connects the workflows to shared standards. See [rendering](docs/standards/RENDERING.md) and [review and handoff](docs/standards/REVIEW_AND_HANDOFF.md) for common steps.

## Browse the work

Open [the local gallery](examples/index.html) in Chrome or browse [the example folders](examples/README.md) directly. The [Workshop](doodads/README.md) covers reusable linkages and mounting. See the [texture library README](textures/README.md) for selection rules and the [review gallery](textures/index.html) for current statuses. The [finish guide](docs/standards/MATERIALS.md) explains how to apply finishes. For each new doodad, building or vehicle, save the design in [briefs/](briefs/) before modeling.

## First run

Run from `spritemill/` with Python 3.10+ and Pillow. Tested on Python 3.11, Pillow 11.1 and Blender 4.4.3. Use `python3` in place of `py -3` where appropriate. Blender supplies its own `bpy`; do not install it into system Python.

```
py -3 -m pip install -r requirements.txt
py -3 check.py
py -3 -m unittest
py -3 make.py --help
```

These checks need neither Blender nor Factorio. `check.py` validates saved bundles, not whether their models still render identically. A bare `make.py` shows help; use `make.py furnace` for the old default.

## Render and review

Run **one Blender job at a time**. Use a draft first:

```
py -3 make.py drum --draft
py -3 make.py swatches --draft
```

`--draft` confines results to `.preview/`. Omit it **only when updating the named output is intended**. A normal entity render replaces `output/<stem>.png`, `-shadow.png`, `-icon.png` and `.lua`, and copies them to the external preview mod if present. The icon is a 64×64 thumbnail for testing. `swatches` only writes a local preview. The `crawler` exporter instead targets the Forest Crawler checkout directly.

- `py -3 make.py sheet` and `py -3 make.py steel-sheet` compose the current review rows from saved bundles without rendering. With `--draft`, all the row's bundles must already exist in `.preview/drafts/`.
- Comparisons use local game art and stay under `.preview/` (ignored by Git). If stock graphics are missing, entity renders skip the comparison; sheets require them. Do not vendor stock art.
- To judge scale, shadow and collision, restart Factorio after a normal render, enable **Spritemill Preview**, load a test save and run `/spritemill-preview` at normal zoom. The mod is a sibling project, not part of this checkout. Copying graphics and Lua does not register a new prototype or change the placement row.

### Doodad Workshop

Use [doodads/](doodads/README.md) to build and preview reusable 3D mechanisms before installing them in a model. From this folder, `py -3 -m doodads --list` lists examples. `py -3 -m doodads yoke --animate` renders the assembled Scotch yoke under `.preview/doodads/`. No publication step, game installation or preview mod is involved. A new doodad starts as an untextured grayscale model; review that standalone image before adding finishes.

### Forest Crawler exporter

Run from `spritemill/`, one command at a time:

- `py -3 make.py crawler --draft` renders 16 directions under `.preview/crawler-16/` only. `headings.png` shows the turning cab over a fixed ring without legs.
- `py -3 make.py crawler` renders and validates 64 directions, then replaces the generated graphics and `crawler-sprites.lua` in `../../mods/forest-crawler/`. Inspect `.preview/crawler-64/headings.png`. Only the mod needs to ship these assets.
- `py -3 tests/check_crawler.py` checks the installed PNGs and metadata and exercises both startup modes using base and a temporary mod copy. `--graphics` runs graphical benchmarks on disposable saves and writes day and night captures to `.preview/crawler-game/`. Requires Factorio 2.1 and a working display for captures. No player saves or settings are used.

`vehicles/forest_crawler/crawler_render.py` turns the rigid cab and base separately. `vehicles/forest_crawler/crawler_export.py` packs each layer with one crop and offsets elevated color separately from ground shadows. Keep the lens positions in the same frame order. Leg parts are 128 px/tile, with color above shadow and enough overlap to hide seams. The mod chooses a single base direction or the entire sheet via a startup setting.

### Forest Crawler studies

Render the [faceted cab and headlights](briefs/vehicles/forest-crawler.md) with `py -3 make.py crawler-v3 --draft`. Compare `.preview/drafts/forest-crawler-v3-game-size.png` and `forest-crawler-v3-review.png`. Substitute `v2` for the round roof. Both run independently of the original review row.

All walkers in `vehicles/forest_crawler/crawlers.py` are static, south-facing and draft-only. To reproduce the three original studies, run sequentially:

```
py -3 make.py fiddler --draft
py -3 make.py shore-crab --draft
py -3 make.py hermit --draft
py -3 make.py crawler-sheet --draft
```

In `.preview/drafts/`, compare `crawler-game-size.png` (finished sprite processing at 32 screen pixels per tile) and `crawler-blockouts.png` (close-ups from the higher-resolution Blender passes at 128 pixels per tile). The sheet command reuses the draft bundles and their `-detail.png` previews. These are whole-walker poses for choosing a design, not the separate hip ring, turning cab and leg parts needed by the mod.

### Helve assembler preview

The accepted [2×2 Helve assembler](examples/index.html#helve-assembler) uses the [V2 rebuild steps](briefs/buildings/one-tile-assembler.md). The sibling Spritemill Preview mod needs `require("helve-preview").register()` in data.lua and `require("helve-preview").commands()` in control.lua once. Running `py -3 buildings/helve/helve_sizes.py` installs the adapter, tall sheets and shadow there. Restart Factorio. Use `/spritemill-helve` on a test map or add `compare` for the original footprint comparison.

### Burner mining drill previews

The south-facing Auger is an accepted proof of concept, both idle and working. `py -3 make.py auger-working --draft` renders the working cycle in a single Blender session and writes two sheets, Lua and looping GIFs under `.preview/drafts/`. Omit `--draft` to update the working assets and install both states. The approved idle files are not regenerated by this command.

`buildings/miners/auger.py` positions each linkage from an absolute phase. Three turns of the flywheel drive two turns of the screw over 120 frames. `buildings/miners/auger_animation.py` uses a shared crop per layer and a single ground line. The 10×12 atlases contain time frames, **not** different directions. Regenerate just the local previews from saved sheets with `py -3 -c "import make; make.auger_animation.preview(make.OUTPUT, make.PREVIEW)"`.

To compare stock, blockout and static without publishing:

```
py -3 make.py auger --draft
py -3 make.py auger-static --draft
py -3 make.py auger-sheet --draft
```

Review `.preview/drafts/auger-game-size.png` and `auger-review.png`. `py -3 make.py auger-static` replaces the idle bundle and installs both states and `preview_mod/auger-preview.lua` into the sibling preview mod. That mod needs `require("auger-preview").register()` in `data.lua` and `require("auger-preview").commands()` in `control.lua` once.

Restart Factorio and run `/spritemill-auger` in a test save, four tiles north of an open ore patch. It places a south-facing stock drill on the left and the Auger on the right, refusing occupied sites. Fuel both with coal and put chests at the outputs. Only the working Auger should turn. This is a visual test, not a new craftable item.

`py -3 tests/check_auger.py` uses headless Factorio on Windows to check placement, direction, unfueled and working status, delivery and blocked output in a temporary world. Add `--installed` to test a copy of the full preview mod instead of the standalone bundle. Neither command loads a player save or evaluates the visuals.

The three [miner studies](briefs/buildings/burner-mining-drill.md) are draft-only. Render in order, then assemble the review sheet:

```
py -3 make.py auger --draft
py -3 make.py walking-beam --draft
py -3 make.py bite-wheel --draft
py -3 make.py miner-sheet --draft
```

Open `.preview/drafts/miner-game-size.png` (32 screen pixels per tile) and `miner-blockouts.png` (4× enlarged). The reference is the first south-facing frame of the local drill with its own shadow. These are static comparisons, not in-game captures. The builders are in `buildings/miners/miners.py`, with reusable mechanical parts in `core/ironwork.py`. No mod changes are needed to review the sheets.

### Optional environment variables

- `BLENDER_EXE`: full executable path. Defaults to `blender` on PATH, then `C:\Program Files\Blender Foundation\Blender 4.4\blender.exe`.
- `FACTORIO_ROOT`: game directory containing `data/base/`. Defaults to `C:\Program Files (x86)\Steam\steamapps\common\Factorio`.
- `SPRITEMILL_MOD`: preview mod directory containing `info.json`. Defaults to `../../mods/spritemill-preview` relative to this folder.

## Where to change things

1. Record the brief before modeling. The first 3D models are untextured grayscale machines. After that construction is accepted, consult the [finish library](textures/index.html) and [review policy](textures/README.md). Add needed shaders to `textures/materials.py` and its `BUILDERS` mapping.
2. Add a builder in `buildings/furnaces/furnaces.py`, `buildings/furnaces/steel.py` or a new model module. Register it in that module's `BUILDERS`; connect new modules in `rig.entity_builders()`. The calibration models live in `core/rig.py`.
3. Register the CLI key, filename stem and profile in `core/subjects.py`. Profiles define reference tier, frame, lighting and bottom alignment. Review rows are separate selections. For a new reference tier, also supply stock shifts and layout in `core/preview.py`.
4. `make.py` runs `core/rig.py` in Blender with fresh temporary passes. `core/sprites.py` crops and aligns layers, makes the thumbnail and generates Lua. `check.py` validates before publication. Historical `output/*-raw.png` and `rig-meta.txt` are archived inputs from earlier work, not live build state.
5. Test a draft and compare it in the game when ready. Keep the four final files together. Update [the handoff](PROJECT_PLAN.md) when a decision changes and the [relevant workflow or standard](AGENTS.md#choose-a-workflow) when feedback identifies a recurring issue.

Texture lookup: [texture dictionary](docs/texture-dictionary/index.html). See the material standard in [MATERIALS.md](docs/standards/MATERIALS.md).

Background: [research sources](docs/research/RESEARCH.md) and [automation rationale](docs/research/AUTOMATION_PATH.md). These are historical context, not the current task list.
