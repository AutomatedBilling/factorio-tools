# Stone finishes

## 2026-12-26 | Approved on the Mint

Pale limestone and porous basalt revision 2 are approved at 2.4 repeats per tile. The initial 0.8 mapping made pits too large on the slab and base. Use the shared builders and compare the grain against the [approved machine](../../examples/index.html#mint) on the next host. Veined marble remains experimental. The four rejections stand.

## 2026-12-26 | Swatch decisions

- **Experimental** (approved for trials only) - Pale limestone, veined marble and porous basalt.
- **Rejected** - Furnace ashlar, rough sandstone, split slate and rose granite. Keep the renders for comparison and exclude these finishes from new work.

The next building study will try two experimental finishes. The pair and building brief are still open.

## Initial comparison

The older rough-stone and fired-brick finishes were rejected. Compare seven fresh finishes on the stationary standard assembly, all at 1.25 tiles per repeat. No host or in-game test yet.

[Indiana Limestone Institute handbook, p. 83](https://limestonefabricators.com/wp-content/uploads/2021/03/ILIA-Handbook.pdf#page=83) informed the level courses and varying cut lengths. Mortar and chipped edges come from a custom distance field. Ashlar joints remain clear at 32 pixels per tile but break across curved projections. Pale limestone keeps recessed tooling clear. Sandstone shows strong beds. Slate and basalt both read dark. Basalt loses shadow detail. Granite competes with small features. Marble veins survive reduction.

Run python textures/generate_stone.py with NumPy and Pillow, then follow the texture README to render all seven stone IDs in Blender. Run python -m textures.studies.stone_sheet for the detail and 64/32 px per tile comparison in .preview/stone.png.

## Request

Reusable yellow furnace masonry without Blender Brick Texture, rough sandstone, pale limestone or marble and two to four additional stones on the default test object.
