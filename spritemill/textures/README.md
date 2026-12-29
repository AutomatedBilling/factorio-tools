# Finish library

[Open the offline review grid](index.html) in Chrome. Use the stable ID under each image when giving feedback. [catalog.csv](catalog.csv) is the editable source. Git records changes to recipes, maps, previews and decisions together.

For new material families, follow the [texture workflow](../docs/workflows/TEXTURES.md). See the [wood study](../briefs/textures/wood.md) for a completed comparison.

## Choosing a finish

| Status | New work |
| --- | --- |
| Approved | Preferred |
| Specialized | Only within the stated scope |
| Experimental | Material development only |
| Deprecated | Reproduce historical work only |
| Rejected | Exclude from new work |

A blank status displays as Pending. It records no decision in this review. Preserve previous project approvals and follow the [finish guide](../docs/standards/MATERIALS.md) while review is pending. Check this table when authoring a new sprite. Existing builders remain callable to reproduce old renders.

## Recording decisions

Edit one row per ID. Set status, reviewed (YYYY-MM-DD), notes and scope. Specialized requires scope. For retired finishes, replacement can point to another ID. Leave unknown dates blank. First recorded is the earliest matching Git entry for the recipe or study, developed is the actual creation date when known.

From the SpriteMill root run `py -3 textures/catalog.py` after edits. Run `py -3 textures/catalog.py --check` to verify the generated page and preview inventory. Keep the CSV and index together in Git. Status changes alone do not increment revision.

## Changing a recipe

The first catalog snapshot is revision 1. Increment revision for a visual change, clear status and review fields for fresh review, then rerender. To retain both looks in active builds, keep the previous builder intact and give the successor a new ID and builder. Record the replacement on the earlier row. Inspect history with `git log -p -- textures/catalog.csv`.

Add reusable shaders in [materials.py](materials.py) and BUILDERS, or add study variants in [render.py](render.py). Keep map credits in [maps](maps/ATTRIBUTION.md). Import shaders from the textures package. Run review scripts in textures/studies from the SpriteMill root. Gem samples use the icosphere assembly in [gem_review.py](studies/gem_review.py), not the industrial plate. The [dictionary](../docs/texture-dictionary/index.html) retains its own teaching examples and reference maps. Flat model colors, shader controls and overlays are outside the standalone finish list.

Render with Blender 4.4 from the SpriteMill root. Omit the final double dash and ID to refresh all samples.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P textures/render.py -- honed-wire
py -3 textures/catalog.py
```

The stationary assembly uses local rest coordinates for wire. Check moving and deforming parts separately on their host assembly.
