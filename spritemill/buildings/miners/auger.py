"""South-facing Auger. Dimensions are in tiles, with Z=0 at the cutting tip."""

from contextlib import contextmanager
from math import cos, sin, sqrt, tau

import bpy
from mathutils import Quaternion, Vector

from core.ironwork import FRONT, RIGHT, UP, Iron, band_mesh, bar, box, cylinder, extrude, mesh, pin, ring, rod
from buildings.miners.miners import burner, screw


BORE = Vector((-0.035, -0.155, 0))
# Parallel cross shafts angled towards the viewer. The top one intersects
# the spindle axis, so a single pair of bevel gears can turn the drive.
AXLE = Vector((0.74, -0.673, 0)).normalized()
RADIAL = UP.cross(AXLE)
WHEEL = Vector((0.772, -0.218, 0.59))
HEAD = BORE + UP * 1.814
CRANK = HEAD + AXLE * 0.638
THROW = RADIAL * 0.141 + UP * 0.092
LOWER = WHEEL + AXLE * 0.224 + THROW
REAR = WHEEL - AXLE * 0.94
WRIST = REAR - AXLE * 0.077 + UP * 0.117
GLAND = Vector((-0.317, WRIST.y, 0.676))
PISTON_TIP = GLAND + RIGHT * 0.114


@contextmanager
def assembly(name, pivot):
    """Group the parts of each rigid body around its own world-space pivot."""
    scene = bpy.context.scene
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    root.location = pivot
    before = set(scene.objects)
    yield root
    for part in set(scene.objects) - before:
        if part.parent is None:
            part.parent = root
            part.location -= Vector(pivot)


def frame(p):
    # The back tie and the narrow runners leave the earth open under the bit.
    box("Heel tie", (0, 0.584, 0.146), (1.47, 0.19, 0.175), p.black, 0.02, p.iron)
    for side in (-1, 1):
        heel = Vector((side * 0.58, 0.66, 0.102))
        toe = Vector((side * 0.815, -0.77, 0.104))
        bar("Splayed bed iron", heel, toe, 0.292, 0.19, p.black, 0.026, p.iron)
        shoe = extrude("Hewn foot", toe,
                       [(-0.22, -0.10), (0.21, -0.10), (0.19, 0.029),
                        (0.109, 0.123), (-0.128, 0.123), (-0.213, 0.01)],
                       0.357, p.iron, 0.022, p.black)
        shoe.rotation_euler.z = side * 0.147
        bar("Clamping strap", toe + FRONT * 0.162 + UP * 0.115,
            toe - FRONT * 0.228 + UP * 0.107, 0.151, 0.054, p.black)
        pin(p, toe + UP * 0.15, 0.062, UP)
        for dx in (-0.127, 0.116):
            pin(p, toe + RIGHT * dx + FRONT * (0.179 - side * dx * 0.145), 0.038)
        box("Heel pad", heel, (0.34, 0.38, 0.198), p.black, 0.03, p.iron)

        # An unequal pair of strapped A-frames. The front struts pass
        # outside the swept radius of the bit at the bottom of its stroke.
        shoulder = BORE + RIGHT * (side * 0.293) + UP * 1.381
        knee = Vector((side * 0.609, 0.109, 0.48))
        bar("Main rib", knee, shoulder, 0.187, 0.19, p.black, 0.015, p.iron)
        bar("Raking brace", heel, shoulder, 0.139, 0.14, p.iron, 0.017, p.black)
        bar("Knee", knee, toe, 0.129, 0.118, p.black, 0.013, p.iron)
        bar("Heel stay", heel, knee, 0.137, 0.148, p.black)
        rod("Tie bolt", knee, knee + FRONT * 0.159, 0.066, p.wear)
        pin(p, shoulder + FRONT * 0.141, 0.067)
    box("Crosshead", BORE + UP * 1.385, (0.761, 0.259, 0.17), p.iron, 0.028, p.black)
    ring("Split bearing", BORE + UP * 1.38, 0.202, 0.15, 0.17, p.black, edge=p.iron)
    ring("Thrust washer", BORE + UP * 1.489, 0.191, 0.119, 0.041, p.wear)


