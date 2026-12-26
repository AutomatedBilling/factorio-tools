# Example gallery

Open [index.html](index.html) in Chrome from a local checkout. No server or Blender required. Click a render to view the original file. On GitHub, use the direct links below.

## Doodads

- [Inline drive](doodads/slider-inline.gif) — Burnished round ram · square connecting rod. [Brief](../briefs/slider-crank.md)
- [Low-bed drive](doodads/slider-bed.gif) — Spoked wheel · square ram · weathered rails. [Brief](../briefs/slider-crank.md)
- [Spring piston](doodads/piston.gif) — Honed wire · medium seam oxidation. [Workshop](../doodads/README.md)
- [Geneva station table](doodads/geneva-table.gif) — Six stations · intermittent motion. [Brief](../briefs/geneva-drive.md)
- [Scotch yoke](doodads/yoke.gif) — Roller and slot · straight-line travel. [Workshop](../doodads/README.md)

## Machines

- [Auger](machines/auger-working.gif) — Accepted proof of concept · south-facing loop. [Brief](../briefs/burner-mining-drill.md)
- [Dome furnace](machines/dome-furnace.png) — Stone furnace · silhouette study. [Design notes](../PROJECT_PLAN.md)
- [Drum furnace](machines/drum-furnace.png) — Steel furnace · selected blockout. [Brief](../briefs/steel-furnace.md)

## Vehicles

- [Forest Crawler](vehicles/forest-crawler-v3.png) — Approved cab design · south-facing design study. [Brief](../briefs/forest-crawler.md)

## Keeping examples useful

Keep one representative original GIF, PNG or portable review page per milestone. Use stable names, relative links and the matching category. Update this list and the [gallery](index.html) together. Label studies explicitly. Preserve previous approved work unless a replacement is requested. These previews are for inspection. Build a host from the original 3D parts.

- **Doodads** — Run `py -3 -m doodads NAME --animate` from Spritemill. Review and copy the matching GIF from `.preview/doodads/`.
- **Machines** — The Auger GIF comes from [the working sheets](../README.md#burner-mining-drill-previews) via `.preview/auger-working.gif`. Furnace studies use the saved transparent color PNGs in `output/`.
- **Vehicles** — Run `py -3 make.py crawler-v3 --draft` and select the isolated `.preview/drafts/forest-crawler-v3-detail.png`. The exporter has separate parts and directions.

Keep stock comparisons, mod files, scratch renders and raw passes out of this folder. Check the gallery offline and verify that no page depends on a private workspace path.
