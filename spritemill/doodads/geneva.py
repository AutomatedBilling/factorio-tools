"""Six-slot Geneva indexers. A pin steps the output, then the lock holds it."""

from dataclasses import dataclass
from math import atan2, cos, floor, hypot, pi, sin, tau

from . import Joint, Part, Socket, Spin

FRONT = (0, -1, 0)
UP = (0, 0, 1)
SLOTS = 6
STEP = tau / SLOTS
# Still poses sit partway through a step so the pin is visibly in a slot.
STILL = Spin(offset=18 / 360)
# Six driver turns bring a six-slot table back to the same station and grain.
LOOP = Spin(turns=SLOTS, offset=18 / 360)

# External star and table share one set of working radii.
EXT_CRANK = 0.30
EXT_CENTERS = 0.60
EXT_SLOT = 0.112
EXT_PIN = 0.048
EXT_OUTER = 0.57
EXT_ROOT = 0.17
EXT_LOCK = 0.262
EXT_DISC = 0.252

# Internal ring: pin reach is centers + crank.
INT_CRANK = 0.22
INT_CENTERS = 0.44
INT_SLOT = 0.100
INT_PIN = 0.042
INT_OPEN = 0.34
INT_SLOT_END = 0.70
INT_OUTER = 0.80
INT_DISC = 0.15


def _wrap(angle):
    return (angle + pi) % tau - pi


def _line_circle(origin, direction, center, radius, hub_limit):
    """Intersection of a slot wall with a locking circle, nearest the hub."""
    ox, oy = origin[0] - center[0], origin[1] - center[1]
    dx, dy = direction
    b = 2 * (ox * dx + oy * dy)
    c = ox * ox + oy * oy - radius * radius
    disc = b * b - 4 * c
    if disc < 0:
        return None
    root = disc ** 0.5
    hits = []
    for t in ((-b - root) / 2, (-b + root) / 2):
        if t <= 0:
            continue
        point = (origin[0] + t * dx, origin[1] + t * dy)
        if hypot(*point) <= hub_limit:
            hits.append(point)
    if not hits:
        return None
    return min(hits, key=lambda point: hypot(*point))


@dataclass(frozen=True)
class Geneva:
    """Driven-wheel angle for one pin and `slots` stations.

    Driver angle 0 is mid-engagement, pin on the line of centers. External
    wheels reverse; internal wheels turn with the driver.
    """

    drive: Spin
    crank: float
    centers: float
    slots: int = SLOTS
    internal: bool = False

    def __post_init__(self):
        if self.slots < 3 or self.crank <= 0 or self.centers <= 0:
            raise ValueError("a Geneva needs at least three slots and positive radii")
        if abs(self.centers * sin(pi / self.slots) - self.crank) > 1e-9:
            raise ValueError("center distance must keep the pin tangent at entry")

    @property
    def half(self):
        # External motion is 180° - 360°/n; internal motion is 180° + 360°/n.
        sweep = pi + (tau / self.slots if self.internal else -tau / self.slots)
        return sweep / 2

    def pin(self, phi):
        return self.crank * cos(phi), self.crank * sin(phi)

    def engaged_angle(self, phi):
        px, py = self.pin(phi)
        if self.internal:
            return atan2(py, self.centers + px)
        return atan2(py, px - self.centers)

    def _unwrapped(self, phi):
        mid = self.engaged_angle(0)
        return mid + _wrap(self.engaged_angle(phi) - mid)

    def angle(self, phase):
        raw = tau * (phase * self.drive.turns + self.drive.offset)
        half = self.half
        step = tau / self.slots
        index = floor((raw + half) / tau)
        phi = raw - index * tau
        signed = index * step if self.internal else -index * step
        if abs(phi) <= half:
            return self._unwrapped(phi) + signed
        return self._unwrapped(half) + signed


