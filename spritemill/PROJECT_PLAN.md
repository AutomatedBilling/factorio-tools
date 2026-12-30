# Spritemill design handoff

## 2026-12-30 | Texture library milestone closed

**Next project, deferred.** Mixed-material machine study. Choose an existing approved machine and plan a palette by part. Compare restrained, working and heavily weathered treatments as possible directions. Check visual hierarchy, adjacent finishes, cumulative wear and moving-part readability beside vanilla equipment at 1× and 3×. No host or palette has been chosen. A complete mixed-material machine remains untested.

**Keep.** Nine new approvals. The visual dictionary, whole Test Box, bent stakes and paired game captures made feedback faster and more precise. The user reported faster development. There is no measured historical baseline. Combining rebar and Ground Steel revealed a reusable effect. A second use for Ground Oxidation would be stationary steel supports on a pump.

**Change.** Initial tread and dimples needed feature size reductions of 70% and 50% respectively. Rust repeatedly started too orange and bright. Start finer and more muted, then judge aggregate shading at 1×. Continue new finishes and revisit legacy recipes as actual needs arise. See the [updated workflow](docs/workflows/TEXTURES.md).

**Evidence.** [Archived pairing](examples/index.html#ground-oxidation). Static finish study reviewed in Blender and Factorio at 1× and 3×. Use the thicker gauge where thin stakes disappear against grass. Check visibility on the next machine. No gameplay or placement approval implied.

### Related decisions

2026-12-30 | [Heavily Rusted Rebar](briefs/textures/rusted-rebar.md) · V2 approved for fine details. [Ground Oxidation](textures/index.html#ground-oxidation) approved as a separate effect and preferred on feet, braces and lower housings around rebar stakes.

2026-12-30 | Apply effects and materials to the whole Material Test Box. Keep one approval and record broad versus fine placement guidance in catalog notes. Check actual machine parts independently. Historical comparisons retain their original assignments.

2026-12-30 | [Surface relief](briefs/textures/surface-relief.md) · Fine tread and dimples approved and published. Uncolored pitting declined. [Muted Pitted Rust](textures/index.html#heavy-muted-rust) approved as shown on the far right of the V4 comparison. Keep the look of worn but functioning machinery.

2026-12-30 | Material Test Box (Test Box for short) is the approved name for B2. See the [surface relief decisions](briefs/textures/surface-relief.md).

2026-12-30 | [Rain-Streaked Mottled Galvanized Steel](textures/index.html#rain-mottled-galvanized) approved for stationary surfaces. [Original and combined](examples/doodads/reference-gearbox/rain-mottled-galvanized.png). Keep the two source entries available separately.

2026-12-30 | [Finish library](textures/index.html) now doubles as the visual dictionary. Approved effects precede materials. Use descriptive adjective-noun names and keep stable IDs. Search recognizes earlier names. The grouping supports specifying combinations in a brief. It does not automatically layer shaders.

2026-12-30 | [Galvanized steel](briefs/textures/galvanized-steel.md) · Shiny, Spangled and Mottled Galvanized approved after one revision. [Gallery](examples/index.html#galvanized-steel) · [Library](textures/index.html#shiny-galvanized). B2 review rounds took 117 and 91 seconds through visual verification. No old-object baseline or measured user feedback duration.

2026-12-29 | [Reference gearbox](briefs/textures/reference-gearbox.md) · [Rain Streaked Steel](textures/index.html#rain-streaked-steel) and [Polished Edge Wear](textures/index.html#polished-edge-wear) revision 2 approved and [archived](examples/index.html#reference-gearbox). Use world-space runoff on stationary steel only. B2 adopted as the default except for gems, which use the icosphere assembly. [New texture reviews](textures/README.md#new-texture-reviews) include detailed renders and actual Factorio comparisons beside the vanilla burner mining drill at 1× and 3×. The approved library refresh uses Blender only.

### B2 retrospective

**Keep.** The user finds B2 much faster to judge than the old sample and expects a substantial productivity gain. The angled walls exposed sideways runoff. Closely spaced gear teeth exposed repeated outlines. Keep paired revisions and game-scale checks.

**Tradeoff.** The new sample makes older flaws tempting to fix immediately. The user anticipates a small overhaul but wants to balance repairs against new finishes. Distinguish a recipe defect from poor placement on the sample before changing a shared finish.

**Open.** The user's main speed concern is time from an idea to a credible first texture. Proposed for discussion only: time a new study, batch a few variants around a close existing finish, and prioritize older defects that affect upcoming work. No overhaul or tooling change selected.

2026-12-29 | [Bronze finishes](briefs/textures/bronze.md) · `bronze-fresh`, `bronze-weathered` and `bronze-patina` approved after the Bronze Helve miner loop. [Catalog](textures/index.html#bronze-fresh). Factorio placement of the bronze miner remains untested.

2026-12-29 | [Bronze Helve miner](briefs/buildings/bronze-helve-miner.md) · Four-way finish study accepted. [Gallery](examples/index.html#bronze-helve-miner) · [Full render](examples/machines/bronze-helve-miner-four-way.gif) · [Game 1×](examples/machines/bronze-helve-miner-four-way-1x.gif). Iron V1 stays the playable baseline.

### Bronze retrospective

**User.** The three finishes turned out excellently. The reference photographs set the color and style, and the first candidates were already solid. The test-object renders looked strong after a few scale tweaks. The scale mismatch between that test object and the actual machines is the main shortcoming. The next sample object should carry a clearer built-in scale so game-size appearance shows up earlier. The test object does not need to be a Factorio machine every time.

**Keep.** Reference photographs set the bronze color, hammer language and green oxidation quickly. The three-tier family mapped onto machine functions. A separate bronze copy kept iron V1 intact. Still review before animation caught the weathered scale and the missing contact polish.

**Change.** Assembly approval did not predict miner scale. The first machine pass tightened the hammer maps, then the user asked for a 4x larger weathered pattern. Show 64 and 32 pixel views during finish review, and check host scale on the first machine still. A later test object with a clearer built-in tile scale would help. Do not replace the industrial plate with a Factorio machine for every finish.

**Open.** Choose that better sample object. Factorio placement of the bronze miner remains untested. Thin staples still need a host-specific patina scale.

**Self-review.** The still pass caught the fine weathered marks and the dull gear and cam contacts before the loop. Animating still 01 would have wasted the four-way render. The extra 2.4 host-scale pass was unnecessary once the user asked for larger marks.

2026-12-29 | [Gem finishes](briefs/textures/gems.md) · Approved painted emerald, ruby, sapphire, citrine, topaz and amethyst. Catalog IDs `gem-emerald`, `gem-ruby`, `gem-sapphire`, `gem-citrine`, `gem-topaz` and `gem-amethyst`. Samples use the icosphere assembly. [Study](docs/studies/gems/index.html) · [Catalog](textures/index.html#gem-sapphire). Use them as inset flavor on a larger host. The [clay brooch](briefs/doodads/gem-brooch.md) shows five seated sapphires. In-game appearance remains untested.

### Gem retrospective

**Keep.** Six related finishes in one session is a useful batch. Sapphire-first tuning, then the same facet ramp with a hue shift, kept the set consistent. Painted opaque facets beat glass for inset flavor. The icosphere sample shows many faces at once.

**Change.** The first glass and plastic passes missed the Factorio painted look, and the clay brooch was a bland host. Settle a faceted sample object before cataloging. When values need a hand edit, open Blender with named controls and a short walkthrough.

**Open.** Other inset hosts or base materials are still worth exploring. In-game appearance remains untested.

2026-12-29 | [Helve miner V1](examples/index.html#helve-miner-v1) · Final four-way version approved in Factorio and archived with the north-only five-pixel adjustment. [Brief and rebuild](briefs/buildings/helve-miner.md) · [Sprites and placement Lua](output/helve-miner-v1/four-way/). Use this version as the baseline for future tiers.

### Helve miner retrospective

**What went well.** The phased reviews let us keep the approved geometry and motion while changing the look. The user preferred the darker self-shadows in D. The gaps beneath the arm and behind the spokes became easier to read, while the pick retained its [polished edge wear](docs/standards/MATERIALS.md#polished-edge-wear). The yellow selection box gave us a consistent placement reference across views.

**What went poorly.** I initially matched the miner’s lowest visible pixel to the burner drill. That moved the whole assembly too far forward. I also treated south as sufficient through the first archive even though rotation moves the ore outlet. We revisited placement, joints and exposed faces late. The early rust pass was too saturated, and the later grey pass lacked contrast. Changing the finish alone did not solve both problems.

**What to improve.** Decide facings from game behavior in the brief. Check the base inside the yellow box during clay review and test each outlet before archiving. Compare lighting on the same pose and materials before adding more surface detail. V1 changed the bindings and lighting together, so we can credit the combined result but cannot isolate each change’s contribution. The [building workflow](docs/workflows/BUILDINGS.md) and [rendering guide](docs/standards/RENDERING.md#lighting-and-self-shadow) now cover these checks.

**Iron V1 lighting reference.** The [local contrast study](buildings/miners/helve_miner.py) kept the sun direction and changed the following values from the [base rig](core/rig.py) and chest profile. These are specific to the iron miner.

| Setting | Earlier pass | Approved D |
| --- | ---: | ---: |
| Sun energy | 4.4 | 6.6 |
| Front fill | 1.05 | 0.43 |
| Side fill | 0.55 | 0.16 |
| World strength | 0.15 | 0.048 |
| Constant sky emission on affected metal shaders | 0.047 | 0.013 |

**Closeout.** V1 has no outstanding placement fixes. Its [archived Lua](output/helve-miner-v1/four-way/helve-miner-preview.lua) applies 5.75 screen pixels south for north and 10.75 for the other views. The five-pixel correction needed no new renders. The [bronze study](briefs/buildings/bronze-helve-miner.md) has its own review record.

**Four-way revision.** [Rendered comparison](examples/machines/helve-miner-v1-four-way.gif) · [Directional sheets](output/helve-miner-v1/four-way/). In the preview mod, run `/spritemill-helve-miner` on ore, fuel it and rotate with R. Rotation through all four directions, delivery and blocked outputs passed the isolated Factorio test. Original V1 remains available for comparison.

**Keep.** The user found the phased reviews effective. Clay comparisons settled the frame, in-game checks settled the placement, and the texture pass produced a reusable [polished edge wear mask](textures/index.html#polished-edge-wear). Preserve that gradient and noise combination for future contact surfaces.

**Change.** The user identified texture quality as the biggest shortcoming, plus apparent rod clipping at the crown and several bare faces on the arm and runner. The first sweep checked moving parts against the frame but missed static leg overlap. The revision checks the two leg ends and uses a pinned cap, riveted reinforcement plates and a recessed runner. Check broad faces and fixed joints from all intended directions during clay review. Include rotation in placement checks before closing a directional machine.

2026-12-28 | [Gromit Engine first pass accepted](briefs/vehicles/gromit-engine.md) · [Interactive gallery](examples/index.html#gromit-engine) · [Rebuild](vehicles/README.md#mode-controlled-bodies-phase-2). Both dog poses passed in-game review. Bake the passenger, crate and deck together. Keep the independent paw and its full-speed timing. Revisit bogie drift, deck height, cab and frame wear, and unmatched headlight cones during a future polish pass. Earlier platform-only and untested pose notes are historical.

2026-12-27 | [Gromit Engine](briefs/vehicles/gromit-engine.md) · Both [static dogs](examples/README.md#railway-dogs) approved in color. Use the packed scenes for in-game review. Preserve [shoulder contact](briefs/doodads/sleeping-dog-and-railway-crate.md) and [seated tilt and hidden paw](briefs/doodads/seated-railway-dog.md). Compare ears under game lighting before any change. Deck fit, scale and visibility in turns remain untested for the dogs.

2026-12-27 | Square and round bellows now retain their open ring profiles through the stroke. Approved in side view. Updated both loops, sprite sheets and the Mint. Hinged motion is unchanged.

## Start here · 2026-12-26

Mint and square bellows exports omit fixed pixel grain after the V3 motion review. See the [rendering guide](docs/standards/RENDERING.md#sprite-rules).

**Approved | [The Mint](examples/index.html#mint)**. [Building brief](briefs/buildings/industrial-enchanting-table.md) and [full loop](examples/machines/mint.gif). Corrected V3, 3x3, 50 degrees, 40 frames at 20 fps. Pale limestone and porous basalt v2 approved at 2.4 repeats per tile. Use /spritemill-altar for the assembler, idle Mint and working Mint.

### Mint retrospective

- Keep three distinct clay directions, the in-game comparison and the broadside R3 bellows. The capped Scotch yoke and timed emission could serve a stamping press.
- The inherited chest camera hid the working surface. Screen grain obscured the moving folds after rendering. Both escaped the first review. New building views start at 50 degrees. Fixed grain is opt-in for legacy art.
- Compare top depth with stock on the first clay sheet. Inspect the actual packed loop at two scales before approval. Use the approved stone builders on new hosts.

The [pipe engine](briefs/doodads/pipe-engine.md) is approved and [archived as stills](examples/index.html#pipe-engine). [Use pipe_run](doodads/README.md#pipe-runs) with Rain Streaked Steel by default, Sand Cast Iron for darker runs or Metal B2 for bright late-game builds. The caller chooses the route, places supports and checks host clearance. No animation or further study is pending. For a future boiler, check the hatch sweep and the gap behind the return at 32 px/tile.

[Horizontal bellows](briefs/doodads/horizontal-bellows.md) has three approved [R3 loops](examples/doodads/bellows.gif). Use [Bellows](doodads/plain_bellows.py) for host integration. The powered hinge studies are retired. Keep the rejected industrial studies separate. [L2 v2, R1 and R3](briefs/textures/flex.md) are approved.

[Development workflows](AGENTS.md#choose-a-workflow) | [Stone finish decisions](briefs/textures/stone.md) | [Wood finish decisions](briefs/textures/wood.md) | [Shared review process](docs/standards/REVIEW_AND_HANDOFF.md)

**Wood studies | [W1 water mills](briefs/buildings/water-mill.md) accepted.** [Gallery](examples/index.html#watermill-w1). Figured Birch v1 and Smoked Oak v2 are approved. Both revision 2 animations use a six-second turn and paired iron lugs. Installed previews remain static.

### W1 retrospective

**Keep.** Nine samples under one light gave the user options before investing in a model. The same machine in both woods revealed the value of subtler oak grain. The reds drew too much attention. Keep the grain mapping for a future timber hoist and the marked rotating plate idea for a turntable.

**Change.** The [sawmill studies](briefs/buildings/reciprocating-sawmill.md) stopped after clay. The stock needed enough screen area to read the cut, fall, disappear and reload. The static models never demonstrated a convincing reset. For the next transforming machine, propose a game-size feed, action and reset storyboard before detailed modeling. Check that the material path and loop are clear.

**Open.** I carried a vertical stretch into W1 without a separate proportions review. The exporter adds one third to height relative to width. Helve used a different adjustment. Compare at equal width against a stock neighbor before deciding whether to change W1. The accepted animation and texture decisions stand independently of that question.

**Completed sprite milestone · [Helve assembler](briefs/buildings/one-tile-assembler.md).** The user chose the 2×2 V2 after playtesting. [Gallery](examples/index.html#helve-assembler) · [Atlas loop](examples/machines/helve-assembler.gif) · [Original full render](examples/machines/helve-v2-original.gif). The earlier one-tile proposal survives as a comparison.

### Helve retrospective

**Keep.** This was the first successful use of the workshop library in a new finished machine. The helve, spring, spur pair and bevel pair worked together. The Durston mill references, three distinct clay directions and staged decisions helped us settle the construction before spending time on finishes. The skid bars gained a purpose and a finish together. They could serve another die-changing press if its handling path warrants them.

**Change.** The plain foundation and broad forward supports took repeated corrections. Design both in the first silhouettes. We tested footprint after animation, when a chest comparison showed the base too high and the machine too short. Compare in clay next time. The user could see fine motion at close zoom even on the 1×1. Crowding and fit with Factorio drove the 2×2 choice. No minimum footprint follows from this case.

**Motion and materials.** V1 had a stationary bevel output shaft and bolt and a world-space roller finish. V2 attaches honed wear to the rolls and turns the marked bolt with the shaft. The roller contrast worked but was near the user's upper limit. Start subtler next time. Preserve burnished working contacts and localized seam oxidation on stationary castings. Reuse the detail crops, loop seam check, transparent edge checks and the two-size placement test.

**Playtest and open work.** In Factorio 2.1.28 both sizes crafted four gears during the 650-tick test. The preview defaults to 2×2. The comparison command aligns both mills with a vanilla chest. The user deferred ground shadows after reporting them missing. The internal drive is implied. Production recipe filtering, power, balance and mod integration are outside this sprite milestone.

### Self-review trial · 2 of 3 subsequent buildings

**2. Helve miner V1.** The sweep caught a 0.07-tile gap below the pick and the sheet review caught a clipped shadow before playtesting. No separate study was needed for these checks. The user identified placement, excessive rust and flat lighting in review. The checks were useful, though the number of revisions saved is unknown.

**1. Mint.** The in-game timing check caught a four-second cycle and the corrected preview ran in two. The user caught the camera and grain issues. Repeating the clay renders cost time. A packed-loop comparison would have exposed the noise earlier. No extra variants were made solely for the checklist. Keep these checks inside the existing reviews. Exact savings are unknown.

The user reported spending about 70% of a five-hour usage window on this project. Keep the trial within existing reviews. After each of the next three building projects, append a short result here covering defects caught, revisions avoided where known, added work and value for usage. Reassess after the third. See [trial guidance](docs/workflows/BUILDINGS.md#short-self-review-trial-for-the-next-three-buildings).

The goal is original Factorio sprites. Browse the [examples](examples/README.md) and check the [briefs](briefs/) before picking up a design. The two slider cranks are accepted as standalone mechanisms. The inline crank was tested in the low feed mill study before the helve was selected. The [material guide](docs/standards/MATERIALS.md) records the finishes selected in this pass. For new work, check the [texture library README](textures/README.md) and [current catalog](textures/catalog.csv).

Preserve the accepted work below. The [ideas list](doodads/IDEAS.md) holds future work. All six [gear pairs](briefs/doodads/gear-pair.md) are approved and archived. Revisit the governor and bellows from their briefs when requested. Their existing models are rejected studies, even where a brief was approved.

## Gear pair retrospective, 2026-12-26

The grayscale review caught the mismatched tooth widths and oversized fittings at 10:1 while changes were cheap. Keep staged review and test extremes early. The remaining uncertainty is how much of the standalone work will read in a complete machine. A useful first comparison is the same machine with and without its proposed drive at 64 px/tile.

[KHK Gear Knowledge](https://khkgears.net/new/gear_knowledge/) helped resolve the bevel angle question and supplied useful terminology and visual references. Consider a short manufacturer reference search while drafting future briefs. Worm gears and screw gears are leads to revisit if a machine calls for them.

## Current state

**Platform approved 2026-12-27** — [Gromit Engine handcar](briefs/vehicles/gromit-engine.md) · [in-game view](examples/vehicles/gromit-platform.png) · [rebuild](vehicles/README.md#independent-bogie-playtest). User passed the final textured drive. Local baseline in `archives/gromit-platform-2026-12-27.zip` at the workspace root. Preserve the rigid deck, independent bogies and conditional links. Some wheel exposure end-on is accepted. Repeat the coupled curve test early when adding the sleeping and track-laying poses in a separate session.

**Gear pairs accepted 2026-12-26.** [Six finished loops](examples/index.html#gear-flat-equal) cover parallel and right-angle shafts at 1:1, 2:1 and 10:1. Reuse the shared face width, six-spoke wheels, supported shafts and synchronized motion for a future machine drive. Check the [host frame budget](doodads/README.md#choosing-a-ratio-for-a-fixed-frame-budget) before selecting a ratio. The 10:1 reference uses 320 frames. Playback in a 32-frame host remains untested.

**Accepted standalone doodad.** [Helve impact hammer](briefs/doodads/pneumatic-impact-hammer.md) uses the reinforced pivot and overhead cam. [Approved operating GIF](examples/doodads/helve-saddle.gif).

Scripted Blender models produce separate color and shadow sprites, a thumbnail and Lua placement data. The Auger also has working animation sheets. The local preview mod places selected entities for review; only its Auger integration module lives here. See [README](README.md) for commands and [AGENTS.md](AGENTS.md) for art feedback and approval steps.

**Approved design, in-game review:** [Forest Crawler](briefs/vehicles/forest-crawler.md) `crawler-v3` has a faceted roof, flush hatch and two stalk-mounted headlights. The [vehicle exporter](README.md#forest-crawler-exporter) installs the 64-direction version in the sibling mod. The claw and saw stay rigid by design. Leg art uses straight shafts and pointed caps. Keep both startup stances available, fixed by default. The original south-facing studies remain draft-only.

**Accepted proof of concept:** [Burner mining drill](briefs/buildings/burner-mining-drill.md). `auger` is the original blockout, `auger-static` is the approved idle and `auger-working` is the approved south-facing loop. Preserve both finished states and their builders as the reference. [Review instructions](README.md#burner-mining-drill-previews). No other facings are planned for this POC.

### Auger retrospective

- **Keep:** The user saw a large improvement with a more capable agent. A clear brief, swatches and three different constructions let us select the Auger before committing to motion. Seeing the iron parts drive one another was the highlight. Test placement, coal use, ore delivery and blocked output separately from visual review.
- **Change:** A broad chute made a weak surface obvious in game. Narrowing the channel, adding rails and separating the wear plate fixed it without replacing the rest of the model. Check broad faces early. The material library may need work, but a new shader wasn't required for this fix.
- **Improve:** Too many relationships live in machine-specific coordinates and animation code. A reusable mechanism should know where it mounts, what it drives and how to preview a cycle by itself.

### Doodad Workshop

**Accepted reference:** The [Workshop](doodads/README.md) Scotch yoke (`yoke`) demonstrates rigid parts, named attachments and synchronized motion. Keep its mesh-local finishes and burnished slider.

**Accepted reference:** `piston` uses a rotating crank and pinned connecting rod in place of the cam wheel. The assembled piston uses honed wire and medium oxidation on fixed supports. The isolated spring preserves the earlier satin iron selection. Preserve the coil's wire thickness, 0.49-tile stroke and attached wear pattern. `py -3 -m doodads piston --animate` renders the assembly; `py -3 -m doodads spring --animate` isolates the coil.

**Accepted reference:** [Geneva drive](briefs/doodads/geneva-drive.md) `geneva-table` is the chosen six-slot station table. The driver turns under a locking disc, a crank arm carries the pin, and the star indexes a flush station table. Keep the worn outer rim on the driver, the short pin head just above the star, and the six-turn loop. `py -3 -m doodads geneva-table` renders the still; `py -3 -m doodads geneva-table --animate` renders the cycle. `geneva-star` and `geneva-ring` remain unused studies. The drive is not mounted on a host machine.

**Accepted reference:** [Slider cranks](briefs/doodads/slider-crank.md). Use `slider-inline` for general work and `slider-bed` for the low, wheel-driven alternative and material trials. See [reuse and verification](doodads/README.md#reuse-a-slider-crank).

### Slider-crank retrospective

- **Keep** the clay comparison, named parts and full-cycle interference checks. The round burnished ram distinguishes the sliding surface from the square connecting rod. Four anchors per foot complete the mounting.
- **Change** the review angle when a support or joint is obscured. Check all corners before signing off.
- **Reuse** took one function call per variant. The [three trials](doodads/README.md#reuse-a-slider-crank) passed 363 sampled poses each, with no interference and exact loop closure. The long stroke needed a wider preview camera only. Leave automatic framing out of scope.
- **Defer** thickness controls and optional pedestals until a host needs them. The [ideas list](doodads/IDEAS.md) records how to test each.

For new designs follow the [gray review process](AGENTS.md#untextured-models-first).

### Geneva retrospective

- **Keep:** Brief, three constructions, stills, then animate the chosen one. Separate moving parts. The user's visual notes as the review. Animation was easy to revise because the still was already the real assembly.
- **Change:** Publish the part names with the preview. Check engaged and dwell poses, and the pin's connection to the driver, before calling a mechanism still done.
- **Open:** Iron was the weakest surface at the original review. New finishes are available for future projects. Preserve the accepted table. The parts list is now a review step in [AGENTS.md](AGENTS.md); it is not a built catalog. The under-disc crank arm may later serve the star plate or ring drive, and it should earn that second use before it becomes a general part.

Possible later work includes extracting Auger assemblies and demonstrating reuse on a second machine. The local examples gallery covers browsing for now.

## What the names mean

- **Calibration:** `crate` is the 1×1 iron crate; `furnace` is the 3×3 dark furnace compared with electric. Both are placement references, not style templates.
- **Stone, 2×2:** `sheet` shows Kiln, Dome and Hearth. Keep Dome's tapered stone silhouette, recessed mouth and open chimney as a reference. Hearth should read as curved courses of separate bricks. `stone` is the rejected boxy Cobble model, not the review row. Cairn and Arch are discarded. Keep their files for history.
- **Steel, 2×2:** the [initial brief](briefs/buildings/steel-furnace.md) produced Ducts, Drum and Crown. **Drum was the direction to keep**, with material separation the next concern. The later `steel-sheet` and local mod row show **Bands, Jacket and Pipes**. These are studies of the drum, not three new approvals.
- **Snapshots only:** `band-furnace` (singular), `hoop-furnace` and `shell-furnace` have saved outputs but no builders here. Do not confuse Band with the renderable `bands`.

## Before continuing a design

Use `--draft` first. Compare at game zoom for silhouette, material separation, believable working parts, ground contact and a hard rightward shadow. The rig aligns the last visible row to a measured reference; it cannot decide whether a full-width base crosses the walk line. Verify that in Factorio.

The steel models are blockouts. In `buildings/furnaces/steel.py`, `add_mouth` places a dark block and fire in front of the body, and `add_stack` places a dark cylinder on the cap. Neither cuts a cavity. For a finished design, check the recess, chimney depth and whether the ducts actually connect before adding surface detail. Keep the fire separate for later animation.

**Known baseline difference:** the saved iron crate shadow is 121×42 with shift `(15.75, 9)`. Reprocessing the archived passes, even with the pre-cleanup script, yields 118×40 at `(15.50, 9)`. Preserve the saved bundle until the difference is reviewed. The other 13 renderable bundles matched their archived passes at handoff.

## Later, not current work

Other animation and vehicle turntables need an accepted static design first. This remains a local tool, not a public mod pack. External mesh generators and paid services require explicit user approval.

2026-12-27 | [Locomotive finishes](briefs/textures/locomotive.md) are Experimental. Test boiler-red, coach-yellow and polished-gold on the Gromit Engine.

2026-12-28 | [Modeling clay](briefs/textures/modeling-clay.md) has two Experimental finishes retained after review.
