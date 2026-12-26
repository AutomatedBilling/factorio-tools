# Doodad Workshop ideas

Use these mechanisms inside larger machines. Judge changes by what they add to the finished Factorio sprite. See the [Workshop README](README.md) for preview and mounting instructions.

## Ready to reuse

- **[Slider crank](slider_crank.py)** — Both designs are textured and animated. Use `slider-inline` for a general-purpose drive with a burnished round ram and four anchors per pedestal. Use `slider-bed` for a low, rail-mounted drive with a spoked wheel and square ram, or to try new materials.
- **[Spring piston](piston.py)** — The accepted finish uses medium seam oxidation on the fixed supports and clean steel on the moving parts. The [compression spring](springs.py) can also be used separately.
- **[Scotch yoke](examples.py)** — Use `yoke` for a compact reciprocating slide.
- **[Geneva station table](../briefs/geneva-drive.md)** — Keep `geneva-table` for intermittent indexing. The wheel advances one position and holds still between steps, useful for assembly tables and part feeders.

## Deferred slider-crank improvements

Wait until a host machine needs one of these. The existing `slider_crank(r, length)` already handles changes in reach and stroke. Three inline trials passed 363 clearance checks each. Increasing rod length from 1.06 to 2.00 tiles at radius 0.35 kept the stroke at 0.70 tiles. Increasing the radius to 0.60 then extended the stroke to 1.20 tiles.

- **Independent thickness controls.** Let a heavy press use a thicker connecting rod, larger journals or a wider ram without changing its reach or stroke. Size the matching eyes and guide bore to fit. Keep today's dimensions as defaults and check clearance through a full turn.
- **Flexible mounting.** Let a machine housing support the drive directly. Allow callers to omit the pedestals, shoes and anchor bolts while retaining the bearing, guide and moving linkage. Verify that the axle and ram stay aligned when mounted to the host.

## Revisit from the briefs

The existing studies below need fresh designs. Review each brief before rebuilding and get approval on untextured gray stills before investing in finishes or animation.

- **[Gear pair](../briefs/gear-pair.md)** — Make the tooth engagement and path from the driving shaft to the driven shaft easy to read in a still.
- **[Centrifugal governor](../briefs/centrifugal-governor.md)** — Show engine speed through two hinged weights swinging outward and lifting a sliding collar. Let them settle inward as the shaft slows.
- **[Industrial bellows](../briefs/industrial-bellows.md)** — Squeeze a pleated leather chamber between iron plates. Close the folds in sequence without stretching the leather grain.
- **[Pneumatic impact hammer](../briefs/pneumatic-impact-hammer.md)** — Give the hammer weight through a slow lift, fast strike, recoil and settling. Consider reusing the piston guide and spring.

## Future mechanism

**Chain and sprocket drive.** Connect two differently sized sprockets with individual iron links. Try a spring-loaded idler for tension. Let tooth counts determine the speed ratio and follow one link through a full circuit to check for stretching, tooth slip or a jump at the loop seam. Potential uses include miners, conveyors and crawler vehicles.
