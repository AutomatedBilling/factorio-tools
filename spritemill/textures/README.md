# Finish library

[Open the offline finish library](index.html) in Chrome. Approved effects appear first, followed by approved materials. Choose All statuses to search the entire collection. Reset restores Approved. Hover or focus an image for its description. More info includes the stable ID, review history and a link to the card. [catalog.csv](catalog.csv) is the editable source. [catalog-template.html](catalog-template.html) controls the layout.

Use `kind=Material` for a base surface and `kind=Effect` for a surface change. For example, request “Mottled Galvanized Steel with Rain Streaking.” An effect's type identifies the example substrate. Check the shader and fit the effect to the host before combining. Name materials with descriptive adjectives followed by the noun. Keep version and trial codes separate. Use `alias` for a former display name so searches still find it. Keep IDs and revisions stable for naming changes.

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

The Test Box shows every finish across all visible parts. Approval applies to the recipe. Check More info for placement guidance before using a finish on an actual machine. Add a short recommendation to the existing notes when reviewing broad surfaces and fine hardware. Missing guidance means the placement needs checking.

## Recording decisions

Edit one row per ID. Set status, reviewed (YYYY-MM-DD), notes and scope. Specialized requires scope. For retired finishes, replacement can point to another ID. Leave unknown dates blank. First recorded is the earliest matching Git entry for the recipe or study, developed is the actual creation date when known.

From the SpriteMill root run `py -3 textures/catalog.py` after edits. Run `py -3 textures/catalog.py --check` to verify the generated page and preview inventory. Keep the CSV and index together in Git. Status changes alone do not increment revision.

## Changing a recipe

The first catalog snapshot is revision 1. Increment revision for a visual change, clear status and review fields for fresh review, then rerender. To retain both looks in active builds, keep the previous builder intact and give the successor a new ID and builder. Record the replacement on the earlier row. Inspect history with `git log -p -- textures/catalog.csv`.

Add reusable shaders in [materials.py](materials.py) and BUILDERS, or add study variants in [render.py](render.py). Keep map credits in [maps](maps/ATTRIBUTION.md). Import shaders from the textures package. The [dictionary](../docs/texture-dictionary/index.html) retains its own teaching examples and reference maps. Flat model colors, shader controls and overlays are outside the standalone finish list.

## New texture reviews

Use the [Material Test Box](../briefs/textures/reference-gearbox.md) for the library and for new comparisons except gems, which use the [icosphere assembly](studies/gem_review.py) in both views. On the Test Box the same finish covers the housing, recessed gear, shaft and hardware. For every new texture study, show the detailed Blender row and both Factorio captures beside the vanilla burner mining drill. Identify the finishes in order.

Run from SpriteMill with one to four finish IDs in the same order for both commands. These generate drafts under `.preview/reference-gearbox/` without replacing catalog images. The Python step uses a temporary Factorio mod and save. Show the `review-*.png` detail sheet plus the corresponding `-1.png` and `-3.png` screenshots.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P textures/render.py -- --review wood-birch wood-oak
py -3 tests/check_reference_gearbox.py --review wood-birch wood-oak
```

## Library previews

Render with Blender 4.4 from the SpriteMill root. Replace the ID with `--approved` to refresh only Approved rows. Omit the final double dash and ID to refresh all samples. Library refreshes alone do not launch Factorio.

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' -b --factory-startup --python-exit-code 1 -P textures/render.py -- honed-wire
py -3 textures/catalog.py
```

The stationary assembly uses local rest coordinates for wire. Check moving and deforming parts separately on their host assembly.
