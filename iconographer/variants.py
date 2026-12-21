"""Candidates kept after review, plus the next round.

Green circuit 1 stays, with a quieter rim. Red mazes 1 and 2 are the kept
red patterns, pulled out to the rim, with vias only on a few turns. Blue
mazes 3 and 4 are kept the same way, plus three more in that family. A via
on every joint read as a field of circles, so most corners are bare copper.

Sulfur 6-8 put a central blob under spikes at mixed angles, using the heap
and the geode. Obsidian 6-8 stay with the cleave and the pair: one block,
a three-chunk pile, two faceted halves.
"""

from __future__ import annotations

import math

from PIL import Image

from engine import SIZE, Camera, Mesh, render_mesh
from forms import add_box, add_crystal, add_rock

# --- cameras ---------------------------------------------------------------


def _bounds(mesh, cam):
    xs, ys = [], []
    for tri in mesh.tris:
        for point in tri[:3]:
            sx, sy, _depth = cam.project(point)
            xs.append(sx / cam.ss)
            ys.append(sy / cam.ss)
    return min(xs), max(xs), min(ys), max(ys)


def framed(mesh, half_w, half_h, thickness, yaw=0.0, ss=4, wide=50, high=46):
    """Keep the thickness ratio, scale until the mesh fills the icon."""
    ox, oy = 32.0, 33.0
    hw, hh, thick = half_w, half_h, thickness
    for _ in range(6):
        cam = Camera(ox, oy, hw, hh, thick, yaw, ss)
        x0, x1, y0, y1 = _bounds(mesh, cam)
        scale = min(wide / max(0.1, x1 - x0), high / max(0.1, y1 - y0))
        hw *= scale
        hh *= scale
        thick *= scale
        cam = Camera(ox, oy, hw, hh, thick, yaw, ss)
        x0, x1, y0, y1 = _bounds(mesh, cam)
        ox += 32.0 - (x0 + x1) / 2.0
        oy += 33.0 - (y0 + y1) / 2.0
    return Camera(ox, oy, hw, hh, thick, yaw, ss)


def _paint_mesh(mesh, material, half_w, half_h, thickness, yaw=0.0, ss=4):
    cam = framed(mesh, half_w, half_h, thickness, yaw, ss)
    return render_mesh(mesh, cam, material)


# --- sulfur ----------------------------------------------------------------

_SULFUR = {
    "shadow": (140, 78, 6),
    "mid": (240, 196, 24),
    "lit": (255, 236, 120),
    "spec": (255, 252, 220),
    "shine": 8,
    "spec_gain": 0.7,
    "ao": 0.35,
}
_SULFUR_HOT = {
    "shadow": (160, 70, 0),
    "mid": (255, 210, 16),
    "lit": (255, 248, 160),
    "spec": (255, 255, 236),
    "shine": 5,
    "spec_gain": 0.9,
    "ao": 0.25,
}


def _sulfur_heap():
    mesh = Mesh()
    specs = (
        (0.00, 0.05, 0.05, 0.16, 0.12, 0.42, 5, 0.2, (0.2, 0.1)),
        (-0.22, 0.08, 0.02, 0.12, 0.10, 0.34, 4, 1.0, (-0.7, 0.5)),
        (0.20, 0.02, 0.02, 0.13, 0.10, 0.36, 5, 2.1, (0.4, -0.6)),
        (0.04, -0.20, 0.00, 0.11, 0.09, 0.30, 4, 0.5, (0.9, 0.2)),
        (-0.16, -0.10, 0.04, 0.10, 0.08, 0.28, 5, 2.6, (-0.3, -0.5)),
        (0.18, 0.18, 0.00, 0.09, 0.08, 0.26, 4, 1.4, (0.6, 0.8)),
        (-0.04, 0.20, 0.02, 0.08, 0.07, 0.24, 4, 0.8, (-0.2, 0.7)),
        (0.26, -0.12, 0.00, 0.08, 0.07, 0.22, 4, 3.0, (1.0, -0.3)),
    )
    for cx, cy, cz, rx, ry, rz, sides, twist, tilt in specs:
        add_crystal(mesh, cx, cy, cz, rx, ry, rz, sides=sides, twist=twist, tilt=tilt)
    return _paint_mesh(mesh, _SULFUR_HOT, 36, 26, 20, yaw=-0.15)


