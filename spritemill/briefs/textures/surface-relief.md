# Surface relief on Ground Steel

2026-12-30 | Full Test Box coverage supersedes the selective preview assignments below. Recipes and approval statuses unchanged. Original selective comparisons remain archived. Compare `ground-steel fine-tread fine-dimples heavy-muted-rust` using the review commands. [Detail](../../.preview/reference-gearbox/review-ground-steel-fine-tread-fine-dimples-heavy-muted-rust.png) · [1x](../../.preview/reference-gearbox/review-ground-steel-fine-tread-fine-dimples-heavy-muted-rust-1.png) · [3x](../../.preview/reference-gearbox/review-ground-steel-fine-tread-fine-dimples-heavy-muted-rust-3.png)

2026-12-30 | [Second comparison](../../examples/doodads/reference-gearbox/surface-relief.png). Raised Diamond Tread and Hammered Dimples approved and published as effects. Uncolored pitting was declined. Two Pitted Rust drafts use identical pit locations, size and depth with different stain spread. Both derive color and finish changes from cavity depth. Review with `ground-steel fine-pitting light-pitted-rust heavy-pitted-rust`.
[Detail](../../.preview/reference-gearbox/review-ground-steel-fine-pitting-light-pitted-rust-heavy-pitted-rust.png) · [1x](../../.preview/reference-gearbox/review-ground-steel-fine-pitting-light-pitted-rust-heavy-pitted-rust-1.png) · [3x](../../.preview/reference-gearbox/review-ground-steel-fine-pitting-light-pitted-rust-heavy-pitted-rust-3.png)

2026-12-30 · First comparison, pending review. Material Test Box (Test Box for short) is the approved name for B2.

Use Ground Steel as the control. Apply each effect to the lid, housing, flange, sump and feet of the stationary test object. Keep small hardware and moving parts plain. Preserve the grinding marks, base color, roughness, geometry and lighting. Check the raised and recessed shapes at full size and beside the vanilla burner mining drill at 1× and 3×.

- Raised Diamond Tread · Alternate the direction of raised, tapered ribs. See [Fasteel floor plate](https://fasteel.ca/products/floor-plate/).
- Hammered Dimples · Overlap broad shallow impressions and smaller strikes, following the [bronze study](bronze.md).
- Corrosion Pitting · Cluster small, irregular, steep-sided cavities in otherwise intact metal. See [AMPP pitting corrosion](https://www.ampp.org/technical-research/impact/corrosion-basics/group-1/pitting-corrosion). Keep rust color separate.

All maps are procedurally generated. No third-party assets. Use the [review commands](../../textures/README.md#new-texture-reviews) with `ground-steel diamond-tread hammered-dimples corrosion-pitting`.

[Detailed comparison](../../.preview/reference-gearbox/review-ground-steel-diamond-tread-hammered-dimples-corrosion-pitting.png) · [1×](../../.preview/reference-gearbox/review-ground-steel-diamond-tread-hammered-dimples-corrosion-pitting-1.png) · [3×](../../.preview/reference-gearbox/review-ground-steel-diamond-tread-hammered-dimples-corrosion-pitting-3.png)

At 1×, the hammered pattern retains the strongest highlights. Tread and pitting read best on the top plate. Fine pits merge into patches at normal zoom. The [builder](../../textures/studies/surface_relief.py) uses normal maps only, with scale, strength and coverage controls. Coverage changes rib width for tread or the density of impact and pit clusters.

## Second comparison · 2026-12-30

The user found the original tread and hammer marks too large and the uncolored corrosion unclear. Review IDs in order: `ground-steel fine-tread fine-dimples fine-pitting`. Tread uses 30% of original feature size. Both types of depression use 50% feature size and 125% normal strength to cover both readings of “pitting.” No rust coloration. At 1× only the hammer marks remain prominent. Drafts awaiting review.

[Detail](../../.preview/reference-gearbox/review-ground-steel-fine-tread-fine-dimples-fine-pitting.png) · [1×](../../.preview/reference-gearbox/review-ground-steel-fine-tread-fine-dimples-fine-pitting-1.png) · [3×](../../.preview/reference-gearbox/review-ground-steel-fine-tread-fine-dimples-fine-pitting-3.png)

## Pitted Rust palette review · 2026-12-30

User found the wide stains too orange. Compare `light-pitted-rust light-muted-rust heavy-pitted-rust heavy-muted-rust` in pairs, original then muted. Only the color ramp changes. The outer stain now fades to gray-brown, with warm umber concentrated closer to dark pit centers. [Inspection photographs, PDF page 121](https://diving-rov-specialists.com/index-b-documents_htm_files/vd_14-corrosion-control.pdf#page=121) informed the color balance. [AMPP close-up](https://www.ampp.org/technical-research/impact/corrosion-basics/group-1/pitting-corrosion) informed pit contrast. Visual guidance only, no images reused. The user approved the far-right heavy-muted-rust variant as shown at 3x. [Muted Pitted Rust](../../textures/index.html#heavy-muted-rust) keeps the broad stain spread and subdued palette, with the same selective application as the earlier tests. The visual target is a functioning machine with visible wear and intact steel. Use the second photograph on printed page 103 (PDF page 121) as the preferred reference. [Archived comparison](../../examples/doodads/reference-gearbox/pitted-rust.png).

[Detail](../../.preview/reference-gearbox/review-light-pitted-rust-light-muted-rust-heavy-pitted-rust-heavy-muted-rust.png) · [1×](../../.preview/reference-gearbox/review-light-pitted-rust-light-muted-rust-heavy-pitted-rust-heavy-muted-rust-1.png) · [3×](../../.preview/reference-gearbox/review-light-pitted-rust-light-muted-rust-heavy-pitted-rust-heavy-muted-rust-3.png)
