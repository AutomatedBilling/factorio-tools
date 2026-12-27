"""Workshop preview registry and the Scotch yoke reference assembly."""

from importlib import import_module
from math import cos, sin

from . import Joint, Part, Socket, Spin, Stroke
from .geneva import ring_drive, star_plate, station_table
from .piston import piston

FRONT = (0, -1, 0)
RIGHT = (1, 0, 0)
THROW = 0.31
TRACK = -0.28
DRIVE = Spin(offset=0.125)


def build_stand(p):
    from core.ironwork import bar, box, cylinder, extrude, pin, ring

    cast, rail, _ = p.seam_finishes
    box("Bed", (0, 0, -0.665), (1.84, 0.81, 0.13), rail, 0.034, p.sand_cast)
    box("Front flange", (0, -0.39, -0.64), (1.79, 0.07, 0.064), p.honed)
    extrude("Headstock", (0, 0.245, 0),
            [(-0.38, -0.62), (0.38, -0.62), (0.16, 0.05), (0, 0.15), (-0.16, 0.05)],
            0.23, cast, 0.025, p.sand_cast)
    cylinder("Rear journal", (0, 0.21, 0), 0.172, 0.33, p.honed, FRONT, edge=p.wear)
    for side in (-1, 1):
        x = side * 0.735
        box("Sole", (x, TRACK, -0.56), (0.345, 0.32, 0.10), p.sand_cast, 0.018)
        box("Guide support", (x, TRACK, -0.305), (0.166, 0.18, 0.48), cast, 0.021, p.sand_cast)
        bar("Stay", (x, 0.26, -0.62), (x, TRACK, -0.09), 0.115, 0.115, rail)
        for dx in (-0.124, 0.124):
            pin(p, (x + dx, TRACK, -0.51), 0.043, (0, 0, 1))
        ring("Guide bush", (x, TRACK, 0), 0.154, 0.079, 0.2, p.sand_cast, RIGHT, edge=p.wear)
        for dx in (-0.10, 0.10):
            ring("Packing", (x + dx, TRACK, 0), 0.134, 0.078, 0.04, p.black, RIGHT, edge=p.wear)
        cylinder("Oil cup", (x, TRACK, 0.17), 0.057, 0.071, p.black, sides=8, edge=p.sand_cast)
        cylinder("Oiler lid", (x, TRACK, 0.21), 0.069, 0.025, p.wear, sides=8)


def build_wheel(p):
    from core.ironwork import cylinder, extrude, flywheel

    flywheel(p, (0, 0, 0), 0.56, spokes=6, metal=p.sand_cast)
    # Counterweight on the opposite side of the throw.
    outline = [(-r * cos(i * 0.12), r * sin(i * 0.12))
               for r, steps in ((0.43, range(-5, 6)), (0.205, range(5, -6, -1)))
               for i in steps]
    extrude("Balance iron", (0, -0.053, 0), outline, 0.081, p.black, 0.012, p.sand_cast)
    cylinder("Crank seat", (THROW, -0.046, 0), 0.108, 0.105, p.honed, FRONT, edge=p.wear)


def build_pin(p):
    from core.ironwork import cylinder, pin

    cylinder("Wrist pin", (0, -0.134, 0), 0.055, 0.275, p.black, FRONT)
    cylinder("Roller", (0, TRACK + 0.095, 0), 0.073, 0.14, p.burnished, FRONT)
    pin(p, (0, -0.267, 0), 0.106)


def build_slider(p):
    from core.ironwork import box, cylinder, ring

    for side in (-1, 1):
        x = side * 0.12
        box("Slot cheek", (x, 0, 0), (0.084, 0.114, 0.82), p.honed, 0.013, p.wear)
        box("Bearing strip", (side * 0.081, 0, 0), (0.012, 0.118, 0.79), p.wear, 0.003)
        box("Bridge", (0, 0, side * 0.431), (0.338, 0.14, 0.077), p.black, 0.012, p.sand_cast)
        cylinder("Ram", (side * 0.69, 0, 0), 0.072, 1.11, p.burnished, RIGHT, sides=96)
        ring("Gland", (side * 0.19, 0, 0), 0.108, 0.07, 0.084, p.black, RIGHT, edge=p.sand_cast)
        cylinder("Thrust pad", (side * 1.265, 0, 0), 0.114, 0.08, p.sand_cast, RIGHT, 12, edge=p.wear)


ROLLER = Part("Roller", build_pin, {"foot": Socket("pin", axis=FRONT)})
CRANK = Part("Crank", build_wheel, {
    "hub": Socket("shaft", axis=FRONT),
    "throw": Socket("pin", (THROW, -0.095, 0), FRONT),
}, (Joint("throw", ROLLER, "foot"),))
SLIDER = Part("Slider", build_slider, {
    "guide": Socket("slide", axis=RIGHT),
    "output": Socket("ram", (1.305, 0, 0), RIGHT),
})


def yoke(drive: Spin = DRIVE) -> Part:
    """The pin's X projection is exactly the displacement of the slider."""
    return Part("Scotch yoke", build_stand, {
        "foot": Socket("base", (0, 0, -0.73)),
        "axle": Socket("shaft", axis=FRONT),
        "track": Socket("slide", (0, TRACK, 0), RIGHT),
    }, (
        Joint("axle", CRANK, "hub", drive),
        Joint("track", SLIDER, "guide", Stroke(2 * THROW, drive)),
    ))


def isolated(joint: Joint) -> Part:
    """Give a single moving part its normal drive but no visible stand."""
    return Part("Test fixture", None, {joint.socket: joint.child.sockets[joint.via]}, (joint,))


YOKE = yoke()
EXAMPLES = {
    "crank": isolated(YOKE.joints[0]),
    "slider": isolated(YOKE.joints[1]),
    "yoke": YOKE,
    "piston": piston(),
    "spring": piston(spring_only=True),
    "geneva-star": star_plate(),
    "geneva-table": station_table(),
    "geneva-ring": ring_drive(),
}


def _study_modules():
    """Load optional study modules without requiring every doodad to exist yet."""
    for name in ("governor", "bellows", "hammer", "gears", "slider_crank"):
        try:
            module = import_module(f".{name}", __package__)
        except ModuleNotFoundError as exc:
            if exc.name not in {f"{__package__}.{name}", name}:
                raise
            continue
        EXAMPLES.update(getattr(module, "STUDIES", {}))


_study_modules()

from .helve import STUDIES as HELVE_STUDIES
EXAMPLES.update(HELVE_STUDIES)

from .pipe_studies import STUDIES as PIPE_STUDIES
EXAMPLES.update(PIPE_STUDIES)
