"""Two-ball centrifugal governors. Each study is a frozen still, not a loop."""

from dataclasses import dataclass
from math import atan2, cos, hypot, pi, sin, tau

from . import Joint, Part, Socket, Spin

UP = (0, 0, 1)
HINGE_LEFT = (0, 1, 0)
HINGE_RIGHT = (0, -1, 0)
STILL = Spin(offset=0)
SHAFT_Y = 0.02
SPIN_GAP = 0.04
WATT_DRIVE_TEETH = 14
WATT_PINION_TEETH = 12


def _rotate_y(point, angle):
    x, y, z = point
    c, s = cos(angle), sin(angle)
    return (x * c + z * s, y, -x * s + z * c)


@dataclass(frozen=True)
class Spec:
    """One governor construction. Angles are radians from the hanging vertical."""

    key: str
    hinge_z: float
    hinge_x: float
    arm: float
    attach: float
    link: float
    collar_r: float
    ball_r: float
    shaft_r: float
    rest: float
    still: float
    loaded: bool = False
    lug_z: float = 0.0

    def hinge(self, side):
        """Right ball is side +1."""
        return (side * self.hinge_x, SHAFT_Y, self.hinge_z)

    def hinge_axis(self, side):
        return HINGE_RIGHT if side > 0 else HINGE_LEFT

    def along_arm(self, side, alpha, distance):
        hx, hy, hz = self.hinge(side)
        return (hx + side * distance * sin(alpha), hy, hz - distance * cos(alpha))

    def ball(self, side, alpha):
        return self.along_arm(side, alpha, self.arm)

    def attach_pin(self, side, alpha):
        return self.along_arm(side, alpha, self.attach)

    def collar_pin(self, side, sleeve_z):
        _, hy, _ = self.hinge(side)
        return (side * self.collar_r, hy, sleeve_z + self.lug_z)

    def sleeve_z(self, alpha):
        """Sleeve origin that keeps both links at their built length."""
        heights = []
        for side in (-1, 1):
            ux, uy, uz = self.attach_pin(side, alpha)
            cx, cy, _ = self.collar_pin(side, 0.0)
            reach = hypot(ux - cx, uy - cy)
            if reach >= self.link:
                raise ValueError(f"{self.key} link cannot reach the collar at {alpha:.3f} rad")
            heights.append(uz - (self.link ** 2 - reach ** 2) ** 0.5 - self.lug_z)
        if abs(heights[0] - heights[1]) > 1e-9:
            raise ValueError(f"{self.key} collar pins disagree")
        return heights[0]

    def link_roll(self, side, alpha, sleeve_z):
        """Aim a link that hangs along local -Z at the matching collar pin."""
        upper = self.attach_pin(side, alpha)
        lower = self.collar_pin(side, sleeve_z)
        delta = (lower[0] - upper[0], lower[1] - upper[1], lower[2] - upper[2])
        local = _rotate_y(delta, alpha if side > 0 else -alpha)
        if side > 0:
            return atan2(local[0], -local[2])
        return atan2(-local[0], -local[2])

    def link_tip(self, side, alpha, sleeve_z, roll=None):
        if roll is None:
            roll = self.link_roll(side, alpha, sleeve_z)
        if side > 0:
            hung = (self.link * sin(roll), 0.0, -self.link * cos(roll))
            swung = _rotate_y(hung, -alpha)
        else:
            hung = (-self.link * sin(roll), 0.0, -self.link * cos(roll))
            swung = _rotate_y(hung, alpha)
        upper = self.attach_pin(side, alpha)
        return (upper[0] + swung[0], upper[1] + swung[1], upper[2] + swung[2])


WATT = Spec(
    key="governor-watt",
    hinge_z=1.42, hinge_x=0.058, arm=0.80, attach=0.48, link=0.64,
    collar_r=0.125, ball_r=0.162, shaft_r=0.046,
    rest=16 * pi / 180, still=44 * pi / 180,
)
PORTER = Spec(
    key="governor-porter",
    hinge_z=1.28, hinge_x=0.062, arm=0.62, attach=0.62, link=0.54,
    collar_r=0.31, ball_r=0.142, shaft_r=0.048,
    rest=18 * pi / 180, still=44 * pi / 180, loaded=True, lug_z=0.02,
)


