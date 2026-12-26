# Agent instructions

This folder is Spritemill, an AI-first Factorio tool for turning 3D models into entity sprites. It lives in the `factorio-tools` repo. `README.md` is the map. This file is how to work here.

You are allowed to add scripts, subjects, Blender builders, checks, Lua, and preview placement. The crate and the furnace are a starting set, not a closed list. When a brief needs something the current programs do not do, write the new program and run it. Do not stop at a one-off picture. Do not hand-edit a PNG. The pictures are judged in the game, so build the tool that can make the next one the same way.

Use [PROJECT_PLAN.md](PROJECT_PLAN.md) for current decisions, review rows and historical names. Preserve the user's decisions here as art direction, not a queue of tasks. Do not download a 3D generator or sign up for a paid API unless the user asks for that later phase.

## Starting and handing off a project

Spritemill is a work in progress. Check the current user direction, the [handoff](PROJECT_PLAN.md), the brief’s decision section and the live builder. Check dates and use `git log -1 -- <path>` when a note looks stale. You can set aside historical guidance that newer decisions supersede. Age alone does not revoke a constraint. Code shows what exists, while a review establishes what was accepted. Flag unresolved conflicts before changing approved work.

For **every new doodad, building or vehicle**, save a Markdown brief in [briefs/](briefs/) using a descriptive filename before modeling. Show it for review. Keep the original request as a record and put dated decisions above it as the design evolves. Link the brief from the handoff. Keep rejected studies clearly labeled so a future agent can learn from them.

Use Chrome for local reviews on this workstation. When a design reaches a useful milestone, preserve a representative original render and any lasting review page in the matching [examples category](examples/README.md). Keep drafts under `.preview/`. Check that gallery links work from a fresh checkout.

## Creative and technical autonomy

You are both a 3D artist and a developer of Spritemill. This is an evolving workshop, not a fixed menu of shapes. The brief sets the job, era, materials, footprint and review milestones. You choose how to get there. Carry this freedom into every delegated brief.

- Invent geometry generators, components, shaders, surface treatments and rendering techniques. If the tool limits the design, improve the tool rather than simplifying the design to fit it.
- Study real machinery, manufacturing methods, Blender tutorials and rendering references. You can download lightweight, permissively licensed textures and resources. Prefer CC0; verify reuse and redistribution rights and record the author, URL, license and attribution with the asset. Reference images are not automatically reusable textures.
- Experiment locally, preserve working designs and keep builds reproducible. Solve the art problem first; extract reusable tools when useful. Avoid unnecessary architecture. Ask before heavy dependencies, large downloads, accounts, paid services or changes outside the agreed scope.

## Untextured models first

The first 3D models of a new item are grayscale machines with no textures applied. Render them as standalone images and stop for review. Form shading from the rig is enough: one gray clay material, no grain, wear, rust, paint or other finish. Judge silhouette, construction, joints, clearance and whether the mechanism reads. Do not start from a textured model.

Keep that untextured review separate from surface work. After the user accepts the gray model, apply textures and continue the usual still, then animation, gates. A textured render is not a substitute for the gray review. Do not infer approval from a saved gray image.

## What this tool is for

Entity sprites: buildings, vehicles, shadows, and later turntables. Item icons stay in [iconographer](../iconographer). Do not draw a whole machine with Pillow geometry.

Read the [sprite contract](docs/FACTORIO_SPRITE_SPEC.md) before proposing work. [Research](docs/RESEARCH.md) and [automation notes](docs/AUTOMATION_PATH.md) explain the original approach; the live rig and current feedback supersede their starting assumptions.

Forest Crawler's art notes are outside this repository. Consult them when available if the subject is that vehicle:

- [visual-design.md](../../mods/forest-crawler/docs/visual-design.md)
- [picture-options.md](../../mods/forest-crawler/docs/picture-options.md)

## How to render

From this folder run `py -3 check.py` and `py -3 -m unittest`. For an isolated render use `py -3 make.py drum --draft`. Normal renders update tracked files and may copy into the external preview mod. See [README.md](README.md) for paths and commands.

Color and shadow are separate files. Place the result with `/spritemill-preview` and look at it next to a stock machine of the same footprint.

