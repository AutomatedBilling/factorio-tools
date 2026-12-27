"""Three crank-driven bellows. A pleated chamber is squeezed between iron plates."""

from math import cos, hypot, pi, sin, sqrt

from . import Joint, Part, Socket

FRONT = (0, -1, 0)
BACK = (0, 1, 0)
RIGHT = (1, 0, 0)
UP = (0, 0, 1)

WALL = 0.022
PANEL = 0.172
CLOSED_PITCH = 0.044
OPEN_PITCH = 0.205

# Horizontal squeeze: milder pitch change so the pleats read as one accordion.
H_PITCHES = (0.168, 0.162, 0.154, 0.140, 0.124, 0.110)
H_HALF_Y = 0.26
H_HALF_Z = 0.30
H_FIXED = -0.82
H_PLATE = 0.12
H_INNER = H_FIXED + 0.5 * H_PLATE
H_THROW = 0.24
H_CRANK = (1.10, -0.34, 0.18)
H_ANGLE = 0.52 * pi
H_DRIVE_Y = -0.34
H_SUPPORT_Y = 0.16
H_BED_TOP = -0.585
H_CRANK_REAR = 0.06

U_STATIONS_FOLDS = 5
U_STATIONS_CLOSED = 2
U_HALF = 0.40
U_PLATE_SPAN = 1.18
U_LOWER = -0.36
U_PLATE = 0.12
U_INNER = U_LOWER + 0.5 * U_PLATE
U_THROW = 0.26
U_CRANK = (0.94, -0.44, 0.04)
U_ANGLE = 0.56 * pi
U_YAW = 0.58
U_POST = 0.55
U_POST_RADIUS = 0.056

S_HINGE = (0.48, 0.0, -0.02)
S_WIDE = 1.18
S_HALF_Y = 0.32
S_LID = 0.42
S_FOLDS = 5
S_THROW = 0.24
S_CRANK = (-1.14, -0.50, 0.52)
S_ANGLE = 1.18 * pi
S_LUG = 0.88
S_BOARD = 0.09
S_LOWER_TOP = -0.145
S_LEATHER_HINGE = 0.035
S_BOARD_RIGHT = 0.82
S_TUYERE = (0.94, 0.0, -0.10)
S_TUYERE_LEN = 0.34


def accordion_stations(folds, closed, panel=PANEL, closed_pitch=CLOSED_PITCH,
                       open_pitch=OPEN_PITCH, closed_at_end=True):
    """Valley and ridge stations along a squeeze axis, starting at the clamp.

    Each half-fold keeps `panel` as its leather length, so a shorter pitch
    pushes the ridge farther out. Closed folds pack at one end of the chamber.
    """
    if folds < 2 or closed < 1 or closed >= folds:
        raise ValueError("need at least two folds, with some closed and some open")
    if not 0 < closed_pitch < open_pitch:
        raise ValueError("closed pitch must be positive and shorter than open pitch")
    if open_pitch >= 2 * panel:
        raise ValueError("open pitch would stretch the leather panel")
    pitches = []
    first_closed = folds - closed
    for i in range(folds):
        packed = i >= first_closed if closed_at_end else i < closed
        pitches.append(closed_pitch if packed else open_pitch)
    return graded_stations(pitches, panel)


def graded_stations(pitches, panel=PANEL):
    """Accordion stations from one pitch per fold. Panel length stays constant."""
    if len(pitches) < 2:
        raise ValueError("need at least two folds")
    if any(pitch <= 0 or pitch >= 2 * panel for pitch in pitches):
        raise ValueError("a fold pitch would stretch the leather panel")
    stations = [(0.0, 0.0)]
    travel = 0.0
    for pitch in pitches:
        half = 0.5 * pitch
        travel += half
        stations.append((travel, sqrt(panel * panel - half * half)))
        travel += half
        stations.append((travel, 0.0))
    return stations


def chamber_length(stations):
    return stations[-1][0]


def max_outset(stations):
    return max(outset for _, outset in stations)


def panel_lengths(stations, panel=PANEL):
    """Hypotenuse of each half-fold; every value should match `panel`."""
    lengths = []
    for (s0, o0), (s1, o1) in zip(stations, stations[1:]):
        lengths.append(hypot(s1 - s0, o1 - o0))
    return lengths


H_STATIONS = graded_stations(H_PITCHES)
H_LENGTH = chamber_length(H_STATIONS)
H_MOVE = H_INNER + H_LENGTH + 0.5 * H_PLATE
H_WRIST = (H_MOVE + 0.5 * H_PLATE + 0.08, H_DRIVE_Y, 0.08)

U_STATIONS = accordion_stations(U_STATIONS_FOLDS, U_STATIONS_CLOSED, closed_at_end=False)
U_LENGTH = chamber_length(U_STATIONS)
U_MOVE = U_INNER + U_LENGTH + 0.5 * U_PLATE
U_WRIST = (0.58, -0.22, U_MOVE + 0.03)


def crank_pin(center, throw, angle):
    return (center[0] + throw * cos(angle), center[1], center[2] + throw * sin(angle))


