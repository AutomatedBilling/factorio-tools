# Centrifugal governor — balls that rise with speed

**Review decision · 2026-12-25.** The concept remains useful. The previous models were rejected. When this project resumes, review the brief and start fresh with untextured constructions. See [current priorities](../../doodads/IDEAS.md).

**Original brief approved for gray stills.** Three original still studies of a two-ball centrifugal governor. No textures and no animation until one gray construction is chosen.

## The picture

Build a small iron governor a machinist would stand on a steam engine. Two heavy balls ride on hinged arms around a vertical shaft. As the shaft turns faster, the balls swing outward and lift a sliding collar. As it slows, they settle back inward and the collar drops. The player should be able to see engine speed in the height of those balls, even in a frozen picture.

At a glance, show **two balls on a spinning shaft**. A moment later the eye should find the hinges, the links down to the collar, and the collar itself riding the shaft. Leave daylight around the ball path. Cover the balls with a thumb and the shaft, arms and collar must still read as a governor, not as a lamp stand or a pair of hanging weights.

This is a Doodad Workshop mechanism, not a Factorio building. It has no recipe, footprint, walk line or in-game placement. Match the iron language of the accepted [Scotch yoke](../../doodads/README.md), [spring piston](../../doodads/piston.py) and [Geneva station table](geneva-drive.md): forged masses, supported shafts, and parts that show how motion travels. The idea note is in [IDEAS.md](../../doodads/IDEAS.md).

## Your creative freedom

The descriptions below communicate design intent, not an exhaustive construction manual. Study Watt flyball governors, Porter loaded governors, and the governors on early steam engines and mill engines. Look at how the arms hinge, how the links reach the collar, and how a real builder would keep the balls from striking the shaft or the stand.

Invent the tools you need: ball arms, collar links, a sliding sleeve, a thrust bearing, a belt pulley or a bevel drive into the vertical shaft. Research techniques under the [workshop rules](../../AGENTS.md#creative-and-technical-autonomy). Add details the brief missed when they make the mechanism more convincing.

The existing doodads are examples of what the workshop has done, not a limit on construction. Surprise us with the silhouette and character while keeping the governor readable. The workshop aligns frames and evaluates explicit motions; it does not solve collisions, forces or closed linkages. If a still needs a correct governor pose, write that pose. Do not fake a collar that the links could not lift.

## Shared constraints

- **Two balls, vertical shaft.** Each study has two heavy iron balls and one upright shaft. Do not substitute three or four balls, and do not lay the shaft on its side.
- **Iron only.** Later finishes will come from the existing library: forge scale, hammered iron, worn iron, burnished iron, satin iron. No brass, copper, painted trim, gauges, cables or electric motor. The first models stay untextured.
- **Real linkage.** Each ball hangs from a hinged arm. A link or the arm itself must reach a collar that can slide on the shaft. Shafts need bearings. Keep the balls, arms and collar from intersecting in the frozen pose. Leave the ball path open enough to read after downsampling.
- **Workshop parts.** Define each moving piece as a `Part` in local tile coordinates, with named sockets. +Z up, −Y toward the camera. Keep moving pieces separate even though this pass is stills only.
- **One frozen moment.** Pose each study at a single readable phase. Prefer the balls swung partway out and the collar lifted, so both the spin and the slide are obvious. A fully collapsed rest pose is allowed only if the hinges, links and collar still explain the mechanism.
- **Readable at sprite size.** The first read should be the construction's silhouette. Two balls, the vertical shaft and the collar must survive the 64 px/tile sprite. Fine engraving that vanishes at that size is not the design.

## Three different ways to govern

**Watt arms — a tall open flyball.** Put a classic Watt governor face-on to the workshop camera: vertical shaft, two arms hinged near the top, two balls swung outward, and links down to a sliding collar. Make the balls the heavy masses. Keep the stand open so the collar travel is visible. The pair of balls is the hero.

**Porter governor — a loaded collar.** Keep the two balls and the vertical shaft, but put a heavy central weight on the sliding collar so the middle of the machine is a stacked iron mass. The balls still swing out; the loaded collar is what the eye should find after the balls. Do not hide the links behind that weight.

**Crossed arms — a compact governor.** Cross the ball arms so the balls hang from the opposite sides of the shaft and the silhouette is shorter and denser than the Watt arms. Keep both hinges, both balls and the collar readable. The crossed linkage, not a taller stand, is the hero.

If two of these collapse into the same silhouette, throw one out and invent a third construction. Three cosmetic variations of a tall Watt governor are a failed set.

## Surfaces, later

Do not apply textures in this pass. After a gray construction is accepted, use three big values: charcoal-black forge scale on the stand and housings, warmer mid-grey hammered iron on the balls and arms, and narrow bright silver where the shaft, collar and hinges rub. Bind grain and wear to each moving mesh. Do not paint the exported PNG. Review `textures/materials.py` then, not before the gray models.

## The review shot

- Use the Doodad Workshop preview path, one Blender job at a time. Same camera, light and scale as the yoke and piston. Untextured gray studies under `.preview/doodads/`. One clay material, form shading only. No ground pass, Lua, `output/` writes or mod installation.
- Render a still for each construction: a transparent close-up and the 64 px/tile sprite. Do not animate. Do not replace an earlier GIF. Do not apply iron finishes.
- Show the three sprites at game size first, then the close-ups. Name each study by its construction. Include a short parts list.
- Check that the balls, arms, shaft and collar still read after downsampling, and that no part intersects in the frozen pose.

Stop after the three gray stills. Do not add textures, animate, or mount the governor on a host machine unless that work is asked for.
