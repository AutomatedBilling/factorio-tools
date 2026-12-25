"""Round crank, square rod and square slider. Pose is written from the crank angle."""

from dataclasses import dataclass
from math import atan2, cos, hypot, isfinite, sin, sqrt, tau

from . import Joint, Part, Socket, Spin

FRONT = (0, -1, 0)
UP = (0, 0, 1)
RIGHT = (1, 0, 0)

# Mid-stroke still so the three arms and both pins stay obvious.
STILL = Spin(offset=58 / 360)
GAP = 0.018
SAMPLES = 48


def _finite(*values):
    return all(isfinite(value) for value in values)


@dataclass(frozen=True)
class Pose:
    """One crank angle solved as a closed slider-crank, in the mechanism plane."""

    theta: float
    pin: tuple[float, float]
    slider: tuple[float, float]
    rod_angle: float

    @property
    def rod_length(self):
        return hypot(self.slider[0] - self.pin[0], self.slider[1] - self.pin[1])


@dataclass(frozen=True)
class Box:
    """Axis-aligned block in stand coordinates: center and full size."""

    name: str
    center: tuple[float, float, float]
    size: tuple[float, float, float]

    def inflated(self, gap=GAP):
        return Box(self.name, self.center, tuple(side + 2 * gap for side in self.size))


@dataclass(frozen=True)
class Layout:
    """Working sizes for one slider-crank. Plane `xz` faces the camera; `xy` lies on a bed."""

    crank: float
    rod: float
    offset: float
    plane: str
    construction: str
    disc_r: float
    hub_r: float
    pin_r: float
    rod_half: float
    slider_along: float
    slider_across: float
    slider_thick: float
    disc_along: float
    rod_along: float
    slider_along_pos: float
    hub_along: float
    guide0: float
    guide1: float
    rail_inner: float
    supports: tuple[Box, ...]

    def point(self, along, across, depth):
        if self.plane == "xz":
            return (along, depth, across)
        return (along, across, depth)


def solve_pose(theta, crank, rod, offset=0.0):
    """Crank pin, slider pin and rod angle. Slider stays on the line `across = offset`."""
    pin = (crank * cos(theta), crank * sin(theta))
    rise = offset - pin[1]
    reach = rod * rod - rise * rise
    if reach <= 1e-12:
        raise ValueError("connecting rod cannot reach the slider at this crank angle")
    slider = (pin[0] + sqrt(reach), offset)
    rod_angle = atan2(slider[1] - pin[1], slider[0] - pin[0])
    return Pose(theta, pin, slider, rod_angle)


def stroke_span(crank, rod, offset=0.0, samples=SAMPLES):
    xs = [solve_pose(tau * i / samples, crank, rod, offset).slider[0] for i in range(samples)]
    return min(xs), max(xs)


def dead_centers(crank, rod, offset=0.0, samples=360):
    """Crank angles at the two slider extremes."""
    poses = [solve_pose(tau * i / samples, crank, rod, offset) for i in range(samples)]
    inner = min(poses, key=lambda pose: pose.slider[0])
    outer = max(poses, key=lambda pose: pose.slider[0])
    return inner.theta, outer.theta


def _require_lengths(crank, rod, offset, travel, guide):
    if not _finite(crank, rod, offset) or crank <= 0 or rod <= 0:
        raise ValueError("crank length and connecting-rod length must be positive")
    if crank > 0.5 * rod:
        raise ValueError("crank is longer than half the connecting rod")
    if abs(offset) + crank >= rod:
        raise ValueError("chosen lengths and offset cannot complete a full crank turn")
    if travel is not None:
        if not isfinite(travel) or travel <= 0:
            raise ValueError("slider travel must be positive")
        lo, hi = stroke_span(crank, rod, offset)
        if abs((hi - lo) - travel) > 0.02:
            raise ValueError("slider travel does not match the crank and connecting rod")
    if guide is not None:
        if not _finite(*guide) or len(guide) != 2:
            raise ValueError("guide placement must be an (along, across) pair")


