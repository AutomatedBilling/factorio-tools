# Open-frame water mill

This machine demonstrates the [wood finish study](../textures/wood.md).

## Accepted motion and finishes | 2026-12-26

Both W1 revision 2 loops accepted for the texture demonstration. [Full render](../../examples/machines/watermill-w1-detail.gif) and [Factorio capture](../../examples/machines/watermill-w1-2x.gif). Keep Figured Birch revision 1 and Smoked Oak revision 2. The installed command still places static samples. The animated test runs in a temporary mod copy.

Proportion review remains open. The close view preserves square pixels. The W1 exporter resamples 576 x 576 frames to 384 x 512 and 768 x 768 stills to 384 x 512. This adds 33.3% height relative to width. Frame zero silhouette measures 332 x 296 before export and 221 x 263 after at half alpha. Preserve the approved originals. Compare uniform and adjusted exports on the same baseline before choosing any change.

## Motion review | 2026-12-26

The user accepted both in-game stills for a first animation pass. Review before publishing. Preserve the installed static comparison. The draft runs 120 frames over six seconds, clockwise as viewed from the front. The rear wheel shares the main shaft. Revision 2 halves the grinding speed to one turn per wheel revolution. A pair of opposed cast iron drive lugs with raised studs travels with the upper stone. Keep the lower stone and hopper stationary. This is a visual timing study with an implied transmission. The intervening gearing is not modeled. Aft bearing clearance and deck-mounted hopper supports are specific to this motion pass.

Run Blender 4.4 with -b --factory-startup -P buildings/mills/watermill_motion.py, then run buildings/mills/watermill_detail.py, buildings/mills/watermill_review.py and tests/check_watermill.py --motion in Python. Outputs are in .preview/wood-mills/motion-v2/. The first pass remains in motion/. The check loads temporary animation prototypes in an isolated copy of Spritemill Preview. It does not replace installed entities.

## In-game still review

With Spritemill Preview enabled, run /spritemill-watermill on open ground. Leave 8 by 3 tiles centered four tiles south. Left to right are Figured Birch and Smoked Oak. Mine to remove. The samples are static 3x3 entities with separate ground shadows.

To rebuild, run Blender 4.4 with -b --factory-startup -P buildings/mills/watermill_game.py, then run buildings/mills/watermill_install.py with Python. Run tests/check_watermill.py for a disposable Factorio placement test and two captures under .preview/wood-mills/.

## W1 selected | 2026-12-26

The user chose the continuous hoops and six spokes. Retain the original hopper and platform. W1 is the approved form. Walnut Burl and Mahogany were rejected after the first texture pass. Exclude both from all parts. Maple was rejected in game. Keep the Figured Birch recipe unchanged and use it on both decks. Smoked Oak revision 2 uses 75% grain size and 75% base color contrast. Stills first. Defer animation.

| Main wheel, frame and hopper | Paddles and deck | Sills, ties and hopper supports |
| --- | --- | --- |
| Figured Birch | Figured Birch | Smoked Oak |
| Smoked Oak | Figured Birch | Smoked Oak |

All use sand cast iron hardware and a procedural granite finish for the millstones. UVs follow the timbers and wrap the hoops. Run Blender 4.4 with -b --factory-startup -P buildings/mills/wood_mills.py -- finishes and then run buildings/mills/mill_finish_sheet.py with Pillow on Windows. See .preview/wood-mills/finishes.png.

## Review decision | 2026-12-26

The user chose the dry water mill as the texture demo. Preserve the hopper, stones, deck, foundations, trestles, shaft and framing. The original W0 has distracting gaps between straight rim pieces. Compare three new paddle wheels with identical lighting and camera.

- W1 uses continuous circular hoops and six spokes.
- W2 uses eight mitered timbers with joints seated over the spokes.
- W3 uses solid cheek plates with round openings and a raised edge.

Review the three forms before the five shortlisted wood trials. No water or animation required. Rebuild with Blender 4.4 running buildings/mills/wood_mills.py -- wheels, then run buildings/mills/wood_mills_sheet.py -- wheels with Pillow on Windows. Drafts live in .preview/wood-mills/.

## Earlier brief

## Direction · 2026-12-26

The user requested a simple companion to the [reciprocating sawmill](reciprocating-sawmill.md). Show the mill dry. No water texture, simulated flow, splash effects or shoreline work. This brief is ready for review. Modeling has not started.

One variation only. Early mechanical 3x3 grain mill built from timber, stone and iron fittings. Show how the paddle wheel powers the millstone.

## Proposed build

Start on a 3×3 footprint. Give a large vertical paddle wheel the front half of the composition. Turn its face slightly toward the camera so the player sees both the open spokes and the width of the paddles. Keep the frame low and the top arc clear. A small feed hopper behind the wheel suggests a working grain mill without enclosing it in a building.

| Part | Purpose and placement |
| --- | --- |
| Wheel | Two segmented timber rims joined by broad flat paddles. Start with eight spokes per face and twelve paddles. |
| Axle | A stout horizontal shaft runs through the hub to bearing blocks on both sides. Keep the near support narrow. |
| Trestles | Braced posts on paired sills straddle an open dry channel. Leave daylight under the lowest paddle. |
| Mill drive | A rear face gear engages a small lantern pinion on a vertical spindle. Keep this secondary to the wheel. |
| Milling deck | A low round millstone housing and tapered hopper sit beside the wheel above the spindle, clear of the paddles. |

Check a full wheel revolution for interference with the sills, braces and deck. If the rear mechanism crowds the silhouette, tuck the gearing under the deck and preserve the visible shaft connection.

**Review question.** With no water present, do the paddles and open channel read as a water wheel at game size? Can we distinguish it from the sawmill flywheel and see what it powers?

Later, check grain along each rim segment, across paddle ends and down the braces. During motion review, track a feature on one paddle through the full rotation.

## First review

Render one standalone still per machine and a two-by-two sheet in A, C, D, water order. Use the same SpriteMill camera, light, ground shadow, tile scale and neutral gray clay throughout. Show a detail view and a game-size pair at 96 pixels per three-tile base. Preserve relative heights. Include a short parts key outside the images.

Check the [sprite contract](../../docs/standards/FACTORIO_SPRITE_SPEC.md), footing, clearances and visible connections. Keep drafts under `.preview/wood-mills/`. Stop for separate form decisions on each machine before applying finishes or animating.

## Later wood comparison

For each accepted form, hold geometry, framing and iron fittings fixed. Compare Maple, Figured Birch, Walnut Burl, Smoked Oak and Mahogany in separate in-game specimens. Check the [catalog](../../textures/catalog.csv) for current decisions. These five are experimental. Consider mixed timbers after the individual comparison.

## Original request

> I agree, sawmill sounds good,. I was going to propose a water mill, but there's no water. We don't have a water texture. I'm not about to go down the rabbit hole of making a water texture. So, you know, let's do two. I agree with sawmill and starting out grayscale. Let's also do a water mill, just a simple water mill side by side or in parallel. And we'll see how the grayscales turn out on each. Could you make the briefs for both the sawmill and the water mill?
