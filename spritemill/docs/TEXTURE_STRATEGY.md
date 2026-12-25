# Texture strategy notes

These notes sit beside the [texture dictionary](texture-dictionary/index.html). The dictionary is the lookup book. This file is the recommendation after the investigation. Nothing here is an approved change to `materials.py` or the sprite rig.

## Where we are

Spritemill currently renders with **Blender 4.4.3** and **EEVEE Next**. The material library is almost entirely procedural: Noise, Voronoi, Brick, Color Ramp, Bump, and a little Ambient Occlusion. Iron finishes also fake a sky reflection with Emission, because the sprite world has no environment map.

That library can make distinct named finishes. It does not yet use most of Blender's industrial toolkit. Image textures, Gabor, Pointiness, Bevel shader, Coat, Anisotropy, and PBR maps are unused. A new tint of the same noise is still the failure mode the art notes already reject.

The installed Blender is behind the current releases. As of December 2026:

- Latest stable: **Blender 5.3.1** (8 December 2026)
- Current LTS lines: **5.2 LTS** and **4.5 LTS**
- This machine: **4.4.3** only

4.4 already has the nodes that matter most for this work: Principled BSDF, Gabor, Noise types that replaced Musgrave, AO, Pointiness, Bevel shader. **Do not upgrade the sprite pipeline to 5.3.1 now.** EEVEE 5.3 still lacks Pointiness, Random per Island, Bevel shader, and Anisotropy, so the upgrade would not unlock the wear tools this work actually needs. It would also break the current scripts: `rig.py` asks for `BLENDER_EEVEE_NEXT`, which 5.0 renamed to `BLENDER_EEVEE`, and the material builders assume `materials.new()` plus `use_nodes` still yields a Principled BSDF. EEVEE lighting and color management can also shift saved sprite comparisons. Stay on 4.4.3 until a side-by-side port is planned. If a later upgrade is needed for support, 4.5 LTS is the smaller step; 5.3.1 is the latest stable, not the safe next install.

## What Factorio and other factory games actually do

Vanilla Factorio is a 2D sprite game. Wube models in Blender, renders layers, then does a large amount of hand work in Photoshop: masks, Multiply, Screen, contrast, and edge control. The buildings look weathered. Dirt is part of the style.

Community notes from the Factorio forums match that read:

- Most mods look cleaner than vanilla.
- Industrial Revolution used procedural Blender shaders, some with 40 to 50 nodes.
- Deadlock's useful rule: wear is not uniform. Edges and corners scratch and polish. Cavities collect dirt. Pointiness was his approximation, and it works better on a subdivided mesh.

Satisfactory is a different industrial style. Its modding docs describe clean retro-future machines, hard edges, thin bevels, shared materials, and atlas decals for bolts, dents, and labels. That is a good reference for late-game painted equipment. It is the wrong reference if the target is vanilla Factorio's used, brown, lived-in plant.

Wube also noted that almost every sprite gets hand-drawn post. Spritemill currently forbids painting the exported PNG. That keeps the pipeline honest, but it also means the Blender material has to carry more of the weathering than vanilla did.

## Unused Blender tools that matter here

These are available in 4.4 and unused or barely used by Spritemill:

| Tool | Why it matters | Catch |
| --- | --- | --- |
| Roughness maps | Shininess variation is what makes metal read | Current irons often use one Roughness number |
| Metallic masks | Rust, paint, and dirt are not metal | Current rust is a brown color more than a material change |
| Ambient Occlusion | Cavity dirt | Already used on some irons, still too polite |
| Pointiness | Edge wear and corner dirt | Cycles only; needs subdivision |
| Bevel shader | Edge highlights | Cycles only |
| Gabor | Brushed and mill grain | Unused |
| Coat | Enamel, lacquer, wet oil | Unused |
| Image Texture / PBR | Photographed rust, plate, diamond tread | Unused; needs UVs and license records |
| Color Ramp thresholds | Turns fog into patches | Used, but often too soft |
| Sheen | Dust rim | Easy to overdo |

Blender 5.x adds Radial Tiling, shader closures for box mapping, Raycast, Thin Wall, and metal thin film. Those are interesting later. They are not required to get a better iron.

## Recommended direction

Do not throw out procedural materials. Change the recipe.

1. **Keep the gray review.** Textures still start after the construction is accepted.
2. **Build layered finishes, not tinted noise.** A used iron should have a base metal, a roughness variation, a cavity-dirt mask, and an edge-wear mask. Color noise alone is not weathering.
3. **Drive wear from the mesh.** Edges polish or chip. Recesses collect dirt and oil. Broad faces stay quieter. This is the Factorio-mod lesson that matches the Auger chute problem: a wide face with one stretched texture fails.
4. **Add a CC0 PBR path for the hard surfaces.** Rust, diamond plate, and dirty sheet metal are already solved as photographs. Use 1K maps, record the source, and keep procedural masks on top so the photo does not tile as a stamp.
5. **Render wear in Cycles, or bake the masks.** If sprites stay on EEVEE, Pointiness and Bevel will not appear. Either switch the material pass to Cycles, or bake Pointiness, AO, and curvature to images that EEVEE can read.
6. **Judge at sprite size.** A finish that looks rich in a close-up and turns to mud at 64 px/tile is a failed finish. Large value changes, readable seams, and local dirt survive downsample. Micro-scratches usually do not.
7. **Match the era.** Early machines can be mill scale, soot, and crude plate. Later machines can be painted panels, cleaner steel, and sharper edges. Satisfactory-clean is a late-game choice, not the default.

## A practical first experiment

After this dictionary review, the smallest useful test is one iron plate and one curved part, three ways:

- Current `worn-iron` or `satin-iron`
- Layered procedural: mill scale + roughness variation + AO dirt + edge wear
- CC0 PBR rust or plate, with the same dirt and edge masks

Render all three in Cycles and in the current EEVEE rig, close up and at game size. Keep the one that still reads in Factorio, not the one that looks best in the gallery.

## What not to do

- Do not treat a new Base Color as a new material.
- Do not cover a machine in uniform rust or uniform scratches.
- Do not use Magic Texture or raw White Noise as a factory surface.
- Do not copy tutorial screenshots or vanilla Factorio art into the repo.
- Do not upgrade Blender in the middle of a sprite comparison. Camera, EEVEE, and color management can shift, and 5.x also breaks the current EEVEE engine name and material setup.

## Sources

- Blender 4.4 and 5.3 manuals: Principled BSDF, texture nodes, Geometry Pointiness, EEVEE node support
- [Blender releases](https://www.blender.org/releases/)
- [FFF-146](https://factorio.com/blog/post/fff-146)
- [Factorio forum art-style thread](https://forums.factorio.com/viewtopic.php?t=89250)
- [Satisfactory style](https://docs.ficsit.app/satisfactory-modding/latest/Development/Modeling/style.html)
- Poly Haven CC0 maps used in the dictionary: rusty metal sheet, metal plate