def _disc_hits_box(layout, box):
    """True when the crank disc, swept in its plane, meets a support."""
    cx, cy, cz = box.center
    sx, sy, sz = box.size
    if layout.plane == "xz":
        # Disc occupies Y around disc_along, circle in XZ about the pivot.
        if cy + sy / 2 < layout.disc_along - 0.045 or cy - sy / 2 > layout.disc_along + 0.045:
            return False
        nearest_x = min(max(0.0, cx - sx / 2), cx + sx / 2)
        nearest_z = min(max(0.0, cz - sz / 2), cz + sz / 2)
        return hypot(nearest_x, nearest_z) < layout.disc_r + GAP
    if cz + sz / 2 < layout.disc_along - 0.045 or cz - sz / 2 > layout.disc_along + 0.045:
        return False
    nearest_x = min(max(0.0, cx - sx / 2), cx + sx / 2)
    nearest_y = min(max(0.0, cy - sy / 2), cy + sy / 2)
    return hypot(nearest_x, nearest_y) < layout.disc_r + GAP


def _segment_hits_box(start, end, box, radius):
    """Capsule vs AABB in 3D, sampled along the rod."""
    steps = 14
    inflated = box.inflated(radius)
    ix, iy, iz = inflated.center
    hx, hy, hz = (side / 2 for side in inflated.size)
    for i in range(steps + 1):
        t = i / steps
        x = start[0] + (end[0] - start[0]) * t
        y = start[1] + (end[1] - start[1]) * t
        z = start[2] + (end[2] - start[2]) * t
        if abs(x - ix) <= hx and abs(y - iy) <= hy and abs(z - iz) <= hz:
            return True
    return False


def _point_in_box(point, box, pad=0.0):
    return all(abs(point[i] - box.center[i]) <= box.size[i] / 2 + pad for i in range(3))


def check_pose(layout, theta):
    """Raise if this crank angle binds or intersects."""
    pose = solve_pose(theta, layout.crank, layout.rod, layout.offset)
    if abs(pose.rod_length - layout.rod) > 1e-9:
        raise ValueError("connecting rod length drifted")
    pin = layout.point(pose.pin[0], pose.pin[1], layout.rod_along)
    slider = layout.point(pose.slider[0], pose.slider[1], layout.rod_along)
    hub = layout.point(0.0, 0.0, layout.hub_along)
    # Rod vs hub: 3D distance from hub center to the rod segment, minus radii.
    vx, vy, vz = (slider[i] - pin[i] for i in range(3))
    wx, wy, wz = (hub[i] - pin[i] for i in range(3))
    span = vx * vx + vy * vy + vz * vz
    t = 0.0 if span == 0 else max(0.0, min(1.0, (wx * vx + wy * vy + wz * vz) / span))
    closest = (pin[0] + t * vx, pin[1] + t * vy, pin[2] + t * vz)
    if hypot(closest[0] - hub[0], closest[1] - hub[1], closest[2] - hub[2]) < layout.hub_r + layout.rod_half + GAP:
        raise ValueError("connecting rod hits the crank hub")
    slider_center = layout.point(pose.slider[0], pose.slider[1], layout.slider_along_pos)
    if layout.plane == "xz":
        slider_box = Box("slider", slider_center, (2 * layout.slider_along, 2 * layout.slider_thick, 2 * layout.slider_across))
        if hypot(pose.slider[0], pose.slider[1]) < layout.disc_r + layout.slider_along + GAP:
            # Disc is behind the slider in Y; still keep the square clear of the disc circle in plane
            # only when their Y ranges meet.
            disc_y0, disc_y1 = layout.disc_along - 0.04, layout.disc_along + 0.04
            sl_y0 = slider_center[1] - layout.slider_thick
            sl_y1 = slider_center[1] + layout.slider_thick
            if sl_y0 < disc_y1 and sl_y1 > disc_y0:
                raise ValueError("slider hits the crank")
        if pose.slider[0] - layout.slider_along < layout.guide0 - 0.04:
            raise ValueError("slider left the guide")
        if pose.slider[0] + layout.slider_along > layout.guide1 + 0.04:
            raise ValueError("slider left the guide")
        if abs(pose.slider[1] - layout.offset) > 1e-9:
            raise ValueError("slider left the guide line")
    else:
        slider_box = Box("slider", slider_center, (2 * layout.slider_along, 2 * layout.slider_across, 2 * layout.slider_thick))
        disc_z0, disc_z1 = layout.disc_along - 0.04, layout.disc_along + 0.04
        sl_z0 = slider_center[2] - layout.slider_thick
        sl_z1 = slider_center[2] + layout.slider_thick
        if hypot(pose.slider[0], pose.slider[1]) < layout.disc_r + layout.slider_along + GAP:
            if sl_z0 < disc_z1 and sl_z1 > disc_z0:
                raise ValueError("slider hits the crank")
        if pose.slider[0] - layout.slider_along < layout.guide0 - 0.04:
            raise ValueError("slider left the guide")
        if pose.slider[0] + layout.slider_along > layout.guide1 + 0.04:
            raise ValueError("slider left the guide")
        if abs(pose.slider[1] - layout.offset) > 1e-9:
            raise ValueError("slider left the guide line")
    for box in layout.supports:
        if _segment_hits_box(pin, slider, box, layout.rod_half):
            raise ValueError(f"connecting rod hits the {box.name}")
        if _disc_hits_box(layout, box):
            raise ValueError(f"crank hits the {box.name}")
        # Slider may ride on the guide; other supports must stay clear.
        if box.name not in {"guide rail", "guide bed", "guide cheek", "keeper"}:
            if _boxes_overlap(slider_box, box):
                raise ValueError(f"slider hits the {box.name}")
    return pose


