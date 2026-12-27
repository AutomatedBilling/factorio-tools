"""South-facing burner drill studies. The work plane is Z=0, output is +X, -Y."""

from math import cos, sin, tau

import bpy
from mathutils import Vector

from core.ironwork import (
    FRONT, RIGHT, UP, Iron, band_mesh, bar, box, cylinder, extrude, flywheel, mesh, pin, ring, rod,
)


def runners(p, left=-0.68):
    """Two independent skids with upturned shoes, joined at the back only."""
    for side, x in ((-1, left), (1, 0.68)):
        skid = box("Skid", (x, 0, 0.09), (0.34, 1.59, 0.17), p.black, 0.043, p.iron)
        skid.rotation_euler.z = 0.025 * side
        for y in (-0.68, 0.66):
            box("Shoe", (x, y, 0.11), (0.40, 0.36, 0.21), p.iron, 0.04, p.black)
            box("Shoe strap", (x, y, 0.19), (0.19, 0.37, 0.085), p.black)
            pin(p, (x, y, 0.24), 0.069, UP)
        box("Toe", (x, -0.86, 0.098), (0.32, 0.044, 0.087), p.black)
        for dx in (-0.095, 0.095):
            pin(p, (x + dx, -0.886, 0.10), 0.032)
    box("Rear tie", ((left + 0.68) / 2, 0.62, 0.18), (0.73 - left, 0.16, 0.12), p.black)


def trough(p, start):
    """Folded flume, narrowing to a chipped outlet over the receiving tile."""
    end = Vector((0.35, -1.30, 0.10))
    start = Vector(start)
    axis = end - start
    across = Vector((-axis.y, axis.x, 0)).normalized()
    up = axis.cross(across).normalized()
    # A bent sheet has a bright sliding face but dark upturned edges.
    sections = []
    for t, width in ((0, 0.195), (0.64, 0.165), (1, 0.14)):
        c = start.lerp(end, t)
        sections.append([c + across * (width * side) + up * z
                         for side, z in ((-1, 0), (1, 0), (1, 0.036), (-1, 0.036))])
    mesh("Ore slide", *band_mesh(sections, False), p.black, (0, 0, 0), 0.008, p.iron)
    for side in (-1, 1):
        a = start + across * side * 0.19
        b = end + across * side * 0.14
        if side < 0:
            b -= axis * 0.055
        bar("Folded flange", a + UP * 0.071, b + UP * 0.056, 0.055, 0.13, p.iron, 0.008, p.black)
        rod("Scoured rail", a + UP * 0.128, b + UP * 0.11, 0.012, p.wear)
        rod("Wear track", start + across * side * 0.074 + up * 0.038,
            end + across * side * 0.045 + up * 0.038, 0.009, p.iron)
    rod("Chute lip", end - across * 0.148, end + across * 0.152, 0.028, p.iron, p.wear)
    rod("Slide brace", start.lerp(end, 0.57), (0.66, -0.68, 0.23), 0.036, p.black)


