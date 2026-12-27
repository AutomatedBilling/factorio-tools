# Texture dictionary attribution

## Blender Manual images

The Principled BSDF example strips in `refs/` come from the [Blender 4.4 Manual](https://docs.blender.org/manual/en/4.4/render/shader_nodes/shader/principled.html).

Copyright Blender Foundation. Licensed under [CC-BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Poly Haven maps

`maps/rusty_metal_sheet_*` and `maps/metal_plate_*` are 1K downloads from Poly Haven:

- [Rusty Metal Sheet](https://polyhaven.com/a/rusty_metal_sheet), Amal Kumar
- [Metal Plate](https://polyhaven.com/a/metal_plate)

Poly Haven assets are [CC0](https://creativecommons.org/publicdomain/zero/1.0/).

## Our renders

`renders/` contains Spritemill dictionary renders made in Blender 4.4.3. Re-run from `spritemill/`:

```
& "C:\Program Files\Blender Foundation\Blender 4.4\blender.exe" --background --factory-startup --python-exit-code 1 --python textures/texture_dictionary.py -- --out docs/texture-dictionary/renders
```
