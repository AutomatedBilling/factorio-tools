# Iconographer

A small Python tool for drawing Factorio-style item icons, plus the pictures it has already produced. This is not a mod. It is the folder to hand to an agent that needs an icon.

Run everything from this directory:

```
py -3 make.py
```

On this PC the interpreter is `py -3`, not `python`. Pillow is already installed. `make.py` rewrites `examples/` and prints a score against the local Factorio install when that install is present. It does not copy Wube's PNGs into this folder. `engine.score` reads them from the game folder, compares, and discards them.

## What an icon file has to be

- PNG, RGBA, real transparency. A painted checkerboard or a white background is not transparency.
- Item icons are **64×64**. Technology icons are **256×256**, drawn at that size. Do not scale a 64 up and hope.
- A plain square. Do not pack mipmaps on the right. The base game's icons are often 120×64 because a hand-made mip strip (64+32+16+8) sits beside the real icon. The game generates mipmaps for a plain square. Leave the strip out.
- No baked black outline. The game draws an outline from the alpha, and a hand-drawn one becomes a second outline.
- A few pixels of empty margin, and the outer pixel row fully transparent, so that outline is not clipped.
- One object, big enough to read in a crafting slot. Fine engraved lines disappear. Light comes from the upper left, as on the iron gear.
- In the mod, set `icon_size = 64` (or 256). Paths are case-sensitive.

Do not copy a Wube PNG into a mod to recolor it. Referencing `__base__` at runtime is fine. Pixels this tool draws are original.

`save_icon` refuses a file that is the wrong size, the wrong mode, or missing a transparent edge.

## Two ways to draw

**Flat geometry** (the saw blade). A disc, a ring of teeth, slots, a hole. Draw it large (8×, so 512×512), shade it, then `resize` to 64×64 with Lanczos. The shrink is what softens the edge. Code lives in `saw_blade.py`. Output: `examples/saw-blade.png`. This is the one that already shipped in Forest Crawler. What made it read as a saw, and not as the iron gear, was a solid plate with a short dense serration (32 teeth, about 2px tall), three thin curved slots, and a round arbor hole. Tall teeth with deep gaps read as a gear.

**A small mesh** (plates, cable, gear). `engine.py` projects triangles with an isometric camera, shades them, and shrinks the same way. `subjects.py` is where the meshes and the cameras live. Light is upper-left. A top face can carry a soft four-arm brush (`"brushed": True` on the material), which is the cheap version of the radial brush on the base-game plates.

Use the flat path when the object is a disc or a symbol. Use the mesh when the object is a slab, a coil, or a wheel and it should sit in the same perspective as an iron plate.

## Study: how close this gets to the base game

Scored against the left 64×64 of the real icon. "Silhouette overlap" is how much of the opaque shape lands on the real opaque shape. "Color distance" is the average RGB distance on the pixels that overlap (0 would be the same color). Measured by `make.py`.

| Icon | Overlap | Color distance | What to make of it |
|---|---|---|---|
| `examples/iron-plate.png` | 88% | 88 | Short bevel again. Thin concentric rings, plus the four-arm shimmer. |
| `examples/copper-plate.png` | 87% | 71 | Same plate in copper. |
| `examples/copper-cable.png` | 64% | 140 | Thinner wire, about four turns, round shading along the tube. The real coil is an oval with a loose end. |
| `examples/iron-gear-wheel.png` | 80% | 99 | Less squashed than the previous view. The bore still has a shaded floor. |

The plates are the proof that the approach works for a Factorio slab. The cable and the gear are the proof of where a mesh still has to be aimed: match the silhouette before spending time on the metal. The first gear in this folder had deep teeth and looked like a star. Shortening the teeth and opening the hole is what made it a gear, the same lesson as the saw.

## Piles, grains, and marks

A flat face is one color when every pixel on it shares a normal. `Mesh.smooth` blends normals across a curved surface so the light can roll. A brick keeps the hard edge, because faces that disagree stay separate shades. `ao` on a material darkens pixels that have something closer sitting toward the upper left. Notes on what failed live at the top of `studies.py` and `originals.py`.

| Icon | Overlap | Color distance | What to make of it |
|---|---|---|---|
| `examples/plastic-bar.png` | 76% | 78 | A round bar, highlight along the top, darker underneath. The chamfered box read as a prism. |
| `examples/stone-brick.png` | 56% | 95 | Seen from above, the way a plate is. The side-on prism was the wrong view. Still smoother than the real brick. |
| `examples/obsidian-7-cluster.png` | — | — | Three dark chunks. The single chunk and the cleave were dropped. |
| `examples/obsidian-8-split.png` | — | — | Two faceted halves. |
| `examples/stone.png` | 67% | 96 | Overlapping rocks, light rolling across each one. The seam where they overlap is still hard, and the contact shadow is thin. |
| `examples/sulfur.png` | 56% | 139 | A body with spikes growing out of it. Loose diamonds had no center. The spikes are still large flat faces. |
| `examples/sand.png` | — | — | A bell pile on a rounded base, with specks. The ellipsoid dune read as a rock. |
| `examples/glass.png` | — | — | Two panes the same size, with the reflection slash. |
| `examples/rune-ward.png` | — | — | Rounder, lighter stone. The mark is a thin cut, so the stone shade shows through it. |
| `examples/rune-bind.png` | — | — | Same stone, branched stave. |
| `examples/saw-blade.png` | — | — | The heavy bottom shadow is lifted, and a narrow shine crosses the face. |

