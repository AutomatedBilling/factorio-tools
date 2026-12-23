"""Five stone-furnace attempts. Imported by rig.py inside Blender.

Each attempt is a different construction. None of them is a stack of flat boxes.
Stones carry a noise color and a bump, so a face is not one fill.
"""

from __future__ import annotations

import math

import bpy

TINTS = (
    (0.64, 0.50, 0.30),
    (0.50, 0.40, 0.24),
    (0.40, 0.32, 0.20),
    (0.30, 0.24, 0.16),
    (0.58, 0.42, 0.20),
    (0.36, 0.30, 0.22),
    (0.68, 0.54, 0.32),
    (0.22, 0.16, 0.11),
)


def hash01(index, salt):
    value = (index * 1103515245 + salt * 12345) & 0x7FFFFFFF
    return (value % 10000) / 10000.0


def shade(rgb, factor):
    return tuple(max(0.0, min(1.0, channel * factor)) for channel in rgb)


def _active(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    return obj


def stone_material(name, tint, seed):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.84
    bsdf.inputs["Metallic"].default_value = 0.0
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22

    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = (seed * 1.7, seed * 0.37, seed * 2.2)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.55
    noise.inputs["Distortion"].default_value = 0.35
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (*shade(tint, 0.38), 1.0)
    ramp.color_ramp.elements[1].position = 0.62
    ramp.color_ramp.elements[1].color = (*shade(tint, 0.9), 1.0)
    highlight = ramp.color_ramp.elements.new(0.86)
    highlight.color = (*shade(tint, 1.18), 1.0)
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.55
    bump.inputs["Distance"].default_value = 0.025

    links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def flat_material(name, color, roughness=0.9, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = 0.0
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def make_palette(prefix):
    stones = [stone_material(f"{prefix}Stone{i}", tint, seed=i + 1) for i, tint in enumerate(TINTS)]
    soot = flat_material(f"{prefix}Soot", (0.05, 0.045, 0.04), roughness=0.95)
    glow = flat_material(
        f"{prefix}Glow",
        (0.55, 0.16, 0.04),
        roughness=0.4,
        emission=(1.0, 0.32, 0.05),
        emission_strength=2.2,
    )
    return stones, soot, glow


def smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True
    return obj


def add_cut_stone(name, size, location, rotation_z, mat, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location, rotation=(0.0, 0.0, rotation_z))
    obj = _active(bpy.context.object)
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = min(bevel, min(size) * 0.28)
        mod.segments = 2
        mod.limit_method = "ANGLE"
    obj.data.materials.append(mat)
    return obj


def add_rock(name, location, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=12,
        ring_count=8,
        radius=1.0,
        location=location,
    )
    obj = _active(bpy.context.object)
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    obj.data.materials.append(mat)
    return smooth(obj)


def add_cylinder(name, radius, depth, location, rotation, mat, vertices=20):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=depth,
        location=location,
        rotation=rotation,
    )
    obj = _active(bpy.context.object)
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def add_cone(name, radius1, radius2, depth, location, mat, vertices=28):
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices,
        radius1=radius1,
        radius2=radius2,
        depth=depth,
        location=location,
    )
    obj = _active(bpy.context.object)
    obj.name = name
    obj.data.materials.append(mat)
    return smooth(obj)


def add_torus(name, major, minor, location, rotation, mat, major_segments=28, minor_segments=8):
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major,
        minor_radius=minor,
        major_segments=major_segments,
        minor_segments=minor_segments,
        location=location,
        rotation=rotation,
    )
    obj = _active(bpy.context.object)
    obj.name = name
    obj.data.materials.append(mat)
    return smooth(obj)


def displace(obj, name, scale, strength):
    tex = bpy.data.textures.new(name, "CLOUDS")
    tex.noise_scale = scale
    tex.noise_depth = 2
    mod = obj.modifiers.new("Lump", "DISPLACE")
    mod.texture = tex
    mod.strength = strength
    mod.mid_level = 0.5
    return obj


def add_fire_light(location, energy=36.0):
    data = bpy.data.lights.new("FireLight", "POINT")
    data.energy = energy
    data.color = (1.0, 0.42, 0.12)
    data.shadow_soft_size = 0.08
    lamp = bpy.data.objects.new("FireLight", data)
    lamp.location = location
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