def _boxes_overlap(a, b, gap=GAP):
    return all(abs(a.center[i] - b.center[i]) < (a.size[i] + b.size[i]) / 2 + gap for i in range(3))


def check_turn(layout, samples=SAMPLES):
    """Clear a full turn, including both dead centers and the still pose."""
    inner, outer = dead_centers(layout.crank, layout.rod, layout.offset)
    angles = [tau * i / samples for i in range(samples)]
    angles.extend((inner, outer, STILL.angle(0), 0.0, tau / 4, tau / 2, 3 * tau / 4))
    checked = []
    for theta in angles:
        check_pose(layout, theta)
        checked.append(theta)
    if len(checked) < 4:
        raise ValueError("clearance needs at least four crank angles")
    return checked


def _supports(plane, construction, offset, disc_r, guide0, guide1, rail_inner, slider_across):
    """Fixed iron the moving arms must miss. Guide pieces are named so the slider may ride them."""
    boxes = []
    if plane == "xz":
        foot_z = -0.52 if construction != "offset-drive" else -0.58
        boxes.append(Box("foot plate", (0.42, 0.08, foot_z), (1.78, 0.78, 0.10)))
        boxes.append(Box("pedestal", (0.0, 0.38, -0.18), (0.34, 0.22, 0.62)))
        boxes.append(Box("journal", (0.0, 0.28, 0.0), (0.22, 0.14, 0.22)))
        rail_z = offset - slider_across - 0.032
        # Rail sits behind the connecting rod so the swinging bar can pass in front.
        boxes.append(Box("guide rail", ((guide0 + guide1) / 2, 0.02, rail_z), (guide1 - guide0, 0.22, 0.08)))
        post_x = guide0 + 0.06
        post_z = (foot_z + rail_z) / 2
        boxes.append(Box("guide post", (post_x, 0.18, post_z), (0.12, 0.14, abs(rail_z - foot_z))))
        boxes.append(Box("guide post", (guide1 - 0.10, 0.18, post_z), (0.12, 0.14, abs(rail_z - foot_z))))
        if construction == "offset-drive":
            # Open step so the raised guide line stays visible beside the pivot.
            boxes.append(Box("offset step", (0.62, 0.20, offset - 0.28), (0.18, 0.16, 0.22)))
    else:
        # Bed starts past the crank so the round path stays open above the iron.
        bed_x0 = disc_r + 0.06
        bed_x1 = guide1 + 0.22
        boxes.append(Box("bed", ((bed_x0 + bed_x1) / 2, 0.0, -0.08), (bed_x1 - bed_x0, 0.92, 0.10)))
        boxes.append(Box("crank pier", (0.0, 0.0, -0.04), (0.34, 0.34, 0.08)))
        boxes.append(Box("guide bed", ((guide0 + guide1) / 2, offset, 0.02), (guide1 - guide0, 0.28, 0.06)))
        cheek = slider_across + 0.048
        boxes.append(Box("guide rail", ((guide0 + guide1) / 2, offset + cheek, 0.09),
                         (guide1 - guide0, 0.055, 0.10)))
        boxes.append(Box("guide rail", ((guide0 + guide1) / 2, offset - cheek, 0.09),
                         (guide1 - guide0, 0.055, 0.10)))
        boxes.append(Box("work pad", (guide1 + 0.10, offset, 0.04), (0.16, 0.28, 0.12)))
    return tuple(boxes)