def star_outline(root, slot_width, lock_radius, centers, slots=SLOTS, samples=12):
    """External Geneva plate: parallel slots closed by concave locking arcs."""
    outline = []
    half = slot_width / 2
    for i in range(slots):
        theta = i * tau / slots
        ux, uy = cos(theta), sin(theta)
        vx, vy = -uy, ux
        left_origin = (half * vx, half * vy)
        right_origin = (-half * vx, -half * vy)
        mid_prev = theta - pi / slots
        mid_next = theta + pi / slots
        prev_c = (centers * cos(mid_prev), centers * sin(mid_prev))
        next_c = (centers * cos(mid_next), centers * sin(mid_next))
        left_mouth = _line_circle(left_origin, (ux, uy), next_c, lock_radius, centers)
        right_mouth = _line_circle(right_origin, (ux, uy), prev_c, lock_radius, centers)
        if left_mouth is None or right_mouth is None:
            raise ValueError("slot walls miss the locking arcs")
        root_left = (root * ux + half * vx, root * uy + half * vy)
        root_right = (root * ux - half * vx, root * uy - half * vy)
        # Walk counterclockwise: enter on the clockwise wall, leave on the other.
        outline.extend((right_mouth, root_right, root_left, left_mouth))
        start = atan2(left_mouth[1] - next_c[1], left_mouth[0] - next_c[0])
        next_theta = theta + tau / slots
        nux, nuy = cos(next_theta), sin(next_theta)
        nvx, nvy = -nuy, nux
        next_right = _line_circle((-half * nvx, -half * nvy), (nux, nuy), next_c, lock_radius, centers)
        end = atan2(next_right[1] - next_c[1], next_right[0] - next_c[0])
        sweep = end - start
        while sweep <= 0:
            sweep += tau
        candidates = (sweep, sweep - tau)
        def mid_radius(delta):
            a = start + delta / 2
            return hypot(next_c[0] + lock_radius * cos(a), next_c[1] + lock_radius * sin(a))
        sweep = min(candidates, key=mid_radius)
        for s in range(1, samples):
            a = start + sweep * s / samples
            outline.append((next_c[0] + lock_radius * cos(a), next_c[1] + lock_radius * sin(a)))
    return outline


def driver_outline(lock_radius, crank, relief, samples=42):
    """Locking disc with a bite around the pin so the driven lobes can pass."""
    outline = []
    for i in range(samples):
        a = tau * i / samples
        x, y = lock_radius * cos(a), lock_radius * sin(a)
        dx, dy = x - crank, y
        dist = hypot(dx, dy)
        if dist < relief and abs(_wrap(a)) < 1.2:
            x, y = crank + dx * relief / dist, dy * relief / dist
        if outline and hypot(x - outline[-1][0], y - outline[-1][1]) < 0.012:
            continue
        outline.append((x, y))
    if len(outline) > 2 and hypot(outline[0][0] - outline[-1][0], outline[0][1] - outline[-1][1]) < 0.012:
        outline.pop()
    return outline


def driver_rim(outline, mat, inset=0.026):
    """Worn band following the driver's outer edge."""
    from core.ironwork import band_mesh, mesh

    inner = []
    for x, y in outline:
        radius = hypot(x, y)
        scale = max(radius - inset, 0.05) / radius
        inner.append((x * scale, y * scale))
    sections = []
    for (ox, oy), (ix, iy) in zip(outline, inner):
        sections.append(((ox, oy, -0.008), (ox, oy, 0.008), (ix, iy, 0.008), (ix, iy, -0.008)))
    return mesh("Driver rim", *band_mesh(sections), mat, (0, 0, 0.082), 0.004, None, UP)


def star_plate(drive=STILL):
    motion = Geneva(drive, EXT_CRANK, EXT_CENTERS)
    return _external("Star plate", _star_stand, _star_driver, _star_wheel, drive, motion,
                     axis=FRONT, driver_at=(-0.22, 0.04, 0.08), driven_at=(0.38, 0.04, 0.08),
                     foot=(0, 0, -0.62))


def station_table(drive=LOOP):
    motion = Geneva(drive, EXT_CRANK, EXT_CENTERS)
    return _external("Station table", _table_stand, _table_driver, _table_wheel, drive, motion,
                     axis=UP, driver_at=(-0.28, 0.02, 0.10), driven_at=(0.32, 0.02, 0.10),
                     foot=(0, 0, -0.08))


