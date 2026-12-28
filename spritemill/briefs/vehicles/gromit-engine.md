# Gromit Engine — a handcar for laying track

## Integrated vehicle · 2026-12-28

The first playable version passed review through Ghost construction. [Showcase](../../examples/index.html#gromit-engine) · [Rebuild](../../vehicles/README.md#mode-controlled-bodies-phase-2). The red cab, stationary pump and wood deck keep the early railway silhouette. The dog and crate use half the first trial scale. The dog sleeps in Off and holds the crate in Lay and Ghost. Preserve the ivory paw and ten-tick straight-rail cadence.

The separate dog overlay slipped in motion despite promising stills. Render both full bodies at 256 headings with the dog baked into the deck. Only the flying paw leaves the crate. Recheck its origin if deck height, dog size or the camera changes. A 20% larger dog is an optional comparison. The accepted size is the baseline.

The bogies still wander under the body. Compare cargo-wagon bogies and a lower platform on the same reversing curve. Revisit the rectangular frame, oversized pump, flat panels, roof fittings, seam grime and headlight cones without visible lamps. The design needs more signs of use beside vanilla stock. Pump animation remains optional.

The [gallery originals](../../examples/vehicles/gromit-engine/) come from Factorio. Use `check_gromit.py` for sleeping and ready tick 97, `check_lay.py` for ticks 37–46 and `check_lay.py --ghost` for tick 21. Keep the early platform as a study. See the mod's `RETROSPECTIVE.md` for gameplay follow-ups.

## Decisions · 2026-12-27

**Final textured platform approved.** The user passed the driving review. [Gallery view](../../examples/vehicles/gromit-platform.png) · [Build and tests](../../vehicles/README.md#independent-bogie-playtest). Texture V2 rotates with the rigid body and separate bogies. Retain the conditional oiled iron links and accepted end-on wheel exposure. All 22 rigid components passed across 256 directions. Coupled turns and S-bends passed. Keep the forward deck clear for the next phase. Earlier reviews below are historical.

**Conditional couplers installed for grayscale review.** The rigid body and native bogie poses stay unchanged. Draw hardware only on connected ends. The script supplies the other half below non-Gromit stock to bridge end-on gaps. Tested empty, front, rear, both, reversed engines, removal, reconnection, right turns and S-bends. Previous sheets backed up under `.preview/gromit-engine/rigid-fixed-links`.

**Previous rigid body grayscale playtest.** Keep the whole platform, boards, pump and cab on a single rigid transform. Preserve natural end-on foreshortening. Native bogies carry dark low-profile couplers. Only the sliding drawbar extends. Placement, motion, the right turn, and a reverse bend with a cargo wagon passed. The draw order still changes, with less contrast at the join. The previous split sheets are in `.preview/gromit-engine/split-v1-backup`.

**Previous independent bogie proof.** Supersedes the earlier decision to defer bogies. Use the [split renderer](../../vehicles/gromit_engine/split_render.py) and [build instructions](../../vehicles/README.md#independent-bogie-playtest). The cab and pump stay rigid. Deck boards, rails and drawbars absorb longitudinal projection. Factorio draws a truck and coupler at each joint. All 256 body and bogie directions passed margin checks. The temporary map passed coupled motion through a right turn. Check visual gaps on reverse curves before reapplying Texture V2. A local copy of the old mod is in `.preview/gromit-engine/texture-v2-backup`.

**Earlier V4 grayscale playtest passed.** The user approved the geometry after driving on curves. Keep the installed 256-heading design and rigid bogies for the first textured still. Texture 02 approved for playtest and installed across all 256 directions on V4 geometry. Placement, driver and straight motion checks passed. Await driving feedback. Use `-- --texture-v2` and optionally `--roof`. The moving walking beam uses approved Ground Steel. Iron oxide washed from the five sockets and mineral residue sit on the rubber, with trails running down the roof toward each eave. Texture 01 remains available for comparison. Render with `-- --texture` and optionally `--roof`. [Finish assignments](../../vehicles/gromit_engine/finishes.py) use the requested experimental Boiler Red and Coach Yellow over the approved V4 geometry. Keep weathering matte with localized grease around the pump and bearings. Figured Birch cross planks, Smooth Matte R1 roof and grips, Rain Streaked Steel frame and plumbing, Sand Cast Iron running gear, Turned Steel lid and hardware. Keep the smoked window study. No catalog status changes. Both dog poses remain a later stage.

**Optional future V2 improvement** — Render the bogies independently so the front truck follows a curve before the body and the rear truck finishes turning last, as observed on the cargo wagon. The current offset on bends is accepted for this release.

Playtest V4 adds three triangular pipe saddles to the longer V3 runs. Each collar sits on a gusset with a two-bolt foot. Render with `-- --v4`, optionally adding `--roof` or `--intake`. V4 geometry retained.

Playtest V3 roof study. Keep V2 below the roof. Two louvers sit behind the intake cheeks. A feed connects to a flat inspection cover with twelve bolts over an air manifold. Five asymmetric Pipe Engine branches terminate at roof sockets. Render with `-- --v3`, adding `--roof` or `--intake` for details. This is visual only and V4 geometry retained.

Playtest V2 draft supersedes the lengthwise deck and plain cab below. Use Blender arguments `-- --v2` for the three-quarter study and `-- --v2 --side` for the profile. V4 supersedes the first playtest. Cross planks end at a full-width cab bed. Each glazed door has hinges, a grab handle and step. Roof fittings include a louvered intake and an eight-bolt dome with six pipes. Two rigid four-wheel bogies center on the original axle stations. The V4 review settled curve tracking for this release.

Brief approved. [Grayscale V3](../../vehicles/gromit_engine/clay.py) approved for a grayscale driving playtest. Driving review completed with V4. Stage one covers one empty platform shared by both future states. No dog, box of track, rider, cargo or track-laying effects in this pass. The full vanilla locomotive footprint and classic triangular pump stand are confirmed. V3 fills all eight openings with recessed panes. Dark gray is a preview value only. V2 retains the V1 mechanism, centers its pivot and replaces the rejected chair with a rear cab based on the supplied locomotive image. Use only the cab as a reference.

## Standard locomotive footprint

Build a long handcar spanning the same length as the vanilla locomotive. Extend the planks and side rails between the existing ends. Take the pump assembly and construction details from the two references while keeping Factorio proportions.

The installed base prototype in data/base/prototypes/entity/trains.lua defines a 2 × 6 tile selection box, a 1.2 × 5.2 tile collision box, joint_distance = 4 and connection_distance = 3. Preserve all four inherited values. Use the selection box as a modeling guide and compare the actual nose, tail, wheel positions and coupler gaps against a vanilla locomotive on parallel straight rails before accepting the length. Check curves too.

## Design

At game zoom, look for three shapes in order from the nose back — a broad patch of bare wood, a pump handle on a triangular stand, and a compact roofed cab. The empty end is the front. Keep the machine low enough to see across it.

| Deck length from nose | Construction |
| --- | --- |
| 0–38% | Full-width uninterrupted planks. Run a few broad boards lengthwise, with quiet seams and a flush iron rim. Put fasteners on the outside face. No raised lip, rails, lamps or fittings. |
| 38–70% | Build an open iron A-frame on each side of the mechanism. Splay the feet along the deck and join the peaks with a transverse pivot at 50% from the nose. Keep daylight visible through the triangles at game zoom. A fore-and-aft rocking beam carries crosswise grips. Show one connecting rod dropping through a narrow slot to an offset crank below. Keep the linkage visible from the side. |
| 70–100% | Rear engineer cab with paired windows, paneled lower walls and a shallow arched roof overhanging the walls. |

Below the rim, expose dark frame rails and axle bearings over the rail running gear. Keep coupling clearance at both ends. Later finishes should give the deck a warm, mid-value wood tone against dark iron, with brighter wear confined to grip ends and corners. Keep the nose quiet enough for white fur to stand out.

## Real-world references

### Sources
- [Amsted Rail Swing Motion](https://www.amstedrail.com/wp-content/uploads/2019/09/AmstedRail_SwingMotion_SpecSheet.pdf) — two wheelsets per bogie, side frames and central spring groups for playtest V2.
- [Standard handcar](https://handcar.com/mht/standard-handcar/) — replica builder's examples of the common section crew car and its proportions.
- [Handcar manufacturing](https://handcar.com/mht/standard-handcar-manufacturing/) — construction photos for the frame, castings and wheels.

### Design observations
Preserve the low work deck and distinctive cross grips of a pump car. The stand should visibly carry the pivot load into the frame. Simplify the many small castings into a few chunky bearing blocks. Use the photos for study only.

### Opportunities
Keep the roof profile clean to distinguish the rear at game scale.

## Motion and later states

Keep the pump assembly static in both states. Pose the beam level with the connecting rod visible at a slight angle. The centered stand leaves approximately 2.28 tiles clear at the nose. Check dog clearance in stage two. Render directional views without a pump animation cycle.

In stage two, test the same forward area with a low curled sleeping white dog when inactive and an upright white dog holding a box when actively laying track. Preserve the same origin, wheels, deck and cab. Check the view with the crank between camera and dog, especially on diagonals. Lower the stand first if it hides the pose.

## SpriteMill review

1. Build a scripted Blender clay model with the calibrated rig. Show a standalone three-quarter still and a parts key. Check the deck at 32 screen pixels per tile and verify wheel contact and cab clearance before finishes.
2. After clay acceptance, review a textured still. Reserve turntables and animation for an accepted static design.
3. The grayscale playtest uses 256 directions like the installed locomotive. [The mod prototype](../../../../mods/gromit-engine/data.lua) copies the base locomotive. Match its rail alignment, bogie offsets, coupling spacing and rotation layout. Verify straight and curved track in game. Do not assume the Forest Crawler's direction count. Use transparent body and separate shadow sheets at 64 PNG pixels per tile and scale 0.5.

## Original request

> All right, I want to start a pretty significant visual design update for the Grommet engine mod that should be in this folder. So we're going to use the vehicle design process from SpriteMill to create a new train sprite sheet for the Grommet engine. And the end result I'm working towards is to have like a little platform that a dog can sit on. And we're going to need in the final version two different models. So one where the Grommet engine is inactive. It's not active. It's not running in any mode. And then a second mode where it is active and running and actively placing tracks. And in the inactive mode, there's going to be a white dog sitting on the front. When it's inactive, the dog will just be like sleeping in, you know, balled up in the little, the way dogs sleep. And in the active mode, the dog will be, you know, at the ready with a box in his hand and he's like ready to start placing down tracks. Now, to do this process, I want to do this in two steps. So the first step is going to be we just make the train platform that the dog's going to be sitting on. And then after we have a good working platform for the dog to sit on, then we're going to actually work on adding the dog. But for now it's just the train platform. So can you review our process for this repo and make a brief for the train? And I think I want to keep it like pretty basic. So like maybe just a wooden platform with metal edges around it. And then maybe like some kind of a crank, like a traditional train crank mechanism in the middle. And then some kind of like a small, like a, I don't know, just like a little metal box for the engineer to sit in while the train is moving. But keep the open, the forward part of the train like very flat because that's we're going to be filling that in with more details later. Does this make sense? And can you start working on a brief with what I've provided so far?
