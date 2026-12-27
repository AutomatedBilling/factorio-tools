# Industrial enchanting table

## 2026-12-27 | Bellows correction

The Mint uses the approved square bellows with fixed cross-sections. Rebuilt the gallery loop and preview mod color and shadow passes with the existing camera, drive timing and light pulse.

## 2026-12-26 | Approved and archived

[The Mint](../../examples/index.html#mint) is approved in its corrected V3 form. [Current loop](../../examples/machines/mint.gif) at 530 by 456 pixels, 40 frames at 20 fps. Use 50 degrees, stone-limestone and stone-basalt v2 at 2.4 repeats per tile, R3 folds and no fixed screen grain. The preview command remains /spritemill-altar. This completes the art study. Gameplay recipes and progression remain outside scope.

## 2026-12-26 | Brief accepted, clay silhouettes for review

**2026-12-26 | Scope correction.** Iron plate to enchanted iron plate is one possible recipe. Leave items and handling equipment out of the model. Only the square bellows and its drive move. The stationary altar pulses with light.

Early game, 3 x 3 tiles. Follow the arm through the collapsing folds to the fixed pipes and the glow in the stone.

Proposed construction ingredients are stone, iron plates, gears, iron pipe and a square bellows assembly. Treat the bellows as a component for art purposes. Assume a concealed drive below the bed. Power, crafting costs and any gameplay supply of essence remain open. Pipes are internal.

## 2026-12-26 | Bellows export correction

Keep V3 geometry, glow and shading. The final pixel grain repeated at fixed coordinates across all 40 frames. Disable it on the Mint sprite and square bellows export. The Mint review GIF uses one palette without dithering. The enlarged comparison in .preview/altar/mint-working/bellows-comparison.gif uses the installed atlas before and after the correction. The original screen grain added -7 through +8 levels. All 25,520 red channel samples in the corrected fold region match the downsampled Blender frames with just the contrast curve. Preview command unchanged.

## 2026-12-26 | Mint V3 for review

The V2 glow and two-second timing stay unchanged. Remove the solid rust rings around fasteners. Use a noisy smooth falloff on the underlying plates and reduce oxidation on the pipe and stone. Inside the Scotch yoke use two honed steel sliding faces within the existing iron guides. Preserve the 0.117 tile slot and 0.100 tile pin. V2 review media have the v2- prefix. The placement command remains /spritemill-altar.

## 2026-12-26 | Mint V2 for review

Local stone mapping increases from 0.8 to 2.4 repeats per tile on both surfaces. Shared catalog finishes stay unchanged. The star sits 0.044 tiles below the slab instead of 0.018, with a wider channel for visibility at 50 degrees. The front-facing pin has a retaining flange, stepped knob and lock screw. Oxide around fasteners, dirty edge runoff and a central return manifold address the clean finish and empty front opening. Keep the two-second animation and placement command from V1. Original review media use the v1- prefix in .preview/altar/mint-working.

## 2026-12-26 | Mint selected, first working review

User chose the 50 degree Mint for the broadside bellows and requested texture and animation together. C is set aside. No final finish approval yet. The working study pairs pale limestone (local value 0.49 for amber contrast) and porous basalt with weathered pipe, cast iron, honed hardware and the R3 square bellows. Both stone finishes remain experimental. A rotating pin slides in the vertical yoke, driving a 0.5214 tile stroke. Forty frames cover two seconds. Amber emission runs from outer channel to center. No workpieces.

Run Blender 4.4 -b --factory-startup --python-exit-code 1 -P buildings/enchanting/mint.py from SpriteMill, then python -m buildings.enchanting.pack. On a clean setup also generate clay and install the legacy prototypes as below. Restart Factorio and use /spritemill-altar. The row is Assembler 1, idle Mint, working Mint. The preview clock has no inputs or products. tests/check_altar.py checks placement, recipe cycles and captures tick 60 (compressed) and 120 (open) at both zooms under .preview/altar/mint-working. The preview uses animation_speed 2/3 calibrated in Factorio 2.1.28. Gameplay, night lighting and final approval remain open.

## 2026-12-26 | Camera revision

B Dial rejected for bellows placement. Retain C Drawbridge for the beam motion despite its side pump. A Mint remains in review. Original 31 degree chest camera compressed both tabletops. A and C now use 50 degrees above ground for color and shadow with unchanged sprite proportions. Factorio placement and two zoom captures passed. Await visual review. Dial stays registered for existing saves only.

## Initial clay review

Brief approved with the simplified animation. A shows the pump broadside. B uses a six-point seal on the low drum. C exposes twin pipes on the buttresses. These are static massing studies. Refine mechanical connections, clearance and glyph details after selection. Motion remains untested.

Run Blender 4.4 in background with -P buildings/enchanting/clay.py from SpriteMill, then python -m buildings.enchanting.review. The local .preview/altar folder holds mint.png, dial.png, bridge.png and comparison.png. Keep the stock comparison local.

## Shared parts and surfaces

- Bed. Low stone feet with iron straps at the walk line. Keep moving hardware inside the footprint.
- Table. Broad flat stone with clipped or worn edges. Trial pale limestone on top and porous basalt below. Veined marble is the alternate top on identical geometry. All three are experimental. Exclude rejected ashlar, sandstone, slate and granite.
- Seal. Recess a broad ring, star and three forked glyphs into the flat stone. Dark gray at rest. A separate amber emission layer starts at the pipe sockets on the altar, traces the ring and peaks at the center. Keep pipes unlit.

- Pump. Reuse the [approved square bellows](../../doodads/plain_bellows.py) with R3 folds, fixed nozzle and guided moving end. Fit the host arm to the center of the moving face. No retired powered hinge or rejected industrial pump.
- Manifold. A fork at the fixed nozzle feeds two iron pipes that hug opposite edges and terminate in bolted sockets. Keep the front face open.
- Wear. Scuff the working edge and wrench flats, chip exposed corners and darken the joints. Keep broad faces quiet.

## Three clay directions

### A. The mint

A clipped square slab stands on two squat piers. An eight-point star fills the center between two heavy iron corner straps. Behind it a horizontal bellows squeezes left. A crank pin runs in a vertical slot on a guided arm at the right end. The forked outlet wraps both rear corners. This option exposes the most uninterrupted stone.

### B. The dial

A fixed round stone drum sits in a square iron cradle. Three radial inlays link a central star to concentric rings with a crescent of glyphs along the front. A left-side pump runs front to back. A cam rocks a short elbow lever against the sliding end shoe, with a spring return. Pipes follow the drum rim. The glow travels inward while every ring stays fixed.

### C. The drawbridge

Two tapered basalt cheeks frame a long fixed tongue of pale stone pointing toward the player. A five-point star near the front connects to twin channels along the raised sides. A right-side square bellows and long pinned walking beam balance the narrow bed. A slotted link takes up the beam's arc at the guided pump shoe. Route pipes beneath the side lips.

## Motion feasibility

Propose 40 frames at 20 fps per pump cycle, independent of recipe timing. Start open and dark. Light the socket inlays at frame 14 and peak at the star at full compression on frame 20. Fade to dark by 34 as the chamber reopens. Sample frames 0 through 39 so frame 40 returns to the initial pose without a duplicated hold. Idle is frame 0.

Use the approved cosine stroke and signed pressure for A. Match B and C to follower travel. One drive turn returns pins and wear marks. At .8 uniform scale the .66 tile stroke becomes .528 tiles, about 17 screen pixels. A needs a .264 tile crank radius. Keep the swept arm clear of the fixed manifold and seal. At 32 px per tile target a 38-44 px seal and at least 2 px major cuts. Verify arm clearances, fold extremes, glow readability and loop wrap during construction and animation review.

## Real-world references

### Sources

- [National Park Service, Saugus Iron Works excavation](https://www.nps.gov/sair/learn/historyculture/upload/11Chapter10-508x-2.pdf#page=5) documents the cams, shoe and nozzle of a furnace bellows.

### Design observations

Keep the pump shoe broad and the nozzle stationary. Give the arm a clear silhouette against the foundation.

### Opportunities

Time the central flash to maximum compression so the pump visibly powers the altar. References inform construction only.

## Review path

After brief approval, render three individual neutral clay silhouettes on the game rig with a stock assembling machine 1 for scale. Refine the selected clay construction and parts key. Review in Factorio beside the assembler before finishes. Compare stone choices on the same accepted form, then review idle and lit stills before animation. Test the approved loop at normal zoom and close up, then archive and review.

## Original request

A scuffed early-game 3 x 3 industrial enchanting table to showcase new stone finishes. Mostly flat geometric stone, inset stars, circles, rings and glyphs, dark gray idle and luminous in operation. Metal pipes and a mechanically driven square bellows pump magical essence into the table while metal plates pass across it, one enchantment per beat. Present three directions under the building protocol.

## Enchanting table clay comparison

After rendering the three studies, run python -m buildings.enchanting.install to update Spritemill Preview. Restart Factorio and use /spritemill-altar on open ground. The row spans 13x3 tiles four tiles south of the player, in the order Assembler 1, idle Mint and working Mint. Mine to remove. Run python tests/check_altar.py for disposable-world placement checks and two zoom levels under .preview/altar.
