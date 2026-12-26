"""A forged crank and pinned connecting rod drive a spring-loaded plunger."""

from dataclasses import dataclass, replace
from math import asin, cos, sin, sqrt

from . import Joint, Part, Socket, Spin, Spring

FRONT = (0, -1, 0)
AXLE = -1.20
THROW = 0.245
ROD = 0.80
SEAT = 0.31
CROWN = 0.82
DRIVE = Spin(offset=0.70)


@dataclass(frozen=True)
class Lift:
    drive: Spin

    def displacement(self, phase):
        # The wrist stays on the guide axis. The rod's vertical projection
        # shortens as the crank pin moves to either side.
        t = self.drive.angle(phase)
        x = THROW * sin(t)
        return THROW * cos(t) + sqrt(ROD**2 - x**2) - ROD


@dataclass(frozen=True)
class RodSwing:
    drive: Spin

    def angle(self, phase):
        # The rod is parented at the rotating crank pin. Cancel the parent's
        # angle before tipping the rod back toward the vertical guide.
        t = self.drive.angle(phase)
        return -t - asin(THROW * sin(t) / ROD)


def stand(p):
    from ironwork import FRONT, UP, bar, box, cylinder, extrude, pin, ring

    from types import SimpleNamespace
    cast, rain, _ = p.seam_finishes
    fasteners = SimpleNamespace(black=cast, wear=p.wear)

    box("Sole plate", (0, 0.12, -1.79), (2.03, 0.94, 0.13), rain, 0.032, p.sand_cast)
    box("Machined lip", (0, -0.334, -1.765), (1.98, 0.062, 0.06), p.sand_cast)
    extrude("Bearing pedestal", (0, 0.4, AXLE),
            [(-0.32, -0.53), (0.32, -0.53), (0.14, 0.04), (0, 0.15), (-0.14, 0.04)],
            0.243, cast, 0.021, p.black)
    cylinder("Hub housing", (0, 0.36, AXLE), 0.165, 0.24, cast, FRONT, edge=p.sand_cast)
    box("Bearing foot", (0, 0.295, -1.68), (0.77, 0.48, 0.12), cast, 0.019, p.sand_cast)
    for x in (-0.298, 0.298):
        pin(fasteners, (x, 0.147, -1.61), 0.066, UP)
    ring("Upper crosshead", (0, 0, CROWN + 0.105), 0.39, 0.104, 0.175,
         cast, bevel=0.022, edge=p.black)
    ring("Spring abutment", (0, 0, CROWN + 0.02), 0.36, 0.104, 0.04, cast, edge=p.wear)
    ring("Guide bush", (0, 0, CROWN + 0.218), 0.204, 0.099, 0.11, cast, edge=p.sand_cast)
    ring("Wiper", (0, 0, CROWN + 0.278), 0.155, 0.097, 0.036, p.sand_cast, edge=p.wear)
    for x in (-0.206, 0.206):
        for y in (-0.206, 0.206):
            pin(fasteners, (x, y, CROWN + 0.195), 0.047, UP)
    for side in (-1, 1):
        x = side * 0.845
        foot = (x, 0.20, -1.63)
        knee = (x, 0.20, -0.59)
        head = (side * 0.57, 0.125, 0.92)
        box("Hold down", (x, 0.114, -1.655), (0.315, 0.82, 0.145), cast, 0.02, p.black)
        for y in (-0.194, 0.425):
            pin(fasteners, (x, y, -1.575), 0.072, UP)
        bar("Standard", foot, knee, 0.19, 0.205, rain, 0.024, p.black)
        bar("Raking standard", knee, head, 0.185, 0.21, rain, 0.023, p.black)
        bar("Web rib", (x, 0.096, -0.57), (head[0], 0.021, 0.89), 0.064, 0.046, rain)
        bar("Toe brace", (x, -0.08, -1.61), (x, 0.155, -1.20), 0.12, 0.11, rain)
        for z in (-1.48, -0.59):
            box("Retaining band", (x, 0.20, z), (0.236, 0.25, 0.14), rain, edge=p.sand_cast)
            pin(fasteners, (x, 0.07, z), 0.052)
        box("Yoke arm", (side * 0.464, 0.091, 0.922), (0.42, 0.352, 0.168),
            cast, 0.027, p.black)
        pin(fasteners, (head[0], head[1], 1.02), 0.096, UP)
        pin(fasteners, (head[0], -0.093, 0.92), 0.056)


