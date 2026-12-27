"""Slider-cranks. The in-line ram is round and the bed ram is square. Local +X is travel, +Z is transverse, -Y faces out.
Lengths are tiles between axes, angles radians, phase in turns. A mounting
fixture turns this same mechanism upright or face up. No force simulation.
"""
from dataclasses import dataclass
from functools import partial
from math import asin, cos, isfinite, pi, sin, sqrt, tau

from . import Joint, Part, Socket, Spin

FRONT = (0, -1, 0)
RIGHT = (1, 0, 0)
ROD_Y = -.195
EYE = .139
RAM = .18
GUIDE = .40


@dataclass(frozen=True)
class Design:
    r: float
    length: float
    offset: float = 0
    form: str = "arm"
    layout: str = "inline"
    phase: float = .20

    def __post_init__(self):
        if not all(map(isfinite, (self.r, self.length, self.offset, self.phase))):
            raise ValueError("use finite dimensions and phase")
        if self.r <= 0 or self.length <= 0 or self.r > self.length / 2:
            raise ValueError("positive crank required, at most half the rod length")
        if self.form not in ("arm", "disc", "wheel") or self.layout not in (
                "inline", "upright", "bed"):
            raise ValueError("unknown crank form or mounting")
        if abs(self.offset) >= self.length - self.r:
            raise ValueError("guide offset binds at maximum transverse reach")
        # Continuous swept bounds, independent of phase. The closest wrist
        # center to the axle is L-r (internal tangency). Keep the entire
        # wrist boss outside even the rim. The ram extends only towards +X.
        if self.r < .35 or self.length - self.r < self.r + .32:
            raise ValueError("insufficient room for pin bosses and wrist")
        if self.high + .19 <= self.r + .14:
            raise ValueError("guide enters crank envelope")
        if self.layout == "inline" and self.offset:
            raise ValueError("choose bed or upright for a transverse offset")

    @property
    def dead_centers(self):
        return (pi + asin(self.offset / (self.length - self.r)),
                asin(self.offset / (self.length + self.r)))

    @property
    def low(self):
        return sqrt((self.length - self.r)**2 - self.offset**2)

    @property
    def high(self):
        return sqrt((self.length + self.r)**2 - self.offset**2)

    @property
    def travel(self):
        return self.high - self.low

    @property
    def guide(self):
        # Nearest lip always .21 ahead of wrist at full extension.
        return self.high + .21 + GUIDE / 2

    @property
    def ram(self):
        return self.guide + GUIDE / 2 + .51 - self.low

    def tilt(self, angle):
        return asin((self.offset - self.r * sin(angle)) / self.length)

    def wrist(self, angle):
        return self.r * cos(angle) + self.length * cos(self.tilt(angle))


@dataclass(frozen=True)
class Swing:
    d: Design
    drive: Spin

    def angle(self, phase):
        t = self.drive.angle(phase)
        return self.d.tilt(t) - t


@dataclass(frozen=True)
class Slide:
    d: Design
    drive: Spin

    def displacement(self, phase):
        return self.d.wrist(self.drive.angle(phase))


def stud(p, d, x):
    steel, washer, nut = (p.honed, p.black, p.wear) if d.layout in ("bed", "inline") else (p.iron,)*3
    from core.ironwork import cylinder
    # Pressed into a driving cheek. Rod eyes run on .049 journals inside
    # .055 bores, with .010 axial float per side to the retaining washer.
    cylinder("Journal", (x, -.173, 0), .049, .254, steel, FRONT, bevel=.003)
    cylinder("Thrust washer", (x, -.293, 0), .097, .026, washer, FRONT)
    cylinder("Locknut", (x, -.321, 0), .064, .048, nut, FRONT, 6)