def _sulfur_crown():
    mesh = Mesh()
    specs = (
        (0.00, 0.00, 0.02, 0.18, 0.14, 0.72, 6, 0.3, (0.05, 0.0)),
        (-0.28, 0.06, 0.00, 0.12, 0.10, 0.30, 4, 1.1, (-0.8, 0.4)),
        (0.26, 0.04, 0.00, 0.12, 0.10, 0.28, 4, 2.0, (0.5, -0.7)),
        (0.02, -0.26, 0.00, 0.11, 0.09, 0.26, 5, 0.6, (1.0, 0.15)),
        (-0.08, 0.24, 0.00, 0.10, 0.08, 0.24, 4, 1.5, (-0.3, 0.9)),
    )
    for cx, cy, cz, rx, ry, rz, sides, twist, tilt in specs:
        add_crystal(mesh, cx, cy, cz, rx, ry, rz, sides=sides, twist=twist, tilt=tilt)
    return _paint_mesh(mesh, _SULFUR, 34, 24, 22, yaw=0.1)


def _sulfur_geode():
    mesh = Mesh()
    add_rock(mesh, 0.0, 0.02, 0.16, 0.28, 0.22, 0.16, seed=2.0, rough=0.08, bands=5, facets=8)
    mesh.smooth(crease=0.3)
    specs = (
        (0.00, 0.02, 0.22, 0.10, 0.08, 0.40, 5, 0.2, (0.15, 0.05)),
        (-0.16, 0.08, 0.12, 0.08, 0.07, 0.32, 4, 1.0, (-0.8, 0.45)),
        (0.16, -0.02, 0.12, 0.09, 0.07, 0.34, 5, 2.0, (0.3, -0.75)),
        (0.02, -0.16, 0.08, 0.07, 0.06, 0.26, 4, 0.4, (0.95, 0.2)),
        (-0.06, 0.14, 0.14, 0.07, 0.06, 0.28, 4, 1.6, (-0.2, 0.8)),
    )
    for cx, cy, cz, rx, ry, rz, sides, twist, tilt in specs:
        add_crystal(mesh, cx, cy, cz, rx, ry, rz, sides=sides, twist=twist, tilt=tilt)
    return _paint_mesh(mesh, _SULFUR, 34, 24, 20, yaw=0.05)


def _sulfur_prisms():
    mesh = Mesh()
    specs = (
        (0.00, 0.02, 0.04, 0.34, 0.10, 0.12, 5, 0.4, (1.15, 0.15)),
        (-0.06, 0.16, 0.06, 0.28, 0.08, 0.10, 4, 1.2, (1.0, -0.45)),
        (0.08, -0.14, 0.05, 0.30, 0.09, 0.11, 4, 2.2, (1.25, 0.35)),
        (0.16, 0.06, 0.10, 0.18, 0.07, 0.22, 5, 0.2, (0.4, -0.2)),
        (-0.18, -0.04, 0.08, 0.16, 0.07, 0.20, 4, 0.8, (-0.55, 0.3)),
    )
    for cx, cy, cz, rx, ry, rz, sides, twist, tilt in specs:
        add_crystal(mesh, cx, cy, cz, rx, ry, rz, sides=sides, twist=twist, tilt=tilt)
    return _paint_mesh(mesh, _SULFUR_HOT, 36, 22, 16, yaw=-0.25)


def _sulfur_flat():
    """Painted facets. No mesh, so each face can be a flat yellow with a hard edge."""
    shards = (
        ((-8, 6), (10, -2), (-2, -16), 0.95),
        ((-16, -2), (-2, 8), (2, -12), 0.55),
        ((4, 12), (18, 2), (6, -6), 0.8),
        ((-6, 14), (6, 16), (0, 2), 0.4),
        ((8, -4), (18, -12), (2, -16), 0.7),
        ((-14, 8), (-4, 16), (-18, -4), 0.35),
    )
    return _flat_icon(_draw_shards, shards, (150, 90, 8), (255, 214, 32), (255, 250, 190))


# --- obsidian --------------------------------------------------------------

_GLASS_DARK = {
    "shadow": (2, 2, 6),
    "mid": (14, 16, 24),
    "lit": (48, 54, 72),
    "spec": (230, 236, 255),
    "shine": 28,
    "spec_gain": 0.35,
    "fresnel": 0.2,
    "streak": 0.9,
    "streak_width": 0.004,
    "streak_x": 0.8,
    "streak_y": 0.3,
}
_SHARD = {
    "shadow": (3, 3, 8),
    "mid": (20, 22, 32),
    "lit": (110, 118, 140),
    "spec": (245, 248, 255),
    "shine": 10,
    "spec_gain": 0.85,
    "fresnel": 0.4,
    "ao": 0.3,
}