def burner(p, x, y, base, height, stack, side):
    """Riveted pot with a recessed ash grate, separate live coal and hollow flue."""
    top = base + height
    cylinder("Cast pot", (x, y, base + height / 2), 0.265, height, p.black, sides=16, bevel=0.027)
    for z in (base + 0.07, top - 0.085):
        cylinder("Pot hoop", (x, y, z), 0.287, 0.076, p.iron, sides=16, bevel=0.009)
        for i in range(5):
            a = (i - 2) * 0.60
            normal = Vector((sin(a), -cos(a), 0))
            cylinder("Hoop stud", Vector((x, y, z)) + normal * 0.285, 0.024, 0.023, p.wear, normal, 8)
    cylinder("Crown", (x, y, top), 0.237, 0.082, p.iron, bevel=0.03)
    fx, fy = x + side * 0.065, y + 0.04
    cylinder("Flue seat", (fx, fy, top + 0.062), 0.171, 0.12, p.black, sides=12, edge=p.iron)
    ring("Open chimney", (fx, fy, top + stack / 2), 0.112, 0.079, stack, p.black)
    ring("Rolled lip", (fx, fy, top + stack), 0.145, 0.098, 0.066, p.iron, bevel=0.012, edge=p.wear)
    cylinder("Soot inside", (fx, fy, top + stack - 0.078), 0.084, 0.02, p.soot)
    ring("Hot collar", (fx, fy, top + stack * 0.42), 0.123, 0.103, 0.043, p.iron)
    z = base + height * 0.465
    front = y - 0.26
    box("Coal recess", (x, front, z), (0.34, 0.062, 0.235), p.soot, 0.02)
    box("Embers", (x, front - 0.034, z - 0.027), (0.285, 0.018, 0.087), p.fire)
    for dx in (-0.164, 0.164):
        box("Door jamb", (x + dx, front - 0.018, z), (0.056, 0.165, 0.23), p.iron)
    for dz in (-0.108, 0.104):
        box("Door return", (x, front - 0.034, z + dz), (0.374, 0.15, 0.046), p.black, edge=p.iron)
    for dx in (-0.095, -0.03, 0.035, 0.10):
        box("Grate", (x + dx, front - 0.065, z), (0.025, 0.025, 0.17), p.black, 0.005)
    data = bpy.data.lights.new("FireLight", "POINT")
    data.energy, data.color, data.shadow_soft_size = 2.4, (1, 0.24, 0.033), 0.085
    light = bpy.data.objects.new("FireLight", data)
    light.location = (x, front - 0.134, z - 0.02)
    bpy.context.scene.collection.objects.link(light)


def screw(p, x, y):
    """One continuous double-beveled helix, with a separate polished leading land."""
    cylinder("Auger shaft", (x, y, 0.92), 0.107, 1.79, p.black, sides=18)
    sections, edges = [], []
    for i in range(145):
        t = i / 144
        a = tau * (t * 2.45 + 0.52)
        z = 0.036 + t * 1.14
        radius = 0.338 * min(1, 0.37 + t * 4.8)

        def at(r, h):
            return r * cos(a), r * sin(a), z + h

        sections.append([at(0.093, -0.023), at(radius, -0.014), at(radius, 0.02), at(0.093, 0.087)])
        edges.append([at(radius - 0.046, 0.033), at(radius + 0.005, 0.021),
                      at(radius + 0.005, -0.017), at(radius - 0.006, -0.017)])
    mesh("Continuous flight", *band_mesh(sections, False), p.iron, (x, y, 0), 0.003)
    mesh("Cutting land", *band_mesh(edges, False), p.wear, (x, y, 0))
    for z, r, h, metal in ((1.26, 0.142, 0.12, p.wear), (1.38, 0.183, 0.14, p.black),
                          (1.49, 0.15, 0.058, p.iron), (1.81, 0.126, 0.095, p.iron)):
        cylinder("Spindle collar", (x, y, z), r, h, metal, sides=12, edge=p.wear)
    pin(p, (x, y, 1.87), 0.093, UP)


