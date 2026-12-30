# Material Test Box

## Decisions

2026-12-30 | B2 is now the Material Test Box, or Test Box for short. Keep existing file paths and links.

2026-12-29 · [Rain Streaked Steel revision 2](../../textures/index.html#rain-streaked-steel) approved after B2 detail and 1× and 3× Factorio review. Keep the ID. Runoff follows world Z on stationary steel while upper faces retain mottled tarnish. Moving parts would need a fixed rest mapping to avoid sliding. Compare the superseded `rain-local-v1` with `rain-streaked-steel` in review mode. [Archived comparisons](../../examples/index.html#reference-gearbox) show the approved versions on the right.

2026-12-29 · Polished Edge Wear V2 approved and published as revision 2. Use broad patches on the housing, polished bolt faces and wear on the working teeth. V1 outlined adjacent teeth too uniformly. Rain Streaked Steel was reviewed next. Compare `rain-streaked-steel` with `rain-vertical` using the review commands. Local axes turned runoff sideways on the housing. The draft samples only the runoff in world coordinates for fixed machinery.

2026-12-29 · B2 adopted as the default finish sample. After the library review, the user chose the original icosphere assembly for gems only. Future texture studies show detailed Blender renders and in-game 1× and 3× rows beside the vanilla burner mining drill. The approved library migration is Blender-only. See [render commands](../../textures/README.md#new-texture-reviews). Earlier selection and trial instructions below are historical.

2026-12-29 · B2 clay accepted for bronze testing. [1×](../../.preview/reference-gearbox/bronze-1.png) · [3×](../../.preview/reference-gearbox/bronze-3.png) · [Detail](../../.preview/reference-gearbox/bronze.png). Each finish covers every visible part. Used Helve host mapping multipliers in row order, bronze-fresh 2.4, bronze-weathered 0.6 and bronze-patina 3.2. Green flecks are hard to see at 1×. Append `-- --bronze` to the Blender command and `--bronze` to the Python command below. Default adoption pending.

2026-12-29 · B selected as the base. B2 removes the strap, turns the assembly 45° counterclockwise from above and seats a static 16-tooth [spur wheel](../../doodads/gears.py) in a 0.96-tile circular pocket. Retained the 2×2 placement box and original dimensions, so the rotated feet extend past the box. Awaiting review. [Clay](../../.preview/reference-gearbox/revision-clay.png) · [1×](../../.preview/reference-gearbox/revision-1.png) · [3×](../../.preview/reference-gearbox/revision-3.png). After the original build, append `-- --revision` to the Blender command and `--revision` to the Python command below.

2026-12-29 · Brief approved. All three built and captured in Factorio 2.1.28. Rounded A’s lid and shifted all three sprites down 11 screen pixels after the first comparison. Selection pending. [Native](../../.preview/reference-gearbox/row-1.png) · [3×](../../.preview/reference-gearbox/row-3.png) · [Clay](../../.preview/reference-gearbox/clay.png)

Rebuild from SpriteMill with `blender -b --python-exit-code 1 -P textures/studies/reference_gearbox.py` then `python tests/check_reference_gearbox.py`. The test uses an isolated temporary mod and save.

2026-12-29 · Three static clay concepts requested. Brief for review. Keep the [current plate](../../textures/texture_dictionary.py) and catalog unchanged during evaluation.

## Design question

Which object communicates machine scale while leaving enough uninterrupted surface to judge a finish? The [bronze study](bronze.md) needed a fourfold hammer scale adjustment on the miner and a separate patina adjustment on narrow staples. Give each concept a broad lid, a clear vertical face and a thin handle.

## Clay concepts

Fit each object within 2×2 tiles including protrusions. Start with a body 1.5 tiles wide, 1.35 deep and 1.2 high. Face south. Use identical matte gray clay, lighting, camera and shadows. No animation or decorative surface detail.

**A · Cast gearbox.** A squat tapered casting on four flared feet. Roll the shoulders into a broad flat lid. Set a short shaft low on the front inside a circular bearing collar. Add a recessed cover seam, four bolts and a slim rear lifting loop. Keep the shoulders clear for a continuous highlight.

**B · Fabricated gearbox.** Match A’s shaft, collar and mounting span. Use straight plates, clipped upper corners, a projecting bolted lid and short triangular gussets at the feet. Place a bent strap at the rear. Keep structural detail around the perimeter.

**C · Reinforced crate.** A square lid, solid inset front panel, corner guards, two low skids and a round bar handle. Leave out plank lines. Test how much usable surface we gain by dropping the shaft and whether the hardware alone conveys scale.

Start with a 0.35-tile shaft, 0.12-tile bolts and 0.07-tile handle stock. At normal zoom these span roughly 11, 4 and 2 pixels before foreshortening.

## Real-world references

### Sources

- [SEW-EURODRIVE training guide](https://www.seweurodrive.com/media/sew_eurodrive/training_resources/online_training/nomenclature_vol_2_-_gears_motors_cabinet_vfds.pdf#page=37) — compact reducer layouts and shaft orientation.
- [Flender gear unit manual](https://www.flender.com/en/media-download/media/ba5118-02#page=23) — steel and cast iron cases and shaft arrangements.

### Design observations

Center the bearing collar on the output shaft and carry its load visually down to the feet. Hide the input on the far side to keep the case visible.

### Opportunities

Repeat the round output assembly on both cases to isolate the effect of curved shoulders versus straight plate edges.

## In-game review

1. Build original Blender meshes. Stage temporary sprites under `.preview/` following the [sprite contract](../../docs/standards/FACTORIO_SPRITE_SPEC.md) at 64 source pixels per tile and scale 0.5.
2. Capture one horizontal row in Factorio, left to right **vanilla burner mining drill · A · B · C**. Use the base game’s idle south-facing `burner-mining-drill` on a valid resource patch. Align footprint centers, leave one tile between footprints and hide UI and status icons.
3. Lead with a native 1× screenshot at 32 pixels per tile. Each footprint spans 64 pixels. Crop the row together. Include a closer view of the same scene. Label the order outside the image.
4. At 1× judge perceived size beside the drill, handle visibility and uninterrupted area for grain or hammer marks. Use the close view to diagnose lost details. Record the user's choice before texturing.
5. Proposed follow-up after selection. Test approved `bronze-weathered` on the body and `bronze-patina` on the handle at the miner's texture scale. Check directional wood separately before deciding on default adoption.

## Original request

> Let's go ahead and do the three clay concepts. I want to see them side by side at game scale next to the vanilla factorio Burner Miner building you can do this by rendering them in-game. Let's make sure you understand my request and then please prepare a brief for the gearbox
