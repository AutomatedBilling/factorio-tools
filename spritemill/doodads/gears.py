"""Meshed gear pairs and a rack drive. Teeth follow radius and tooth count."""

from dataclasses import dataclass
from math import atan2, cos, hypot, isfinite, pi, sin, tau

from . import Joint, Part, Socket, Spin

FRONT = (0, -1, 0)
UP = (0, 0, 1)
RIGHT = (1, 0, 0)

COPLANAR = "coplanar"
CORNER = "corner"
MIN_TEETH = 8
ADDENDUM = 1.0
DEDENDUM = 1.25
PITCH_TOL = 1e-6

# Study sizes: chunky teeth that still read after the 64 px/tile downsample.
FLAT_TEETH_A, FLAT_TEETH_B = 12, 16
FLAT_MODULE = 0.070
FLAT_RADIUS_A = FLAT_TEETH_A * FLAT_MODULE / 2
FLAT_RADIUS_B = FLAT_TEETH_B * FLAT_MODULE / 2

CORNER_TEETH_A, CORNER_TEETH_B = 14, 14
CORNER_MODULE = 0.062
CORNER_RADIUS_A = CORNER_TEETH_A * CORNER_MODULE / 2
CORNER_RADIUS_B = CORNER_TEETH_B * CORNER_MODULE / 2

RACK_TEETH = 14
RACK_MODULE = 0.068
RACK_RADIUS = RACK_TEETH * RACK_MODULE / 2
RACK_COUNT = 9

# Face-on still: a tooth of A sits on the line of centers.
FLAT_STILL = Spin(offset=0.0)
CORNER_STILL = Spin(offset=0.0)
RACK_STILL = Spin(offset=0.0)


def module_of(radius, teeth):
    return 2.0 * radius / teeth


def outer_radius(radius, module):
    return radius + ADDENDUM * module


def root_radius(radius, module):
    return max(radius - DEDENDUM * module, radius * 0.42)


def hub_radius(radius, module):
    return min(radius * 0.34, root_radius(radius, module) - 0.35 * module)


def shaft_radius(radius):
    return max(0.038, min(0.072, radius * 0.16))


def cone_angle(radius, other):
    """Pitch-cone angle for a 90-degree bevel whose mate has `other` radius."""
    return atan2(radius, other)


def bevel_face(radius_a, radius_b, module):
    cone = hypot(radius_a, radius_b)
    return min(0.26, max(0.16, 8.0 * module), 0.36 * cone, 0.72 * min(radius_a, radius_b))


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(v):
    length = (v[0] ** 2 + v[1] ** 2 + v[2] ** 2) ** 0.5
    return (v[0] / length, v[1] / length, v[2] / length)


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _mul(v, s):
    return (v[0] * s, v[1] * s, v[2] * s)


def rotate_from_z(axis, point):
    """Same shortest turn ironwork.mesh uses: local +Z follows `axis`."""
    axis = _unit(axis)
    z = (0.0, 0.0, 1.0)
    cosine = _dot(z, axis)
    if cosine > 0.999999:
        return point
    if cosine < -0.999999:
        return (point[0], -point[1], -point[2])
    hinge = _unit(_cross(z, axis))
    sine = (1.0 - cosine * cosine) ** 0.5
    kx, ky, kz = hinge
    px, py, pz = point
    # Rodrigues, angle = acos(cosine), with k â¨¯ p and kÂ·p.
    cx, cy, cz = _cross(hinge, point)
    kd = _dot(hinge, point)
    return (
        px * cosine + cx * sine + kx * kd * (1.0 - cosine),
        py * cosine + cy * sine + ky * kd * (1.0 - cosine),
        pz * cosine + cz * sine + kz * kd * (1.0 - cosine),
    )


def local_mesh_angle(axis, world_dir):
    """Local XY angle of a world direction after aligning local +Z to `axis`."""
    # Inverse of rotate_from_z is rotate_from_z of the reversed axis? Use transpose:
    # sample local basis.
    lx = rotate_from_z(axis, (1.0, 0.0, 0.0))
    ly = rotate_from_z(axis, (0.0, 1.0, 0.0))
    return atan2(_dot(world_dir, ly), _dot(world_dir, lx))