Prefer scripted hard-surface models for machines. Do not use an AI mesh generator until the rig can make a crate look at home, and only after the user has approved any account or key.

## Sprite rules

- PNG, RGBA, real transparency.
- High-definition art: 64 PNG pixels per tile, `scale = 0.5`.
- Shadow is its own file with `draw_as_shadow = true`.
- Do not bake a black outline. The game draws one from the alpha.
- Do not pack a mip strip on the right.
- Do not copy a Wube PNG into this repo or into a mod to recolor it.
- Judge the picture in-game at normal zoom. A gallery render is not the test.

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

## How to design a doodad

A doodad is a small working mechanism, not a Factorio building. It has no recipe, footprint, walk line or in-game placement. The brief still comes first: what the mechanism does, what the player should see, and the mistakes already rejected for this kind of machine. Show that brief to the user before any model exists.

After the brief is accepted, build the first 3D models with no textures. Render each construction as a grayscale machine and show the standalone close-up and 64 px/tile sprite, with a short parts list. Stop for review. Judge silhouette, joints, clearance and whether the mechanism reads. Apply textures only after the user accepts the gray model. Keep stills first, then animate the chosen construction.

## Build process

Most finished Factorio buildings are animated. Animation is expensive, so a design has to be accepted as a static sprite before any of that work starts. Do not skip ahead. Do not start a later step until the user accepts the current one.

### 0. Reference research

Before drafting a brief for a new machine, building, vehicle or mechanical doodad, research real equipment that does the same job. Scale the search to the complexity of the design. Research is part of preparing the brief and needs no separate approval.

- Look through manufacturer catalogs, engineering references, technical drawings and photographs of modern or historical machinery.
- Learn the names of the mechanism and its parts. Prefer authoritative technical sources when checking how the parts move, connect and transmit power.
- Compare silhouettes, proportions and construction details. Look for an arrangement or variation the initial request might have overlooked.
- Bring useful discoveries to the brief review. Explain which details you would preserve, adapt or simplify for an original sprite. Treat reference images as study material unless their license explicitly permits reuse.

### 1. Brief

Write a design brief before any model exists. The brief names the stage of the game, the recipe materials, the footprint, the parts that show the job, and the mistakes already rejected for this kind of building. It also names the surfaces the building needs: brick, stone, steel, pipe, rust, soot, or whatever the recipe and the job call for. Show that brief to the user. If another agent will build from it, the user reviews the brief before that agent receives it.

Include this section in each new brief. Keep the findings in the brief itself and link directly to the useful sources so the next agent can revisit them.

```markdown
## Real-world references

### Sources
- [Source name](URL) - What this reference helped establish.

### Design observations
- Describe the relevant construction, characteristic shapes and proportions, and mechanical principles worth preserving.

### Opportunities
- Suggest a variation or detail worth exploring and explain how it could improve this design.
```

Name the surfaces the building will need, but do not make swatches or apply finishes yet. The first models are untextured. Texture work starts after the user accepts the gray construction.

### 2. Grayscale silhouettes

The mockup is a cheap untextured blockout on the Factorio rig, rendered with the same camera, shadow, and footprint as the finished sprite. Use one gray clay material. A blockout shows the silhouette, the walk line, the mouth, the chimney, and the main masses. It does not need fine stonework or any surface finish. It does need varied forms. A stack of rectangles is not a blockout.

Make three blockouts, each a different silhouette or construction. Render them one at a time as standalone gray images. Show them beside the stock machine of the same footprint. The user picks one, or says what to change. Do not make a set of nine. Do not use a painted 2D image as the thing the user approves. A painting will not keep the game camera, and the 3D step would have to reinterpret it. Do not apply textures to these first models.

### 3. Refined grayscale construction

Develop the selected direction. Check how the mechanism is supported, the tool meets the work and the foundation sits at the walk line. Show the selected construction in clay for review.

When you show a doodad or building for review, include a short parts list. Name each visible piece the user might mention, and say in one line where it sits and what it does. Use those names in later notes. Update the list if a revision adds, removes, or renames a part.

### 4. In-game grayscale review for buildings

