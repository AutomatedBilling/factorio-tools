# Standalone doodads

Use this workflow when the mechanism itself is the deliverable. Start with [agent instructions](../../AGENTS.md). For implementation, mounting and verification, use the [Doodad Workshop](../../doodads/README.md).

## Brief and clay review

A doodad is a small working mechanism, not a Factorio building. It has no recipe, footprint, walk line or in-game placement. The brief still comes first: what the mechanism does, what the player should see, and the mistakes already rejected for this kind of machine. Show that brief to the user before any model exists.

After the brief is accepted, build the first 3D models with no textures. Render each construction as a grayscale machine and show the standalone close-up and 64 px/tile sprite, with a short parts list. Stop for review. Judge silhouette, joints, clearance and whether the mechanism reads. Apply textures only after the user accepts the gray model. Keep stills first, then animate the chosen construction.

Follow the [brief template](../standards/REVIEW_AND_HANDOFF.md#prepare-the-brief). During research, run [motion feasibility](../standards/ANIMATION_FEASIBILITY.md) privately. Save the brief with the [other doodads](../../briefs/doodads/).

## Verify the chosen assembly

1. Check engagement, clearances and supports across the working range. Inspect hidden joints from a second angle. Test intended parameter extremes on reusable mechanisms.
2. After clay approval, apply [finishes](../standards/MATERIALS.md). Identify moving contacts in a still and review the still before rendering a loop.
3. Animate from the same geometry. Inspect motion, wear direction and loop closure at both scales. Check the fastest shaft for apparent reversal.
4. Record the useful dimensions, mounting points, limits and checks for the next host. If installed in a building, verify it again under the [building workflow](BUILDINGS.md).
5. [Archive](../standards/REVIEW_AND_HANDOFF.md) the selected version and record the retrospective.

## Workshop lessons

### Lessons from the pipe engine

For static assemblies such as pipe returns or raised guard rails, check the gap against the housing at 32 px/tile. A physical gap can disappear in projection. Inspect the backs of brackets from the side before shading. For finish comparisons, keep the host, camera and lighting fixed so the same bend or fastener shows the difference.

### Lessons from the slider crank

Trace power from the axle to the tool. Inspect the supports, fasteners and joints from another angle when a link hides them. Check both ends of travel, intermediate clearances and loop closure. A visually convincing pose can hide an unsupported pin.

For a reusable mechanism, expose dimensions a machine builder would choose. Derive dependent dimensions and reject impossible combinations. Try several configurations through the public function, varying one parameter at a time. Record what required manual work, and wait for a host machine to justify more controls. Judge the result by how it serves a finished sprite.

### Lessons from gear pairs

Test a typical configuration and the extremes of a reusable builder in grayscale before texturing or animation. Compare the close-up and the game-size sprite. For the gear pairs, the 10:1 example exposed inconsistent face widths and oversized hubs that looked plausible near 1:1.

Before choosing a gear ratio, check how many frames the host allocates per turn of the fastest shaft. Watch the teeth and spokes at game size and speed, including the wrap. A closed loop can still appear to jump or reverse. See [frame budgets](../../doodads/README.md#choosing-a-ratio-for-a-fixed-frame-budget).

### Lessons from the Geneva drive

- **Keep stills first, then animate the chosen construction.** Three different Geneva studies, a still review, and motion only on the station table let the user pick a silhouette before paying for a loop. Once the parts and the Geneva pose were real, animation was the same assembly moving through a cycle, so later notes stayed cheap to apply.
- **Name the parts when you show the work.** The user had to invent labels such as driving gear, driven gear and hubcap, while the builder was using locking disc, index plate and station table. After a doodad or building preview, give a short parts list: the name you will use, and one line for what it is. The next review can tell this helped if the notes use those names, or if the user says the list was enough.
- **A still is not proof that a mechanism is assembled.** The station-table pin looked seated in the bite, and the missing crank arm only became obvious once the driver turned. Before treating a mechanism still as finished, check one engaged pose and one dwell pose, and look for a real connection from the drive to the pin. Use a second camera when the workshop view hides that joint.
- **Original Geneva review.** On this indexer the wear edges, the crank arm and the seated table did more than the hammered-iron grain. Do not start a new shader from that observation alone.
