# Pipe engine

**2026-12-27 · Approved and archived.** [Original stills](../../examples/README.md#pipe-engine) · [Comparison sheet](../../examples/doodads/pipe-engine/comparison.png) · [Reuse example](../../doodads/README.md#pipe-runs). Static by design. Rain Streaked Steel is the default. Sand Cast Iron is approved for a darker alternative. Metal B2 was very shiny in these comparisons, so reserve it for late-game machinery. This preference applies to pipes.

Run `py -3 -m doodads.pipe_finishes` to reproduce the comparison under `.preview/doodads/pipe-finishes/`. Each finish covers the entire pipe run. The housing stays constant.

The [six studies](../../doodads/pipe_studies.py) use the [pipe builder](../../doodads/pipes.py). The first 0.53-tile return crowded the slab in projection. The review uses 0.78-tile legs for more daylight. The boiler is a static proxy.

From Spritemill, render each of `pipe-return`, `pipe-elbows`, `pipe-offset`, `pipe-riser`, `pipe-wrap` and `pipe-boiler` with `py -3 -m doodads NAME --clay`. Then run `py -3 -m doodads.pipe_review` for the comparison sheet under `.preview/doodads/`.

### Retrospective

The clay review caught a crowded return and the side view exposed the riser bracket extending into the tube. Extending the legs and shortening the bracket solved those issues before shading. Comparing all three finishes on the same geometry made the bright elbows on Metal B2 easy to spot. On the next host, check projected gaps at 32 px/tile and bracket depth from the side before deciding on a finish.

## Original request

Let another agent trace pipework through a machine using 3D coordinates or directions and lengths. Give it control over pipe radius. Automatically lay the straight sections and connect them with preset fittings, including right angles and a possible 135° inside corner.

## The picture

Two pipes emerge from beneath a slab, turn toward each other and meet at a single heavy hex nut. Leave a strip of daylight between the crossover and the slab so the eye can follow the entire U back to the second port. The two broad shoulders at the corners should still read when the nut shrinks to a few pixels.

Use the [Mint manifold](../../buildings/enchanting/patina.py) for spacing. Its legs sit 0.65 tiles apart and project about 0.53 tiles from the housing. Start with an outside radius of 0.065 tiles and a centerline bend radius of 0.14. That gives a pipe about eight pixels across in the 64 px/tile PNG and four at normal zoom. Keep the Mint itself unchanged.

## Real-world references

### Sources

- [Anvil iron elbows, figures 1102 and 1103](https://www.asc-es.com/resource/1102%2C%2B1103%2B%26%2B1103R%2BElbows%2BSubmittal) shows the outline and fitting dimensions of a shallow elbow alongside a right-angle street elbow.
- [Factorio chemical plant](https://wiki.factorio.com/images/Chemical_plant.png) shows how pale curved pipes stand out against the dark machinery on either side of the central vessel. Use it to judge pipe thickness, spacing and contrast at game size.

### Design observations

For the boiler study, frame the hatch the way the chemical plant frames its vessel. Keep the brightest pipe edges against recessed metal and leave a dark gap between parallel runs so they stay distinct at normal zoom.

Preserve the change in diameter where a tube enters a casting. Give the cast preset two round socket collars for a consistent connection at either end. Reserve the broad flats for the union. Omit lettering, exposed threads and internal seats. Give the housing flange a wide, flat foot that visibly meets its mounting face.

### Opportunities

Try a smooth continuous sweep beside the cast elbow on the same route. If two collars crowd a shallow bend, shorten the collars before enlarging the whole fitting. Use paired shallow turns to clear a raised cover while keeping both ends parallel.

## Builder contract

Proposed Python interface in `doodads/pipes.py`. Dimensions are in tiles, local +Z is up. The caller chooses a clear route. The builder owns the cuts, rotations and joints.

```python
run = pipe_run(
    name="Return",
    points=[(-0.325, 0, 0), (-0.325, -0.53, 0),
            (0.325, -0.53, 0), (0.325, 0, 0)],
    radius=0.065, bend_radius=0.14, elbow="cast",
    start="flange", end="flange",
    unions=[{"segment": 1, "fraction": 0.5}],
    finish="rain-streaked-steel",
)
```

Alternatively supply `origin=(-0.325, 0, 0)` and the following steps in place of points. Both forms must produce identical parts and sockets.

```python
steps = [
    {"direction": "-Y", "length": 0.53},
    {"direction": "+X", "length": 0.65},
    {"direction": "+Y", "length": 0.53},
]
```

- Accept signed axes or normalize a nonzero 3D direction vector. A diagonal step's length is measured along the pipe. Use one outside radius per run.
- Endpoints mark mating faces. Intermediate points are theoretical sharp centerline intersections. Measure turns between successive travel directions. A 135° inside corner changes travel by 45°. Support 45° and 90° in any plane. Merge forward collinear spans before numbering them from zero.
- For turn angle θ, reserve bend_radius × tan(θ/2) on each adjoining span to reach the tangent points. Account separately for projecting collars and end fittings. Place unions by fraction of the remaining straight span. Keep endpoints fixed.
- Offer cast and swept bends, plain or flanged ends and optional straight unions. Allow separate finishes for tube, fittings, collars and fasteners after clay approval.
- Return a PipeRun with a mountable Part, named straight pieces and fittings, outward-facing end sockets, overall bounds including fittings and centerline length including arcs. Keep layout testable without Blender.
- Reject nonfinite inputs, zero lengths, reversals, unsupported turns, collapsed inner bends and overlapping fittings. Identify the run and offending corner or span. For short spans give available and required lengths. Never silently move a port or shrink a requested bend.

## First grayscale review

| Study | What to look for |
| --- | --- |
| Mint-sized U return | Two flanges seated against a slab, clear corners and one centered union |
| L bend | Compare cast and swept versions at identical radii |
| Diagonal offset | Two 45° elbows clear a cover and recover the original heading |
| Vertical riser | A saddle ties the upright to the wall without piercing the tube |
| Wraparound | Successive bends change planes without a kink or a flipped fitting |
| Boiler study | Several independent runs frame a hatch and leave room for it to open |

Use simple proxy housings and hand-placed supports. Show a grayscale close-up and a 64 px/tile still for each, with a short parts key. Check the 32 px/tile view for merged shapes. Inspect hidden seats from a second angle. Repeat the layout tests with thin and heavy pipes, a just-fitting span and one slightly too short. Check that the two input forms agree and a reversed route swaps the ports.

The assembly is rigid. No standalone animation is needed. On a moving host check clearance through its full cycle, including the return pose. Avoid the earlier governor's obstructed working path and the gear studies' oversized hubs by checking supports and fitting proportions at both extremes.

Review the gray studies before applying finishes. Defer plugged elbows, branches, reducers, valves, automatic supports and obstacle routing until a host calls for them.