Detail that does not survive the shrink to 64×64 is not detail. Match the silhouette and the number of objects before spending time on the surface. The score does not know whether an icon reads as sand. Look at the PNG.

## Comparison set

`variants.py` draws extra candidates without replacing the icons above. The first pass of five layouts per board was too similar, and several sulfur and obsidian shapes did not read. What is still in the folder:

- `green-circuit-1-classic.png` — three copper traces, rim pulled toward the board color.
- `red-circuit-1-classic.png` — four traces, same quieter rim.
- `red-maze-1.png`, `red-maze-2.png` — the same runs, stretched to the rim, vias only on a few corners.
- `blue-circuit-1-classic.png` — the staggered traces, bright rim removed.
- `blue-maze-3.png`, `blue-maze-4.png`, then `blue-maze-6.png` through `blue-maze-8.png` — the kept mazes, drawn out to the edge of the board, with a few vias instead of one at every joint.
- `sulfur-1-heap.png`, `sulfur-6-burst.png`, `sulfur-7-spray.png`, `sulfur-8-twin.png`.
- `obsidian-7-cluster.png`, `obsidian-8-split.png`.

`make.py` scores sulfur against `sulfur.png`, green against `electronic-circuit.png`, red against `advanced-circuit.png`, and blue against `processing-unit.png`.

## Runes, glyphs, and gas

The blank stone and the gas are carriers. The glyph is only the mark, so it can be stamped onto either one later. `rune-base-1.png` through `rune-base-5.png` are the round gray pebble with no cut. `essence-1.png`, `essence-2.png`, and `essence-5.png` are the round puffs, with partial-alpha wisps leaving the core. The kept glyphs are the ones that still read: air 1, 2, and 5; earth 2 and 4; fire 3, 5, and the combined hearth `glyph-fire-6.png`; nature 2 and 4 plus longer sprouts `glyph-nature-6.png` through `8` and hollow pines `9` through `11`; water 1, 2, 5, and the looser lunar set `glyph-water-6.png` through `10`.

## Making a new icon

1. Decide flat or mesh.
2. For a flat icon, copy `saw_blade.py` or the pebble in `originals.py`. For a slab, a rock, or a crystal, start from `forms.py` and a camera in `studies.py`. Start from the plate camera when the object sits on the ground the way a plate does. A new surface is a material key (`fleck`, `grit`, `pits`, `bump`), not a new mesh, unless the silhouette itself is wrong.
3. Add a line in `make.py`.
4. Run `py -3 make.py`. If Factorio is installed, read the overlap number. Then open `examples/<name>.png` next to the real icon (the score function already knows the path). Fix the silhouette first.
5. Copy the PNG into the mod at `graphics/icons/` and point the prototype at it. Do not hand-edit the PNG. Change the script and run it again.

## Accounts to investigate later

These three can take a width, a height, or a transparency setting that a normal chat image tool does not. None of them is set up here. Confirm current pricing before relying on them. Whatever they return, still run it through `save_icon`, because a "transparent" result sometimes comes back opaque, and 64×64 is often below their minimum size.

- **PixelLab** ([pixellab.ai](https://www.pixellab.ai/pixellab-api)). Built for game sprites. The Pixflux call takes `image_size` (64×64 is allowed) and `no_background: true`, and returns a PNG. Their docs say a transparent request can occasionally fall back to a flat background. The look is chunky pixel art, which reads at 64px and does not match Wube's soft renders. Their stated maximum for that model is 400×400, so a 256×256 technology icon fits there or on their Pro Flash model.
- **Ideogram** ([image settings](https://docs.ideogram.ai/create/image-settings)). Ideogram 4.6 has a Background setting of Transparent, and a custom size. Each side is a multiple of 32, minimum 256. So 256×256 can be a technology icon directly. 64×64 is below the minimum: generate 256 or larger and scale it down. Their docs say a subscription is what unlocks the PNG download of a transparent result.
- **Recraft** ([API](https://www.recraft.ai/docs/api-reference/appendix)). Generation does not take a transparent background; there is a separate remove-background call. Exact pixel sizes are a fixed list of large canvases (1024×1024 and similar), not 64. The vector models return SVG, which can be rasterized onto an exact 64×64 or 256×256 transparent canvas. Vectors come out flatter than a Wube icon.
