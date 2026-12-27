"""South-facing Forest Crawler studies. Whole walkers for design review only."""

from math import cos, exp, sin, tau

import bpy
from mathutils import Vector as V

from textures import materials
from core.ironwork import (FRONT, RIGHT, UP, Iron, band_mesh, bar, box, cylinder, extrude,
                      mesh, pin, ring, rod)


class Palette(Iron):
    def __init__(self):
        super().__init__()
        self.copper = materials.raised_copper()
        self.glass = bpy.data.materials.new("Smoked pilot glass")
        self.glass.use_nodes = True
        shader = self.glass.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (0.009, 0.035, 0.042, 1)
        shader.inputs["Roughness"].default_value = 0.18
        shader.inputs["Metallic"].default_value = 0.55


def ball(name, at, radii, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=at)
    obj = bpy.context.object
    obj.name = name
    obj.scale = radii
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    for face in obj.data.polygons:
        face.use_smooth = True
    return obj


def link(p, a, b, width, cover):
    """Forged beam with a separate, shorter guard along its outer face."""
    a, b = V(a), V(b)
    bar("Iron web", a, b, width * 0.77, width * 0.8, p.black, 0.025, p.satin)
    bar("Formed guard", a.lerp(b, 0.12), a.lerp(b, 0.81), width, width, cover,
        width * 0.18, p.iron)


def bearing(p, at, radius, axis=UP):
    axis = V(axis).normalized()
    cylinder("Journal", at, radius, radius * 1.7, p.gunmetal, axis, edge=p.satin)
    ring("Bearing lip", at + axis * radius * 0.84, radius, radius * 0.64,
         0.042, p.iron, axis, edge=p.wear)
    pin(p, at + axis * radius * 0.87, radius * 0.61, axis)


def crab_leg(p, hip, knee, toe, side):
    # A turned sleeve over the joint shaft, with a narrow lip at each end.
    axis = (knee - hip).normalized()
    rod("Thigh shaft", hip, knee, 0.088, p.gunmetal)
    start, end = hip + axis * 0.18, knee - axis * 0.13
    rod("Round thigh", start, end, 0.129, p.satin, p.wear)
    for at in (start + axis * 0.05, end - axis * 0.05):
        cylinder("Ferrule", at, 0.144, 0.082, p.iron, axis, edge=p.wear)
    bearing_axis = (FRONT + RIGHT * side + UP * 0.48).normalized()
    bearing(p, knee, 0.171, bearing_axis)
    cylinder("Knee cap", knee + bearing_axis * 0.187, 0.094, 0.056, p.copper, bearing_axis)

    # Bow the shin out above the contact point. Keep the last section nearly
    # vertical so the point, rather than a broad ankle, meets the ground.
    tip = V((toe.x - side * 0.19, toe.y, 0))
    direction = (tip - knee).normalized()
    across = direction.cross(FRONT).normalized()
    depth = direction.cross(across)
    sections = []
    for i in range(17):
        t = i / 16
        center = (tip - knee) * t + RIGHT * (side * 0.205 * 4 * t * (1 - t))
        radius = 0.004 + 0.137 * (1 - t ** 1.45)
        sections.append([center + radius * (across * cos(a) + depth * (0.78 * sin(a)))
                         for a in (tau * j / 10 for j in range(10))])
    shin = mesh("Tapered crab shin", *band_mesh(sections, closed=False), p.satin, knee)
    shin.data.materials.append(p.wear)
    for face in shin.data.polygons:
        if face.center.x * side < -0.085 and face.normal.y < 0:
            face.material_index = 1


HIP_HEIGHT = 0.64
HIP_OFFSET = 0.45