def _obsidian_shards():
    mesh = Mesh()
    specs = (
        (0.00, 0.04, 0.02, 0.16, 0.10, 0.40, 4, 0.2, (0.35, 0.1)),
        (-0.22, 0.06, 0.00, 0.12, 0.08, 0.32, 4, 1.1, (-0.9, 0.4)),
        (0.20, -0.02, 0.00, 0.14, 0.08, 0.28, 3, 2.0, (0.6, -0.8)),
        (0.02, -0.18, 0.00, 0.10, 0.07, 0.24, 4, 0.5, (1.05, 0.2)),
        (-0.08, 0.16, 0.02, 0.09, 0.06, 0.22, 3, 1.6, (-0.2, 0.85)),
    )
    for cx, cy, cz, rx, ry, rz, sides, twist, tilt in specs:
        add_crystal(mesh, cx, cy, cz, rx, ry, rz, sides=sides, twist=twist, tilt=tilt)
    return _paint_mesh(mesh, _SHARD, 34, 24, 20, yaw=0.1)


def _obsidian_slab():
    mesh = Mesh()
    pane = dict(hx=0.62, hy=0.40, hz=0.12, chamfer=0.02)
    add_box(mesh, origin=(-0.06, -0.06, 0.16), **pane)
    add_box(mesh, origin=(0.08, 0.08, 0.0), **pane)
    return _paint_mesh(mesh, _GLASS_DARK, 30, 22, 16, yaw=0.12, ss=5)


def _obsidian_cleave():
    mesh = Mesh()
    add_rock(mesh, 0.0, 0.04, 0.26, 0.48, 0.36, 0.24, seed=6.0, rough=0.36, bands=3, facets=5)
    add_crystal(mesh, 0.1, -0.04, 0.34, 0.07, 0.05, 0.36, sides=3, twist=0.5, tilt=(0.2, -0.15))
    return _paint_mesh(mesh, _GLASS_DARK, 34, 24, 18, yaw=0.25)


def _obsidian_pair():
    mesh = Mesh()
    add_rock(mesh, -0.12, 0.02, 0.22, 0.38, 0.30, 0.18, seed=3.0, rough=0.16, bands=5, facets=8)
    add_rock(mesh, 0.16, 0.06, 0.16, 0.32, 0.26, 0.16, seed=8.0, rough=0.14, bands=5, facets=8)
    mesh.smooth(crease=0.35)
    return _paint_mesh(mesh, _GLASS_DARK, 34, 24, 16, yaw=-0.1)


def _glass(streak_x, streak_y):
    material = dict(_GLASS_DARK)
    material["streak_x"] = streak_x
    material["streak_y"] = streak_y
    return material


def _obsidian_block():
    """Cleave's hard faces, cut down into one low block with a chipped corner."""
    mesh = Mesh()
    add_rock(mesh, 0.0, 0.02, 0.20, 0.50, 0.36, 0.18, seed=4.0, rough=0.22, bands=3, facets=4)
    add_crystal(mesh, 0.28, -0.16, 0.22, 0.08, 0.05, 0.22, sides=3, twist=0.4, tilt=(0.7, -0.4))
    return _paint_mesh(mesh, _glass(0.35, 0.7), 34, 24, 16, yaw=0.18)


def _obsidian_cluster():
    """The pair, plus a third chunk so the group reads as a small pile."""
    mesh = Mesh()
    add_rock(mesh, -0.16, 0.02, 0.22, 0.34, 0.26, 0.18, seed=3.0, rough=0.18, bands=4, facets=6)
    add_rock(mesh, 0.16, 0.08, 0.16, 0.28, 0.22, 0.15, seed=8.0, rough=0.16, bands=4, facets=6)
    add_rock(mesh, 0.02, -0.16, 0.12, 0.20, 0.16, 0.12, seed=11.0, rough=0.2, bands=3, facets=5)
    mesh.smooth(crease=0.4)
    return _paint_mesh(mesh, _glass(-0.4, 0.55), 34, 24, 16, yaw=-0.05)


def _obsidian_split():
    """Two faceted halves pulled apart, the cleave and the pair in one icon."""
    mesh = Mesh()
    add_rock(mesh, -0.16, 0.02, 0.20, 0.28, 0.32, 0.20, seed=6.0, rough=0.34, bands=3, facets=5)
    add_rock(mesh, 0.18, 0.04, 0.18, 0.26, 0.30, 0.18, seed=9.0, rough=0.30, bands=3, facets=5)
    add_crystal(mesh, 0.02, 0.0, 0.28, 0.05, 0.04, 0.24, sides=3, twist=0.2, tilt=(0.15, 0.1))
    return _paint_mesh(mesh, _glass(0.9, 0.15), 34, 24, 18, yaw=0.2)


def _sulfur_body(rocks, crystals, material, yaw):
    mesh = Mesh()
    for spec in rocks:
        add_rock(mesh, *spec)
    mesh.smooth(crease=0.3)
    for spec in crystals:
        add_crystal(mesh, *spec[:-3], sides=spec[-3], twist=spec[-2], tilt=spec[-1])
    return _paint_mesh(mesh, material, 36, 26, 20, yaw=yaw)