def ball_spin(spec, alpha=None):
    """Orbit radius, ball radius and ball height for the frozen still pose."""
    alpha = spec.still if alpha is None else alpha
    ball = spec.ball(1, alpha)
    return hypot(ball[0], ball[1] - SHAFT_Y), spec.ball_r, ball[2]


def ball_swing(spec):
    """Radial and vertical band the balls occupy from rest to the still pose."""
    rest_orbit, ball_r, rest_z = ball_spin(spec, spec.rest)
    still_orbit, _, still_z = ball_spin(spec, spec.still)
    return (
        min(rest_orbit, still_orbit) - ball_r,
        max(rest_orbit, still_orbit) + ball_r,
        min(rest_z, still_z) - ball_r,
        max(rest_z, still_z) + ball_r,
    )


def box_clears_ball_spin(spec, center, size, gap=SPIN_GAP):
    """True when a stand box stays inside or outside the ball swing band."""
    inner, outer, z0, z1 = ball_swing(spec)
    cx, cy, cz = center
    sx, sy, sz = size
    if cz + sz / 2 < z0 - gap or cz - sz / 2 > z1 + gap:
        return True
    inner -= gap
    outer += gap
    nearest_x = min(max(0.0, cx - sx / 2), cx + sx / 2)
    nearest_y = min(max(SHAFT_Y, cy - sy / 2), cy + sy / 2)
    nearest = hypot(nearest_x, nearest_y - SHAFT_Y)
    farthest = max(
        hypot(x, y - SHAFT_Y)
        for x in (cx - sx / 2, cx, cx + sx / 2)
        for y in (cy - sy / 2, cy, cy + sy / 2)
    )
    return farthest <= inner or nearest >= outer


def check_spec(spec):
    rest_z = spec.sleeve_z(spec.rest)
    still_z = spec.sleeve_z(spec.still)
    if still_z <= rest_z + 0.04:
        raise ValueError(f"{spec.key} still collar is not lifted")
    for side in (-1, 1):
        ball = spec.ball(side, spec.still)
        if abs(ball[0]) < spec.ball_r + spec.shaft_r + 0.04:
            raise ValueError(f"{spec.key} ball hits the shaft")
        tip = spec.link_tip(side, spec.still, still_z)
        pin = spec.collar_pin(side, still_z)
        miss = hypot(tip[0] - pin[0], tip[1] - pin[1], tip[2] - pin[2])
        if miss > 1e-8:
            raise ValueError(f"{spec.key} link misses the collar by {miss}")
        rest_ball = spec.ball(side, spec.rest)
        if abs(ball[0]) <= abs(rest_ball[0]) + 0.08:
            raise ValueError(f"{spec.key} still balls are not partway out")
    return still_z, rest_z


def flyball(name, center, radius, mat, edge=None):
    from core.ironwork import mesh

    rings, sides = 10, 16
    verts = [(0.0, 0.0, radius)]
    for i in range(1, rings):
        v = pi * i / rings
        for j in range(sides):
            u = tau * j / sides
            verts.append((radius * sin(v) * cos(u), radius * sin(v) * sin(u), radius * cos(v)))
    verts.append((0.0, 0.0, -radius))
    faces = []
    for j in range(sides):
        faces.append((0, 1 + j, 1 + (j + 1) % sides))
    for i in range(rings - 2):
        a = 1 + i * sides
        b = a + sides
        for j in range(sides):
            n = (j + 1) % sides
            faces.append((a + j, b + j, b + n, a + n))
    south = 1 + (rings - 1) * sides
    last = south - sides
    for j in range(sides):
        faces.append((south, last + (j + 1) % sides, last + j))
    return mesh(name, verts, faces, mat, center, 0.003, edge)


# Stand boxes that can share height with the spinning balls. Low beds, gears
# and head yokes sit outside that band and are omitted.
WATT_POST_X = 0.98
WATT_POST = (0.09, 0.10, 2.40)
PORTER_COLUMN = ((0.12, 1.06, 0.34), (0.10, 0.10, 2.08))
STAND_BOXES = {
    "governor-watt": (
        ("Left post", (-WATT_POST_X, 0.10, 0.32), WATT_POST),
        ("Right post", (WATT_POST_X, 0.10, 0.32), WATT_POST),
    ),
    "governor-porter": (("Rear column",) + PORTER_COLUMN,),
}


