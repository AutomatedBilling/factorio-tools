"""Four impact-hammer stills: stamp, side ram, housed shoe, and helve mallet."""

from dataclasses import dataclass
from math import atan2, cos, hypot, sin, tau

from . import Joint, Part, Socket, Spring

FRONT = (0, -1, 0)
UP = (0, 0, 1)
RIGHT = (1, 0, 0)
LEFT = (-1, 0, 0)

# Shared coil. Finish stays satin for later; clay maps it to gray.
HAMMER_COIL = dict(diameter=0.50, wire=0.078, turns=5, finish="satin")


@dataclass(frozen=True)
class StillSlide:
    """Frozen guide pose in tiles along the parent socket axis."""

    lift: float

    def displacement(self, phase: float) -> float:
        return self.lift


@dataclass(frozen=True)
class StillSwing:
    """Frozen hinge pose in radians about the parent socket axis."""

    swing: float

    def angle(self, phase: float) -> float:
        return self.swing


@dataclass(frozen=True)
class StillTurn:
    """Frozen rotary pose in radians about the parent socket axis."""

    turn: float

    def angle(self, phase: float) -> float:
        return self.turn


def coil(lower, upper, relaxed, compressed, diameter=0.50, wire=0.078, turns=5):
    return Spring(lower, upper, diameter=diameter, wire=wire, turns=turns,
                  relaxed=relaxed, compressed=compressed, finish="satin")


def cam_outline(base, lobe, samples=40):
    """Disc with a lifting lobe on local +X, used as a slow-lift cam."""
    outline = []
    for i in range(samples):
        angle = tau * i / samples
        radius = base + lobe * max(0.0, cos(angle)) ** 1.6
        outline.append((radius * cos(angle), radius * sin(angle)))
    return outline


def snail_outline(r0, r1, rise=0.86, samples=56):
    """Helicoid / snail: radius grows, then a radial break drops back to r0."""
    outline = []
    for i in range(samples):
        t = i / samples
        if t <= rise:
            radius = r0 + (r1 - r0) * (t / rise)
        else:
            radius = r1
        angle = tau * t
        outline.append((radius * cos(angle), radius * sin(angle)))
    return outline


def c_wall(inner, outer, a0, a1, samples=28):
    """Thick circular wall from a0 to a1, leaving a window outside that arc."""
    outline = []
    for i in range(samples + 1):
        angle = a0 + (a1 - a0) * i / samples
        outline.append((outer * cos(angle), outer * sin(angle)))
    for i in range(samples + 1):
        angle = a1 - (a1 - a0) * i / samples
        outline.append((inner * cos(angle), inner * sin(angle)))
    return outline


def _align_z(axis, point):
    """Match mount.frame: shortest rotation of +Z onto axis, +X hinge for reversal."""
    ax, ay, az = axis
    length = hypot(ax, ay, az)
    ax, ay, az = ax / length, ay / length, az / length
    px, py, pz = point
    if az < -0.999999:
        return (px, -py, -pz)
    # Rodrigues from +Z to axis. Axis of rotation is +Z × target.
    kx, ky, kz = -ay, ax, 0.0
    klen = hypot(kx, ky, kz)
    if klen < 1e-12:
        return (px, py, pz)
    kx, ky, kz = kx / klen, ky / klen, kz / klen
    cosine, sine = az, klen
    cx = ky * pz - kz * py
    cy = kz * px - kx * pz
    cz = kx * py - ky * px
    dot = kx * px + ky * py + kz * pz
    return (
        px * cosine + cx * sine + kx * dot * (1 - cosine),
        py * cosine + cy * sine + ky * dot * (1 - cosine),
        pz * cosine + cz * sine + kz * dot * (1 - cosine),
    )


def _rotate_axis(axis, angle, point):
    ax, ay, az = axis
    length = hypot(ax, ay, az)
    ax, ay, az = ax / length, ay / length, az / length
    px, py, pz = point
    cosine, sine = cos(angle), sin(angle)
    cx = ay * pz - az * py
    cy = az * px - ax * pz
    cz = ax * py - ay * px
    dot = ax * px + ay * py + az * pz
    return (
        px * cosine + cx * sine + ax * dot * (1 - cosine),
        py * cosine + cy * sine + ay * dot * (1 - cosine),
        pz * cosine + cz * sine + az * dot * (1 - cosine),
    )


# --- Upright stamp ----------------------------------------------------------

STAMP_LIFT = 0.22
STAMP_GUIDE = (0.0, 0.0, 0.07)
STAMP_CROWN = (0.0, 0.0, 1.19)
STAMP_PAN = (0.0, 0.0, 0.0)
STAMP_HEAD_FACE = -0.70
STAMP_ANVIL = -0.79
STAMP_CAM = (0.66, -0.16, -0.40)
STAMP_CAM_TURN = 0.0  # lobe on +X; still pose holds the ram up after a quarter turn
STAMP_SPRING = coil(("guide", "pan"), ("crown",), relaxed=1.36, compressed=0.78)