def _sulfur_burst():
    """Geode body, heap density. Spikes leave the blob at very different angles."""
    rocks = ((0.0, 0.02, 0.16, 0.30, 0.24, 0.16, 2.0, 0.1, 5, 8),)
    crystals = (
        (0.02, 0.04, 0.24, 0.09, 0.07, 0.40, 5, 0.2, (0.2, 0.05)),
        (-0.18, 0.08, 0.14, 0.08, 0.06, 0.34, 4, 1.1, (-1.15, 0.45)),
        (0.18, -0.02, 0.14, 0.08, 0.07, 0.36, 5, 2.0, (0.35, -1.2)),
        (0.04, -0.18, 0.10, 0.07, 0.06, 0.30, 3, 0.5, (1.25, 0.2)),
        (-0.08, 0.16, 0.16, 0.07, 0.05, 0.28, 4, 1.7, (-0.25, 1.15)),
        (0.20, 0.14, 0.10, 0.06, 0.05, 0.26, 3, 0.8, (0.9, 0.7)),
        (-0.16, -0.12, 0.10, 0.06, 0.05, 0.24, 4, 2.4, (-0.8, -0.9)),
        (0.08, 0.10, 0.20, 0.05, 0.04, 0.22, 5, 1.3, (0.5, -0.4)),
    )
    return _sulfur_body(rocks, crystals, _SULFUR, yaw=0.08)


def _sulfur_spray():
    """Smaller body than the geode, longer spikes, closer to the default cluster."""
    rocks = ((0.0, 0.0, 0.14, 0.22, 0.18, 0.14, 1.5, 0.14, 5, 7),)
    crystals = (
        (0.0, 0.02, 0.22, 0.11, 0.08, 0.55, 5, 0.3, (0.1, 0.0)),
        (-0.16, 0.06, 0.12, 0.09, 0.07, 0.42, 4, 1.0, (-1.2, 0.35)),
        (0.16, -0.04, 0.12, 0.10, 0.08, 0.46, 5, 2.1, (0.25, -1.25)),
        (0.02, -0.16, 0.08, 0.08, 0.06, 0.38, 3, 0.6, (1.3, 0.25)),
        (-0.10, -0.08, 0.14, 0.07, 0.06, 0.32, 4, 2.6, (-0.55, -1.0)),
        (0.14, 0.14, 0.10, 0.07, 0.06, 0.36, 4, 1.4, (0.7, 1.15)),
        (-0.04, 0.16, 0.16, 0.06, 0.05, 0.30, 5, 0.9, (-0.15, 1.2)),
    )
    return _sulfur_body(rocks, crystals, _SULFUR_HOT, yaw=-0.12)


def _sulfur_twin():
    """Two blobs grown together, spikes coming off the outsides and the join."""
    rocks = (
        (-0.12, 0.02, 0.14, 0.20, 0.16, 0.13, 2.2, 0.1, 5, 7),
        (0.12, -0.02, 0.12, 0.18, 0.15, 0.12, 6.0, 0.12, 5, 7),
    )
    crystals = (
        (-0.20, 0.08, 0.16, 0.08, 0.06, 0.36, 4, 0.4, (-1.05, 0.5)),
        (0.22, -0.06, 0.14, 0.08, 0.06, 0.34, 5, 1.8, (0.4, -1.15)),
        (0.0, 0.02, 0.22, 0.07, 0.06, 0.38, 5, 0.2, (0.15, 0.1)),
        (-0.06, -0.16, 0.10, 0.07, 0.05, 0.30, 3, 1.2, (1.15, -0.3)),
        (0.08, 0.16, 0.12, 0.06, 0.05, 0.28, 4, 2.2, (-0.2, 1.2)),
        (-0.16, -0.08, 0.10, 0.06, 0.05, 0.26, 4, 0.7, (-0.7, -0.85)),
    )
    return _sulfur_body(rocks, crystals, _SULFUR, yaw=0.16)


def _obsidian_fracture():
    outline = ((-18, 4), (-6, 16), (14, 10), (18, -4), (6, -16), (-12, -12), (-16, -2))
    cracks = (
        ((-8, 8), (2, 2), (8, -8)),
        ((-14, 0), (-4, -2), (4, 6)),
    )
    return _flat_icon(_draw_fracture, (outline, cracks), (4, 4, 10), (22, 24, 34), (210, 220, 240))


# --- circuits --------------------------------------------------------------

_GREEN = {
    "face": (16, 150, 36),
    "border": (92, 220, 84),
    "side": (8, 78, 22),
    "chip": (6, 70, 24),
}
_RED = {
    "face": (176, 22, 28),
    "border": (255, 96, 72),
    "side": (96, 8, 16),
    "chip": (70, 8, 14),
}
_BLUE = {
    "face": (24, 92, 196),
    "border": (96, 176, 255),
    "side": (10, 40, 110),
    "chip": (8, 28, 72),
}
_COPPER = (214, 132, 52)
_COPPER_LIT = (255, 196, 120)


