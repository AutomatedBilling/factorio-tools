# Doodad Workshop

For a new mechanism, follow the [doodad workflow](../docs/workflows/DOODADS.md).

A doodad is a small working 3D assembly. Place it in a machine, pose it with the machine's clock and render everything together. The PNGs and GIFs are inspection aids, not parts to paste onto a sprite.

## Pipe runs

Trace the centerline in local tiles. Mount `run.part` with the host. Its `start` and `end` sockets point out of the run at the mating faces.

```python
from doodads.pipes import pipe_run

run = pipe_run(
    "Return",
    points=[(-.325, .25, 0), (-.325, -.53, 0), (.325, -.53, 0), (.325, .25, 0)],
    radius=.065, bend_radius=.14, start="flange", end="flange",
    unions=[{"segment": 1, "fraction": .5}],
)
```

Give the builder sharp corners. It trims the straights for cast elbows or smooth `elbow="swept"` bends. Use 45° or 90° changes in direction. Union fractions refer to the trimmed straight, numbered from zero after collinear spans merge. Check host clearance and add supports yourself.

Use Rain Streaked Steel by default. Choose `finish="sand-cast-iron"` for darker pipework and reserve `finish="metal-b2"` for bright late-game machinery. One finish covers the entire run. [Compare stills](../examples/doodads/pipe-engine/comparison.png) or run `py -3 -m doodads.pipe_finishes`. See the [brief](../briefs/doodads/pipe-engine.md) for relative steps.

## Try it

