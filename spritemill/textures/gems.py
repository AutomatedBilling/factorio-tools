"""Faceted gem meshes and painted species shaders for SpriteMill studies."""
from __future__ import annotations

from colorsys import hsv_to_rgb, rgb_to_hsv
from math import cos, pi, sin, tau

import bmesh
import bpy

# Mostly opaque game gems. Facet color comes from a normal-driven ramp.
GEMS = {
    "gem-emerald": {
        "name": "Emerald",
        "dark": (0.005, 0.06, 0.03),
        "mid": (0.01, 0.24, 0.09),
        "light": (0.05, 0.48, 0.20),
        "highlight": (0.18, 0.72, 0.34),
        "roughness": 0.09,
    },
    "gem-ruby": {
        "name": "Ruby",
        "dark": (0.10, 0.005, 0.015),
        "mid": (0.38, 0.02, 0.045),
        "light": (0.68, 0.08, 0.10),
        "highlight": (0.90, 0.28, 0.24),
        "roughness": 0.08,
    },
    "gem-sapphire": {
        "name": "Sapphire",
        "dark": (0.009, 0.005, 0.080),
        "deep": (0.014, 0.009, 0.279),
        "mid": (0.030, 0.021, 0.479),
        "light": (0.065, 0.117, 0.631),
        "chip": (0.117, 0.216, 0.745),
        "highlight": (0.352, 0.434, 0.939),
        "rim": (0.005, 0.004, 0.040),
        "roughness": 0.04,
    },
    "gem-citrine": {
        "name": "Citrine",
        "dark": (0.22, 0.12, 0.015),
        "mid": (0.62, 0.40, 0.03),
        "light": (0.90, 0.68, 0.10),
        "highlight": (0.98, 0.86, 0.32),
        "roughness": 0.10,
    },
    "gem-topaz": {
        "name": "Topaz",
        "dark": (0.22, 0.06, 0.01),
        "mid": (0.68, 0.22, 0.025),
        "light": (0.92, 0.42, 0.07),
        "highlight": (0.98, 0.68, 0.28),
        "roughness": 0.09,
    },
    "gem-amethyst": {
        "name": "Amethyst",
        "dark": (0.06, 0.015, 0.12),
        "mid": (0.20, 0.05, 0.38),
        "light": (0.40, 0.14, 0.68),
        "highlight": (0.62, 0.38, 0.90),
        "roughness": 0.09,
    },
}

# User-tuned sapphire Facet Colors. Other species keep these positions and shift hue.
SAPPHIRE_FACETS = (
    (0.0000, (0.0090, 0.0050, 0.0800)),
    (0.0457, (0.0140, 0.0090, 0.2790)),
    (0.0920, (0.0180, 0.0120, 0.3290)),
    (0.1567, (0.0220, 0.0150, 0.3790)),
    (0.2367, (0.0260, 0.0180, 0.4290)),
    (0.3381, (0.0300, 0.0210, 0.4790)),
    (0.4640, (0.0390, 0.0450, 0.5170)),
    (0.6281, (0.0480, 0.0690, 0.5550)),
    (0.7509, (0.0560, 0.0930, 0.5930)),
    (0.8791, (0.0650, 0.1170, 0.6310)),
    (0.9302, (0.0910, 0.1660, 0.6880)),
    (0.9558, (0.1170, 0.2160, 0.7450)),
    (0.9771, (0.2340, 0.3250, 0.8420)),
    (0.9902, (0.3520, 0.4340, 0.9390)),
)
SAPPHIRE_HUE = 0.670
SPECIES_HUE = {
    "gem-emerald": 0.391,
    "gem-ruby": 0.988,
    "gem-sapphire": 0.670,
    "gem-citrine": 0.105,
    "gem-topaz": 0.050,
    "gem-amethyst": 0.742,
}


def _shift_hue(color, target_hue, source_hue=SAPPHIRE_HUE):
    hue, sat, val = rgb_to_hsv(*color)
    shifted = hsv_to_rgb((hue + (target_hue - source_hue)) % 1.0, sat, val)
    return tuple(round(channel, 4) for channel in shifted)


def facet_stops(key):
    if key == "gem-sapphire":
        return SAPPHIRE_FACETS
    hue = SPECIES_HUE[key]
    return tuple((pos, _shift_hue(color, hue)) for pos, color in SAPPHIRE_FACETS)