def build_auger():
    p = Iron()
    runners(p)
    burner(p, -0.73, -0.11, 0.19, 0.73, 0.47, -1)
    x, y = -0.045, -0.29
    for side in (-1, 1):
        foot = (side * 0.69, 0.13, 0.18)
        head = (x + side * 0.135, y + 0.04, 1.39)
        bar("Raked standard", foot, head, 0.155, 0.18, p.iron, 0.018, p.black)
        bar("Rear prop", (side * 0.65, 0.65, 0.20), head, 0.092, 0.10, p.black)
        bar("Ridge", (side * 0.52, 0.0, 0.58), (x + side * 0.18, y - 0.044, 1.31),
            0.048, 0.06, p.black)
    box("Headstock", (x, y, 1.375), (0.66, 0.26, 0.155), p.iron, 0.031, p.wear)
    for dx in (-0.23, 0.23):
        pin(p, (x + dx, y - 0.14, 1.38), 0.06)
    screw(p, x, y)
    ring("Crown gear", (x, y, 1.596), 0.305, 0.093, 0.127, p.iron,
         bevel=0.006, edge=p.wear, teeth=16, taper=0.71)
    ring("Bevel pinion", (x + 0.276, y, 1.79), 0.204, 0.064, 0.124,
         p.iron, -RIGHT, 0.006, p.wear, teeth=10, taper=0.70)
    rod("Cross spindle", (x + 0.225, y, 1.79), (0.575, y, 1.79), 0.071, p.black)
    bar("Pinion fork", (0.232, y, 1.32), (0.41, y, 1.79), 0.138, 0.14, p.black, edge=p.iron)
    bar("Outboard stay", (0.76, 0.18, 0.35), (0.41, y, 1.76), 0.101, 0.12, p.black)
    cylinder("Oil bush", (0.414, y, 1.79), 0.121, 0.125, p.iron, RIGHT)
    # A rod drives a crank on the outer end of the transverse shaft.
    crank = Vector((0.58, y, 1.79))
    cylinder("Upper crank", crank, 0.156, 0.084, p.black, RIGHT, edge=p.iron)
    center = Vector((0.695, -0.365, 0.614))
    rod("Flywheel journal", (center.x, 0.27, center.z), center, 0.108, p.iron)
    box("Pedestal", (0.69, 0.06, 0.39), (0.19, 0.26, 0.51), p.black)
    flywheel(p, center, 0.388, 5, 17, phase=0.83)
    knuckle = center + Vector((0.17, -0.105, 0.19))
    upper = crank + Vector((0.064, -0.109, 0))
    bar("Pitman", knuckle, upper, 0.077, 0.066, p.iron, edge=p.wear)
    for end in (knuckle, upper):
        pin(p, end, 0.071)
    rod("Working cylinder", (-0.565, 0.14, 0.65), (-0.14, 0.14, 0.65), 0.112, p.iron)
    rod("Piston", (-0.14, 0.14, 0.65), (0.505, 0.14, 0.754), 0.046, p.wear)
    bar("Inside crank", (0.505, 0.14, 0.754), (0.695, 0.14, 0.614), 0.073, 0.065, p.black)
    rod("Pressure line", (-0.63, 0.14, 0.74), (0.66, 0.14, 0.74), 0.05, p.black)
    ring("Pickup collar", (x, y, 0.183), 0.383, 0.348, 0.105, p.black, edge=p.iron)
    trough(p, (0.059, -0.605, 0.231))