def add_fire_mouth(prefix, y, z, soot, glow, radius=0.18, kind="inset"):
    """Fire set back inside the wall. The rim is thin, so it is not a ring stuck on the front."""
    facing = (math.pi / 2.0, 0.0, 0.0)
    if kind == "round":
        add_torus(
            f"{prefix}MouthRim",
            major=radius,
            minor=radius * 0.16,
            location=(0.0, y, z),
            rotation=facing,
            mat=soot,
            minor_segments=6,
        )
        add_cylinder(
            f"{prefix}MouthGlow",
            radius * 0.78,
            0.04,
            (0.0, y + 0.06, z),
            facing,
            glow,
            vertices=20,
        )
        add_cylinder(
            f"{prefix}MouthBack",
            radius * 0.95,
            0.05,
            (0.0, y + 0.12, z),
            facing,
            soot,
            vertices=16,
        )
    else:
        width = radius * 2.1
        height = radius * 2.4
        add_cut_stone(
            f"{prefix}MouthGlow",
            (width * 0.72, 0.04, height * 0.62),
            (0.0, y + 0.05, z),
            0.0,
            glow,
            bevel=0.01,
        )
        add_cut_stone(
            f"{prefix}MouthBack",
            (width * 0.95, 0.06, height * 0.9),
            (0.0, y + 0.11, z),
            0.0,
            soot,
            bevel=0.01,
        )
        add_cut_stone(
            f"{prefix}Lintel",
            (width * 1.15, 0.1, 0.08),
            (0.0, y - 0.02, z + height * 0.48),
            0.0,
            soot,
            bevel=0.015,
        )
        add_cut_stone(
            f"{prefix}Sill",
            (width * 1.05, 0.1, 0.07),
            (0.0, y - 0.02, z - height * 0.42),
            0.0,
            soot,
            bevel=0.012,
        )
    add_fire_light((0.0, y + 0.02, z))


def add_brick_chimney(prefix, location, stones, soot, courses=3):
    """A square brick shaft with a dark opening. Not a ring of spheres."""
    x, y, z = location
    for course in range(courses):
        cz = z + course * 0.18
        half = 0.16
        height = 0.18
        add_cut_stone(
            f"{prefix}ChF{course}",
            (0.32, 0.1, height),
            (x, y - half, cz),
            0.0,
            stones[course % len(stones)],
            bevel=0.015,
        )
        add_cut_stone(
            f"{prefix}ChB{course}",
            (0.32, 0.1, height),
            (x, y + half, cz),
            0.0,
            stones[(course + 1) % len(stones)],
            bevel=0.015,
        )
        add_cut_stone(
            f"{prefix}ChL{course}",
            (0.1, 0.32, height),
            (x - half, y, cz),
            0.0,
            stones[(course + 2) % len(stones)],
            bevel=0.015,
        )
        add_cut_stone(
            f"{prefix}ChR{course}",
            (0.1, 0.32, height),
            (x + half, y, cz),
            0.0,
            stones[(course + 4) % len(stones)],
            bevel=0.015,
        )
    add_cylinder(
        f"{prefix}ChHole",
        0.07,
        0.08,
        (x, y, z + courses * 0.18),
        (0.0, 0.0, 0.0),
        soot,
        vertices=12,
    )


def build_kiln():
    """Tapered masonry. Two brick shells, so a joint shows another brick. A brick chimney."""
    stones, soot, glow = make_palette("Kiln")
    levels = (
        (0.18, 0.90, 0.78, 0.32, True),
        (0.50, 0.78, 0.66, 0.30, True),
        (0.80, 0.64, 0.54, 0.28, False),
        (1.08, 0.50, 0.42, 0.26, False),
        (1.32, 0.36, 0.30, 0.24, False),
    )
    index = 0
    for z, hx, hy, height, open_mouth in levels:
        x = -hx + 0.14
        while x <= hx - 0.1:
            if open_mouth and abs(x) < 0.22:
                x += 0.24
                continue
            rot = (hash01(index, 2) - 0.5) * 0.06
            sx = 0.30
            sy = 0.22
            sz = height * 0.98
            add_cut_stone(
                f"KilnS{index}",
                (sx, sy, sz),
                (x, -hy, z),
                rot,
                stones[index % len(stones)],
                bevel=0.02,
            )
            add_cut_stone(
                f"KilnSi{index}",
                (sx, sy, sz * 0.96),
                (x + 0.12, -hy + 0.16, z),
                rot,
                stones[(index + 2) % len(stones)],
                bevel=0.02,
            )
            add_cut_stone(
                f"KilnN{index}",
                (sx, sy, sz * 0.96),
                (x, hy, z),
                -rot,
                stones[(index + 3) % len(stones)],
                bevel=0.02,
            )
            add_cut_stone(
                f"KilnNi{index}",
                (sx, sy, sz * 0.94),
                (x + 0.12, hy - 0.16, z),
                -rot,
                stones[(index + 5) % len(stones)],
                bevel=0.02,
            )
            index += 1
            x += 0.22
        y = -hy + 0.2
        while y <= hy - 0.14:
            for side, x_pos, inward in ((-1, -hx, 0.16), (1, hx, -0.16)):
                add_cut_stone(
                    f"KilnE{index}",
                    (0.22, 0.28, height * 0.98),
                    (x_pos, y, z),
                    0.0,
                    stones[(index + side) % len(stones)],
                    bevel=0.02,
                )
                add_cut_stone(
                    f"KilnEi{index}",
                    (0.22, 0.28, height * 0.94),
                    (x_pos + inward, y + 0.12, z),
                    0.0,
                    stones[(index + 4) % len(stones)],
                    bevel=0.02,
                )
                index += 1
            y += 0.22
    add_fire_mouth("Kiln", y=-0.86, z=0.38, soot=soot, glow=glow, radius=0.18)
    add_brick_chimney("Kiln", (0.0, 0.08, 1.52), stones, soot)