def _link_mesh(name, bm, location, rotation_z=0.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler[2] = rotation_z
    for poly in mesh.polygons:
        poly.use_smooth = False
    return obj


def _ring(bm, count, radius, z, offset=0.0):
    verts = []
    for i in range(count):
        angle = offset + tau * i / count
        verts.append(bm.verts.new((radius * cos(angle), radius * sin(angle), z)))
    return verts


def round_brilliant(name, radius=0.28, location=(0.0, 0.0, 0.0), rotation_z=0.0):
    """Eight-fold brilliant with table, stars, bezels, girdle and pavilion."""
    n = 8
    table_r = radius * 0.48
    table_z = radius * 0.58
    star_r = radius * 0.74
    star_z = radius * 0.30
    girdle_r = radius
    girdle_half = radius * 0.045
    pav_r = radius * 0.44
    pav_z = -radius * 0.46
    culet_z = -radius * 0.82

    bm = bmesh.new()
    table = _ring(bm, n, table_r, table_z, offset=0.0)
    stars = _ring(bm, n, star_r, star_z, offset=pi / n)
    girdle_top = _ring(bm, n * 2, girdle_r, girdle_half, offset=0.0)
    girdle_bot = _ring(bm, n * 2, girdle_r, -girdle_half, offset=0.0)
    pav = _ring(bm, n, pav_r, pav_z, offset=pi / n)
    culet = bm.verts.new((0.0, 0.0, culet_z))

    bm.faces.new(table)

    for i in range(n):
        t0 = table[i]
        t1 = table[(i + 1) % n]
        star = stars[i]
        main = girdle_top[2 * i]
        half = girdle_top[2 * i + 1]
        next_main = girdle_top[(2 * i + 2) % (n * 2)]
        prev_star = stars[(i - 1) % n]

        bm.faces.new((t0, t1, star))
        bm.faces.new((t0, star, main))
        bm.faces.new((t0, main, prev_star))
        bm.faces.new((star, main, half))
        bm.faces.new((star, half, next_main))

        bot_main = girdle_bot[2 * i]
        bot_half = girdle_bot[2 * i + 1]
        bot_next = girdle_bot[(2 * i + 2) % (n * 2)]
        top_main = girdle_top[2 * i]
        top_half = girdle_top[2 * i + 1]
        top_next = girdle_top[(2 * i + 2) % (n * 2)]
        bm.faces.new((top_main, top_half, bot_half, bot_main))
        bm.faces.new((top_half, top_next, bot_next, bot_half))

        pav_pt = pav[i]
        bm.faces.new((bot_main, bot_half, pav_pt))
        bm.faces.new((bot_half, bot_next, pav_pt))
        bm.faces.new((pav_pt, pav[(i + 1) % n], culet))
        bm.faces.new((bot_next, pav[(i + 1) % n], pav_pt))

    return _link_mesh(name, bm, location, rotation_z)


def emerald_cut(name, length=0.16, width=0.11, location=(0.0, 0.0, 0.0), rotation_z=0.0):
    """Rectangular step cut with clipped corners."""
    bm = bmesh.new()
    hx, hy = length * 0.5, width * 0.5
    clip = min(hx, hy) * 0.28
    table_z = width * 0.28
    crown_z = width * 0.12
    girdle = width * 0.035
    pav_z = -width * 0.34
    keel_z = -width * 0.52

    def octagon(scale, z):
        x, y = hx * scale, hy * scale
        c = clip * scale
        coords = (
            (x - c, y), (x, y - c), (x, -y + c), (x - c, -y),
            (-x + c, -y), (-x, -y + c), (-x, y - c), (-x + c, y),
        )
        return [bm.verts.new((px, py, z)) for px, py in coords]

    table = octagon(0.62, table_z)
    crown = octagon(0.84, crown_z)
    girdle_top = octagon(1.0, girdle)
    girdle_bot = octagon(1.0, -girdle)
    pav = octagon(0.55, pav_z)
    keel = bm.verts.new((0.0, 0.0, keel_z))
    bm.faces.new(table)
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((table[i], table[j], crown[j], crown[i]))
        bm.faces.new((crown[i], crown[j], girdle_top[j], girdle_top[i]))
        bm.faces.new((girdle_top[i], girdle_top[j], girdle_bot[j], girdle_bot[i]))
        bm.faces.new((girdle_bot[i], girdle_bot[j], pav[j], pav[i]))
        bm.faces.new((pav[i], pav[j], keel))
    return _link_mesh(name, bm, location, rotation_z)


def rough_crystal(name, radius=0.09, location=(0.0, 0.0, 0.0), rotation_z=0.0):
    """Broken hexagonal chunk with uneven faces, closer to a rough sapphire."""
    bm = bmesh.new()
    height = radius * 1.55
    base = _ring(bm, 6, radius, 0.0, offset=pi / 6)
    mid = _ring(bm, 6, radius * 1.08, height * 0.42, offset=pi / 6 + 0.08)
    shoulder = _ring(bm, 6, radius * 0.78, height * 0.78, offset=pi / 6 - 0.05)
    tip = bm.verts.new((radius * 0.12, -radius * 0.08, height))
    for i, vert in enumerate((*base, *mid, *shoulder)):
        vert.co.x *= 0.88 + 0.18 * ((i * 5) % 6) / 5
        vert.co.y *= 0.90 + 0.16 * ((i * 3) % 5) / 4
        vert.co.z += radius * 0.06 * (((i * 7) % 5) / 4 - 0.5)
    bm.faces.new(list(reversed(base)))
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new((base[i], base[j], mid[j], mid[i]))
        bm.faces.new((mid[i], mid[j], shoulder[j], shoulder[i]))
        bm.faces.new((shoulder[i], shoulder[j], tip))
    return _link_mesh(name, bm, location, rotation_z)


def icosphere(name, radius=0.48, subdivisions=3, location=(0.0, 0.0, 0.0), rotation_z=0.0):
    """Geodesic sphere covered in triangular facets."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdivisions, radius=radius)
    return _link_mesh(name, bm, location, rotation_z)


def hex_crystal(name, radius=0.16, height=0.52, location=(0.0, 0.0, 0.0), rotation_z=0.0):
    """Hexagonal prism with a pyramidal termination, beryl and quartz habit."""
    bm = bmesh.new()
    shaft = height * 0.62
    tip_z = height
    base = _ring(bm, 6, radius, 0.0, offset=pi / 6)
    shoulder = _ring(bm, 6, radius * 0.92, shaft, offset=pi / 6)
    tip = bm.verts.new((0.0, 0.0, tip_z))
    bm.faces.new(list(reversed(base)))
    for i in range(6):
        bm.faces.new((base[i], base[(i + 1) % 6], shoulder[(i + 1) % 6], shoulder[i]))
        bm.faces.new((shoulder[i], shoulder[(i + 1) % 6], tip))
    return _link_mesh(name, bm, location, rotation_z)


def clay():
    mat = bpy.data.materials.new("GemClay")
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.42, 0.42, 0.41, 1.0)
    shader.inputs["Roughness"].default_value = 0.55
    return mat


def _color_ramp(nodes, links, fac, stops, interpolation="LINEAR"):
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = interpolation
    elements = ramp.color_ramp.elements
    elements[0].position = stops[0][0]
    elements[0].color = (*stops[0][1], 1.0)
    elements[1].position = stops[-1][0]
    elements[1].color = (*stops[-1][1], 1.0)
    for pos, color in stops[1:-1]:
        element = elements.new(pos)
        element.color = (*color, 1.0)
    links.new(fac, ramp.inputs["Fac"])
    return ramp


def _mix_rgba(nodes, links, fac, a, b):
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    if isinstance(fac, (int, float)):
        mix.inputs["Factor"].default_value = fac
    else:
        links.new(fac, mix.inputs["Factor"])
    if isinstance(a, tuple):
        mix.inputs["A"].default_value = (*a, 1.0)
    else:
        links.new(a, mix.inputs["A"])
    if isinstance(b, tuple):
        mix.inputs["B"].default_value = (*b, 1.0)
    else:
        links.new(b, mix.inputs["B"])
    return mix


def painted_material(key):
    """Painted gem: one flat tone per facet, dark rim, hard glint."""
    spec = GEMS[key]
    stops = facet_stops(key)
    deep = stops[1][1]
    rim = GEMS["gem-sapphire"]["rim"] if key == "gem-sapphire" else _shift_hue(GEMS["gem-sapphire"]["rim"], SPECIES_HUE[key])
    mat = bpy.data.materials.new(spec["name"])
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")

    geometry = nodes.new("ShaderNodeNewGeometry")
    key_dir = nodes.new("ShaderNodeCombineXYZ")
    key_dir.inputs["X"].default_value = -0.66
    key_dir.inputs["Y"].default_value = -0.29
    key_dir.inputs["Z"].default_value = 0.70
    normalize = nodes.new("ShaderNodeVectorMath")
    normalize.operation = "NORMALIZE"
    links.new(key_dir.outputs["Vector"], normalize.inputs[0])
    facing = nodes.new("ShaderNodeVectorMath")
    facing.operation = "DOT_PRODUCT"
    links.new(geometry.outputs["Normal"], facing.inputs[0])
    links.new(normalize.outputs["Vector"], facing.inputs[1])
    mapped = nodes.new("ShaderNodeMapRange")
    mapped.inputs["From Min"].default_value = -0.25
    mapped.inputs["From Max"].default_value = 0.92
    mapped.clamp = True
    links.new(facing.outputs["Value"], mapped.inputs["Value"])

    facets = _color_ramp(nodes, links, mapped.outputs["Result"], stops, interpolation="CONSTANT")
    facets.label = "Facet Colors"
    facets.name = "Facet Colors"

    separate = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geometry.outputs["Normal"], separate.inputs["Vector"])
    pavilion = nodes.new("ShaderNodeMapRange")
    pavilion.inputs["From Min"].default_value = -0.15
    pavilion.inputs["From Max"].default_value = 0.18
    pavilion.clamp = True
    links.new(separate.outputs["Z"], pavilion.inputs["Value"])
    underside = nodes.new("ShaderNodeMath")
    underside.operation = "SUBTRACT"
    underside.inputs[0].default_value = 1.0
    links.new(pavilion.outputs["Result"], underside.inputs[1])
    deepen = nodes.new("ShaderNodeMath")
    deepen.operation = "MULTIPLY"
    deepen.inputs[1].default_value = 0.86
    links.new(underside.outputs["Value"], deepen.inputs[0])
    body = _mix_rgba(nodes, links, deepen.outputs["Value"], facets.outputs["Color"], deep)

    layer = nodes.new("ShaderNodeLayerWeight")
    layer.inputs["Blend"].default_value = 0.28
    rim_mask = _color_ramp(nodes, links, layer.outputs["Facing"], [
        (0.00, (0.0, 0.0, 0.0)),
        (0.50, (0.0, 0.0, 0.0)),
        (0.51, (1.0, 1.0, 1.0)),
    ], interpolation="CONSTANT")
    rim_value = nodes.new("ShaderNodeRGBToBW")
    links.new(rim_mask.outputs["Color"], rim_value.inputs["Color"])
    painted = _mix_rgba(nodes, links, rim_value.outputs["Val"], body.outputs["Result"], rim)

    emit = nodes.new("ShaderNodeEmission")
    emit.label = f"{spec['name']} Color"
    emit.name = f"{spec['name']} Color"
    emit.inputs["Strength"].default_value = 1.0
    links.new(painted.outputs["Result"], emit.inputs["Color"])

    glossy = nodes.new("ShaderNodeBsdfAnisotropic")
    glossy.label = f"{spec['name']} Reflectivity"
    glossy.name = f"{spec['name']} Reflectivity"
    glossy.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    glossy.inputs["Roughness"].default_value = 0.012
    glossy.inputs["Anisotropy"].default_value = 1.0
    fresnel = nodes.new("ShaderNodeFresnel")
    fresnel.inputs["IOR"].default_value = 1.77
    shine = nodes.new("ShaderNodeMath")
    shine.label = "Shine Amount"
    shine.name = "Shine Amount"
    shine.operation = "MULTIPLY"
    shine.inputs[1].default_value = 0.42
    links.new(fresnel.outputs["Fac"], shine.inputs[0])
    mix = nodes.new("ShaderNodeMixShader")
    mix.label = "Color And Shine"
    mix.name = "Color And Shine"
    links.new(shine.outputs["Value"], mix.inputs["Fac"])
    links.new(emit.outputs["Emission"], mix.inputs[1])
    links.new(glossy.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], output.inputs["Surface"])
    return mat


def gem_material(key):
    """Painted gem finish using the shared facet ramp and a species hue."""
    return painted_material(key)


def apply_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
