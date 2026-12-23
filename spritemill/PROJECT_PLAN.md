# Spritemill project plan

## Goal

Give this workspace a repeatable, AI-first way to make Factorio entity art from 3D models. An agent takes a brief, writes the programs it needs, renders Factorio-ready sprites, and hands back files a mod can load. New assets get new programmatic resources: builders, subjects, checks, Lua, and preview placement. Do not treat the current scripts as a closed list.

The first deliverable is this documentation. The first working proof is a static original crate, rendered with a Factorio camera and shadow, placed in the game next to the wooden chest.

## Why this is the bottleneck

Prototype work in this workspace already moves. Forest Crawler can spawn, drive, and harvest on stock spidertron art. Latitudinal biomes can change the map. The pictures still look borrowed, and a new machine cannot look like itself until someone produces layered sprites.

Wube's own process is the right model: 3D first, then a fixed camera, then 2D sheets. Community modders already reverse-engineered enough of that camera to ship vanilla-looking buildings. AI can now produce 3D models. The missing piece is a local machine that turns those models into Factorio sprites.

## Success criteria

A later working version of Spritemill is successful when all of these are true:

- One command renders a color sprite and a separate shadow from a 3D model.
- The PNGs meet [docs/FACTORIO_SPRITE_SPEC.md](docs/FACTORIO_SPRITE_SPEC.md).
- The result can be placed in Factorio 2.1 with `scale = 0.5`.
- The object reads as a Factorio entity at normal zoom, next to a wooden chest.
- Changing the model and re-running the command updates the sprites. No hand-edited PNG is required.
- The files are original. No Wube pixels are copied into the repo.

A later milestone adds a turntable. Forest Crawler's 64-facing body is a stretch goal after a static entity already looks at home.

## Do not

- Do not replace iconographer. Item icons stay there unless a later pass renders them from the same model.
- Do not copy, recolor, or trace Wube sprites.
- Do not chase every Space Age shader trick, including asteroid normal maps.
- Do not start a swarm of paid 3D APIs before the local Blender rig exists.
- Do not start with the Forest Crawler body. That is a 64-facing walker with sockets, shadows, and a saw.
- Do not ship a public mod portal pack from this folder. This is a local helper.

## Phased path

### Phase 0 — documentation (this folder, now)

Record the goal, the official Wube process, the modder recipes, xQc's AI 3D workflow, the sprite spec, and the automation split. Stop and review before writing a renderer.

### Phase 1 — calibration rig

Headless Blender scene with Factorio camera, sun, transparent background, and a separate shadow. Render a simple original crate. Compare it in-game next to the wooden chest. Tune camera, light, and color until the crate sits on the same ground.

### Phase 2 — one static entity

Color sprite, shadow, `scale = 0.5`, and a generated Lua snippet. Place it. This is the first real proof that the machine works.

### Phase 3 — model sources

Prefer scripted hard-surface Blender models for machines. Try an AI 3D generator only after the rig can make a crate look at home. Blind-test generators in-game.

### Phase 4 — turntable

16 facings first, then 64. Only then a vehicle body.

### Phase 5 — Forest Crawler

New body, stock legs left on `__base__` paths, icons rendered from the same model.

## Working rules

- Build the program that makes the asset. A new entity gets a subject, a builder, a check, and a preview placement.
- When in-game feedback names a look or a placement problem, record it in [GROK.md](GROK.md). Do not leave it as a one-time tweak.
- Judge sprites in Factorio, at the camera distance people play at.
- Do not leave a fuzzy shadow. Stock shadows are hard and nearly opaque, and they fall straight to the right.
- Do not let the player walk onto the building. The solid body stops at the walk line of the official entity with the same footprint.
- Keep color and shadow as separate files.
- Draw at 64 PNG pixels per tile and set `scale = 0.5`.
- Do not run many Blender jobs at once. One render at a time until the rig is stable.
- Write style rules before generating a pile of models.
- If a generator needs an account or a paid key, stop and ask. Do not sign up on your own.

## Current status

The crate and the 3×3 dark furnace still load. The cobble furnace was rejected as flat boxes. Of the five stone attempts, cairn and arch are discarded. Kiln, dome, and hearth are the ones being revised: no gray body showing through the bricks, a chimney instead of a ring of spheres, a dome broken up on purpose, and a hearth made of separate curved-course bricks instead of toroids.

## Next step

Review the revised kiln, dome, and hearth in game, next to the stock stone furnace. Do not bring cairn or arch back. Do not go back to a few flat boxes with one flat color. Do not jump to a complicated assembler or to the Forest Crawler body.