def check_stand(spec):
    for name, center, size in STAND_BOXES[spec.key]:
        if not box_clears_ball_spin(spec, center, size):
            raise ValueError(f"{spec.key} {name} enters the ball spin path")
    return True


def _watt_stand(p):
    from core.ironwork import FRONT, UP as VERT, box, cylinder, pin, ring

    box("Bed", (0.0, 0.06, -0.92), (2.22, 0.88, 0.10), p.black, 0.022, p.iron)
    box("Front lip", (0.0, -0.36, -0.89), (2.16, 0.055, 0.046), p.iron)
    for side in (-1, 1):
        x = side * WATT_POST_X
        box("Foot", (x, 0.10, -0.84), (0.26, 0.34, 0.08), p.iron, 0.014, p.black)
        box("Outer post", (x, 0.10, 0.32), WATT_POST, p.iron, 0.014, p.black)
        pin(p, (x, -0.06, -0.78), 0.046, VERT)
    box("Lower bridge", (0.0, 0.10, -0.58), (1.86, 0.22, 0.08), p.black, 0.014, p.iron)
    ring("Thrust cup", (0, SHAFT_Y, -0.50), 0.12, 0.05, 0.06, p.iron, VERT, edge=p.wear)
    cylinder("Lower journal", (0, SHAFT_Y, -0.43), 0.070, 0.10, p.black, VERT, edge=p.iron)
    box("Head yoke", (0.0, 0.10, 1.50), (2.06, 0.16, 0.09), p.black, 0.014, p.iron)
    ring("Top bearing", (0, SHAFT_Y, 1.50), 0.11, 0.05, 0.10, p.iron, VERT, edge=p.wear)
    cylinder("Drive shaft", (0.52, -0.04, -0.50), 0.034, 0.52, p.wear, (1, 0, 0), 16, 0.004)
    cylinder("Drive journal", (0.34, -0.04, -0.50), 0.058, 0.08, p.black, (1, 0, 0), edge=p.iron)
    box("Drive bracket", (0.34, -0.04, -0.64), (0.10, 0.14, 0.16), p.iron, 0.01, p.black)
    ring("Drive gear", (0.16, -0.04, -0.50), 0.148, 0.038, 0.042, p.iron, (-1, 0, 0),
         0.003, p.wear, teeth=WATT_DRIVE_TEETH, taper=0.68)
    cylinder("Drive hub", (0.20, -0.04, -0.50), 0.050, 0.046, p.black, (1, 0, 0), edge=p.iron)
    ring("Spindle pinion", (0, SHAFT_Y, -0.34), 0.132, 0.048, 0.040, p.iron, VERT,
         0.003, p.wear, teeth=WATT_PINION_TEETH, taper=0.68)
    cylinder("Pinion hub", (0, SHAFT_Y, -0.30), 0.056, 0.036, p.black, VERT, edge=p.iron)
    pin(p, (0.80, -0.04, -0.50), 0.044, FRONT)


def _porter_stand(p):
    from core.ironwork import FRONT, UP as VERT, bar, box, cylinder, pin, ring

    box("Plinth", (0.04, 0.34, -0.78), (1.36, 1.52, 0.14), p.black, 0.026, p.iron)
    box("Plinth lip", (0.04, -0.40, -0.74), (1.30, 0.06, 0.05), p.iron)
    cylinder("Pedestal", (0, 0.10, -0.58), 0.22, 0.28, p.iron, VERT, 20, 0.012, p.black)
    ring("Thrust cup", (0, SHAFT_Y, -0.42), 0.15, 0.052, 0.08, p.black, VERT, edge=p.wear)
    cylinder("Lower journal", (0, SHAFT_Y, -0.32), 0.086, 0.14, p.iron, VERT, edge=p.wear)
    box("Column foot", (0.12, 1.06, -0.68), (0.24, 0.24, 0.08), p.iron, 0.014, p.black)
    box("Rear column", PORTER_COLUMN[0], PORTER_COLUMN[1], p.black, 0.014, p.iron)
    box("Head arm", (0.06, 0.52, 1.38), (0.16, 1.12, 0.10), p.black, 0.014, p.iron)
    ring("Top bearing", (0, SHAFT_Y, 1.38), 0.12, 0.052, 0.11, p.iron, VERT, edge=p.wear)
    for x in (-0.46, 0.50):
        pin(p, (x, -0.24, -0.68), 0.05, VERT)
        pin(p, (x, 0.92, -0.68), 0.05, VERT)
    cylinder("Pulley drum", (0, SHAFT_Y, -0.58), 0.20, 0.10, p.iron, VERT, 28, 0.01, p.wear)
    ring("Pulley groove", (0, SHAFT_Y, -0.58), 0.205, 0.16, 0.04, p.black, VERT, edge=p.iron)
    bar("Stay", (-0.46, 0.84, -0.62), (0.50, 0.84, -0.62), 0.07, 0.07, p.iron)
    pin(p, (0, -0.08, -0.58), 0.055, FRONT)


