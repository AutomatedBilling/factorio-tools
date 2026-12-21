"""Icons that are not in the base game.

Sand is a bell curve on a rounded base, with specks. A mesh of ellipsoids
read as a rock. The outline is drawn flat so the pile shape is the silhouette.

Glass is two panes of the same size, fanned, with a reflection slash.
A smaller top sheet read as a mistake. A strong rim light baked an outline,
so the rim stays dark teal and the panes stay opaque.

The rune stones are rounder and lighter gray. The mark is a thin cut: the
stone's own shade shows through it, with a light lip on the upper-left of
the groove. A filled glyph sat on the stone like a sticker.
"""

from __future__ import annotations

import math

from PIL import Image

from engine import SIZE, Camera, Mesh, normalize, value_noise
from forms import add_box, add_crystal, add_rock

SAND = {
    "shadow": (128, 90, 46),
    "mid": (206, 164, 96),
    "lit": (236, 206, 142),
    "spec": (255, 236, 196),
    "pit": (110, 72, 36),
    "shine": 30,
    "spec_gain": 0.04,
    # These have to sit far from the mound color. Close flecks shaded back into a smooth dune.
    "fleck_lit": (255, 228, 170),
    "fleck_dark": (96, 62, 28),
    # Scale 10 made grains under a pixel, and the shrink deleted them.
    # A grain has to be a few icon pixels or the pile goes smooth.
    "grit": 1.0,
    "grit_scale": 3.2,
    "grit_radius": 0.62,
    "bump": 0.2,
    "bump_scale": 5.0,
    "seed": 2.2,
}
GLASS = {
    # Fresnel was 0.72 and painted a white halo, which is a baked outline.
    # The rim stays a darker teal. The slash is the reflection, not the edge.
    "shadow": (26, 72, 78),
    "mid": (148, 198, 188),
    "lit": (196, 226, 214),
    "spec": (255, 255, 255),
    "shine": 40,
    "spec_gain": 0.28,
    "fresnel": 0.12,
    "fresnel_power": 2.6,
    "streak": 0.75,
    "streak_x": 0.9,
    "streak_y": 0.35,
    "streak_at": 0.08,
    "streak_width": 0.008,
    "seed": 0.0,
}

SAND_CAMERA = Camera(ox=31.91, oy=38.67, half_w=61.10, half_h=37.74, thickness=33.96, yaw=0.3, ss=5)
GLASS_CAMERA = Camera(ox=32.04, oy=34.61, half_w=44.24, half_h=26.89, thickness=18.83, yaw=0.18, ss=5)


def sand_mesh() -> Mesh:
    mesh = Mesh()
    # A wide skirt plus a low crest. One dome looked like a biscuit.
    mounds = [
        (0.00, 0.02, 0.07, 0.78, 0.58, 0.08, 1.0, 0.05),
        (-0.08, 0.04, 0.13, 0.42, 0.34, 0.13, 2.5, 0.08),
    ]
    for index in range(7):
        angle = index / 7 * math.tau
        mounds.append((
            0.62 * math.cos(angle),
            0.46 * math.sin(angle),
            0.06,
            0.18,
            0.15,
            0.07,
            4.0 + index,
            0.1,
        ))
    for cx, cy, cz, rx, ry, rz, seed, rough in mounds:
        add_rock(mesh, cx, cy, cz, rx, ry, rz, seed=seed, rough=rough, bands=4, facets=8)
    return mesh


def glass_mesh() -> Mesh:
    mesh = Mesh()
    # Same size. The smaller top sheet read as a mistake. Offset so both rims show.
    pane = dict(hx=0.66, hy=0.44, hz=0.18, chamfer=0.025)
    add_box(mesh, origin=(-0.08, -0.09, 0.20), **pane)
    add_box(mesh, origin=(0.09, 0.10, 0.0), **pane)
    return mesh