def stamp_stand(p):
    from ironwork import FRONT as AXLE, UP as VERT, bar, box, cylinder, pin, ring

    box("Sole plate", (0.04, 0.06, -1.13), (1.78, 0.96, 0.12), p.black, 0.028, p.iron)
    box("Front lip", (0.04, -0.40, -1.10), (1.72, 0.06, 0.05), p.iron)
    box("Anvil block", (0.02, -0.04, -0.95), (0.74, 0.56, 0.32), p.iron, 0.02, p.black)
    box("Anvil face", (0.02, -0.04, STAMP_ANVIL - 0.03), (0.62, 0.46, 0.06), p.wear, 0.01, p.iron)
    ring("Anvil impact rim", (0.02, -0.04, STAMP_ANVIL + 0.012), 0.24, 0.17, 0.028,
         p.wear, VERT, 0.004, p.iron)
    cylinder("Anvil impact dish", (0.02, -0.04, STAMP_ANVIL - 0.006), 0.16, 0.018,
             p.iron, VERT, 28, 0.003, p.wear)
    cylinder("Anvil horn", (0.38, -0.04, -0.91), 0.07, 0.22, p.iron, RIGHT, 16, 0.008, p.wear)

    for side in (-1, 1):
        x = side * 0.58
        box("Standard foot", (x, 0.10, -1.01), (0.28, 0.46, 0.14), p.iron, 0.016, p.black)
        bar("Standard", (x, 0.12, -0.95), (x, 0.10, 1.16), 0.16, 0.18, p.iron, 0.02, p.black)
        bar("Rake", (x, 0.12, -0.93), (side * 0.34, 0.08, 0.13), 0.07, 0.07, p.black)
        pin(p, (x, -0.08, -0.97), 0.055, VERT)
        box("Crown joint", (x, 0.08, 1.12), (0.28, 0.34, 0.20), p.iron, 0.014, p.black)
        pin(p, (x, -0.12, 1.12), 0.058)
        pin(p, (x, 0.08, 1.24), 0.052, VERT)

    box("Crown beam", (0.0, 0.08, 1.12), (1.36, 0.30, 0.16), p.iron, 0.016, p.black)
    ring("Upper crosshead", (0, 0, 1.12), 0.36, 0.10, 0.14, p.iron, bevel=0.016, edge=p.black)
    ring("Spring abutment", STAMP_CROWN, 0.33, 0.10, 0.045, p.black, edge=p.wear)
    ring("Crown bush", (0, 0, 1.01), 0.17, 0.092, 0.10, p.black, edge=p.iron)
    ring("Lower bush", (0, 0, 0.14), 0.17, 0.092, 0.11, p.black, edge=p.iron)
    ring("Lower wiper", (0, 0, 0.21), 0.13, 0.090, 0.03, p.iron, edge=p.wear)
    for x, y in ((-0.18, -0.18), (0.18, -0.18), (-0.18, 0.18), (0.18, 0.18)):
        pin(p, (x, y, 0.99), 0.04, VERT)

    cylinder("Cam journal", STAMP_CAM, 0.11, 0.22, p.iron, AXLE, edge=p.wear)
    box("Cam pier", (STAMP_CAM[0], 0.02, -0.76), (0.28, 0.28, 0.62), p.black, 0.016, p.iron)
    box("Cam foot", (STAMP_CAM[0], -0.04, -1.01), (0.36, 0.40, 0.14), p.iron, 0.014, p.black)
    pin(p, (STAMP_CAM[0], -0.30, -0.42), 0.06)


def stamp_cam(p):
    from ironwork import FRONT as AXLE, cylinder, extrude, pin

    extrude("Lift cam", (0, 0.02, 0), cam_outline(0.24, 0.18), 0.09, p.iron, 0.01, p.wear, AXLE)
    cylinder("Cam hub", (0, 0.02, 0), 0.09, 0.14, p.black, AXLE, edge=p.iron)
    cylinder("Cam lobe shoe", (0.34, 0.02, 0), 0.07, 0.10, p.wear, AXLE, 16, 0.006, p.iron)
    pin(p, (0, -0.08, 0), 0.06)


def stamp_ram(p):
    from ironwork import box, cylinder, ring

    cylinder("Spring pan", (0, 0, -0.04), 0.33, 0.08, p.iron, sides=48, edge=p.wear)
    ring("Pan lip", (0, 0, 0.0), 0.34, 0.30, 0.05, p.black, edge=p.iron)
    cylinder("Polished guide", (0, 0, 0.62), 0.086, 1.28, p.burnished, sides=96)
    box("Tup neck", (0, 0, -0.22), (0.22, 0.20, 0.28), p.iron, 0.014, p.black)
    box("Hammer tup", (0, 0, -0.50), (0.64, 0.50, 0.40), p.iron, 0.024, p.black)
    box("Striking face", (0, 0, STAMP_HEAD_FACE + 0.03), (0.58, 0.46, 0.06), p.wear, 0.01, p.iron)
    ring("Face upset rim", (0, 0, STAMP_HEAD_FACE + 0.004), 0.27, 0.20, 0.024,
         p.wear, bevel=0.004, edge=p.iron)
    cylinder("Face impact pad", (0, 0, STAMP_HEAD_FACE + 0.012), 0.18, 0.016,
             p.iron, sides=28, bevel=0.003, edge=p.wear)
    box("Lift horn", (0.50, -0.12, -0.32), (0.60, 0.14, 0.12), p.black, 0.01, p.iron)
    cylinder("Horn pad", (0.66, -0.14, -0.34), 0.07, 0.12, p.wear, RIGHT, 14, 0.005)