def crank(d, p):
    from core.ironwork import cylinder, ring, rod
    m = p.sand_cast if d.layout in ("bed", "inline") else p.iron
    steel, edge, dark = (p.honed, p.wear, p.black) if d.layout in ("bed", "inline") else (m, None, m)
    cylinder("Input shaft", (0, .295, 0), .077, .54, steel, FRONT)
    cylinder("Shaft shoulder", (0, .133, 0), .119, .082, dark, FRONT)
    cylinder("Drive boss", (0, 0, 0), .158, .205, m, FRONT, 36, .015, edge)
    cylinder("Keyed end", (0, -.11, 0), .093, .031, steel, FRONT, 8, edge=edge)
    r = d.r
    if d.form == "arm":
        rod("Round throw", (.09, 0, 0), (r - .08, 0, 0), .085, m)
        for x in (.147, r - .129):
            cylinder("Forged neck", (x, 0, 0), .098, .056, m, RIGHT)
    else:
        if d.form == "disc":
            cylinder("Crank plate", (0, .02, 0), r + .09, .085, m, FRONT, 64)
        else:
            for i in range(6):
                t = i * tau / 6
                rod("Wheel spoke", (.115*cos(t), 0, .115*sin(t)),
                    (r*cos(t), 0, r*sin(t)), .048, m)
        ring("Fly rim", (0, 0, 0), r + .123, r - .033, .147, m, FRONT, .014, edge)
        ring("Rim lip", (0, -.076, 0), r + .119, r + .079, .025, steel, FRONT)
    cylinder("Throw boss", (r, 0, 0), .136, .206, dark, FRONT, 32, .013, edge)
    stud(p, d, r)


def connecting_rod(d, p):
    from core.ironwork import box, ring
    m = p.sand_cast if d.layout in ("bed", "inline") else p.iron
    shank, edge = (p.honed, p.wear) if d.layout in ("bed", "inline") else (m, None)
    box("Square shank", (d.length/2, 0, 0), (d.length - .18, .122, .122), shank, edge=edge)
    for x, direction in ((0, 1), (d.length, -1)):
        ring("Rod eye", (x, 0, 0), EYE, .055, .15, m, FRONT, .01, edge)
        box("Upset shoulder", (x + direction*.141, 0, 0), (.085, .14, .158), m)


def ram(d, p):
    from core.ironwork import box, cylinder
    m = p.sand_cast if d.layout in ("bed", "inline") else p.iron
    cylinder("Wrist boss", (0, 0, 0), .152, .21, m, FRONT, 32, .014)
    stud(p, d, 0)
    if d.layout == "inline":
        cylinder("Round ram", ((d.ram + .08)/2, 0, 0), RAM/2, d.ram - .08, p.burnished, RIGHT, 48, .005, p.wear)
        cylinder("Anvil collar", (d.ram - .08, 0, 0), .116, .106, p.black, RIGHT, 40, .012)
        cylinder("Striking face", (d.ram - .012, 0, 0), .13, .045, p.honed, RIGHT, 40, .006, p.wear)
        return
    steel, edge, dark = (p.honed, p.wear, p.black) if d.layout in ("bed", "inline") else (m, None, m)
    box("Square ram", ((d.ram + .08)/2, 0, 0), (d.ram - .08, RAM, RAM), steel, edge=edge)
    box("Anvil collar", (d.ram - .08, 0, 0), (.106, .231, .231), dark, .015)
    box("Striking face", (d.ram - .012, 0, 0), (.045, .259, .259), steel, edge=edge)


def guide(d, m, bolt):
    from core.ironwork import box, cylinder, ring
    x, z = d.guide, d.offset
    if d.layout == "inline":
        # The through-bore and the end flanges share the ram's X axis.
        ring("Guide sleeve", (x, 0, z), .177, RAM/2+.01, GUIDE, m, RIGHT, .009)
        for end in (-1, 1):
            ring("Bushing flange", (x+end*(GUIDE/2-.026), 0, z),
                 .202, RAM/2+.01, .052, m, RIGHT, .007, bolt)
        box("Sleeve saddle", (x, .055, z-.175), (.275, .32, .114), m, .019)
        return
    # Open .20 square passage, .010 gap all round. Guide bolts stop
    # inside the cheeks, clear of the through bore.
    for s in (-1, 1):
        box("Guide cheek", (x, 0, z + s*.153), (GUIDE, .30, .106), m)
        box("Keeper", (x, s*.146, z), (GUIDE, .092, .437), m, .016)
        for end in (-1, 1):
            cylinder("Keeper screw", (x + end*.126, -.20, z + s*.15),
                     .042, .045, bolt, FRONT, 6, .004)
    box("Saddle", (x, .268, z), (.355, .186, .41), m, .018)