def _paths(count):
    """One trace per slot. A jog only travels a fraction of the gap, so strokes stay separate."""
    top = 0.72
    step = 1.44 / max(1, count - 1)
    paths = []
    if count > 4:
        for index in range(count):
            level = top - index * step
            if index % 2 == 0:
                paths.append(((-0.8, level), (0.18, level)))
            else:
                paths.append(((-0.08, level), (0.8, level)))
        return paths
    for index in range(count):
        level = top - index * step
        jog = step * 0.32
        if index % 2 == 0:
            paths.append(((-0.8, level), (0.28, level), (0.28, level - jog), (0.8, level - jog)))
        else:
            paths.append(((-0.8, level), (-0.22, level), (-0.22, level + jog), (0.8, level + jog)))
    return paths


def _straight(count):
    paths = []
    for index in range(count):
        level = 0.62 - index * (1.24 / max(1, count - 1))
        paths.append(((-0.72, level), (0.7, level)))
    return paths


def _sdf_rect(px, py, cx, cy, hw, hh, radius):
    dx = abs(px - cx) - (hw - radius)
    dy = abs(py - cy) - (hh - radius)
    outside = math.hypot(max(dx, 0.0), max(dy, 0.0))
    inside = min(max(dx, dy), 0.0)
    return outside + inside - radius


def _seg(px, py, ax, ay, bx, by):
    abx, aby = bx - ax, by - ay
    length2 = abx * abx + aby * aby or 1.0
    t = min(1.0, max(0.0, ((px - ax) * abx + (py - ay) * aby) / length2))
    return math.hypot(px - (ax + abx * t), py - (ay + aby * t))


def _rim_color(palette, border):
    face = palette["face"]
    bright = palette["border"]
    if border == "off":
        return tuple(min(255, int(channel * 1.08)) for channel in face)
    if border == "dim":
        return tuple(int(face[i] * 0.62 + bright[i] * 0.38) for i in range(3))
    return bright


def render_board(palette, count, style, paths=None, border="bright", trace_w=None, vias=False):
    """style is classic, thick, chip, straight, or round. paths replaces the stock routing."""
    side = {"classic": 5.0, "thick": 9.0, "chip": 5.0, "straight": 4.5, "round": 3.5}[style]
    radius = {"classic": 5.5, "thick": 4.0, "chip": 5.0, "straight": 4.5, "round": 11.0}[style]
    if trace_w is None:
        trace_w = {"classic": 1.15, "thick": 1.35, "chip": 1.1, "straight": 1.2, "round": 1.0}[style]
        if count > 4:
            trace_w *= 0.8
    hw = 20.5 if style != "thick" else 18.5
    hh = 16.5 if style != "thick" else 14.5
    cx, cy = 32.0, 30.0
    if paths is None:
        paths = _straight(count) if style == "straight" else _paths(count)
    pad_r = 1.65 if count > 4 else 1.9
    hole_r = 0.62 if count > 4 else 0.75
    if vias is True:
        via_points = [point for path in paths for point in path]
    elif vias:
        via_points = list(vias)
    else:
        via_points = []
    rim = _rim_color(palette, border)
    ss = 8
    n = SIZE * ss
    big = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pixels = big.load()
    for y in range(n):
        for x in range(n):
            px = (x + 0.5) / ss
            py = (y + 0.5) / ss
            top = _sdf_rect(px, py, cx, cy, hw, hh, radius)
            lip = _sdf_rect(px, py, cx, cy + side, hw, hh, radius)
            if top > 0.0 and lip > 0.0:
                continue
            if top > 0.0:
                pixels[x, y] = (*palette["side"], 255)
                continue
            u = (px - cx) / hw
            v = (cy - py) / hh
            lift = 0.82 + 0.18 * max(0.0, min(1.0, 0.6 - 0.35 * u - 0.25 * v))
            if top > -1.7:
                color = tuple(min(255, int(channel * lift)) for channel in rim)
            else:
                color = tuple(min(255, int(channel * (0.9 + 0.1 * lift))) for channel in palette["face"])
            local = _to_board(px, py, cx, cy, hw, hh)
            if style == "chip" and abs(local[0] - 0.15) < 0.28 and abs(local[1] - 0.05) < 0.22:
                color = palette["chip"]
            dist = _path_px(px, py, paths, cx, cy, hw, hh, pads=not vias)
            on_face = top < -1.7 and not _in_chip(local, style)
            if dist < trace_w and on_face:
                color = _COPPER_LIT if (cy - py) > 0.6 else _COPPER
            if via_points and on_face:
                nearest = _via_px(px, py, via_points, cx, cy, hw, hh)
                if nearest < hole_r:
                    color = palette["side"]
                elif nearest < pad_r:
                    color = _COPPER_LIT if (cy - py) > 0.4 else _COPPER
            pixels[x, y] = (*color, 255)
    return _finish(big)