def discharge(p):
    """A cutaway pickup bowl opening directly onto a folded, tapered chute."""
    lip = Vector((0.35, -1.30, 0.102))
    outward = Vector((lip.x - BORE.x, lip.y - BORE.y, 0)).normalized()
    across = UP.cross(outward)
    # Leave the sector between the two flanges open, including the rim.
    bowl = []
    for i in range(49):
        a = 0.676 + (tau - 1.352) * i / 48
        ray = cos(a) * outward + sin(a) * across
        bowl.append([BORE + ray * r + h * UP for r, h in
                     ((0.36, 0.046), (0.403, 0.046), (0.448, 0.30),
                      (0.451, 0.363), (0.403, 0.363), (0.394, 0.30))])
    mesh("Open pickup bowl", *band_mesh(bowl, False), p.black, (0, 0, 0), 0.009, p.iron)
    for side in (-1, 1):
        bar("Bowl hanger", BORE + RIGHT * side * 0.418 + UP * 0.182,
            (side * 0.701, -0.34, 0.177), 0.11, 0.077, p.iron)
    # Flare at the bowl, then neck down to the blockout's narrow throat.
    # The final cross section still faces south at the same drop point.
    inlet = BORE + outward * 0.324 + UP * 0.234
    stations = [(0, 0.222, 0.143), (0.36, 0.157, 0.125),
                (0.60, 0.139, 0.115), (0.92, 0.137, 0.091), (1, 0.15, 0.088)]

    def section(t, profile):
        center = inlet.lerp(lip, t)
        cross = across.lerp(RIGHT, t)
        return [center + cross * x + UP * z for x, z in profile]

    # The replaceable lower plate sits below the feed apron: a downhill
    # step instead of a ridge across the ore path.
    for name, run, height, mat in (("Feed apron", stations[:3], 0.032, p.black),
                                   ("Wear plate", stations[2:], 0.008, p.iron)):
        liner = [section(t, [(-w, height), (w, height), (w, -0.042), (-w, -0.042)])
                 for t, w, _ in run]
        mesh(name, *band_mesh(liner, False), mat, (0, 0, 0), 0.005, p.iron)

    for side in (-1, 1):
        walls = [section(t, [(side * (w - 0.032), -0.023), (side * (w - 0.005), h),
                             (side * (w + 0.045), h), (side * (w + 0.018), -0.023)])
                 for t, w, h in stations]
        mesh("Folded cheek", *band_mesh(walls, False), p.iron, (0, 0, 0), 0.009, p.black)
        for a, b in zip(walls, walls[1:]):
            rod("Burnished inside edge", a[1], b[1], 0.012, p.wear)
        # Clamp the replaceable part at its shoulders, outside the flow.
        for index in (0, 2):
            seat = walls[index][1].lerp(walls[index][2], 0.5)
            box("Cheek clamp", seat, (0.084, 0.102, 0.063), p.black, 0.01, p.iron)
            pin(p, seat + UP * 0.031, 0.033, UP)
        bar("Flume stay", walls[2][3], (side * 0.721, -0.674, 0.14),
            0.061, 0.058, p.black)
    box("Rolled outlet", lip - UP * 0.018, (0.358, 0.046, 0.059), p.black, 0.009, p.iron)


