# Galvanized steel on B2

2026-12-30 · Second pass. The user selected the three [AGA examples](https://galvanizeit.org/about-aga/news/article/visual-guide-to-hot-dip-galvanized-coating-appearance) below and excluded uniform matte gray. All three named finishes approved and published as revision 1 after B2 detail and in-game checks. [Library](../../textures/index.html#shiny-galvanized) � [Gallery](../../examples/index.html#galvanized-steel).

Compare one finish across all parts of the stationary B2 gearbox. Hold the geometry, light and framing fixed. Check the flat lid, vertical casing, recessed gear and small hardware at full resolution and beside the vanilla burner drill at 1× and 3×.

| ID | Target |
|---|---|
| shiny-galvanized | Shiny Galvanized · Bright silver zinc with smooth areas and reflected highlights |
| spangled-galvanized | Spangled Galvanized · Distinct interlocking crystals with moderate contrast |
| mottled-galvanized | Mottled Galvanized · Irregular patches of bright and dull zinc on the same part |

Use the [review commands](../../textures/README.md#new-texture-reviews) with `shiny-galvanized spangled-galvanized mottled-galvanized`. [Detail](../../examples/doodads/reference-gearbox/galvanized.png) · [1×](../../.preview/reference-gearbox/review-shiny-galvanized-spangled-galvanized-mottled-galvanized-1.png) · [3×](../../.preview/reference-gearbox/review-shiny-galvanized-spangled-galvanized-mottled-galvanized-3.png)

The [American Galvanizers Association appearance guide](https://galvanizeit.org/about-aga/news/article/visual-guide-to-hot-dip-galvanized-coating-appearance) illustrates zinc crystal patterns and mixed dull and bright areas. Use the [inspection examples](https://galvanizeit.org/specification-and-inspection/inspection-of-hdg/types-of-inspection/appearance) as visual references only. No imported maps or photos. Start from the steel family's shading helpers and replace machining marks with variations between zinc crystals.

Measure wall time from the first clock reading through the verified review. Separate shader creation, rendering, game capture, inspection and presentation. User feedback time is unknown until reported. Defer workflow conclusions.

## First run · 2026-12-30 UTC

16:29:36 first clock reading. Reference search, repository inspection and brief through 16:29:58 (22 s). Shader and review registration through 16:30:26 (28 s). Blender setup and launch to first build about 9 s. A saved at 16:30:42, B at 16:30:49, C at 16:30:56. Per-sample build and render times 7.20, 6.85 and 6.83 s. Added capture timers during the batch. Transition and launch about 9 s. Sheet and temporary mod 0.16 s, create save 6.19 s, graphics benchmark including both zooms 18.27 s. Inspected detail during game run. Final screenshot inspection complete 16:31:33, 117 s elapsed. Excludes writing this report, delivery and user response. No rerenders.

Superseded A/B/C drafts, fine zinc, coarse zinc and aged zinc respectively. [Detail](../../.preview/reference-gearbox/review-galvanized-a-galvanized-b-galvanized-c.png) · [1×](../../.preview/reference-gearbox/review-galvanized-a-galvanized-b-galvanized-c-1.png) · [3×](../../.preview/reference-gearbox/review-galvanized-a-galvanized-b-galvanized-c-3.png)

## Second run · 2026-12-30 UTC

16:38:24–16:39:55, 91 s to visual verification. Photo review and shader revisions 39 s. Blender 6.11 / 5.50 / 5.46 s in display order. Sheet and mod 0.12 s, save 2.04 s, graphics and capture 18.65 s. Remaining time includes launches and inspection. Brief updated during capture. The gap between rounds does not isolate user feedback time.

## Publication

208 seconds across two review runs. The separate catalog render command took 23.39 s including 7.47, 6.82 and 7.01 s per sample. Excludes catalog edits and archive work. Both runs used B2. The 26 s difference cannot measure its advantage over the plate. User feedback singled out three reference photos and clarified mixed gloss versus aging.

## Rain Streaking comparison · 2026-12-30

Approved and [published](../../textures/index.html#rain-mottled-galvanized). [Compare](../../examples/doodads/reference-gearbox/rain-mottled-galvanized.png) Mottled Galvanized Steel on the left with Rain-Streaked Mottled Galvanized Steel on the right. Reuse W3 world-space runoff on the stationary B2 assembly, retaining the original zinc shading and avoiding a second cavity shading pass. Use the review commands with `mottled-galvanized rain-mottled-galvanized`. The combined material is for stationary surfaces. The original material and effect remain available separately.
