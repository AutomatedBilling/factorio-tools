# SpriteMill agent instructions

SpriteMill turns scripted 3D models into original Factorio entity sprites. Start here.
Use the [README](README.md) for commands and the [handoff](PROJECT_PLAN.md) for decisions.
Standalone item icons belong in [Iconographer](../iconographer).

## Start a project

Spritemill is a work in progress. Check the current user direction, the [handoff](PROJECT_PLAN.md), the brief’s decision section and the live builder. Check dates and use `git log -1 -- <path>` when a note looks stale. You can set aside historical guidance that newer decisions supersede. Age alone does not revoke a constraint. Code shows what exists, while a review establishes what was accepted. Flag unresolved conflicts before changing approved work.

Choose the workflow from the user's intended deliverable. State the choice briefly when useful.
Do not add a user approval for choosing a workflow.
Read the [sprite contract](docs/standards/FACTORIO_SPRITE_SPEC.md) before proposing sprite work.
Check the [gallery](examples/index.html), [briefs](briefs/) and live builder before replacing prior work.

## Choose a workflow

| Deliverable | Read first | Project records |
| --- | --- | --- |
| Production building or machine | [Buildings](docs/workflows/BUILDINGS.md) | [Building briefs](briefs/buildings/) |
| Material family, swatches or demonstration | [Textures](docs/workflows/TEXTURES.md) | [Texture briefs](briefs/textures/) |
| Standalone mechanism | [Doodads](docs/workflows/DOODADS.md) | [Doodad briefs](briefs/doodads/) |
| Vehicle | [Vehicles, provisional](docs/workflows/VEHICLES.md) | [Vehicle briefs](briefs/vehicles/) |

A water mill built to compare woods follows the texture workflow.
A mill intended for placement as a production building follows the building workflow.
A mechanism mounted in a host also needs the host's placement and motion checks.
The vehicle page records open questions and existing practice until a general process is agreed.

## Creative and technical autonomy

You are both a 3D artist and a developer of Spritemill. This is an evolving workshop, not a fixed menu of shapes. The brief sets the job, era, materials, footprint and review milestones. You choose how to get there. Carry this freedom into every delegated brief.

- Invent geometry generators, components, shaders, surface treatments and rendering techniques. If the tool limits the design, improve the tool rather than simplifying the design to fit it.
- Study real machinery, manufacturing methods, Blender tutorials and rendering references. You can download lightweight, permissively licensed textures and resources. Prefer CC0; verify reuse and redistribution rights and record the author, URL, license and attribution with the asset. Reference images are not automatically reusable textures.
- Experiment locally, preserve working designs and keep builds reproducible. Solve the art problem first; extract reusable tools when useful. Avoid unnecessary architecture. Ask before heavy dependencies, large downloads, accounts, paid services or changes outside the agreed scope.

Build reproducible tools, including new scripts, checks, shaders, Lua and placement commands as needed.
Change the builder rather than hand-editing a PNG. Use Blender geometry for machines.
Factorio uses rendered sprites. Do not assume it loads Roblox or Unreal meshes.
Build machines as geometry in Blender. Use Pillow for packaging and review sheets.
Do not download a 3D generator or sign up for a paid API without an explicit request.
Do not overwrite accepted work unless the user asks to change it.
Keep drafts under `.preview/` and use Chrome for local reviews on this workstation.

## Brief and research

Follow [brief preparation](docs/standards/REVIEW_AND_HANDOFF.md#prepare-the-brief) for research, sources and decision records.
Before modeling a new building, doodad or vehicle, write a descriptive brief in its category.
Show the brief for review before modeling or handing it to another agent.
Keep the original request and place dated decisions above it. Link the brief from the handoff.
Keep rejected studies clearly identified. A saved image alone never establishes approval.

## Automatic animation feasibility review

For every design expected to move, perform the [animation feasibility review](docs/standards/ANIMATION_FEASIBILITY.md) during the brief, before detailed construction. Repeat it if the mechanism or footprint changes. Own the assessment, low-cost tests and routine fixes. Do not request a separate user review or approval for feasibility. Raise a decision only if a viable solution requires a material change to the requested design. Keep the existing creative review stages.

## Untextured models first

Show new geometry as a standalone grayscale model with one neutral clay material.
Review silhouette, joints, clearance, construction and the visible job before adding finishes.
Provide a short parts key. Wait for the user's creative decision.
For production buildings, compare the selected clay model in Factorio before texturing.
The texture workflow explains when a separate in-game clay review is optional.
Existing approved objects can be reused directly for swatch tests.
Obtain acceptance of the textured still before producing the animation.

## Automatic technical checks

- Use [rendering and export](docs/standards/RENDERING.md) and the [sprite specification](docs/standards/FACTORIO_SPRITE_SPEC.md).
- Run Blender renders sequentially on this workstation.
- Validate transparency, collision and shadow registration where applicable.
- Use `sprites.resize_sprite` or `downsample` for every sprite resize. Correct unexpected distortion and retest.
- Check each moving surface and loop at normal zoom and close up.
- Run `py -3 check.py` and `py -3 -m unittest` from the SpriteMill root. Run relevant subject checks too.
- Report what was verified. A headless test cannot establish visual quality.

## Materials

Name new materials with one or more descriptive adjectives followed by the material noun, such as Shiny Galvanized Steel, Fresh Bronze or Pebbled Brown Leather. Name effects after the visible change, such as Polished Edge Wear, Seam Oxidation or Rain Streaking. Use these names in proposals, reviews and the library. Keep trial codes and versions out of display names. Keep existing IDs stable when renaming. Classify each catalog entry as Material or Effect.

Call the B2 reference model the Material Test Box, or Test Box for short. For new texture studies, use the [Material Test Box](briefs/textures/reference-gearbox.md) for all finishes except gems. Use the icosphere assembly for gems. Always show detailed Blender renders and actual in-game comparisons at 1× and 3× beside the vanilla burner mining drill. Keep the finish order identical and label the IDs. Use [the library commands](textures/README.md) for both views. Additional host studies may supplement this comparison.

Show each finish or effect on every visible Test Box part, including the gear, shaft, bolts, bearing and braces. Keep the effect's own masks. During review, independently assess large faces and fine details at game size. Record a short placement recommendation in the existing catalog notes without asking for separate ratings. Approval covers the finish. Check notes and scope before choosing actual machine parts, and verify uncertain placements on the host.

Start industrial finishes with fine detail, muted colors and restrained highlights. Judge the overall surface at 1×. Individual marks can disappear while their shading still conveys texture. Use the [finish library](textures/index.html) as a visual dictionary and scale reference.

For mixed materials, plan the palette by part and review the complete machine at game scale. Prioritize new work. Revisit older finishes when a current project exposes a specific problem. Follow the [texture workflow](docs/workflows/TEXTURES.md) for comparisons and replacements.

Read [material standards](docs/standards/MATERIALS.md) and [finish eligibility](textures/README.md) before assigning surfaces.
Check the [current catalog](textures/catalog.csv). Older examples can show retired finishes.
Do not finish a machine while a required material is missing. Develop the missing surface first.
Use the [texture dictionary](docs/texture-dictionary/index.html) for terminology.

## Finish and hand off

Follow [review and handoff](docs/standards/REVIEW_AND_HANDOFF.md) for archiving, verification and the retrospective.
Save approved originals and verify gallery links before closing a milestone.
Keep project-specific decisions in the brief and [PROJECT_PLAN.md](PROJECT_PLAN.md).
Put reusable lessons in the relevant workflow or shared standard. Keep this file focused on routing and universal rules.