def stamp():
    ram = Part("Stamp ram", stamp_ram, {
        "axis": Socket("slide"),
        "pan": Socket("spring", STAMP_PAN),
        "face": Socket("ram", (0, 0, STAMP_HEAD_FACE)),
    })
    cam = Part("Stamp cam", stamp_cam, {"hub": Socket("shaft", axis=FRONT)})
    return Part("Upright stamp", stamp_stand, {
        "foot": Socket("base", (0.04, 0.06, -1.19)),
        "guide": Socket("slide", STAMP_GUIDE),
        "crown": Socket("spring", STAMP_CROWN),
        "cam": Socket("shaft", STAMP_CAM, FRONT),
        "anvil": Socket("ram", (0.02, -0.04, STAMP_ANVIL)),
    }, (
        Joint("guide", ram, "axis", StillSlide(STAMP_LIFT)),
        Joint("cam", cam, "hub", StillTurn(1.57)),
    ), (STAMP_SPRING,))


# --- Side ram ---------------------------------------------------------------

RAM_LIFT = 0.20
RAM_GUIDE = (0.22, 0.0, 0.64)
RAM_CROWN = (-0.98, 0.0, 0.64)
RAM_PAN = (0.0, 0.0, 0.0)
RAM_HEAD_FACE = -0.68
RAM_DIE = 1.08
RAM_WRIST = (-0.06, -0.56, 0.04)
RAM_SHAFT = (-0.42, -0.56, 0.18)
RAM_THROW = 0.40
RAM_CRANK_TURN = 0.0  # throw along +Z; pin sits left of the wrist and pulls the ram back
RAM_SPRING = coil(("guide", "pan"), ("crown",), relaxed=1.44, compressed=0.92)


def ram_wrist_world(lift=RAM_LIFT):
    """World wrist after the slide axis lays local +Z onto world -X."""
    local = _align_z(LEFT, RAM_WRIST)
    return (RAM_GUIDE[0] - lift + local[0],
            RAM_GUIDE[1] + local[1],
            RAM_GUIDE[2] + local[2])


def ram_pin_world(turn=RAM_CRANK_TURN):
    swung = _rotate_axis(FRONT, turn, (0.0, 0.0, RAM_THROW))
    return (RAM_SHAFT[0] + swung[0], RAM_SHAFT[1] + swung[1], RAM_SHAFT[2] + swung[2])


def ram_rod_length(lift=RAM_LIFT, turn=RAM_CRANK_TURN):
    wrist, pin = ram_wrist_world(lift), ram_pin_world(turn)
    return hypot(wrist[0] - pin[0], wrist[1] - pin[1], wrist[2] - pin[2])


def ram_rod_swing(lift=RAM_LIFT, turn=RAM_CRANK_TURN):
    """Still swing that points the driving arm from the crank pin to the ram wrist."""
    wrist, pin = ram_wrist_world(lift), ram_pin_world(turn)
    dx, dz = wrist[0] - pin[0], wrist[2] - pin[2]
    # Observed mount: a negative StillSwing carries the rest +Z arm toward +X.
    return -atan2(dx, dz) - turn


RAM_ROD = ram_rod_length()
RAM_ROD_SWING = ram_rod_swing()