def build_dome():
    """Round beehive kiln. A lumpy cone, not a stack of courses."""
    stones, soot, glow = make_palette("Dome")
    add_torus(
        "DomePlinth",
        major=0.72,
        minor=0.1,
        location=(0.0, 0.02, 0.1),
        rotation=(0.0, 0.0, 0.0),
        mat=stones[3],
        major_segments=36,
    )
    body = add_cone("DomeBody", 0.78, 0.2, 1.28, (0.0, 0.02, 0.78), stones[0], vertices=40)
    displace(body, "DomeLump", 0.28, 0.045)
    # Two set courses of cut blocks, evenly spaced, big enough to read as structure.
    for band, (z, radius, count, size) in enumerate(
        (
            (0.48, 0.66, 8, (0.32, 0.16, 0.18)),
            (0.86, 0.42, 6, (0.26, 0.14, 0.14)),
        )
    ):
        for i in range(count):
            ang = i / count * math.tau + band * 0.35
            x = math.cos(ang) * radius
            y = math.sin(ang) * radius * 0.9
            if band == 0 and y < -0.12 and abs(x) < 0.3:
                continue
            add_cut_stone(
                f"DomeBand{band}_{i}",
                size,
                (x, y, z),
                ang + math.pi / 2.0,
                stones[(i + band * 3) % len(stones)],
                bevel=0.02,
            )
    add_cut_stone(
        "DomeLintel",
        (0.52, 0.16, 0.12),
        (0.0, -0.74, 0.58),
        0.0,
        stones[1],
        bevel=0.02,
    )
    add_fire_mouth("Dome", y=-0.84, z=0.34, soot=soot, glow=glow, radius=0.16)
    add_cylinder("DomeStack", 0.16, 0.32, (0.02, 0.08, 1.5), (0.0, 0.0, 0.0), stones[2], vertices=12)
    add_cylinder("DomeHole", 0.08, 0.08, (0.02, 0.08, 1.66), (0.0, 0.0, 0.0), soot, vertices=12)


def build_cairn():
    """A pile of rounded rocks that narrows toward a flue."""
    stones, soot, glow = make_palette("Cairn")
    add_cone("CairnCore", 0.5, 0.12, 1.05, (0.0, 0.02, 0.58), soot, vertices=12)
    layers = (
        (0.2, 0.62, 8, (0.24, 0.2, 0.16)),
        (0.4, 0.5, 7, (0.2, 0.17, 0.15)),
        (0.6, 0.38, 6, (0.17, 0.15, 0.13)),
        (0.78, 0.26, 5, (0.14, 0.12, 0.11)),
        (0.96, 0.14, 3, (0.12, 0.1, 0.1)),
    )
    index = 0
    for layer, (z, radius, count, scale) in enumerate(layers):
        for i in range(count):
            ang = (i / count) * math.tau + layer * 0.55
            x = math.cos(ang) * radius
            y = math.sin(ang) * radius * 0.9
            if layer < 2 and y < -radius * 0.45 and abs(x) < 0.28:
                continue
            jitter = 0.85 + hash01(index, 4) * 0.35
            add_rock(
                f"Cairn{index}",
                (x, y + 0.02, z + (hash01(index, 6) - 0.5) * 0.04),
                tuple(axis * jitter for axis in scale),
                stones[index % len(stones)],
            )
            index += 1
    add_rock("CairnLintel", (0.0, -0.5, 0.5), (0.28, 0.12, 0.1), stones[1])
    add_fire_mouth("Cairn", y=-0.62, z=0.3, soot=soot, glow=glow, radius=0.16)
    add_brick_chimney("Cairn", (0.0, 0.06, 1.16), stones, soot, courses=2)