OBSIDIAN = {
    # The top face was catching the broad highlight and turning gray.
    # Obsidian stays near black. The white is only the narrow streak.
    "shadow": (2, 2, 6),
    "mid": (12, 12, 18),
    "lit": (28, 30, 40),
    "spec": (200, 208, 224),
    "shine": 40,
    "spec_gain": 0.18,
    "fresnel": 0.12,
    "streak": 1.0,
    "streak_x": 0.85,
    "streak_y": 0.25,
    "streak_at": -0.02,
    "streak_width": 0.003,
}
OBSIDIAN_CAMERA = Camera(ox=32.42, oy=42.78, half_w=88.83, half_h=66.63, thickness=44.42, yaw=0.2, ss=4)


def obsidian_mesh() -> Mesh:
    """A broken piece of black glass. One chunk, one flake, a sharp reflection."""
    mesh = Mesh()
    add_rock(mesh, 0.0, 0.02, 0.26, 0.50, 0.38, 0.22, seed=4.2, rough=0.32, bands=3, facets=5)
    add_crystal(mesh, 0.06, -0.04, 0.36, 0.08, 0.06, 0.42, sides=4, twist=0.8, tilt=(0.25, -0.2))
    return mesh


def render_sand():
    """A bell of sand on a rounded base, drawn flat.

    Ellipsoid mounds kept reading as a rock. The outline here is a normal
    curve on top and a circular arc underneath, with the same kind of
    speckles as the rune stones.
    """
    ss = 8
    n = SIZE * ss
    big = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pixels = big.load()
    center_x, center_y = 32.0, 37.5
    half_w, half_h = 26.5, 20.0
    for y in range(n):
        for x in range(n):
            px = (x + 0.5) / ss
            py = (y + 0.5) / ss
            u = (px - center_x) / half_w
            v = (center_y - py) / half_h
            if abs(u) >= 1.0:
                continue
            # Compact bell: 1 at the middle, 0 at the sides.
            bell = max(0.0, 1.0 - u * u)
            bell = bell * bell
            top = bell * 0.92
            bottom = -math.sqrt(max(0.0, 1.0 - u * u)) * 0.38
            if v > top or v < bottom:
                continue
            span = top - bottom
            height = (v - bottom) / span
            # Slope of the bell darkens the right side and lights the left.
            slope = -2.2 * u * max(0.0, 1.0 - u * u)
            light = 0.28 + 0.5 * height + 0.22 * max(-1.0, min(1.0, -slope))
            if height < 0.34:
                light *= 0.45 + height
            shadow = (118, 82, 42)
            mid = (206, 164, 96)
            hi = (242, 214, 156)
            color = _mix(shadow, mid, _smooth(0.15, 0.55, light))
            color = _mix(color, hi, _smooth(0.5, 0.95, light))
            spot = value_noise(px * 0.95 + 2.0, py * 0.95, 0.6)
            if spot > 0.66:
                color = _mix(color, (232, 206, 150), 0.4)
            elif spot < 0.34:
                color = _mix(color, (164, 122, 70), 0.4)
            pixels[x, y] = tuple(int(min(255, max(0, c))) for c in color) + (255,)
    icon = big.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out = icon.load()
    for y in range(SIZE):
        for x in range(SIZE):
            if x < 1 or y < 1 or x >= SIZE - 1 or y >= SIZE - 1:
                red, green, blue, _alpha = out[x, y]
                out[x, y] = (red, green, blue, 0)
    return icon


