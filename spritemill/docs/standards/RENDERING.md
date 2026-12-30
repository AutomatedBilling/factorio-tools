# Rendering and export

Start at [AGENTS.md](../../AGENTS.md). Run commands from the SpriteMill root. The [sprite contract](FACTORIO_SPRITE_SPEC.md) owns the technical requirements and [automatic aspect check](FACTORIO_SPRITE_SPEC.md#automatic-aspect-validation).

## Render and inspect

From the SpriteMill root run `py -3 check.py` and `py -3 -m unittest`. For an isolated render use `py -3 make.py drum --draft`. Normal renders update tracked files and may copy into the external preview mod. See [README.md](../../README.md) for paths and commands.

Color and shadow are separate files. Compare buildings next to a stock machine of the same footprint.

Prefer scripted hard-surface models for machines. Do not use an AI mesh generator until the rig can make a crate look at home, and only after the user has approved any account or key.

## Sprite rules

- Route every sprite resize through `sprites.resize_sprite` or `downsample`. Follow the [projection checks](FACTORIO_SPRITE_SPEC.md#automatic-aspect-validation). Correct unexpected distortion and rerun checks before presenting work.

- The default finish_color disables screen grain. Reserve screen_grain=True for legacy reproduction. The legacy still grain repeats in screen coordinates, especially visible on dark rubber. Inspect the packed atlas in motion as well as the raw Blender loop.
- PNG, RGBA, real transparency.
- High-definition art: 64 PNG pixels per tile, `scale = 0.5`.
- Shadow is its own file with `draw_as_shadow = true`.
- Do not bake a black outline. The game draws one from the alpha.
- Do not pack a mip strip on the right.
- Do not copy a Wube PNG into this repo or into a mod to recolor it.
- Judge the picture in-game at normal zoom. A gallery render is not the test.

Use the calibrated rig for both clay and final comparisons. Keep the camera, framing, lighting and floor contact consistent between variants. A 64 px/tile PNG occupies 32 screen pixels per tile at normal zoom. Center the machine on the same origin throughout a cycle. Compare the front edge with a stock neighbor and inspect the shadow independently.

- Do not leave a fuzzy shadow. Stock shadows are a hard, nearly opaque shape. A soft gray blur reads as wrong next to a chest or a furnace.
- Shadows fall straight to the right, the way stock chests and furnaces do.

Use `/spritemill-preview` for the general comparison row. Individual projects may have a dedicated command in their brief. Confirm the installed sprite and its actual command before reporting an in-game test. Keep headless placement checks distinct from visual playback.

## Lighting and self-shadow

When a metal assembly reads as one flat grey mass, look under the arm, between gear spokes and behind the pivot at normal zoom. If those recesses look almost as bright as the exposed faces, compare a stronger key light with less world and fill light. Check whether a constant sky reflection in the material is brightening sheltered faces. Keep the camera, sun direction, pose and finishes fixed for this comparison. The separate ground shadow cannot darken the gaps between parts.

Keep the change when the moving parts separate from the frame and the shaded side still shows detail. Check that polished contact edges stay readable through the stroke. Save the chosen settings with the builder and use them across facings. The [iron Helve miner lighting comparison](../../PROJECT_PLAN.md#helve-miner-retrospective) gives one tested starting point. The shared rig stays unchanged.

## Further reading

See [historical research](../research/RESEARCH.md), the [original automation plan](../research/AUTOMATION_PATH.md) and the [current command reference](../../README.md).