From `spritemill/`, using the [normal setup](../README.md#first-run), run one command at a time:

```powershell
py -3 -m doodads --list
py -3 -m doodads crank
py -3 -m doodads slider
py -3 -m doodads yoke --animate
py -3 -m doodads piston --animate
py -3 -m doodads spring --animate
py -3 -m doodads geneva-table --animate
py -3 -m doodads slider-inline --animate
py -3 -m doodads slider-bed --animate
```

Look in `.preview/doodads/` for `<name>.png` (transparent close-up), `<name>-sprite.png` (64 px/tile) and, with `--animate`, `<name>.gif` (32 poses per turn of the fastest shaft for gear pairs, 20 fps, one crop and palette). These are color-only studies in the Spritemill rig. No ground pass, Lua, `output/` writes or mod installation. A still-only run does not replace an earlier GIF.

The [Scotch yoke](examples.py) turns rotation into straight-line travel. A roller rides on the crank's `throw`. The slot lets the roller move vertically while forcing the slider to follow its horizontal position. Both motions reference the same `Spin`; the slider travels twice the crank radius. The standalone previews reuse those exact parts and joints.

The assembled piston uses medium seam oxidation on fixed sand-cast supports and rain-streaked steelwork. Its coil uses honed steel sampled along the wire at rest. The guide and moving linkage stay free of seam oxidation. Run `blender -b --factory-startup -P textures/studies/spring_study.py` from Spritemill to compare strengths.

The [spring piston](piston.py) has a short rotating crank and a longer connecting rod pinned to the plunger. `RodSwing` tips the rod toward the guide while `Lift` places the wrist pin at the rod's upper eye. The upper spring seat stays fixed; the lower pan moves 0.49 tiles. `spring` isolates the approved satin iron coil and motion. These are prescribed poses, not a force simulation.

The accepted [Geneva drive](geneva.py) is the six-slot station table. A pin on the driver enters a slot, indexes the star one station, then the lock holds the table still. The loop uses six driver turns so the table returns to the same station. `geneva-star` and `geneva-ring` are unused studies from the same brief.

### Reuse a gear pair

```python
from doodads.gears import gear_pair

flat = gear_pair(1, .5, 24, 12, "coplanar", face_width=.20)
corner = gear_pair(1, .5, 24, 12, "bevel", face_width=.20)
```

Use the `mount` socket on the assembly. Both pitch radii are in tiles and must have the same ratio as the tooth counts. Use at least 12 teeth per wheel. Both wheels share one face width, measured along the shaft for spur gears and along the pitch cone for bevel gears. Keep it positive and at most half the smaller pitch radius. For the [approved loops](../examples/index.html#gear-flat-equal), run `py -3 -m doodads gear-flat --animate` or use `gear-corner`. Append `-equal` for 1:1 or `-ten` for 10:1. The unsuffixed pair is 2:1.

#### Choosing a ratio for a fixed frame budget

Reduce the tooth counts to A:B. The first wheel makes B turns and the second makes A turns in the opposite direction. For F frames over one complete cycle, the faster wheel advances `360 * max(A, B) / F` degrees per frame. Sample phases `i/F` for i from 0 through F-1. Including phase 1 repeats the first pose and introduces a pause.

| Ratio | Workshop frames | Fast wheel step in a 32-frame host |
| --- | ---: | ---: |
| 1:1 | 32 | 11.25 degrees |
| 2:1 | 64 | 22.5 degrees |
| 6:1 | 192 | 67.5 degrees |
| 10:1 | 320 | 112.5 degrees |
| 12:1 (spur only) | 384 | 135 degrees |

A loop can close perfectly and still appear to jump or reverse. Divisibility alone does not ensure smooth motion. Six identical spokes repeat every 60 degrees and the teeth repeat even sooner. For a 32-frame machine, start with 1:1 or 2:1 and check the teeth and spokes at game size and playback speed. If the ratio is essential, give the gears a longer independent loop where supported. To match the approved sampling density, budget 32 frames per revolution of the fastest wheel. Check the last-to-first transition and motion within the loop separately.

Run Blender with `--background --factory-startup --python-exit-code 1 -P doodads/verify_gears.py` from Spritemill to check the reference assemblies. Add custom pairs to that check before mounting them.

### Reuse a slider crank

[Browse the finished examples](../examples/README.md) or read the [design decision](../briefs/doodads/slider-crank.md). These trials use the default arm, inline mount and phase.

```python
from doodads.slider_crank import slider_crank

compact = slider_crank(0.35, 1.06)
long_reach = slider_crank(0.35, 2.00)
long_stroke = slider_crank(0.60, 2.00)
```

The first two arguments are crank radius and pin-to-pin rod length in tiles. Inline stroke is twice the radius (0.70, 0.70 and 1.20 tiles above). Increasing rod length moves the guide farther out. Radius must be at least 0.35 and length at least twice the radius plus 0.32. The builder checks additional clearances. The optional `stroke` checks agreement with the geometry. It does not set travel independently. Inline requires zero transverse offset. Phase is measured in turns.

Use the returned part in place of the yoke in the mounting example below, e.g. `Joint("pad", compact, "foot")`. The ram travels along local +X. Its `output` socket (kind `tool`) is on the ram child reached through `mount` then `track`. The fixture includes its own supports. To reproduce the approved designs exactly, use `STUDIES["slider-inline"]` or `STUDIES["slider-bed"]` from the same module. Their starting phases differ from the trials.

### Reuse a compression spring

Add two `Socket("spring", ...)` seats and pass a tuple of [Spring](springs.py) definitions to the owning `Part` via `springs=`. For example:

```python
from doodads import Spring

return_spring = Spring(
    lower=("guide", "pan"), upper=("crown",),
    diameter=0.58, wire=0.088, turns=5,
    relaxed=1.18, compressed=0.65, finish="satin",
)
```

Each path follows child joints by socket name, then names a seat. Here the pan is on the moving child attached at `guide`, while `crown` is on the owner. The seats determine the length after every pose. `relaxed` and `compressed` bound the allowed seat spacing; excessive travel raises an error. The diameter is measured between wire centerlines, so allow `diameter + wire` for the outside. `finish` names a palette material.

The wire keeps a circular section perpendicular to the helix. Its texture coordinates are stored on the straight wire before winding, so the finish follows the same material points during compression. Do not compress a mesh by scaling Z: that flattens the wire too.

## Attach a mechanism

Inside a Blender builder with `spritemill/` on the import path:

```python
from math import radians
from doodads import Joint, Part, Socket, Spin
from doodads.examples import yoke
from doodads.mount import mount
from core.ironwork import Iron

host = Part("Bench", None, {"pad": Socket("base", (0.2, 0, 0.4))}, (
    Joint("pad", yoke(Spin(-2, offset=0.125)), "foot", roll=radians(30)),
))
assembly = mount(host, Iron())
assembly.pose(0.25)
```

The yoke's foot lands on the pad, rotated 30° about the pad's axis. `None` makes an invisible fixture; replace it with a function accepting the palette to build the host. `mount` creates fresh Blender objects, optionally under a Blender `parent`. Move `assembly.root` to position everything. Call `assembly.pose(i / frame_count)` before each color and shadow pass. Never include the duplicate endpoint.

### Moving finishes

`mount` makes one local copy of each procedural finish per assembly, shared across meshes. Blender's **Object** coordinates keep the grain and relief attached during translation and rotation. Use applied mesh scale so one local unit remains one tile. For new library patterns use `_world_position(nodes)` or `_surface_geometry(nodes)` in [textures/materials.py](../textures/materials.py); these mark the inputs that `moving_surface` converts. Don't mark lighting or reflection inputs. The original palette remains available for static scenery.

## Review a new doodad

Write a brief and show it to the user before any model exists. After that brief is accepted, the first 3D models have no textures. Render each construction as a grayscale machine and review the standalone close-up and 64 px/tile sprite. Use one clay material: form shading only, no grain, wear or other finish. Stop there so the user can judge silhouette, joints, clearance and whether the mechanism reads. Apply textures only after that gray model is accepted. Then follow the usual still, then animation, gates. Do not start from a textured doodad.

## Make another part

1. Build geometry in **local tile coordinates** with [ironwork](../core/ironwork.py) or a new builder. Use +Z up, −Y toward the camera. The adapter collects new unparented objects; don't move existing scene objects in a builder. Keep moving pieces in separate parts. The first review models stay untextured.
2. Define a `Part` with named `Socket`s. Each socket has a kind, position, axis and roll in radians. Frames align **in the same direction**: local +Z follows the axis by the shortest rotation, using +X for an exact reversal. Use roll to set the orientation around that axis.
3. `Joint(parent_socket, child, child_socket, motion, roll)` matches two free sockets of the same kind. Omit motion for a rigid mount. Use `Spin` for signed whole turns per loop, or `Stroke(travel, drive)` for centered, peak-to-peak motion along the parent socket axis. One turn vs. two turns sets a 1:2 ratio. Offsets are fractions of a turn, not radians.
4. Register the study in the module’s `STUDIES` and check that `examples.py` loads it, or add it directly to `EXAMPLES` to preview it. Use `isolated(joint)` for a moving part without the rest of the machine. Inspect clearance through a full cycle. The workshop aligns frames and evaluates explicit motions; it does not solve collisions, forces or closed linkages.

## Verify

`py -3 -m unittest` covers definitions, wire thickness, travel and linkage alignment without Blender. To check the mounted yoke and piston, including both spring seats, connecting rod pivots and texture coordinates, run from `spritemill/`:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.4\blender.exe' --background --factory-startup --python-exit-code 1 --python doodads/verify.py
```

For the two registered slider cranks, run `blender -b --factory-startup --python-exit-code 1 -P doodads/verify_slider_crank.py` with Blender on PATH. This samples 360 crank angles, the initial pose and both dead centers for mesh interference, then checks loop closure. Custom variants need their own checks.

The approved Auger is still a separate reference. This foundation does not migrate its builders or register a new Factorio entity.

## Standalone bellows

[Three example cycles](../examples/doodads/bellows.gif) | [Design decisions](../briefs/doodads/horizontal-bellows.md)

In Blender, build once alongside the host and set the stroke each frame.

```python
from doodads.plain_bellows import Bellows
from doodads.hinged_finishes import skin

part = Bellows("hinged", parent=machine_root, rubber=skin("R3"))
part.root.location = (0, 0, 1)
part.pose(phase)  # one cycle per turn
```

Square and round bellows keep the open cross-section of every fold throughout `pose(phase)`. Only hinged bellows bow under pressure. Use `part.compress(amount, pressure)` for direct control from 0 (open) to 1 (closed). Supply normalized pressure from -1 (inward) to +1 (outward). Omitting pressure gives neutral folds. The moving end is `part.mover`, an identity transform at full extension. Parent a future attachment to it at its open position. The fixed nozzle points along local -X. Use `part.outlet` for the tip position in root coordinates. The host supplies all linkages.

- `square` and `round` move the outer face from x = 0.845 to 0.185 tiles. Attach at the center (y = z = 0).
- `hinged` closes from 35 to 10 degrees around local Y at (-0.65, 0, -0.315). The upper board swings down 25 degrees.
- Override `boards`, `casting`, `pins` or `rubber` with Blender materials. Use `skin("R1")` or `skin("L2")` for other approved chambers. For custom shaders sample the point vector attribute `fold_rest` so grain stays attached. Keep replacement board materials in local space. Pair L2 with smoked oak where possible.

From the SpriteMill root run Blender with `-b --factory-startup -P doodads/plain_bellows.py`, then `python -m doodads.bellows_gallery` with Pillow. Preview rotation is 14 degrees. Each transparent sheet is 8 columns by 5 rows, 144 by 100 pixels per frame at 64 px/tile. Read left to right from the top row at 20 fps. Frame 0 is open and frame 20 is compressed. All sheets share the same origin at (72, 50). No mod installation is required.
