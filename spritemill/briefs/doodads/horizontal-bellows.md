# Horizontal bellows

2026-12-27 | Square and round bellows now retain their open ring profiles through the stroke. Approved in side view. Updated both loops, sprite sheets and the Mint. Hinged motion is unchanged.

**2026-12-26 | Brief approved. Approved and archived all three standalone animations with R3 satin rubber. The hinged version keeps the updated joint and figured birch boards.** Start fresh. Preserve the rejected [industrial bellows studies](industrial-bellows.md) as history. This comparison isolates the folding chamber. Leave the crank, motor and host building out of view.

## 2026-12-26 | Square sheet correction

The Mint revealed stationary noise from finish_color after downsampling. Retain R3, fold_rest, geometry and timing. Repacked the square sprite sheet without screen grain. The full-size gallery loops already bypassed that pass. The exporter now disables screen grain for all three kinds on future builds.

## Current decision

The host supplies motion. Omit frames, arms, rails, shoes and external drive fittings. Retain the fork, pin and bolted leaf. [Review the loops](../../examples/doodads/bellows.gif) and see the [integration notes](../../doodads/README.md#standalone-bellows). All three use a two-second example cycle. The initial studies below are history. Machine-specific clearances and in-game appearance remain untested.

## Retrospective

The swatches and common test poses made it quick to select three materials and three reusable mechanisms. The powered hinge options answered a host-specific question before there was a host. Keep the joint, leave the drive to the machine, and test one new effect on one shape before expanding the comparison. Preserve the approved versions during experiments.

## What the player should see

Three small air pumps lie horizontally with a short fixed nozzle pointing left. The eye should follow the folds closing toward the nozzle in A and B, then see the upper board swing down in C. Keep the nozzle, overall open length, lighting and camera consistent. Aim for roughly two tiles long when open. Give the flexible chamber most of that space.

| Study | Construction | Compression |
| --- | --- | --- |
| A. Square | Square end plates and four broad pleats. Carry the creases around the corners so the top and side fold together. | The right plate slides left on a low guide. Both plates stay parallel. |
| B. Round | Circular end caps and four continuous ring folds. Match A's outer width and stroke. | The right cap slides left. Preserve the circular profile as the rings crowd together. |
| C. Hinged | Two boards broaden from the nozzle to a rounded heel. Three deep folds fan out toward the heel, forming a wedge in side view. | Fix the lower board and swing the upper board down around a horizontal pin across the nozzle end. Keep the long axis horizontal. |

## Grayscale review after brief approval

Show all three at 64 px per tile first, then transparent close-ups with the same workshop camera and a single gray material. Pair an open still with a compressed still for each. Identify the outlet, fixed support, moving plate, guide or pivot, and flexible skin. Can the viewer tell each shape apart and see where the force enters without a drive assembly?

Model the pleats as continuous geometry. Leave a small attachment point on the moving end for a future drive. Start with a half-length compressed chamber for A and B and a 35 to 10 degree opening for C. Adjust travel if the folds need room. Check corners, stacked folds, guide engagement and hinge clearance through intermediate poses and from behind. Keep the outlet stationary.

## Later material and motion review

After grayscale selection, try [L2 v2 leather](../textures/flex.md) on the chosen chamber. R1 and R3 are available for a rubber comparison. Keep grain attached to the undeformed skin so it follows the folds. Review the textured still before animation. A future loop eases from open to compressed and back over one cycle, without duplicating the first frame at the end. Check for sliding grain, pinching and silhouette changes at normal zoom.

## Real-world references

### Sources

- **A and B, primary reference.** [EITEC bellows catalog](https://www.eitec.de/fileadmin/user_upload/pdf/Eitec_Faltenbaelge.pdf). Follow Box Bellows for the square folded corners and rigid frame. Use Round Bellows for continuous ring profiles and end collars.
- **C, primary reference.** [User-selected TurboSquid forge bellows](https://p.turbosquid.com/ts-thumb/ux/PMNaBE/5svMGOGn/1/jpg/1522108353/1920x1080/fit_q87/24c48953a9d4f5ee77d7fc2c00a674d2d850459e/1.jpg). Preserve the tapered boards, rounded heel, broad folds converging at the nozzle and triangular side profile. Omit the timber stand and overhead lever for the standalone comparison.

### Design observations

Use the machine guards for fold geometry only. Our air pumps need closed end plates and a short outlet. Leave the pleat edges exposed so the compressed stack is visible against the rigid end frame. Keep the hinge lugs outside the folding skin.

### Opportunities

Show the broad side of C toward the camera so the upper board leaves the folds visible. Check how clearly the heel drops between poses at sprite size.

## Grayscale pass 1

Run Blender with -b --factory-startup -P doodads/horizontal_bellows.py and then run doodads/horizontal_review.py with Python and Pillow. Review sprite.png and detail.png in .preview/doodads/horizontal-bellows/. Each row shares the same fixed nozzle position across its two poses. The guide rails remain extended. The fan closes from 35 to 10 degrees. These are pose studies. Continuous motion and deformation under texture are untested.

## Hinged finish comparison

Only the chamber varies across L2 revision 2, R1 and R3. Figured birch boards, sand-cast iron straps, lugs and outlet, and bare steel pins and rivets stay fixed across variants. The upper board rotates at the nozzle pin. Fold coordinates come from the open mesh. Run Blender with -b --factory-startup -P doodads/hinged_finishes.py, then run doodads/horizontal_review.py --finishes in Python. Compare both poses under .preview/doodads/horizontal-bellows/finishes/. Textured stills await review before motion.

## Retired powered hinge review

Keep the birch boards and satin R3 folds. Show a fixed fork, pinned moving leaf and fastening straps at the nozzle. Compare a crank wheel with a rigid connecting rod, a pivoting retractable cylinder and a motor-driven oscillating beam. Show both endpoints in color before selecting a mechanism for animation. Keep the fixed lower board supported throughout.

## Original request

> Let's just do a simple horizontal bellows. For comparison's sake, let's do one square, one round, and one hinged. So it's like a kind of triangular shape that when it compresses there's a hinging motion to the two panels. So make the brief for that and I'll review before we proceed

## L2 wood comparison

Run hinged_finishes.py in Blender with -- --oak and horizontal_review.py with --oak after the birch study. Compare wood-detail.png and wood-sprite.png in the finishes folder. Only the boards change to smoked oak. Keep L2 v2, castings, pins, poses and lighting fixed.

## Retired drive stills

Run Blender with -b --factory-startup -P doodads/bellows_drives.py, then run doodads/horizontal_review.py --drives with Python and Pillow. See .preview/doodads/horizontal-bellows/drives/ for sprite, detail and large sheets.

- A takes continuous rotation on the lower wheel shaft. The connecting rod pulls the outboard heel pin down. For animation switch the circle intersection branch at each dead center and solve for uniform crank speed.
- B retracts a double-acting cylinder mounted to the lower pivot. The heel pin swings the cylinder slightly during the stroke. A hydraulic supply would come from the host.
- C uses a reversing shaft on the upright. The rocker drives the center of the saddle through a short link, leaving the rubber visible. Use oscillating input rather than a full shaft revolution.

The geometry check samples 101 panel angles for reach and fixed link lengths. Still approval and full motion clearance checks remain open. Review the wrap and fold texture tracking on the selected assembly.

## Final pressure motion

Approved for all three shapes. Run Blender with -b --factory-startup -P doodads/plain_bellows.py and then python -m doodads.bellows_gallery. The gallery contains the approved loops and transparent sheets. The optional pressure_review comparison uses the earlier plain frames cached locally. Compare frames 10 and 30 at equal travel.

The old square trial flashed on frame 1 near the fixed flange. The new square and round profiles use fixed rounded sections through each crease. Signed stroke speed drives the bow with a nominal amplitude of 0.044 tiles. The square keeps its corners, the round changes radius, and the hinged version bows along its flanks and heel. This approximates pressure without solving airflow. These pressure versions supersede the earlier plain motion. No external drive is part of the component.
