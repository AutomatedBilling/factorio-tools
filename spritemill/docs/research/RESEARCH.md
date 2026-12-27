# Research notes

Historical background. See the [current handoff](../../PROJECT_PLAN.md) for decisions and [README](../../README.md) for working commands.

Gathered December 2026 for Spritemill. Each section says what the source actually proves.

## Wube published the official process

Factorio is a 2D sprite engine. The art is rendered from 3D. Wube wrote that down in Friday Facts. They did not release `.blend` files, exact camera numbers, or `spritesheeter.py`.

### Friday Facts

- [FFF-19](https://www.factorio.com/blog/post/fff-19) (31 Jan 2014). Tomas: the engine works with 2D sprites, and every object, including terrain, was rendered from Albert's 3D models. The pumpjack preview includes a Blender animation still.
- [FFF-133](https://factorio.com/blog/post/fff-133) (8 Apr 2016). Kovarex: the grid is squares, and the game is not a top-down view. Factorio uses a dimetric projection at 45°. A square tile is drawn as a rectangle of 1 by √2. He calls that a lasting compromise. Trains had to be cheated so vertical and horizontal wagons could share station sizes.
- [FFF-146](https://factorio.com/blog/post/fff-146) (8 Jul 2016). Albert's GFX workflow, written for modders:
  1. Designer prototypes with placeholder art.
  2. Art meeting: layers, color, mood, animation.
  3. Sketch.
  4. Model in Blender. One entity is often several layers, assembled again in the engine.
  5. Split MODEL scenes from RENDER scenes. Render layers and compositor nodes so one button re-renders.
  6. Photoshop: almost every sprite gets hand-drawn masks, Multiply and Screen, to push contrast and edges.
  7. After Effects: composite large sets, pre-compose, separate glow and matte layers.
  8. `spritesheeter.py`: pack sheets, write Lua snippets, make GIF previews.
  9. Put it in the game. Expect to go back to Blender.
- [FFF-194](https://factorio.com/blog/post/fff-194) (9 Jun 2017). V453000 on combinators. Models already existed. Rendering was a handful of values. Horizontal and vertical combinators are different models because of projection. Photoshop masks still matter. Ground integration used a Photoshop drop shadow. Spritesheeter cropped to the bounding box and computed `shift`. Lua for the pictures was generated. The lesson they wanted: change two things and regenerate.
- [FFF-218](https://factorio.com/blog/post/fff-218) (24 Nov 2017). High-res tank and player. Re-rendering is never just more pixels. The player lived in 21 Blend files and more than 4,000 sprites, doubled for high-res. They merged that with `bpy` scripts: copy objects, link identical meshes, clean material slots, generate render layers and compositor nodes. Player animations took over 40 hours on one machine, so they rendered across several computers. Color masks want alpha 0.5 unless there is a specific reason.
- [FFF-300](https://factorio.com/blog/post/fff-300) (21 Jun 2019). Albert describes the art job: sprites, concept, 3D modeling, animation, look, style, usability.
- [FFF-357](https://factorio.com/blog/post/fff-357) (24 Jul 2020). The nuke writeup restates the projection problem: the game looks 45° while tiles are top-down squares. Graphics absorb that contradiction. The blast ellipse moves slower vertically so it looks circular on the ground.
- [FFF-411](https://factorio.com/blog/post/fff-411) (17 May 2024). Space Age asteroids left the baked-sprite path. Rotating every asteroid as pre-rendered frames would have been thousands of images, so they used normal maps and shaders. Ordinary buildings and vehicles still use pre-rendered sprites. Fearghall also notes the usual rule: sprites that rotate get a separate image per facing so the lighting stays put.

### What Wube did not publish

- Source `.blend` files
- Exact camera elevation, sun angles, or pixel-per-tile numbers in those posts
- `spritesheeter.py`
- A public palette or contrast spec

Community reverse-engineering fills the camera gap. Treat those numbers as a starting rig, then tune in-game.

## How modders make Factorio 3D art

The public recipe is Blender, an orthographic camera, a sun, a transparent background, and a separate shadow.

### Forum and repo sources

- [Making spritesheets with Blender](https://forums.factorio.com/viewtopic.php?t=5336) (2014). Orthographic camera, position `X: 5, Y: -5, Z: 0`, rotation `X: 45, Y: 0, Z: 45`. Sun lamp so the shadow falls the Factorio way. Shadow-only plane. Parent the model to an empty and rotate 64 frames. Old Spritify addon for packing. Notes that Factorio historically refused images larger than 2000 pixels on a side.
- [Small tutorial for 3D modelling, train rig](https://forums.factorio.com/viewtopic.php?t=92537) (2020). Light from the left at 45°. Camera faces 45° down. Orthographic. Parent camera and light to a non-rendering object and rotate. Front of the locomotive points toward Y+. Pack with TexturePacker or similar. Includes a stretch rig because vanilla wagons change aspect with facing.
- [Sharing my Blender setup and tips](https://forums.factorio.com/viewtopic.php?t=114275) (2024). Valerian's Large Storage Tank. Closest public attempt to match vanilla:
  - Camera orthographic at 45°. In that file: `X: 45°, Y: 0°, Z: 180°`.
  - Sun, looking north: `X: 0°, Y: 39.3°, Z: 5°`.
  - View Transform Standard, Look Medium High Contrast, Exposure -0.150. Filmic looked too realistic.
  - Ambient white at strength 0.055.
  - Invisible brown ground for bounce, plus ambient occlusion on the ground.
  - Color render with transparent background.
  - Shadow view layer: shadow catcher, black material override, then a compositor filter so the shadow is black plus transparency.
  - Shared `.blend` for Blender 3.3.
- [Question on camera angle](https://forums.factorio.com/viewtopic.php?t=80136) (2020). A 45° orthographic camera did not match vanilla for one modder. Measurements on the burner drill and assembler suggested something nearer 38°. Other replies said some entities look nearer 45° and some nearer 53° if 90° is top-down. Eradicator: models are often not the shape you expect, and larger objects need more cheating. The oil refinery is four models, not one rotatable model. Stretching the model and changing the angle are both cheats.
- [blender-factorio-utils](https://github.com/AshenHermit/blender-factorio-utils). Community addon: shadow catcher, tile grid, camera and light, NLA animation to sheets, direction count, Lua stubs. Small and lightly maintained. Use as a reference, not a dependency.
- [malcolmriley/unused-renders](https://github.com/malcolmriley/unused-renders). 400+ Blender item and technology renders, CC BY 4.0. Useful as style reference. Credit is required if a mod ships them.

### Local notes already in this workspace

- [Forest Crawler visual design](../../../../mods/forest-crawler/docs/visual-design.md). Sprite sheets, `scale = 0.5`, shadow layers, why a chest is the first entity sprite, why spidertron is a bad first reskin.
- [Forest Crawler picture options](../../../../mods/forest-crawler/docs/picture-options.md). Option 7 is already "one Blender model, rendered to every size you need."
- [Iconographer](../../../iconographer/README.md). 64×64 icons, including a tiny software mesh path. That path is for icons, not entity sheets.

### Practical camera starting point

Until the calibration rig exists, start from the community consensus and then match a chest:

- Orthographic
- About 45° down
- Sun from the upper left
- 64 PNG pixels per tile
- Separate shadow
- Standard, not Filmic, color management

Expect to cheat proportions. A square footprint viewed at 45° does not automatically land on Factorio's square tiles.

## How xQc makes 3D models

In December 2026 xQc streamed AI game builds. The useful fact is that agents can produce 3D models. The games he targeted load those models as 3D.

### What the streams show

- [Roblox "Rot Run" writeup](https://theaispotlight.com/a/xqc-roblox-astra-claude-ai-game-dev-lessons/) (12 Dec 2026). Claude Code sessions and swarms for cars, islands, graphics, and gameplay. Local Blender renders plus several Roblox Studio instances crashed his PC. He later capped Studio at four instances.
- On that stream he told agents to use Tripo 3D for cars, crates, trees, and buildings, and to rebuild some cars in Blender from reference. Transcript: [Claude AI crashed xQc's PC](https://www.youtube.com/watch?v=hchAxhGURCY).
- Blind test: five crates from Magnific, five from GPT-6.3 Astra, unlabeled, judged in-game. He preferred the Astra crates. That is one person's taste on one afternoon.
- Astra ran through Codex on the command line. He asked for proof of finished work, not status.
- After the models existed, he wrote design rules: rarity readable at a distance, size crescendo, consistent icon placement.
- Later streams moved to Unreal Engine 5, still with AI-made models for characters, enemies, towers, and rooms. Examples: [first UE5 game](https://www.youtube.com/watch?v=sK_0avt6bOQ), [nine UE5 games](https://www.youtube.com/watch?v=9Ua34HrWjXc).

### What that does not prove

Roblox and Unreal consume meshes. Factorio consumes packed 2D sheets with a fixed camera, a separate shadow, optional tint masks, and exact frame sizes. An AI crate that looks fine in a 3D showroom can still fail next to a Factorio chest.

His process lessons still apply here: judge in the real game, cap local renders, write style rules first, and ask for the finished picture.

## AI 3D tools in December 2026

These tools emit meshes. They do not emit Factorio sprite sheets.

Two families showed up in the xQc coverage and in current 3D-tool writeups:

- Mesh generators: Tripo, Meshy, Rodin, Hunyuan3D. Text or image in, GLB/FBX out. Quality and licenses move quickly. Free tiers are often non-commercial.
- Agents that drive Blender: GPT-6.3 Astra and similar models write `bpy` scripts, assemble imported meshes, and review renders. Tripo's own December 2026 notes say Astra has no native mesh generator; it scripts Blender or calls a generator.

For Factorio machines, scripted hard-surface Blender geometry is the better first source. Mesh generators are more plausible for rocks, wrecks, and organic props. Any paid account waits until the local rig can already make a crate look at home.

Blind-test generators in Factorio, at play zoom. A turntable in a 3D viewer is the wrong test.

## Can AI fully automate this?

Most of the machine, yes. The last look, not yet.

Automatable:

- Blender scene setup, camera, light, shadow catcher
- Color and shadow renders
- Turntables
- Sheet packing, crop, `shift`
- PNG checks
- Lua snippets
- Re-render after a model change

Partly automatable:

- Scripted hard-surface machines
- AI meshes for organic props
- Contrast and edge cleanup

Still needs a look in Factorio:

- Does it sit next to a chest?
- Is the silhouette bold at normal zoom?
- Do sockets, feet, and shadows land where the prototype says?

The conversion from 3D to 2D is the solvable half. Getting the model to belong in Factorio is the project. Details of the recommended order are in [AUTOMATION_PATH.md](AUTOMATION_PATH.md).

## Sources checked

Official:

- https://www.factorio.com/blog/post/fff-19
- https://factorio.com/blog/post/fff-133
- https://factorio.com/blog/post/fff-146
- https://www.factorio.com/blog/post/fff-194
- https://factorio.com/blog/post/fff-218
- https://factorio.com/blog/post/fff-300
- https://factorio.com/blog/post/fff-357
- https://factorio.com/blog/post/fff-411
- https://www.factorio.com/terms-of-service

Community:

- https://forums.factorio.com/viewtopic.php?t=5336
- https://forums.factorio.com/viewtopic.php?t=92537
- https://forums.factorio.com/viewtopic.php?t=114275
- https://forums.factorio.com/viewtopic.php?t=80136
- https://github.com/AshenHermit/blender-factorio-utils
- https://github.com/malcolmriley/unused-renders

xQc and AI 3D:

- https://theaispotlight.com/a/xqc-roblox-astra-claude-ai-game-dev-lessons/
- https://www.youtube.com/watch?v=hchAxhGURCY
- https://www.tripo3d.ai/blog/gpt-6-3-astra-3d-models
