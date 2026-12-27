# Gear pair — two wheels that mesh, then turn a corner

**Accepted 2026-12-26.** All six textured, animated [gear pairs](../../examples/index.html#gear-flat-equal) are final. Keep the original GIFs under `examples/doodads/`. The 10:1 comparison remains approved. For future machines, [match the ratio to the frame budget](../../doodads/README.md#choosing-a-ratio-for-a-fixed-frame-budget) and watch for apparent jumps or reversal at sprite scale.

**Finish and motion review, 2026-12-26.** The six revised gray pairs were accepted for texture and animation. Use sand-cast wheels, honed working faces, axles and nuts, and localized seam oxidation on fixed supports. The two shafts counter-rotate in the inverse tooth ratio. Both return to the same orientation at the loop boundary, including their surface detail.

Run `python -m doodads gear-flat --animate` or `python -m doodads gear-corner --animate` for 2:1. Append `-equal` or `-ten` to the study name for 1:1 or 10:1. Full loops take 32, 64 and 320 frames respectively for 1:1, 2:1 and 10:1. Check the mounted geometry with Blender using `doodads/verify_gears.py`.

**Proportion studies, 2026-12-26.** Use one shared face width in tiles for both gears, measured axially on spur gears and along the pitch cone on bevels. Compare 16:16, 24:12 and 120:12 for both constructions. Keep six spokes and scale the supporting parts more gradually than the pitch radius. The longest spokes use a tapered section in these drafts.

**Review decision · 2026-12-26.** Keep the flat and corner pairs. Retire the rack drive. Give every wheel six equally spaced spokes, with spoke radius increased from 7.3% to 8.2% of pitch radius. Preserve the original three-study request below for context.

**Review decision · 2026-12-25.** The concept remains useful. The previous models were rejected. When this project resumes, review the brief and start fresh with untextured constructions. See [current priorities](../../doodads/IDEAS.md).

**Original brief approved for gray stills.** The user accepted the brief. The original brief follows.

## The picture

Build a small iron gear doodad a machinist would bolt onto a bigger machine. One shaft turns, the teeth of its wheel enter the teeth of a second wheel, and that second shaft turns too. The player should be able to see the mesh coming, even in a frozen picture.

At a glance, show **teeth in mesh**. A moment later the eye should find the two shafts, the bearings that hold them, and whether the pair stays in one plane or turns the drive through 90 degrees. Leave daylight around the tooth path. Cover the mesh with a thumb and the two wheels must still read as gears, not as a Geneva and not as two discs that happen to touch.

This is a Doodad Workshop mechanism, not a Factorio building. It has no recipe, footprint, walk line or in-game placement. Match the iron language of the accepted [Scotch yoke](../../doodads/README.md), [spring piston](../../doodads/piston.py), and [Geneva drive](geneva-drive.md): forged masses, supported shafts, clear joints. The earlier centrifugal-governor studies are rejected. Their 90-degree gears faced the wrong way, and their supports stood in the path of the moving parts. Do not repeat either mistake.

This brief also asks for a reusable builder, not only three pictures. A caller must be able to pass the two gear radii, the two tooth counts, and the mesh mode: coplanar, or a 90-degree turn. The teeth follow from those numbers. The builder must refuse a pair that cannot mesh.

## Your creative freedom

The descriptions below communicate design intent, not an exhaustive construction manual. Study spur gears, bevel gears, mill drives, and early machine-tool gearboxes. Look at how the teeth meet, how a real builder faces a bevel pair so the cones point at the crossing, and how the stands stay outside the turning rims.

Invent the tools you need: tooth generators, pitch circles, bearing pedestals, or a mesh check. Research techniques under the [workshop rules](../../AGENTS.md#creative-and-technical-autonomy). Add details the brief missed when they make the mechanism more convincing.

The existing doodads are examples of what the workshop has done, not a limit on construction. Surprise us with the silhouette and character while keeping the mesh readable. The workshop aligns frames and evaluates explicit motions; it does not solve collisions. If a still needs a correct mesh pose, write that pose. Do not fake teeth that could not enter each other.

## Shared constraints

- **Parameterized pair.** Expose a function that takes radius A, radius B, tooth count A, tooth count B, and mesh mode. Mesh mode is either coplanar or a 90-degree turn. Both modes must work from the same function.
- **Teeth from the numbers.** Tooth count and radius set the tooth size and the center distance. A coplanar pair meshes on parallel shafts. A 90-degree pair is a bevel pair whose axes cross and whose teeth face each other. Facing the bevels the wrong way is a failed study.
- **Refuse bad inputs.** Raise an error when a radius or tooth count is not positive, when the tooth counts cannot share a pitch, or when the chosen mode cannot place the two wheels in mesh.
- **Real engagement.** Teeth must enter the gaps of the other wheel with working clearance. Shafts need bearings. The two shafts need distinct axes. Supports, stands, and guards must stay clear of both rims through a full turn.
- **Workshop parts.** Define each moving piece as a `Part` in local tile coordinates, with named sockets. +Z up, −Y toward the camera. Keep moving pieces separate even though this pass is stills only.
- **One frozen moment.** Pose each study at a single readable phase, with teeth engaged, so the mesh is obvious.
- **Readable at sprite size.** The first read should be the construction's silhouette. The two wheels, the mesh, and the two shafts must survive the 64 px/tile sprite. Fine engraving that vanishes at that size is not the design.
- **Gray first.** The first models are untextured gray clay. No grain, wear, rust, paint, or other finish. Do not review `textures/materials.py` before these stills.

## Three different ways to mesh

**Flat pair — two gears in one plane.** Put a coplanar pair face-on. Shafts parallel, both toward the camera or both readable from the workshop camera. Make the mesh the hero. Freeze with teeth engaged. The stands sit outside the rims.

**Corner pair — a 90-degree turn.** Put a bevel pair whose axes cross. The teeth must face the crossing, so a glance shows the turn is possible. Do not reuse the rejected governor gearing, which faced the wrong way. The corner, not a flat disc, is the hero.

**Rack drive — a gear driving a straight bar.** Put one gear in mesh with a toothed rack. The gear turns, the rack slides. This is the third case, separate from the two-wheel function. If it collapses into the flat pair, throw it out and invent another third construction. Three cosmetic variations of one flat pair are a failed set.

If two of these collapse into the same silhouette, throw one out and invent a third construction.

## Surfaces, later

Name the surfaces this doodad will need, but do not make swatches or apply finishes yet. Later iron work can use forge scale on the stands, hammered iron on the wheels, and bright wear where teeth and bearings rub. That work starts only after the user accepts a gray construction.

## The review shot

- Use the Doodad Workshop preview path, one Blender job at a time. Same camera, light, and scale as the yoke and piston. Gray stills under `.preview/doodads/`. No ground pass, Lua, `output/` writes, or mod installation.
- Render a still for each construction: a transparent close-up and the 64 px/tile sprite. Do not animate. Do not replace an earlier GIF.
- Show the three sprites at game size first, then the close-ups. Name each study by its construction.
- Include a short parts list: the name you will use, and one line for what each visible piece is.
- Check that the mesh, shafts, and stands still read after downsampling, and that no part intersects in the frozen pose. For the corner pair, check that the bevels face the crossing.
- Also show one call of the builder with caller-chosen radii, tooth counts, and each mesh mode, and one refused call with a short error.

Stop after the gray stills. Do not texture, animate, or mount the gears on a host machine unless that work is asked for.
