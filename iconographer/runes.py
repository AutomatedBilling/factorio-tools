"""Blank rune stones, a magical gas, and the glyphs that will be stamped later.

The stone and the gas are the two carriers. The glyphs are only the mark, on
a clear background, so the same drawing can sit on either carrier. Strokes are
a few pixels wide on purpose: a hairline disappears at 64, and it also fails
once it is etched into a gray rock.
"""

from __future__ import annotations

import math

from PIL import Image

from engine import SIZE, normalize, value_noise
from originals import _mix, _segment_distance, _smooth, _wrap

_AIR = ((150, 196, 220), (236, 246, 255))
_WATER = ((36, 104, 196), (150, 206, 255))
_EARTH = ((132, 88, 42), (214, 176, 112))
_FIRE = ((210, 64, 18), (255, 196, 70))
_NATURE = ((36, 128, 48), (168, 214, 96))
_VEIN = ((16, 72, 28), (70, 130, 48))


def _finish(big):
    icon = big.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    out = icon.load()
    for y in range(SIZE):
        for x in range(SIZE):
            if x < 1 or y < 1 or x >= SIZE - 1 or y >= SIZE - 1:
                red, green, blue, _alpha = out[x, y]
                out[x, y] = (red, green, blue, 0)
    return icon


def _blank(aspect_x, aspect_y, chip, speckle, lump):
    """The ward pebble, with no cut. aspect, chip, and grain are the five takes."""
    n = SIZE * 8
    center = (n - 1) / 2.0
    big = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pixels = big.load()
    light = normalize((-0.48, -0.62, 0.62))
    shadow, mid, hi = (92, 90, 86), (176, 174, 168), (220, 218, 212)

    def radius_at(angle):
        radius = 22.4
        radius += lump * math.sin(2.0 * angle + 0.3)
        radius += lump * 0.4 * math.sin(3.0 * angle + 1.4)
        dent = abs(_wrap(angle - chip))
        if dent < 0.45:
            radius -= 1.3 * (1.0 - dent / 0.45)
        return radius

    for y in range(n):
        for x in range(n):
            dx = (x + 0.5 - center) / 8.0
            dy = (y + 0.5 - center) / 8.0 - 1.2
            sx = dx / aspect_x
            sy = dy / aspect_y
            angle = math.atan2(sy, sx)
            radius = radius_at(angle)
            dist = math.hypot(sx, sy)
            if dist > radius:
                continue
            nx = sx / radius
            ny = sy / radius
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            lit = 0.2 + 0.8 * max(0.0, nx * light[0] + ny * light[1] + nz * light[2])
            color = _mix(shadow, mid, _smooth(0.0, 0.5, lit))
            color = _mix(color, hi, _smooth(0.42, 1.0, lit))
            spot = value_noise(dx * 0.85 + 3.0, dy * 0.85, 0.4)
            if spot > 0.68:
                color = _mix(color, (206, 204, 198), speckle)
            elif spot < 0.32:
                color = _mix(color, (130, 128, 122), speckle)
            color = _mix(color, shadow, _smooth(0.9, 1.0, dist / radius) * 0.4)
            pixels[x, y] = tuple(int(min(255, max(0, channel))) for channel in color) + (255,)
    return _finish(big)


def _field(dx, dy, blobs):
    total = 0.0
    for cx, cy, radius, weight in blobs:
        qx = (dx - cx) / radius
        qy = (dy - cy) / radius
        total += weight * math.exp(-(qx * qx + qy * qy))
    return total


