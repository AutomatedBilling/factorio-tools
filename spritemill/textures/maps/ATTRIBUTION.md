# Material library maps

These 1K maps are used by `materials.py`. They are not hand-edited.

## Poly Haven

Poly Haven assets are [CC0](https://creativecommons.org/publicdomain/zero/1.0/).

- [Red Brick](https://polyhaven.com/a/red_brick), Rob Tuytel. Fired brick albedo, roughness, OpenGL normal, displacement, and AO.
- [Metal Plate 02](https://polyhaven.com/a/metal_plate_02), Rob Tuytel. Worn steel plate with photographic panel seams, plus roughness, OpenGL normal, displacement, AO, and metallic.

## ambientCG

ambientCG assets are [CC0](https://docs.ambientcg.com/license/).

- [Metal009](https://ambientcg.com/view?id=Metal009). Quiet brushed mill plate, stored here as `mill_plate_*`. Albedo, roughness, OpenGL normal, displacement, and metallic.

## Wood studies

All 27 wood-*.jpg maps are original procedural SpriteMill assets. No external images were used. Run python generate_wood.py with NumPy and Pillow to regenerate the 1024 px base color, roughness and OpenGL normal maps. Species names describe visual inspirations. Grain references include [maple](https://www.wood-database.com/hardwoods/sapindaceae/acer/) and [black walnut](https://www.wood-database.com/black-walnut/).

## Stone family

Original SpriteMill procedural maps by textures/generate_stone.py. All stone- prefixed sets use sRGB diffuse, linear roughness and OpenGL normals. No third-party pixels. See the [stone brief](../../briefs/textures/stone.md) for the masonry reference.

## Modeling clay

clay-ivory.png and clay-cocoa.png are AI-generated sRGB swatches based on the supplied clay reference.

## Bronze family

Original SpriteMill procedural maps by textures/generate_bronze.py. All bronze- prefixed sets use sRGB diffuse, linear roughness, metallic and OpenGL normals. No third-party pixels. The request photographs are study references only. See the [bronze brief](../../briefs/textures/bronze.md).
