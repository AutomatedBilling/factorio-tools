# Helve assembler · 2×2

## Final decision · 2026-12-26

The user selected the 2×2 V2 machine in Factorio. Keep the one-tile filename for existing links and the 1×1 variant for comparison. The original request and study notes below are historical. [Game proportions](../../examples/machines/helve-assembler.gif) · [Original full render](../../examples/machines/helve-v2-original.gif).

B1 supplied the helve hammer. H1d supplied the clipped casting, angled recessed gear and four replaceable skid bars. Their burnished tops suggest dies sliding across them. Retain the oxidized roller supports, moving roller wear and turning bevel shaft with its marked end bolt. The fixed bearing housing stays dark. The exposed cam and recessed gear share the animation clock. Their internal transmission is implied.

### Reproduce the preview

1. From Spritemill run `blender -b --factory-startup -P buildings/helve/helve_mill.py -- work still`, then `py -3 buildings/helve/helve_export.py`. This produces the original V2 review files in `.preview/one-tile/v2/`.
2. With the sibling preview mod installed, run `py -3 buildings/helve/helve_sizes.py` for the adjusted idle and working sheets. Use the tall sheets for the approved proportions. The earlier ZIP uses the original projection.
3. Restart Factorio. Run `/spritemill-helve` for the working 2×2 or `/spritemill-helve compare` for the chest and both mills. The command supplies 100 iron plates. One gear takes 2.4 seconds. The fixed recipe and free power are preview settings.
4. Preserve the accepted GIFs when experimenting. The game GIF uses the 48 frames of working-tall.png in row order at 192×272 on a neutral background, with a 50 ms delay per frame. The ground shadow remains separate.

The sprite milestone is complete. Ground shadow correction, production recipe filtering, power, cost, unlocks and production mod integration remain open.

## In-game footprint comparison

V2 looked too short and high beside an iron chest. Run buildings/helve/helve_sizes.py for the preview atlas. Both sizes share the same frames with a 272/192 vertical projection adjustment. The base spans 63 of 64 pixels per tile and sits 28 pixels below tile center at its front. Use /spritemill-helve compare to compare 1x1 and 2x2 against an iron chest. Footprints and crafting tested in 2.1.28. The later 2×2 decision supersedes this comparison.

## V2 · Texture and motion review

Use the same Blender and export commands below. Active output is now `.preview/one-tile/v2/`. V1 renders remain in finished/. Check drive-detail.gif for the object-space wear pattern on the honed rollers and the rotating output bolt with its index mark. The shaft follows the bevel output, the housing stays fixed. Oxidation is localized to the supporting castings. Hammer and gear finishes retained.

## 2026-12-26 · H1d grayscale approved

User requested texturing and animation together. First textured still and motion review pending. Run Blender 4.4 with `-b --factory-startup --python-exit-code 1 -P buildings/helve/helve_mill.py -- work still`, then `py -3 buildings/helve/helve_export.py`. Outputs live in `.preview/one-tile/finished/`. Sand cast frame, weathered deck, burnished rollers and skid bars. 48 poses at 20 fps, one fixed ground shadow. The cam, rollers and buried spur share a clock with no modeled internal transmission. Check placement and playback in Factorio before release.

## 2026-12-26 · H1d longer slot

H1d keeps the H1c wheel and extends the pocket to 0.280 tile (+29%) to fill the remaining space within the deck bevel. Axle height 0.0528 exposes 20% of the diameter above the deck. Render with `blender -b --factory-startup -P buildings/helve/helve_mill.py -- H1d`.

## 2026-12-26 · H1c recessed gear review

Skid bar purpose accepted. Keep their tops burnished for the material pass. H1c retains H1b alignment, with a 0.217 tile slot, 0.097 radius, 20 teeth and axle height 0.036. Only 0.022 tile clears the deck. The wheel extends below grade and is clipped at the foundation plane for rendering. Run `blender -b --factory-startup -P buildings/helve/helve_mill.py -- H1c`.

## 2026-12-26 · H1 clipped casting selected