def _spindle_builder(spec, shaft_top, shaft_bot, stop_z):
    def build(p):
        from core.ironwork import UP as VERT, box, cylinder, pin, ring

        mid = (shaft_top + shaft_bot) / 2
        cylinder("Spindle", (0, SHAFT_Y, mid), spec.shaft_r, shaft_top - shaft_bot,
                 p.wear, VERT, 20, 0.004)
        cylinder("Head boss", (0, SHAFT_Y, spec.hinge_z), 0.078, 0.10, p.black, VERT, edge=p.iron)
        box("Open head", (0, SHAFT_Y, spec.hinge_z),
            (spec.hinge_x * 2 + 0.18, 0.12, 0.065), p.iron, 0.01, p.wear)
        for side in (-1, 1):
            hx, hy, hz = spec.hinge(side)
            cylinder("Hinge boss", (hx, hy, hz), 0.046, 0.068, p.black, spec.hinge_axis(side),
                     14, 0.005, p.iron)
            pin(p, (hx, hy - 0.05, hz), 0.040, spec.hinge_axis(side))
        ring("Upper stop", (0, SHAFT_Y, spec.hinge_z - 0.16), 0.07, spec.shaft_r + 0.004, 0.03,
             p.black, VERT, edge=p.iron)
        ring("Lower stop", (0, SHAFT_Y, stop_z), 0.072, spec.shaft_r + 0.004, 0.028,
             p.black, VERT, edge=p.iron)
        cylinder("Spindle foot", (0, SHAFT_Y, shaft_bot + 0.04), 0.06, 0.10, p.black, VERT, edge=p.iron)

    return build


def _arm_builder(spec, side):
    def build(p):
        from core.ironwork import bar, cylinder, pin

        axis = spec.hinge_axis(side)
        cylinder("Hinge eye", (0, 0, 0), 0.046, 0.07, p.black, axis, 14, 0.005, p.iron)
        bar("Ball arm", (0, 0, -0.04), (0, 0, -spec.arm + spec.ball_r * 0.55),
            0.052, 0.048, p.iron, 0.008, p.wear)
        cylinder("Ball neck", (0, 0, -spec.arm + spec.ball_r * 0.72), 0.038, 0.08, p.black, UP,
                 12, 0.004, p.iron)
        flyball("Flyball", (0, 0, -spec.arm), spec.ball_r, p.iron, p.wear)
        if spec.attach < spec.arm - 0.02:
            cylinder("Link eye", (0, 0, -spec.attach), 0.040, 0.062, p.black, axis, 12, 0.004, p.iron)
            pin(p, (0, -0.046, -spec.attach), 0.036, axis)
        else:
            cylinder("Ball pin boss", (0, -0.02, -spec.arm), 0.044, 0.05, p.black, axis, 12, 0.004)
            pin(p, (0, -0.058, -spec.arm), 0.038, axis)

    return build


def _link_builder(spec, side):
    def build(p):
        from core.ironwork import cylinder, rod

        axis = spec.hinge_axis(side)
        cylinder("Upper eye", (0, 0, 0), 0.038, 0.058, p.black, axis, 12, 0.004, p.iron)
        rod("Collar link", (0, 0, -0.04), (0, 0, -spec.link + 0.04),
            0.026 if spec.loaded else 0.022, p.iron, p.wear)
        cylinder("Lower eye", (0, 0, -spec.link), 0.036, 0.056, p.black, axis, 12, 0.004, p.iron)

    return build


