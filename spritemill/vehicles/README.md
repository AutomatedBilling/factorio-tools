# Vehicles

[Forest Crawler](forest_crawler/) groups the model, Blender renderer and exporter. Run `py -3 make.py crawler-v3 --draft` from the SpriteMill root for a still. Use `py -3 tests/check_crawler.py` to exercise both stances in disposable worlds with the installed mod.

## Gromit Engine

### Independent bogie playtest

Approved platform, 2026-12-27. Run from SpriteMill with Blender 4.4 and Python 3.11. The packer replaces the installed handcar sheets in the sibling Gromit mod. Use a separate checkout for experiments. See [geometry](gromit_engine/clay.py), [Texture V2 assignments](gromit_engine/finishes.py) and the [approved view](../examples/vehicles/gromit-platform.png).

```powershell
blender -b --factory-startup --python-exit-code 1 -P vehicles/gromit_engine/clay.py -- --sheet --split --texture-v2
py -3 tests/check_gromit_rigid.py
py -3 -m vehicles.gromit_engine.split_pack
py -3 tests/check_gromit.py
py -3 tests/check_gromit.py --bend
```

The native wheels layer uses one truck without a coupler. The separate coupler atlas includes the draw gear and its shadow. The mod draws it only at occupied joints. Add `--wheels-only` to both the split render and pack commands to preserve the body sheets. Factorio places it at both joints. The wheel pass raises the camera by 16 projection pixels for clipping clearance. The wheel layer shift compensates for this and the native anchor. Rotate the complete body as a single rigid assembly. Only the sliding drawbar takes longitudinal compensation. The knuckle and head translate together. Use `py -3 tests/check_gromit.py --bend` to check the reversing curve at every tick from 42 to 170 in `.preview/gromit-engine/conditional-bend`. Check the five coupled screenshots under `.preview/gromit-engine/` alongside the straight comparison. The installed Lua must match the independent wheel layers.

### Previous combined build

The following reproduces the old single-body version. Only install it with the matching earlier Lua that disables native wheels.

[Texture V2 on V4 geometry](../briefs/vehicles/gromit-engine.md) uses a stationary pump and eight recessed panes. The front is local negative X. The two bogie centers are four tiles apart. From the SpriteMill root run these in order, with Blender 4.4 and Python with Pillow on PATH.

```powershell
blender -b --factory-startup --python-exit-code 1 -P vehicles/gromit_engine/clay.py -- --texture-v2 --sheet
py -3 vehicles/gromit_engine/pack.py
py -3 tests/check_gromit.py
```

Omit `--sheet` for the standalone still. Substitute `--v4` for `--texture-v2` to reproduce the grayscale version. The sheet pass uses 45 degrees for train projection. The renderer compensates for foreshortening along the train axis before projection so the bogie center spacing remains four map tiles at every heading. The packer checks all margins and writes eight body and eight projected shadow sheets into the sibling mod. The Lua layer shifts compensate for the one-tile vertical camera offset and the one-tile horizontal shadow offset. The benchmark uses a temporary map and writes a local comparison to `.preview/gromit-engine/compare.png`. Inspect coupler gaps, wheel contact and turning separately during driving review.

### Mode-controlled bodies (Phase 2)

Build the platform, wheels, shadows and couplers above first. Render the full
body twice with the same camera. The sleeping pose and the lookout each share
the deck transform and receive its lighting. The passenger has no independent
runtime transform. Only wheels, couplers and ground shadows remain separate.

```
blender -b --factory-startup --python-exit-code 1 -P vehicles/gromit_engine/clay.py -- --sheet --split --texture-v2 --nap
blender -b --factory-startup --python-exit-code 1 -P vehicles/gromit_engine/clay.py -- --sheet --split --texture-v2 --ready
py -3 tests/check_gromit_rigid.py --nap
py -3 tests/check_gromit_rigid.py --ready
py -3 -m vehicles.gromit_engine.pack_poses
py -3 tests/check_gromit.py
py -3 tests/check_gromit.py --bend
```

The packer writes eight 32-frame pages per pose to the mod. For a coarse
trial, run both Blender commands with `--trial` and pass `--trial` to both
packers and the in-game test. Production builds use all 256 headings.

For future paw animation, compute the launch point from the selected body
frame and the ready crate in deck coordinates. Keep the same body anchor.
