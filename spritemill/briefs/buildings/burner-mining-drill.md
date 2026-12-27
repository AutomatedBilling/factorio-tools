# Burner mining drill — the first machine that digs for you

**Static Auger approved, including the revised chute.** Keep the screw exposed, firebox on the left and crank wheel on the right. The south-facing working cycle is also accepted. The original blockout directions below are historical; additional facings have not been requested.

## The picture

Build the first machine the player could put together after landing. Yesterday they were swinging a pick. Today an iron contraption is doing it for them. It looks heavy enough to shake itself apart, and you can see exactly where the builder added a brace to stop that happening.

At a glance, show **iron biting into the ground**. A moment later the eye should find the crank that drives it, the little coal fire that keeps it turning, and the lip where the ore comes out. Leave daylight between the moving parts. The player should be able to imagine the next half-turn from a still picture.

This is the vanilla `burner-mining-drill` role. It burns fuel and delivers **raw ore** to an adjacent tile. No smelting, molten metal, pour spout or glowing ore. The recipe is three iron plates, three iron gear wheels and one stone furnace. Hide the stone lining inside the firebox. Every visible structural part is iron.

## Your creative freedom

The descriptions below communicate design intent, not an exhaustive construction manual. Study historical mining equipment, primitive steam engines, blacksmithing and early mechanical contraptions. Look at how force traveled through them and how the materials aged.

Invent the tools you need: helical flights, forged brackets, riveted joints, gears, chipped teeth, grease in recesses or localized wear. Research techniques and source lightweight, permissively licensed textures under the [workshop rules](../../AGENTS.md#creative-and-technical-autonomy). Add details the brief missed when they make the mechanism more convincing.

The existing models are examples of what Spritemill has done, not a benchmark for what it should be capable of doing. Surprise us with the construction and character while respecting the era, materials, game camera and gameplay purpose.

## Build it like a first attempt that worked

- Plant two battered iron runners or broad feet on either side of an open dig site. Carry the load from the tool through bearings and braces to those feet. Leave a patch of ground visible under the mechanism. No solid plinth, painted dirt or permanent ore patch.
- Put the drive off to one side. Show a short piston rod meeting an off-center crank pin, then the gear or linkage that actually moves the tool. Use a few coarse teeth and a thick hub. A wheel needs an axle, an axle needs support, and each brace should resist a force. Let the far side be simpler.
- Tuck a squat, riveted firebox behind the drive. Give it a real recessed coal door, a sliver of ember light under the grate, and a short, hollow, soot-black exhaust. Keep the hot accent smaller than the crank hub. Cover the fire with a thumb and the machine must still read as a miner.
- Make the discharge a short, folded iron trough with a polished floor and a chipped lip. Aim it toward the receiving tile. The chute and tool must be visibly distinct. Keep the path between them clear of axles and feet.
- Make it a jumble **with a reason**: two straps of different widths, a crooked gusset bridging a bad fit, a hammer-flattened pin end. Pick a few big irregularities. Keep shafts straight, gears in mesh and bearing pairs aligned. No random scrap scatter.

## Three different ways to break rock

**Auger — a steep triangle.** Two unequal legs lean together over a fat vertical screw. A pair of coarse bevel gears turns the drive through 90° into the spindle. Leave the near side open so a broad helical flight catches a silver crescent of light as it disappears into the ground. The flight lifts fragments to a low collar that spills into the trough. Put the drive wheel low on one hip. The screw, not the derrick, is the hero.

**Walking beam — a long crooked diagonal.** A short, stout pivot post carries a beam like a blacksmith's hammer. At one end a crank and connecting rod pull down; at the other a heavy guided chisel lifts just clear of the ground. Freeze it a breath before the downstroke. Show the bright flat of the chisel against the gap below it. A small linked scraper sweeps broken rock onto the discharge tray. Keep the triangle of air under the beam open; don't fill it with pipes.

**Bite wheel — a low, broken circle.** Sling a broad, slow wheel between two stubby cheek plates. Turn its axle toward the camera enough to see through the spokes and still catch the depth of the scoops. Give it a handful of thick, replaceable iron teeth. One bites below grade, one emerges bright from abrasion, one tips toward the catch tray. Drive the exposed rim with a small pinion. Keep the top arc clear of the firebox. The scoops and contact with the ground must distinguish it from a flywheel.

## Surfaces and light

Use three big values: charcoal-black forge scale on the frame, warmer mid-grey hammered iron on the working masses, and narrow bright silver where metal rubs metal. Put wear on the cutting edge, gear flanks, bearing journals and chute floor. Leave sheltered recesses dark. Give the plates slight waviness and broad hammer flats, not a uniform noise coat. Soot collects above the coal door and inside the exhaust. No orange rust wash, painted trim, polished steel housing, cables, gauges or electric motor.

Before blockouts, review `textures/materials.py`. Reuse soot. Make swatches for blackened forged iron, hammered iron and polished contact wear where the library falls short. Test a vertical plate and a curved part at sprite size. The difference must survive downsampling without relying on a different tint. Use world-scale texture and modeled wear faces; do not paint the exported PNG.

## The review shot

- Use the Spritemill Blender rig, one render at a time. Same camera, light, scale, facing and ground line for all three. Start with the output facing south, toward the camera. Keep moving assemblies separate and give them real pivots, but do not animate.
- Respect the 2×2 selection footprint and the stock collision box (±0.7 tile on both axes). Compare the feet against the stock **drill**, not a furnace. The stock north-facing output vector is `(-0.35, -1.3)` tiles; rotate it with the machine, accounting for mirroring. Keep solid feet inside the walk line; only the thin chute lip should project toward the receiving tile.
- Render transparent RGBA at 64 PNG pixels per tile, `scale = 0.5`, with a separate hard rightward shadow. Use local stock art only for comparison. Do not trace the stock silhouette.
- Show the three candidates beside the stock drill at normal play size first (a 2×2 footprint is 64×64 screen pixels), then enlarged for inspection. The first read should be **screw, hammer, wheel** even in silhouette. If all three look like a furnace with machinery on top, go back to the large shapes.

Stop for a choice before detailing a winner. Static acceptance comes before additional facings or animation.