def _tendril_fade(dx, dy, points):
    """1 at the root of a wisp, 0 at the tip and off the stroke. Never fully solid."""
    span = 0.0
    lengths = []
    for start, end in zip(points, points[1:]):
        length = math.hypot(end[0] - start[0], end[1] - start[1]) or 1.0
        lengths.append(length)
        span += length
    best = 0.0
    walked = 0.0
    for (start, end), length in zip(zip(points, points[1:]), lengths):
        abx, aby = end[0] - start[0], end[1] - start[1]
        t = max(0.0, min(1.0, ((dx - start[0]) * abx + (dy - start[1]) * aby) / (length * length)))
        dist = math.hypot(dx - (start[0] + abx * t), dy - (start[1] + aby * t))
        along = (walked + t * length) / span
        width = 1.7 * (1.0 - along) + 0.25
        if dist < width:
            fade = (1.0 - dist / width) * (1.0 - along * 0.85)
            best = max(best, fade)
        walked += length
    return best


def _gas(blobs, seed, tendrils=()):
    """A solid core. Tendrils are partial alpha, so they read as smoke leaving the blob."""
    n = SIZE * 8
    center = (n - 1) / 2.0
    big = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pixels = big.load()
    core = (214, 206, 236)
    bright = (248, 246, 255)
    shadow = (118, 96, 168)
    smoke = (232, 226, 248)
    for y in range(n):
        for x in range(n):
            dx = (x + 0.5 - center) / 8.0
            dy = (y + 0.5 - center) / 8.0
            wobble = value_noise(dx * 0.18 + seed, dy * 0.18, seed) - 0.5
            field = _field(dx, dy, blobs) + wobble * 0.12
            fade = 0.0
            for points in tendrils:
                fade = max(fade, _tendril_fade(dx, dy, points))
            if field < 0.34:
                if fade < 0.08:
                    continue
                alpha = int(150 * fade)
                color = _mix(smoke, bright, 0.35 + 0.4 * fade)
            else:
                lit = _smooth(-16.0, 14.0, -dx * 0.7 - dy)
                color = _mix(shadow, core, _smooth(0.34, 0.7, field))
                color = _mix(color, bright, lit * _smooth(0.5, 1.1, field))
                alpha = 255 if field > 0.5 else int(255 * _smooth(0.34, 0.5, field))
            pixels[x, y] = tuple(int(min(255, max(0, channel))) for channel in color) + (alpha,)
    return _finish(big)


def _cover_stroke(dist, width=3.3):
    if dist >= width:
        return 0.0
    return 1.0 - dist / width


def _in_tri(px, py, a, b, c):
    def side(p, q):
        return (q[0] - p[0]) * (py - p[1]) - (q[1] - p[1]) * (px - p[0])

    s1, s2, s3 = side(a, b), side(b, c), side(c, a)
    return (s1 >= 0 and s2 >= 0 and s3 >= 0) or (s1 <= 0 and s2 <= 0 and s3 <= 0)


def _poly_dist(dx, dy, points):
    best = 1.0e9
    for start, end in zip(points, points[1:]):
        best = min(best, _segment_distance(dx, dy, *start, *end))
    return best


def _spiral(turns, r0, r1, ox=0.0, oy=0.0):
    steps = int(turns * 22)
    points = []
    for index in range(steps + 1):
        t = index / steps
        angle = -math.pi * 0.5 + t * turns * math.tau
        radius = r0 + (r1 - r0) * t
        points.append((ox + radius * math.cos(angle), oy + radius * math.sin(angle)))
    return points


def _wave(dx, dy, rows):
    best = 1.0e9
    for y0, amp, length, phase in rows:
        if abs(dx) > length:
            continue
        line = y0 + amp * math.sin(dx / length * math.pi + phase)
        best = min(best, abs(dy - line))
    return best


def _glyph(ink, base, lit):
    n = SIZE * 8
    center = (n - 1) / 2.0
    big = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    pixels = big.load()
    for y in range(n):
        for x in range(n):
            dx = (x + 0.5 - center) / 8.0
            dy = (y + 0.5 - center) / 8.0
            hit = ink(dx, dy)
            if hit is None:
                continue
            cover, color = hit
            if cover <= 0.0:
                continue
            shade = 0.35 + 0.65 * max(0.0, min(1.0, 0.45 - dx / 36.0 - dy / 40.0))
            shade += 0.2 * (1.0 - cover)
            painted = _mix(color, lit if color is base else _mix(color, lit, 0.35), min(1.0, shade))
            pixels[x, y] = tuple(int(min(255, max(0, channel))) for channel in painted) + (255,)
    return _finish(big)