def firebox(p):
    x, y = -0.773, -0.13
    burner(p, x, y, 0.218, 0.732, 0.477, -1)
    cylinder("Hearth saddle", (x, y, 0.20), 0.298, 0.125, p.black, sides=12, edge=p.iron)
    # A clinker tray, hinged grate and latch, all outside the ember insert.
    box("Ash pan", (x, y - 0.30, 0.388), (0.44, 0.243, 0.057), p.iron, 0.014, p.black)
    for dx in (-0.186, 0.186):
        cylinder("Hinge barrel", (x + dx, y - 0.343, 0.554), 0.034, 0.19, p.black, edge=p.wear)
    bar("Door catch", (x - 0.165, y - 0.36, 0.613), (x - 0.279, y - 0.358, 0.687),
        0.048, 0.04, p.iron)
    # The hood keeps the joint out of the hot gas path; the stack stays hollow.
    ring("Flue hood", (x - 0.065, y + 0.04, 1.09), 0.181, 0.11, 0.116,
         p.iron, taper=0.704, edge=p.black)
    ring("Stack seam", (x - 0.065, y + 0.04, 1.36), 0.122, 0.102, 0.029, p.black)
    for sign in (-1, 1):
        bar("Hearth bracket", (x + sign * 0.18, -0.24, 0.36), (x + sign * 0.103, -0.743, 0.212),
            0.068, 0.071, p.iron, edge=p.black)


def drive(p, working):
    # Cylinder drives a rear eccentric on the same journal as the flywheel.
    seat = WHEEL - AXLE * 0.265
    bar("Pedestal", (0.643, -0.23, 0.15), seat, 0.16, 0.20, p.black, edge=p.iron)
    cylinder("Journal block", seat, 0.154, 0.193, p.iron, AXLE, 12, 0.015, p.black)
    # Keep both the cylinder and the eccentric behind the swept helix.
    end = GLAND - RIGHT * 0.325
    rod("Power cylinder", end, GLAND, 0.104, p.black)
    for point in (GLAND, end):
        cylinder("Packing gland", point, 0.136, 0.07, p.iron, RIGHT, edge=p.wear)
    rod("Piston rod", GLAND, PISTON_TIP, 0.039, p.wear)
    bar("Connecting rod", PISTON_TIP, WRIST, 0.074, 0.068, p.iron)
    rod("Steam elbow", end, (-0.707, -0.063, 0.849), 0.046, p.black)
    with assembly("Flywheel pivot", WHEEL):
        rod("Main shaft", REAR, WHEEL, 0.075, p.wear)
        cylinder("Eccentric", REAR, 0.165, 0.072, p.black, AXLE, edge=p.iron)
        rod("Offset pin", REAR + UP * 0.117, WRIST, 0.047, p.wear)
        ring("Cast wheel", WHEEL, 0.438, 0.332, 0.151, p.black, AXLE, 0.009, p.iron, teeth=18)
        ring("Flywheel inset", WHEEL + AXLE * 0.077, 0.387, 0.347, 0.046, p.black, AXLE)
        for i in range(5):
            a = tau * i / 5 + 0.578
            r = RADIAL * cos(a) + UP * sin(a)
            bar("Web", WHEEL + r * 0.076, WHEEL + r * 0.357, 0.083, 0.082, p.iron, 0.011, p.black)
        cylinder("Boss", WHEEL, 0.135, 0.244, p.black, AXLE, 12, 0.016, p.iron)
        pin(p, WHEEL + AXLE * 0.139, 0.087, AXLE)
    # The upper bearing is carried by a fork, not by the gear teeth.
    bearing = HEAD + 0.469 * AXLE
    bar("Fork", BORE + RIGHT * 0.25 + UP * 1.37, bearing, 0.116, 0.157, p.black, edge=p.iron)
    bar("Fork stay", (0.708, 0.39, 0.25), bearing, 0.127, 0.121, p.iron, edge=p.black)
    cylinder("Top bearing", bearing, 0.128, 0.144, p.iron, AXLE, 12, 0.014, p.black)
    with assembly("Top shaft pivot", HEAD):
        rod("Cross spindle", HEAD + AXLE * 0.195, CRANK, 0.067, p.wear)
        ring("Pinion", HEAD + AXLE * 0.265, 0.216, 0.06, 0.135,
             p.black, -AXLE, 0.006, p.wear, teeth=10 if working else 11, taper=0.69)
        cylinder("Top crank", CRANK, 0.128, 0.088, p.black, AXLE, edge=p.iron)
        bar("Crank arm", CRANK, CRANK + THROW, 0.119, 0.132, p.iron, 0.015, p.wear)
    # Equal throws link parallel axles. Keep the outer rod clear of the hubs.
    upper = CRANK + THROW + AXLE * (LOWER - CRANK).dot(AXLE)
    with assembly("Pitman pivot", LOWER):
        for base, joint in ((WHEEL, LOWER), (CRANK, upper)):
            rod("Crank pin", base + THROW, joint, 0.047, p.wear)
        bar("Pitman", LOWER, upper, 0.107, 0.084, p.iron, 0.012, p.wear)
        bar("Pitman rib", LOWER + AXLE * 0.049, upper + AXLE * 0.049, 0.038, 0.025, p.black, 0.005)
        for joint in (LOWER, upper):
            cylinder("Big end", joint, 0.102, 0.129, p.iron, AXLE, 12)
            pin(p, joint + AXLE * 0.069, 0.072, AXLE)