def _to_board(px, py, cx, cy, hw, hh):
    return ((px - cx) / (hw * 0.78), (cy - py) / (hh * 0.78))


def _board_to_px(local, cx, cy, hw, hh):
    return (cx + local[0] * hw * 0.78, cy - local[1] * hh * 0.78)


def _in_chip(local, style):
    if style != "chip":
        return False
    return abs(local[0] - 0.15) < 0.28 and abs(local[1] - 0.05) < 0.22


def _path_px(px, py, paths, cx, cy, hw, hh, pads=True):
    best = 1.0e9
    for path in paths:
        points = [_board_to_px(point, cx, cy, hw, hh) for point in path]
        for start, end in zip(points, points[1:]):
            best = min(best, _seg(px, py, *start, *end))
        if pads:
            for point in points:
                best = min(best, max(0.0, math.hypot(px - point[0], py - point[1]) - 0.55))
    return best


def _via_px(px, py, points, cx, cy, hw, hh):
    best = 1.0e9
    for local in points:
        vx, vy = _board_to_px(local, cx, cy, hw, hh)
        best = min(best, math.hypot(px - vx, py - vy))
    return best


# --- flat drawings ---------------------------------------------------------


def _finish(big):
    icon = big.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out = icon.load()
    for y in range(SIZE):
        for x in range(SIZE):
            if x < 1 or y < 1 or x >= SIZE - 1 or y >= SIZE - 1:
                red, green, blue, _alpha = out[x, y]
                out[x, y] = (red, green, blue, 0)
    return icon


def _flat_icon(draw, payload, shadow, mid, lit):
    ss = 8
    n = SIZE * ss
    big = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    draw(big.load(), n, ss, payload, shadow, mid, lit)
    return _finish(big)


def _bary(px, py, a, b, c):
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]) or 1.0
    w0 = ((b[1] - c[1]) * (px - c[0]) + (c[0] - b[0]) * (py - c[1])) / den
    w1 = ((c[1] - a[1]) * (px - c[0]) + (a[0] - c[0]) * (py - c[1])) / den
    w2 = 1.0 - w0 - w1
    return w0, w1, w2


def _draw_shards(pixels, n, ss, shards, shadow, mid, lit):
    center = (n - 1) / 2.0
    for y in range(n):
        for x in range(n):
            px = (x + 0.5 - center) / ss
            py = (y + 0.5 - center) / ss
            for a, b, c, tone in shards:
                w0, w1, w2 = _bary(px, py, a, b, c)
                if w0 < 0.0 or w1 < 0.0 or w2 < 0.0:
                    continue
                color = tuple(int(shadow[i] + (lit[i] - shadow[i]) * tone) for i in range(3))
                edge = min(w0, w1, w2)
                if edge < 0.08:
                    color = tuple(min(255, channel + 50) for channel in color)
                pixels[x, y] = (*color, 255)


def _inside_poly(px, py, outline):
    hit = False
    j = len(outline) - 1
    for i, point in enumerate(outline):
        yi, yj = point[1], outline[j][1]
        if (yi > py) != (yj > py):
            x_cross = (outline[j][0] - point[0]) * (py - yi) / ((yj - yi) or 1.0) + point[0]
            if px < x_cross:
                hit = not hit
        j = i
    return hit


def _draw_fracture(pixels, n, ss, payload, shadow, mid, lit):
    outline, cracks = payload
    center = (n - 1) / 2.0
    for y in range(n):
        for x in range(n):
            px = (x + 0.5 - center) / ss
            py = (y + 0.5 - center) / ss
            if not _inside_poly(px, py, outline):
                continue
            light = 0.35 + 0.4 * max(0.0, min(1.0, 0.5 - px / 40.0 - py / 50.0))
            color = tuple(int(shadow[i] + (mid[i] - shadow[i]) * (light / 0.75)) for i in range(3))
            band = math.exp(-((px * 0.7 + py * 0.25) ** 2) / 18.0)
            color = tuple(min(255, int(color[i] + (lit[i] - color[i]) * band)) for i in range(3))
            for crack in cracks:
                dist = min(_seg(px, py, *crack[k], *crack[k + 1]) for k in range(len(crack) - 1))
                if dist < 0.7:
                    color = tuple(min(255, channel + 70) for channel in color)
            pixels[x, y] = (*color, 255)