def build_walking_beam():
    p = Iron()
    runners(p, left=-0.257)
    burner(p, -0.267, -0.15, 0.20, 0.637, 0.28, 1)
    pivot = Vector((0.005, -0.13, 1.36))
    direction = Vector((0.94, 0, -0.341)).normalized()
    head, tail = pivot - direction * 0.90, pivot + direction * 0.91
    # Split trestle leaves an open triangle between pivot and tool.
    for x in (-0.31, 0.63):
        bar("Splayed leg", (x, 0.42, 0.17), pivot, 0.145, 0.18, p.black, 0.018, p.iron)
    bar("King post", (0.11, -0.36, 0.19), pivot, 0.16, 0.16, p.iron, 0.021, p.black)
    box("Post footing", (0.11, -0.36, 0.158), (0.39, 0.36, 0.19), p.black, 0.024)
    rod("Fulcrum", pivot + FRONT * 0.21, pivot - FRONT * 0.25, 0.113, p.iron)
    for side in (-1, 1):
        # Deep at the boss; lighter, tapered ends. Both straps turn on the pin.
        beam = extrude("Walking beam", pivot + FRONT * (0.133 * side),
                       [(-0.99, -0.085), (-0.18, -0.145), (0.16, -0.145), (0.985, -0.07),
                        (0.985, 0.083), (0.15, 0.167), (-0.16, 0.167), (-0.99, 0.103)],
                       0.084, p.iron, 0.016, p.wear)
        beam.rotation_euler.y = 0.348
    bar("Top rib", head + UP * 0.066, tail + UP * 0.066, 0.086, 0.17, p.black)
    bar("Forged spine", head + FRONT * 0.18, tail + FRONT * 0.18, 0.043, 0.016, p.black, 0.004)
    for joint, radius in ((head, 0.131), (pivot, 0.189), (tail, 0.113)):
        cylinder("Pin lug", joint, radius, 0.408, p.black, FRONT, 16, 0.014, p.iron)
        pin(p, joint + FRONT * 0.21, radius * 0.72)
    for dist in (-0.565, -0.23, 0.25, 0.71):
        pin(p, pivot + direction * dist + FRONT * 0.185, 0.042)

    x, y = head.x, head.y
    cylinder("Ram", (x, y, 1.145), 0.088, 0.98, p.wear)
    for z in (0.80, 1.13):
        box("Slide guide", (x, y, z), (0.343, 0.34, 0.112), p.black, 0.021, p.iron)
        for dx in (-0.11, 0.11):
            pin(p, (x + dx, y - 0.181, z), 0.042)
    bar("Guide standard", (x, 0.056, 0.761), (x, 0.056, 1.15), 0.117, 0.13, p.iron, 0.011)
    bar("Side stay", (x, 0.064, 1.13), (-0.26, 0.56, 0.23), 0.112, 0.10, p.black, edge=p.iron)
    bar("Punch outrigger", (x, 0.064, 0.80), (-0.21, 0.30, 0.79), 0.10, 0.10, p.black)
    # A shouldered ram and an independently replaceable wedge, clear of the ground.
    extrude("Hammer", (x, y - 0.014, 0.51),
            [(-0.172, -0.102), (-0.19, 0.09), (-0.116, 0.18), (0.117, 0.18),
             (0.19, 0.09), (0.166, -0.102)], 0.30, p.iron, 0.025, p.wear)
    box("Keeper", (x, y, 0.424), (0.40, 0.36, 0.089), p.black, 0.01)
    extrude("Tool bit", (x, y, 0.294),
            [(-0.155, 0.082), (0.155, 0.082), (0.055, -0.217), (-0.046, -0.217)],
            0.195, p.wear, 0.01)
    center = Vector((0.69, -0.46, 0.581))
    rod("Crank axle", (0.69, 0.17, center.z), center, 0.10, p.black)
    box("Crank seat", (0.69, -0.22, 0.39), (0.204, 0.26, 0.49), p.iron, 0.027)
    flywheel(p, center, 0.406, 6, phase=0.38)
    rod("Working cylinder", (-0.043, 0.066, 0.60), (0.265, 0.066, 0.60), 0.125, p.black, p.iron)
    rod("Piston", (0.265, 0.066, 0.60), (0.545, 0.066, 0.722), 0.046, p.wear)
    bar("Inside crank", (0.545, 0.066, 0.722), (0.69, 0.066, center.z), 0.079, 0.069, p.iron)
    knuckle = center + Vector((0.175, -0.115, -0.177))
    big_end = tail + FRONT * 0.441
    rod("Wrist shaft", tail, big_end, 0.063, p.black)
    bar("Pull rod", knuckle, big_end, 0.093, 0.074, p.iron, 0.012, p.wear)
    for joint in (big_end, knuckle):
        pin(p, joint, 0.074)
    # Small rake linked to the same crank, sweeping under the raised punch.
    scraper = Vector((-0.55, -0.581, 0.148))
    box("Rake", scraper, (0.187, 0.15, 0.199), p.iron, 0.019, p.wear)
    rod("Rake link", scraper, (0.11, -0.561, 0.34), 0.03, p.iron)
    rod("Return link", (0.11, -0.561, 0.34), knuckle, 0.034, p.black)
    pin(p, (0.11, -0.574, 0.34), 0.049)
    trough(p, (0.037, -0.617, 0.239))