def stand(d, p):
    from core.ironwork import box, cylinder, extrude, ring, rod
    m = p.sand_cast if d.layout in ("bed", "inline") else p.iron
    g, h = d.guide, d.offset
    if d.layout in ("bed", "inline"):
        m, rail, _ = p.seam_finishes
        bolt = p.wear
    else:
        bolt = rail = m
    guide(d, m, bolt)
    ring("Main bearing", (0, .355, 0), .184, .084, .32, m, FRONT, .012)
    for y in (.22, .49):
        ring("Bearing flange", (0, y, 0), .222, .086, .054, m, FRONT)
    if d.layout == "inline":
        floor = -d.r - .26
        for x, y, top in ((0, .353, -.12), (g, .155, -.14)):
            # Bearing web starts below the shaft bore.
            extrude("Pedestal", (x, y, 0),
                    [(-.30, floor), (.30, floor), (.125, top), (-.125, top)],
                    .205, m, .021)
            box("Mounting shoe", (x, y, floor), (.79, .63, .115), m, .024)
            for s in (-1, 1):
                for t in (-1, 1):
                    cylinder("Anchor", (x+s*.302, y+t*.19, floor+.07),
                             .063, .076, bolt, sides=6)
            extrude("Toe rib", (x, y-.144, 0),
                    [(-.105, floor), (.105, floor), (.034, top-.105), (-.034, top-.105)],
                    .102, m)
    elif d.layout == "upright":
        # Open elbow bracket on a vertical host plate. All ribs behind wheel.
        for z in (-.171, .171):
            rod("Raking stay", (.092, .374, z), (g, .374, h+z), .066, m)
        for x, z in ((0, 0), (g, h)):
            for s in (-1, 1):
                box("Mounting ear", (x, .418, z+s*.236), (.22, .136, .235), m, .036)
                cylinder("Bracket bolt", (x, .334, z+s*.288), .055, .055, m, FRONT, 6)
    else:
        for s in (-1, 1):
            z = s*.237
            box("Bed rail", (g/2, .437, z), (g+.72, .145, .098), rail, .016)
            box("Rail flange", (g/2, .505, z), (g+.74, .046, .156), rail)
            for x in (0, g):
                box("Cross sill", (x, .398, z), (.32, .175, .24), m, .018)
                cylinder("Bed bolt", (x, .29, s*.309), .049, .066, bolt, FRONT, 6)
        if h:
            box("Offset bolster", (g, .418, h/2), (.32, .158, abs(h)+.315), m)


def slider_crank(r, length, offset=0, *, form="arm", layout="inline",
                 phase=.20, stroke=None):
    """Build a fixture around the three links. Offset is signed transverse
    guide placement. Optional peak-to-peak stroke must agree within 1e-8 tile.
    The axial guide location and ram length follow from exact dead centers.
    """
    d = Design(r, length, offset, form, layout, phase)
    if stroke is not None and (not isfinite(stroke) or abs(d.travel - stroke) > 1e-8):
        raise ValueError("requested stroke disagrees with linkage")
    drive = Spin(offset=phase)
    rod = Part("Connecting rod", partial(connecting_rod, d), {
        "big": Socket("pin", axis=FRONT),
        "small": Socket("pin", (length, 0, 0), FRONT),
    })
    driver = Part("Crank", partial(crank, d), {
        "hub": Socket("shaft", axis=FRONT),
        "throw": Socket("pin", (r, ROD_Y, 0), FRONT),
    }, (Joint("throw", rod, "big", Swing(d, drive)),))
    slider = Part("Ram", partial(ram, d), {
        "slide": Socket("slide", axis=RIGHT),
        "wrist": Socket("pin", (0, ROD_Y, 0), FRONT),
        "output": Socket("tool", (d.ram + .0105, 0, 0), RIGHT),
    })
    machine = Part("Guide and bearing", partial(stand, d), {
        "base": Socket("mount", axis=FRONT),
        "axle": Socket("shaft", axis=FRONT),
        "track": Socket("slide", (0, 0, offset), RIGHT),
    }, (Joint("axle", driver, "hub", drive),
        Joint("track", slider, "slide", Slide(d, drive))))
    center = (d.wrist(drive.angle(0)) + d.ram - r - .14)/2
    if layout == "upright":
        seat = Socket("mount", (offset/2, 0, -center), FRONT, pi/2)
    elif layout == "bed":
        seat = Socket("mount", (-center, 0, 0))
    else:
        seat = Socket("mount", (-center, 0, .08), FRONT)
    return Part("Slider crank", None, {
        "mount": seat, "foot": Socket("base"),
    }, (Joint("mount", machine, "base"),))


DESIGNS = {
    "slider-inline": Design(.47, 1.29, phase=.682),
    "slider-bed": Design(.41, 1.19, 0, "wheel", "bed", .306),
}
STUDIES = {name: slider_crank(**vars(d)) for name, d in DESIGNS.items()}