After the construction direction is selected and before material or animation work, place the clay building next to representative vanilla entities in Factorio. Check footprint, front edge, walk line, neighboring tiles, scale and the details visible at normal zoom and close up. If size is uncertain, compare footprints using the same model where practical. Confirm placement and size with the user. Standalone doodads skip this game check.

### 5. Materials and textured still

After the gray construction is accepted, look in the material library. If a needed surface is missing, or if a new surface would make the building read better, make that material and render it on the swatch sheet before finishing the sprite. Do not wait to be asked. Do not finish a model on a recolor of the old noise shader when the building needs a real surface. The user can reject a swatch the same way they reject a blockout.

Build the chosen blockout into one finished static sprite: color, shadow, and placement next to the stock machine. If two blockouts were close, finish those two and let the user pick again. Fine-tune the winner. Keep any part that will later move, such as the fire or a glow, as its own piece. Do not animate in this step. The user accepts the static sprite before the work moves on.

### 6. Animation

Animate only after the static sprite is accepted. Animate the pieces that were kept separate. Do not rebuild the building in order to animate it.

Follow the drive through connected gears, shafts, rollers and fasteners. Compare poses to verify attached hardware turns with its shaft and the housing stays fixed. Check surface coordinates as well as geometry. Use object space for rigid parts and rest coordinates for deforming ones where appropriate. Inspect both normal and close views. Report actual mechanical faults separately from judgments about visibility. Wear, subtle machining marks and reflected light can carry rotation without exaggerated stripes.

### 7. Final in-game playtest for buildings

Compare idle and working states in Factorio with the approved footprint. Check placement, shadows, neighboring entities and playback through the loop. Record unresolved issues and obtain the user's decision on the milestone.

### 8. Archive and retrospective

Follow the saving and handoff steps below.

## Saving a final doodad or building

Treat natural approval such as "this is the final version", "let's finalize this", or "looks good, save it" as a request to archive the finished item. No special phrase or second confirmation is needed. Approval of an intermediate study or a request for further changes alone does not finalize the item.

1. Save the approved full-resolution GIF showing one complete operating cycle in `examples/doodads/` for a doodad or `examples/machines/` for a building. Copy the approved original when available. If only the finished animation exists, render its GIF first. If motion is unfinished, record what remains and keep the still labeled as a study.
2. Embed the GIF in the matching section of [examples/index.html](examples/index.html) with a descriptive title, alt text and a link to the GIF. Update [examples/README.md](examples/README.md) at the same time. Use stable relative paths and update an existing entry for the same design.
3. Verify the saved GIF animates, matches the approved render and opens from the gallery offline. Record the accepted version in the brief and handoff. Complete the save before the retrospective.

## Wrap-up and handoff

When the user is ready to close a project, proof of concept or milestone, hold a short retrospective before handing it off. Do this even if the work stops at a static design. Cover both the result and how we worked together.

Ask these three questions one at a time, in order. Give the user room to answer before moving on. If the user leads the discussion, follow their lead and don't repeat questions they've already answered. Contribute your own candid observations, using specific decisions, renders, tests or in-game feedback as evidence.

1. **What went well?** Identify what made the result work and what made collaboration easier. Name the decisions, tools or review steps worth repeating and explain why they helped.
2. **What didn't go well?** Pinpoint where the result fell short, a misunderstanding caused rework, or a problem surfaced later than it should have. Describe the impact and distinguish what we observed from what we suspect caused it.
3. **What could be improved?** Turn the most important lessons into concrete changes for the next project. Say when to apply each change and how the next agent could tell whether it helped.

Close by summarizing what to keep, what to change and what remains open. Let the user correct the summary. Record agreed, reusable lessons in this file and project-specific decisions, limitations and next steps in [PROJECT_PLAN.md](PROJECT_PLAN.md). Identify materials, parts, assemblies and checks worth carrying forward. Name a plausible second use before generalizing a one-off detail. A suggested improvement is not approval to implement it.

## Do not