# Corner pair: upright shaft, and a 3/4 shaft so both cones read.
CORNER_DRIVE_AXIS = UP
CORNER_DRIVEN_AXIS = _unit((0.74, -0.67, 0.0))
FLAT_Y = 0.04
FLAT_Z = 0.20


def _as_teeth(value, label):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not isfinite(value):
        raise ValueError(f"{label} must be a positive whole number")
    if value != int(value):
        raise ValueError(f"{label} must be a positive whole number")
    teeth = int(value)
    if teeth <= 0:
        raise ValueError(f"{label} must be positive")
    return teeth


def _as_radius(value, label):
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not isfinite(value):
        raise ValueError(f"{label} must be a positive number")
    if value <= 0:
        raise ValueError(f"{label} must be positive")
    return float(value)


def _normalize_mode(mesh_mode):
    if not isinstance(mesh_mode, str):
        raise ValueError("mesh mode must be coplanar or a 90-degree turn")
    key = mesh_mode.strip().lower().replace("_", "-")
    if key in {COPLANAR, "flat", "spur"}:
        return COPLANAR
    if key in {CORNER, "90", "90-degree", "bevel", "right-angle"}:
        return CORNER
    raise ValueError("mesh mode must be coplanar or a 90-degree turn")


@dataclass(frozen=True)
class Pair:
    """A validated mesh. Radii are pitch radii, in tiles."""

    radius_a: float
    radius_b: float
    teeth_a: int
    teeth_b: int
    mode: str
    module: float

    @property
    def centers(self):
        return self.radius_a + self.radius_b

    @property
    def outer_a(self):
        return outer_radius(self.radius_a, self.module)

    @property
    def outer_b(self):
        return outer_radius(self.radius_b, self.module)

    @property
    def root_a(self):
        return root_radius(self.radius_a, self.module)

    @property
    def root_b(self):
        return root_radius(self.radius_b, self.module)

    @property
    def ratio(self):
        """Driven turns per drive turn. External and bevel pairs reverse."""
        return -self.teeth_a / self.teeth_b


def check_pair(radius_a, radius_b, teeth_a, teeth_b, mesh_mode):
    """Refuse a pair that cannot mesh. Shared pitch means one module."""
    radius_a = _as_radius(radius_a, "radius A")
    radius_b = _as_radius(radius_b, "radius B")
    teeth_a = _as_teeth(teeth_a, "tooth count A")
    teeth_b = _as_teeth(teeth_b, "tooth count B")
    mode = _normalize_mode(mesh_mode)
    if teeth_a < MIN_TEETH or teeth_b < MIN_TEETH:
        raise ValueError("tooth counts cannot share a pitch below eight teeth")
    module_a = module_of(radius_a, teeth_a)
    module_b = module_of(radius_b, teeth_b)
    if abs(module_a - module_b) > PITCH_TOL * max(module_a, module_b):
        raise ValueError("tooth counts cannot share a pitch")
    module = 0.5 * (module_a + module_b)
    if module < 0.028:
        raise ValueError("the chosen mode cannot place the wheels in mesh")
    pair = Pair(radius_a, radius_b, teeth_a, teeth_b, mode, module)
    if hub_radius(radius_a, module) >= pair.root_a or hub_radius(radius_b, module) >= pair.root_b:
        raise ValueError("the chosen mode cannot place the wheels in mesh")
    if mode == COPLANAR:
        # Working clearance: the tip of each wheel must stop short of the mate's root.
        if pair.centers - pair.outer_a <= pair.root_b or pair.centers - pair.outer_b <= pair.root_a:
            raise ValueError("the chosen mode cannot place the wheels in mesh")
        if pair.outer_a + pair.outer_b <= pair.centers:
            raise ValueError("the chosen mode cannot place the wheels in mesh")
    else:
        face = bevel_face(radius_a, radius_b, module)
        if face >= min(radius_a, radius_b):
            raise ValueError("the chosen mode cannot place the wheels in mesh")
        if cone_angle(radius_a, radius_b) <= 0 or cone_angle(radius_b, radius_a) <= 0:
            raise ValueError("the chosen mode cannot place the wheels in mesh")
    return pair