def chassis(p, *, pointed=False, ring_only=False):
    origin = V((0, 0, HIP_HEIGHT))
    ring("Hip hoop", origin, 0.68, 0.45, 0.17, p.satin, edge=p.wear)
    cylinder("Slew bearing", origin + UP * 0.105, 0.53, 0.15, p.black, edge=p.iron)
    ring("Slew flange", origin + UP * 0.19, 0.58, 0.34, 0.06, p.iron, edge=p.wear)
    for side in (-1, 1):
        for rear in (-1, 1):
            # One ball per quadrant. Leave an open lane inside each front shin.
            hip = origin + V((side * HIP_OFFSET, rear * HIP_OFFSET, 0))
            radial = (hip - origin).normalized()
            back = rear > 0
            knee = V((side * (1.36 if back else 1.42), 1.12 if back else -0.99,
                      1.10 if back else 0.80))
            toe = V((side * (1.65 if back else 1.69), 1.48 if back else -1.78, 0.10))
            ball("Ball joint", hip, (0.16,) * 3, p.satin)
            ring("Socket", hip + radial * 0.07, 0.176, 0.13, 0.07, p.black, radial, edge=p.iron)
            if ring_only:
                continue
            if pointed:
                knee.x = side * 1.32
                knee.z += 0.12
                crab_leg(p, hip, knee, toe, side)
                continue
            link(p, hip, knee, 0.18, p.satin)
            link(p, knee, toe, 0.145, p.satin)
            axis = (FRONT + RIGHT * side + UP * 0.46).normalized()
            bearing(p, knee, 0.153, axis)
            cylinder("Copper knee cap", knee + axis * 0.17, 0.075, 0.042, p.copper, axis, 8)
            bar("Toe", toe - radial * 0.065, toe + radial * 0.135, 0.18, 0.19,
                p.gunmetal, 0.028, p.satin)
            cylinder("Ankle", toe, 0.115, 0.12, p.iron, edge=p.satin)


def chimney(p, x, y, base, height):
    foot = V((x, y, base))
    rim = foot + UP * height
    cylinder("Burner", foot, 0.198, 0.48, p.gunmetal, edge=p.iron)
    ring("Flue", (foot + rim) / 2, 0.113, 0.080, height, p.soot)
    ring("Exhaust lip", rim, 0.14, 0.082, 0.066, p.satin, edge=p.iron)
    ring("Collar", foot + UP * 0.24, 0.15, 0.09, 0.087, p.copper)


def visor(p, center, rx, ry, height, arc, split=False):
    """Wrap a dark recess around the cockpit with separate coaming and sill."""
    center = V(center)

    def point(t, z, offset):
        return V(((rx + offset) * sin(t), -(ry + offset) * cos(t), z))

    def strip(name, low, high, outer, mat, inner=0):
        sections = []
        for i in range(33):
            t = arc * (i / 16 - 1)
            sections.append([point(t, z, d) for z, d in
                             ((low, inner), (low, outer), (high, outer), (high, inner))])
        mesh(name, *band_mesh(sections, closed=False), mat, center, 0.005)

    half = height / 2
    strip("Window gasket", -half, half, 0.043, p.black, -0.09)
    strip("Pilot glass", -half * 0.72, half * 0.82, 0.053, p.glass)
    strip("Steel sill", -half - 0.025, -half + 0.018, 0.074, p.satin, -0.11)
    strip("Copper sun hood", half - 0.02, half + 0.055, 0.096, p.copper, -0.13)
    for t in (-arc, arc, 0) if split else (-arc, arc):
        bar("Mullion", center + point(t, -half, 0.054), center + point(t, half, 0.054),
            0.048, 0.058, p.iron)
    for side in (-1, 1):
        normal = V((sin(arc * side), -cos(arc), 0))
        pin(p, center + point(arc * side, 0, 0.078), 0.043, normal)