def ram_stand(p):
    from ironwork import FRONT as AXLE, UP as VERT, box, cylinder, pin, ring

    box("Bed", (0.04, 0.04, 0.06), (2.64, 1.12, 0.12), p.black, 0.028, p.iron)
    box("Front lip", (0.04, -0.50, 0.09), (2.58, 0.06, 0.05), p.iron)
    box("Die block", (1.26, -0.02, 0.64), (0.28, 0.52, 0.72), p.iron, 0.02, p.black)
    box("Die face", (RAM_DIE + 0.03, -0.02, 0.64), (0.06, 0.44, 0.46), p.wear, 0.01, p.iron)
    box("Die foot", (1.26, 0.04, 0.22), (0.40, 0.56, 0.20), p.black, 0.016, p.iron)

    box("Rear abutment", (-0.98, 0.04, 0.64), (0.16, 0.46, 0.52), p.iron, 0.016, p.black)
    ring("Spring abutment", RAM_CROWN, 0.32, 0.10, 0.05, p.black, RIGHT, edge=p.wear)
    box("Guide rail", (0.02, 0.20, 0.52), (1.28, 0.08, 0.08), p.iron, 0.01, p.black)
    ring("Rear bush", (-0.28, 0.0, 0.64), 0.16, 0.092, 0.10, p.black, RIGHT, edge=p.iron)
    ring("Front bush", (0.22, 0.0, 0.64), 0.16, 0.092, 0.10, p.black, RIGHT, edge=p.iron)
    ring("Front wiper", (0.30, 0.0, 0.64), 0.13, 0.090, 0.03, p.iron, RIGHT, edge=p.wear)
    for x in (-0.70, 0.62):
        pin(p, (x, -0.28, 0.18), 0.05, VERT)
        pin(p, (x, 0.30, 0.18), 0.05, VERT)

    cylinder("Drive journal", RAM_SHAFT, 0.10, 0.22, p.iron, AXLE, edge=p.wear)
    box("Drive pier", (RAM_SHAFT[0], -0.26, 0.14), (0.28, 0.30, 0.22), p.black, 0.014, p.iron)
    box("Drive foot", (RAM_SHAFT[0], -0.22, 0.12), (0.36, 0.42, 0.12), p.iron, 0.012, p.black)
    pin(p, (RAM_SHAFT[0], -0.62, 0.24), 0.055)


def ram_crank(p):
    from ironwork import FRONT as AXLE, cylinder, extrude, pin

    extrude("Drive arm", (0, 0.04, RAM_THROW / 2),
            [(-0.085, -RAM_THROW / 2 - 0.05), (0.085, -RAM_THROW / 2 - 0.05),
             (0.065, RAM_THROW / 2), (-0.065, RAM_THROW / 2)],
            0.10, p.iron, 0.01, p.wear, AXLE)
    cylinder("Crank hub", (0, 0.04, 0), 0.09, 0.14, p.black, AXLE, edge=p.iron)
    cylinder("Crank pin", (0, -0.02, RAM_THROW), 0.042, 0.16, p.burnished, AXLE, 16, 0.004)
    pin(p, (0, -0.12, RAM_THROW), 0.058)
    pin(p, (0, -0.08, 0), 0.055)


def ram_driving_arm(p):
    from ironwork import FRONT as AXLE, cylinder, extrude, ring

    edge = [(0.07, 0.05), (0.046, 0.14), (0.042, RAM_ROD - 0.12), (0.06, RAM_ROD - 0.05)]
    outline = edge + [(-x, z) for x, z in reversed(edge)]
    extrude("Driving arm", (0, 0, 0), outline, 0.08, p.iron, 0.01, p.wear, AXLE)
    for z, radius in ((0, 0.078), (RAM_ROD, 0.072)):
        ring("Arm eye", (0, 0, z), radius, 0.044, 0.12, p.iron, AXLE, edge=p.wear)
        ring("Eye bushing", (0, 0, z), 0.056, 0.044, 0.13, p.black, AXLE, 0.004)
    cylinder("Wrist pin", (0, -0.02, RAM_ROD), 0.038, 0.14, p.burnished, AXLE, 14, 0.004)


def ram_slider(p):
    from ironwork import box, cylinder, pin, ring

    # Built along local +Z; the stand slide axis lays that onto world -X.
    cylinder("Spring pan", (0, 0, -0.04), 0.32, 0.08, p.iron, sides=48, edge=p.wear)
    ring("Pan lip", (0, 0, 0.0), 0.33, 0.29, 0.05, p.black, edge=p.iron)
    cylinder("Polished guide", (0, 0, 0.18), 0.086, 0.92, p.burnished, sides=96)
    box("Ram neck", (0, 0, -0.28), (0.18, 0.16, 0.22), p.iron, 0.012, p.black)
    box("Hammer head", (0, 0, -0.48), (0.48, 0.42, 0.34), p.iron, 0.022, p.black)
    box("Striking face", (0, 0, RAM_HEAD_FACE + 0.03), (0.42, 0.36, 0.06), p.wear, 0.01, p.iron)
    box("Wrist lug", (RAM_WRIST[0], -0.32, RAM_WRIST[2]), (0.16, 0.34, 0.16), p.black, 0.01, p.iron)
    cylinder("Wrist boss", RAM_WRIST, 0.055, 0.12, p.wear, FRONT, 14, 0.005)
    pin(p, (RAM_WRIST[0], RAM_WRIST[1] - 0.08, RAM_WRIST[2]), 0.05)


