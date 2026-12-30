# Heavily Rusted Rebar

2026-12-30 · V2 approved for fine details. Reserve the ribbed finish for stakes, bent rods and anchors securing machine feet. Avoid broad panels. Check visibility against terrain at 1x.

[Archived rebar comparison](../../examples/doodads/reference-gearbox/rusted-rebar.png) shows V1 then approved V2 for each shape. [Archived pairing](../../examples/index.html#ground-oxidation) shows the approved spread on the right. Static finish review only. Both zoom levels checked alongside the vanilla burner mining drill.

2026-12-30 | [Ground Oxidation](../../textures/index.html#ground-oxidation) V1 approved on the right-hand staked-spread sample. Use materials.ground_oxidation(mat, feet) on fresh stationary steel with world Z zero at ground level. Prefer this effect for rebar anchors. Carry the corrosion from feet onto braces and lower housing. The standalone library preview uses Ground Steel with standard bolts.

For elevated joints use [Seam Oxidation](../../textures/index.html#seam-oxidation) on adjacent metal where the rod touches a foot, passes through a plate or rests against a bracket. Match the rebar’s dark brown dirt and degree of corrosion at the joint, then taper the buildup irregularly into the surrounding finish. Keep the ribs on the rod. Check the joint on the host.

V2 review. V1 was too bright and orange. Use the right-hand brown sample in the CivilBlog photo. Keep both J stakes. Broader rounded bump normals and crust relief carry the ribs under matte soil. The thinner rod loses contrast at 1x against grass. Compare rusted-rebar-v1, rusted-rebar, rebar-hooks-v1, rebar-hooks using the preserved V1 preview PNGs.

2026-12-30 · V1 requested after reference selection. Static steel for fine ground stakes and machine feet. Use [heavy surface rust](https://civilblog.org/2023/10/15/construction-engineers-guide-to-tmt-reinforcement-bars-quality-control/) for brown oxide color and [J-hook anchors](https://miscmaterials.com/products/rebar-j-hook-anchors) for rib spacing and bends. Avoid the orange anchor color. Both are visual references only. All shading is procedural.

Compare Muted Pitted Rust on Ground Steel with full oxide coverage and raised ribs across the Test Box. Also check two gauges on existing swept pipe paths bent into hooks. Inspect the curves and dirt near the ground at 1x and 3x.

Original request: heavily rusted, dirty rebar hammered into the ground to anchor larger machines, mainly for fine details.
Review IDs in order: heavy-muted-rust rusted-rebar rebar-hooks. Use rusted_rebar(curved=True) with the rib_phase point attribute from hooks() and local Z zero at soil level. The .178 tile diameter kept clearer ribbing than .11 at 1x. Broad panels look striped. V1 includes stronger flank shadow after an internal scale check.

2026-12-30 · Initial pairing study. Run both review commands with staked-steel staked-oxidized. Four V2 U stakes replace the foot bolts for this comparison only. Ground Steel covers the Test Box. The second sample adds Seam Oxidation to the foot plates with a fade toward the center. The exposed strip below the near stake darkens at 3x. At 1x the change is subtle.

2026-12-30 · Foot oxidation preferred over bare steel. Stronger spread approved. Compare staked-oxidized and staked-spread in that order. The stronger W2 treatment fades with height and distance from the nearest foot across the braces, sump and lower case. Most apparent along the rail at 3x. The approved rebar and standalone oxidation recipes are unchanged.