def _paint(ink, palette):
    base, lit = palette

    def wrapped(dx, dy):
        hit = ink(dx, dy)
        if hit is None:
            return None
        cover, kind = hit
        return cover, base if kind == "base" else kind

    return _glyph(wrapped, base, lit)


# --- air -------------------------------------------------------------------

def _air_lines(dx, dy):
    dist = _wave(dx, dy, ((-9, 1.5, 15, 0.2), (0, 2.2, 18, 1.0), (9, 1.4, 13, 0.4)))
    cover = _cover_stroke(dist)
    return (cover, "base") if cover else None


def _air_curl(dx, dy):
    cover = _cover_stroke(_poly_dist(dx, dy, _spiral(1.35, 2.5, 15)))
    return (cover, "base") if cover else None


def _air_chevrons(dx, dy):
    best = 1.0e9
    for y0, span in ((-10, 8), (0, 11), (10, 8)):
        best = min(
            best,
            _segment_distance(dx, dy, -span, y0 + 5, 0, y0 - 4),
            _segment_distance(dx, dy, span, y0 + 5, 0, y0 - 4),
        )
    cover = _cover_stroke(best)
    return (cover, "base") if cover else None


def _air_arc(dx, dy):
    ring = abs(math.hypot(dx, dy + 1) - 11.5)
    if dy > 6:
        ring = 99.0
    tail = _segment_distance(dx, dy, 8, 6, 16, 12)
    cover = _cover_stroke(min(ring, tail))
    return (cover, "base") if cover else None


def _air_gust(dx, dy):
    """Three separate breezes. The bend is a shallow curve, not a zigzag."""
    dist = _wave(dx, dy, ((-9, 1.15, 16, 0.3), (0, 1.35, 18, 1.1), (9, 1.05, 15, 0.5)))
    cover = _cover_stroke(dist, 3.2)
    return (cover, "base") if cover else None


# --- water -----------------------------------------------------------------

def _water_waves(dx, dy):
    """One cresting wave: a shoulder, a curling lip, and a hollow tube."""
    lip = math.hypot(dx - 7.0, dy + 1.0)
    hollow = lip <= 3.3 and dy < 1.5
    tube = 4.0 <= lip <= 7.4 and dx > -1.0
    shoulder = _poly_dist(dx, dy, ((-18, 7), (-8, 5), (0, 1), (6, -1))) <= 4.0
    face = _poly_dist(dx, dy, ((8, 5), (3, 10), (-8, 12), (-17, 9))) <= 3.4
    if hollow:
        return None
    if tube or shoulder or face:
        return 1.0, "base"
    return None


def _droplet(dx, dy, ox=0.0, oy=0.0, scale=1.0):
    lx = (dx - ox) / scale
    ly = (dy - oy) / scale
    circle = math.hypot(lx, ly - 3.0) <= 8.2
    tip = _in_tri(lx, ly, (-7.2, 2.0), (7.2, 2.0), (0.0, -14.0))
    return circle or tip


def _water_drop(dx, dy):
    return (1.0, "base") if _droplet(dx, dy) else None


def _water_pool(dx, dy):
    cover = _cover_stroke(_poly_dist(dx, dy, _spiral(1.7, 1.5, 14, 0, 1)), 3.0)
    return (cover, "base") if cover else None


def _water_drop_wave(dx, dy):
    if _droplet(dx, dy, 0, -6, 0.72):
        return 1.0, "base"
    cover = _cover_stroke(_wave(dx, dy, ((8, 3.2, 16, 0.4),)))
    return (cover, "base") if cover else None