def layout_for(crank, rod, offset=0.0, construction="inline-drive", travel=None, guide=None):
    _require_lengths(crank, rod, offset, travel, guide)
    if construction not in {"inline-drive", "offset-drive", "low-bed"}:
        raise ValueError("unknown slider-crank construction")
    if construction == "inline-drive" and abs(offset) > 1e-9:
        raise ValueError("in-line drive needs the slider line through the crank pivot")
    if construction == "offset-drive" and abs(offset) < 0.12:
        raise ValueError("offset drive needs a readable miss beside the crank pivot")
    plane = "xy" if construction == "low-bed" else "xz"
    if guide is not None:
        offset = guide[1]
        _require_lengths(crank, rod, offset, travel, None)
    disc_r = crank + 0.058
    lo, hi = stroke_span(crank, rod, offset)
    slider_along = 0.118
    slider_across = 0.112
    guide0 = max(disc_r + 0.08, lo - slider_along - 0.04)
    if guide is not None:
        guide0 = guide[0]
        if guide0 < disc_r + 0.04:
            raise ValueError("guide placement intersects the crank path")
    guide1 = hi + slider_along + 0.10
    layout = Layout(
        crank=crank, rod=rod, offset=offset, plane=plane, construction=construction,
        disc_r=disc_r, hub_r=0.078, pin_r=0.034, rod_half=0.072,
        slider_along=slider_along, slider_across=slider_across,
        slider_thick=0.078 if plane == "xz" else 0.130,
        disc_along=0.12 if plane == "xz" else 0.09,
        rod_along=-0.17 if plane == "xz" else 0.325,
        slider_along_pos=-0.02 if plane == "xz" else 0.175,
        hub_along=0.12 if plane == "xz" else 0.09,
        guide0=guide0, guide1=guide1, rail_inner=slider_across + 0.05,
        supports=(),
    )
    supports = _supports(plane, construction, offset, disc_r, guide0, guide1,
                         layout.rail_inner, slider_across)
    layout = Layout(**{**layout.__dict__, "supports": supports})
    check_turn(layout)
    return layout


def _axis(layout):
    return FRONT if layout.plane == "xz" else UP


def _stand_builder(layout):
    def build(p):
        from ironwork import box, cylinder, pin, ring

        axis = _axis(layout)
        if layout.plane == "xz":
            foot = next(item for item in layout.supports if item.name == "foot plate")
            box("Foot plate", foot.center, foot.size, p.black, 0.028, p.iron)
            box("Front lip", (foot.center[0], foot.center[1] - 0.36, foot.center[2] + 0.02),
                (foot.size[0] - 0.08, 0.06, 0.05), p.iron)
            box("Pedestal", (0.0, 0.38, -0.18), (0.34, 0.22, 0.62), p.black, 0.02, p.iron)
            cylinder("Rear journal", (0.0, 0.28, 0.0), 0.11, 0.16, p.iron, FRONT, edge=p.wear)
            ring("Hub collar", (0.0, 0.19, 0.0), 0.10, 0.055, 0.04, p.black, FRONT, edge=p.wear)
            box("Pedestal foot", (0.0, 0.28, foot.center[2] + 0.08), (0.40, 0.40, 0.10), p.iron, 0.016, p.black)
            for dx in (-0.13, 0.13):
                pin(p, (dx, 0.12, foot.center[2] + 0.12), 0.042, UP)
            rail = next(item for item in layout.supports if item.name == "guide rail")
            box("Guide rail", rail.center, rail.size, p.iron, 0.012, p.wear)
            box("Guide bed", (rail.center[0], rail.center[1], rail.center[2] + 0.042),
                (rail.size[0] - 0.04, 0.14, 0.028), p.black, 0.006, p.iron)
            for item in layout.supports:
                if item.name == "guide post":
                    box("Guide post", item.center, item.size, p.black, 0.014, p.iron)
                    pin(p, (item.center[0], item.center[1] - 0.10, item.center[2] - item.size[2] / 2 + 0.04),
                        0.038, UP)
            if layout.construction == "offset-drive":
                step = next(item for item in layout.supports if item.name == "offset step")
                box("Offset step", step.center, step.size, p.iron, 0.012, p.black)
        else:
            bed = next(item for item in layout.supports if item.name == "bed")
            box("Bed", bed.center, bed.size, p.black, 0.028, p.iron)
            box("Front lip", (bed.center[0], bed.center[1] - 0.44, bed.center[2] + 0.02),
                (bed.size[0] - 0.08, 0.06, 0.05), p.iron)
            cylinder("Crank pier", (0.0, 0.0, -0.04), 0.17, 0.08, p.iron, UP, edge=p.wear)
            cylinder("Thrust collar", (0.0, 0.0, 0.02), 0.12, 0.035, p.black, UP, edge=p.wear)
            rail = next(item for item in layout.supports if item.name == "guide bed")
            box("Guide bed", rail.center, rail.size, p.iron, 0.01, p.wear)
            for item in layout.supports:
                if item.name == "guide rail":
                    box("Guide rail", item.center, item.size, p.black, 0.01, p.iron)
            pad = next(item for item in layout.supports if item.name == "work pad")
            box("Work pad", pad.center, pad.size, p.iron, 0.014, p.black)
            bed = next(item for item in layout.supports if item.name == "bed")
            x0 = bed.center[0] - bed.size[0] / 2 + 0.10
            x1 = bed.center[0] + bed.size[0] / 2 - 0.10
            for x, y in ((x0, -0.32), (x0, 0.36), (x1, -0.32), (x1, 0.36)):
                pin(p, (x, y, 0.0), 0.04, UP)
        del axis
    return build