def rod_length(a, b):
    return hypot(a[0] - b[0], a[2] - b[2])


H_PIN = crank_pin(H_CRANK, H_THROW, H_ANGLE)
U_PIN = crank_pin(U_CRANK, U_THROW, U_ANGLE)
S_PIN = crank_pin(S_CRANK, S_THROW, S_ANGLE)
S_LUG_AT = (S_HINGE[0] - S_LUG * cos(S_LID), -0.46,
            S_HINGE[2] + 0.08 + S_LUG * sin(S_LID))
H_ROD = rod_length(H_PIN, H_WRIST)
U_ROD = rod_length(U_PIN, U_WRIST)
S_ROD = rod_length(S_PIN, S_LUG_AT)
H_GUIDE_Y = 0.54
H_PIN_LOW = H_CRANK[2] - H_THROW


def lid_underside(distance, lid=S_LID):
    """Lid underside height at a world-X distance from the hinge."""
    ht = 0.5 * S_BOARD
    along = (distance - ht * sin(lid)) / cos(lid)
    return S_HINGE[2] + along * sin(lid) - ht * cos(lid)


def smithy_gap(distance, lid=S_LID):
    return max(lid_underside(distance, lid) - S_LOWER_TOP, 0.035)


def wedge_stations(folds=S_FOLDS, lid=S_LID, wide=S_WIDE):
    """Stations from the wide mouth to the hinge, with the gap closing at the hinge."""
    if folds < 2:
        raise ValueError("a wedge needs at least two folds")
    stations = []
    for i in range(folds + 1):
        t = i / folds
        dist = wide * (1.0 - t)
        gap = smithy_gap(dist, lid)
        panel = 0.34
        half = 0.5 * gap
        if half >= panel:
            raise ValueError("wedge gap would stretch the leather panel")
        outset = sqrt(panel * panel - half * half)
        stations.append((dist, gap, outset))
    return stations


def wedge_fold_z(dist, t, lid=S_LID):
    """Height of a fold at fraction t from the flat lower board to the angled lid."""
    z0 = S_LOWER_TOP
    z1 = lid_underside(dist, lid)
    return z0 + t * (z1 - z0)


def wedge_fold_slope(t, lid=S_LID):
    """dz / d(distance from hinge). Bottom is flat; top follows the lid."""
    return t * sin(lid) / cos(lid)


S_STATIONS = wedge_stations()