def side_ram():
    slider = Part("Side ram", ram_slider, {
        "axis": Socket("slide"),
        "pan": Socket("spring", RAM_PAN),
        "face": Socket("ram", (0, 0, RAM_HEAD_FACE)),
        "wrist": Socket("pin", RAM_WRIST, FRONT),
    })
    arm = Part("Driving arm", ram_driving_arm, {
        "big_end": Socket("pin", axis=FRONT),
        "wrist": Socket("pin", (0, 0, RAM_ROD), FRONT),
    })
    crank = Part("Drive arm", ram_crank, {
        "hub": Socket("shaft", axis=FRONT),
        "throw": Socket("pin", (0, 0, RAM_THROW), FRONT),
    }, (Joint("throw", arm, "big_end", StillSwing(RAM_ROD_SWING)),))
    return Part("Side ram hammer", ram_stand, {
        "foot": Socket("base", (-0.08, 0.06, 0.0)),
        "guide": Socket("slide", RAM_GUIDE, LEFT),
        "crown": Socket("spring", RAM_CROWN, LEFT),
        "cam": Socket("shaft", RAM_SHAFT, FRONT),
        "die": Socket("ram", (RAM_DIE, -0.02, 0.64), RIGHT),
    }, (
        Joint("guide", slider, "axis", StillSlide(RAM_LIFT)),
        Joint("cam", crank, "hub", StillTurn(RAM_CRANK_TURN)),
    ), (RAM_SPRING,))


# --- Housed hammer ----------------------------------------------------------

HOUSE_LIFT = 0.18
HOUSE_GUIDE = (0.0, 0.0, 0.02)
HOUSE_CROWN = (0.0, 0.0, 0.98)
HOUSE_PAN = (0.0, 0.0, 0.0)
HOUSE_HEAD_FACE = -0.58
HOUSE_ANVIL = -0.68
HOUSE_CAM = (0.68, -0.18, -0.30)
HOUSE_SPRING = coil(("guide", "pan"), ("crown",), relaxed=1.20, compressed=0.70)
# Thin side cheeks: wide front window toward the camera, smaller rear window.
HOUSE_CHEEK_R = c_wall(0.42, 0.49, -0.38, 0.78, samples=14)
HOUSE_CHEEK_L = c_wall(0.42, 0.49, 2.36, 3.52, samples=14)
HOUSE_POSTS = ((-0.50, 0.08), (0.02, 0.52), (0.56, 0.00))


def housed_stand(p):
    from ironwork import FRONT as AXLE, UP as VERT, bar, box, cylinder, extrude, pin, ring

    cylinder("Round sole", (0.0, 0.04, -0.94), 0.78, 0.12, p.black, VERT, 48, 0.02, p.iron)
    box("Anvil block", (0.0, -0.04, -0.82), (0.68, 0.54, 0.26), p.iron, 0.018, p.black)
    box("Anvil face", (0.0, -0.04, HOUSE_ANVIL - 0.025), (0.56, 0.44, 0.05), p.wear, 0.01, p.iron)

    # Columns seat into the barrel and carry it down to the sole.
    for x, y in HOUSE_POSTS:
        box("Housing foot", (x, y, -0.86), (0.20, 0.18, 0.12), p.iron, 0.012, p.black)
        cylinder("Housing column", (x, y, 0.03), 0.062, 1.74, p.iron, VERT, 16, 0.008, p.black)
        box("Crown lug", (x * 0.72, 0.04 + (y - 0.04) * 0.72, 0.90),
            (0.16, 0.14, 0.10), p.iron, 0.01, p.black)
        box("Skirt lug", (x * 0.72, 0.04 + (y - 0.04) * 0.72, -0.08),
            (0.16, 0.14, 0.10), p.iron, 0.01, p.black)
        pin(p, (x, y, -0.86), 0.040, VERT)
        pin(p, (x, y - 0.07, 0.90), 0.036)

    # Round barrel: crown and skirt rings, thin cheeks, large windows.
    extrude("Barrel cheek", (0.0, 0.04, 0.40), HOUSE_CHEEK_R, 1.04, p.iron, 0.012, p.black, VERT)
    extrude("Barrel cheek", (0.0, 0.04, 0.40), HOUSE_CHEEK_L, 1.04, p.iron, 0.012, p.black, VERT)
    ring("Barrel crown", (0.0, 0.04, 0.90), 0.52, 0.20, 0.12, p.black, VERT, 0.012, p.iron)
    ring("Barrel skirt", (0.0, 0.04, -0.08), 0.52, 0.24, 0.10, p.black, VERT, 0.012, p.iron)
    ring("Spring abutment", HOUSE_CROWN, 0.32, 0.10, 0.045, p.black, edge=p.wear)
    ring("Crown bush", (0.0, 0.0, 0.90), 0.16, 0.092, 0.09, p.black, edge=p.iron)
    ring("Skirt bush", (0.0, 0.0, -0.10), 0.17, 0.10, 0.10, p.black, edge=p.iron)
    ring("Wiper", (0.0, 0.0, -0.16), 0.14, 0.098, 0.03, p.iron, edge=p.wear)
    for x, y in ((-0.22, 0.22), (0.22, 0.22), (-0.22, -0.16), (0.22, -0.16)):
        pin(p, (x, y, 0.92), 0.038, VERT)

    cylinder("Cam journal", HOUSE_CAM, 0.10, 0.20, p.iron, AXLE, edge=p.wear)
    box("Cam pier", (HOUSE_CAM[0], -0.02, -0.60), (0.24, 0.26, 0.56), p.black, 0.014, p.iron)
    bar("Cam brace", (HOUSE_CAM[0], -0.02, -0.32), (0.46, 0.02, -0.08), 0.10, 0.10, p.iron, 0.01, p.black)
    pin(p, (HOUSE_CAM[0], -0.30, -0.28), 0.052)