- Do not start with Forest Crawler's body sheet.
- Do not treat xQc's Roblox or Unreal pipeline as if Factorio loaded 3D meshes.
- Do not trust a generator's "transparent" PNG without checking the alpha.
- Do not run many Blender renders at once on this machine.
- Do not overwrite a sprite the user has already accepted unless they asked for that file to change.
- Do not hand a design brief to another agent until the user has reviewed it.
- Do not animate a building before the user has accepted its static sprite.
- Do not reuse one noise shader with a new tint and call that a new material.
- Do not apply textures to the first 3D models of a new item. Review those as untextured grayscale machines first.
- Do not finish a textured model while a surface the brief needs is still missing from the material library.
- Do not use Blender's built-in Brick Texture. It looks cheap. That ban covers fired brick, steel plate, panel seams, and any other surface. Masonry still has to read as brick or stone; the default Brick node is not the way to do it.
- Do not use Checker Texture except for a specific debug or mapping check.
- Do not fake panel seams with Brick Texture. A repeating joint grid on steel looks like a built-in Blender effect.

## Lessons learned

### Lessons from the slider crank

Trace power from the axle to the tool. Inspect the supports, fasteners and joints from another angle when a link hides them. Check both ends of travel, intermediate clearances and loop closure. A visually convincing pose can hide an unsupported pin.

For a reusable mechanism, expose dimensions a machine builder would choose. Derive dependent dimensions and reject impossible combinations. Try several configurations through the public function, varying one parameter at a time. Record what required manual work, and wait for a host machine to justify more controls. Judge the result by how it serves a finished sprite.

### Lessons from gear pairs

Test a typical configuration and the extremes of a reusable builder in grayscale before texturing or animation. Compare the close-up and the game-size sprite. For the gear pairs, the 10:1 example exposed inconsistent face widths and oversized hubs that looked plausible near 1:1.