def leather_shell(name, outer, inner, mat):
    """Loft a thick leather tube from matching outer and inner rings."""
    from core.ironwork import mesh

    if len(outer) != len(inner) or len(outer) < 2:
        raise ValueError("leather shell needs matching rings")
    n = len(outer[0])
    verts = [p for ring in outer for p in ring] + [p for ring in inner for p in ring]
    faces = []
    stride = len(outer) * n
    for i in range(len(outer) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
            ia, ib = stride + a, stride + b
            faces.append((ia + n, ib + n, ib, ia))
    for j in range(n):
        k = (j + 1) % n
        faces.append((j, stride + j, stride + k, k))
        last = (len(outer) - 1) * n
        faces.append((last + k, stride + last + k, stride + last + j, last + j))
    return mesh(name, verts, faces, mat, (0, 0, 0), 0.003)


def _yaw_xy(x, y, angle):
    return (x * cos(angle) - y * sin(angle), x * sin(angle) + y * cos(angle))


def _rect_ring(origin, axis, hy, hz, yaw=0.0):
    ox, oy, oz = origin
    if axis == "x":
        corners = [(ox, oy - hy, oz - hz), (ox, oy + hy, oz - hz),
                   (ox, oy + hy, oz + hz), (ox, oy - hy, oz + hz)]
    else:
        corners = [(ox - hy, oy - hz, oz), (ox + hy, oy - hz, oz),
                   (ox + hy, oy + hz, oz), (ox - hy, oy + hz, oz)]
    if not yaw:
        return corners
    turned = []
    for x, y, z in corners:
        rx, ry = _yaw_xy(x - ox, y - oy, yaw)
        turned.append((ox + rx, oy + ry, z))
    return turned


def build_accordion(origin, axis, stations, half_a, half_b, mat, wall=WALL, yaw=0.0):
    outer, inner = [], []
    start = origin[0] if axis == "x" else origin[2]
    for travel, outset in stations:
        if axis == "x":
            center = (start + travel, origin[1], origin[2])
        else:
            center = (origin[0], origin[1], start + travel)
        outer.append(_rect_ring(center, axis, half_a + outset, half_b + outset, yaw))
        inner.append(_rect_ring(center, axis,
                                max(half_a + outset - wall, 0.04),
                                max(half_b + outset - wall, 0.04), yaw))
    return leather_shell("Pleated chamber", outer, inner, mat)


def fold_outset(level, levels):
    if level in (0, levels):
        return 0.010
    return 0.128 if level % 2 else 0.016


def _wedge_side_point(dist, t, side, outset, mouth_corner=False):
    hx, hy, _hz = S_HINGE
    x = hx - dist - (outset if mouth_corner else 0.0)
    return (x, hy + side * (S_HALF_Y + outset), wedge_fold_z(dist, t))


def _wedge_mouth_point(u, t, outset):
    y = -(S_HALF_Y + outset) + u * 2.0 * (S_HALF_Y + outset)
    return (S_HINGE[0] - S_WIDE - outset, y, wedge_fold_z(S_WIDE, t))


def _wedge_back_point(u, t, outset):
    y = (S_HALF_Y + 0.55 * outset) - u * 2.0 * (S_HALF_Y + 0.55 * outset)
    return (S_HINGE[0] - S_LEATHER_HINGE + 0.35 * outset, y, wedge_fold_z(S_LEATHER_HINGE, t))


def wedge_ring(t, outset, samples=8):
    """Closed perimeter at fold fraction t: near side, mouth, far side, hinge back."""
    points = []
    span = S_WIDE - S_LEATHER_HINGE
    for i in range(samples + 1):
        dist = S_LEATHER_HINGE + span * i / samples
        points.append(_wedge_side_point(dist, t, -1, outset, mouth_corner=(i == samples)))
    for i in range(1, samples):
        points.append(_wedge_mouth_point(i / samples, t, outset))
    for i in range(samples + 1):
        dist = S_WIDE - span * i / samples
        points.append(_wedge_side_point(dist, t, 1, outset, mouth_corner=(i == 0)))
    back = max(samples // 2, 3)
    for i in range(1, back):
        points.append(_wedge_back_point(i / back, t, outset))
    return points


def build_wedge_chamber(p):
    """Wedge leather with fold lines that grade from the flat board to the lid."""
    leather = p.iron
    levels = S_FOLDS * 2
    outer, inner = [], []
    for i in range(levels + 1):
        t = i / levels
        outset = fold_outset(i, levels)
        outer.append(wedge_ring(t, outset))
        inner.append(wedge_ring(t, max(outset - WALL, -0.008)))
    leather_shell("Wedge chamber", outer, inner, leather)
    _board_lips(leather)


def _board_lips(mat):
    """Seal the leather to both boards so the lid and base read as closed."""
    from core.ironwork import mesh

    hx = S_HINGE[0]
    samples = 12
    span = S_WIDE - S_LEATHER_HINGE
    hw = 0.425
    for name, t, lift in (("Lower lip", 0.0, -0.010), ("Lid lip", 1.0, 0.010)):
        verts = []
        faces = []
        for i in range(samples + 1):
            dist = S_LEATHER_HINGE + span * i / samples
            x = hx - dist
            z = wedge_fold_z(dist, t)
            verts.extend(((x, -hw, z), (x, hw, z), (x, -hw, z + lift), (x, hw, z + lift)))
        for i in range(samples):
            a = i * 4
            faces.append((a, a + 1, a + 5, a + 4))
            faces.append((a + 2, a + 6, a + 7, a + 3))
            faces.append((a, a + 4, a + 6, a + 2))
            faces.append((a + 1, a + 3, a + 7, a + 5))
        mesh(name, verts, faces, mat, (0, 0, 0), 0.002)


def _yawed_box(name, center, size, mat, yaw, bevel=0.012, edge=None):
    from core.ironwork import mesh

    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
    corners = []
    for z in (-hz, hz):
        for y in (-hy, hy):
            for x in (-hx, hx):
                rx, ry = _yaw_xy(x, y, yaw)
                corners.append((center[0] + rx, center[1] + ry, center[2] + z))
    faces = [
        (0, 1, 3, 2), (4, 6, 7, 5),
        (0, 4, 5, 1), (2, 3, 7, 6),
        (0, 2, 6, 4), (1, 5, 7, 3),
    ]
    return mesh(name, corners, faces, mat, (0, 0, 0), bevel, edge)


def _tuyere(p, origin, axis, length=0.30, radius=0.072):
    from core.ironwork import cylinder, ring

    cylinder("Tuyere", origin, radius, length, p.iron, axis, 16, 0.008, p.wear)
    tip = tuple(origin[i] + axis[i] * (0.5 * length + 0.025) for i in range(3))
    cylinder("Nozzle mouth", tip, radius * 0.58, 0.055, p.black, axis, 14, 0.004, p.wear)
    ring("Tuyere collar", origin, radius + 0.038, radius - 0.008, 0.05, p.black, axis, edge=p.iron)


def _crank(p, throw, angle, pin_y=-0.05, bulk=1.0):
    from core.ironwork import cylinder, extrude, pin

    tip = (throw * cos(angle), throw * sin(angle))
    heel = (-0.55 * throw * cos(angle), -0.55 * throw * sin(angle))
    nx, ny = -sin(angle), cos(angle)
    arm = 0.055 * bulk
    outline = [
        (heel[0] + 0.07 * bulk * nx, heel[1] + 0.07 * bulk * ny),
        (tip[0] + arm * nx, tip[1] + arm * ny),
        (tip[0] - arm * nx, tip[1] - arm * ny),
        (heel[0] - 0.07 * bulk * nx, heel[1] - 0.07 * bulk * ny),
    ]
    extrude("Crank arm", (0, 0.05, 0), outline, 0.085 * bulk, p.iron, 0.01, p.wear)
    extrude("Balance heel", (0, 0.05, 0),
            [(heel[0] + 0.09 * bulk * nx, heel[1] + 0.09 * bulk * ny),
             (heel[0] * 1.35 + 0.11 * bulk * nx, heel[1] * 1.35 + 0.11 * bulk * ny),
             (heel[0] * 1.35 - 0.11 * bulk * nx, heel[1] * 1.35 - 0.11 * bulk * ny),
             (heel[0] - 0.09 * bulk * nx, heel[1] - 0.09 * bulk * ny)],
            0.10 * bulk, p.black, 0.01, p.iron)
    cylinder("Shaft boss", (0, 0.05, 0), 0.095 * bulk, 0.13 * bulk, p.black, FRONT, edge=p.iron)
    cylinder("Crank cheek", (tip[0], 0.05, tip[1]), 0.072 * bulk, 0.10 * bulk, p.iron, FRONT, edge=p.black)
    cylinder("Crank pin", (tip[0], pin_y, tip[1]), 0.042 * bulk, 0.20 * bulk, p.burnished, FRONT)
    pin(p, (0, -0.08, 0), 0.062 * bulk)
    pin(p, (tip[0], pin_y - 0.08, tip[1]), 0.052 * bulk)


def _rod(p, start, end, bulk=1.0):
    from core.ironwork import bar, cylinder, ring

    bar("Connecting rod", start, end, 0.07 * bulk, 0.055 * bulk, p.iron, 0.008, p.wear)
    for point, radius in ((start, 0.078 * bulk), (end, 0.070 * bulk)):
        ring("Rod eye", point, radius, 0.040 * bulk, 0.10 * bulk, p.iron, FRONT, edge=p.wear)
        cylinder("Eye bushing", point, 0.040 * bulk, 0.12 * bulk, p.black, FRONT, 16, 0.003)


def build_horizontal_stand(p):
    from core.ironwork import bar, box, cylinder, pin, ring

    box("Bed", (0.02, 0.02, -0.64), (2.62, 1.16, 0.11), p.black, 0.028, p.iron)
    box("Front lip", (0.02, -0.54, -0.61), (2.54, 0.06, 0.05), p.iron)
    box("Fixed plate", (H_FIXED, 0.0, 0.06), (H_PLATE, 1.16, 0.92), p.iron, 0.016, p.wear)
    box("Fixed rim", (H_FIXED - 0.01, 0.0, 0.06), (0.04, 1.04, 0.82), p.black, 0.008, p.iron)
    _tuyere(p, (H_FIXED - 0.26, 0.0, 0.06), (-1, 0, 0), 0.36, 0.088)
    guide_z = -0.44
    for y in (-H_GUIDE_Y, H_GUIDE_Y):
        cylinder("Guide rod", ((H_INNER + H_MOVE) * 0.5, y, guide_z), 0.036,
                 H_LENGTH + 0.62, p.burnished, RIGHT, 16, 0.004)
        box("Guide block", (H_INNER - 0.04, y, guide_z), (0.12, 0.11, 0.14), p.black, 0.01, p.iron)
        box("Guide block", (H_MOVE + 0.30, y, guide_z), (0.12, 0.11, 0.14), p.black, 0.01, p.iron)
        pin(p, (H_INNER - 0.04, y, guide_z + 0.10), 0.038, UP)

    # The pillow block and short journal snout stay behind the crank plane.
    # The throw circle is in front of that housing, with daylight around it.
    box("Crank foot", (H_CRANK[0], H_SUPPORT_Y + 0.08, -0.55), (0.44, 0.40, 0.10), p.iron, 0.014, p.black)
    box("Rear pier", (H_CRANK[0], H_SUPPORT_Y + 0.10, -0.18), (0.22, 0.20, 0.62), p.black, 0.016, p.iron)
    box("Support arm", (H_CRANK[0], H_SUPPORT_Y + 0.06, H_CRANK[2]),
        (0.13, 0.14, 0.13), p.iron, 0.012, p.wear)
    cylinder("Crank journal", (H_CRANK[0], 0.02, H_CRANK[2]), 0.112, 0.20, p.iron, FRONT, edge=p.wear)
    ring("Journal collar", (H_CRANK[0], -0.10, H_CRANK[2]), 0.100, 0.050, 0.040, p.black, FRONT, edge=p.wear)
    bar("Stay", (H_FIXED, 0.34, -0.54), (H_CRANK[0], 0.34, -0.54), 0.07, 0.07, p.iron)
    for dx in (-0.12, 0.12):
        pin(p, (H_CRANK[0] + dx, H_SUPPORT_Y, -0.49), 0.042, UP)
    box("Plate foot", (H_FIXED, 0.0, -0.42), (0.22, 0.36, 0.34), p.black, 0.014, p.iron)


def build_horizontal_plate(p):
    from core.ironwork import box, cylinder, pin, ring

    box("Moving plate", (0, 0, 0), (H_PLATE, 1.16, 0.92), p.iron, 0.016, p.wear)
    box("Moving rim", (0.01, 0, 0), (0.04, 1.04, 0.82), p.black, 0.008, p.iron)
    box("Wrist lug", (0.5 * H_PLATE + 0.045, H_DRIVE_Y, 0.02), (0.09, 0.16, 0.16), p.black, 0.01, p.iron)
    cylinder("Wrist pin", (0.5 * H_PLATE + 0.08, H_DRIVE_Y, 0.02), 0.038, 0.18, p.burnished, FRONT)
    pin(p, (0.5 * H_PLATE + 0.08, H_DRIVE_Y - 0.10, 0.02), 0.05)
    for y in (-H_GUIDE_Y, H_GUIDE_Y):
        ring("Guide bush", (0, y, -0.50), 0.068, 0.038, 0.12, p.iron, RIGHT, edge=p.wear)


def build_horizontal_chamber(p):
    build_accordion((0, 0, 0.06), "x", H_STATIONS, H_HALF_Y, H_HALF_Z, p.iron)


def _upright_nozzle_pose():
    """Tuyere root on the yawed lower-plate edge, pointing out toward the camera."""
    edge = 0.5 * U_PLATE_SPAN
    local = (0.08, -edge)
    rx, ry = _yaw_xy(*local, U_YAW)
    ax, ay = _yaw_xy(0.0, -1.0, U_YAW)
    return (rx, ry, U_LOWER), (ax, ay, 0.0)


def build_upright_stand(p):
    from core.ironwork import bar, box, cylinder, pin, ring

    box("Bed", (0.14, -0.04, -0.64), (2.18, 1.28, 0.11), p.black, 0.028, p.iron)
    box("Front lip", (0.14, -0.66, -0.61), (2.10, 0.06, 0.05), p.iron)
    _yawed_box("Lower plate", (0.0, 0.0, U_LOWER), (U_PLATE_SPAN, U_PLATE_SPAN, U_PLATE),
               p.iron, U_YAW, 0.016, p.wear)
    _yawed_box("Lower rim", (0.0, 0.0, U_LOWER - 0.012), (U_PLATE_SPAN - 0.10, U_PLATE_SPAN - 0.10, 0.045),
               p.black, U_YAW, 0.008, p.iron)
    origin, axis = _upright_nozzle_pose()
    boss = (origin[0] - 0.04 * axis[0], origin[1] - 0.04 * axis[1], origin[2])
    _yawed_box("Nozzle boss", boss, (0.20, 0.16, 0.14), p.iron, U_YAW, 0.012, p.wear)
    cylinder("Nozzle neck", (origin[0] + 0.08 * axis[0], origin[1] + 0.08 * axis[1], origin[2]),
             0.078, 0.16, p.iron, axis, 16, 0.006, p.wear)
    _tuyere(p, (origin[0] + 0.22 * axis[0], origin[1] + 0.22 * axis[1], origin[2]),
            axis, 0.30, 0.086)
    post_h = U_LENGTH + 0.34
    for x, y in ((-U_POST, -U_POST), (U_POST, -U_POST), (-U_POST, U_POST), (U_POST, U_POST)):
        rx, ry = _yaw_xy(x, y, U_YAW)
        cylinder("Guide post", (rx, ry, U_LOWER + 0.5 * post_h), U_POST_RADIUS, post_h,
                 p.burnished, UP, 16, 0.005)
        box("Post foot", (rx, ry, U_LOWER - 0.01), (0.16, 0.16, 0.10), p.black, 0.01, p.iron)
        box("Post cap", (rx, ry, U_LOWER + post_h + 0.02), (0.12, 0.12, 0.06), p.iron, 0.008, p.wear)
    box("Crank pier", (U_CRANK[0], -0.30, -0.28), (0.32, 0.36, 0.58), p.black, 0.018, p.iron)
    cylinder("Crank journal", (U_CRANK[0], -0.38, U_CRANK[2]), 0.135, 0.28, p.iron, FRONT, edge=p.wear)
    ring("Journal collar", (U_CRANK[0], -0.54, U_CRANK[2]), 0.118, 0.060, 0.048, p.black, FRONT, edge=p.wear)
    box("Crank foot", (U_CRANK[0], -0.32, -0.55), (0.46, 0.48, 0.12), p.iron, 0.014, p.black)
    bar("Stay", (0.46, -0.16, -0.54), (U_CRANK[0], -0.16, -0.54), 0.09, 0.09, p.iron)
    bar("Lift stay", (0.46, -0.16, -0.18), (U_CRANK[0], -0.28, U_CRANK[2] - 0.08), 0.08, 0.08, p.iron)
    for dx in (-0.14, 0.14):
        pin(p, (U_CRANK[0] + dx, -0.02, -0.48), 0.048, UP)


def build_upright_plate(p):
    from core.ironwork import bar, box, cylinder, pin, ring

    _yawed_box("Upper plate", (0, 0, 0), (U_PLATE_SPAN, U_PLATE_SPAN, U_PLATE), p.iron, U_YAW, 0.016, p.wear)
    _yawed_box("Upper rim", (0, 0, 0.012), (U_PLATE_SPAN - 0.10, U_PLATE_SPAN - 0.10, 0.045),
               p.black, U_YAW, 0.008, p.iron)
    bar("Lift yoke", (0.08, -0.02, 0.05), (U_WRIST[0], U_WRIST[1], 0.05), 0.20, 0.15, p.iron, 0.014, p.wear)
    box("Wrist lug", (U_WRIST[0], U_WRIST[1], 0.03), (0.18, 0.18, 0.14), p.black, 0.012, p.iron)
    cylinder("Wrist pin", (U_WRIST[0], U_WRIST[1], 0.03), 0.046, 0.22, p.burnished, FRONT)
    pin(p, (U_WRIST[0], U_WRIST[1] - 0.12, 0.03), 0.058)
    for x, y in ((-U_POST, -U_POST), (U_POST, -U_POST), (-U_POST, U_POST), (U_POST, U_POST)):
        rx, ry = _yaw_xy(x, y, U_YAW)
        ring("Guide bush", (rx, ry, 0), 0.098, 0.058, 0.14, p.iron, UP, edge=p.wear)
        box("Bush ear", (rx, ry, 0), (0.16, 0.16, 0.08), p.black, 0.008, p.iron)


def build_upright_chamber(p):
    build_accordion((0, 0, 0), "z", U_STATIONS, U_HALF, U_HALF, p.iron, yaw=U_YAW)


def build_smithy_stand(p):
    from core.ironwork import bar, box, cylinder, pin, ring

    box("Bed", (-0.10, 0.06, -0.64), (2.42, 1.04, 0.11), p.black, 0.028, p.iron)
    box("Front lip", (-0.10, -0.44, -0.61), (2.34, 0.06, 0.05), p.iron)
    board_left = S_HINGE[0] - S_WIDE - 0.24
    board_len = S_BOARD_RIGHT - board_left
    board_x = 0.5 * (board_left + S_BOARD_RIGHT)
    box("Lower board", (board_x, 0.0, S_LOWER_TOP - 0.5 * S_BOARD),
        (board_len, 0.86, S_BOARD), p.iron, 0.014, p.wear)
    box("Lower rim", (board_x, 0.0, S_LOWER_TOP - S_BOARD - 0.02),
        (board_len - 0.08, 0.78, 0.04), p.black, 0.008, p.iron)
    box("Nozzle block", (S_BOARD_RIGHT - 0.04, 0.0, S_LOWER_TOP - 0.5 * S_BOARD),
        (0.22, 0.36, 0.16), p.iron, 0.012, p.wear)
    _tuyere(p, S_TUYERE, (1, 0, 0), S_TUYERE_LEN, 0.078)
    # Clamp strips nail the leather to the lower board on every open edge.
    box("Lower clamp", (board_x, -S_HALF_Y - 0.01, S_LOWER_TOP + 0.012),
        (S_WIDE + 0.10, 0.05, 0.028), p.black, 0.006, p.iron)
    box("Lower clamp", (board_x, S_HALF_Y + 0.01, S_LOWER_TOP + 0.012),
        (S_WIDE + 0.10, 0.05, 0.028), p.black, 0.006, p.iron)
    box("Mouth clamp", (S_HINGE[0] - S_WIDE - 0.02, 0.0, S_LOWER_TOP + 0.012),
        (0.05, 0.72, 0.028), p.black, 0.006, p.iron)
    box("Hinge clamp", (S_HINGE[0] - 0.05, 0.0, S_LOWER_TOP + 0.012),
        (0.06, 0.72, 0.028), p.black, 0.006, p.iron)
    cylinder("Hinge pin", (S_HINGE[0], 0.0, S_HINGE[2]), 0.044, 0.96, p.burnished, BACK, 16, 0.004)
    for y in (-0.44, 0.44):
        box("Hinge cheek", (S_HINGE[0], y, S_HINGE[2]), (0.16, 0.09, 0.18), p.black, 0.01, p.iron)
        pin(p, (S_HINGE[0], y + (0.06 if y > 0 else -0.06), S_HINGE[2]), 0.05, BACK)
    box("Crank pier", (S_CRANK[0], -0.34, 0.02), (0.24, 0.26, 0.96), p.black, 0.016, p.iron)
    cylinder("Crank journal", (S_CRANK[0], -0.40, S_CRANK[2]), 0.115, 0.24, p.iron, FRONT, edge=p.wear)
    ring("Journal collar", (S_CRANK[0], -0.54, S_CRANK[2]), 0.10, 0.052, 0.042, p.black, FRONT, edge=p.wear)
    box("Crank foot", (S_CRANK[0], -0.36, -0.55), (0.38, 0.42, 0.10), p.iron, 0.014, p.black)
    bar("Stay", (S_CRANK[0], 0.32, -0.54), (0.20, 0.32, -0.54), 0.07, 0.07, p.iron)
    for dx in (-0.11, 0.11):
        pin(p, (S_CRANK[0] + dx, -0.02, -0.49), 0.042, UP)
    box("Board foot", (board_left + 0.22, 0.0, -0.42), (0.32, 0.54, 0.34), p.black, 0.014, p.iron)
    box("Hinge foot", (S_HINGE[0] + 0.02, 0.0, -0.42), (0.34, 0.56, 0.34), p.black, 0.014, p.iron)


def build_smithy_lid(p):
    from core.ironwork import box, cylinder, pin

    _rotated_board(p, 1.42, 0.86, S_BOARD, S_LID)
    box("Hinge leaf", (-0.05 * cos(S_LID), 0.0, 0.05 * sin(S_LID)),
        (0.18, 0.78, 0.08), p.black, 0.01, p.iron)
    _rotated_clamp(p, 1.34, 0.86, S_LID)
    lug = (-S_LUG * cos(S_LID), -0.46, 0.08 + S_LUG * sin(S_LID))
    box("Drive lug", lug, (0.13, 0.15, 0.13), p.black, 0.01, p.iron)
    cylinder("Lid pin", lug, 0.040, 0.18, p.burnished, FRONT)
    pin(p, (lug[0], -0.56, lug[2]), 0.052)


def _rotated_board(p, length, width, thick, angle):
    from core.ironwork import mesh

    hw, ht = 0.5 * width, 0.5 * thick
    corners = []
    for x in (-0.02, -length):
        for y in (-hw, hw):
            for z in (-ht, ht):
                xr = x * cos(angle) + z * sin(angle)
                zr = -x * sin(angle) + z * cos(angle)
                corners.append((xr, y, zr))
    faces = [
        (0, 1, 3, 2), (4, 6, 7, 5),
        (0, 4, 5, 1), (2, 3, 7, 6),
        (0, 2, 6, 4), (1, 5, 7, 3),
    ]
    mesh("Upper board", corners, faces, p.iron, (0, 0, 0), 0.012, p.wear)
    rim = []
    for x in (-0.08, -length + 0.06):
        for y in (-hw + 0.04, hw - 0.04):
            for z in (ht, ht + 0.035):
                xr = x * cos(angle) + z * sin(angle)
                zr = -x * sin(angle) + z * cos(angle)
                rim.append((xr, y, zr))
    mesh("Upper rim", rim, faces, p.black, (0, 0, 0), 0.006, p.iron)


def _rotated_clamp(p, length, width, angle):
    from core.ironwork import mesh

    hw = 0.5 * width
    ht = 0.5 * S_BOARD
    faces = [
        (0, 1, 3, 2), (4, 6, 7, 5),
        (0, 4, 5, 1), (2, 3, 7, 6),
        (0, 2, 6, 4), (1, 5, 7, 3),
    ]
    for y0, y1 in ((-hw - 0.01, -hw + 0.04), (hw - 0.04, hw + 0.01)):
        corners = []
        for x in (-0.10, -length):
            for y in (y0, y1):
                for z in (-ht - 0.03, -ht):
                    xr = x * cos(angle) + z * sin(angle)
                    zr = -x * sin(angle) + z * cos(angle)
                    corners.append((xr, y, zr))
        mesh("Lid clamp", corners, faces, p.black, (0, 0, 0), 0.004, p.iron)


def horizontal():
    crank = Part("Horizontal crank", lambda p: _crank(p, H_THROW, H_ANGLE, bulk=1.18), {
        "hub": Socket("shaft", axis=FRONT),
        "throw": Socket("pin", (H_PIN[0] - H_CRANK[0], 0.0, H_PIN[2] - H_CRANK[2]), FRONT),
    })
    rod = Part("Horizontal rod", lambda p: _rod(p, (0, 0, 0),
                                               (H_WRIST[0] - H_PIN[0], H_WRIST[1] - H_PIN[1], H_WRIST[2] - H_PIN[2])), {
        "big_end": Socket("pin", axis=FRONT),
        "wrist": Socket("pin", (H_WRIST[0] - H_PIN[0], H_WRIST[1] - H_PIN[1], H_WRIST[2] - H_PIN[2]), FRONT),
    })
    plate = Part("Moving plate", build_horizontal_plate, {
        "guide": Socket("slide", axis=RIGHT),
        "wrist": Socket("pin", (0.5 * H_PLATE + 0.08, H_DRIVE_Y, 0.02), FRONT),
    })
    chamber = Part("Pleated chamber", build_horizontal_chamber, {
        "root": Socket("base"),
        "mouth": Socket("base", (H_LENGTH, 0, 0.06)),
    })
    return Part("Horizontal squeeze", build_horizontal_stand, {
        "foot": Socket("base", (0, 0, -0.695)),
        "axle": Socket("shaft", H_CRANK, FRONT),
        "track": Socket("slide", (H_MOVE, 0, 0.06), RIGHT),
        "chamber": Socket("base", (H_INNER, 0, 0)),
        "throw": Socket("pin", H_PIN, FRONT),
        "wrist": Socket("pin", H_WRIST, FRONT),
    }, (
        Joint("chamber", chamber, "root"),
        Joint("axle", crank, "hub"),
        Joint("track", plate, "guide"),
        Joint("throw", rod, "big_end"),
    ))


def upright():
    crank = Part("Upright crank", lambda p: _crank(p, U_THROW, U_ANGLE, bulk=1.28), {
        "hub": Socket("shaft", axis=FRONT),
        "throw": Socket("pin", (U_PIN[0] - U_CRANK[0], 0.0, U_PIN[2] - U_CRANK[2]), FRONT),
    })
    rod = Part("Upright rod", lambda p: _rod(p, (0, 0, 0),
                                            (U_WRIST[0] - U_PIN[0], U_WRIST[1] - U_PIN[1], U_WRIST[2] - U_PIN[2]),
                                            bulk=1.35), {
        "big_end": Socket("pin", axis=FRONT),
        "wrist": Socket("pin", (U_WRIST[0] - U_PIN[0], U_WRIST[1] - U_PIN[1], U_WRIST[2] - U_PIN[2]), FRONT),
    })
    plate = Part("Upper plate", build_upright_plate, {
        "guide": Socket("slide", axis=UP),
        "wrist": Socket("pin", (U_WRIST[0], U_WRIST[1], 0.03), FRONT),
    })
    chamber = Part("Pleated chamber", build_upright_chamber, {
        "root": Socket("base"),
        "mouth": Socket("base", (0, 0, U_LENGTH)),
    })
    return Part("Upright box", build_upright_stand, {
        "foot": Socket("base", (0, 0, -0.695)),
        "axle": Socket("shaft", U_CRANK, FRONT),
        "track": Socket("slide", (0.0, 0.0, U_MOVE), UP),
        "chamber": Socket("base", (0.0, 0.0, U_INNER)),
        "throw": Socket("pin", U_PIN, FRONT),
        "wrist": Socket("pin", U_WRIST, FRONT),
    }, (
        Joint("chamber", chamber, "root"),
        Joint("axle", crank, "hub"),
        Joint("track", plate, "guide"),
        Joint("throw", rod, "big_end"),
    ))


def smithy():
    crank = Part("Smithy crank", lambda p: _crank(p, S_THROW, S_ANGLE), {
        "hub": Socket("shaft", axis=FRONT),
        "throw": Socket("pin", (S_PIN[0] - S_CRANK[0], 0.0, S_PIN[2] - S_CRANK[2]), FRONT),
    })
    rod = Part("Smithy rod", lambda p: _rod(p, (0, 0, 0),
                                           (S_LUG_AT[0] - S_PIN[0], S_LUG_AT[1] - S_PIN[1], S_LUG_AT[2] - S_PIN[2])), {
        "big_end": Socket("pin", axis=FRONT),
        "wrist": Socket("pin", (S_LUG_AT[0] - S_PIN[0], S_LUG_AT[1] - S_PIN[1], S_LUG_AT[2] - S_PIN[2]), FRONT),
    })
    lid = Part("Hinged lid", build_smithy_lid, {
        "hinge": Socket("shaft", axis=BACK),
        "lug": Socket("pin", (S_LUG_AT[0] - S_HINGE[0], S_LUG_AT[1] - S_HINGE[1],
                              S_LUG_AT[2] - S_HINGE[2]), FRONT),
    })
    chamber = Part("Wedge chamber", build_wedge_chamber, {
        "root": Socket("base"),
        "mouth": Socket("base", (S_HINGE[0] - S_WIDE, 0, 0)),
    })
    return Part("Smithy wedge", build_smithy_stand, {
        "foot": Socket("base", (0, 0, -0.695)),
        "axle": Socket("shaft", S_CRANK, FRONT),
        "hinge": Socket("shaft", S_HINGE, BACK),
        "chamber": Socket("base"),
        "throw": Socket("pin", S_PIN, FRONT),
        "lug": Socket("pin", S_LUG_AT, FRONT),
    }, (
        Joint("chamber", chamber, "root"),
        Joint("axle", crank, "hub"),
        Joint("hinge", lid, "hinge"),
        Joint("throw", rod, "big_end"),
    ))


def horizontal_pose():
    return {
        "pin": H_PIN,
        "wrist": H_WRIST,
        "rod": H_ROD,
        "plate": H_MOVE,
        "chamber": H_LENGTH,
        "pitches": H_PITCHES,
        "support_clearance": H_SUPPORT_Y - (H_CRANK[1] + H_CRANK_REAR),
        "sweep_low": H_PIN_LOW,
    }


def upright_pose():
    origin, _axis = _upright_nozzle_pose()
    return {
        "pin": U_PIN,
        "wrist": U_WRIST,
        "rod": U_ROD,
        "plate": U_MOVE,
        "chamber": U_LENGTH,
        "closed": 2,
        "open": 3,
        "leather_half": U_HALF,
        "plate_half": 0.5 * U_PLATE_SPAN,
        "nozzle": origin,
    }


def smithy_pose():
    return {
        "pin": S_PIN,
        "lug": S_LUG_AT,
        "rod": S_ROD,
        "lid": S_LID,
        "gap_wide": smithy_gap(S_WIDE),
        "gap_hinge": smithy_gap(0.08),
        "tuyere": S_TUYERE,
        "board_right": S_BOARD_RIGHT,
        "fold_slope_bottom": wedge_fold_slope(0.0),
        "fold_slope_top": wedge_fold_slope(1.0),
    }


STUDIES = {
    "bellows-horizontal": horizontal(),
    "bellows-smithy": smithy(),
    "bellows-upright": upright(),
}
