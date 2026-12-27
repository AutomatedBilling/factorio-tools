# Factorio sprite spec

The file contract for art this tool will emit. Checked against the local Factorio **2.1.25** install and the notes in [Forest Crawler visual design](../../../../mods/forest-crawler/docs/visual-design.md).

A picture is not an entity. The mod points a prototype at a PNG and says how to slice it.

## Engine facts

- Factorio 2.0 and later treat graphics as high definition. There is no `hr_version`.
- One tile is 32 screen pixels. High-definition art is drawn at 64 PNG pixels per tile, then shown with `scale = 0.5`.
- Medium sprite quality downscales that art at load. Draw at the 2× size.
- Paths are case-sensitive. `__mod-name__/graphics/...` reads a file the mod ships.
- The game builds an icon outline from the alpha. A hand-drawn black border becomes a second outline.
- The game generates mipmaps for a plain square. Leave any hand-packed mip strip out.

## Required files for a first static entity

| File | Role |
|---|---|
| color PNG | The entity itself, transparent background |
| shadow PNG | Separate image, `draw_as_shadow = true` |

Optional later:

- tint mask with `apply_runtime_tint = true`
- glow or light layer (`draw_as_glow` or `draw_as_light`; only one of those three draw flags can be set)
- water reflection
- remnants
- map icon

## PNG rules

- PNG, RGBA, real transparency. A painted checkerboard or a white background is not transparency.
- The outer silhouette needs a few pixels of empty margin so the engine outline is not clipped.
- No baked floor shadow in the color file. The shadow is its own sprite, drawn as a shadow.
- Frame size is whatever the prototype declares. The file size must match `width * columns` by `height * rows`.
- Factorio historically refused images wider or taller than 2048 pixels in some versions; keep sheets modest and split if needed. Check the load log if a sheet fails.

## Prototype rules

A wooden chest in this install is the model for a first static sprite:

```lua
filename = "__base__/graphics/entity/wooden-chest/wooden-chest.png",
width = 62,
height = 72,
shift = util.by_pixel(0.5, -2),
scale = 0.5
```

For original art:

- Set `scale = 0.5` on high-definition sheets.
- Use `shift` so the entity's feet or center sit on the logic position.
- The solid body stops where the character stops. Match the walk line of the official entity with the same footprint. Do not leave a full-width floor past the collision box.
- The shadow is a hard, nearly opaque shape and falls straight to the right. Do not ship a soft gray blur.
- `direction_count` is rotation. `frame_count` is time. Mixing those slices the sheet into garbage.
- A rotating vehicle in this game commonly uses `direction_count = 64` and `line_length = 8`.
- A first turntable can use 16 facings. It will step when it turns. 64 is the real target for a car, tank, or spidertron-style cabin.

## Icons

Icons are a different file contract, already handled by iconographer:

- Item icons: 64×64
- Technology icons: 256×256, drawn at that size
- Plain square, transparent edge, no baked outline, no mip strip

Spritemill generates a 64×64 thumbnail from the color layer for the preview mod. This is not a finished item or technology icon. Do not scale a 64 up to 256.

## Camera and light, as far as public notes go

Wube did not publish exact camera numbers. Community work that matches vanilla well uses:

- Orthographic camera, looking down near 45°
- Sun from the upper left, shadow falling toward the lower right
- Standard view transform rather than Filmic, because Filmic looks too photographic next to Factorio

FFF-133 states the official projection: dimetric, 45°, with a square tile drawn as a 1 by √2 rectangle. Models often need a stretch or a cheated footprint so they sit on the square grid. The oil refinery is four models, not one rotatable model.

For new buildings the [rig](../../core/rig.py) starts at **50 degrees above ground** looking north from the south, with uniform scaling. This matches the approved Mint. The old chest calibration of 31 degrees is explicit for historical studies. Compare the visible depth of a horizontal surface and the front height against a stock peer at game size. Record any exception and use the same camera for color and shadow. Render at 256 pixels per tile by default and export at 64.

## License

- Referencing `__base__` and `__core__` at runtime is normal.
- Copying a Wube PNG into a mod and shipping an edit is allowed on the portal under narrower terms: Wube still owns the original and the derivative, and can ask for removal.
- Art this tool draws is original. Do not vendor stock PNGs "just in case."
- Space Age assets are a separate question. This tool should not copy them.

Source: [Factorio Terms of Service](https://www.factorio.com/terms-of-service), mod portal and intellectual-property sections.

## Automatic aspect validation

Use [sprites.resize_sprite](../../core/sprites.py) for every sprite resize before atlas packing, including custom exports. Use downsample for standard rig passes. Measure the rectangle actually sampled after any source crop. The relative error is abs((output height / input height) / (output width / input width) - 1). More than 1% fails export. Fix the scale and retry automatically. Fit within the target cell with a common scale, then pad transparent margins or crop unused space while retaining the same origin across the cycle. Apply the same transform to matched color and shadow layers.

Two historical designs retain their exact reported projections for reproduction. W1 still and motion use 384 by 512 cells from square frames (+33.33% relative height). Helve tall idle and motion use 192 by 272 cells from square crops (+41.67%). Its original separate shadow remains unchanged. A legacy name only accepts its recorded input and output dimensions. Never reuse those exceptions for new designs.

Run check.py and the unit tests after exporter changes. The checker reports registered exceptions and scans core and custom exporters for direct resize calls. Name new exporters *_export.py or register them in check_export_paths. A saved PNG alone cannot establish its source proportions. Validation runs on the actual frames at export time.

## Current checks

[check.py](../../check.py) verifies the actual PNG format and RGBA mode, transparent edges, solid pixels, near-black shadow, 64×64 icon, generated single-frame Lua against the PNG sizes, and color bottom against the profile. It checks saved files without rendering.

Inspect shadow direction, softness, layer registration, baked floors, apparent footprint and silhouette in the game. The checker also calls `auger_animation.check` for the working Auger cycle. Other animation formats need their own checks. Visual review remains separate.