def housed_cam(p):
    from ironwork import FRONT as AXLE, cylinder, extrude, pin

    extrude("Lift cam", (0, 0.02, 0), cam_outline(0.18, 0.14), 0.08, p.iron, 0.01, p.wear, AXLE)
    cylinder("Cam hub", (0, 0.02, 0), 0.08, 0.12, p.black, AXLE, edge=p.iron)
    pin(p, (0, -0.07, 0), 0.05)


def housed_ram(p):
    from ironwork import box, cylinder, ring

    cylinder("Spring pan", (0, 0, -0.035), 0.31, 0.07, p.iron, sides=48, edge=p.wear)
    ring("Pan lip", (0, 0, 0.0), 0.32, 0.28, 0.045, p.black, edge=p.iron)
    cylinder("Polished guide", (0, 0, 0.58), 0.086, 1.20, p.burnished, sides=96)
    cylinder("Shoe neck", (0, 0, -0.20), 0.13, 0.24, p.iron, edge=p.black)
    cylinder("Hammer shoe", (0, 0, -0.40), 0.34, 0.26, p.iron, sides=32, edge=p.black)
    cylinder("Striking face", (0, 0, HOUSE_HEAD_FACE + 0.025), 0.30, 0.05, p.wear, sides=32, edge=p.iron)
    box("Lift horn", (0.46, -0.14, -0.24), (0.48, 0.12, 0.10), p.black, 0.01, p.iron)
    cylinder("Horn pad", (0.66, -0.16, -0.26), 0.06, 0.10, p.wear, RIGHT, 14, 0.005)


def housed():
    ram = Part("Housed ram", housed_ram, {
        "axis": Socket("slide"),
        "pan": Socket("spring", HOUSE_PAN),
        "face": Socket("ram", (0, 0, HOUSE_HEAD_FACE)),
    })
    cam = Part("Housed cam", housed_cam, {"hub": Socket("shaft", axis=FRONT)})
    return Part("Housed hammer", housed_stand, {
        "foot": Socket("base", (0.0, 0.04, -1.00)),
        "guide": Socket("slide", HOUSE_GUIDE),
        "crown": Socket("spring", HOUSE_CROWN),
        "cam": Socket("shaft", HOUSE_CAM, FRONT),
        "anvil": Socket("ram", (0.0, -0.04, HOUSE_ANVIL)),
    }, (
        Joint("guide", ram, "axis", StillSlide(HOUSE_LIFT)),
        Joint("cam", cam, "hub", StillTurn(1.57)),
    ), (HOUSE_SPRING,))


# --- Helve mallet -----------------------------------------------------------

MALLET_SWING = 0.52
MALLET_HINGE = (0.0, 0.0, 0.58)
MALLET_HELVE = 1.28
MALLET_HEAD_DROP = 0.32
MALLET_ATTACH_L = (0.42, -0.36, 0.00)
MALLET_ATTACH_R = (0.78, -0.36, 0.00)
MALLET_ATTACH = MALLET_ATTACH_L
MALLET_PAN_DROP = 0.52
MALLET_SEAT_L = (0.42, -0.36, -MALLET_PAN_DROP)
MALLET_SEAT_R = (0.78, -0.36, -MALLET_PAN_DROP)
MALLET_ANVIL = (1.24, -0.04, 0.34)
MALLET_CAM = (0.54, -0.50, 0.34)
MALLET_CAM_TURN = 1.57  # high snail radius toward the raised follower
MALLET_SPRING_L = coil(("hinge", "seat_l"), ("crown_l",), relaxed=0.84, compressed=0.38,
                       diameter=0.26, wire=0.050, turns=4)
MALLET_SPRING_R = coil(("hinge", "seat_r"), ("crown_r",), relaxed=0.84, compressed=0.38,
                       diameter=0.26, wire=0.050, turns=4)
MALLET_SPRING = MALLET_SPRING_L
MALLET_SPRINGS = (MALLET_SPRING_L, MALLET_SPRING_R)


def hinge_point(local, swing=MALLET_SWING, hinge=MALLET_HINGE):
    """World point of a helve-local coordinate after the still swing about -Y."""
    x, y, z = local
    c, s = cos(swing), sin(swing)
    return (hinge[0] + x * c - z * s, hinge[1] + y, hinge[2] + x * s + z * c)


def _mallet_crown(seat, attach_local, t=0.22):
    attach = hinge_point(attach_local, MALLET_SWING)
    pan = hinge_point(seat, MALLET_SWING)
    return tuple(attach[i] + t * (pan[i] - attach[i]) for i in range(3))