def spur_outline(teeth, radius, module, phase=0.0):
    """Trapezoidal spur teeth with backlash, tooth 0 centered on `phase`."""
    pitch = tau / teeth
    outer = outer_radius(radius, module)
    root = root_radius(radius, module)
    half_tip = pitch * 0.155
    half_pitch = pitch * 0.215
    half_root = pitch * 0.275
    outline = []
    for i in range(teeth):
        center = phase + i * pitch
        outline.extend((
            (root * cos(center - pitch / 2), root * sin(center - pitch / 2)),
            (root * cos(center - half_root), root * sin(center - half_root)),
            (radius * cos(center - half_pitch), radius * sin(center - half_pitch)),
            (outer * cos(center - half_tip), outer * sin(center - half_tip)),
            (outer * cos(center + half_tip), outer * sin(center + half_tip)),
            (radius * cos(center + half_pitch), radius * sin(center + half_pitch)),
            (root * cos(center + half_root), root * sin(center + half_root)),
        ))
    return outline


def rack_outline(count, module, length=None):
    """Rack teeth along local X. Stored as XY with +Y up; a gap sits at X = 0."""
    pitch = pi * module
    add, ded = ADDENDUM * module, DEDENDUM * module
    if length is None:
        length = count * pitch + 0.22
    x0, x1 = -length / 2, length / 2
    gap = pitch * 0.52
    tip = pitch * 0.30
    # Half-pitch shift leaves a gap under the pinion tooth.
    centers = [(i - (count - 1) / 2) * pitch + pitch / 2 for i in range(count)]
    outline = [(x0, -ded - 0.08), (x1, -ded - 0.08), (x1, -ded)]
    for mid in reversed(centers):
        outline.extend((
            (mid + gap / 2, -ded),
            (mid + gap / 2, 0.0),
            (mid + tip / 2, add),
            (mid - tip / 2, add),
            (mid - gap / 2, 0.0),
            (mid - gap / 2, -ded),
        ))
    outline.append((x0, -ded))
    return outline


@dataclass(frozen=True)
class MeshSpin:
    """Driven wheel follows the driver by the tooth ratio."""

    drive: Spin
    ratio: float
    offset: float = 0.0

    def angle(self, phase: float) -> float:
        return self.ratio * self.drive.angle(phase) + tau * self.offset


@dataclass(frozen=True)
class RackTravel:
    """Rack shift equals pitch-radius arc of the pinion."""

    drive: Spin
    pitch_radius: float
    sign: float = 1.0

    def displacement(self, phase: float) -> float:
        return self.sign * self.pitch_radius * self.drive.angle(phase)


def driven_offset(teeth_b):
    """Half a tooth so a gap of B faces a tooth of A on the line of centers."""
    return 0.5 - 0.5 / teeth_b


def gear_pair(radius_a, radius_b, teeth_a, teeth_b, mesh_mode):
    """Build a meshed pair. Mode is coplanar or a 90-degree turn."""
    pair = check_pair(radius_a, radius_b, teeth_a, teeth_b, mesh_mode)
    if pair.mode == COPLANAR:
        return _coplanar_assembly(pair, FLAT_STILL)
    return _corner_assembly(pair, CORNER_STILL)


def rack_drive(radius=RACK_RADIUS, teeth=RACK_TEETH, count=RACK_COUNT, drive=RACK_STILL):
    radius = _as_radius(radius, "radius")
    teeth = _as_teeth(teeth, "tooth count")
    if teeth < MIN_TEETH:
        raise ValueError("tooth counts cannot share a pitch below eight teeth")
    if not isinstance(count, int) or count < 5:
        raise ValueError("a rack needs at least five teeth")
    module = module_of(radius, teeth)
    return _rack_assembly(radius, teeth, module, count, drive)


def flat_pair(drive=FLAT_STILL):
    pair = check_pair(FLAT_RADIUS_A, FLAT_RADIUS_B, FLAT_TEETH_A, FLAT_TEETH_B, COPLANAR)
    return _coplanar_assembly(pair, drive)


def corner_pair(drive=CORNER_STILL):
    pair = check_pair(CORNER_RADIUS_A, CORNER_RADIUS_B, CORNER_TEETH_A, CORNER_TEETH_B, CORNER)
    return _corner_assembly(pair, drive)


