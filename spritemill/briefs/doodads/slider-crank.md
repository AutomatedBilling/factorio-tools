# Slider-crank — three arms driving a guided ram

## Review decision · 2026-12-25

Both finished loops are accepted. Keep the inline drive as the general-purpose linkage. Its burnished cylindrical ram slides through a round flanged guide. The rod stays square and each foot has four corner anchors. Keep the low bed with its square ram and six-spoke wheel for texture studies. Retire the upright offset study.

Run `py -3 -m doodads slider-inline --animate` or `py -3 -m doodads slider-bed --animate` from Spritemill. The [three parameter trials](../../doodads/README.md#reuse-a-slider-crank) required no geometry edits. See [verification](../../doodads/README.md#verify) for clearance checks.

## Original clay brief

The square-ram requirement below was superseded for the inline version.

**Fresh design review · gray stills only.** All previous slider-crank constructions are retired. Start from the mechanical purpose and silhouette. The owner wants both interpretations of a round crank explored across this set.

## What should be immediately visible

1. The crank turns about a fixed bearing. Show at least one round-section crank arm with two clearly formed ends and at least one circular wheel or disc with an off-center crank pin. Pick the stronger interpretation for the third study.
2. A straight, square-section connecting rod spans between the crank pin and the wrist pin. Its shank must physically join both eyes. Show how pins are supported and retained.
3. A long square-section ram projects beyond its guide at the working end. Its line of travel should be easy to trace even at the retracted limit. A sliding block alone does not satisfy this requirement.

Those are the three moving links. A pin, hub, bearing, retaining cap or counterweight rigidly attached to one of them counts as part of that link. Make the fixed structure support the mechanism without masking it.

## The picture

Build a small iron slider-crank a machinist would bolt onto a bigger machine. A crank turns on a fixed pivot. A connecting rod joins that crank to a slider. As the crank turns, the slider travels back and forth on a straight guide. The player should be able to see that push and pull coming, even in a frozen picture.

At a glance, show **three connected arms**: a round crank, a square connecting rod, and a square-section ram. A moment later the eye should find the fixed crank pivot, the two pins, and the guide that keeps the slider on its line. Leave daylight around the crank path. Cover the crank pin with a thumb and the linkage must still read as a slider-crank, not as a loose pile of bars.

This is a Doodad Workshop mechanism, not a Factorio building. It has no recipe, footprint, walk line or in-game placement. Match the iron language of the accepted [Scotch yoke](../../doodads/README.md), [spring piston](../../doodads/piston.py), and [Geneva drive](geneva-drive.md): forged masses, supported shafts, clear joints. The earlier bellows and side-ram studies are rejected. Their driving arms cut through the supports that held them. Do not repeat that mistake.

This brief also asks for a reusable builder, not only three pictures. A caller must be able to pass the crank length, the connecting-rod length, and the slider travel or guide placement. The crank is round in either of the senses defined above. The connecting rod and the slider arm are always square. The builder must refuse lengths that cannot turn through a full circle without binding or intersecting.

## Your creative freedom

The descriptions below communicate design intent, not an exhaustive construction manual. Study in-line slider-cranks, offset slider-cranks, steam-engine crossheads, and pump drives. Look at how the crank clears its own stand, how the connecting rod clears the guide, and how a real builder keeps the pins from walking off their arms.

Invent the tools you need: a pose solver for the three arms, a clearance check, pin joints, or a guide block. Research techniques under the [workshop rules](../../AGENTS.md#creative-and-technical-autonomy). Add details the brief missed when they make the mechanism more convincing.

The existing doodads are examples of what the workshop has done, not a limit on construction. Surprise us with the silhouette and character while keeping the linkage readable. The workshop aligns frames and evaluates explicit motions; it does not solve closed linkages. Write the pose from the crank angle. Do not fake a rod that could not reach the slider.

## Shared constraints

- **Three arms, always.** One round crank spinning on a fixed pivot. One square connecting rod between the crank pin and the slider pin. One square-section ram, moving back and forth on a straight guide. Do not add a fourth moving arm.
- **Parameterized lengths.** Expose a function that takes the crank length and the connecting-rod length, and the placement needed to pose the guide. The same function builds every study.
- **Refuse bad inputs.** Raise an error when a length is not positive, when the crank is longer than half the connecting rod, or when the chosen lengths and placement cannot complete a full crank turn without the arms intersecting each other or their supports. The half-length rule is required even if a longer crank could still turn in a bare diagram.
- **Clearance through the turn.** Animate is later, but the geometry must already clear a full turn. Check the crank at several angles, not only the review pose. The crank must not hit its stand. The connecting rod must not hit the guide, the stand, or the crank hub. The slider must stay on the guide.
- **Workshop parts.** Define each moving piece as a `Part` in local tile coordinates, with named sockets. +Z up, −Y toward the camera. Keep the crank, connecting rod, and slider separate even though this pass is stills only.
- **One frozen moment.** Pose each study at a single readable phase, partway through the stroke, so the three arms and both pins are obvious.
- **Readable at sprite size.** The first read should be the construction's silhouette. The round crank, the two square arms, and the guide must survive the 64 px/tile sprite. Fine engraving that vanishes at that size is not the design.
- **Gray first.** The first models are untextured gray clay. No grain, wear, rust, paint, or other finish. Do not review `textures/materials.py` before these stills.

## Three different ways to link

**In-line drive — the guide axis passes through the crank pivot.** Build a classic in-line slider-crank. The slider pin travels on a line that passes through the crank pivot. At constant crank speed the two strokes take equal time. The three arms are the hero. Freeze partway through the stroke.

**Offset drive — the slider runs beside the crank pivot.** Build an offset slider-crank. The slider line misses the crank pivot, so the stroke is quicker one way than the other. Keep the offset readable. Do not hide it under a solid deck. If this collapses into the in-line silhouette, throw it out and invent another construction.

**Low bed — the linkage laid along a machine bed.** Arrange the same three arms on a low iron bed, with the crank at one end and the slider traveling toward the work side. The bed and the clear crank path are the hero. The arms must still be the first read.

If two of these collapse into the same silhouette, throw one out and invent a third construction. Three cosmetic variations of one in-line crank are a failed set.

## Verification before review

Measure crank length from the fixed axis to the crank pin and rod length between pin centers. Accept a guide placement or a requested stroke. Compute actual travel from the linkage and reject inconsistent constraints. Document the coordinate convention, units and tolerances. Give callers the option to select the crank form.

Check the built parts as well as the pose equations. Over a complete turn, verify coaxial pins, connected shanks, engagement of the ram in the guide, and clearance of solid parts including the stand and fasteners. Distinguish intentional bearing contact from clashes. Include both exact dead centers, intermediate poses and the closing pose. Document the resolution and limits of any numerical sweep. Inspect an additional angle where the main view hides a connection. These checks do not require a rendered animation.

## Surfaces, later

Name the surfaces this doodad will need, but do not make swatches or apply finishes yet. Later options include sand-cast iron, honed steel, and rain-streaked steel with seam oxidation at fixed joints. That work starts only after the user accepts a gray construction.

## The review shot

- Use the Doodad Workshop preview path, one Blender job at a time. Same camera, light, and scale as the yoke and piston. Gray stills under `.preview/doodads/`. No ground pass, Lua, `output/` writes, or mod installation.
- Render a still for each construction: a transparent close-up and the 64 px/tile sprite. Do not animate in this first review. Do not replace an earlier GIF.
- Show the three sprites at game size first, then the close-ups. Name each study by its construction.
- Include a short parts list: the name you will use, and one line for what each visible piece is.
- Check that the three arms, pins, and guide still read after downsampling, and that no part intersects in the frozen pose.
- Also show one call of the builder with caller-chosen lengths, and one refused call where the crank is longer than half the connecting rod.
- Before calling a still done, check at least four crank angles for clearance, including the two dead centers.

Stop after the gray stills. Do not texture, animate, or mount the linkage on a host machine unless that work is asked for. After a gray construction is accepted, the animation must show a full crank turn with the same clearance.