MALLET_CROWN_L = _mallet_crown(MALLET_SEAT_L, MALLET_ATTACH_L)
MALLET_CROWN_R = _mallet_crown(MALLET_SEAT_R, MALLET_ATTACH_R)
MALLET_CROWN = MALLET_CROWN_L


def mallet_stand(p):
    from ironwork import FRONT as AXLE, UP as VERT, bar, box, cylinder, pin, ring

    box("Sole plate", (0.42, 0.06, -0.06), (2.28, 1.08, 0.12), p.black, 0.028, p.iron)
    box("Front lip", (0.42, -0.46, -0.03), (2.22, 0.06, 0.05), p.iron)
    box("Anvil block", (MALLET_ANVIL[0], MALLET_ANVIL[1], 0.14), (0.56, 0.48, 0.36),
        p.iron, 0.02, p.black)
    box("Anvil face", (MALLET_ANVIL[0], MALLET_ANVIL[1], MALLET_ANVIL[2] - 0.03),
        (0.46, 0.38, 0.06), p.wear, 0.01, p.iron)

    for y in (-0.16, 0.16):
        box("Hinge cheek", (0.0, y, 0.58), (0.24, 0.08, 0.38), p.iron, 0.012, p.black)
        box("Hinge pier", (0.0, y, 0.24), (0.28, 0.12, 0.44), p.black, 0.014, p.iron)
    cylinder("Hinge pin", (0.0, 0.0, 0.58), 0.058, 0.44, p.burnished, AXLE, 20, 0.004)
    pin(p, (0.0, -0.26, 0.58), 0.074)
    box("Hinge foot", (0.0, 0.04, 0.04), (0.42, 0.52, 0.14), p.iron, 0.014, p.black)

    for crown in (MALLET_CROWN_L, MALLET_CROWN_R):
        box("Spring pier", (crown[0], crown[1], 0.28), (0.16, 0.14, 0.52), p.iron, 0.012, p.black)
        box("Spring bracket", crown, (0.22, 0.18, 0.08), p.black, 0.01, p.iron)
        ring("Spring abutment", crown, 0.18, 0.055, 0.04, p.black, edge=p.wear)
        pin(p, (crown[0], crown[1] - 0.10, crown[2]), 0.04)

    cylinder("Cam journal", MALLET_CAM, 0.11, 0.22, p.iron, AXLE, edge=p.wear)
    box("Cam pier", (MALLET_CAM[0], -0.28, 0.12), (0.28, 0.28, 0.32), p.black, 0.014, p.iron)
    pin(p, (MALLET_CAM[0], -0.64, 0.34), 0.06)
    for x in (-0.52, 1.36):
        pin(p, (x, -0.32, 0.04), 0.05, VERT)


def mallet_cam(p):
    from ironwork import FRONT as AXLE, cylinder, extrude, pin

    extrude("Snail cam", (0, 0.02, 0), snail_outline(0.13, 0.36, rise=0.82), 0.11, p.iron, 0.01, p.wear, AXLE)
    cylinder("Cam hub", (0, 0.02, 0), 0.09, 0.15, p.black, AXLE, edge=p.iron)
    cylinder("Cam break shoe", (0.13, 0.02, 0), 0.045, 0.12, p.wear, AXLE, 14, 0.004, p.iron)
    pin(p, (0, -0.08, 0), 0.06)


def _barrel_sections(profile, sides=28):
    sections = []
    for radius, z in profile:
        sections.append([(radius * cos(tau * i / sides),
                          radius * sin(tau * i / sides), z) for i in range(sides)])
    return sections