def _collar_builder(spec):
    def build(p):
        from core.ironwork import UP as VERT, box, cylinder, pin, ring

        ring("Sliding sleeve", (0, SHAFT_Y, 0), 0.092, spec.shaft_r + 0.006, 0.11, p.iron, VERT,
             edge=p.wear)
        ring("Sleeve lip", (0, SHAFT_Y, 0.06), 0.108, spec.shaft_r + 0.006, 0.028, p.black, VERT,
             edge=p.iron)
        if spec.loaded:
            cylinder("Deadweight", (0, SHAFT_Y, 0.20), 0.248, 0.28, p.iron, VERT, 28, 0.014, p.wear)
            ring("Weight band", (0, SHAFT_Y, 0.20), 0.255, 0.21, 0.05, p.black, VERT, edge=p.iron)
            cylinder("Weight cap", (0, SHAFT_Y, 0.355), 0.16, 0.05, p.black, VERT, edge=p.iron)
            lug_reach = 0.72
        else:
            lug_reach = 0.80
        for side in (-1, 1):
            x = side * spec.collar_r
            _, hy, _ = spec.hinge(side)
            box("Link lug", (x * lug_reach, hy, spec.lug_z), (0.14 if spec.loaded else 0.08, 0.08, 0.07),
                p.black, 0.01, p.iron)
            cylinder("Lug pin", (x, hy, spec.lug_z), 0.034, 0.07, p.wear, spec.hinge_axis(side), 12)
            pin(p, (x, hy - 0.05, spec.lug_z), 0.034, spec.hinge_axis(side))

    return build


@dataclass(frozen=True)
class CollarLift:
    """Hold the sleeve at the still height. Travel is along the spindle."""

    rest_z: float
    still_z: float

    def displacement(self, phase):
        return self.still_z - self.rest_z


STANDS = {
    "governor-watt": (_watt_stand, -0.97, 1.56, -0.52),
    "governor-porter": (_porter_stand, -0.85, 1.44, -0.50),
}


def assemble(spec: Spec) -> Part:
    still_z, rest_z = check_spec(spec)
    check_stand(spec)
    stand, foot, shaft_top, shaft_bot = STANDS[spec.key]
    arms = {}
    for side, name in ((-1, "left"), (1, "right")):
        axis = spec.hinge_axis(side)
        link = Part(f"{spec.key} {name} link", _link_builder(spec, side), {
            "upper": Socket("pin", axis=axis),
            "lower": Socket("pin", (0, 0, -spec.link), axis),
        })
        arms[name] = Part(f"{spec.key} {name} arm", _arm_builder(spec, side), {
            "hinge": Socket("pin", axis=axis),
            "link": Socket("pin", (0, 0, -spec.attach), axis),
            "ball": Socket("pin", (0, 0, -spec.arm), axis),
        }, (
            Joint("link", link, "upper", roll=spec.link_roll(side, spec.still, still_z)),
        ))
    collar = Part(f"{spec.key} collar", _collar_builder(spec), {
        "slide": Socket("slide", (0, SHAFT_Y, 0), UP),
        "lug-left": Socket("pin", (-spec.collar_r, spec.hinge(-1)[1], spec.lug_z), HINGE_LEFT),
        "lug-right": Socket("pin", (spec.collar_r, spec.hinge(1)[1], spec.lug_z), HINGE_RIGHT),
    })
    spindle = Part(f"{spec.key} spindle", _spindle_builder(spec, shaft_top, shaft_bot, rest_z - 0.14), {
        "hub": Socket("shaft", (0, SHAFT_Y, -0.28), UP),
        "hinge-left": Socket("pin", spec.hinge(-1), spec.hinge_axis(-1)),
        "hinge-right": Socket("pin", spec.hinge(1), spec.hinge_axis(1)),
        "collar": Socket("slide", (0, SHAFT_Y, rest_z), UP),
    }, (
        Joint("hinge-left", arms["left"], "hinge", roll=spec.still),
        Joint("hinge-right", arms["right"], "hinge", roll=spec.still),
        Joint("collar", collar, "slide", CollarLift(rest_z, still_z)),
    ))
    return Part(spec.key, stand, {
        "foot": Socket("base", (0, 0.06, foot)),
        "drive": Socket("shaft", (0, SHAFT_Y, -0.28), UP),
    }, (
        Joint("drive", spindle, "hub", STILL),
    ))


SPECS = {WATT.key: WATT, PORTER.key: PORTER}
STUDIES = {key: assemble(spec) for key, spec in SPECS.items()}
