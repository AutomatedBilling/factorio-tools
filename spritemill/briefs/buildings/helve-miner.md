# Helve miner

## Decisions

**2026-12-29 · Final V1 approved in Factorio.** [Gallery](../../examples/index.html#helve-miner-v1) · [Four-way loop](../../examples/machines/helve-miner-v1-four-way.gif) · [Game size](../../examples/machines/helve-miner-v1-four-way-1x.gif) · [Sprite sheets and placement Lua](../../output/helve-miner-v1/four-way/). This is the baseline for future tiers. North sits five screen pixels higher. The color and shadow offsets are 5.75 pixels south for north and 10.75 for the other three directions, in both idle and working states.

**2026-12-29 · V1 four-way revision requested after the first archive.** Keep the original V1 timing, footprint and finishes. The two legs now end separately against a pinned crown with socket cheeks. The arm has paired riveted fishplates and a short top plate. A recessed web and four stiffeners break up the front runner between the existing staples. The point and blade use the library’s [Polished Edge Wear](../../textures/index.html#polished-edge-wear).

### Rebuild final V1

From SpriteMill, run `blender -b --python-exit-code 1 -P buildings/miners/helve_miner.py -- Q`, then `py -3 -m buildings.miners.helve_playtest`. Use `-- Q check` to check the joint, stroke, projections and closure without rendering. For a single view use `-- Q only south`, substituting the desired facing. All four folders are required for packing. Each direction uses its own rendered color and shadow at the original origin and speed. The isolated test world supplies a chest and fuel at each outlet. The normal placement command leaves fueling to the player.

**Earlier south-only study.** [Original loop](../../examples/machines/helve-miner-v1.gif) · [Game size](../../examples/machines/helve-miner-v1-1x.gif). Superseded by the four-way version above.

### Rebuild the original south-only archive

From SpriteMill, run Blender 4.4 with `blender -b --python-exit-code 1 -P buildings/miners/helve_miner.py -- V`. Run `py -3 -m buildings.miners.helve_animation` to pack the local GIFs and sheets under `.preview/helve-miner/`. The archived sheets use 256×256 cells, eight columns by five rows, at scale 0.5. Preserve the 10.75 screen pixel forward shift and the shadow’s additional 0.875 tile right shift.

**2026-12-29 · D accepted in Factorio. V1 motion awaiting review.** Render Blender key V then run `py -3 -m buildings.miners.helve_playtest`. The 40 frames at 20 fps stretch the original cam lift to 28 frames, then drop in four and rebound twice over eight. The pinion turns twice opposite the cam. Frame zero supplies idle. Ground shadows project the moving mesh along the rig sun. Inspect `.preview/helve-miner/cycle.gif` and `game-size.gif` and compare in Factorio. The isolated world supplies coal and chests. The ordinary placement command leaves fueling to the player.

**2026-12-29 · D accepted for in-game review.** Preserve the deeper shadows, dark leather bands and [polished edge wear](../../docs/standards/MATERIALS.md#polished-edge-wear) on both ends of the pick. The static preview uses D at ground contact with M’s matching shadow and placement. Await in-game feedback before motion work.

**2026-12-29 · D lighting and band study.** W looked too uniformly grey. Compare W with D in `.preview/helve-miner/lighting.png`. D uses approved Deep Pebble L2 leather v2 on the handle bindings over the metal arm. The local rig keeps the same sun direction with stronger direct light, reduced fill and less simulated skylight in recesses. Geometry, placement and ground shadow remain unchanged. Render with `-- D` then run the review module. Await user review before animation.

**2026-12-29 · T rejected for excessive rust.** Exclude Sheltered Iron and Field Iron. W retains the bright pick edges and approved M geometry. Rain Streaked Steel covers the rails and arm, Sand Cast Iron the rough castings, and Seam Oxidation the stationary joints with stronger weathering on the ground staples. Honed Steel highlights the cam track, roller and gear flanks. Render with `-- W` and run the review module for `rain-steel.png` and `rain-steel-scale.png`. Await still review.

**2026-12-29 · M placement accepted.** The [first texture study](../textures/field-iron.md) is retired. Preserve the M pose, shadow and placement.

**2026-12-29 · M approved for in-game review.** Installed the anchored runner at ground contact with the 10.75 pixel south shift on both layers. Check the base against the hover square in Factorio. This supersedes the instruction to keep R installed.

**2026-12-29 · Midpoint clay review only.** M sits 33° clockwise from the builder origin, 15° back from R. Use a 10.75 screen pixel south shift for both layers if selected. Judge the base against the center of the hover square. Two bent iron ground staples wrap a clipped front runner. Render with `-- M` and run the review module for `.preview/helve-miner/anchored.png`. The guide represents the nominal 2×2 selection. Keep R installed pending review.

**2026-12-29 · Second clay playtest.** The first version read well but sat too far back. Rotate G another 30° clockwise around the vertical axis (18° to 48° clockwise). Render with `-- R` and run the playtest module. Shift both layers 21.5 screen pixels south to match the stock drill’s visible lower edge at +35 pixels. Keep the original collision box. Compare the front walk line and pick visibility before committing to this pose. See `.preview/helve-miner/angle.png` for the scaled comparison.

**2026-12-29 · Geared clay selected for in-game review.** Use `/spritemill-helve-miner` in Spritemill Preview. The stock burner drill sits on the left, the clay miner on the right at ground contact. Both use the same collision box. Run `py -3 -m buildings.miners.helve_playtest` from SpriteMill to update the sprites and prepare an isolated save. Await scale and placement feedback before surfacing.

**2026-12-29 · B selected for its light supporting frame.** Keep the open triangle. The revised clay study uses a partly hidden 12-tooth drive pinion behind the arm, turning twice per revolution of the 24-tooth camshaft gear in the opposite direction. One cam revolution still gives one blow. The upstream power source remains concealed. Rebuild with `blender -b -P buildings/miners/helve_miner.py -- G` then run the review command below. See `geared.png` and `geared-scale.png`. Awaiting refined clay review.

**2026-12-29 · Brief approved for clay.** A, B and C await selection. B carries the cam bearing partway up the left leg so the crown can rise above the arm. The initial tip stopped 0.07 tile above ground. Extending the taper to the floor gives about 0.45 tile of lift. Checked the rigid arm and tool against the fixed frame at 65 phases, excluding the mating pivot faces. The earlier feasibility estimate below predates the model.

Rebuild from SpriteMill with `blender -b -P buildings/miners/helve_miner.py` then `py -3 -m buildings.miners.helve_review`. See `.preview/helve-miner/studies.png` and `scale.png`. The stock comparison uses a local south-facing frame. In-game placement and animation review are still ahead.

**2026-12-29 · Tier progression.** Build only V1 in this run. It sets the starting point for a possible three to five tiers of the same miner. Keep the rocking arm and pickaxe recognizable across the series. Each later tier should strike a little faster, add useful mechanisms and show finer construction and brighter metal.

For V1, let the slow windup occupy most of the cycle so each blow feels deliberate. Keep the drive simple and exposed where it explains the stroke. Use dull, weathered iron with shine confined to worn contact surfaces. Save extra doodads and polished finishes for upgrades.

**2026-12-29 · Reference correction.** Use the two supplied game-art images for the tool. Take the silhouette from the first and the head shape, wear and wrapped joint from the second. A visible through-bolt is proposed for the metal arm.

**2026-12-29 · Initial direction.** The user wants an early-game iron mining machine based on the [approved helve impact hammer](../../examples/doodads/helve-saddle.gif). Replace the hammer with a pickaxe striking the ground. Start with weathered iron and allow later finish changes. The following construction and dimensions are proposed.

## The picture

A low saddle on the left carries a long iron arm. A curved pick hangs from its free end over exposed ore on the right. The arm rises slowly, pauses at the crest and snaps down. The point bites the ground and kicks back twice.

The arm doubles as the handle. Give the pick a long, curved piercing point below the beam and a shorter, broader axe blade above it. Show the curve in profile. Avoid a hammer block with a spike underneath. Remove the anvil and floor beneath the stroke. Leave daylight under the raised point and visible ore around it at rest.

## Construction

- **Era and recipe** — First mechanized mining. Assume iron plates and iron gear wheels. Folded cheeks brace the pivot on two splayed feet. A concealed gear drive behind the left bearing turns the overhead cam. Power source, recipe counts and output routing remain open.
- **Footprint** — Try 2×2 tiles facing south beside the stock burner mining drill. At 64 screen pixels across, reserve the right third for the pick. Keep the near foot clear of the strike and the solid body within the walk line. Start at 50° and preserve proportions through export.
- **Parts** — Retain the [D4 hammer’s](../doodads/pneumatic-impact-hammer.md) two-sided pivot, cam, roller follower and spring. Fit the new head rigidly to the arm. Preserve the approved hammer as a separate design.
- **Finish** — Dark grey iron with irregular reddish rust around the feet, seams and bolt seats. Leave the tip and roller track rubbed bright. Separate frame, arm and contact finishes so cleaner iron can use the same geometry. After clay approval, test a new weathered swatch against approved Sand Cast Iron. The [catalog](../../textures/catalog.csv) rejects Rust and Cast Oxide.

## Pickaxe references

### Sources

Both images were supplied by the user for visual study only. Keep them out of the sprite export.

**1. [Held pickaxe](references/helve-miner/silhouette.png) · Silhouette**

![Simple pickaxe held diagonally](references/helve-miner/silhouette.png)

The slender handle and uninterrupted arc make the tool recognizable with very little shading. Keep that clear outline in clay. The second image guides the surface detail.

**2. [Weathered pickaxe](references/helve-miner/head-detail.jpg) · Primary head and joint reference**

![Weathered pickaxe with a tapered point, wider cutting end and wrapped joint](references/helve-miner/head-detail.jpg)

### Design observations

Follow the long taper on the left of the second image down to the ground-facing point. Turn the wider right end upward and give it a distinct bevel so the two ends read differently even in grey. Carry the warm, uneven oxidation across the cheeks. Let the working point show the most exposed iron, with a narrower glint along the axe edge.

### Opportunities

Translate the crossed wrapping into a raised iron collar with an overlapping lip around the arm end. Try one through-bolt with its head facing the camera, seated through the collar and arm. The collar should read at normal zoom even if the bolt is visible only up close. Keep both clear of the blade profiles.

## Motion feasibility

Start V1 with the [existing swing](../../doodads/helve.py) at 32 frames and 20 fps, one blow every 1.6 seconds. Treat this as a first timing test. If the cadence feels too quick at game scale, lengthen the windup while keeping the drop sharp. Release at frame 0, land at 4, rebound through 8 and 10, settle until 12 and lift through the wrap to 0. The cam presses the tail roller to raise the head against spring pressure. Shaft and cam turn together. Saddle and bearings stay fixed. The collar, bolt and wear marks follow the head.

With the tip 1.1 tiles forward and 0.45 below the pivot at contact, a 26° lift raises it 0.53 tile (about 11 screen pixels vertically at 50°). Allow 0.09 tile extra horizontal sweep plus head thickness. The timing closes at full lift. Verify spring fit, blade clearance and visibility in clay. The terrain supplies the ore throughout, with no loose ore to reset.

## Three clay directions for V1

These are competing designs for the same starter miner. The low saddle described above is Study A. For B and C, change how the frame carries the pivot and overhead cam. Keep the same iron budget in spirit, with no extra powered mechanisms. Use the same pick head, stroke, footprint, camera and scale so the construction is what distinguishes them.

### A · Sled-mounted trip hammer

**Inspiration:** A blacksmith’s trip hammer mounted on the runners of a portable mine winch. This is the closest relative of the approved helve.

Run two low iron skids from left to right, splaying apart like a fork around the strike area. Cut the nearer skid short to reveal the tip. Nest the pivot between squat rounded cheeks and carry the cam on a short upright over the tail. From the game camera, the eye should follow one long, nearly horizontal line from the low cluster of machinery on the left to the hooked pick on the right.

**What to judge:** Does the exposed arm make the slow stroke easy to follow? Check that the spring, cam and pivot remain distinguishable in the low cluster. This is the strongest starting point if V1 should look easy to assemble and repair.

### B · Mine headframe

**Inspiration:** The splayed legs and open triangular bays of a mine shaft headframe. Borrow the outline and use the existing cam in the position a winding wheel would occupy.

Plant two narrow legs wide apart on the left half of the footprint. Bring them together high above the arm’s tail, with the round end of the camshaft visible at the peak. Seat the pivot lower on the right leg and support it from behind. Leave a generous triangular opening between the legs. The arm reaches out past the slope like a long beak. Keep the upper structure thin so the pick still commands attention.

**What to judge:** Can the player see the triangle of daylight and the descending pick at the same time? Watch for the near leg hiding the follower. This is the most upright, skeletal option.

### C · Arched forge press

**Inspiration:** An old C-frame workshop press with a heavy curved back and an open throat.

Start with a broad heel at the rear left. Sweep one thick, tapered iron rib up and forward over the tail to support the cam. Seat the paired pivot cheeks low on the heel. Let the arm emerge through the open side of the C, with the spring visible in the hollow beneath the overhang. Leave the entire front right corner open to the ground. Give the rib one plain recessed face so it feels like a rough iron casting.

**What to judge:** Does the curved back frame the moving arm like a jaw, or swallow it from above? This is the most compact and heavy-looking option. Keep the casting plain enough for a starter machine.

## Review sequence

After brief approval, show all three in neutral clay with a parts key, first at the same raised pose and then at ground contact. Compare them at 64 pixels across beside the burner drill, with enlarged views for the joints. Check the moving assembly against each support through the full sweep. Refine the selected construction and review it in Factorio before surfacing. Review the textured still before animation. Check shadow registration and playback at both zoom levels.

## Original request

> I want to make a new sprite in the, or a new machine in the Factorio tools sprite mill repo. So pull up the repo instructions there and what I want to make is a mining machine for the early game. So it's going to be made out of iron, but we probably want that to be slightly extensible. Let's just do like a rusty or weathered iron for now. And I want it to be similar to the helve impact hammer. But instead of a hammer, we're going to replace it with a pickaxe. It's just going to be picking on the ground. So get that brief ready and I'll review