def build_arch():
    """A tapering stone pile whose mouth is a real semicircular arch."""
    stones, soot, glow = make_palette("Arch")
    add_cone("ArchCore", 0.58, 0.16, 1.1, (0.0, 0.04, 0.6), soot, vertices=16)
    courses = (
        (0.18, 0.78, 0.6, 0.15),
        (0.42, 0.6, 0.46, 0.13),
        (0.64, 0.44, 0.34, 0.12),
        (0.86, 0.3, 0.24, 0.11),
    )
    index = 0
    for z, hx, hy, radius in courses:
        x = -hx
        while x <= hx:
            if z < 0.5 and abs(x) < 0.3:
                x += radius * 1.7
                continue
            add_rock(
                f"ArchFront{index}",
                (x, -hy, z),
                (radius, radius * 0.75, radius * 0.85),
                stones[index % len(stones)],
            )
            add_rock(
                f"ArchBack{index}",
                (x * 0.9, hy, z),
                (radius * 0.9, radius * 0.7, radius * 0.8),
                stones[(index + 2) % len(stones)],
            )
            index += 1
            x += radius * 2.3
        y = -hy + radius
        while y <= hy - radius:
            add_rock(
                f"ArchLeft{index}",
                (-hx, y, z),
                (radius * 0.85, radius * 0.7, radius * 0.8),
                stones[(index + 1) % len(stones)],
            )
            add_rock(
                f"ArchRight{index}",
                (hx, y, z),
                (radius * 0.85, radius * 0.7, radius * 0.8),
                stones[(index + 4) % len(stones)],
            )
            index += 1
            y += radius * 2.2
    arch_r = 0.36
    for i in range(7):
        ang = math.pi * i / 6.0
        add_rock(
            f"Voussoir{i}",
            (math.cos(ang) * arch_r, -0.86, math.sin(ang) * arch_r + 0.18),
            (0.12, 0.16, 0.11),
            stones[(i + 3) % len(stones)],
        )
    add_fire_mouth("Arch", y=-0.74, z=0.32, soot=soot, glow=glow, radius=0.16)
    add_brick_chimney("Arch", (0.02, 0.1, 1.14), stones, soot, courses=2)


def build_hearth():
    """Tapering courses of separate bricks. Each brick is a block laid on the curve."""
    stones, soot, glow = make_palette("Hearth")
    courses = (
        (0.16, 0.78, 12, 0.18),
        (0.36, 0.68, 11, 0.18),
        (0.56, 0.56, 10, 0.17),
        (0.74, 0.44, 8, 0.16),
        (0.92, 0.34, 7, 0.16),
        (1.08, 0.24, 6, 0.14),
    )
    index = 0
    for course, (z, radius, count, height) in enumerate(courses):
        arc = (2.0 * math.pi * radius) / count
        length = arc * 1.08
        for i in range(count):
            ang = (i / count) * math.tau + (0.5 / count) * math.tau * (course % 2)
            x = math.cos(ang) * radius
            y = math.sin(ang) * radius * 0.92
            mouth_gap = course < 2 and y < -0.28 and abs(x) < 0.24
            if mouth_gap:
                index += 1
                continue
            add_cut_stone(
                f"Hearth{index}",
                (length, 0.16, height),
                (x, y + 0.02, z),
                ang + math.pi / 2.0,
                stones[(index + course) % len(stones)],
                bevel=0.018,
            )
            inner = radius - 0.14
            inner_arc = (2.0 * math.pi * inner) / count
            add_cut_stone(
                f"HearthIn{index}",
                (inner_arc * 1.05, 0.14, height * 0.94),
                (math.cos(ang) * inner, math.sin(ang) * inner * 0.92 + 0.02, z),
                ang + math.pi / 2.0,
                stones[(index + 3) % len(stones)],
                bevel=0.016,
            )
            index += 1
    add_fire_mouth("Hearth", y=-0.86, z=0.32, soot=soot, glow=glow, radius=0.16)
    add_brick_chimney("Hearth", (0.0, 0.04, 1.22), stones, soot, courses=2)


BUILDERS = {
    "kiln": build_kiln,
    "dome": build_dome,
    "cairn": build_cairn,
    "arch": build_arch,
    "hearth": build_hearth,
}


def build_attempt(name):
    BUILDERS[name]()
