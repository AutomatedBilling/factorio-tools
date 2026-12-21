"""Meshes for the study icons. Units are about one plate across, z up."""

from __future__ import annotations

import math

from engine import Camera, Mesh

TAU = math.tau


def plate_mesh(chamfer=0.12) -> Mesh:
    mesh = Mesh()
    # Short bevel, the first plate. A rolled edge read as a thick dark outline.
    outer = 1.0
    inner = 1.0 - chamfer
    top = 1.0
    mid = 0.48
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))

    def at(scale, z):
        return [(x * scale, y * scale, z) for x, y in corners]

    top_ring = at(inner, top)
    mid_ring = at(outer, mid)
    bot_ring = at(outer, 0.0)
    mesh.quad(top_ring[0], top_ring[1], top_ring[2], top_ring[3])
    for i in range(4):
        j = (i + 1) % 4
        mesh.quad(top_ring[i], top_ring[j], mid_ring[j], mid_ring[i])
        mesh.quad(mid_ring[i], mid_ring[j], bot_ring[j], bot_ring[i])
    return mesh


def cable_mesh(turns=4.1, segments=200, sides=12) -> Mesh:
    mesh = Mesh()
    tube = 0.072
    inner = 0.18
    outer = 1.0
    phase = 2.4

    def point(index, side):
        t = index / segments
        angle = t * turns * TAU + phase
        radius = inner + (outer - inner) * t
        cx = radius * math.cos(angle)
        cy = radius * math.sin(angle)
        # Tangent of an archimedean spiral, then a frame around the wire.
        dr = (outer - inner) / segments
        da = turns * TAU / segments
        tx = dr * math.cos(angle) - radius * da * math.sin(angle)
        ty = dr * math.sin(angle) + radius * da * math.cos(angle)
        tangent = math.hypot(tx, ty) or 1.0
        tx, ty = tx / tangent, ty / tangent
        px, py = -ty, tx
        swing = side / sides * TAU
        cs, sn = math.cos(swing), math.sin(swing)
        return (
            cx + tube * (px * cs),
            cy + tube * (py * cs),
            tube * 1.15 * sn + tube,
        )

    for i in range(segments):
        for s in range(sides):
            a = point(i, s)
            b = point(i, s + 1)
            c = point(i + 1, s + 1)
            d = point(i + 1, s)
            mesh.quad(a, b, c, d)
    mesh.smooth(crease=0.2)
    return mesh


def _gear_radius(angle, teeth, root, outer):
    pitch = TAU / teeth
    u = (angle % pitch) / pitch
    half = 0.16
    shoulder = 0.09
    dist = abs(u - 0.5)
    if dist < half:
        return outer
    if dist < half + shoulder:
        blend = (dist - half) / shoulder
        return outer + (root - outer) * blend
    return root


def gear_mesh(teeth=8, hole=0.46, root=0.76, outer=1.0, steps=80) -> Mesh:
    mesh = Mesh()
    bevel = 0.07
    angles = [i / steps * TAU for i in range(steps)]
    radii = [_gear_radius(a, teeth, root, outer) for a in angles]

    def ring(z, rads):
        return [
            (r * math.cos(a), r * math.sin(a), z)
            for r, a in zip(rads, angles)
        ]

    crown = ring(1.0, [max(hole + 0.04, r - bevel) for r in radii])
    lip = ring(0.78, radii)
    skirt = ring(0.22, radii)
    foot = ring(0.0, [max(hole + 0.02, r - bevel * 0.4) for r in radii])
    bore_top = ring(1.0, [hole] * steps)
    bore_bot = ring(0.08, [hole * 0.96] * steps)
    floor_z = 0.16

    def connect(upper, lower, flip=False):
        for i in range(steps):
            j = (i + 1) % steps
            if flip:
                mesh.quad(upper[j], upper[i], lower[i], lower[j])
            else:
                mesh.quad(upper[i], upper[j], lower[j], lower[i])

    # flip=True keeps the crown's normal pointing up. The generated order points down.
    connect(bore_top, crown, flip=True)
    connect(crown, lip)
    connect(lip, skirt)
    connect(skirt, foot)
    connect(bore_top, bore_bot)
    center = (0.0, 0.0, floor_z)
    floor = ring(floor_z, [hole * 0.9] * steps)
    for i in range(steps):
        j = (i + 1) % steps
        mesh.tri(center, floor[i], floor[j])
    # Tooth faces stay crisp. The bore and the bevel roll.
    mesh.smooth(crease=0.72)
    return mesh


IRON = {
    "shadow": (58, 60, 58),
    "mid": (124, 126, 122),
    "lit": (210, 210, 204),
    "spec": (255, 255, 248),
    "shine": 40,
    "spec_gain": 0.28,
    "brushed": True,
}
COPPER = {
    "shadow": (104, 46, 32),
    "mid": (176, 84, 56),
    "lit": (236, 148, 108),
    "spec": (255, 214, 180),
    "shine": 24,
    "spec_gain": 0.4,
    "brushed": True,
}
CABLE = {
    "shadow": (96, 36, 22),
    "mid": (186, 96, 68),
    "lit": (255, 186, 150),
    "spec": (255, 244, 230),
    "shine": 16,
    "spec_gain": 0.85,
}
GEAR = {
    "shadow": (36, 38, 36),
    "mid": (132, 134, 128),
    "lit": (210, 212, 202),
    "spec": (255, 255, 245),
    "shine": 18,
    "spec_gain": 0.4,
    "ao": 0.55,
    "well": 0.42,
    "well_top": 0.97,
    "well_dark": 0.78,
}

PLATE_CAMERA = Camera(ox=32.2, oy=29.2, half_w=30.2, half_h=23.4, thickness=4.4, yaw=0.0, ss=5)
COPPER_PLATE_CAMERA = Camera(ox=31.6, oy=29.2, half_w=29.6, half_h=23.0, thickness=4.3, yaw=0.18, ss=5)
CABLE_CAMERA = Camera(ox=33.29, oy=30.50, half_w=36.56, half_h=31.36, thickness=22.40, yaw=-0.15, ss=4)
# Lower than the plate camera, so the bore reads as a hole with a back wall.
# half_h closer to half_w, so the gear is less of a squashed oval.
GEAR_CAMERA = Camera(ox=32.00, oy=38.71, half_w=37.88, half_h=27.36, thickness=14.21, yaw=0.08, ss=4)