def ring_drive(drive=STILL):
    motion = Geneva(drive, INT_CRANK, INT_CENTERS, internal=True)
    driver = Part("Ring driver", _ring_driver, {
        "hub": Socket("shaft", axis=FRONT),
        "pin": Socket("pin", (INT_CRANK, -0.07, 0), FRONT),
    })
    wheel = Part("Slot ring", _ring_wheel, {
        "hub": Socket("shaft", axis=FRONT),
        "output": Socket("index", axis=FRONT),
    })
    return Part("Ring drive", _ring_stand, {
        "foot": Socket("base", (0, 0, -0.78)),
        "driver": Socket("shaft", (0.30, 0.05, 0.06), FRONT),
        "ring": Socket("shaft", (-0.14, 0.05, 0.06), FRONT),
    }, (
        Joint("driver", driver, "hub", drive),
        Joint("ring", wheel, "hub", motion),
    ))


def _external(name, stand, driver_build, wheel_build, drive, motion, axis, driver_at, driven_at, foot):
    driver = Part(f"{name} driver", driver_build, {
        "hub": Socket("shaft", axis=axis),
        "pin": Socket("pin", (EXT_CRANK, -0.08 if axis == FRONT else 0.08, 0) if axis == FRONT
                      else (EXT_CRANK, 0, 0.08), axis),
    })
    wheel = Part(f"{name} wheel", wheel_build, {
        "hub": Socket("shaft", axis=axis),
        "output": Socket("index", axis=axis),
    })
    return Part(name, stand, {
        "foot": Socket("base", foot),
        "driver": Socket("shaft", driver_at, axis),
        "index": Socket("shaft", driven_at, axis),
    }, (
        Joint("driver", driver, "hub", drive),
        Joint("index", wheel, "hub", motion),
    ))


def _star_stand(p):
    from core.ironwork import FRONT as AXLE, UP as VERT, bar, box, cylinder, extrude, pin, ring

    box("Bed", (0.08, 0.06, -0.54), (1.72, 0.78, 0.12), p.black, 0.03, p.iron)
    box("Front lip", (0.08, -0.32, -0.515), (1.66, 0.06, 0.055), p.iron)
    for x, height in ((-0.22, 0.08), (0.38, 0.08)):
        extrude("Pedestal", (x, 0.22, height),
                [(-0.22, -0.58), (0.22, -0.58), (0.12, 0.02), (0, 0.12), (-0.12, 0.02)],
                0.20, p.black, 0.02, p.iron)
        cylinder("Journal", (x, 0.18, height), 0.13, 0.26, p.iron, AXLE, edge=p.wear)
        box("Foot", (x, 0.16, -0.46), (0.40, 0.42, 0.10), p.iron, 0.016, p.black)
        for dx in (-0.13, 0.13):
            pin(p, (x + dx, 0.02, -0.40), 0.048, VERT)
        ring("Collar", (x, -0.02, height), 0.11, 0.055, 0.05, p.black, AXLE, edge=p.wear)
    bar("Stay", (-0.22, 0.24, -0.42), (0.38, 0.24, -0.42), 0.08, 0.08, p.iron)


def _star_driver(p):
    from core.ironwork import FRONT as AXLE, cylinder, extrude, pin

    extrude("Locking disc", (0, 0.02, 0), driver_outline(EXT_DISC, EXT_CRANK, 0.22),
            0.09, p.iron, 0.01, p.wear, AXLE)
    cylinder("Driver hub", (0, 0.02, 0), 0.11, 0.14, p.black, AXLE, edge=p.iron)
    cylinder("Pin arm", (EXT_CRANK * 0.52, -0.04, 0), 0.07, 0.08, p.black, AXLE, edge=p.iron)
    cylinder("Drive pin", (EXT_CRANK, -0.05, 0), EXT_PIN, 0.16, p.burnished, AXLE, 20, 0.004)
    pin(p, (0, -0.08, 0), 0.07)
    pin(p, (EXT_CRANK, -0.14, 0), 0.055)


