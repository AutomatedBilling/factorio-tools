# Forest Crawler — a little crab that eats trees

**Approved design: `crawler-v3`.** Retain `crawler-v2` as the round-roof comparison. The combined design uses Shore Crab's low cab and Hermit's forward mounts, with deliberately smaller, tucked-in arms. The raised shell does not carry over.

- Two identical curved metal fingers form a simple 1970s robot gripper. Leave a visible opening between the tips; no hooked thumb or extra teeth.
- Flip the saw so the tooth rake reverses and the drive sits under the blade. Only the retaining nut projects from the upper face. Check clearance at the rim when posing the elbow.
- Keep four hips and round thigh tubes. The game uses straight stretchable shins with pointed ends in place of the study's curved shins.
- Replace the dome with eight sloping copper plates with softened edges. Set the pilot hatch flush into the flat crown and lower the grip.
- Two warm headlights stand above the visor like crab eyes. Keep the hatch visible between them at game scale. The lenses are modeled; align actual night lighting during mod integration.

## The picture

A small copper crab comes straight at you through the trees. An open claw reaches for a trunk. A bright toothed disc swings in below it. You can see where the driver sits, looking down between the tools. It should be possible to put a pencil vertically in the gap and see how the machine would grab it above the cut.

Keep the charm in its stance: a big round head, short bent legs and two busy hands. No face, painted eyes, military pods or extra limbs. Exaggerate the shapes if that makes the job clearer at normal zoom.

This is a slow, wood-burning forestry tool, unlocked with red and green science before steel is required. The recipe is 100 copper plates, 20 electronic circuits and four iron saw blades. Give it one visible working disc. The copper should be the largest light mass, with dark iron supporting it. Hide the controls inside. A small soot-dark exhaust behind the cab is enough to suggest the burner.

## Original three blockouts

- **Hip ring.** A single plain metal hoop with four ball sockets a quarter-turn apart. Start on the diagonals so the front pair leave a gap for the tools. The ring stays put when the head turns. Leave enough of its edge visible to see how the legs attach.
- **Legs.** Four short, splayed spider legs. Each has a stout upper link, one exposed knee pin, a narrower lower link and a blunt toe. Show daylight under the knees. No spring bundles, decorative hydraulics or nested telescoping rods. Keep the spans simple enough for the game to stretch without distorting the joints.
- **Head.** Turn the cab, shoulder mounts and both arms as one assembly above the ring. Start with a rounded copper pilot pod and a recessed dark viewing slit. Give the driver a sightline to the work. Avoid the silhouette of an armed turret.
- **Claw.** On the driver's right (viewer left in the front view), give a fixed hook one moving jaw. Pose it half open around empty space. Its inside edge should read as a crescent even in silhouette.
- **Saw.** On the driver's left, give a bent two-link arm a real elbow and a supported spindle. Carry the disc low, nearly horizontal to cut across a trunk. Tip the near edge down enough to show the teeth. Leave the cutting arc exposed and keep it clear of the feet.
- **Drive.** Suggest how power gets from the burner to a shoulder and out to the spindle with a few big parts. Let a pivot double as a drive shaft or a link act as a belt guard. A visible elbow and a clear tool outline matter more than an exact transmission.

## Three ways to carry the pilot and tools

**Fiddler — one high elbow, one low sweep.** Seat a nearly spherical cab on a narrow rotating collar. Hang a large claw from a raised shoulder beside the window. On the other side, fold the saw arm low and out like a pocketknife opening. The claw should look ready to hold the trunk steady while the smaller arm swings underneath. Start here for the strongest crab gesture.

**Shore crab — wide and low.** Sink a half-dome into a curved copper crossbeam. Hang both shoulders at its outer ends. Bend the elbows outward and the tools back in, framing a broad U of empty ground. Keep the knees visible below the beam. This tests how squat the machine can get without losing the pilot.

**Hermit — a coiled shell over a narrow fork.** Build the cab like a [conispiral gastropod shell](https://www.uky.edu/KGS/fossils/fossil-gastropod-coils.php). Each copper turn grows wider and sits behind the last, from a raised hub to a broad outer chamber. Angle the coil toward the game camera so the spiral reads in relief. Show a rolled seam and iron straps holding the shell together. Nest the pilot window at the wide end, with both arms reaching from a narrow fork beneath it. This one should look like it leans forward to inspect the cut.

## Surfaces and review

Use `raised-copper` for the formed shell, `forge-scale` for recessed brackets, `satin-iron` for the ring and links, `worn-iron` for teeth and jaw edges, and `soot` sparingly. Compare copper on a broad face, a vertical face and a curve with `py -3 make.py swatches --draft`. Keep the wear attached to each moving part. Break broad panels at real seams or rolled lips, not with extra noise.

After brief approval, build the studies one at a time in the Spritemill rig. Show the complete walker facing south, first at 32 screen pixels per tile alongside the current crawler for scale, then enlarged. Use the same camera, lighting and hard rightward shadow. Check the silhouettes: can we count four supporting feet, distinguish the claw from the saw and see the trunk gap? Keep pivots separate but **do not animate**. Pick a construction before detailing it.

## Handoff to the mod after static approval

- Use [the live prototype](../../../../mods/forest-crawler/data.lua) for scale. Version 0.0.4 has a 1.68 × 1.68 tile body selection box (about 54 screen pixels across), body scale 0.84 and effective leg scale 0.45. Feet and tools can extend beyond the body. The four-tile harvest radius is a gameplay search, not the length of either arm. Preserve harvesting and driving behavior.
- The retained leg IDs 1, 3, 6 and 8 inherit uneven mounts. Define four socket centers once and use them for both the ring render and Lua `mount_position`. Match foot targets to their quadrants and check diagonal stepping, including turns. Export custom upper and lower spans, end caps and knees for the engine to pose. Never bake the legs into the torso.
- Render one fixed ring and a turning upper assembly, each with its own shadow. Check pivot, tool clearance and shadow alignment over 16 draft directions before packing the final 64 directions (8 × 8). Use a fixed crop per layer, 64 PNG pixels per tile and `scale = 0.5` for final-size body art. Do not shrink it by 0.84 again.
- Keep the saw and gripper completely static relative to the cab, including while harvesting. The base uses a single frame by default, or the full sheet with the rotating chassis startup option. Check both modes for knees crossing the tools, shadows, lamp alignment and ground contact.