def _water_ripples(dx, dy):
    best = 1.0e9
    for radius, limit in ((6.5, 2), (11.5, 5), (16.0, 8)):
        ring = abs(math.hypot(dx, dy + 2) - radius)
        if dy < limit:
            best = min(best, ring)
    cover = _cover_stroke(best)
    return (cover, "base") if cover else None


# --- earth -----------------------------------------------------------------

def _earth_peak(dx, dy):
    if _in_tri(dx, dy, (-15, 10), (15, 10), (0, -14)):
        return 1.0, "base"
    cover = _cover_stroke(_segment_distance(dx, dy, -16, 12, 16, 12), 2.6)
    return (cover, "base") if cover else None


def _earth_strata(dx, dy):
    best = 1.0e9
    for y0, length, width in ((-8, 10, 3.2), (0, 14, 3.4), (8, 17, 3.6)):
        if abs(dx) <= length and abs(dy - y0) <= width:
            return 1.0, "base"
        best = min(best, abs(dy - y0) if abs(dx) <= length else 99)
    return None


def _earth_boulder(dx, dy):
    if math.hypot(dx * 0.85, dy - 1) <= 12 and dy < 10:
        return 1.0, "base"
    cover = _cover_stroke(_segment_distance(dx, dy, -16, 12, 16, 12), 2.6)
    return (cover, "base") if cover else None


def _earth_range(dx, dy):
    """Three peaks. The middle one is the tallest."""
    peaks = (
        ((-17, 12), (-3, 12), (-11, 0)),
        ((-9, 12), (9, 12), (0, -14)),
        ((3, 12), (17, 12), (11, -1)),
    )
    if any(_in_tri(dx, dy, *peak) for peak in peaks):
        return 1.0, "base"
    return None


def _earth_mound(dx, dy):
    body = math.hypot(dx / 15.0, (dy - 2) / 11.0) <= 1.0 and dy < 10
    crack = abs(dx - 1.5) < 1.1 and -6 < dy < 10
    if crack:
        return None
    return (1.0, "base") if body else None


# --- fire ------------------------------------------------------------------

def _flame_shape(dx, dy, scale=1.0, ox=0.0, oy=0.0):
    lx = (dx - ox) / scale
    ly = (dy - oy) / scale
    body = _in_tri(lx, ly, (-8, 8), (8, 8), (0, -15)) or math.hypot(lx, ly - 5) <= 7.2
    notch = _in_tri(lx, ly, (-3.2, 12), (3.2, 12), (0, 3))
    return body and not notch


def _fire_one(dx, dy):
    return (1.0, "base") if _flame_shape(dx, dy, 1.15) else None


def _fire_tongue(dx, dy):
    if _flame_shape(dx, dy, 1.05, -1, 1) or _flame_shape(dx, dy, 0.55, 8, 2):
        return 1.0, "base"
    return None


def _fire_three(dx, dy):
    if any(_flame_shape(dx, dy, scale, ox, oy) for scale, ox, oy in ((0.7, -9, 3), (0.85, 1, -1), (0.6, 10, 4))):
        return 1.0, "base"
    return None


def _fire_curl(dx, dy):
    if _flame_shape(dx, dy, 0.7, 0, 6):
        return 1.0, "base"
    cover = _cover_stroke(_poly_dist(dx, dy, _spiral(0.85, 2.0, 12, 1, 2)))
    return (cover, "base") if cover else None


_WOOD = (92, 52, 24)


def _fire_hearth(dx, dy):
    """Fire 5's crossed logs, with fire 3's three flames coming off them."""
    flames = ((0.82, 0.0, 2.0), (0.48, -9.0, 6.0), (0.46, 9.0, 7.0))
    if any(_flame_shape(dx, dy, scale, ox, oy) for scale, ox, oy in flames):
        return 1.0, "base"
    logs = min(
        _segment_distance(dx, dy, -14, 12, 13, 16),
        _segment_distance(dx, dy, -12, 17, 14, 11),
    )
    cover = _cover_stroke(logs, 2.6)
    return (cover, _WOOD) if cover else None