H1b turns the entire pocket 45 degrees parallel to the hammer and seats it between the front-left bolt and hammer bed. Render with `blender -b --factory-startup -P buildings/helve/helve_mill.py -- H1b`. Keep H1 as the prior study. Proposed use for the four raised strips is replaceable skid bars for sliding heavy dies onto the deck during tooling changes. Give the tops a bright burnished iron finish with darker flanks at the material stage. Awaiting grayscale review.

## 2026-12-26 · Helve hammer selected

B1 selected. Keep the hammer, move its bed inboard, shorten and slope the chute toward the anvil, bolt the roller uprights and expose the top third of a recessed gear at front left. H1 uses a clipped layered casting, H2 rails and bolted covers, H3 an octagonal deck with round lugs. No animation yet. The recessed gear and cam still need a drive connection and a swept clearance check.

Run `blender -b --factory-startup -P buildings/helve/helve_mill.py -- H1 H2 H3` then `py -3 buildings/helve/helve_review.py`. Compare `.preview/one-tile/foundations.png`.

## 2026-12-26 · Low feed mill selected for revision

B selected, A set aside, C weakest. Keep the square foot aligned to the grid and turn the mill 45 degrees toward its gear side. Show the front tool moving vertically in eventual animation. Compare the helve hammer (B1), spring piston (B2) and vertical Scotch yoke (B3) using the workshop parts. Each replaces the earlier feed shoe and crank. All three have a lower roll bevel takeoff. B1 still needs a connection from that shaft to the cam. B2 and B3 use belt drives. Check all swept clearances, drive timing, stock transfer and adjacent tile placement before production.

Run `blender -b --factory-startup -P buildings/studies/low_feed.py -- B1 B2 B3` and `py -3 buildings/studies/low_feed_review.py`. Review `.preview/one-tile/low-feed.png`. Awaiting grayscale choice.

## 2026-12-26 · Initial comparison

Brief approved for modeling. Run `blender -b --factory-startup -P buildings/studies/one_tile.py -- A B C` then `py -3 buildings/studies/one_tile_review.py` for the comparison in `.preview/one-tile/`. B uses the inline crank at 15.5% scale. Check neighboring placements before production. No finish or animation approved.

## 2026-12-26 · Revised brief

Review direction · Use Durston mini mills as the primary reference and reuse workshop mechanisms. These studies supersede the earlier press and closing-jaw proposals.

An early-game alternative to the 3×3 assembler. Give it one work station on a 1×1 base. The player should see a tool poised over a part, even when the machine is idle. Industrial Revolution inspired the gameplay role. Design the hardware from scratch.

Proposed recipe rule for the first pass is exactly one item ingredient type and one item product type. Count types, regardless of stack size. Two iron plates into one gear and one copper plate into two cables both qualify. A second ingredient or a byproduct rules a recipe out. Start with assembly recipes only, leaving fluids and smelting out. Power, speed, unlock and exact build cost remain open.

Proposed construction uses iron plates and gears, with bronze as an alternative if available at that tier. Give all three a low bolted foot, a shallow front work tray and a socket for interchangeable tooling. Keep the tray clear so the machine can plausibly make different parts. Later surfaces include rough cast iron on the frame, rolled plate on the tray, smooth iron on working faces and optional bronze bushings. No finishes in the first pass.

## Three grayscale studies

### A · Arch mill

Start here for the clearest Durston silhouette. Two heavy cast cheeks rise from a common foot. A broad adjustment wheel crowns the bridge. Leave the front open around two smooth stacked rolls and a short feed lip. Mount the approved 1:1 spur pair on the roll shafts outside one cheek. Keep the wheel low enough that it leaves the upper roll visible. This is the simplest test of how much machinery one tile can carry.

### B · Low feed mill

Spread the frame low and wide. Set the upper roll slightly behind the lower one and omit the crown wheel. Keep the same spur drive on one side. On the other, take motion from the lower shaft through the compact inline slider crank. Its ram pushes a short feed shoe along the tray toward the rolls. Show the shoe partway forward with a visible length of empty tray ahead. This is the main test of both doodads working together. Check that the shoe stops short of the nip and that both side drives fit between neighboring machines.