def saw(p, hub, *, flipped=False):
    """Flip the blade over its local Y axis, reversing rake and drive side."""
    axis = (UP + FRONT * (0.62 if flipped else 0.48)).normalized()
    scale = 0.83 if flipped else 1.0
    outline = []
    for i in range(18):
        for f, r in ((0, 0.437), (0.18, 0.446), (0.89, 0.548), (0.86, 0.472)):
            a = (i + f) * tau / 18
            x, y = scale * r * cos(a), scale * r * sin(a)
            outline.append((-x if flipped else x, y))
    extrude("Crosscut teeth", hub, outline, 0.045, p.wear, 0.005, p.satin, axis)
    cylinder("Saw plate", hub, 0.405 * scale, 0.054, p.satin, axis, 48, edge=p.wear)
    ring("Ground edge", hub + axis * 0.028, 0.392 * scale, 0.345 * scale, 0.01, p.wear, axis, 0.002)
    if flipped:
        pin(p, hub + axis * 0.046, 0.112, axis)
        axis = -axis
    cylinder("Flange", hub + axis * 0.052, 0.196, 0.064, p.black, axis, edge=p.wear)
    support = hub + axis * 0.236
    rod("Arbor", hub, support, 0.089, p.burnished)
    bearing(p, support, 0.132, axis)
    return support


def claw(p, wrist, size):
    # The fixed back hook and swinging thumb share a wrist pin. A thin reveal
    # of the iron cutting face follows the inside of the copper cheek.
    plane = (UP + FRONT * 0.64).normalized()
    for side in (-1, 1):
        reach = 1 if side < 0 else 0.82
        contour = [(0.0, 0.08), (0.27, 0.025), (0.49, -0.19), (0.51, -0.46),
                   (0.39, -0.69), (0.13, -0.88), (0.24, -0.58), (0.16, -0.54),
                   (0.26, -0.47), (0.24, -0.37), (0.14, -0.27), (0, -0.22)]
        outline = [(x * side * size, y * size * reach) for x, y in contour]
        extrude("Forged hook", wrist, outline, 0.145, p.iron, 0.018, p.wear, plane)
        cheek = [(x * 0.94, y * 0.91) for x, y in outline[:5] + outline[8:]]
        extrude("Claw cheek", wrist + plane * 0.084, cheek, 0.055, p.copper, 0.014, p.iron, plane)
    bearing(p, wrist + plane * 0.078, 0.16, plane)


def tools(p, left, right, claw_elbow, saw_elbow, wrist, size):
    wrist = V(wrist)
    claw(p, wrist, size)
    spindle = saw(p, V((0.73, -2.05, 0.52)))
    for shoulder, elbow, end in ((left, claw_elbow, wrist), (right, saw_elbow, spindle)):
        shoulder, elbow = V(shoulder), V(elbow)
        link(p, shoulder, elbow, 0.232, p.copper)
        link(p, elbow, end, 0.185, p.iron)
        bearing(p, shoulder, 0.18, (0, -0.45, 1))
        bearing(p, elbow, 0.155)
        # A short pushrod rides above each forearm and terminates shy of the pin.
        a, b = elbow.lerp(end, 0.12) + UP * 0.09, elbow.lerp(end, 0.87) + UP * 0.09
        rod("Guide bush", a, a.lerp(b, 0.49), 0.066, p.gunmetal, p.satin)
        rod("Pushrod", a.lerp(b, 0.47), b, 0.038, p.burnished)


def fiddler():
    p = Palette()
    chassis(p)
    cylinder("Neck", (0, 0, 0.94), 0.39, 0.29, p.gunmetal, edge=p.iron)
    ball("Pilot pod", (0, 0, 1.52), (0.70, 0.67, 0.71), p.copper)
    visor(p, (0, 0, 1.62), 0.696, 0.67, 0.25, 1.00)
    cylinder("Roof hatch", (0, 0, 2.19), 0.294, 0.081, p.iron, edge=p.wear)
    cylinder("Hatch cover", (0, 0, 2.24), 0.229, 0.044, p.copper)
    chimney(p, 0.53, 0.40, 1.26, 0.79)
    left, right = (-0.66, -0.06, 1.55), (0.62, -0.13, 1.13)
    bar("Offset yoke", left, right, 0.24, 0.28, p.black)
    tools(p, left, right, (-1.13, -0.67, 1.81), (0.96, -0.83, 1.04),
          (-0.71, -1.70, 1.23), 1.21)