def _fire_camp(dx, dy):
    if _flame_shape(dx, dy, 0.85, 0, -3):
        return 1.0, "base"
    logs = min(
        _segment_distance(dx, dy, -12, 10, 10, 14),
        _segment_distance(dx, dy, -10, 15, 12, 9),
    )
    cover = _cover_stroke(logs, 2.8)
    return (cover, "base") if cover else None


# --- nature ----------------------------------------------------------------

def _leaf_at(dx, dy, ox, oy, tilt, scale=1.0):
    c, s = math.cos(tilt), math.sin(tilt)
    lx = ((dx - ox) * c + (dy - oy) * s) / scale
    ly = (-(dx - ox) * s + (dy - oy) * c) / scale
    filled = math.hypot(lx / 6.5, ly / 12.5) <= 1.0
    vein = abs(lx) < 0.9 and abs(ly) < 10
    if vein and filled:
        return 1.0, _VEIN[0]
    if filled:
        return 1.0, "base"
    return None


def _nature_leaf(dx, dy):
    return _leaf_at(dx, dy, 0, 0, 0.7, 1.25)


def _nature_sprout(dx, dy):
    stem = _cover_stroke(_segment_distance(dx, dy, 0, 14, 0, -2), 2.4)
    if stem:
        return stem, "base"
    return _leaf_at(dx, dy, -7, -4, 2.4, 0.7) or _leaf_at(dx, dy, 7, -6, 0.8, 0.75)


def _nature_sprig(dx, dy):
    stem = _cover_stroke(_segment_distance(dx, dy, 0, 14, 1, -12), 2.2)
    if stem:
        return stem, "base"
    for ox, oy, tilt, scale in ((-8, 2, 2.2, 0.62), (8, -1, 0.9, 0.62), (2, -10, 0.3, 0.7)):
        hit = _leaf_at(dx, dy, ox, oy, tilt, scale)
        if hit:
            return hit
    return None


def _nature_tree(dx, dy):
    canopy = math.hypot(dx, dy + 4) <= 11 or _in_tri(dx, dy, (-12, 2), (12, 2), (0, -14))
    if canopy:
        return 1.0, "base"
    cover = _cover_stroke(_segment_distance(dx, dy, 0, 2, 0, 15), 2.8)
    return (cover, "base") if cover else None


def _stem_and_leaves(dx, dy, stem, leaves, width=2.2):
    cover = _cover_stroke(_poly_dist(dx, dy, stem), width)
    if cover:
        return cover, "base"
    for ox, oy, tilt, scale in leaves:
        hit = _leaf_at(dx, dy, ox, oy, tilt, scale)
        if hit:
            return hit
    return None


def _nature_sprout_tall(dx, dy):
    return _stem_and_leaves(
        dx, dy,
        ((0, 16), (0, -14)),
        ((-7, 4, 2.5, 0.62), (7, -1, 0.7, 0.62), (-6, -7, 2.3, 0.55), (6, -11, 0.9, 0.58), (0, -15, 0.15, 0.5)),
    )


def _nature_sprout_curve(dx, dy):
    return _stem_and_leaves(
        dx, dy,
        ((-2, 16), (0, 6), (2, -4), (0, -15)),
        ((-8, 6, 2.4, 0.58), (8, 1, 0.8, 0.6), (-7, -5, 2.2, 0.55), (7, -9, 0.85, 0.55), (1, -15, 0.2, 0.48)),
    )


def _nature_sprout_full(dx, dy):
    return _stem_and_leaves(
        dx, dy,
        ((0, 16), (1, -16)),
        (
            (-6, 8, 2.6, 0.48), (6, 5, 0.6, 0.48),
            (-7, 0, 2.3, 0.52), (7, -3, 0.9, 0.5),
            (-5, -8, 2.2, 0.46), (5, -12, 0.7, 0.5),
        ),
    )