def mallet_helve(p):
    from ironwork import FRONT as AXLE, UP as VERT, bar, box, cylinder, extrude, mesh, pin, ring
    from ironwork import band_mesh

    cylinder("Helve eye", (0, 0, 0), 0.11, 0.18, p.black, AXLE, edge=p.iron)
    # Tapered helve, thicker at the eye, like a smith's hammer handle in iron.
    extrude("Helve", (0.64, 0.0, 0.0),
            [(-0.56, -0.062), (0.58, -0.042), (0.58, 0.042), (-0.56, 0.062)],
            0.12, p.iron, 0.01, p.wear, AXLE)
    bar("Helve rib", (0.14, -0.07, 0.0), (1.12, -0.07, 0.0), 0.045, 0.032, p.black)

    profile = (
        (0.20, -MALLET_HEAD_DROP),
        (0.23, -0.24),
        (0.28, -0.12),
        (0.30, -0.02),
        (0.28, 0.10),
        (0.23, 0.20),
        (0.19, 0.26),
    )
    verts, faces = band_mesh(_barrel_sections(profile), closed=False)
    mesh("Barrel mallet", verts, faces, p.iron, (MALLET_HELVE, 0.0, 0.0), 0.012, p.black, VERT)
    for z, radius in ((-0.22, 0.255), (-0.02, 0.315), (0.16, 0.255)):
        ring("Mallet hoop", (MALLET_HELVE, 0.0, z), radius, radius - 0.035, 0.045,
             p.black, VERT, 0.004, p.wear)
    cylinder("Striking face", (MALLET_HELVE, 0.0, -MALLET_HEAD_DROP + 0.02),
             0.20, 0.04, p.wear, VERT, 28, 0.004, p.iron)
    cylinder("Mallet crown", (MALLET_HELVE, 0.0, 0.26), 0.19, 0.04, p.iron, VERT, 28, 0.006, p.black)
    cylinder("Helve collar", (MALLET_HELVE - 0.18, 0.0, 0.0), 0.09, 0.16, p.black, RIGHT, 16, 0.006, p.iron)

    for seat, attach in ((MALLET_SEAT_L, MALLET_ATTACH_L), (MALLET_SEAT_R, MALLET_ATTACH_R)):
        cylinder("Spring rod", ((attach[0] + seat[0]) / 2, seat[1], (attach[2] + seat[2]) / 2),
                 0.046, MALLET_PAN_DROP + 0.04, p.burnished, VERT, 14, 0.004)
        ring("Spring pan", seat, 0.18, 0.05, 0.05, p.iron, VERT, edge=p.black)
        box("Rod boss", (attach[0], attach[1], 0.02), (0.12, 0.10, 0.10), p.iron, 0.008, p.black)

    box("Cam follower", (0.52, -0.28, -0.10), (0.16, 0.36, 0.08), p.black, 0.008, p.iron)
    cylinder("Follower shoe", (0.52, -0.46, -0.12), 0.055, 0.10, p.wear, FRONT, 14, 0.004, p.iron)
    pin(p, (0.0, -0.13, 0.0), 0.07)


def mallet():
    helve = Part("Mallet helve", mallet_helve, {
        "hinge": Socket("shaft", axis=FRONT),
        "seat_l": Socket("spring", MALLET_SEAT_L),
        "seat_r": Socket("spring", MALLET_SEAT_R),
        "face": Socket("ram", (MALLET_HELVE, 0.0, -MALLET_HEAD_DROP)),
    })
    cam = Part("Mallet cam", mallet_cam, {"hub": Socket("shaft", axis=FRONT)})
    return Part("Helve mallet", mallet_stand, {
        "foot": Socket("base", (0.42, 0.06, -0.12)),
        "hinge": Socket("shaft", MALLET_HINGE, FRONT),
        "crown_l": Socket("spring", MALLET_CROWN_L),
        "crown_r": Socket("spring", MALLET_CROWN_R),
        "cam": Socket("shaft", MALLET_CAM, FRONT),
        "anvil": Socket("ram", MALLET_ANVIL),
    }, (
        Joint("hinge", helve, "hinge", StillSwing(MALLET_SWING)),
        Joint("cam", cam, "hub", StillTurn(MALLET_CAM_TURN)),
    ), MALLET_SPRINGS)


def stamp_spring_length(lift=STAMP_LIFT):
    pan_z = STAMP_GUIDE[2] + STAMP_PAN[2] + lift
    return STAMP_CROWN[2] - pan_z


def ram_spring_length(lift=RAM_LIFT):
    # Guide axis is LEFT, so +lift moves the pan toward -X, closer to the crown.
    pan_x = RAM_GUIDE[0] - lift
    return pan_x - RAM_CROWN[0]


def housed_spring_length(lift=HOUSE_LIFT):
    pan_z = HOUSE_GUIDE[2] + HOUSE_PAN[2] + lift
    return HOUSE_CROWN[2] - pan_z


def mallet_spring_length(swing=MALLET_SWING, seat=MALLET_SEAT_L, crown=MALLET_CROWN_L):
    pan = hinge_point(seat, swing)
    return hypot(pan[0] - crown[0], pan[1] - crown[1], pan[2] - crown[2])


def stamp_gap(lift=STAMP_LIFT):
    face_z = STAMP_GUIDE[2] + STAMP_HEAD_FACE + lift
    return face_z - STAMP_ANVIL


def ram_gap(lift=RAM_LIFT):
    # Head face sits at local -Z; after aligning +Z to LEFT, local -Z is world +X.
    face_x = RAM_GUIDE[0] - lift - RAM_HEAD_FACE
    return RAM_DIE - face_x


def housed_gap(lift=HOUSE_LIFT):
    face_z = HOUSE_GUIDE[2] + HOUSE_HEAD_FACE + lift
    return face_z - HOUSE_ANVIL


def mallet_gap(swing=MALLET_SWING):
    face = hinge_point((MALLET_HELVE, 0.0, -MALLET_HEAD_DROP), swing)
    return face[2] - MALLET_ANVIL[2]


STUDIES = {
    "hammer-stamp": stamp(),
    "hammer-ram": side_ram(),
    "hammer-housed": housed(),
    "hammer-mallet": mallet(),
}