def shore_cab(p, *, faceted=False):
    if faceted:
        faceted_roof(p)
    else:
        ball("Low pilot dome", (0, 0.015, 1.24), (0.73, 0.61, 0.55), p.copper)
    visor(p, (0, 0, 1.36), 0.70, 0.60, 0.19, 1.16, split=True)
    sections = []
    for i in range(-16, 17):
        x = i / 16
        y = 0.38 * x ** 2
        sections.append([(x, y + dy, z) for dy, z in
                         ((-0.61, 0.97), (-0.67, 1.18), (-0.38, 1.27), (0.23, 1.12), (0.16, 0.88))])
    mesh("Swept crossbeam", *band_mesh(sections, closed=False), p.copper, (0, 0, 0), 0.044, p.iron)
    for side in (-1, 1):
        chimney(p, 0.82 * side, 0.34, 1.16, 0.41)
        for x in (0.26, 0.49, 0.72):
            pin(p, V((side * x, 0.38 * x ** 2 - 0.66, 1.08)), 0.046)


def shore_crab():
    p = Palette()
    chassis(p)
    shore_cab(p)
    tools(p, (-0.96, -0.10, 1.10), (0.96, -0.10, 1.10),
          (-1.21, -0.95, 1.21), (1.21, -0.95, 1.21), (-0.70, -1.79, 0.94), 0.96)


def shell(p):
    """Expanding whorls around a tilted spindle, from raised hub to cockpit."""
    axis = V((0.48, -0.72, 0.52)).normalized()
    across = UP.cross(axis).normalized()
    rise = axis.cross(across)
    origin = V((0.14, 0.24, 1.74))

    def section(t, scale=1.0):
        r = 0.76 * exp(0.167 * t)
        radial = across * cos(t - 2.12) + rise * sin(t - 2.12)
        center = radial * r + axis * (0.46 - 0.84 * r)
        return [center + r * scale * (radial * (0.51 * cos(a)) + axis * (0.85 * sin(a)))
                for a in (tau * i / 32 for i in range(32))]

    steps = 224
    angles = [2.25 * tau * (i / steps - 1) for i in range(steps + 1)]
    sections = [section(t) for t in angles]
    body = mesh("Coiled copper housing", *band_mesh(sections, closed=False), p.copper, origin)
    for face in body.data.polygons:
        face.use_smooth = True
    # Roll the exposed edge into a continuous lip. Shrink it toward the apex.
    seam = []
    for t, points in zip(angles, sections):
        thickness = 0.035 * exp(0.10 * t)
        radial = across * cos(t - 2.12) + rise * sin(t - 2.12)
        seam.append([points[11] + thickness * (axis * cos(a) + radial * sin(a))
                     for a in (tau * i / 8 for i in range(8))])
    mesh("Rolled seam", *band_mesh(seam, closed=False), p.iron, origin)
    for t in (-4.7, -3.2, -1.72, -0.43):
        strap = [section(t + dt, 1.04) for dt in (-0.06, 0, 0.06)]
        mesh("Hoop strap", *band_mesh(strap, closed=False), p.gunmetal, origin, 0.006, p.satin)
        pin(p, origin + strap[1][8], 0.044, axis)
    bearing(p, origin + axis * 0.48, 0.096, axis)


def hermit():
    p = Palette()
    chassis(p)
    cylinder("Fork pedestal", (0, 0, 1.01), 0.42, 0.35, p.gunmetal, edge=p.satin)
    shell(p)
    chimney(p, -0.55, 0.40, 1.22, 0.55)
    ball("Pilot blister", (-0.09, -0.35, 1.30), (0.51, 0.43, 0.36), p.copper)
    visor(p, (-0.09, -0.35, 1.33), 0.51, 0.43, 0.19, 1.13)
    for side in (-1, 1):
        bar("Fork cheek", (side * 0.18, 0, 1.16), (side * 0.34, -0.72, 1.00),
            0.16, 0.20, p.iron, 0.015, p.satin)
    tools(p, (-0.34, -0.72, 1.00), (0.34, -0.72, 1.00),
          (-0.55, -1.25, 1.28), (0.51, -1.26, 1.18), (-0.84, -1.81, 0.99), 1.01)


