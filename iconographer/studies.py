"""Copies of base-game icons.

V2, after the review. Scores are from make.py.

- Stone brick, 72%. The flecked brick was a flat field of pixels. This one
  is a prism: top, front, and end are different shades. It is smoother than
  the real brick, on purpose. The noise was hiding the faces.
- Plastic, 76%. A capsule, so the light rolls over a round bar instead of
  sitting on a chamfered box. Highlight on top, darker belly.
- Stone, 67%. The rocks overlap, and smooth normals let the light move
  across a rock instead of stopping at each facet. The seam where one rock
  passes in front of another is still a hard edge. The contact shadow is thin.
- Sulfur, 56%. A rounded body with crystals growing out of it. Loose spikes
  had no center. The crystal faces are still large and flat.
"""

from __future__ import annotations

from engine import Camera, Mesh
from forms import add_box, add_capsule, add_crystal, add_rock

BRICK = {
    # The fine fleck ate the lighting and the brick went flat. Faces carry
    # the depth. The mottling is large and quiet.
    "shadow": (36, 34, 32),
    "mid": (124, 120, 112),
    "lit": (214, 210, 198),
    "spec": (230, 226, 216),
    "shine": 30,
    "spec_gain": 0.06,
    "grain": 0.18,
    "grain_scale": 3.2,
    "seed": 3.0,
}
PLASTIC = {
    "shadow": (86, 90, 96),
    "mid": (214, 218, 216),
    "lit": (250, 250, 248),
    "spec": (255, 255, 255),
    "shine": 5,
    "spec_gain": 0.55,
    "seed": 1.0,
}
STONE = {
    "shadow": (36, 24, 12),
    "mid": (154, 118, 66),
    "lit": (214, 176, 112),
    "spec": (240, 220, 180),
    "pit": (28, 18, 10),
    "shine": 14,
    "spec_gain": 0.08,
    "grain": 0.5,
    "grain_scale": 2.6,
    "ao": 0.85,
    "seed": 5.0,
}
SULFUR = {
    # The cluster was the right object and the wrong yellow: too brown, no blown-out faces.
    "shadow": (168, 100, 12),
    "mid": (255, 214, 36),
    "lit": (255, 250, 190),
    "spec": (255, 255, 236),
    "shine": 4,
    "spec_gain": 0.9,
    "ao": 0.4,
    "seed": 9.0,
}

# Cameras are fit so the projected vertices land on the base icon's bounding box.
# The first pass left every object small in the middle, and the overlap score
# then measured "too small" rather than "wrong shape".
BRICK_CAMERA = Camera(ox=32.00, oy=35.20, half_w=33.20, half_h=21.40, thickness=14.50, yaw=0.18, ss=5)
PLASTIC_CAMERA = Camera(ox=32.00, oy=37.34, half_w=68.33, half_h=29.95, thickness=19.05, yaw=0.42, ss=5)
STONE_CAMERA = Camera(ox=33.63, oy=42.23, half_w=77.44, half_h=57.11, thickness=38.07, yaw=0.15, ss=4)
SULFUR_CAMERA = Camera(ox=28.50, oy=49.13, half_w=111.48, half_h=64.70, thickness=50.63, yaw=-0.2, ss=4)


def brick_mesh() -> Mesh:
    mesh = Mesh()
    # Small chamfer, so the three faces stay three faces. A fat chamfer
    # plus flecks was what flattened the last one.
    # Wider than it is tall, seen mostly from above. The tall prism read as a side view.
    add_box(mesh, hx=0.98, hy=0.62, hz=0.52, chamfer=0.05)
    return mesh


def plastic_mesh() -> Mesh:
    mesh = Mesh()
    add_capsule(mesh, hx=0.62, radius=0.28, around=18, steps=14)
    return mesh


def stone_mesh() -> Mesh:
    mesh = Mesh()
    # Overlapping on purpose. Separated rocks read as six icons.
    # cz is the center, so the bottom sits near cz - rz.
    rocks = (
        (-0.16, 0.10, 0.36, 0.42, 0.36, 0.34, 1.2, 0.16),
        (0.22, 0.14, 0.32, 0.36, 0.32, 0.30, 3.4, 0.14),
        (-0.06, -0.16, 0.28, 0.34, 0.30, 0.26, 5.1, 0.15),
        (0.34, -0.10, 0.22, 0.22, 0.20, 0.18, 7.7, 0.12),
        (-0.36, -0.06, 0.22, 0.24, 0.20, 0.18, 9.3, 0.14),
        (0.04, 0.36, 0.20, 0.18, 0.16, 0.15, 11.0, 0.1),
    )
    for cx, cy, cz, rx, ry, rz, seed, rough in rocks:
        add_rock(mesh, cx, cy, cz, rx, ry, rz, seed=seed, rough=rough, bands=6, facets=9)
    mesh.smooth(crease=0.2)
    return mesh


def sulfur_mesh() -> Mesh:
    mesh = Mesh()
    # A body first. Spikes with nothing to grow out of read as loose diamonds.
    add_rock(mesh, 0.0, 0.02, 0.18, 0.26, 0.22, 0.18, seed=1.5, rough=0.12, bands=5, facets=8)
    mesh.smooth(crease=0.25)
    # Tips sit well outside the body. The last cluster was buried in it.
    crystals = (
        (0.00, 0.02, 0.22, 0.13, 0.10, 0.62, 5, 0.3, (0.15, 0.05)),
        (-0.20, 0.06, 0.12, 0.11, 0.09, 0.48, 4, 1.1, (-0.9, 0.4)),
        (0.18, -0.04, 0.12, 0.12, 0.10, 0.50, 5, 2.2, (0.2, -0.95)),
        (0.04, -0.18, 0.08, 0.10, 0.08, 0.42, 4, 0.5, (1.05, 0.15)),
        (-0.10, -0.10, 0.16, 0.09, 0.08, 0.36, 5, 2.8, (-0.4, -0.7)),
        (0.16, 0.16, 0.10, 0.09, 0.08, 0.40, 4, 1.4, (0.55, 1.0)),
        (-0.02, 0.18, 0.14, 0.08, 0.07, 0.34, 4, 0.8, (-0.2, 0.85)),
    )
    for cx, cy, cz, rx, ry, rz, sides, twist, tilt in crystals:
        add_crystal(mesh, cx, cy, cz, rx, ry, rz, sides=sides, twist=twist, tilt=tilt)
    return mesh