# Orthogonal mazes on a coarse grid so the strokes cannot fuse.
# Blue is broken into many short runs. Red is fewer runs, longer, less turned.
_BLUE_MAZES = (
    (
        ((-0.66, 0.58), (0.00, 0.58), (0.00, 0.29), (0.33, 0.29)),
        ((0.33, 0.58), (0.66, 0.58), (0.66, 0.29)),
        ((-0.66, 0.29), (-0.33, 0.29), (-0.33, 0.00), (-0.66, 0.00)),
        ((0.00, 0.00), (0.66, 0.00), (0.66, -0.29), (0.33, -0.29)),
        ((-0.66, -0.29), (0.00, -0.29), (0.00, -0.58), (0.33, -0.58)),
        ((-0.66, -0.58), (-0.33, -0.58)),
        ((0.33, 0.00), (0.33, -0.29)),
    ),
    (
        ((-0.66, 0.58), (-0.66, -0.29), (-0.33, -0.29), (-0.33, -0.58)),
        ((-0.66, 0.29), (-0.33, 0.29), (-0.33, 0.58), (0.00, 0.58)),
        ((0.00, 0.29), (0.00, -0.58), (0.33, -0.58)),
        ((0.00, 0.00), (0.33, 0.00), (0.33, 0.29), (0.66, 0.29), (0.66, 0.58)),
        ((0.66, 0.00), (0.66, -0.58)),
        ((-0.33, 0.00), (0.00, 0.00)),
    ),
    (
        ((-0.66, 0.58), (0.66, 0.58), (0.66, 0.00), (0.00, 0.00), (0.00, 0.29)),
        ((-0.33, 0.29), (-0.33, -0.29), (0.33, -0.29), (0.33, 0.00)),
        ((-0.66, 0.29), (-0.66, -0.58), (0.00, -0.58)),
        ((0.33, -0.58), (0.66, -0.58), (0.66, -0.29)),
        ((-0.33, -0.58), (-0.33, -0.29)),
    ),
    (
        ((-0.66, 0.58), (-0.66, 0.00), (0.00, 0.00), (0.00, 0.58), (-0.33, 0.58)),
        ((0.33, 0.58), (0.66, 0.58), (0.66, -0.29), (0.33, -0.29), (0.33, 0.29)),
        ((-0.66, -0.29), (0.00, -0.29), (0.00, -0.58), (0.66, -0.58)),
        ((-0.33, 0.29), (-0.33, 0.00)),
        ((-0.33, -0.58), (-0.66, -0.58)),
    ),
    (
        ((-0.66, 0.58), (0.33, 0.58), (0.33, 0.29), (0.00, 0.29), (-0.33, 0.29), (-0.33, 0.00)),
        ((0.66, 0.58), (0.66, 0.00), (0.00, 0.00)),
        ((-0.66, 0.29), (-0.66, -0.29), (0.00, -0.29), (0.00, -0.58)),
        ((0.33, 0.00), (0.33, -0.58), (0.66, -0.58), (0.66, -0.29)),
        ((-0.66, -0.58), (-0.33, -0.58), (-0.33, -0.29)),
        ((0.33, 0.29), (0.66, 0.29)),
    ),
)

_RED_MAZES = (
    (
        ((-0.64, 0.56), (0.28, 0.56), (0.28, 0.16)),
        ((-0.64, 0.16), (-0.18, 0.16), (-0.18, 0.56)),
        ((-0.64, -0.22), (0.28, -0.22), (0.28, -0.56), (0.64, -0.56)),
        ((0.64, 0.56), (0.64, 0.16)),
    ),
    (
        ((-0.64, 0.56), (-0.64, 0.16), (0.28, 0.16)),
        ((-0.18, 0.56), (0.64, 0.56), (0.64, 0.16)),
        ((-0.64, -0.22), (0.28, -0.22), (0.28, -0.56), (-0.18, -0.56)),
        ((0.64, -0.22), (0.64, -0.56)),
    ),
    (
        ((-0.64, 0.52), (0.10, 0.52), (0.10, 0.12), (-0.30, 0.12)),
        ((0.42, 0.52), (0.64, 0.52), (0.64, -0.10)),
        ((-0.64, -0.16), (-0.20, -0.16), (-0.20, -0.54), (0.28, -0.54)),
        ((0.10, -0.36), (0.64, -0.36), (0.64, -0.54)),
    ),
    (
        ((-0.66, 0.50), (0.40, 0.50), (0.40, 0.14), (0.66, 0.14)),
        ((-0.66, 0.10), (-0.10, 0.10), (-0.10, 0.28)),
        ((-0.66, -0.28), (0.20, -0.28), (0.20, -0.56), (0.66, -0.56)),
        ((0.52, 0.14), (0.52, -0.28)),
    ),
    (
        ((-0.64, 0.56), (-0.20, 0.56), (-0.20, 0.16), (0.24, 0.16), (0.24, 0.56), (0.64, 0.56)),
        ((-0.64, 0.16), (-0.64, -0.24), (0.24, -0.24)),
        ((0.64, 0.16), (0.64, -0.56), (-0.20, -0.56), (-0.20, -0.24)),
        ((-0.64, -0.56), (-0.40, -0.56)),
    ),
)