def _crank_builder(layout):
    def build(p):
        from ironwork import cylinder, pin, ring

        axis = _axis(layout)
        depth = layout.disc_along
        cylinder("Round crank", layout.point(0.0, 0.0, depth), layout.disc_r, 0.07, p.iron, axis, 40, 0.01, p.wear)
        ring("Crank rim", layout.point(0.0, 0.0, depth), layout.disc_r, layout.disc_r - 0.045, 0.078,
             p.black, axis, edge=p.iron)
        cylinder("Crank hub", layout.point(0.0, 0.0, depth), layout.hub_r, 0.12, p.black, axis, edge=p.iron)
        pin_at = layout.point(layout.crank, 0.0, layout.rod_along)
        cylinder("Crank pin", pin_at, layout.pin_r, 0.34 if layout.plane == "xz" else 0.30,
                 p.burnished, axis, 18, 0.004)
        cylinder("Pin boss", layout.point(layout.crank, 0.0, depth), 0.055, 0.05, p.iron, axis, 18, 0.006, p.wear)
        head = layout.rod_along - 0.10 if layout.plane == "xz" else layout.rod_along + 0.09
        pin(p, layout.point(0.0, 0.0, head if layout.plane == "xz" else depth + 0.08), 0.062, axis)
        pin(p, layout.point(layout.crank, 0.0, head), 0.05, axis)
    return build


def _rod_builder(layout):
    def build(p):
        from ironwork import box, cylinder, ring

        axis = _axis(layout)
        start = (0.0, 0.0, 0.0)
        end = (layout.rod, 0.0, 0.0)
        # Square shank, wider than the eyes, so the arm reads as a bar at sprite size.
        shank = layout.rod - 0.16
        box("Square connecting rod", (layout.rod / 2, 0.0, 0.0),
            (shank, 2 * layout.rod_half, 2 * layout.rod_half), p.iron, 0.006, p.wear)
        for at, radius in ((start, 0.060), (end, 0.056)):
            ring("Rod eye", at, radius, layout.pin_r + 0.003, 0.08, p.iron, axis, edge=p.wear)
            cylinder("Eye bushing", at, layout.pin_r + 0.003, 0.09, p.black, axis, 16, 0.003)
    return build


def _slider_builder(layout):
    def build(p):
        from ironwork import box, cylinder, pin

        axis = _axis(layout)
        if layout.plane == "xz":
            box("Square slider", (0.0, 0.0, 0.0),
                (2 * layout.slider_along, 2 * layout.slider_thick, 2 * layout.slider_across),
                p.iron, 0.012, p.wear)
            box("Slider shoe", (0.0, 0.0, -layout.slider_across + 0.012),
                (2 * layout.slider_along - 0.03, 2 * layout.slider_thick - 0.02, 0.024),
                p.black, 0.004, p.wear)
            wrist = (0.0, layout.rod_along - layout.slider_along_pos, 0.0)
            cylinder("Slider pin", wrist, layout.pin_r, 0.22, p.burnished, FRONT, 18, 0.004)
            pin(p, (0.0, wrist[1] - 0.09, 0.0), 0.05, FRONT)
        else:
            box("Square slider", (0.0, 0.0, 0.0),
                (2 * layout.slider_along, 2 * layout.slider_across, 2 * layout.slider_thick),
                p.iron, 0.012, p.wear)
            box("Slider shoe", (0.0, 0.0, -layout.slider_thick + 0.012),
                (2 * layout.slider_along - 0.03, 2 * layout.slider_across - 0.02, 0.024),
                p.black, 0.004, p.wear)
            wrist = (0.0, 0.0, layout.rod_along - layout.slider_along_pos)
            cylinder("Slider pin", wrist, layout.pin_r, 0.26, p.burnished, UP, 18, 0.004)
            pin(p, (0.0, 0.0, wrist[2] + 0.08), 0.05, UP)
        del axis
    return build