### C · Upright forming mill

Keep the mill’s paired cast supports and round bearing bosses. Turn the working gap upright between two vertical forming rolls. A flat 1:1 spur pair across the top couples the spindles. Leave the leading edges of both rolls exposed below the gears and taper the tray into the gap. Compare the overhead gears with the edge-on gears in A. Drop the top wheel here so the two gear faces own the silhouette.

## Reusing the workshop parts

Use the [workshop mounting instructions](../../doodads/README.md) and pose the original assemblies in the host with one clay material. Keep the working joints even for stills.

- [Gear pair](../../doodads/gears.py) in A, B and C. Use `gear_pair` in coplanar mode with equal tooth counts (at least 12 each). Each pitch radius is half the distance between roll axes. Mount through `mount` and align both hubs with the bearing centers. The rolls turn inward at the tray.
- [Slider crank](../../doodads/slider_crank.py) in B. Start with `slider_crank(0.35, 1.06)`. The rod alone exceeds one tile and the native stroke is 0.70 tile. Test a uniformly scaled assembly including its supports, travel and sockets. Align its crank axis with the lower roll, secure the foot to the bed and attach the shoe to the ram’s `output`. Check the full travel envelope before detailing. If it crowds the rolls, show the same view without the feeder for comparison and record the fit problem.

## Real-world references

### Sources

- [Durston mini rolling mills](https://durston.com/products/tools/rolling-mills/manual-rolling-mills/), the primary reference for the compact cast frame, paired rolls, bearings and adjustment wheel.
- [SCHMIDT ram guidance](https://www.schmidtpresses.com/resources/schmidt-on-line-video-library/ideal-press-ram-design/), a secondary reference for keeping B’s feed shoe aligned.

### Design observations

The frame wraps tightly around the roll ends while the working faces remain exposed. Preserve that proportion and the contrast between round stock and thick cast supports. Omit the long hand crank and calibration marks. Let the feed tray show where work enters.

### Opportunities

A tests the familiar mill profile, B makes the feed stroke visible and C brings the transmission into the camera’s view. Compare them at one tile before deciding how much exposed gearing to keep.

## Review plan

1. Script three standalone Blender stills in one gray clay material. Use the calibrated south view at 31° and the chest profile as a one-tile placement check. Keep the hard rightward shadow separate. Save drafts under `.preview/`.
2. Show each close up and side by side at 64 and 32 px per tile with identical scale and lighting. Label the working parts. Check a row on adjacent tiles for overlap. Judge the gap, tool and silhouette before adding detail.
3. Inspect the drive connections and clearance at both extremes and mid-travel using still poses. Avoid floating pins, unsupported shafts, boxy placeholders and decorative gears with no job. Drop any detail that hides the work at game size.
4. Stop for grayscale review. After selection, finish the chosen static sprite and compare in game. Animation waits for still approval.

## Original request

> All right, I'm working on factorial mods and I've been kind of building out the sprite mill in this repo to have a bit more doodads, extra flavor for future buildings. But I haven't really made as many buildings as I think we should have. So I'd like to take this session to create an actual building that we can use in the game. And my idea for this building, I'm going to start out small, hopefully. And the idea is a one by one assembler device. So this will be an early game assembler that's made out of either like bronze or iron, a cheaper material. So it shouldn't be too complicated. And the idea for a one by one assembler, I am kind of stealing it from the Industrial Revolution mod, but we're just going to remake it as our own. So the one by one assembler, it will be essentially very similar to the three by three assembler, except it will have more limited recipes. It'll be limited to only the recipes that accept one input. So like just iron or just copper and just produce one output, which is I think pretty common for most assemblers. But that is my thought process. So I'd like you to review the process from this repo and make a brief where we plan to make three grayscale variations of this. And I think that should be good. Let me know if you have any questions