def _hone_flanks(obj, finish, *, rack=False):
    """Select tooth sides by local orientation, preserving the cast faces and bevels."""
    slot = len(obj.data.materials)
    obj.data.materials.append(finish)
    for face in obj.data.polygons:
        nx, ny, nz = face.normal
        if abs(nz) > .8:
            continue
        x, y, _ = face.center
        if rack:
            flank = y > -.08 and abs(nx) > .8
        else:
            # The flank normal runs across the radius. Lands face radially out.
            flank = abs(x * ny - y * nx) > .65 * hypot(x, y)
        if flank:
            face.material_index = slot


def _spur_wheel(name, radius, teeth, module, axis=FRONT):
    def build(p):
        from ironwork import cylinder, extrude, pin, ring

        axle = axis
        rim = extrude("Gear rim", (0, 0, 0), spur_outline(teeth, radius, module),
                0.092, p.sand_cast, 0.007, p.wear, axle)
        _hone_flanks(rim, p.honed)
        ring("Web", (0, 0, 0), root_radius(radius, module) - 0.006,
             hub_radius(radius, module) + 0.01, 0.058, p.black, axle, 0.004, p.sand_cast)
        cylinder("Hub", (0, 0, 0), hub_radius(radius, module), 0.14, p.black, axle, edge=p.sand_cast)
        cylinder("Shaft", (0, 0, 0), shaft_radius(radius), 0.46, p.honed, axle, 16, 0.004)
        pin(p, (0, -0.10, 0) if axle == FRONT else (0, 0, 0.10), 0.062, axle)

    return Part(name, build, {
        "hub": Socket("shaft", axis=axis),
        "rim": Socket("index", (radius, 0, 0) if axis == FRONT else (radius, 0, 0), axis),
    })


def _coplanar_stand(pair):
    def build(p):
        cast, rain, _ = p.seam_finishes
        from ironwork import FRONT as AXLE, UP as VERT, bar, box, cylinder, extrude, pin, ring

        span = pair.centers + pair.outer_a + pair.outer_b + 0.42
        bed = FLAT_Z - max(pair.outer_a, pair.outer_b) - 0.16
        box("Bed", (0.0, 0.08, bed), (span, 0.78, 0.11), rain, 0.028, p.sand_cast)
        box("Front lip", (0.0, -0.30, bed + 0.025), (span - 0.06, 0.055, 0.05), p.sand_cast)
        for x, radius in ((-pair.centers / 2, pair.radius_a), (pair.centers / 2, pair.radius_b)):
            extrude("Pedestal", (x, 0.24, FLAT_Z),
                    [(-0.20, bed - FLAT_Z + 0.04), (0.20, bed - FLAT_Z + 0.04),
                     (0.11, 0.04), (0, 0.13), (-0.11, 0.04)],
                    0.18, rain, 0.018, p.sand_cast)
            cylinder("Journal", (x, 0.16, FLAT_Z), 0.11, 0.22, cast, AXLE, edge=p.wear)
            box("Foot", (x, 0.16, bed + 0.08), (0.38, 0.40, 0.09), cast, 0.014, p.black)
            for dx in (-0.12, 0.12):
                pin(p, (x + dx, 0.02, bed + 0.14), 0.044, VERT)
            ring("Collar", (x, -0.08, FLAT_Z), 0.095, 0.048, 0.045, cast, AXLE, edge=p.wear)
        bar("Stay", (-pair.centers / 2, 0.26, bed + 0.12), (pair.centers / 2, 0.26, bed + 0.12),
            0.07, 0.07, rain)

    return build


def _coplanar_assembly(pair, drive):
    stand = _coplanar_stand(pair)
    gear_a = _spur_wheel("Drive gear", pair.radius_a, pair.teeth_a, pair.module)
    gear_b = _spur_wheel("Driven gear", pair.radius_b, pair.teeth_b, pair.module)
    y = FLAT_Y
    z = FLAT_Z
    bed = z - max(pair.outer_a, pair.outer_b) - 0.16
    return Part("Flat pair", stand, {
        "foot": Socket("base", (0, 0, bed - 0.06)),
        "drive": Socket("shaft", (-pair.centers / 2, y, z), FRONT),
        "driven": Socket("shaft", (pair.centers / 2, y, z), FRONT),
    }, (
        Joint("drive", gear_a, "hub", drive),
        Joint("driven", gear_b, "hub", MeshSpin(drive, pair.ratio, driven_offset(pair.teeth_b))),
    ))