def digging_wheel(p, hub):
    """A ring of folded scoops with open throats and independent cutting shoes."""
    rotor = bpy.data.objects.new("Digger pivot", None)
    bpy.context.scene.collection.objects.link(rotor)
    rotor.location = hub
    rotor.rotation_euler = (-0.14, 0, 0.31)
    start = set(bpy.context.scene.objects)
    for y in (-0.128, 0.128):
        ring("Cheek hoop", (0, y, 0), 0.594, 0.493, 0.071, p.iron, FRONT, 0.009, p.wear)
    ring("Geared rim", (0, 0.184, 0), 0.647, 0.548, 0.084, p.black,
         FRONT, 0.007, p.iron, teeth=32)
    for i in range(8):
        angle = tau * i / 8 - 0.20
        radial = Vector((cos(angle), 0, sin(angle)))
        tangent = Vector((-sin(angle), 0, cos(angle)))

        def raked(r, t, y=0):
            return radial * r + tangent * t + Vector((0, y, 0))

        bar("Wheel spoke", raked(0.09, -0.056), raked(0.53, 0, -0.08),
            0.079, 0.149, p.iron if i % 2 else p.black, 0.012, p.iron)
        # Bend each bucket around a heel so the open side faces along travel.
        profile = [(0.567, -0.16), (0.690, -0.13), (0.762, -0.023), (0.791, 0.115)]
        sections = [[raked(r + d, t, y) for d, y in
                     ((0, -0.18), (0.038, -0.18), (0.038, 0.18), (0, 0.18))]
                    for r, t in profile]
        mesh("Scoop back", *band_mesh(sections, False), p.black, (0, 0, 0), 0.009, p.iron)
        for y in (-0.181, 0.181):
            cheek = extrude("Bucket cheek", (0, y, 0),
                            [(0.527, -0.125), *profile, (0.681, 0.069), (0.547, 0.024)],
                            0.035, p.iron, 0.006, p.black)
            cheek.rotation_euler.y = -angle
        bar("Chisel lip", raked(0.807, 0.076, -0.204), raked(0.807, 0.076, 0.204),
            0.066, 0.088, p.wear, 0.011)
        pin(p, raked(0.591, -0.052, -0.21), 0.049)
    cylinder("Wheel hub", (0, 0, 0), 0.182, 0.474, p.black, FRONT, edge=p.iron)
    cylinder("Hub plate", (0, -0.232, 0), 0.14, 0.052, p.iron, FRONT)
    for part in set(bpy.context.scene.objects) - start:
        part.parent = rotor
    return rotor.rotation_euler.to_matrix()


def build_bite_wheel():
    p = Iron()
    runners(p)
    burner(p, 0.706, -0.014, 0.184, 0.762, 0.384, 1)
    hub = Vector((-0.204, -0.103, 0.827))
    rotation = digging_wheel(p, hub)
    axis = rotation @ FRONT
    front = hub + axis * 0.442
    rear = hub - axis * 0.435
    rod("Digger axle", rear, front, 0.094, p.wear)
    bar("Back standard", (-0.563, 0.60, 0.214), rear, 0.18, 0.17, p.black)
    bar("Front cheek", (-0.67, -0.64, 0.203), front, 0.129, 0.107, p.black, 0.019, p.iron)
    bar("Foot brace", (0.12, -0.58, 0.19), front, 0.086, 0.087, p.iron)
    cylinder("Bearing cap", front, 0.152, 0.098, p.iron, axis, 12, 0.014, p.wear)
    pin(p, front + axis * 0.066, 0.101, axis)
    drive = hub + rotation @ Vector((0.749, 0.193, 0.158))
    ring("Drive pinion", drive, 0.167, 0.048, 0.104, p.iron, axis, 0.005, p.wear, teeth=8)
    rod("Drive shaft", drive, drive - axis * 0.374, 0.052, p.black)
    bar("Bearing pedestal", (0.404, 0.564, 0.19), drive - axis * 0.305, 0.096, 0.14, p.iron)
    crank = drive - axis * 0.227
    cylinder("Eccentric", crank, 0.17, 0.055, p.black, axis, edge=p.wear)
    rod("Piston", crank + UP * 0.113, (0.71, 0.30, 0.58), 0.047, p.iron)
    trough(p, (0.29, -0.424, 0.341))


BUILDERS = {"auger": build_auger, "walking-beam": build_walking_beam, "bite-wheel": build_bite_wheel}
