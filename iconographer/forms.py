"""Solids that are more than one flat face.

A plate stays one color across its top, because the whole top shares a normal.
Factorio's stone is a pile of chunks, and its sulfur is a pile of crystals.
Those are extra faces, not a filter on the plate. Grain and pits live on the
material instead (see engine.shade); they mottled a brick, and they did not
turn one dome into a pile of rocks.
"""

from __future__ import annotations

import math

from engine import Mesh, normalize, value_noise

TAU = math.tau


def add_box(mesh: Mesh, hx, hy, hz, chamfer, origin=(0.0, 0.0, 0.0)):
    """A chamfered box. hx, hy are half-widths. hz is the height. Origin is the center of the base."""
    ox, oy, oz = origin
    chamfer = min(chamfer, hx * 0.8, hy * 0.8, hz * 0.45)

    def ring(x_inset, y_inset, z):
        xs = hx - x_inset
        ys = hy - y_inset
        return [
            (ox - xs, oy - ys, oz + z),
            (ox + xs, oy - ys, oz + z),
            (ox + xs, oy + ys, oz + z),
            (ox - xs, oy + ys, oz + z),
        ]

    top = ring(chamfer, chamfer, hz)
    mid = ring(0.0, 0.0, hz * 0.55)
    bot = ring(chamfer * 0.35, chamfer * 0.35, 0.0)
    # Same winding as plate_mesh, which lights the top from above.
    mesh.quad(top[0], top[1], top[2], top[3])
    for i in range(4):
        j = (i + 1) % 4
        mesh.quad(top[i], top[j], mid[j], mid[i])
        mesh.quad(mid[i], mid[j], bot[j], bot[i])


def add_rock(mesh: Mesh, cx, cy, cz, rx, ry, rz, seed=0.0, rough=0.18, bands=6, facets=9):
    """A lumpy ellipsoid sitting with its bottom near z = cz - rz.

    The first pass used outward spherical winding and the rocks rendered as
    black shells: the stored normal faced in, and the rasterizer does not flip
    it when it flips the triangle on screen. This winding matches the lit plate.
    """
    north = (cx, cy, cz + rz * _jag(0.0, 0.0, seed, rough))
    south = (cx, cy, cz - rz * _jag(0.0, math.pi, seed, rough))
    rings = []
    for band in range(1, bands):
        phi = band / bands * math.pi
        ring = []
        for facet in range(facets):
            theta = facet / facets * TAU
            jag = _jag(theta, phi, seed, rough)
            ring.append((
                cx + rx * math.sin(phi) * math.cos(theta) * jag,
                cy + ry * math.sin(phi) * math.sin(theta) * jag,
                cz + rz * math.cos(phi) * jag,
            ))
        rings.append(ring)

    def fan(pole, ring, outward_down):
        for facet in range(facets):
            nxt = (facet + 1) % facets
            if outward_down:
                mesh.tri(pole, ring[nxt], ring[facet])
            else:
                mesh.tri(pole, ring[facet], ring[nxt])

    fan(north, rings[0], outward_down=False)
    for upper, lower in zip(rings, rings[1:]):
        for facet in range(facets):
            nxt = (facet + 1) % facets
            mesh.quad(upper[facet], lower[facet], lower[nxt], upper[nxt])
    fan(south, rings[-1], outward_down=True)


def add_crystal(mesh: Mesh, cx, cy, cz, rx, ry, rz, sides=5, twist=0.0, tilt=(0.0, 0.0)):
    """A tall bipyramid, then tilted. Upright crystals read as flat diamonds."""
    top = (0.0, 0.0, rz)
    bot = (0.0, 0.0, -rz * 0.28)
    waist_z = rz * 0.08
    waist = []
    for index in range(sides):
        angle = twist + index / sides * TAU
        waist.append((rx * math.cos(angle), ry * math.sin(angle), waist_z))

    def place(point):
        x, y, z = _tilt(point, tilt[0], tilt[1])
        return (x + cx, y + cy, z + cz)

    top = place(top)
    bot = place(bot)
    waist = [place(point) for point in waist]
    for index in range(sides):
        nxt = (index + 1) % sides
        mesh.tri(top, waist[index], waist[nxt])
        mesh.tri(bot, waist[nxt], waist[index])


def add_capsule(mesh: Mesh, hx, radius, origin=(0.0, 0.0, 0.0), around=16, steps=12):
    """A bar with round ends. Normals are the surface direction, so the light rolls.

    A chamfered box stays a prism no matter how wide the chamfer is. This is
    the soap-bar shape: one continuous surface, dark underneath, a broad
    highlight along the top.
    """
    ox, oy, oz = origin

    def sample(along, swing):
        theta = swing / around * TAU
        cs, sn = math.cos(theta), math.sin(theta)
        # 0 at the left tip, 1 at the right tip. Caps occupy the ends.
        if along < 0.22:
            ang = (along / 0.22) * (math.pi / 2.0)
            x = -hx - radius * math.cos(ang)
            rad = radius * math.sin(ang)
            normal = (-math.cos(ang), math.sin(ang) * cs, math.sin(ang) * sn)
        elif along > 0.78:
            ang = ((along - 0.78) / 0.22) * (math.pi / 2.0)
            x = hx + radius * math.sin(ang)
            rad = radius * math.cos(ang)
            normal = (math.sin(ang), math.cos(ang) * cs, math.cos(ang) * sn)
        else:
            x = -hx + (along - 0.22) / 0.56 * (2.0 * hx)
            rad = radius
            normal = (0.0, cs, sn)
        point = (ox + x, oy + rad * cs, oz + radius + rad * sn)
        return point, normalize(normal)

    grid = []
    for i in range(steps + 1):
        ring = []
        for j in range(around):
            ring.append(sample(i / steps, j))
        grid.append(ring)
    for i in range(steps):
        for j in range(around):
            k = (j + 1) % around
            a, na = grid[i][j]
            b, nb = grid[i][k]
            c, nc = grid[i + 1][k]
            d, nd = grid[i + 1][j]
            mesh.quad(a, b, c, d, na, nb, nc, nd)


def _tilt(point, tilt_x, tilt_y):
    x, y, z = point
    cos_x, sin_x = math.cos(tilt_x), math.sin(tilt_x)
    y, z = y * cos_x - z * sin_x, y * sin_x + z * cos_x
    cos_y, sin_y = math.cos(tilt_y), math.sin(tilt_y)
    x, z = x * cos_y + z * sin_y, -x * sin_y + z * cos_y
    return (x, y, z)


def _jag(theta, phi, seed, rough):
    if rough <= 0.0:
        return 1.0
    spot = value_noise(
        math.cos(theta) * 1.6 + seed,
        math.sin(theta) * 1.6 + seed * 0.37,
        math.cos(phi) * 1.6 + 0.4,
    )
    return 1.0 + rough * (spot * 2.0 - 1.0)