def _corner_stand(pair):
    def build(p):
        cast, rain, _ = p.seam_finishes
        from ironwork import UP as VERT, box, cylinder, pin, ring

        apex = _corner_apex(pair)
        a_at = _corner_drive_at(pair)
        b_at = _corner_driven_at(pair)
        bed = apex[2] - pair.outer_b - 0.46
        box("Bed", (0.06, -0.04, bed),
            (pair.outer_a * 2 + 0.95, pair.outer_b * 2 + 1.15, 0.11), rain, 0.028, p.sand_cast)
        box("Front lip", (0.06, -pair.outer_a - 0.42, bed + 0.025),
            (pair.outer_a * 2 + 0.88, 0.055, 0.048), p.sand_cast)
        # Upright shaft: bearing above the horizontal bevel, clear of the rim.
        rise = a_at[2] + 0.5 * bevel_face(pair.radius_a, pair.radius_b, pair.module) + 0.16
        cylinder("Upright journal", (a_at[0], a_at[1], rise), 0.10, 0.16, cast, VERT, edge=p.wear)
        ring("Upright collar", (a_at[0], a_at[1], rise - 0.10), 0.09, 0.046, 0.04, cast, VERT, edge=p.wear)
        post = (a_at[0] - pair.outer_a - 0.18, a_at[1] + 0.10, (rise + bed + 0.10) / 2)
        box("Rear post", post, (0.14, 0.14, rise - bed - 0.10), rain, 0.012, p.black)
        box("Post foot", (post[0], post[1], bed + 0.10), (0.32, 0.32, 0.08), cast, 0.012, p.sand_cast)
        pin(p, (post[0], post[1], bed + 0.16), 0.042, VERT)
        box("Yoke", ((a_at[0] + post[0]) / 2, a_at[1] + 0.04, rise),
            (abs(a_at[0] - post[0]) + 0.08, 0.12, 0.08), rain, 0.01, p.sand_cast)
        # Cross shaft: bearing past the heel, along the driven axis, outside the rim.
        heel = 0.5 * bevel_face(pair.radius_b, pair.radius_a, pair.module) + 0.16
        journal = _add(b_at, _mul(CORNER_DRIVEN_AXIS, heel))
        cylinder("Cross journal", journal, 0.10, 0.16, cast, CORNER_DRIVEN_AXIS, edge=p.wear)
        collar = _add(b_at, _mul(CORNER_DRIVEN_AXIS, heel - 0.10))
        ring("Cross collar", collar, 0.09, 0.046, 0.04, cast, CORNER_DRIVEN_AXIS, edge=p.wear)
        post_b = (journal[0], journal[1], (journal[2] + bed + 0.10) / 2)
        box("Cross post", post_b, (0.14, 0.14, max(0.18, journal[2] - bed - 0.10)), rain, 0.012, p.black)
        box("Cross foot", (journal[0], journal[1], bed + 0.10), (0.32, 0.32, 0.08), cast, 0.012, p.sand_cast)
        pin(p, (journal[0] + 0.10, journal[1], bed + 0.16), 0.042, VERT)

    return build


def _corner_apex(pair):
    return (0.02, 0.10, 0.34)


def _corner_drive_at(pair):
    return _add(_corner_apex(pair), _mul(CORNER_DRIVE_AXIS, pair.radius_b))


def _corner_driven_at(pair):
    return _add(_corner_apex(pair), _mul(CORNER_DRIVEN_AXIS, pair.radius_a))


def _corner_mesh_point(pair):
    apex = _corner_apex(pair)
    return _add(apex, _add(_mul(CORNER_DRIVE_AXIS, pair.radius_b),
                           _mul(CORNER_DRIVEN_AXIS, pair.radius_a)))


