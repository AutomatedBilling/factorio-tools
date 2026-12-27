# Industrial bellows — a crank that squeezes leather

**Review decision · 2026-12-25.** The concept remains useful. The previous models were rejected. When this project resumes, review the brief and start fresh with untextured constructions. See [current priorities](../../doodads/IDEAS.md).

**Original brief approved for gray stills.** Three original still studies of a crank-driven industrial bellows. No textures and no animation until one gray construction is chosen.

## The picture

Build a small bellows a foundry or smithy would bolt beside a fire. A crank squeezes a pleated leather chamber between two iron plates. The folds close one by one as the plates come together, and they open again as the plates part. The player should be able to see air being driven, even in a frozen picture.

At a glance, show **pleated leather between iron plates**. A moment later the eye should find the crank that squeezes them, the hinge or guides that keep the plates true, and the nozzle or tuyere where the air would leave. Leave daylight in the open folds. Cover the leather with a thumb and the two plates and the crank must still read as a bellows, not as a press or a crate.

This is a Doodad Workshop mechanism, not a Factorio building. It has no recipe, footprint, walk line or in-game placement. Match the iron language of the accepted [Scotch yoke](../../doodads/README.md), [spring piston](../../doodads/piston.py) and [Geneva station table](geneva-drive.md): forged masses, supported shafts, and parts that show how motion travels. The leather chamber is a new flexible mass; its folds have to be modeled, not painted. The idea note is in [IDEAS.md](../../doodads/IDEAS.md).

## Your creative freedom

The descriptions below communicate design intent, not an exhaustive construction manual. Study smithy bellows, foundry blowing engines, camera bellows and accordion folds. Look at how a real chamber keeps its pleats, how the plates stay parallel or swing on a hinge, and how a crank can squeeze without tearing the leather at the corners.

Invent the tools you need: pleated chambers, iron cheeks, a hinged lid, parallel guides, a crank and connecting rod, a nozzle or tuyere. Research techniques under the [workshop rules](../../AGENTS.md#creative-and-technical-autonomy). Add details the brief missed when they make the mechanism more convincing.

The existing doodads are examples of what the workshop has done, not a limit on construction. Surprise us with the silhouette and character while keeping the bellows readable. The workshop aligns frames and evaluates explicit motions; it does not solve collisions, forces or closed linkages. If a still needs a correct bellows pose, write that pose. Do not fake a fold that the plates could not close.

## Shared constraints

- **Crank, two plates, pleated chamber.** Each study uses a crank to squeeze a leather chamber between two iron plates. Do not substitute a hand lever as the only drive, and do not replace the pleats with a smooth balloon or a piston cylinder.
- **Modeled folds.** The pleats are geometry. They must close one by one without the chamber stretching into a smooth tube. Leather grain is a later finish; the gray model has to show the folds without it.
- **Iron and leather.** Later finishes will use the existing iron library for plates, crank and stand, plus a new leather surface for the chamber. No brass, copper, painted trim, gauges, cables or electric motor. The first models stay untextured, including the leather.
- **Real squeeze.** The moving plate must be driven by the crank through a visible connection: rod, lever or hinge. Shafts need bearings. Keep the plates, folds and crank from intersecting in the frozen pose. Leave the open pleats wide enough to read after downsampling.
- **Workshop parts.** Define each moving piece as a `Part` in local tile coordinates, with named sockets. +Z up, −Y toward the camera. Keep moving pieces separate even though this pass is stills only. The chamber may need its own builder if the existing ironwork cannot make readable folds.
- **One frozen moment.** Pose each study at a single readable phase. Prefer the chamber partly squeezed, with some folds closed and some still open, so the crank and the pleats are both obvious. A fully open or fully shut pose is allowed only if the plates, folds and drive still explain the mechanism.
- **Readable at sprite size.** The first read should be the construction's silhouette. Two plates, the pleated chamber and the crank must survive the 64 px/tile sprite. Fine stitching that vanishes at that size is not the design.

## Three different ways to blow

**Horizontal squeeze — plates that stay parallel.** Lay the bellows on its side: two iron plates facing each other, a rectangular or drum-shaped pleated chamber between them, and a crank on one end driving the moving plate along guides. Keep the folds visible from the workshop camera. The accordion of leather is the hero.

**Smithy wedge — a hinged lid.** Stand a classic smithy bellows with one fixed plate, one plate swinging on a hinge, and a wedge of leather between them. Drive the moving plate from a crank and rod so the hinge opens and closes. Show the wide end of the wedge and the nozzle at the narrow end. The hinged plates, not a box, are the hero.

**Upright box — a rising chamber.** Stand the bellows upright: a lower iron plate, an upper iron plate, and a vertical stack of pleats between them. Drive the upper plate from a crank so the chamber shortens and lengthens. Keep the folds readable around the stack. The rising box of leather is the hero.

If two of these collapse into the same silhouette, throw one out and invent a third construction. Three cosmetic variations of a horizontal accordion are a failed set.

## Surfaces, later

Do not apply textures in this pass. After a gray construction is accepted, keep the iron in the workshop's three big values, and make a leather surface that reads as hide rather than cloth, rubber or wood. The folds must keep their shape when the grain is added; do not stretch a leather texture across a closing pleat. Bind grain to each moving mesh. Do not paint the exported PNG. Review `textures/materials.py` then, and make a leather swatch if the library has none. Do that after the gray models, not before.

## The review shot

- Use the Doodad Workshop preview path, one Blender job at a time. Same camera, light and scale as the yoke and piston. Untextured gray studies under `.preview/doodads/`. One clay material, form shading only. No ground pass, Lua, `output/` writes or mod installation.
- Render a still for each construction: a transparent close-up and the 64 px/tile sprite. Do not animate. Do not replace an earlier GIF. Do not apply iron or leather finishes.
- Show the three sprites at game size first, then the close-ups. Name each study by its construction. Include a short parts list.
- Check that the plates, folds, crank and nozzle still read after downsampling, and that no part intersects in the frozen pose.

Stop after the three gray stills. Do not add textures, animate, or mount the bellows on a host machine unless that work is asked for.