def _conifer(dx, dy, tiers, trunk_top):
    """Hollow pine. Each tier is a pair of boughs, not a filled triangle."""
    best = _segment_distance(dx, dy, 0, trunk_top, 0, 16)
    for tip_y, foot_y, half in tiers:
        best = min(
            best,
            _segment_distance(dx, dy, 0, tip_y, -half, foot_y),
            _segment_distance(dx, dy, 0, tip_y, half, foot_y),
        )
    cover = _cover_stroke(best, 2.5)
    return (cover, "base") if cover else None


def _nature_pine(dx, dy):
    return _conifer(dx, dy, ((-15, -6, 6), (-8, 1, 10), (-1, 8, 13)), 6)


def _nature_pine_wide(dx, dy):
    return _conifer(dx, dy, ((-14, -2, 9), (-4, 8, 15)), 4)


def _nature_pine_tall(dx, dy):
    return _conifer(
        dx, dy,
        ((-16, -10, 4), (-11, -5, 7), (-6, 0, 9), (-1, 6, 11), (4, 11, 13)),
        9,
    )


def _lunar(dx, dy, moon, rings):
    """A small moon, then loose semicircles with real gaps between them."""
    if moon == "crescent" and _moon(dx, dy, 0, 1, 4.6, 3.6, 2.4):
        return 1.0, "base"
    if moon == "ring":
        hole = abs(math.hypot(dx, dy - 1) - 3.6)
        cover = _cover_stroke(hole, 1.7)
        if cover:
            return cover, "base"
    if moon == "bite":
        disk = math.hypot(dx, dy - 2) <= 4.4
        bite = math.hypot(dx - 2.2, dy - 2.4) <= 3.4
        if disk and not bite:
            return 1.0, "base"
    best = 1.0e9
    for radius, y_limit in rings:
        ring = abs(math.hypot(dx, dy) - radius)
        if dy < y_limit:
            best = min(best, ring)
    cover = _cover_stroke(best, 2.3)
    return (cover, "base") if cover else None


def _moon(dx, dy, ox, oy, radius, bite, shift):
    disk = math.hypot(dx - ox, dy - oy) <= radius
    cut = math.hypot(dx - ox - shift, dy - oy) <= bite
    return disk and not cut


def _water_lunar_a(dx, dy):
    return _lunar(dx, dy, "ring", ((9, 1), (15, 4), (21, 7)))


def _water_lunar_b(dx, dy):
    return _lunar(dx, dy, "crescent", ((10, 0), (16, 3), (22, 6)))


def _water_lunar_c(dx, dy):
    return _lunar(dx, dy, "bite", ((11, -1), (18, 2)))


def _water_lunar_d(dx, dy):
    return _lunar(dx, dy, "crescent", ((8, 2), (14, 5), (20, 8)))


def _water_lunar_e(dx, dy):
    return _lunar(dx, dy, "ring", ((12, -2), (19, 1)))


def _nature_vine(dx, dy):
    cover = _cover_stroke(_poly_dist(dx, dy, _spiral(1.15, 2.0, 12, -2, 4)), 2.8)
    leaf = _leaf_at(dx, dy, 8, -8, 0.5, 0.7)
    if leaf:
        return leaf
    return (cover, "base") if cover else None


_GASES = (
    ((0, 2, 16, 1.0), (-9, -1, 10, 0.6), (10, 1, 9, 0.55)),
    ((-9, 2, 13, 0.95), (9, 3, 12, 0.9), (0, -8, 8, 0.5)),
    ((0, 8, 11, 0.85), (1, -2, 10, 0.8), (2, -14, 7, 0.6), (-4, 14, 8, 0.45)),
    ((9, 7, 11, 0.85), (-4, 8, 9, 0.65), (-9, -3, 10, 0.75), (3, -11, 8, 0.6)),
    ((-13, 4, 11, 0.8), (1, 2, 13, 0.95), (13, 5, 10, 0.75), (3, -6, 7, 0.45)),
)

