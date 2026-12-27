# Doodad Workshop ideas

Use these mechanisms inside larger machines. Judge changes by what they add to the finished Factorio sprite. See the [Workshop README](README.md) for preview and mounting instructions.

## Future study | Pipe engine

Route pipe runs around a machine through a sequence of 90-degree elbows. Try a visible return loop, supported bends and couplings where runs meet a housing. Use the Mint manifold as one reference and a boiler as a possible second host. Keep access to the working parts clear. Idea only, no build started.

## Ready to reuse

- **[Gear pairs](gears.py)** - Use spur gears on parallel shafts or bevel gears to turn a corner. [Sizing and frame budgets](README.md#reuse-a-gear-pair)
- **[Helve impact hammer](helve.py)** — Use `helve-saddle` for a slow cam lift, spring-driven blow and short rebound. [Approved loop](../examples/doodads/helve-saddle.gif)
- **[Slider crank](slider_crank.py)** — Both designs are textured and animated. Use `slider-inline` for a general-purpose drive with a burnished round ram and four anchors per pedestal. Use `slider-bed` for a low, rail-mounted drive with a spoked wheel and square ram, or to try new materials.
- **[Spring piston](piston.py)** — The accepted finish uses medium seam oxidation on the fixed supports and clean steel on the moving parts. The [compression spring](springs.py) can also be used separately.
- **[Scotch yoke](examples.py)** — Use `yoke` for a compact reciprocating slide.
- **[Geneva station table](../briefs/doodads/geneva-drive.md)** — Keep `geneva-table` for intermittent indexing. The wheel advances one position and holds still between steps, useful for assembly tables and part feeders.

## Deferred slider-crank improvements

Wait until a host machine needs one of these. The existing `slider_crank(r, length)` already handles changes in reach and stroke. Three inline trials passed 363 clearance checks each. Increasing rod length from 1.06 to 2.00 tiles at radius 0.35 kept the stroke at 0.70 tiles. Increasing the radius to 0.60 then extended the stroke to 1.20 tiles.

- **Independent thickness controls.** Let a heavy press use a thicker connecting rod, larger journals or a wider ram without changing its reach or stroke. Size the matching eyes and guide bore to fit. Keep today's dimensions as defaults and check clearance through a full turn.
- **Flexible mounting.** Let a machine housing support the drive directly. Allow callers to omit the pedestals, shoes and anchor bolts while retaining the bearing, guide and moving linkage. Verify that the axle and ram stay aligned when mounted to the host.

## Revisit from the briefs

The existing studies below need fresh designs. Review each brief before rebuilding and get approval on untextured gray stills before investing in finishes or animation.

- **[Centrifugal governor](../briefs/doodads/centrifugal-governor.md)** — Show engine speed through two hinged weights swinging outward and lifting a sliding collar. Let them settle inward as the shaft slows.
- **[Industrial bellows](../briefs/doodads/industrial-bellows.md)** — Squeeze a pleated leather chamber between iron plates. Close the folds in sequence without stretching the leather grain.

## Future mechanism

**Chain and sprocket drive.** Connect two differently sized sprockets with individual iron links. Try a spring-loaded idler for tension. Let tooth counts determine the speed ratio and follow one link through a full circuit to check for stretching, tooth slip or a jump at the loop seam. Potential uses include miners, conveyors and crawler vehicles.
