# Buildings

Follow the [common research and brief steps](../standards/REVIEW_AND_HANDOFF.md#prepare-the-brief) before modeling. Use this workflow when the deliverable is a playable building or its sprite. For a disposable material test, use the [texture workflow](TEXTURES.md). Start from the [agent instructions](../../AGENTS.md).

## Review sequence

1. Research the job and show a [brief](../standards/REVIEW_AND_HANDOFF.md#prepare-the-brief) with a recipe, era, footprint and proposed motion. Run [feasibility](../standards/ANIMATION_FEASIBILITY.md) privately.
2. Show alternate clay silhouettes. Refine the chosen form and confirm its working connections.
3. Compare the clay model to a representative stock entity in Factorio. Confirm size and placement with the user before surfacing.
4. Make a [textured still](../standards/MATERIALS.md), then animate the accepted construction if requested.
5. Check in-game behavior at both zoom levels, then [archive and reflect](../standards/REVIEW_AND_HANDOFF.md).

Use the [rendering guide](../standards/RENDERING.md) for camera and export checks. [Building briefs](../../briefs/buildings/) preserve design decisions.

## How to design a building

Before modeling, write down four things: where the building sits in the game, what the recipe is made of, what footprint it occupies, and what job the player should be able to see. A shape that ignores those is not ready to render.

### Stage of the game

Early buildings are simpler than late buildings. The further into the tech tree a building sits, the more advanced it should look. The crate and the furnaces so far are early-game work, and a simple read is right for them. Do not spend late-game detail on a starter machine, and do not leave a late machine looking like a starter one.

Power poles are the pattern. The wooden pole is plain. The medium pole looks assembled from steel, rivets, and bolts. The big pole looks like a finished piece of technology. A series should feel like an upgrade when the player places the next tier.

If the brief does not say the stage, infer it from the recipe and the technology that unlocks the building, and say that assumption out loud.

### Materials

A building looks like the items it is crafted from. A stone recipe produces a stone building. A steel recipe shows steel. Do not dress a stone furnace in the metal of an electric one.

The recipe is the material list. What the player can also craft at that stage is the ceiling: do not use a material the player cannot have yet. If the recipe and the stage disagree, follow the recipe and say so.

### Purpose

The building has to look like it does its job, even though the sprite itself does no work. The player should see the parts that make the job believable.

A stone furnace is stacked stone. It needs a front opening for the ore, and a stack where the hot gas leaves. A burner may show a place to load fuel. Do not add a second hatch unless the brief asks for one. One front opening is enough until then.

An oil refinery takes several fluids in and sends several fluids out. It needs pipes, and it can carry tanks, flare stacks, and round steel because that is the work it does. A steel furnace moves hot gas, so ducts and a round stack belong on it. Do not cover a building in pipes, tanks, or vents for a job the prototype does not have.

The working face belongs where the camera can see it. At normal zoom the building is small, so the outline and the one or two parts that name the job have to read before any surface grain. Bolts and speckles that vanish at that zoom are not the design.

The shape still has to fit the footprint and the walk line, and it still has to look like something that belongs in the world. Stock machines of the same role are the quality bar and the footprint reference. They are not a silhouette to copy. An original shape is allowed when the stage, the material, and the job still read.

A cone, a stack of bricks, or a ring of blocks can be the body. The body is not finished until the material and the purpose are on it. Noise on a plain solid does not count as that work.

## Build process

Most finished Factorio buildings are animated. Animation is expensive, so a design has to be accepted as a static sprite before any of that work starts. Do not skip ahead. Do not start a later step until the user accepts the current one.

### 1. Brief

Write a design brief before any model exists. The brief names the stage of the game, the recipe materials, the footprint, the parts that show the job, and the mistakes already rejected for this kind of building. It also names the surfaces the building needs: brick, stone, steel, pipe, rust, soot, or whatever the recipe and the job call for. Show that brief to the user. If another agent will build from it, the user reviews the brief before that agent receives it.

Name the surfaces the building will need, but do not make swatches or apply finishes yet. The first models are untextured. Texture work starts after the user accepts the gray construction.

### First camera and export checks

Decide which facings the game needs in the brief. Trace what changes when the player rotates the building, including the output tile, belt direction, pipe connections and working face. A drill that delivers ore to any of four adjacent sides should show all four orientations. A fixed building or a symmetric body with separate directional attachments may need only one body render. Record which parts turn and how the player can identify the active side.

Start new buildings at 50 degrees above ground. In the first clay comparison, check visible top depth, front height and footprint against a stock peer. A horizontal circle projects to about 77% as tall as wide at this angle. Verify the same framing in game. Keep color and shadow registration together.

During the first motion review, inspect the packed atlas playing at game size and enlarged. Follow a fold, pin or scratch through one cycle. If grain stays in place as the part moves, compare raw frames with the atlas before editing the material. See the [rendering guide](../standards/RENDERING.md#sprite-rules).

### 2. Grayscale silhouettes

The mockup is a cheap untextured blockout on the Factorio rig, rendered with the same camera, shadow, and footprint as the finished sprite. Use one gray clay material. A blockout shows the silhouette, the walk line, the mouth, the chimney, and the main masses. It does not need fine stonework or any surface finish. It does need varied forms. A stack of rectangles is not a blockout.

Make three blockouts, each a different silhouette or construction. Render them one at a time as standalone gray images. Show them beside the stock machine of the same footprint. The user picks one, or says what to change. Do not make a set of nine. Do not use a painted 2D image as the thing the user approves. A painting will not keep the game camera, and the 3D step would have to reinterpret it. Do not apply textures to these first models.

### 3. Refined grayscale construction

Develop the selected direction. Check how the mechanism is supported, the tool meets the work and the foundation sits at the walk line. Show the selected construction in clay for review.

When you show a doodad or building for review, include a short parts list. Name each visible piece the user might mention, and say in one line where it sits and what it does. Use those names in later notes. Update the list if a revision adds, removes, or renames a part.

### 4. In-game grayscale review for buildings

Hover over the machine in Factorio. Use the yellow selection box to judge whether the supporting feet and base feel centered on the occupied tiles. A tall frame or swinging tool can extend beyond the box. Compare the front edge with a stock peer as a second check. Walk around the base to verify collision separately. Inspect the intended facings in clay, including joints that the first view hides.

For a placement correction, compare one still with the same box before and after the proposed shift. If only the position changes, apply the same offset delta to idle and working color and shadow layers for the affected facing. Preserve the shadow’s relative offset. Confirm the result in game. The [Helve miner](../../briefs/buildings/helve-miner.md) needed a five-screen-pixel lift only when facing north. No frames needed rerendering.

After the construction direction is selected and before material or animation work, place the clay building next to representative vanilla entities in Factorio. Check footprint, front edge, walk line, neighboring tiles, scale and the details visible at normal zoom and close up. If size is uncertain, compare footprints using the same model where practical. Confirm placement and size with the user. Standalone doodads skip this game check.

### 5. Materials and textured still

If the mechanism blends into the frame, check [lighting and self-shadow](../standards/RENDERING.md#lighting-and-self-shadow) before changing the finishes. Use [polished edge wear](../standards/MATERIALS.md#polished-edge-wear) where repeated contact exposes bright metal.

After the gray construction is accepted, look in the material library. If a needed surface is missing, or if a new surface would make the building read better, make that material and render it on the swatch sheet before finishing the sprite. Do not wait to be asked. Do not finish a model on a recolor of the old noise shader when the building needs a real surface. The user can reject a swatch the same way they reject a blockout.

Build the chosen blockout into one finished static sprite: color, shadow, and placement next to the stock machine. If two blockouts were close, finish those two and let the user pick again. Fine-tune the winner. Keep any part that will later move, such as the fire or a glow, as its own piece. Do not animate in this step. The user accepts the static sprite before the work moves on.

### 6. Animation

Animate only after the static sprite is accepted. Animate the pieces that were kept separate. Do not rebuild the building in order to animate it.

Follow the drive through connected gears, shafts, rollers and fasteners. Compare poses to verify attached hardware turns with its shaft and the housing stays fixed. Check surface coordinates as well as geometry. Use object space for rigid parts and rest coordinates for deforming ones where appropriate. Inspect both normal and close views. Report actual mechanical faults separately from judgments about visibility. Wear, subtle machining marks and reflected light can carry rotation without exaggerated stripes.

### 7. Final in-game playtest for buildings

For directional machinery, rotate the same placed building through every supported facing and back to the start. Check the yellow box, idle pose, working loop and shadow in each view. Confirm the visible connections agree with the actual ones. For a miner, place a receiver at each tested outlet, verify ore arrives and check that a blocked outlet stops the machine.

Compare idle and working states in Factorio with the approved footprint. Check placement, shadows, neighboring entities and playback through the loop. Record unresolved issues and obtain the user's decision on the milestone.

### 8. Archive and retrospective

Follow [review and handoff](../standards/REVIEW_AND_HANDOFF.md).

## Construction references

### Lessons from the Auger

- **Give the agent a hard problem and room to solve it.** The user preferred the results from a more capable model for work that combined art direction, mechanical reasoning and Blender programming. When delegating, preserve the design constraints and review gates, but let the builder choose the construction. Ask for three different ways to do the job, not three cosmetic variations.
- **Make the mechanism legible.** Trace power from its source through the drive to the working end. The Auger's exposed screw, crank and moving linkage were worth more than decorative detail. Give rotating parts real axes, support the shafts, and leave clearance through the entire stroke. Check the motion at game size.
- **Build from parts, not pasted sprites.** Check [Doodad Workshop](../../doodads/README.md), `core/ironwork.py` and `textures/materials.py` before reinventing something. A component is one reusable part; a doodad is a connected mechanism. Define parts in their own coordinates, expose named sockets and render the assembly in the host machine's light. Previews are for discovery, not for compositing onto the machine.
- **Test the surface and the construction separately.** Try finishes on a broad plate, a vertical face and a curved part at sprite scale. If a wide surface still looks stretched, ask where a real builder would put a joint or a replaceable wear face before adding more noise.
- **Protect the approved reference.** Keep the chosen blockout and idle sprite reproducible. Pose moving parts from an absolute cycle phase, use one crop per layer across the loop and check the wrap. Headless checks prove behavior, not visual quality. Review the sprite in game before declaring it finished.

### What the game has already taught us

When the user looks at a sprite in Factorio and says what is off, record the decision in the brief and summarize reusable lessons here. Do not leave it as a one-time tweak.

- Do not leave a fuzzy shadow. Stock shadows are a hard, nearly opaque shape. A soft gray blur reads as wrong next to a chest or a furnace.
- Shadows fall straight to the right, the way stock chests and furnaces do.
- Do not let the player walk onto the building. The solid body stops where the character stops. Match the walk line of the official entity with the same footprint. A thin lip may hang past that line. A full-width floor must not.
- Early buildings look simple. Later buildings look more finished, and they show the materials they are made from. Do not give a stone furnace the finish of an electric one.
- A plain shape with a speckle pattern is not a building. Put in the effort the design needs: the stage of the game, the materials in the recipe, and the parts that show what the machine does.
- Do not build the next machine out of a few flat boxes with one flat color. The cobble furnace was rejected for that: it was the crate's shape again. A stone furnace needs its own silhouette, a taper or a curve, separate stones, a deep mouth, and color that changes across each stone.
- Do not leave a filler body showing through the masonry. The kiln, cairn, and arch were rejected for a gray cone visible in the gaps. Bricks or rocks are the body. A gap shows another brick, or mortar, or shadow.
- The top of a furnace is a chimney: a shaft with an opening. Do not cap it with a ring of spheres. That read as a flower on the kiln, the cairn, and the arch.
- Cairn and arch are discarded. Do not keep iterating a pile of small random pebbles. The arch over the arch furnace's mouth was fine. The pebbles were too small, too random, and the gray body showed through.
- Dome is the shape to keep: cone, stone texture, recessed mouth, chimney. Do not break that cone up with a scatter of small round pebbles. Added pieces are larger, and they are placed on purpose.
- Hearth stays a taper with a chimney and color that changes up the body. Do not build it from stacked toroids. That read as coiled clay. Courses are separate bricks that follow the curve, closer to cut blocks than to a snake.
- The steel-furnace blockouts were rejected as flat stacks of rectangles. A building needs varied 3D forms: round stacks, pipes or ducts, plates, a recessed mouth, and a silhouette that is not a box. Detail on a boring mass does not fix the mass. The stock steel furnace is interesting because those forms are already different from each other.
- The drum furnace is the steel direction to keep. The surfaces are the bottleneck. Do not reuse one noise shader with a new tint and call that a new material. Brick, steel, rust, soot, and pipe metal have to read as different surfaces.

- The Auger's shape and iron finishes worked in game, but the wide chute read as one stretched texture. On exposed working surfaces, break up the span with functional parts: a narrow channel, folded sides, a replaceable plate or a joint where the wear changes. Keep the ore path clear.

### Building art direction

Design machinery that belongs in Factorio and rewards closer inspection. Make the job apparent at normal zoom and let the player discover smaller details up close.

**Foundation.** Design the support and footprint with the first silhouette. A plain slab with decoration added later makes the machine look mounted on a plaque. Show how the loads reach the ground through cast steps, clipped edges, mounting feet, ribs, bearing seats or recessed mechanisms. Choose features that serve this machine. A rectangular outline can still have an interesting structure.

**Player-facing surfaces.** Check the calibrated game view during grayscale construction. Resolve broad, unfinished faces with changes in depth or purposeful features such as inspection covers, bolt patterns or bearing housings. Preserve quiet areas and smooth working faces where they explain the function. A roller or die can be smooth. Avoid filling every gap.

**Restraint.** Favor believable wear, fine machining and subtle motion. An agent missing a detail in a render is weak evidence about what a player can see. Before enlarging, brightening or increasing contrast, compare normal zoom with close inspection. If readability remains uncertain, show both views and defer to the user's judgment.

#### Short self-review trial for the next three buildings

Before a major review, use the current renders and existing checks for a brief pass over the foundation, player-facing faces, working connections, materials appropriate to this phase and fit to the brief. Fix clear defects in scope. Leave subjective choices for the user. Reuse accepted work and limit changes and verification to the affected parts where practical.

Do not add renders, variants, research or delegation solely for this checklist. At each retrospective, note a defect caught, any corrective revision avoided, unnecessary work and whether the benefit justified the usage. Record uncertainty if the savings are unclear. Track the three results in [the handoff](../../PROJECT_PLAN.md) and then decide with the user whether to retain, revise or drop the trial.
