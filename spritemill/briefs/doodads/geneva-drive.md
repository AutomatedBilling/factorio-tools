# Geneva drive — a wheel that waits, then steps

**Accepted.** The user chose the station table, then accepted its still and animation. `geneva-star` and `geneva-ring` remain unused studies. The original brief follows.

## The picture

Build a small iron indexer a machinist would bolt onto a bigger machine. A pin on a continuously turning driver enters a slot, carries the output wheel through one station, then leaves. Between those steps the output holds still. The player should be able to see that pause coming, even in a frozen picture.

At a glance, show **a pin in a slot**. A moment later the eye should find the driver that carries the pin, the six stations of the output wheel, and the lock that keeps that wheel from drifting while it waits. Leave daylight around the pin path. Cover the pin with a thumb and the two wheels must still read as a Geneva, not as a pair of gears.

This is a Doodad Workshop mechanism, not a Factorio building. It has no recipe, footprint, walk line or in-game placement. Match the iron language of the accepted [Scotch yoke](../../doodads/README.md) and [spring piston](../../doodads/piston.py): forged masses, supported shafts, bright wear where metal rubs metal. The idea note is in [IDEAS.md](../../doodads/IDEAS.md).

## Your creative freedom

The descriptions below communicate design intent, not an exhaustive construction manual. Study external and internal Geneva wheels, film-advance mechanisms, rotary assembly tables and early machine-tool indexers. Look at how the pin enters, how the lock takes over, and how a real builder would keep the driven wheel from rattling during the dwell.

Invent the tools you need: slotted plates, locking discs, pin rollers, bearing pedestals, indexed tables or a new motion type for intermittent rotation. Research techniques under the [workshop rules](../../AGENTS.md#creative-and-technical-autonomy). Add details the brief missed when they make the mechanism more convincing.

The existing doodads are examples of what the workshop has done, not a limit on construction. Surprise us with the silhouette and character while keeping the Geneva readable. The workshop aligns frames and evaluates explicit motions; it does not solve collisions or closed linkages. If a still needs a correct Geneva pose, write that pose. Do not fake a slot that the pin could not enter.

## Shared constraints

- **Six slots.** Each index is 60°. The output wheel has six radial slots, or six equivalent stations if the construction is an internal Geneva. Do not substitute four or eight slots.
- **Iron only.** Use the existing library: forge scale, hammered iron, worn iron, burnished iron, satin iron. No brass, copper, painted trim, gauges, cables or electric motor.
- **Real engagement.** The pin must sit in a slot with working clearance, or sit clear of the wheel during a dwell with the lock engaged. Shafts need bearings. The driver and the output need distinct axes. Keep the slot mouths wide enough to read after downsampling.
- **Workshop parts.** Define each moving piece as a `Part` in local tile coordinates, with named sockets. +Z up, −Y toward the camera. Keep moving pieces separate even though this pass is stills only.
- **One frozen moment.** Pose each study at a single readable phase. Prefer the pin engaged in a slot, partway through a step, so the drive is obvious. A dwell pose is allowed only if the lock and the next slot still explain the mechanism.
- **Readable at sprite size.** The first read should be the construction's silhouette. Six slots, the pin and the two axes must survive the 64 px/tile sprite. Fine engraving that vanishes at that size is not the design.

## Three different ways to index

**Star plate — two wheels in the picture plane.** Put a classic external Geneva face-on, like the yoke: driver on one side, six-slot wheel on the other, both shafts toward the camera. Make the slotted wheel the larger, heavier mass, with deep slots and concave locking arcs between them. Give the driver a visible pin, a locking disc and a supported shaft. Freeze with the pin in a slot. The star of slots is the hero.

**Station table — a horizontal indexer.** Lay the Geneva down so the output is a small iron table with six stations: pockets, pegs or pads a later machine could load. Keep the drive readable from the workshop camera; do not hide the pin under a solid deck. Show one station presented toward the work side. The table, not a flywheel, is the hero. The Geneva must still be visible enough to explain why the table would jump.

**Ring drive — an internal Geneva.** Put the pin to work inside a ring or drum whose six slots open inward. The silhouette should be one compact circular mass, not two wheels side by side. Show the driver nested in or against that ring, with the pin entering an inward slot. Leave a gap so the engagement is visible. If the ring carries a hub or a short output shaft, keep it secondary to the inward slots.

If two of these collapse into the same silhouette, throw one out and invent a third construction. Three cosmetic variations of a face-on star plate are a failed set.

## Surfaces and light

Use three big values: charcoal-black forge scale on the stands and housings, warmer mid-grey hammered iron on the wheels, and narrow bright silver where the pin, slot walls and locking faces rub. Put wear on those contact surfaces. Leave the bottoms of slots and the sheltered sides of bearings dark. Give the plates slight waviness and broad hammer flats, not a uniform noise coat. Bind grain and wear to each moving mesh. Do not paint the exported PNG.

Review `textures/materials.py` before modeling. If a contact finish is missing, make a swatch and test it on a slot wall and a pin at sprite size. The difference must survive downsampling without relying on a different tint.

## The review shot

- Use the Doodad Workshop preview path, one Blender job at a time. Same camera, light and scale as the yoke and piston. Color-only studies under `.preview/doodads/`. No ground pass, Lua, `output/` writes or mod installation.
- Render a still for each construction: a transparent close-up and the 64 px/tile sprite. Do not animate. Do not replace an earlier GIF.
- Show the three sprites at game size first, then the close-ups. Name each study by its construction.
- Check that the pin, slots and lock still read after downsampling, and that no part intersects in the frozen pose.

The first review stopped after the three stills. The station table was then refined and animated. Do not mount the drive on a host machine unless that work is asked for.
