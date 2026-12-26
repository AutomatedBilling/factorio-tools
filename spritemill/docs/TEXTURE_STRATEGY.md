# Choosing a finish

Check the [finish catalog](../textures/index.html) and [selection rules](../textures/README.md) before choosing a material for new work. Start with the [texture dictionary](texture-dictionary/index.html) for terms and swatches. Compare the [finished mechanisms](../examples/README.md) to see how these choices work together. The current reference rig uses Blender 4.4.3 and EEVEE. Confirm the gray construction before applying finishes.

## Choose by function

| Surface | Iron palette | Working example |
| --- | --- | --- |
| Rough cast housings, bosses and cranks | `sand_cast` | Inline crank and low-bed rim |
| Machined linkage | `honed` | Square connecting rod |
| Exposed structural plate | `rain_streaked` | Base finish for weathered rail steel |
| Smooth sliding shaft | `burnished` | Inline cylindrical ram |
| Dark scale | `black` | Recessed hardware and anvil collars |
| Local wear | `wear` | Bolt heads, nuts and machined edges |
| Fixed joints | `cast, rain, controls = palette.seam_finishes` | Medium seam oxidation on pedestals and bed rails |
| Deforming spring | `honed_wire` | Assembled piston, sampled along the wire at rest |
| Satin iron | `satin` | Isolated spring reference |

Use [ironwork.py](../ironwork.py) for the palette and [materials.py](../textures/materials.py) for shader construction. For rigid moving parts see [moving finishes](../doodads/README.md#moving-finishes). Keep the guide bore, sliding shaft and moving linkage clean. Use localized oxidation where moisture collects on fixed work.

## What the reviews established

- [Cast iron](cast-iron/index.html) and [sandcast variants](sand-cast/index.html). Start from the user-tuned sandcast finish. Low color contrast keeps the rough grain legible. Finer grain suggested a larger object in A2/A3 comparisons. Broad orange and gray patches looked like camouflage.
- [Metallic trials](cast-metal/index.html). Extra shine made the casting feel artificial. A smooth reflection is useful on the burnished ram because the guide rubs it continuously.
- [Machined steel](machined-steel/index.html). S3 honed steel gives worked faces subtle directional detail.
- [Weathered steel](weathered-steel/index.html). Keep W3 rain streaks. Avoid the regular waves of W1. W2 inspired the separate seam treatment.
- [Spring oxidation](spring-oxidation/index.html). Medium gave the best balance. Heavy obscured the underlying iron. Preserve wire thickness as the coil compresses.

## Testing another surface

Compare one change at a time on identical geometry with the same light, camera and timing. Use the low bed for flat rails, curved surfaces and moving joints. Check at 64 image pixels per tile and 32 screen pixels per tile. Inspect broad faces for repetition and watch the full loop for sliding grain. Confirm the final machine in Factorio.

The library combines procedural shaders and [CC0 image maps](../textures/maps/ATTRIBUTION.md). The dictionary has [separate credits](texture-dictionary/ATTRIBUTION.md). Record new sources with their assets. Keep original renders reproducible. Experiment with render engines or Blender versions separately from material comparisons.

## Background sources


- Blender 4.4 and 5.3 manuals: Principled BSDF, texture nodes, Geometry Pointiness, EEVEE node support
- [Blender releases](https://www.blender.org/releases/)
- [FFF-146](https://factorio.com/blog/post/fff-146)
- [Factorio forum art-style thread](https://forums.factorio.com/viewtopic.php?t=89250)
- [Satisfactory style](https://docs.ficsit.app/satisfactory-modding/latest/Development/Modeling/style.html)
- Poly Haven CC0 maps used in the dictionary: rusty metal sheet, metal plate