def _star_wheel(p):
    from core.ironwork import FRONT as AXLE, cylinder, extrude, pin

    extrude("Star plate", (0, 0.03, 0),
            star_outline(EXT_ROOT, EXT_SLOT, EXT_LOCK, EXT_CENTERS),
            0.10, p.iron, 0.01, p.wear, AXLE)
    cylinder("Star hub", (0, 0.03, 0), 0.13, 0.16, p.black, AXLE, edge=p.iron)
    pin(p, (0, -0.08, 0), 0.08)


def _table_stand(p):
    from core.ironwork import UP as VERT, box, cylinder, pin, ring

    cast, rail, _ = p.seam_finishes
    box("Bed", (0.02, 0.04, -0.02), (1.78, 1.22, 0.10), rail, 0.028, p.sand_cast)
    box("Front lip", (0.02, -0.54, 0.01), (1.72, 0.06, 0.05), p.honed)
    for x, pier_h, collar, collar_d, foot_z, foot_h in (
        (-0.28, 0.036, 0.036, 0.012, 0.020, 0.040),
        (0.32, 0.16, 0.17, 0.04, 0.04, 0.08),
    ):
        cylinder("Pier", (x, 0.02, pier_h / 2), 0.16, pier_h, cast, VERT, edge=p.wear)
        ring("Thrust collar", (x, 0.02, collar), 0.13, 0.06, collar_d, p.black, VERT, edge=p.wear)
        box("Pier foot", (x, 0.02, foot_z), (0.38, 0.38, foot_h), cast, 0.014, p.sand_cast)
        for dx, dy in ((-0.12, -0.12), (0.12, -0.12), (-0.12, 0.12), (0.12, 0.12)):
            pin(p, (x + dx, 0.02 + dy, 0.09), 0.04, VERT)


def _table_driver(p):
    from core.ironwork import UP as VERT, cylinder, extrude, pin

    outline = driver_outline(EXT_DISC, EXT_CRANK, 0.22)
    extrude("Locking disc", (0, 0, 0.04), outline, 0.08, p.honed, 0.012, p.wear, VERT)
    driver_rim(outline, p.wear)
    cylinder("Driver hub", (0, 0, 0.04), 0.11, 0.14, p.black, VERT, edge=p.sand_cast)
    # Arm rides under the locking disc and the star, then the pin rises from its boss.
    extrude("Crank arm", (EXT_CRANK * 0.48, 0, -0.034),
            [(-0.16, -0.052), (0.10, -0.052), (0.16, -0.034), (0.18, 0),
             (0.16, 0.034), (0.10, 0.052), (-0.16, 0.052), (-0.18, 0.028),
             (-0.19, 0), (-0.18, -0.028)],
            0.032, p.honed, 0.006, p.wear, VERT)
    cylinder("Pin boss", (EXT_CRANK, 0, -0.032), 0.058, 0.034, p.black, VERT, 20, 0.005, p.wear)
    cylinder("Drive pin", (EXT_CRANK, 0, 0.027), 0.038, 0.114, p.burnished, VERT, 20, 0.004)
    cylinder("Pin head", (EXT_CRANK, 0, 0.105), 0.078, 0.042, p.wear, VERT, 20, 0.006, p.sand_cast)
    pin(p, (0, 0, 0.13), 0.07, VERT)


def _table_wheel(p):
    from core.ironwork import UP as VERT, cylinder, extrude, pin, ring

    extrude("Index plate", (0, 0, 0.03),
            star_outline(EXT_ROOT, EXT_SLOT, EXT_LOCK, EXT_CENTERS),
            0.08, p.sand_cast, 0.01, p.wear, VERT)
    cylinder("Station table", (0, 0, 0.0975), 0.20, 0.055, p.honed, VERT, 48, 0.01, p.wear)
    ring("Table rim", (0, 0, 0.1305), 0.205, 0.175, 0.022, p.black, VERT, edge=p.honed)
    for i in range(SLOTS):
        a = i * STEP
        x, y = 0.125 * cos(a), 0.125 * sin(a)
        cylinder("Station pad", (x, y, 0.1445), 0.042, 0.028, p.black, VERT, 16, 0.004, p.wear)
        cylinder("Station peg", (x, y, 0.1665), 0.018, 0.028, p.wear, VERT, 12)
    pin(p, (0, 0, 0.1405), 0.07, VERT)