def _stretch(paths, x_limit=1.02, y_limit=0.90):
    """Pull a maze out to the rim. The old grids sat in the middle and left a bare border."""
    xs = [point[0] for path in paths for point in path]
    ys = [point[1] for path in paths for point in path]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)

    def place(point):
        px = -x_limit + (point[0] - x0) / (x1 - x0) * (2.0 * x_limit)
        py = -y_limit + (point[1] - y0) / (y1 - y0) * (2.0 * y_limit)
        return (px, py)

    return tuple(tuple(place(point) for point in path) for path in paths)


def _few_vias(paths, limit):
    """Vias on turns only, and only a handful, so the maze is not a field of circles."""
    turns = [point for path in paths for point in path[1:-1]]
    if len(turns) <= limit:
        return turns
    step = len(turns) / limit
    return [turns[int((index + 0.5) * step)] for index in range(limit)]


# Same family as blue mazes 3 and 4: a few long right-angle runs, already at the rim.
_BLUE_MORE = (
    (
        ((-1.02, 0.90), (1.02, 0.90), (1.02, 0.02), (0.02, 0.02), (0.02, 0.46)),
        ((-0.48, 0.46), (-0.48, -0.44), (0.48, -0.44), (0.48, 0.02)),
        ((-1.02, 0.46), (-1.02, -0.90), (0.10, -0.90)),
        ((0.55, -0.90), (1.02, -0.90), (1.02, -0.40)),
        ((-0.48, -0.90), (-0.48, -0.44)),
    ),
    (
        ((-1.02, 0.90), (-1.02, 0.00), (0.08, 0.00), (0.08, 0.90), (-0.42, 0.90)),
        ((0.52, 0.90), (1.02, 0.90), (1.02, -0.44), (0.48, -0.44), (0.48, 0.42)),
        ((-1.02, -0.44), (0.04, -0.44), (0.04, -0.90), (1.02, -0.90)),
        ((-0.48, 0.42), (-0.48, 0.00)),
        ((-0.48, -0.90), (-1.02, -0.90)),
    ),
    (
        ((-1.02, 0.90), (0.55, 0.90), (0.55, 0.40), (-0.12, 0.40), (-0.12, 0.90)),
        ((1.02, 0.90), (1.02, -0.12), (0.18, -0.12)),
        ((-1.02, 0.40), (-1.02, -0.46), (0.18, -0.46), (0.18, -0.90)),
        ((0.55, -0.02), (0.55, -0.90), (1.02, -0.90), (1.02, -0.46)),
        ((-1.02, -0.90), (-0.32, -0.90)),
    ),
)


def _maze(palette, paths, trace_w, border, via_limit):
    spread = _stretch(paths) if paths[0][0][0] > -0.9 else paths
    count = 8 if palette is _BLUE else 4
    return render_board(
        palette, count, "classic",
        paths=spread, border=border, trace_w=trace_w, vias=_few_vias(spread, via_limit),
    )


def jobs():
    """(filename, image, reference or None). Reference is scored when present."""
    found = []
    found.append(("sulfur-1-heap.png", _sulfur_heap(), "sulfur.png"))
    found.append(("sulfur-6-burst.png", _sulfur_burst(), "sulfur.png"))
    found.append(("sulfur-7-spray.png", _sulfur_spray(), "sulfur.png"))
    found.append(("sulfur-8-twin.png", _sulfur_twin(), "sulfur.png"))
    found.append(("obsidian-7-cluster.png", _obsidian_cluster(), None))
    found.append(("obsidian-8-split.png", _obsidian_split(), None))
    found.append(("green-circuit-1-classic.png", render_board(_GREEN, 3, "classic", border="dim"), "electronic-circuit.png"))
    found.append(("red-circuit-1-classic.png", render_board(_RED, 4, "classic", border="dim"), "advanced-circuit.png"))
    found.append(("blue-circuit-1-classic.png", render_board(_BLUE, 8, "classic", border="off"), "processing-unit.png"))
    for index in (1, 2):
        icon = _maze(_RED, _RED_MAZES[index - 1], 1.15, "dim", 3)
        found.append((f"red-maze-{index}.png", icon, "advanced-circuit.png"))
    for index in (3, 4):
        icon = _maze(_BLUE, _BLUE_MAZES[index - 1], 0.95, "off", 4)
        found.append((f"blue-maze-{index}.png", icon, "processing-unit.png"))
    for offset, paths in enumerate(_BLUE_MORE, start=6):
        icon = _maze(_BLUE, paths, 0.95, "off", 3)
        found.append((f"blue-maze-{offset}.png", icon, "processing-unit.png"))
    return found