_BLANKS = (
    (1.0, 1.0, 2.4, 0.16, 0.9),
    (1.0, 1.0, -1.1, 0.16, 0.9),
    (1.0, 1.0, 9.0, 0.07, 0.35),
    (1.08, 0.96, 0.7, 0.16, 0.8),
    (0.96, 1.08, 2.0, 0.10, 1.15),
)

def _arc(start, bend, end, steps=8):
    points = []
    for index in range(steps + 1):
        t = index / steps
        u = 1.0 - t
        points.append((
            u * u * start[0] + 2 * u * t * bend[0] + t * t * end[0],
            u * u * start[1] + 2 * u * t * bend[1] + t * t * end[1],
        ))
    return tuple(points)


# Tendrils start at the fringe of the blob and curl away. They are not a second cloud.
_WISPS = {
    1: (
        _arc((-8, -10), (-16, -16), (-22, -12)),
        _arc((10, -8), (18, -16), (24, -10)),
        _arc((-14, 4), (-22, 2), (-20, 12)),
        _arc((14, 8), (22, 14), (16, 20)),
        _arc((2, 14), (6, 20), (-2, 24)),
    ),
    2: (
        _arc((-12, -6), (-20, -12), (-16, -20)),
        _arc((12, -4), (20, -12), (24, -6)),
        _arc((-4, -12), (2, -20), (-6, -24)),
        _arc((6, 12), (14, 18), (6, 23)),
        _arc((-14, 10), (-22, 16), (-16, 22)),
    ),
    5: (
        _arc((-16, -2), (-24, -8), (-18, -16)),
        _arc((16, 0), (24, -8), (18, -14)),
        _arc((-6, -10), (-2, -18), (-10, -22)),
        _arc((8, -8), (16, -16), (8, -22)),
        _arc((0, 14), (-8, 20), (2, 24)),
        _arc((14, 12), (22, 18), (16, 23)),
    ),
}

_KEPT = (
    ("glyph-air-1.png", _air_lines, _AIR),
    ("glyph-air-2.png", _air_curl, _AIR),
    ("glyph-air-5.png", _air_gust, _AIR),
    ("glyph-earth-2.png", _earth_strata, _EARTH),
    ("glyph-earth-4.png", _earth_range, _EARTH),
    ("glyph-fire-3.png", _fire_three, _FIRE),
    ("glyph-fire-5.png", _fire_camp, _FIRE),
    ("glyph-fire-6.png", _fire_hearth, _FIRE),
    ("glyph-nature-2.png", _nature_sprout, _NATURE),
    ("glyph-nature-4.png", _nature_tree, _NATURE),
    ("glyph-nature-6.png", _nature_sprout_tall, _NATURE),
    ("glyph-nature-7.png", _nature_sprout_curve, _NATURE),
    ("glyph-nature-8.png", _nature_sprout_full, _NATURE),
    ("glyph-nature-9.png", _nature_pine, _NATURE),
    ("glyph-nature-10.png", _nature_pine_wide, _NATURE),
    ("glyph-nature-11.png", _nature_pine_tall, _NATURE),
    ("glyph-water-1.png", _water_waves, _WATER),
    ("glyph-water-2.png", _water_drop, _WATER),
    ("glyph-water-5.png", _water_ripples, _WATER),
    ("glyph-water-6.png", _water_lunar_a, _WATER),
    ("glyph-water-7.png", _water_lunar_b, _WATER),
    ("glyph-water-8.png", _water_lunar_c, _WATER),
    ("glyph-water-9.png", _water_lunar_d, _WATER),
    ("glyph-water-10.png", _water_lunar_e, _WATER),
)


def jobs():
    found = []
    for index, spec in enumerate(_BLANKS, start=1):
        found.append((f"rune-base-{index}.png", _blank(*spec), None))
    for index in (1, 2, 5):
        icon = _gas(_GASES[index - 1], seed=index * 1.7, tendrils=_WISPS[index])
        found.append((f"essence-{index}.png", icon, None))
    for filename, ink, palette in _KEPT:
        found.append((filename, _paint(ink, palette), None))
    return found