def _ring_stand(p):
    from core.ironwork import FRONT as AXLE, UP as VERT, box, cylinder, extrude, pin, ring

    cylinder("Round sole", (0.06, 0.08, -0.70), 0.78, 0.10, p.black, VERT, 48, 0.02, p.iron)
    extrude("Back plate", (0.06, 0.24, 0.04),
            [(0.62 * cos(tau * i / 36), 0.62 * sin(tau * i / 36) - 0.04) for i in range(36)],
            0.08, p.black, 0.016, p.iron, AXLE)
    for x, z in ((0.30, 0.06), (-0.14, 0.06)):
        cylinder("Journal", (x, 0.16, z), 0.11, 0.22, p.iron, AXLE, edge=p.wear)
        ring("Collar", (x, -0.02, z), 0.10, 0.05, 0.045, p.black, AXLE, edge=p.wear)
    box("Foot bar", (0.06, 0.10, -0.62), (1.10, 0.46, 0.08), p.iron, 0.014, p.black)
    for x in (-0.42, 0.54):
        pin(p, (x, -0.04, -0.56), 0.05, VERT)


def _ring_driver(p):
    from core.ironwork import FRONT as AXLE, cylinder, extrude, pin

    extrude("Inner lock", (0, 0.02, 0), driver_outline(INT_DISC, INT_CRANK, 0.16),
            0.08, p.iron, 0.01, p.wear, AXLE)
    cylinder("Driver hub", (0, 0.02, 0), 0.09, 0.13, p.black, AXLE, edge=p.iron)
    cylinder("Crank web", (INT_CRANK * 0.5, -0.03, 0), 0.055, 0.07, p.black, AXLE)
    cylinder("Drive pin", (INT_CRANK, -0.05, 0), INT_PIN, 0.15, p.burnished, AXLE, 20, 0.004)
    pin(p, (0, -0.08, 0), 0.06)
    pin(p, (INT_CRANK, -0.13, 0), 0.05)


def _ring_wheel(p):
    from core.ironwork import FRONT as AXLE, cylinder, extrude, pin, ring

    ring("Outer rim", (0, 0.04, 0), INT_OUTER, INT_OUTER - 0.08, 0.10, p.iron, AXLE, 0.008, p.wear)
    half = INT_SLOT / 2
    inner = (INT_OPEN ** 2 - half ** 2) ** 0.5
    outer = INT_OUTER - 0.06
    for i in range(SLOTS):
        theta = i * STEP
        nxt = theta + STEP
        ux, uy = cos(theta), sin(theta)
        vx, vy = -uy, ux
        nx, ny = cos(nxt), sin(nxt)
        nvx, nvy = -ny, nx
        # Metal land between this slot's CCW wall and the next slot's CW wall.
        outline = [
            (inner * ux + half * vx, inner * uy + half * vy),
            (INT_SLOT_END * ux + half * vx, INT_SLOT_END * uy + half * vy),
            (outer * ux + half * vx, outer * uy + half * vy),
        ]
        start = theta + half / outer
        end = nxt - half / outer
        for s in range(1, 7):
            a = start + (end - start) * s / 7
            outline.append((outer * cos(a), outer * sin(a)))
        outline.extend((
            (outer * nx - half * nvx, outer * ny - half * nvy),
            (INT_SLOT_END * nx - half * nvx, INT_SLOT_END * ny - half * nvy),
            (inner * nx - half * nvx, inner * ny - half * nvy),
        ))
        start = nxt - half / inner
        end = theta + half / inner
        for s in range(1, 6):
            a = start - (start - end) * s / 6
            outline.append((INT_OPEN * cos(a), INT_OPEN * sin(a)))
        extrude("Ring land", (0, 0.04, 0), outline, 0.10, p.iron, 0.008, p.wear, AXLE)
    cylinder("Ring hub", (0, 0.04, 0), 0.11, 0.16, p.black, AXLE, edge=p.iron)
    pin(p, (0, -0.08, 0), 0.07)
