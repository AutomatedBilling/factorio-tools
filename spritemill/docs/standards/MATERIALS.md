# Materials and finish selection

Check the [finish catalog](../../textures/index.html) and [selection rules](../../textures/README.md) before choosing a material for new work. Start with the [texture dictionary](../texture-dictionary/index.html) for terms and swatches. Compare the [finished mechanisms](../../examples/README.md) to see how these choices work together. The current reference rig uses Blender 4.4.3 and EEVEE. Confirm the gray construction before applying finishes.

## Mapping and surface checks

Full Test Box coverage is a diagnostic. Read the catalog scope and notes before applying an approved finish. Match its recommended scale and use to the actual part. When guidance is missing or the host differs, inspect the part at game size for lost grain, merged edges or distracting contrast. Adjust placement or scale before using it across a machine. A successful panel test alone does not establish suitability for gear teeth, or vice versa.

For new materials follow the [texture workflow](../workflows/TEXTURES.md). Apply the [catalog decisions](../../textures/README.md) before using an older example. Historic palette names below may describe specialized or retired work.

For PBR sets use color data for albedo, non-color data for roughness and normals, and match the normal convention to the shader. Use the same spatial scale for corresponding maps. Align anisotropic grain with each member and inspect seams on closed rims. When changing contrast, preserve the intended base tone.

Before assigning finishes, follow the [texture library README](../../textures/README.md) and check each finish in the [catalog](../../textures/catalog.csv). Keep color contrast restrained and let relief and roughness describe the surface. Finer grain can suggest a larger casting. Avoid orange camouflage, uniform corrosion and periodic wavy streaks. Compare finishes on real assemblies in the same light, camera and motion, then check sprite size. Keep grain attached to rigid parts and use rest coordinates on deforming wire.

- Do not reuse one noise shader with a new tint and call that a new material.
- Do not apply textures to the first 3D models of a new item. Review those as untextured grayscale machines first.
- Do not finish a textured model while a surface the brief needs is still missing from the material library.
- Do not use Blender's built-in Brick Texture. It looks cheap. That ban covers fired brick, steel plate, panel seams, and any other surface. Masonry still has to read as brick or stone; the default Brick node is not the way to do it.
- Do not use Checker Texture except for a specific debug or mapping check.
- Do not fake panel seams with Brick Texture. A repeating joint grid on steel looks like a built-in Blender effect.

- A texture has to read on the vertical faces, not only on the top. The first brick and plate shaders were projected from above, so the tops looked patterned and the sides stretched into solid streaks. Map the pattern onto every face.
- Steel plate should read as steel, not as a gray brick wall. Rust is blotchy corrosion. A brown grain that reads as wood is the wrong surface. Do not fake plate seams with Blender Brick Texture. That repeating mortar grid reads as a cheap built-in effect.
- Use tile-scale coordinates for procedural textures. World position works for fixed masonry, but a moving part slides through that pattern. Bind grain, wear and bump to the mesh's **Object** coordinates for moving parts. Avoid **Generated** coordinates: they stretch with the bounding box. Keep lighting, reflections and cast shadows independent of the grain.
- Review a moving surface close up as well as at game size. Track a mark on a sliding rod and another on a rotating rim through the loop. The first Scotch yoke had correct motion but the scratches stayed still; a linkage check alone will miss that.
- Check wear direction after changing coordinate systems. The bright edge finish on the yoke's rod left crosswise bands that read as marble. For sliding metal, try `burnished-iron`: a continuous highlight around the curve and fine wear along the stroke (local Z on `ironwork` cylinders).
- Match the finish to the contact surface. The piston guide slides through a bush, but its spring flexes. Polishing the coil made it look like shiny aluminum. The isolated spring retains satin iron. The revised piston uses honed wire. Reserve the bright burnished finish for sliding shafts such as the inline ram. Keep the wear pattern attached through compression. When a finish is uncertain, compare it on the moving assembly with identical light, camera and timing.

## Polished edge wear

