"""Small, beveled machine parts in tile units. Axles are actual object axes."""

from functools import cached_property
from math import cos, sin, tau

import bmesh
import bpy
from mathutils import Vector

from textures import materials

UP = Vector((0, 0, 1))
FRONT = Vector((0, -1, 0))
RIGHT = Vector((1, 0, 0))


class Iron:
    def __init__(self):
        self.black = materials.forge_scale()
        self.iron = materials.hammered_iron()
        self.wear = materials.worn_iron()
        self.soot = materials.soot()
        self.fire = bpy.data.materials.new("Coal bed")
        self.fire.use_nodes = True
        shader = self.fire.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (0.40, 0.05, 0.005, 1)
        shader.inputs["Emission Color"].default_value = (1, 0.155, 0.009, 1)
        shader.inputs["Emission Strength"].default_value = 3.0

    @cached_property
    def honed_wire(self):
        return materials.honed_wire()

    @cached_property
    def seam_finishes(self):
        # Fresh materials keep the clean palette intact for moving parts.
        cast, rain = materials.sand_cast_iron(), materials.rain_streaked_steel()
        controls = [materials.seam_layer(mat) for mat in (cast, rain)]
        return cast, rain, controls

    @cached_property
    def rain_streaked(self):
        return materials.rain_streaked_steel()

    @cached_property
    def honed(self):
        return materials.honed_steel()

    @cached_property
    def sand_cast(self):
        return materials.sand_cast_iron()

    @cached_property
    def burnished(self):
        return materials.burnished_iron()

    @cached_property
    def gunmetal(self):
        return materials.scuffed_gunmetal()

    @cached_property
    def satin(self):
        return materials.satin_iron()


class Clay:
    """Untextured gray review palette. Every finish maps to one clay material."""

    def __init__(self):
        clay = bpy.data.materials.new("Clay")
        clay.use_nodes = True
        shader = clay.node_tree.nodes["Principled BSDF"]
        shader.inputs["Base Color"].default_value = (0.45, 0.45, 0.45, 1)
        shader.inputs["Roughness"].default_value = 0.55
        shader.inputs["Metallic"].default_value = 0.0
        self.black = clay
        self.iron = clay
        self.sand_cast = clay
        self.honed = clay
        self.honed_wire = clay
        self.seam_finishes = (clay, clay, ())
        self.rain_streaked = clay
        self.wear = clay
        self.soot = clay
        self.fire = clay
        self.burnished = clay
        self.gunmetal = clay
        self.satin = clay


def mesh(name, verts, faces, mat, center, bevel=0, edge=None, axis=UP):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = center
    obj.rotation_euler = UP.rotation_difference(Vector(axis).normalized()).to_euler()
    if bevel:
        mod = obj.modifiers.new("Broken edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.harden_normals = True
        if edge:
            data.materials.append(edge)
            mod.material = 1
        obj.modifiers.new("Flat lands", "WEIGHTED_NORMAL")
    return obj


def extrude(name, center, outline, thickness, mat, bevel=0.008, edge=None, axis=FRONT):
    """Extrude a planar outline, centered so a moving part can turn about its pin."""
    n = len(outline)
    verts = [(x, y, z) for z in (-thickness / 2, thickness / 2) for x, y in outline]
    faces = [tuple(reversed(range(n))), tuple(range(n, n * 2))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    return mesh(name, verts, faces, mat, center, bevel, edge, axis)


def box(name, center, size, mat, bevel=0.012, edge=None):
    x, y, z = size
    a, b = x / 2, y / 2
    return extrude(name, center, [(-a, -b), (a, -b), (a, b), (-a, b)], z, mat, bevel, edge, UP)


def bar(name, start, end, width, depth, mat, bevel=0.01, edge=None):
    a, b = Vector(start), Vector(end)
    direction = b - a
    obj = box(name, (a + b) / 2, (width, depth, direction.length), mat, bevel, edge)
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    return obj


def cylinder(name, center, radius, depth, mat, axis=UP, sides=24, bevel=0.008, edge=None):
    circle = [(radius * cos(tau * i / sides), radius * sin(tau * i / sides)) for i in range(sides)]
    return extrude(name, center, circle, depth, mat, bevel, edge, axis)


def rod(name, a, b, radius, mat, edge=None):
    a, b = Vector(a), Vector(b)
    return cylinder(name, (a + b) / 2, radius, (b - a).length, mat, b - a, 16, 0.006, edge)


def band_mesh(sections, closed=True):
    """Join corresponding corners of successive cross sections."""
    n = len(sections[0])
    total = n * len(sections)
    faces = []
    for i in range(len(sections) if closed else len(sections) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, b, (b + n) % total, (a + n) % total))
    if not closed:
        faces.extend([tuple(reversed(range(n))), tuple(range(total - n, total))])
    return [v for section in sections for v in section], faces


def ring(name, center, outer, inner, depth, mat, axis=UP, bevel=0.006, edge=None,
         teeth=0, phase=0.0, taper=1.0):
    """Open bore; optional trapezoidal teeth and conical pitch surface."""
    if teeth:
        samples = [((i + f) * tau / teeth + phase, outer * scale)
                   for i in range(teeth) for f, scale in ((-0.31, 0.90), (-0.17, 1), (0.17, 1), (0.31, 0.90))]
    else:
        samples = [(i * tau / 36, outer) for i in range(36)]
    sections = []
    for angle, r in samples:
        profile = ((inner, -depth / 2), (r, -depth / 2), (r * taper, depth / 2), (inner, depth / 2))
        sections.append([(x * cos(angle), x * sin(angle), z) for x, z in profile])
    return mesh(name, *band_mesh(sections), mat, center, bevel, edge, axis)


def pin(p, center, radius, axis=FRONT):
    center, axis = Vector(center), Vector(axis).normalized()
    cylinder("Washer", center, radius, 0.036, p.black, axis, 14, 0.004)
    cylinder("Forged nut", center + 0.028 * axis, radius * 0.70, 0.05, p.wear, axis, 6, 0.006)


def flywheel(p, center, radius, spokes=5, teeth=0, phase=0.0, *, metal=None):
    """Open-spoked crank wheel in the vertical picture plane."""
    metal = p.iron if metal is None else metal
    center = Vector(center)
    ring("Flywheel web", center, radius, radius * 0.68, 0.12, metal, FRONT,
         0.007, p.wear, teeth, phase)
    ring("Raised rim", center + FRONT * 0.063, radius * 0.83, radius * 0.72, 0.028, p.black, FRONT)
    for i in range(spokes):
        t = phase + tau * i / spokes
        r = Vector((cos(t), 0, sin(t)))
        bar("Cast spoke", center + r * radius * 0.14, center + r * radius * 0.75,
            radius * 0.17, 0.075, metal, 0.008)
    cylinder("Crank boss", center, radius * 0.28, 0.18, p.black, FRONT, edge=metal)
    pin(p, center + FRONT * 0.095, radius * 0.20)