Before choosing a gear ratio, check how many frames the host allocates per turn of the fastest shaft. Watch the teeth and spokes at game size and speed, including the wrap. A closed loop can still appear to jump or reverse. See [frame budgets](doodads/README.md#choosing-a-ratio-for-a-fixed-frame-budget).

### Lessons from material review

Before assigning finishes, follow the [texture library README](textures/README.md) and check each finish in the [catalog](textures/catalog.csv). Current review decisions take precedence over older examples in the [finish guide](docs/TEXTURE_STRATEGY.md). Keep color contrast restrained and let relief and roughness describe the surface. Finer grain can suggest a larger casting. Avoid orange camouflage, uniform corrosion and periodic wavy streaks. Compare finishes on real assemblies in the same light, camera and motion, then check sprite size. Keep grain attached to rigid parts and use rest coordinates on deforming wire.

### Lessons from the Auger

- **Give the agent a hard problem and room to solve it.** The user preferred the results from a more capable model for work that combined art direction, mechanical reasoning and Blender programming. When delegating, preserve the design constraints and review gates, but let the builder choose the construction. Ask for three different ways to do the job, not three cosmetic variations.
- **Make the mechanism legible.** Trace power from its source through the drive to the working end. The Auger's exposed screw, crank and moving linkage were worth more than decorative detail. Give rotating parts real axes, support the shafts, and leave clearance through the entire stroke. Check the motion at game size.
- **Build from parts, not pasted sprites.** Check [Doodad Workshop](doodads/README.md), `ironwork.py` and `materials.py` before reinventing something. A component is one reusable part; a doodad is a connected mechanism. Define parts in their own coordinates, expose named sockets and render the assembly in the host machine's light. Previews are for discovery, not for compositing onto the machine.
- **Test the surface and the construction separately.** Try finishes on a broad plate, a vertical face and a curved part at sprite scale. If a wide surface still looks stretched, ask where a real builder would put a joint or a replaceable wear face before adding more noise.
- **Protect the approved reference.** Keep the chosen blockout and idle sprite reproducible. Pose moving parts from an absolute cycle phase, use one crop per layer across the loop and check the wrap. Headless checks prove behavior, not visual quality. Review the sprite in game before declaring it finished.

### Lessons from the Geneva drive

- **Keep stills first, then animate the chosen construction.** Three different Geneva studies, a still review, and motion only on the station table let the user pick a silhouette before paying for a loop. Once the parts and the Geneva pose were real, animation was the same assembly moving through a cycle, so later notes stayed cheap to apply.
- **Name the parts when you show the work.** The user had to invent labels such as driving gear, driven gear and hubcap, while the builder was using locking disc, index plate and station table. After a doodad or building preview, give a short parts list: the name you will use, and one line for what it is. The next review can tell this helped if the notes use those names, or if the user says the list was enough.
- **A still is not proof that a mechanism is assembled.** The station-table pin looked seated in the bite, and the missing crank arm only became obvious once the driver turned. Before treating a mechanism still as finished, check one engaged pose and one dwell pose, and look for a real connection from the drive to the pin. Use a second camera when the workshop view hides that joint.
- **Original Geneva review.** On this indexer the wear edges, the crank arm and the seated table did more than the hammered-iron grain. Do not start a new shader from that observation alone.

### What the game has already taught us

When the user looks at a sprite in Factorio and says what is off, write that down here. Do not leave it as a one-time tweak.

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
- A texture has to read on the vertical faces, not only on the top. The first brick and plate shaders were projected from above, so the tops looked patterned and the sides stretched into solid streaks. Map the pattern onto every face.
- Steel plate should read as steel, not as a gray brick wall. Rust is blotchy corrosion. A brown grain that reads as wood is the wrong surface. Do not fake plate seams with Blender Brick Texture. That repeating mortar grid reads as a cheap built-in effect.
- Use tile-scale coordinates for procedural textures. World position works for fixed masonry, but a moving part slides through that pattern. Bind grain, wear and bump to the mesh's **Object** coordinates for moving parts. Avoid **Generated** coordinates: they stretch with the bounding box. Keep lighting, reflections and cast shadows independent of the grain.
- Review a moving surface close up as well as at game size. Track a mark on a sliding rod and another on a rotating rim through the loop. The first Scotch yoke had correct motion but the scratches stayed still; a linkage check alone will miss that.
- Check wear direction after changing coordinate systems. The bright edge finish on the yoke's rod left crosswise bands that read as marble. For sliding metal, try `burnished-iron`: a continuous highlight around the curve and fine wear along the stroke (local Z on `ironwork` cylinders).
- Match the finish to the contact surface. The piston guide slides through a bush, but its spring flexes. Polishing the coil made it look like shiny aluminum. The isolated spring retains satin iron. The revised piston uses honed wire. Reserve the bright burnished finish for sliding shafts such as the inline ram. Keep the wear pattern attached through compression. When a finish is uncertain, compare it on the moving assembly with identical light, camera and timing.
- The Auger's shape and iron finishes worked in game, but the wide chute read as one stretched texture. On exposed working surfaces, break up the span with functional parts: a narrow channel, folded sides, a replaceable plate or a joint where the wear changes. Keep the ore path clear.

### Building art direction

Design machinery that belongs in Factorio and rewards closer inspection. Make the job apparent at normal zoom and let the player discover smaller details up close.

**Foundation.** Design the support and footprint with the first silhouette. A plain slab with decoration added later makes the machine look mounted on a plaque. Show how the loads reach the ground through cast steps, clipped edges, mounting feet, ribs, bearing seats or recessed mechanisms. Choose features that serve this machine. A rectangular outline can still have an interesting structure.

**Player-facing surfaces.** Check the calibrated game view during grayscale construction. Resolve broad, unfinished faces with changes in depth or purposeful features such as inspection covers, bolt patterns or bearing housings. Preserve quiet areas and smooth working faces where they explain the function. A roller or die can be smooth. Avoid filling every gap.

**Restraint.** Favor believable wear, fine machining and subtle motion. An agent missing a detail in a render is weak evidence about what a player can see. Before enlarging, brightening or increasing contrast, compare normal zoom with close inspection. If readability remains uncertain, show both views and defer to the user's judgment.

#### Short self-review trial for the next three buildings

Before a major review, use the current renders and existing checks for a brief pass over the foundation, player-facing faces, working connections, materials appropriate to this phase and fit to the brief. Fix clear defects in scope. Leave subjective choices for the user. Reuse accepted work and limit changes and verification to the affected parts where practical.

Do not add renders, variants, research or delegation solely for this checklist. At each retrospective, note a defect caught, any corrective revision avoided, unnecessary work and whether the benefit justified the usage. Record uncertainty if the savings are unclear. Track the three results in PROJECT_PLAN.md and then decide with the user whether to retain, revise or drop the trial.