def pilot_hatch(p):
    center = V((0, 0.06, 1.78))
    cylinder("Hatch seat", center - UP * 0.08, 0.354, 0.166, p.gunmetal, edge=p.satin)
    ring("Rolled coaming", center, 0.372, 0.29, 0.057, p.satin, edge=p.wear)
    cylinder("Hatch lid", center + UP * 0.029, 0.302, 0.06, p.copper, edge=p.iron)
    cylinder("Hinge", center - FRONT * 0.306, 0.056, 0.34, p.gunmetal, RIGHT, edge=p.wear)
    box("Hatch catch", center + FRONT * 0.303, (0.103, 0.141, 0.073), p.iron, edge=p.wear)
    for side in (-1, 1):
        mount = center + RIGHT * (0.127 * side)
        rod("Grab handle foot", mount + UP * 0.05, mount + UP * 0.148, 0.029, p.black)
    cylinder("Grab handle", center + UP * 0.152, 0.035, 0.30, p.satin, RIGHT, edge=p.wear)


def faceted_roof(p):
    """Eight bent-edge copper plates meet a flat crown around a recessed lid."""
    crown = V((0, 0.045, 1.76))
    angles = [(i + 0.5) * tau / 8 for i in range(8)]
    eaves = [V((0.80 * sin(t), -0.69 * cos(t), 1.475)) for t in angles]
    rim = [crown + V((0.44 * sin(t), -0.385 * cos(t), 0)) for t in angles]
    # The dark inner skin closes the cab beneath the seams. The lower skirt
    # stays behind the curved glass and the projecting copper sun hood.
    sill = [V((a.x * 0.90, a.y * 0.86, 1.17)) for a in eaves]
    shoulder = [V((a.x * 0.91, a.y * 0.86, 1.44)) for a in eaves]
    layers = [sill, shoulder, [a - UP * 0.032 for a in eaves], [b - UP * 0.032 for b in rim]]
    mesh("Cab liner", *band_mesh(layers, closed=False), p.black, (0, 0, 0))
    for i in range(8):
        # Keep a narrow reveal at each joint even where the plates converge.
        outer = (eaves[i] - eaves[i - 1]).normalized() * 0.006
        face = [eaves[i - 1] + outer, eaves[i] - outer, rim[i] - outer, rim[i - 1] + outer]
        layers = [face, [v - UP * 0.052 for v in face]]
        mesh("Copper roof panel", *band_mesh(layers, closed=False), p.copper,
             (0, 0, 0), bevel=0.014)

    # A narrow coaming sits level with the plates. The handle folds into a
    # dark pocket, leaving only the knuckle and bar above the lid.
    extrude("Flat crown", crown - UP * 0.031, [(v.x, v.y - crown.y) for v in rim],
            0.062, p.copper, 0.007, axis=UP)
    ring("Hatch bezel", crown, 0.342, 0.292, 0.026, p.satin, edge=p.wear)
    cylinder("Hatch seal", crown, 0.296, 0.008, p.black, bevel=0.002)
    cylinder("Flush hatch", crown, 0.273, 0.022, p.copper, bevel=0.006)
    cylinder("Recessed hinge", crown - FRONT * 0.282, 0.028, 0.235, p.gunmetal, RIGHT)
    box("Latch well", crown + UP * 0.011, (0.29, 0.15, 0.012), p.black, 0.005)
    cylinder("Folding grip", crown + UP * 0.035, 0.022, 0.27, p.satin, RIGHT, edge=p.wear)
    box("Latch", crown + FRONT * 0.275, (0.085, 0.109, 0.047), p.iron, edge=p.wear)