def _corner_assembly(pair, drive):
    mesh = _corner_mesh_point(pair)
    drive_at = _corner_drive_at(pair)
    driven_at = _corner_driven_at(pair)
    a_dir = (mesh[0] - drive_at[0], mesh[1] - drive_at[1], mesh[2] - drive_at[2])
    b_dir = (mesh[0] - driven_at[0], mesh[1] - driven_at[1], mesh[2] - driven_at[2])
    a_phase = local_mesh_angle(CORNER_DRIVE_AXIS, a_dir)
    b_gap = local_mesh_angle(CORNER_DRIVEN_AXIS, b_dir)
    gear_a = _phased_bevel("Horizontal bevel", pair.radius_a, pair.radius_b,
                           pair.teeth_a, pair.module, CORNER_DRIVE_AXIS, a_phase)
    gear_b = _phased_bevel("Cross bevel", pair.radius_b, pair.radius_a,
                           pair.teeth_b, pair.module, CORNER_DRIVEN_AXIS,
                           b_gap - pi / pair.teeth_b)
    bed = _corner_apex(pair)[2] - pair.outer_b - 0.46
    return Part("Corner pair", _corner_stand(pair), {
        "foot": Socket("base", (0, 0, bed - 0.06)),
        "drive": Socket("shaft", drive_at, CORNER_DRIVE_AXIS),
        "driven": Socket("shaft", driven_at, CORNER_DRIVEN_AXIS),
        "apex": Socket("index", _corner_apex(pair), UP),
    }, (
        Joint("drive", gear_a, "hub", drive),
        Joint("driven", gear_b, "hub", MeshSpin(drive, pair.ratio, 0.0)),
    ))


def _phased_bevel(name, radius, other, teeth, module, axis, phase):
    face = bevel_face(radius, other, module)
    gamma = cone_angle(radius, other)

    def build(p):
        from ironwork import cylinder, pin

        bevel_blank_phased(p, teeth, radius, other, module, face, gamma, axis, phase)
        heel = 0.48 * face
        hub_at = _mul(axis, heel + 0.04)
        shaft_at = _mul(axis, 0.10)
        pin_at = _mul(axis, heel + 0.12)
        cylinder("Hub", hub_at, hub_radius(radius, module), 0.12, p.black, axis, edge=p.sand_cast)
        cylinder("Shaft", shaft_at, shaft_radius(radius), 0.52, p.honed, axis, 16, 0.004)
        pin(p, pin_at, 0.058, axis)

    apex_local = _mul(axis, -other)
    return Part(name, build, {
        "hub": Socket("shaft", axis=axis),
        "apex": Socket("index", apex_local, axis),
    })


