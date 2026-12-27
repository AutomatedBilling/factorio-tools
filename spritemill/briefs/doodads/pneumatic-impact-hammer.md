# Pneumatic impact hammer — a slow lift and a heavy strike

**Final approval · 2026-12-25.** Keep [helve-saddle](../../examples/doodads/helve-saddle.gif) from [helve.py](../../doodads/helve.py). D4 combines the D2 head and anvil with the D3 overhead drive and a reinforced two-sided pivot. Preserve the neutral cast iron, honed arm, satin spring and polished contact surfaces. Rebuild with `py -3 -m doodads helve-saddle --animate`. The approved loop has 32 frames at 20 fps. Earlier rejection applies to the original studies only.

**Review decision · 2026-12-25.** The concept remains useful. The previous models were rejected. When this project resumes, review the brief and start fresh with untextured constructions. See [current priorities](../../doodads/IDEAS.md).

**Original brief approved for gray stills.** Four original still studies of an impact hammer. No textures and no animation until one gray construction is chosen.

## The picture

Build a small iron hammer a shop would use to strike work that needs weight more than speed. The head rises slowly, then drops into a fast strike, recoils and settles. The player should feel that the hammer is heavy, even in a frozen picture and even without sound.

Three studies keep a guided ram and reuse the accepted [piston guide and spring](../../doodads/piston.py). One study is a large iron mallet on a hinge: the head travels in an arc, like a smith swinging a hammer, with a spring and a wheel that lifts it slowly before the drop.

At a glance, show **a heavy head ready to strike**. A moment later the eye should find the lift, the spring, and the anvil or work face waiting for the blow. Leave daylight between the raised head and the work. Cover the head with a thumb and the remaining machine must still read as a hammer, not as the spring piston with a new cap.

This is a Doodad Workshop mechanism, not a Factorio building. It has no recipe, footprint, walk line or in-game placement. Match the iron language of the accepted [Scotch yoke](../../doodads/README.md), [spring piston](../../doodads/piston.py) and [Geneva station table](geneva-drive.md): forged masses, supported shafts, and parts that show how motion travels. The idea note is in [IDEAS.md](../../doodads/IDEAS.md).

## Your creative freedom

The descriptions below communicate design intent, not an exhaustive construction manual. Study pneumatic shop hammers, steam stamps, drop hammers, helve hammers, spring hammers and the accepted spring piston. Look at how a real hammer is guided or hinged, how the head meets the work, and how a spring lets the head recoil instead of stopping dead.

Invent the tools you need: a heavier head, a longer guide, an anvil, a work shoe, a cylinder housing, a hinged helve, a lifting wheel or cam, or a new motion type for a slow lift and a fast strike. Research techniques under the [workshop rules](../../AGENTS.md#creative-and-technical-autonomy). Add details the brief missed when they make the mechanism more convincing. On the guided studies, reuse the piston guide and the compression spring; do not copy the piston assembly unchanged and call it a hammer. On the mallet study, reuse the compression spring; the head travels on a hinge, not on that linear guide.

The existing doodads are examples of what the workshop has done, not a limit on construction. Surprise us with the silhouette and character while keeping the hammer readable. The workshop aligns frames and evaluates explicit motions; it does not solve collisions, forces or closed linkages. If a still needs a correct hammer pose, write that pose. Do not fake a strike the head could not reach.

## Shared constraints

- **Heavy head, spring, slow lift, fast strike.** Each study has a hammer head, a compression spring reused from the workshop, a visible lift, and a work face the head can hit. The first three studies keep the head on a linear guide. The fourth study swings a mallet on a hinge.
- **Iron only.** Later finishes will come from the existing library: forge scale, hammered iron, worn iron, burnished iron, satin iron. Keep the approved satin iron for the spring when finishes return. No brass, copper, painted trim, gauges, cables or electric motor. The first models stay untextured.
- **Real stroke.** On a guided study, the head must travel on the guide with working clearance. On the mallet study, the head must swing on a real hinge through a visible arc, and the arm must read as a mallet helve. The spring needs two seats. Shafts, the guide or the hinge need support. Keep the moving parts from intersecting except at a deliberate strike pose. Leave the gap between a raised head and the work wide enough to read after downsampling.
- **Workshop parts.** Define each moving piece as a `Part` in local tile coordinates, with named sockets. +Z up, −Y toward the camera. Keep moving pieces separate even though this pass is stills only. Reuse `Spring` from [springs.py](../../doodads/springs.py). Reuse the piston's guide language on the three guided studies.
- **One frozen moment.** Pose each study at a single readable phase. Prefer the head raised, with daylight between the head and the work, so the stroke is obvious. A strike pose is allowed only if the lift, spring and work face still explain the mechanism.
- **Readable at sprite size.** The first read should be the construction's silhouette. The heavy head, the lift and the work face must survive the 64 px/tile sprite. On the mallet study, the hinged arm and the arc of the head must survive that size as well. Fine engraving that vanishes at that size is not the design.
- **Timing waits for animation.** The slow lift, fast strike, recoil and settle belong to a later loop. This pass only has to make that timing believable once the chosen construction moves. The still must already show a head heavy enough to drop.

## Four different ways to strike

**Upright stamp — a vertical drop.** Stand the hammer over an anvil: vertical guide, heavy head, spring on the ram, and a clear gap above the work. Drive the lift with a crank or a cam so the head can rise slowly. The falling head is the hero.

**Side ram — a horizontal strike.** Lay the same guided hammer on its side so the head travels toward a vertical work face or die. Keep the spring and guide readable from the workshop camera. The sideways blow is the hero.

**Housed hammer — a compact cylinder.** Enclose the guide in a short iron cylinder or housing, with the heavy head or shoe emerging toward the work. Keep enough of the ram, spring and head visible that the machine still reads as a hammer rather than a closed tank. The housed body is the hero.

**Helve mallet — a hinged iron swing.** Put a large iron mallet on a hinge so the head travels in a curved arc, like a smith swinging a hammer. The arm should look like a mallet helve, with a heavy head at the far end. A wheel, cam or similar rotary lift raises the mallet slowly; then the head drops, strikes the work, recoils and settles. Give it a spring so the swing is loaded, not a free flop. Keep the hinge, the helve, the wheel and the spring readable from the workshop camera. The swinging mallet is the hero. Do not straighten this study onto a linear guide.

If two of these collapse into the same silhouette, throw one out and invent another construction. Four cosmetic variations of an upright stamp are a failed set.

## Surfaces, later

Do not apply textures in this pass. After a gray construction is accepted, use three big values: charcoal-black forge scale on the stand and housing, warmer mid-grey hammered iron on the head and anvil, and narrow bright silver where the guide, hinge, spring seats and striking face wear. Keep the spring satin iron. Bind grain and wear to each moving mesh. Do not paint the exported PNG. Review `textures/materials.py` then, not before the gray models.

## The review shot

- Use the Doodad Workshop preview path, one Blender job at a time. Same camera, light and scale as the yoke and piston. Untextured gray studies under `.preview/doodads/`. One clay material, form shading only. No ground pass, Lua, `output/` writes or mod installation.
- Render a still for each construction: a transparent close-up and the 64 px/tile sprite. Do not animate. Do not replace an earlier GIF. Do not apply iron finishes.
- Show the four sprites at game size first, then the close-ups. Name each study by its construction. Include a short parts list.
- Check that the head, lift, spring and work face still read after downsampling, and that no part intersects in the frozen pose except a deliberate strike. On the helve mallet, also check that the hinge and the arc of the head still read.

Stop after the four gray stills. Do not add textures, animate, or mount the hammer on a host machine unless that work is asked for.