@dataclass(frozen=True)
class RodSwing:
    """Aim the square rod from the turning crank pin to the slider pin."""

    drive: Spin
    crank: float
    rod: float
    offset: float = 0.0

    def angle(self, phase: float) -> float:
        theta = self.drive.angle(phase)
        pose = solve_pose(theta, self.crank, self.rod, self.offset)
        return pose.rod_angle - theta


@dataclass(frozen=True)
class SliderTravel:
    """Keep the square slider on its guide. Displacement is along the guide axis."""

    drive: Spin
    crank: float
    rod: float
    offset: float = 0.0
    rest: float = 0.0

    def displacement(self, phase: float) -> float:
        pose = solve_pose(self.drive.angle(phase), self.crank, self.rod, self.offset)
        return pose.slider[0] - self.rest


def slider_crank(crank, rod, offset=0.0, *, travel=None, guide=None,
                 construction="inline-drive", drive=STILL) -> Part:
    """Build one slider-crank from caller lengths and guide placement.

    `offset` is the guide-line miss from the crank pivot, in the mechanism plane.
    `guide` is an optional `(along, across)` placement of the guide start.
    `travel` may be passed as a check against the kinematic stroke.
    """
    layout = layout_for(crank, rod, offset, construction, travel, guide)
    axis = _axis(layout)
    pin_axis = axis
    still = solve_pose(drive.angle(0), layout.crank, layout.rod, layout.offset)
    rest = 0.0
    rod_part = Part("Connecting rod", _rod_builder(layout), {
        "big_end": Socket("pin", axis=pin_axis),
        "wrist": Socket("pin", (layout.rod, 0, 0), pin_axis),
    })
    crank_part = Part("Round crank", _crank_builder(layout), {
        "hub": Socket("shaft", axis=axis),
        "throw": Socket("pin", layout.point(layout.crank, 0.0, layout.rod_along), pin_axis),
    }, (Joint("throw", rod_part, "big_end", RodSwing(drive, layout.crank, layout.rod, layout.offset)),))
    slider = Part("Square slider", _slider_builder(layout), {
        "guide": Socket("slide", axis=RIGHT),
        "wrist": Socket("pin", (0.0, layout.rod_along - layout.slider_along_pos, 0.0)
                        if layout.plane == "xz"
                        else (0.0, 0.0, layout.rod_along - layout.slider_along_pos), pin_axis),
        "output": Socket("ram", (layout.slider_along + 0.04, 0, 0), RIGHT),
    })
    names = {
        "inline-drive": "In-line drive",
        "offset-drive": "Offset drive",
        "low-bed": "Low bed",
    }
    foot_z = -0.57 if layout.plane == "xz" else -0.13
    return Part(names[construction], _stand_builder(layout), {
        "foot": Socket("base", (0.42, 0.06, foot_z)),
        "axle": Socket("shaft", (0, 0, 0) if layout.plane == "xz" else (0.0, 0.0, 0.02), axis),
        "track": Socket("slide", layout.point(rest, layout.offset, layout.slider_along_pos), RIGHT),
        "throw": Socket("pin", layout.point(still.pin[0], still.pin[1], layout.rod_along), pin_axis),
        "wrist": Socket("pin", layout.point(still.slider[0], still.slider[1], layout.rod_along), pin_axis),
    }, (
        Joint("axle", crank_part, "hub", drive),
        Joint("track", slider, "guide", SliderTravel(drive, layout.crank, layout.rod, layout.offset, rest)),
    ))


def inline_drive():
    return slider_crank(0.20, 0.68, 0.0, construction="inline-drive")


def offset_drive():
    return slider_crank(0.20, 0.72, 0.28, construction="offset-drive")


def low_bed():
    return slider_crank(0.19, 0.66, 0.0, construction="low-bed")


STUDIES = {
    "inline-drive": inline_drive(),
    "offset-drive": offset_drive(),
    "low-bed": low_bed(),
}

LAYOUTS = {
    "inline-drive": layout_for(0.20, 0.68, 0.0, "inline-drive"),
    "offset-drive": layout_for(0.20, 0.72, 0.28, "offset-drive"),
    "low-bed": layout_for(0.19, 0.66, 0.0, "low-bed"),
}