def bevel_blank_phased(p, teeth, radius, other, module, face, gamma, axis, phase):
    from ironwork import mesh

    apex_z = -other
    z_toe = -0.52 * face
    z_heel = 0.48 * face
    stations = (z_toe, 0.5 * (z_toe + z_heel), z_heel)
    verts = []
    faces = []

    def pitch_at(z):
        return radius * (z - apex_z) / (0.0 - apex_z)

    rings = []
    pitch = tau / teeth
    half_tip = pitch * 0.15
    half_root = pitch * 0.30
    for z in stations:
        pr = pitch_at(z)
        add = ADDENDUM * module * (pr / radius)
        ded = DEDENDUM * module * (pr / radius)
        outer, root = pr + add, max(pr - ded, pr * 0.45)
        ring = []
        for i in range(teeth):
            center = phase + i * pitch
            for ang, rad in (
                (center - pitch / 2, root),
                (center - half_root, root),
                (center - half_tip, outer),
                (center + half_tip, outer),
                (center + half_root, root),
            ):
                ring.append((rad * cos(ang), rad * sin(ang), z))
        rings.append(ring)

    n = len(rings[0])
    for ring in rings:
        verts.extend(ring)
    for s in range(len(rings) - 1):
        base = s * n
        nxt = (s + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((base + i, base + j, nxt + j, nxt + i))
    heel = (len(rings) - 1) * n
    faces.append(tuple(range(heel, heel + n)))
    faces.append(tuple(reversed(range(n))))
    # Axis UP keeps local Z; FRONT rotates local Z onto âˆ’Y.
    rim = mesh("Bevel rim", verts, faces, p.sand_cast, (0, 0, 0), 0.005, p.wear, axis)
    _hone_flanks(rim, p.honed)

    from ironwork import cylinder, ring as iron_ring
    heel_r = pitch_at(z_heel)
    web_at = _mul(axis, z_heel - 0.012)
    collar_at = _mul(axis, z_heel + 0.01)
    cylinder("Bevel web", web_at, max(root_radius(heel_r, module) - 0.01, 0.08),
             0.028, p.black, axis, 28, 0.004, p.sand_cast)
    iron_ring("Heel collar", collar_at, hub_radius(radius, module) + 0.03,
              hub_radius(radius, module) - 0.01, 0.03, p.sand_cast, axis, edge=p.wear)
    # Back cone makes the pitch cone read even when the teeth are foreshortened.
    toe_r = max(pitch_at(z_toe) - 0.4 * module, 0.06)
    cone_bevel(p, axis, z_toe, z_heel, toe_r, max(root_radius(heel_r, module) - 0.02, toe_r + 0.02))
    del gamma


def cone_bevel(p, axis, z_toe, z_heel, toe_r, heel_r):
    from ironwork import mesh

    sides = 28
    verts = []
    faces = []
    for z, radius in ((z_toe, toe_r), (z_heel, heel_r)):
        for i in range(sides):
            a = tau * i / sides
            verts.append((radius * cos(a), radius * sin(a), z))
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((i, j, sides + j, sides + i))
    faces.append(tuple(reversed(range(sides))))
    faces.append(tuple(range(sides, sides * 2)))
    mesh("Pitch cone", verts, faces, p.black, (0, 0, 0), 0.004, p.sand_cast, axis)


def _rack_stand(radius, module, count):
    def build(p):
        cast, rain, _ = p.seam_finishes
        from ironwork import FRONT as AXLE, RIGHT as SLIDE, UP as VERT, box, cylinder, pin, ring

        pitch = pi * module
        length = count * pitch + 0.28
        pinion_z = 0.28
        box("Bed", (0.0, 0.06, pinion_z - radius - 0.38), (length + 0.55, 0.72, 0.11), rain, 0.028, p.sand_cast)
        box("Front lip", (0.0, -0.28, pinion_z - radius - 0.355), (length + 0.48, 0.055, 0.048), p.sand_cast)
        from ironwork import extrude
        extrude("Pedestal", (0.0, 0.24, pinion_z),
                [(-0.20, -0.56), (0.20, -0.56), (0.11, 0.04), (0, 0.13), (-0.11, 0.04)],
                0.18, rain, 0.018, p.sand_cast)
        cylinder("Journal", (0.0, 0.18, pinion_z), 0.11, 0.22, cast, AXLE, edge=p.wear)
        ring("Collar", (0.0, -0.02, pinion_z), 0.095, 0.048, 0.045, cast, AXLE, edge=p.wear)
        box("Foot", (0.0, 0.16, pinion_z - radius - 0.30), (0.38, 0.40, 0.09), cast, 0.014, p.black)
        for dx in (-0.12, 0.12):
            pin(p, (dx, 0.02, pinion_z - radius - 0.24), 0.044, VERT)
        rail_z = pinion_z - radius - DEDENDUM * module - 0.09
        box("Rack bed", (0.0, 0.02, rail_z), (length + 0.10, 0.22, 0.06), p.honed, 0.01, p.black)
        for x in (-length / 2 + 0.06, length / 2 - 0.06):
            box("Rack guide", (x, 0.02, rail_z + 0.07), (0.08, 0.26, 0.12), cast, 0.008, p.sand_cast)
            ring("Guide bush", (x, 0.02, rail_z + 0.07), 0.055, 0.028, 0.10, p.honed, SLIDE, edge=p.wear)
        del AXLE

    return build


def _rack_pinion(radius, teeth, module):
    def build(p):
        from ironwork import FRONT as AXLE, cylinder, extrude, pin, ring

        # Tooth 0 centered on local âˆ’Y so it points down after the FRONT alignment.
        rim = extrude("Pinion rim", (0, 0, 0), spur_outline(teeth, radius, module, phase=-pi / 2),
                0.092, p.sand_cast, 0.007, p.wear, AXLE)
        _hone_flanks(rim, p.honed)
        ring("Web", (0, 0, 0), root_radius(radius, module) - 0.006,
             hub_radius(radius, module) + 0.01, 0.058, p.black, AXLE, 0.004, p.sand_cast)
        cylinder("Hub", (0, 0, 0), hub_radius(radius, module), 0.14, p.black, AXLE, edge=p.sand_cast)
        cylinder("Shaft", (0, 0, 0), shaft_radius(radius), 0.46, p.honed, AXLE, 16, 0.004)
        pin(p, (0, -0.10, 0), 0.062)

    return Part("Pinion", build, {
        "hub": Socket("shaft", axis=FRONT),
        "mesh": Socket("index", (0, 0, -radius), FRONT),
    })


def _rack_bar(module, count):
    def build(p):
        from ironwork import FRONT as AXLE, box, extrude

        # FRONT maps outline +Y onto world +Z, so the teeth stand up into the pinion.
        rim = extrude("Rack", (0, 0, 0), rack_outline(count, module),
                0.10, p.sand_cast, 0.006, p.wear, AXLE)
        _hone_flanks(rim, p.honed, rack=True)
        box("Rack sole", (0, 0, -DEDENDUM * module - 0.055),
            (count * pi * module + 0.16, 0.12, 0.04), p.black, 0.006, p.sand_cast)

    return Part("Rack", build, {
        "slide": Socket("slide", axis=RIGHT),
        "mesh": Socket("index", (0, 0, 0), UP),
    })


def _rack_assembly(radius, teeth, module, count, drive):
    pinion_z = 0.28
    # Gap of the rack under a downward pinion tooth: shift by half a linear pitch.
    still = RackTravel(drive, radius, sign=1.0)
    return Part("Rack drive", _rack_stand(radius, module, count), {
        "foot": Socket("base", (0, 0, pinion_z - radius - 0.44)),
        "drive": Socket("shaft", (0.0, 0.04, pinion_z), FRONT),
        "track": Socket("slide", (0.0, 0.04, pinion_z - radius), RIGHT),
    }, (
        Joint("drive", _rack_pinion(radius, teeth, module), "hub", drive),
        Joint("track", _rack_bar(module, count), "slide", still),
    ))


def stand_boxes(pair):
    """Axis-aligned stand volumes used to keep supports outside the rims."""
    if pair.mode == COPLANAR:
        boxes = []
        for x in (-pair.centers / 2, pair.centers / 2):
            boxes.append(((x, 0.24, FLAT_Z), (0.22, 0.20, 0.70)))
        return boxes
    a_at = _corner_drive_at(pair)
    b_at = _corner_driven_at(pair)
    heel = 0.5 * bevel_face(pair.radius_b, pair.radius_a, pair.module) + 0.16
    journal = _add(b_at, _mul(CORNER_DRIVEN_AXIS, heel))
    return [
        ((a_at[0] - pair.outer_a - 0.18, a_at[1] + 0.10, a_at[2]), (0.16, 0.16, 0.90)),
        ((journal[0], journal[1], journal[2]), (0.16, 0.16, 0.70)),
    ]


def box_clears_rim(center, size, gear_at, outer, axis, slab=0.12):
    """True when a stand box stays outside a turning rim."""
    cx, cy, cz = center
    sx, sy, sz = size
    ax, ay, az = axis
    corners = []
    alongs = []
    radials = []
    for dx in (-sx / 2, sx / 2):
        for dy in (-sy / 2, sy / 2):
            for dz in (-sz / 2, sz / 2):
                px, py, pz = cx + dx, cy + dy, cz + dz
                vx, vy, vz = px - gear_at[0], py - gear_at[1], pz - gear_at[2]
                along = vx * ax + vy * ay + vz * az
                rx, ry, rz = vx - along * ax, vy - along * ay, vz - along * az
                corners.append((px, py, pz))
                alongs.append(along)
                radials.append(hypot(rx, ry, rz))
    if max(alongs) < -slab or min(alongs) > slab:
        return True
    return min(radials) >= outer + 0.02


@dataclass(frozen=True)
class _GearCycle:
    """Unwrapped angle keeps the driven wheel texture continuous across turns."""
    turns: int

    def angle(self, phase):
        return tau * self.turns * phase


@dataclass(frozen=True)
class _RackCycle:
    """Reverse the preview pinion before the short rack runs out of travel."""
    turns: int = 1  # One out-and-back cycle for the preview renderer.

    def angle(self, phase):
        return .16 * sin(tau * phase) / RACK_RADIUS


STUDIES = {
    "gear-flat": flat_pair(_GearCycle(4)),
    "gear-corner": corner_pair(),
    "gear-rack": rack_drive(drive=_RackCycle()),
}