def _mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def _smooth(edge0, edge1, value):
    if edge0 == edge1:
        return 0.0
    t = min(1.0, max(0.0, (value - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _wrap(angle):
    return (angle + math.pi) % math.tau - math.pi


def _segment_distance(px, py, ax, ay, bx, by):
    abx = bx - ax
    aby = by - ay
    length2 = abx * abx + aby * aby or 1.0
    t = min(1.0, max(0.0, ((px - ax) * abx + (py - ay) * aby) / length2))
    dx = px - (ax + abx * t)
    dy = py - (ay + aby * t)
    return math.hypot(dx, dy)


def _paint(radius_at, mark, ss=8):
    """Supersample a pebble and a mark, then shrink. radius_at and mark use icon pixels."""
    n = SIZE * ss
    center = (n - 1) / 2.0
    big = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pixels = big.load()
    light = normalize((-0.48, -0.62, 0.62))
    for y in range(n):
        for x in range(n):
            dx = (x + 0.5 - center) / ss
            dy = (y + 0.5 - center) / ss
            # Shift the pebble down a little so the top margin stays clear.
            dy -= 1.2
            angle = math.atan2(dy, dx)
            radius = radius_at(angle)
            dist = math.hypot(dx, dy)
            if dist > radius:
                continue
            nx = dx / radius
            ny = dy / radius
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            ndotl = max(0.0, nx * light[0] + ny * light[1] + nz * light[2])
            lit = 0.2 + 0.8 * ndotl
            shadow = (92, 90, 86)
            mid = (176, 174, 168)
            hi = (220, 218, 212)
            color = _mix(shadow, mid, _smooth(0.0, 0.5, lit))
            color = _mix(color, hi, _smooth(0.42, 1.0, lit))
            spot = value_noise(dx * 0.85 + 3.0, dy * 0.85, 0.4)
            if spot > 0.68:
                color = _mix(color, (206, 204, 198), 0.16)
            elif spot < 0.32:
                color = _mix(color, (130, 128, 122), 0.18)
            color = _mix(color, shadow, _smooth(0.9, 1.0, dist / radius) * 0.4)
            # A thin cut. The last mark filled the whole stroke and sat on top.
            cut = mark.distance(dx, dy)
            lip = mark.distance(dx + 1.1, dy + 1.3)
            width = 1.15
            if cut < width + 0.9:
                depth = _smooth(width + 0.7, 0.05, cut)
                color = tuple(channel * (1.0 - 0.38 * depth) for channel in color)
                color = _mix(color, mark.color, depth * 0.38)
            if lip < width and lip < cut:
                color = _mix(color, hi, _smooth(width, 0.1, lip) * 0.45)
            pixels[x, y] = tuple(int(min(255, max(0, channel))) for channel in color) + (255,)
    icon = big.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out = icon.load()
    for y in range(SIZE):
        for x in range(SIZE):
            if x < 1 or y < 1 or x >= SIZE - 1 or y >= SIZE - 1:
                red, green, blue, _alpha = out[x, y]
                out[x, y] = (red, green, blue, 0)
    return icon


def _pebble(angle, chip):
    radius = 22.8
    radius += 0.9 * math.sin(2.0 * angle + 0.3)
    radius += 0.35 * math.sin(3.0 * angle + 1.4)
    dent = abs(_wrap(angle - chip))
    if dent < 0.4:
        radius -= 1.2 * (1.0 - dent / 0.4)
    return radius


class _Ward:
    color = (148, 86, 186)

    def distance(self, dx, dy):
        ring = abs(math.hypot(dx, dy + 1.0) - 7.2)
        stave = _segment_distance(dx, dy, 0.0, -12.5, 0.0, 12.0)
        arm_l = _segment_distance(dx, dy, 0.0, -7.2, -6.2, -12.4)
        arm_r = _segment_distance(dx, dy, 0.0, -7.2, 6.2, -12.4)
        return min(ring, stave, arm_l, arm_r)


class _Bind:
    color = (150, 86, 40)

    def distance(self, dx, dy):
        stem = _segment_distance(dx, dy, -1.0, -12.0, -1.0, 11.5)
        branch_a = _segment_distance(dx, dy, -1.0, -5.5, 7.6, -11.2)
        branch_b = _segment_distance(dx, dy, -1.0, 1.2, 6.6, -3.2)
        foot = _segment_distance(dx, dy, -1.0, 7.4, 5.6, 11.6)
        return min(stem, branch_a, branch_b, foot)


def render_ward():
    return _paint(lambda angle: _pebble(angle, chip=2.4), _Ward())


def render_bind():
    return _paint(lambda angle: _pebble(angle, chip=-1.1), _Bind())