def build(working=False):
    p = Iron()
    frame(p)
    firebox(p)
    discharge(p)
    with assembly("Auger pivot", BORE):
        screw(p, BORE.x, BORE.y)
        ring("Crown gear", BORE + UP * 1.596, 0.323, 0.093, 0.135, p.iron,
             bevel=0.005, edge=p.wear, teeth=15 if working else 16, taper=0.694)
        ring("Gear boss", BORE + UP * 1.69, 0.145, 0.091, 0.078, p.black, edge=p.wear)
        for i in range(5):
            a = tau * i / 5
            cylinder("Drive dog", BORE + Vector((0.187 * cos(a), 0.187 * sin(a), 1.672)),
                     0.028, 0.035, p.black, sides=6, bevel=0.003)
    drive(p, working)


def pose(phase, shadow=False):
    """Absolute transforms; either pass can sample the same phase independently."""
    objects = bpy.data.objects
    t = tau * phase
    # A 10:15 working gear pair closes in three wheel revolutions. The
    # small periodic speed change is shared by the entire drive train.
    angle = -3 * t + 0.05 * sin(3 * t)
    turn = Quaternion(AXLE, angle)
    for name in ("Flywheel pivot", "Top shaft pivot"):
        objects[name].rotation_euler = turn.to_euler()
    objects["Pitman pivot"].location = LOWER + (turn @ THROW) - THROW
    # A negative rotation lifts the right-handed flight past the camera.
    objects["Auger pivot"].rotation_euler.z = angle * 2 / 3

    # Constrain the rear crosshead to the cylinder axis while preserving
    # the length of its oblique connecting rod through the entire stroke.
    wrist = REAR + turn @ (WRIST - REAR)
    length_sq = (WRIST - PISTON_TIP).length_squared
    dx = sqrt(length_sq - (wrist.y - GLAND.y) ** 2 - (wrist.z - GLAND.z) ** 2)
    tip = Vector((wrist.x - dx, GLAND.y, GLAND.z))
    piston = objects["Piston rod"]
    piston.location = (GLAND + tip) / 2
    piston.scale.z = (tip.x - GLAND.x) / (PISTON_TIP.x - GLAND.x)
    link = objects["Connecting rod"]
    link.location = (tip + wrist) / 2
    link.rotation_euler = (wrist - tip).to_track_quat("Z", "Y").to_euler()

    if not shadow:
        heat = 1.0 + 0.17 * sin(6*t) + 0.1 * sin(11*t) + 0.07 * sin(19*t)
        fire = objects["Embers"].active_material.node_tree.nodes["Principled BSDF"]
        fire.inputs["Emission Strength"].default_value = 3 * heat
        objects["FireLight"].data.energy = 2.4 * heat