Use [Polished Edge Wear](../../textures/index.html#polished-edge-wear) on surfaces scoured by contact. The [library builder](../../textures/materials.py) blends the rough body into smooth exposed metal. The [sample](../../textures/renders/polished-edge-wear.png) shows a plate lip and a raised boss. On the Helve miner, two gradients follow the pick head’s local Z axis. The point has a longer polished taper and the blade has a narrow bright lip. Take the maximum of the gradients and add centered 3D noise before mixing the two shaders. The noise breaks up the boundary while the outer edge remains bright.

Call `polished_edge_wear(cast, axis="Z", low=(-1.25, 7), high=(.87, 22))` for the original pick. Each pair gives the start in mesh coordinates and the inverse transition width. Set either end to `None` for a single contact. For an edge shared by two faces, use `lip=("Z", .06, 45)` to intersect the mask with a second gradient. A scraper blade or ploughshare is another suitable use.

The miner uses Noise Texture scale 19, with (Fac − 0.5) × 5 added to the mask. The exposed Principled metal uses metallic 0.78 and roughness 0.36. Keep the gradients and noise in object space so the wear follows the tool. Adjust the gradient positions and widths to fit each new tool.

## Construction stone

Use the shared stone-limestone and stone-basalt builders at 2.4 repeats per tile on every axis. Check the applied scale on a broad face and an edge at 64 and 32 pixels per tile. Match the [Mint](../../examples/index.html#mint) for grain size. Its limestone brightness multiplier of 0.49 is local to the glowing altar.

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

Use [core/ironwork.py](../../core/ironwork.py) for the palette and [textures/materials.py](../../textures/materials.py) for shader construction. For rigid moving parts see [moving finishes](../../doodads/README.md#moving-finishes). Keep the guide bore, sliding shaft and moving linkage clean. Use localized oxidation where moisture collects on fixed work.

## What the reviews established

- [Cast iron](../studies/cast-iron/index.html) and [sandcast variants](../studies/sand-cast/index.html). Start from the user-tuned sandcast finish. Low color contrast keeps the rough grain legible. Finer grain suggested a larger object in A2/A3 comparisons. Broad orange and gray patches looked like camouflage.
- [Metallic trials](../studies/cast-metal/index.html). Extra shine made the casting feel artificial. A smooth reflection is useful on the burnished ram because the guide rubs it continuously.
- [Machined steel](../studies/machined-steel/index.html). S3 honed steel gives worked faces subtle directional detail.
- [Weathered steel](../studies/weathered-steel/index.html). Keep W3 rain streaks. Avoid the regular waves of W1. W2 inspired the separate seam treatment.
- [Spring oxidation](../studies/spring-oxidation/index.html). Medium gave the best balance. Heavy obscured the underlying iron. Preserve wire thickness as the coil compresses.
- [Painted gems](../studies/gems/index.html). Use `gem-emerald`, `gem-ruby`, `gem-sapphire`, `gem-citrine`, `gem-topaz` and `gem-amethyst` as opaque inset stones. Judge them on the icosphere sample. The industrial plate hides facet contrast. Painted opaque facets read better at Factorio size than glass transmission. Keep one shared facet ramp and shift hue for related species.
- [Bronze finishes](../../briefs/textures/bronze.md). Use `bronze-fresh`, `bronze-weathered` and `bronze-patina`. Fresh is for shafts, rollers, fasteners and contact faces. Weathered is for frames, castings and tool bodies. Patina is for ground hardware. Hammer and oxidation scale that reads on the standard assembly can still be wrong on a framed machine. Check the host at 64 and 32 pixels per tile before treating an assembly approval as a machine approval.

## Testing another surface

Compare one change at a time on identical geometry with the same light, camera and timing. Use the low bed for flat rails, curved surfaces and moving joints. Check at 64 image pixels per tile and 32 screen pixels per tile. Inspect broad faces for repetition and watch the full loop for sliding grain. Confirm the final machine in Factorio.

The library combines procedural shaders and [CC0 image maps](../../textures/maps/ATTRIBUTION.md). The dictionary has [separate credits](../texture-dictionary/ATTRIBUTION.md). Record new sources with their assets. Keep original renders reproducible. Experiment with render engines or Blender versions separately from material comparisons.

## Background sources


- Blender 4.4 and 5.3 manuals: Principled BSDF, texture nodes, Geometry Pointiness, EEVEE node support
- [Blender releases](https://www.blender.org/releases/)
- [FFF-146](https://factorio.com/blog/post/fff-146)
- [Factorio forum art-style thread](https://forums.factorio.com/viewtopic.php?t=89250)
- [Satisfactory style](https://docs.ficsit.app/satisfactory-modding/latest/Development/Modeling/style.html)
- Poly Haven CC0 maps used in the dictionary: rusty metal sheet, metal plate