def eye_lamps(p):
    """Twin work lights on splayed, socket-mounted stalks above the windshield."""
    lens = bpy.data.materials.new("Warm headlamp glass")
    lens.use_nodes = True
    shader = lens.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.98, 0.63, 0.24, 1)
    shader.inputs["Roughness"].default_value = 0.21
    shader.inputs["Emission Color"].default_value = (1.0, 0.62, 0.19, 1)
    shader.inputs["Emission Strength"].default_value = 0.72

    for side in (-1, 1):
        foot = V((side * 0.388, -0.39, 1.585))
        lamp = V((side * 0.544, -0.43, 2.285))
        stalk = (lamp - foot).normalized()
        aim = (FRONT + RIGHT * (0.14 * side) + UP * 0.08).normalized()
        cylinder("Lamp socket", foot, 0.123, 0.116, p.gunmetal, stalk, edge=p.satin)
        rod("Lamp stem", foot, lamp, 0.057, p.satin)
        cylinder("Stem collar", foot + stalk * 0.101, 0.079, 0.096, p.copper, stalk)
        cylinder("Lamp swivel", lamp - stalk * 0.176, 0.076, 0.162, p.black, RIGHT, edge=p.iron)
        cylinder("Headlamp bucket", lamp, 0.187, 0.247, p.copper, aim, bevel=0.036)
        rim = lamp + aim * 0.119
        ring("Headlamp bezel", rim, 0.195, 0.143, 0.079, p.gunmetal, aim, 0.012, p.satin)
        ring("Reflector", rim + aim * 0.025, 0.151, 0.122, 0.026, p.wear, aim)
        cylinder("Headlamp lens", rim + aim * 0.033, 0.124, 0.056, lens, aim, bevel=0.022)


def pincer(p, wrist):
    """Matching bent metal fingers, with the open ends facing the tree."""
    axis = (UP + FRONT * 0.82).normalized()
    for side in (-1, 1):
        outline = []
        for radius, steps in ((0.383, range(25)), (0.245, reversed(range(25)))):
            for i in steps:
                angle = 2.75 * i / 24
                outline.append((side * radius * sin(angle), radius * cos(angle) - 0.317))
        extrude("Curved jaw", wrist, outline, 0.136, p.satin, 0.016, p.wear, axis)
    cylinder("Pincer pivot", wrist, 0.13, 0.20, p.copper, axis, edge=p.iron)
    pin(p, wrist + axis * 0.104, 0.083, axis)


def combined_crawler(*, faceted=False):
    p = Palette()
    chassis(p, pointed=True)
    upper_body(p, faceted=faceted)


def upper_body(p, *, faceted=True):
    shore_cab(p, faceted=faceted)
    if faceted:
        eye_lamps(p)
    else:
        pilot_hatch(p)
    wrist = V((-0.61, -1.54, 0.88))
    pincer(p, wrist)
    spindle = saw(p, V((0.62, -1.88, 0.625)), flipped=True)
    # The two little arms bolt to the front apron, not the ends of the beam.
    # Keep the saw elbow below the tilted blade plane to clear the teeth.
    for side, elbow, end in ((-1, V((-0.45, -1.14, 1.16)), wrist),
                             (1, V((0.46, -1.08, 0.915)), spindle)):
        shoulder = V((side * 0.285, -0.758, 0.99))
        bar("Apron mount", (side * 0.285, -0.50, 1.07), shoulder,
            0.19, 0.19, p.gunmetal, edge=p.satin)
        link(p, shoulder, elbow, 0.158, p.copper)
        link(p, elbow, end, 0.126, p.iron)
        bearing(p, shoulder, 0.125, (0, -0.5, 1))
        bearing(p, elbow, 0.116)


BUILDERS = {
    "fiddler": fiddler,
    "shore-crab": shore_crab,
    "hermit": hermit,
    "crawler-v2": combined_crawler,
    "crawler-v3": lambda: combined_crawler(faceted=True),
}