def crank(p):
    from ironwork import FRONT, cylinder, extrude, pin, ring

    # Run behind the rod so it can fold back over the shaft at bottom dead center.
    cylinder("Drive spindle", (0, 0.246, 0), 0.074, 0.224, p.honed, FRONT)
    extrude("Crank arm", (0, 0.17, 0),
            [(-0.093, -0.22), (0.093, -0.22), (0.071, THROW), (-0.071, THROW)],
            0.102, p.sand_cast, 0.012, p.wear)
    # A flared heel balances the big end and keeps the short arm visible
    # when the connecting rod crosses in front of the drive spindle.
    extrude("Balance heel", (0, 0.17, 0),
            [(-0.085, -0.148), (-0.135, -0.267), (-0.076, -0.302),
             (0.076, -0.302), (0.135, -0.267), (0.085, -0.148)],
            0.126, p.black, 0.013, p.sand_cast)
    for x in (-0.061, 0.061):
        cylinder("Heel rivet", (x, 0.10, -0.232), 0.027, 0.026, p.sand_cast, FRONT, 8, 0.004, p.wear)
    cylinder("Shaft boss", (0, 0.17, 0), 0.102, 0.124, p.black, FRONT, edge=p.sand_cast)
    ring("Key washer", (0, 0.104, 0), 0.083, 0.047, 0.025, p.sand_cast, FRONT, edge=p.wear)
    cylinder("Recessed shaft nut", (0, 0.089, 0), 0.052, 0.043, p.wear, FRONT, 6)
    cylinder("Crank cheek", (0, 0.166, THROW), 0.085, 0.12, p.sand_cast, FRONT, edge=p.black)
    cylinder("Crank pin", (0, 0.055, THROW), 0.048, 0.284, p.honed, FRONT)
    pin(p, (0, -0.091, THROW), 0.073)


def connecting_rod(p):
    from ironwork import FRONT, box, extrude, ring

    # A narrow forged web with flared shoulders leaves both pivots readable.
    edge = [(0.084, 0.05), (0.052, 0.16), (0.046, ROD - 0.14), (0.067, ROD - 0.05)]
    outline = edge + [(-x, z) for x, z in reversed(edge)]
    extrude("Connecting rod", (0, 0, 0), outline, 0.098, p.sand_cast, 0.012, p.wear)
    box("Web rib", (0, -0.049, ROD / 2), (0.042, 0.021, ROD - 0.24),
        p.black, 0.009, p.sand_cast)
    for z, radius in ((0, 0.104), (ROD, 0.087)):
        ring("Rod eye", (0, 0, z), radius, 0.049, 0.14, p.sand_cast, FRONT, edge=p.wear)
        ring("Eye bushing", (0, 0, z), 0.065, 0.049, 0.155, p.black, FRONT, 0.004)


def plunger(p):
    from ironwork import FRONT, box, cylinder, pin, ring

    for side in (-1, 1):
        y = side * 0.124
        cylinder("Fork eye", (0, y, 0), 0.084, 0.058, p.black, FRONT, edge=p.sand_cast)
        box("Clevis", (0, y, 0.124), (0.133, 0.058, 0.257), p.sand_cast, edge=p.black)
    pin(p, (0, -0.166, 0), 0.062)
    cylinder("Cross pin", (0, 0, 0), 0.047, 0.343, p.black, FRONT)
    cylinder("Plunger head", (0, 0, SEAT - 0.102), 0.173, 0.094, p.black, edge=p.sand_cast)
    cylinder("Spring pan", (0, 0, SEAT - 0.043), 0.367, 0.086, p.sand_cast, sides=48, edge=p.wear)
    ring("Raised pan lip", (0, 0, SEAT), 0.374, 0.344, 0.056, p.black, edge=p.sand_cast)
    cylinder("Polished guide", (0, 0, SEAT + 0.766), 0.091, 1.54, p.honed, sides=96)
    cylinder("Output pad", (0, 0, SEAT + 1.56), 0.156, 0.083, p.sand_cast, edge=p.wear)


COIL = Spring(("guide", "pan"), ("crown",), diameter=0.58, wire=0.088,
              turns=5, relaxed=1.18, compressed=0.65, finish="satin")
LINK = Part("Connecting rod", connecting_rod, {
    "big_end": Socket("pin", axis=FRONT),
    "wrist": Socket("pin", (0, 0, ROD), FRONT),
})


def piston(drive=DRIVE, spring_only=False):
    slider = Part("Plunger", None if spring_only else plunger, {
        "axis": Socket("slide"),
        "pan": Socket("spring", (0, 0, SEAT)),
        "pin": Socket("pin", axis=FRONT),
        "output": Socket("ram", (0, 0, SEAT + 1.6015)),
    })
    joints = (Joint("guide", slider, "axis", Lift(drive)),)
    if not spring_only:
        arm = Part("Drive crank", crank, {
            "hub": Socket("shaft", axis=FRONT),
            "throw": Socket("pin", (0, 0, THROW), FRONT),
        }, (Joint("throw", LINK, "big_end", RodSwing(drive)),))
        joints += (Joint("shaft", arm, "hub", drive),)
    coil = COIL if spring_only else replace(COIL, finish="honed_wire")
    return Part("Spring piston", None if spring_only else stand, {
        "foot": Socket("base", (0, 0, -1.855)),
        "shaft": Socket("shaft", (0, 0, AXLE), FRONT),
        "guide": Socket("slide", (0, 0, AXLE + ROD)),
        "crown": Socket("spring", (0, 0, CROWN)),
    }, joints, (coil,))
