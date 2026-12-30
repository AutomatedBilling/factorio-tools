"""Material library for Spritemill. Imported by rig.py inside Blender.

Each surface is its own shader. A new tint of the old noise is not a new material.
Add a material here before a building needs it, then render `py -3 make.py swatches`.
"""

from __future__ import annotations

from pathlib import Path

import bpy

MAPS = Path(__file__).resolve().parent / "maps"


def _nodes(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return mat, mat.node_tree.nodes, mat.node_tree.links, mat.node_tree.nodes["Principled BSDF"]


def _abs(nodes, links, socket):
    node = nodes.new("ShaderNodeMath")
    node.operation = "ABSOLUTE"
    links.new(socket, node.inputs[0])
    return node.outputs[0]


def _math(nodes, links, operation, a, b=None, value=None):
    node = nodes.new("ShaderNodeMath")
    node.operation = operation
    if hasattr(a, "links") or hasattr(a, "node"):
        links.new(a, node.inputs[0])
    else:
        node.inputs[0].default_value = a
    if b is not None:
        if hasattr(b, "node"):
            links.new(b, node.inputs[1])
        else:
            node.inputs[1].default_value = b
    elif value is not None:
        node.inputs[1].default_value = value
    return node.outputs[0]


def _surface_geometry(nodes):
    """Mark pattern inputs separately from light, reflection and occlusion."""
    geometry = nodes.new("ShaderNodeNewGeometry")
    geometry["spritemill_surface"] = True
    return geometry


def _world_position(nodes):
    return _surface_geometry(nodes).outputs["Position"]


def moving_surface(material, rest_attribute=None):
    """Sample rigid meshes in object space or deforming meshes at rest coordinates."""
    if not material.use_nodes or not any(n.get("spritemill_surface") for n in material.node_tree.nodes):
        return material
    local = material.copy()
    tree = local.node_tree
    coords = tree.nodes.new("ShaderNodeTexCoord")
    # Object has tile units, unlike Generated (normalized to the bounding box).
    # With no target object, each mesh samples its own frame, including bevels.
    position = coords.outputs["Object"]
    if rest_attribute:
        rest = tree.nodes.new("ShaderNodeAttribute")
        rest.attribute_name = rest_attribute
        position = rest.outputs["Vector"]
    for node in list(tree.nodes):
        if not node.get("spritemill_surface"):
            continue
        for source, target in (("Position", position), ("Normal", coords.outputs["Normal"])):
            for link in list(node.outputs[source].links):
                tree.links.new(target, link.to_socket)
        tree.nodes.remove(node)
    return local


def _plane_vector(nodes, links, separated, axis_a, axis_b):
    combined = nodes.new("ShaderNodeCombineXYZ")
    links.new(separated.outputs[axis_a], combined.inputs["X"])
    links.new(separated.outputs[axis_b], combined.inputs["Y"])
    return combined.outputs["Vector"]


def _load_map(name, non_color=False):
    path = MAPS / name
    if not path.is_file():
        raise FileNotFoundError(f"missing material map: {path}")
    image = bpy.data.images.load(str(path), check_existing=True)
    if non_color:
        image.colorspace_settings.name = "Non-Color"
    return image


def _image_on(nodes, links, image, vector):
    node = nodes.new("ShaderNodeTexImage")
    node.image = image
    node.projection = "FLAT"
    node.extension = "REPEAT"
    node.interpolation = "Linear"
    links.new(vector, node.inputs["Vector"])
    return node


def _triplanar_axes(nodes, links, scale):
    """World or object axes for a photo that has to land on every face."""
    geometry = _surface_geometry(nodes)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (scale, scale, scale)
    links.new(geometry.outputs["Position"], mapping.inputs["Vector"])
    position = nodes.new("ShaderNodeSeparateXYZ")
    normal = nodes.new("ShaderNodeSeparateXYZ")
    links.new(mapping.outputs["Vector"], position.inputs["Vector"])
    links.new(geometry.outputs["Normal"], normal.inputs["Vector"])
    weight_xy = _math(nodes, links, "POWER", _abs(nodes, links, normal.outputs["Z"]), 4.0)
    weight_xz = _math(nodes, links, "POWER", _abs(nodes, links, normal.outputs["Y"]), 4.0)
    weight_yz = _math(nodes, links, "POWER", _abs(nodes, links, normal.outputs["X"]), 4.0)
    weight_sum = _math(
        nodes,
        links,
        "ADD",
        _math(nodes, links, "ADD", weight_xy, weight_xz),
        weight_yz,
    )
    return {
        "position": position,
        "normal": normal,
        "xy": _plane_vector(nodes, links, position, "X", "Y"),
        "xz": _plane_vector(nodes, links, position, "X", "Z"),
        "yz": _plane_vector(nodes, links, position, "Y", "Z"),
        "weight_xy": weight_xy,
        "weight_xz": weight_xz,
        "weight_yz": weight_yz,
        "weight_sum": weight_sum,
    }


def _blend_triplanar_color(nodes, links, sample_xy, sample_xz, sample_yz, axes):
    def scaled(sample, weight):
        node = nodes.new("ShaderNodeMix")
        node.data_type = "RGBA"
        node.blend_type = "MULTIPLY"
        node.inputs["Factor"].default_value = 1.0
        links.new(sample.outputs["Color"], node.inputs["A"])
        weight_color = nodes.new("ShaderNodeCombineXYZ")
        links.new(weight, weight_color.inputs["X"])
        links.new(weight, weight_color.inputs["Y"])
        links.new(weight, weight_color.inputs["Z"])
        links.new(weight_color.outputs["Vector"], node.inputs["B"])
        return node.outputs["Result"]

    added = nodes.new("ShaderNodeMix")
    added.data_type = "RGBA"
    added.blend_type = "ADD"
    added.inputs["Factor"].default_value = 1.0
    links.new(scaled(sample_yz, axes["weight_yz"]), added.inputs["A"])
    links.new(scaled(sample_xz, axes["weight_xz"]), added.inputs["B"])
    total = nodes.new("ShaderNodeMix")
    total.data_type = "RGBA"
    total.blend_type = "ADD"
    total.inputs["Factor"].default_value = 1.0
    links.new(added.outputs["Result"], total.inputs["A"])
    links.new(scaled(sample_xy, axes["weight_xy"]), total.inputs["B"])
    divided = nodes.new("ShaderNodeMix")
    divided.data_type = "RGBA"
    divided.blend_type = "DIVIDE"
    divided.inputs["Factor"].default_value = 1.0
    links.new(total.outputs["Result"], divided.inputs["A"])
    sum_color = nodes.new("ShaderNodeCombineXYZ")
    links.new(axes["weight_sum"], sum_color.inputs["X"])
    links.new(axes["weight_sum"], sum_color.inputs["Y"])
    links.new(axes["weight_sum"], sum_color.inputs["Z"])
    links.new(sum_color.outputs["Vector"], divided.inputs["B"])
    return divided.outputs["Result"]


def triplanar_map(nodes, links, name, scale, non_color=False, axes=None):
    """Sample a photo on XY, XZ and YZ so the sides do not streak."""
    axes = axes or _triplanar_axes(nodes, links, scale)
    image = _load_map(name, non_color=non_color)
    sample_xy = _image_on(nodes, links, image, axes["xy"])
    sample_xz = _image_on(nodes, links, image, axes["xz"])
    sample_yz = _image_on(nodes, links, image, axes["yz"])
    return _blend_triplanar_color(nodes, links, sample_xy, sample_xz, sample_yz, axes), axes


def _decode_normal(nodes, links, color):
    decoded = nodes.new("ShaderNodeVectorMath")
    decoded.operation = "MULTIPLY_ADD"
    links.new(color, decoded.inputs[0])
    decoded.inputs[1].default_value = (2.0, 2.0, 2.0)
    decoded.inputs[2].default_value = (-1.0, -1.0, -1.0)
    return decoded.outputs["Vector"]


def _sign(nodes, links, socket):
    node = nodes.new("ShaderNodeMath")
    node.operation = "SIGN"
    links.new(socket, node.inputs[0])
    return node.outputs[0]


def _world_normal_from_sample(nodes, links, sample, plane, face_normal):
    """Turn a tangent-space photo normal into a world normal for one projection."""
    decoded = nodes.new("ShaderNodeSeparateXYZ")
    links.new(_decode_normal(nodes, links, sample.outputs["Color"]), decoded.inputs["Vector"])
    outward = _math(nodes, links, "MULTIPLY", decoded.outputs["Z"], _sign(nodes, links, face_normal))
    combined = nodes.new("ShaderNodeCombineXYZ")
    if plane == "xy":
        links.new(decoded.outputs["X"], combined.inputs["X"])
        links.new(decoded.outputs["Y"], combined.inputs["Y"])
        links.new(outward, combined.inputs["Z"])
    elif plane == "xz":
        links.new(decoded.outputs["X"], combined.inputs["X"])
        links.new(outward, combined.inputs["Y"])
        links.new(decoded.outputs["Y"], combined.inputs["Z"])
    else:
        links.new(outward, combined.inputs["X"])
        links.new(decoded.outputs["X"], combined.inputs["Y"])
        links.new(decoded.outputs["Y"], combined.inputs["Z"])
    return combined.outputs["Vector"]


def _scale_vector(nodes, links, vector, weight):
    weight_color = nodes.new("ShaderNodeCombineXYZ")
    links.new(weight, weight_color.inputs["X"])
    links.new(weight, weight_color.inputs["Y"])
    links.new(weight, weight_color.inputs["Z"])
    scaled = nodes.new("ShaderNodeVectorMath")
    scaled.operation = "MULTIPLY"
    links.new(vector, scaled.inputs[0])
    links.new(weight_color.outputs["Vector"], scaled.inputs[1])
    return scaled.outputs["Vector"]


def triplanar_normal(nodes, links, name, scale, axes=None):
    """Looked-up OpenGL normal map, projected onto every face."""
    axes = axes or _triplanar_axes(nodes, links, scale)
    image = _load_map(name, non_color=True)
    sample_xy = _image_on(nodes, links, image, axes["xy"])
    sample_xz = _image_on(nodes, links, image, axes["xz"])
    sample_yz = _image_on(nodes, links, image, axes["yz"])
    world_xy = _world_normal_from_sample(nodes, links, sample_xy, "xy", axes["normal"].outputs["Z"])
    world_xz = _world_normal_from_sample(nodes, links, sample_xz, "xz", axes["normal"].outputs["Y"])
    world_yz = _world_normal_from_sample(nodes, links, sample_yz, "yz", axes["normal"].outputs["X"])
    added = nodes.new("ShaderNodeVectorMath")
    added.operation = "ADD"
    links.new(_scale_vector(nodes, links, world_yz, axes["weight_yz"]), added.inputs[0])
    links.new(_scale_vector(nodes, links, world_xz, axes["weight_xz"]), added.inputs[1])
    total = nodes.new("ShaderNodeVectorMath")
    total.operation = "ADD"
    links.new(added.outputs["Vector"], total.inputs[0])
    links.new(_scale_vector(nodes, links, world_xy, axes["weight_xy"]), total.inputs[1])
    divided = nodes.new("ShaderNodeVectorMath")
    divided.operation = "DIVIDE"
    links.new(total.outputs["Vector"], divided.inputs[0])
    sum_vector = nodes.new("ShaderNodeCombineXYZ")
    links.new(axes["weight_sum"], sum_vector.inputs["X"])
    links.new(axes["weight_sum"], sum_vector.inputs["Y"])
    links.new(axes["weight_sum"], sum_vector.inputs["Z"])
    links.new(sum_vector.outputs["Vector"], divided.inputs[1])
    normalized = nodes.new("ShaderNodeVectorMath")
    normalized.operation = "NORMALIZE"
    links.new(divided.outputs["Vector"], normalized.inputs[0])
    return normalized.outputs["Vector"], axes


def _multiply_ao(nodes, links, color, ao, factor):
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = factor
    links.new(color, mix.inputs["A"])
    links.new(ao, mix.inputs["B"])
    return mix.outputs["Result"]


def _grade(nodes, links, color, saturation, value):
    hsv = nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = saturation
    hsv.inputs["Value"].default_value = value
    links.new(color, hsv.inputs["Color"])
    return hsv.outputs["Color"]


def _sky_metal(nodes, links, bsdf, strength):
    """The sprite world has no environment map. Keep a sky band on steel."""
    reflection = nodes.new("ShaderNodeTexCoord").outputs["Reflection"]
    direction = nodes.new("ShaderNodeSeparateXYZ")
    links.new(reflection, direction.inputs["Vector"])
    height = _math(nodes, links, "MULTIPLY_ADD", direction.outputs["Z"], 0.5)
    height.node.inputs[2].default_value = 0.5
    sky = nodes.new("ShaderNodeValToRGB")
    links.new(height, sky.inputs["Fac"])
    ramp = sky.color_ramp
    ramp.elements[0].color = (0.10, 0.10, 0.11, 1)
    ramp.elements[1].color = (0.62, 0.66, 0.70, 1)
    links.new(sky.outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength


def _pbr_surface(
    name,
    prefix,
    scale,
    *,
    metallic=0.0,
    ao_factor=0.4,
    saturation=1.0,
    value=1.0,
    sky=0.0,
    use_metal_map=True,
):
    """Triplanar maps on every face, including the looked-up normal."""
    mat, nodes, links, bsdf = _nodes(name)
    color, axes = triplanar_map(nodes, links, f"{prefix}_diff_1k.jpg", scale)
    rough, _ = triplanar_map(nodes, links, f"{prefix}_rough_1k.jpg", scale, non_color=True, axes=axes)
    if (MAPS / f"{prefix}_ao_1k.jpg").is_file():
        ao, _ = triplanar_map(nodes, links, f"{prefix}_ao_1k.jpg", scale, non_color=True, axes=axes)
        color = _multiply_ao(nodes, links, color, ao, ao_factor)
    if saturation != 1.0 or value != 1.0:
        color = _grade(nodes, links, color, saturation, value)
    if use_metal_map and (MAPS / f"{prefix}_metal_1k.jpg").is_file():
        metal, _ = triplanar_map(nodes, links, f"{prefix}_metal_1k.jpg", scale, non_color=True, axes=axes)
        links.new(metal, bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = metallic
    normal, _ = triplanar_normal(nodes, links, f"{prefix}_nor_gl_1k.jpg", scale, axes=axes)
    links.new(color, bsdf.inputs["Base Color"])
    links.new(rough, bsdf.inputs["Roughness"])
    links.new(normal, bsdf.inputs["Normal"])
    if sky:
        _sky_metal(nodes, links, bsdf, sky)
    return mat


def fired_brick(name="FiredBrick"):
    return _pbr_surface(name, "red_brick", scale=0.92, metallic=0.0, ao_factor=0.45)


def rough_stone(name="RoughStone"):
    mat, nodes, links, bsdf = _nodes(name)
    position = _world_position(nodes)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 10.0
    noise.inputs["Roughness"].default_value = 0.65
    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.inputs["Scale"].default_value = 5.0
    links.new(position, noise.inputs["Vector"])
    links.new(position, voronoi.inputs["Vector"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.45
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.22, 0.20, 0.16, 1.0)
    ramp.color_ramp.elements[1].color = (0.48, 0.42, 0.32, 1.0)
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.7
    bump.inputs["Distance"].default_value = 0.04
    links.new(noise.outputs["Fac"], mix.inputs["A"])
    links.new(voronoi.outputs["Distance"], mix.inputs["B"])
    links.new(mix.outputs["Result"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(voronoi.outputs["Distance"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.9
    return mat


def _metal(name, color, roughness, bump_strength=0.0):
    mat, nodes, links, bsdf = _nodes(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = roughness
    if bump_strength:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 18.0
        noise.inputs["Detail"].default_value = 4.0
        links.new(_world_position(nodes), noise.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def bare_steel(name="BareSteel"):
    return _metal(name, (0.55, 0.56, 0.54), 0.28, bump_strength=0.08)


def steel_plate(name="SteelPlate"):
    """Quiet mill plate. Review beside steel_plate_seams before locking the library."""
    return _pbr_surface(name, "mill_plate", scale=0.48, metallic=0.62, sky=0.16, use_metal_map=False)


def steel_plate_seams(name="SteelPlateSeams"):
    """Mill plate with photographic panel seams, not a Brick Texture joint grid."""
    return _pbr_surface(
        name,
        "metal_plate_02",
        scale=0.52,
        metallic=0.85,
        ao_factor=0.22,
        saturation=0.32,
        value=1.62,
        sky=0.18,
    )


def pipe_metal(name="PipeMetal"):
    return _metal(name, (0.28, 0.29, 0.28), 0.34, bump_strength=0.12)


def raised_copper():
    """Sheet copper beaten over a form, with dull oxide between rubbed patches."""
    mat, nodes, links, bsdf = _nodes("Raised copper")
    position = _world_position(nodes)

    # Overlapping shallow tool marks break up the reflection, not the pigment.
    blows = nodes.new("ShaderNodeTexVoronoi")
    blows.feature = "SMOOTH_F1"
    blows.inputs["Scale"].default_value = 9.0
    blows.inputs["Smoothness"].default_value = 0.38
    links.new(position, blows.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.32
    bump.inputs["Distance"].default_value = 0.012
    links.new(blows.outputs["Distance"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # Broad red-brown tarnish is rougher and less reflective than fresh copper.
    rub = nodes.new("ShaderNodeTexNoise")
    rub.inputs["Scale"].default_value = 4.0
    rub.inputs["Detail"].default_value = 3.0
    links.new(position, rub.inputs["Vector"])
    tone = nodes.new("ShaderNodeValToRGB")
    ramp = tone.color_ramp
    ramp.elements[0].position = 0.26
    ramp.elements[0].color = (0.23, 0.054, 0.025, 1)
    ramp.elements[1].position = 0.74
    ramp.elements[1].color = (0.93, 0.44, 0.22, 1)
    ramp.elements.new(0.52).color = (0.68, 0.205, 0.081, 1)
    links.new(rub.outputs["Fac"], tone.inputs["Fac"])
    links.new(tone.outputs["Color"], bsdf.inputs["Base Color"])
    gloss = _math(nodes, links, "MULTIPLY_ADD", rub.outputs["Fac"], -0.54)
    gloss.node.inputs[2].default_value = 0.71
    links.new(gloss, bsdf.inputs["Roughness"])
    links.new(rub.outputs["Fac"], bsdf.inputs["Metallic"])
    return mat


def rust(name="Rust"):
    mat, nodes, links, bsdf = _nodes(name)
    position = _world_position(nodes)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 16.0
    noise.inputs["Detail"].default_value = 12.0
    noise.inputs["Roughness"].default_value = 0.62
    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.inputs["Scale"].default_value = 11.0
    links.new(position, noise.inputs["Vector"])
    links.new(position, voronoi.inputs["Vector"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.55
    links.new(noise.outputs["Fac"], mix.inputs["A"])
    links.new(voronoi.outputs["Distance"], mix.inputs["B"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.16, 0.07, 0.04, 1.0)
    ramp.color_ramp.elements[1].position = 0.58
    ramp.color_ramp.elements[1].color = (0.46, 0.18, 0.07, 1.0)
    flake = ramp.color_ramp.elements.new(0.82)
    flake.color = (0.58, 0.30, 0.12, 1.0)
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.65
    bump.inputs["Distance"].default_value = 0.02
    links.new(mix.outputs["Result"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(voronoi.outputs["Distance"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.18
    bsdf.inputs["Roughness"].default_value = 0.86
    return mat


def soot(name="Soot"):
    mat, nodes, links, bsdf = _nodes(name)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 11.0
    noise.inputs["Detail"].default_value = 6.0
    links.new(_world_position(nodes), noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.02, 0.018, 0.016, 1.0)
    ramp.color_ramp.elements[1].color = (0.08, 0.07, 0.06, 1.0)
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def _iron(name, surface, low, high, roughness, metal, relief):
    """World-space relief and color with a broad sky band on turned surfaces."""
    mat, nodes, links, bsdf = _nodes(name)
    world = _world_position(nodes)
    if surface == "hammer":
        # Broad, irregular shallow dents with brighter shoulders.
        flats = nodes.new("ShaderNodeTexVoronoi")
        flats.inputs["Scale"].default_value = 6.5
        flats.inputs["Randomness"].default_value = 0.82
        links.new(world, flats.inputs["Vector"])
        pattern = flats.outputs["Distance"]
        # The hammer strikes shape the normal, not a polka-dot pigment.
        mottling = nodes.new("ShaderNodeTexNoise")
        mottling.inputs["Scale"].default_value = 6.0
        mottling.inputs["Detail"].default_value = 4.0
        links.new(world, mottling.inputs["Vector"])
    else:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 8.5
        noise.inputs["Detail"].default_value = 5
        noise.inputs["Roughness"].default_value = 0.73
        if surface == "wear":
            # Fine directional scuffing on contact faces.
            streak = nodes.new("ShaderNodeVectorMath")
            streak.operation = "MULTIPLY"
            links.new(world, streak.inputs[0])
            streak.inputs[1].default_value = (0.6, 1.2, 9.0)
            world = streak.outputs[0]
        links.new(world, noise.inputs["Vector"])
        pattern = noise.outputs["Fac"]

    ramp = nodes.new("ShaderNodeValToRGB")
    links.new(mottling.outputs["Fac"] if surface == "hammer" else pattern, ramp.inputs["Fac"])
    for stop, pos, color in zip(ramp.color_ramp.elements, (0.31, 0.68), (low, high)):
        stop.position = pos
        stop.color = (*color, 1)
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.48
    bump.inputs["Distance"].default_value = relief
    links.new(pattern, bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = roughness

    # The transparent rig has no environment map. Make the sky reflection
    # follow the surface normal, keeping a highlight on curved working edges.
    reflection = nodes.new("ShaderNodeTexCoord").outputs["Reflection"]
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = (-0.40, -0.16, 0.90)
    links.new(reflection, dot.inputs[0])
    sky = _math(nodes, links, "MAXIMUM", dot.outputs["Value"], 0)
    band = _math(nodes, links, "POWER", sky, 5.0)
    links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    links.new(_math(nodes, links, "MULTIPLY", band, metal), bsdf.inputs["Emission Strength"])

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.22
    ao.samples = 8
    links.new(ramp.outputs["Color"], ao.inputs["Color"])
    links.new(ao.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def forge_scale():
    return _iron("Black scale", "scale", (0.016, 0.014, 0.021), (0.115, 0.105, 0.112), 0.63, 0.34, 0.015)


def hammered_iron():
    return _iron("Hammer flats", "hammer", (0.135, 0.093, 0.067), (0.415, 0.353, 0.286), 0.47, 0.47, 0.018)


def worn_iron():
    return _iron("Worn iron", "wear", (0.41, 0.42, 0.44), (0.86, 0.87, 0.89), 0.27, 0.47, 0.001)


def scuffed_gunmetal():
    return _scuffed_iron("Scuffed gunmetal", (0.031, 0.038, 0.048), (0.099, 0.121, 0.14),
                         (0.28, 0.30, 0.305), metallic=0.56, roughness=0.79)


def satin_iron():
    return _scuffed_iron("Satin iron", (0.115, 0.119, 0.124), (0.325, 0.342, 0.35),
                         (0.59, 0.61, 0.615), metallic=0.49, roughness=0.69)


def _scuffed_iron(name, low, mid, high, *, metallic, roughness):
    """Oxide broken by fine lengthwise rub marks, without a polished sky band."""
    mat, nodes, links, bsdf = _nodes(name)
    position = _world_position(nodes)
    oxide = nodes.new("ShaderNodeTexNoise")
    oxide.inputs["Scale"].default_value = 14
    oxide.inputs["Detail"].default_value = 3
    links.new(position, oxide.inputs["Vector"])
    # For a spring these coordinates are on the straight wire, before winding.
    grain = nodes.new("ShaderNodeVectorMath")
    grain.operation = "MULTIPLY"
    grain.inputs[1].default_value = (96, 96, 9)
    links.new(position, grain.inputs[0])
    marks = nodes.new("ShaderNodeTexNoise")
    marks.inputs["Scale"].default_value = 1
    marks.inputs["Detail"].default_value = 2
    links.new(grain.outputs[0], marks.inputs["Vector"])
    wear = _math(nodes, links, "ADD", _math(nodes, links, "MULTIPLY", oxide.outputs["Fac"], 0.42),
                 _math(nodes, links, "MULTIPLY", marks.outputs["Fac"], 0.58))
    tone = nodes.new("ShaderNodeValToRGB")
    ramp = tone.color_ramp
    ramp.elements[0].position = 0.31
    ramp.elements[0].color = (*low, 1)
    ramp.elements[1].position = 0.71
    ramp.elements[1].color = (*high, 1)
    ramp.elements.new(0.56).color = (*mid, 1)
    links.new(wear, tone.inputs["Fac"])
    links.new(tone.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = metallic
    scuffs = _math(nodes, links, "MULTIPLY_ADD", wear, -0.34)
    scuffs.node.inputs[2].default_value = roughness
    links.new(scuffs, bsdf.inputs["Roughness"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.24
    bump.inputs["Distance"].default_value = 0.002
    links.new(marks.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def burnished_iron():
    """Sliding rods: fine axial polish and a reflected horizon on the round face."""
    mat, nodes, links, bsdf = _nodes("Burnished iron")
    bsdf.inputs["Metallic"].default_value = 0.84

    # ironwork cylinders are extruded along local Z. The bush wipes along that
    # axis, changing gloss rather than carving dark rings across the shaft.
    grain = nodes.new("ShaderNodeVectorMath")
    grain.operation = "MULTIPLY"
    grain.inputs[1].default_value = (62, 62, 5)
    links.new(_world_position(nodes), grain.inputs[0])
    polish = nodes.new("ShaderNodeTexNoise")
    polish.inputs["Scale"].default_value = 1
    polish.inputs["Detail"].default_value = 2
    links.new(grain.outputs[0], polish.inputs["Vector"])
    gloss = polish.outputs["Fac"]
    iron = nodes.new("ShaderNodeValToRGB")
    iron.color_ramp.elements[0].color = (0.12, 0.12, 0.13, 1)
    iron.color_ramp.elements[1].color = (0.41, 0.43, 0.45, 1)
    links.new(gloss, iron.inputs["Fac"])
    links.new(iron.outputs["Color"], bsdf.inputs["Base Color"])
    roughness = _math(nodes, links, "MULTIPLY_ADD", gloss, -0.22)
    roughness.node.inputs[2].default_value = 0.40
    links.new(roughness, bsdf.inputs["Roughness"])

    # The transparent rig has no environment map. Reflect a warm floor, a
    # dark horizon and a strip of sky; only the polish travels with the rod.
    reflection = nodes.new("ShaderNodeTexCoord").outputs["Reflection"]
    direction = nodes.new("ShaderNodeSeparateXYZ")
    links.new(reflection, direction.inputs["Vector"])
    height = _math(nodes, links, "MULTIPLY_ADD", direction.outputs["Z"], 0.5)
    height.node.inputs[2].default_value = 0.5
    sky = nodes.new("ShaderNodeValToRGB")
    links.new(height, sky.inputs["Fac"])
    ramp = sky.color_ramp
    ramp.elements[0].color = (0.11, 0.093, 0.076, 1)
    ramp.elements.new(0.46).color = (0.012, 0.014, 0.018, 1)
    ramp.elements.new(0.59).color = (0.035, 0.041, 0.054, 1)
    ramp.elements.new(0.77).color = (0.62, 0.68, 0.74, 1)
    ramp.elements.new(0.88).color = (0.21, 0.24, 0.27, 1)
    ramp.elements[-1].color = (0.095, 0.106, 0.12, 1)
    links.new(sky.outputs["Color"], bsdf.inputs["Emission Color"])
    strength = _math(nodes, links, "MULTIPLY_ADD", gloss, 1.65)
    strength.node.inputs[2].default_value = 0.16
    links.new(strength, bsdf.inputs["Emission Strength"])
    return mat


def scoured_iron():
    """Directional scoring through a bed of dark fines, aligned with the slide."""
    mat, nodes, links, bsdf = _nodes("Scoured iron")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value[2] = -0.32
    links.new(_world_position(nodes), mapping.inputs["Vector"])
    stretch = nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (46, 6, 7)
    links.new(mapping.outputs["Vector"], stretch.inputs[0])
    grooves = nodes.new("ShaderNodeTexNoise")
    grooves.inputs["Scale"].default_value = 1
    grooves.inputs["Detail"].default_value = 4
    links.new(stretch.outputs[0], grooves.inputs["Vector"])
    tone = nodes.new("ShaderNodeValToRGB")
    ramp = tone.color_ramp
    ramp.elements[0].color = (0.014, 0.012, 0.013, 1)
    ramp.elements[0].position = 0.29
    ramp.elements[1].color = (0.35, 0.34, 0.33, 1)
    ramp.elements[1].position = 0.72
    ramp.elements.new(0.49).color = (0.105, 0.084, 0.073, 1)
    links.new(grooves.outputs["Fac"], tone.inputs["Fac"])
    links.new(tone.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.48
    bsdf.inputs["Roughness"].default_value = 0.56
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = 0.005
    bump.inputs["Strength"].default_value = 0.42
    links.new(grooves.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def galvanized_steel(key):
    """Approved zinc finishes, sampled in local tile coordinates."""
    from textures.studies.galvanized import zinc
    return zinc(key)


def rain_streaked_mottled_galvanized_steel():
    from textures.weathered_steel import rain_streaked_mottled_zinc
    return rain_streaked_mottled_zinc()


def rain_streaked_steel():
    """Approved W3 for upright, stationary steel exposed to weather."""
    from textures.weathered_steel import weathered
    return weathered("w3")


def honed_steel():
    """Approved S3 crosshatched steel, sampled in each part's local space."""
    from textures.machined_steel import steel
    return steel("s3")


def sand_cast_iron(*, grain_scale=115.9000015258789):
    """Approved warm grey casting. Higher grain scales give finer mould texture."""
    return cast_iron(
        sand_contrast=0.13899081945419312, grain_scale=grain_scale,
        sand_color=(0.09033675491809845, 0.07999999821186066, 0.07999999821186066),
        sand_metallic=0.6356102228164673, sand_roughness=0.5772174000740051,
        sand_bump=0.2117275446653366,
    )


def weathered_iron(*, exposed=False):
    """A porous oxide skin over sand casting, with deeper deposits in recesses."""
    mat = sand_cast_iron(grain_scale=76)
    mat.name = "Field iron" if exposed else "Sheltered iron"
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    pos = _world_position(nodes)
    ao = next(n for n in nodes if n.type == "AMBIENT_OCCLUSION").outputs["AO"]

    def op(kind, a, b):
        return _math(nodes, links, kind, a, b)

    def grain(scale, detail):
        noise = nodes.new("ShaderNodeTexNoise")
        links.new(pos, noise.inputs["Vector"])
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = detail
        noise.inputs["Roughness"].default_value = .66
        return noise.outputs["Fac"]

    def ramp(source, stops):
        node = nodes.new("ShaderNodeValToRGB")
        r = node.color_ramp
        r.elements.remove(r.elements[1])
        for i,(at,rgb) in enumerate(stops):
            e = r.elements.new(at) if i else r.elements[0]
            e.position, e.color = at, (*rgb,1)
        links.new(source,node.inputs[0])
        return node.outputs[0]

    fine = grain(44,2)
    field = op("ADD",op("MULTIPLY",grain(3.3,5),.72),op("MULTIPLY",grain(16,3),.28))
    field = op("ADD",field,op("MULTIPLY",op("SUBTRACT",1,ao),.115))
    cut = .50 if exposed else .555
    crust = ramp(field,[(cut-.035,(0,)*3),(cut+.022,(1,)*3)])
    oxide = ramp(fine,[(.28,(.062,.017,.007)),(.49,(.205,.054,.015)),(.7,(.39,.145,.042))])
    oxide = _multiply_ao(nodes,links,oxide,ao,.85)
    mix = nodes.new("ShaderNodeMixRGB")
    links.new(crust,mix.inputs[0])
    links.new(shader.inputs["Base Color"].links[0].from_socket,mix.inputs[1])
    links.new(oxide,mix.inputs[2])
    links.new(mix.outputs[0],shader.inputs["Base Color"])
    links.new(op("SUBTRACT",.68,op("MULTIPLY",crust,.62)),shader.inputs["Metallic"])
    links.new(op("ADD",shader.inputs["Roughness"].links[0].from_socket,
                 op("MULTIPLY",crust,.27)),shader.inputs["Roughness"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .48
    bump.inputs["Distance"].default_value = .012
    links.new(shader.inputs["Normal"].links[0].from_socket,bump.inputs["Normal"])
    links.new(op("MULTIPLY",crust,fine),bump.inputs["Height"])
    links.new(bump.outputs[0],shader.inputs["Normal"])
    return mat


def polished_edge_wear(base=None, *, axis="Y", low=(-.34, 42), high=None, scale=19, breakup=5,
                       lip=None):
    """Ends use (start, inverse width). Optional lip=(axis, start, slope) limits a corner."""
    if base is None:
        base = moving_surface(sand_cast_iron())
    if axis not in ("X","Y","Z") or (low is None and high is None):
        raise ValueError("Choose a local axis and at least one wear gradient")
    metal = base.copy()
    metal.name = "Polished edge wear"
    nodes,links = metal.node_tree.nodes,metal.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords,split.inputs[0])
    position = split.outputs[axis]
    noise = nodes.new("ShaderNodeTexNoise")
    links.new(coords,noise.inputs["Vector"])
    noise.inputs["Scale"].default_value = scale
    def op(kind,a,b):
        return _math(nodes,links,kind,a,b)
    gradients = []
    if high is not None:
        gradients.append(op("MULTIPLY",op("SUBTRACT",position,high[0]),high[1]))
    if low is not None:
        gradients.append(op("MULTIPLY",op("SUBTRACT",low[0],position),low[1]))
    end = op("MAXIMUM",*gradients) if len(gradients)==2 else gradients[0]
    if lip is not None:
        direction, start, slope = lip
        edge = op("MULTIPLY",op("SUBTRACT",split.outputs[direction],start),slope)
        end = op("MINIMUM",end,edge)
    mask = op("ADD",end,op("MULTIPLY",op("SUBTRACT",noise.outputs["Fac"],.5),breakup))
    blend = nodes.new("ShaderNodeMixShader")
    links.new(mask,blend.inputs[0])
    surface = next(n for n in nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output).inputs["Surface"]
    links.new(surface.links[0].from_socket,blend.inputs[1])
    clean = nodes.new("ShaderNodeBsdfPrincipled")
    clean.inputs["Base Color"].default_value = (.46,.43,.39,1)
    clean.inputs["Metallic"].default_value = .78
    clean.inputs["Roughness"].default_value = .36
    _sky_metal(nodes,links,clean,.22)
    links.new(clean.outputs[0],blend.inputs[2])
    links.new(blend.outputs[0],surface)
    return metal


def wood_size(key):
    return .75 if key == "wood-oak" else 1.0


def wood_contrast(mat, key):
    if key == "wood-oak":
        tree = mat.node_tree
        base = tree.nodes.get("Principled BSDF").inputs["Base Color"]
        mix = tree.nodes.new("ShaderNodeMixRGB")
        mix.inputs[0].default_value = .25
        # Mean linear RGB of the original oak albedo. Keep relief unchanged.
        mix.inputs[2].default_value = (.110963, .055392, .027834, 1)
        tree.links.new(base.links[0].from_socket, mix.inputs[1])
        tree.links.new(mix.outputs[0], base)
    return mat


def wood(key):
    mat = _pbr_surface(key, key, scale=.74 / wood_size(key), use_metal_map=False)
    return wood_contrast(mat, key)


def stone(key, *, value=1.0):
    """Use the Mint's approved world scale on both construction stones."""
    scale = 2.4 if key in ("stone-limestone", "stone-basalt") else .8
    return _pbr_surface(key, key, scale=scale, value=value, use_metal_map=False)


BRONZE = {
    "bronze-fresh": {"scale": 0.62, "sky": 0.22},
    "bronze-weathered": {"scale": 0.58 / 1.8, "sky": 0.08},
    "bronze-patina": {"scale": 0.54, "sky": 0.0},
}


def bronze(key):
    """Hammered bronze maps on every face. Fresh metal keeps a warm sky band."""
    settings = BRONZE[key]
    mat = _pbr_surface(key, key, scale=settings["scale"], sky=settings["sky"], use_metal_map=True)
    if settings["sky"]:
        shader = mat.node_tree.nodes["Principled BSDF"]
        ramp = shader.inputs["Emission Color"].links[0].from_node.color_ramp
        if key == "bronze-fresh":
            ramp.elements[0].color = (0.14, 0.08, 0.03, 1)
            ramp.elements[1].color = (0.82, 0.72, 0.50, 1)
        else:
            ramp.elements[0].color = (0.06, 0.04, 0.03, 1)
            ramp.elements[1].color = (0.38, 0.30, 0.20, 1)
    return mat


def locomotive_enamel(yellow=False):
    """Two pigments under the same lacquer, with slight orange peel in the coat."""
    mat, nodes, links, shader = _nodes("CoachYellow" if yellow else "BoilerRed")
    pigment = (.95, .54, .025) if yellow else (.52, .026, .019)
    shader.inputs["Base Color"].default_value = (*pigment, 1)
    shader.inputs["Roughness"].default_value = .31
    shader.inputs["Coat Weight"].default_value = .65
    shader.inputs["Coat Roughness"].default_value = .18
    grain = nodes.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 85
    grain.inputs["Detail"].default_value = 2
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], grain.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .12
    bump.inputs["Distance"].default_value = .001
    links.new(grain.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], shader.inputs["Coat Normal"])
    return mat


def polished_gold():
    mat, nodes, links, shader = _nodes("PolishedGold")
    shader.inputs["Base Color"].default_value = (.96, .62, .19, 1)
    shader.inputs["Metallic"].default_value = 1
    shader.inputs["Roughness"].default_value = .19
    # Warm reflected bands stand in for the missing environment in the sprite rig.
    _sky_metal(nodes, links, shader, .65)
    ramp = shader.inputs["Emission Color"].links[0].from_node.color_ramp
    ramp.elements[0].color = (.12, .045, .008, 1)
    ramp.elements.new(.42).color = (.55, .28, .05, 1)
    ramp.elements.new(.5).color = (.09, .036, .005, 1)
    ramp.elements.new(.68).color = (1, .78, .33, 1)
    ramp.elements[-1].color = (.62, .36, .08, 1)
    return mat


def modeling_clay(key):
    """Box project the kneaded surface at the same scale on every part."""
    mat = bpy.data.materials.new(key)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bs = nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = .61
    coords = nodes.new("ShaderNodeTexCoord")
    image = nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(MAPS / f"{key}.png"), check_existing=True)
    image.projection = "BOX"
    image.projection_blend = .35
    scale = nodes.new("ShaderNodeVectorMath")
    scale.operation = "SCALE"
    scale.inputs["Scale"].default_value = 1 / 1.5
    links.new(coords.outputs["Object"], scale.inputs[0])
    links.new(scale.outputs[0], image.inputs["Vector"])
    links.new(image.outputs["Color"], bs.inputs["Base Color"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .16 * .7
    knead = nodes.new("ShaderNodeTexNoise")
    knead.inputs["Scale"].default_value = 6
    knead.inputs["Detail"].default_value = 1
    links.new(scale.outputs[0], knead.inputs["Vector"])
    broad = nodes.new("ShaderNodeBump")
    broad.inputs["Distance"].default_value = .026
    broad.inputs["Strength"].default_value = .7
    links.new(knead.outputs["Fac"], broad.inputs["Height"])
    links.new(broad.outputs["Normal"], bump.inputs["Normal"])
    # The darker map has less linear luminance contrast after sRGB conversion.
    bump.inputs["Distance"].default_value = .058 if key == "clay-ivory" else .15
    links.new(image.outputs["Color"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return mat


BUILDERS = {
    "clay-ivory": lambda: modeling_clay("clay-ivory"),
    "clay-cocoa": lambda: modeling_clay("clay-cocoa"),
    "boiler-red": locomotive_enamel,
    "coach-yellow": lambda: locomotive_enamel(yellow=True),
    "polished-gold": polished_gold,
    "bronze-fresh": lambda: bronze("bronze-fresh"),
    "bronze-weathered": lambda: bronze("bronze-weathered"),
    "bronze-patina": lambda: bronze("bronze-patina"),
} | {
    key: (lambda key=key: stone(key))
    for key in ("stone-ashlar", "stone-sandstone", "stone-limestone",
                "stone-slate", "stone-granite", "stone-marble", "stone-basalt")
} | {
    "wood-maple": lambda: wood("wood-maple"),
    "wood-birch": lambda: wood("wood-birch"),
    "wood-pine": lambda: wood("wood-pine"),
    "wood-walnut": lambda: wood("wood-walnut"),
    "wood-burl": lambda: wood("wood-burl"),
    "wood-oak": lambda: wood("wood-oak"),
    "wood-cherry": lambda: wood("wood-cherry"),
    "wood-mahogany": lambda: wood("wood-mahogany"),
    "wood-padauk": lambda: wood("wood-padauk"),
    "fired-brick": fired_brick,
    "rough-stone": rough_stone,
    "bare-steel": bare_steel,
    "steel-plate": steel_plate,
    "steel-plate-seams": steel_plate_seams,
    "pipe-metal": pipe_metal,
    "rust": rust,
    "soot": soot,
    "forge-scale": forge_scale,
    "hammered-iron": hammered_iron,
    "worn-iron": worn_iron,
    "scoured-iron": scoured_iron,
    "burnished-iron": burnished_iron,
    "scuffed-gunmetal": scuffed_gunmetal,
    "satin-iron": satin_iron,
    "raised-copper": raised_copper,
    "sand-cast-iron": sand_cast_iron,
    "polished-edge-wear": lambda: polished_edge_wear(lip=("Z",.06,45)),
    "iron-sheltered": weathered_iron,
    "iron-field": lambda: weathered_iron(exposed=True),
    "honed-steel": honed_steel,
    "rain-streaked-steel": rain_streaked_steel,
    "shiny-galvanized": lambda: galvanized_steel("shiny-galvanized"),
    "spangled-galvanized": lambda: galvanized_steel("spangled-galvanized"),
    "mottled-galvanized": lambda: galvanized_steel("mottled-galvanized"),
    "rain-mottled-galvanized": rain_streaked_mottled_galvanized_steel,
}


def build_swatches():
    """A plate and a round test piece per finish, in rows of five."""
    print("swatch order:", ", ".join(BUILDERS))
    for index, (key, build) in enumerate(BUILDERS.items()):
        mat = build()
        row, col = divmod(index, 5)
        x, y = (col - 2) * 1.84, 0.70 - row * 2.8
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x - 0.34, y, 0.45))
        obj = bpy.context.object
        obj.name = key
        obj.scale = (0.9, 0.55, 0.9)
        bpy.ops.object.transform_apply(scale=True)
        bevel = obj.modifiers.new("Bevel", "BEVEL")
        bevel.width = 0.03
        bevel.segments = 2
        obj.data.materials.append(mat)
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.32, depth=0.90, location=(x + 0.49, y, 0.45))
        rod = bpy.context.object
        rod.data.materials.append(mat)
        bevel = rod.modifiers.new("Turned rim", "BEVEL")
        bevel.width = 0.025
        bevel.segments = 2


def cast_iron(finish="sand", *, sand_contrast=1.0, fine_grain=False,
              sand_response="original", grain_scale=None, sand_color=None,
              sand_metallic=.46, sand_roughness=.605, sand_bump=.45):
    """Aged castings in tile units. Use moving_surface for rigid moving parts."""
    if finish not in ("sand", "oxide", "oil"):
        raise ValueError(f"Unknown cast iron finish: {finish}")
    mat, nodes, links, bsdf = _nodes("Cast iron / " + finish)
    pos = _world_position(nodes)

    def noise(scale, detail):
        n = nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = 0.66
        links.new(pos, n.inputs["Vector"])
        return n.outputs["Fac"]

    def op(kind, a, b):
        return _math(nodes, links, kind, a, b)

    def ramp(source, stops):
        n = nodes.new("ShaderNodeValToRGB")
        links.new(source, n.inputs[0])
        r = n.color_ramp
        r.elements.remove(r.elements[1])
        for i, (at, rgb) in enumerate(stops):
            e = r.elements.new(at) if i else r.elements[0]
            e.position = at
            e.color = (*rgb, 1)
        return n.outputs[0]

    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.105
    ao.samples = 8
    open_face = ao.outputs["AO"]
    if sand_response not in ("original", "matte", "soft", "rubbed"):
        raise ValueError(f"Unknown sand response: {sand_response}")
    scale = grain_scale if grain_scale is not None else (128 if fine_grain else 86)
    grain = noise(scale if finish == "sand" else 86, 2)
    bloom = noise(4.8, 4)
    islands = noise(17, 3)
    field = op("ADD", op("MULTIPLY", bloom, .68), op("MULTIPLY", islands, .32))
    if finish == "sand":
        # Sand mould impressions and sparse pinholes in a grey casting.
        pits = nodes.new("ShaderNodeTexVoronoi")
        links.new(pos, pits.inputs["Vector"])
        pits.inputs["Scale"].default_value = 39
        holes = op("MAXIMUM", 0, op("SUBTRACT", .23, pits.outputs["Distance"]))
        height = op("SUBTRACT", grain, op("MULTIPLY", holes, 3))
        field = op("SUBTRACT", field, op("MULTIPLY", holes, .85))
        stops = [(.32, (.039,.034,.031)), (.46, (.107,.102,.094)),
                 (.55, (.19,.20,.207)), (.68, (.28,.294,.31))]
        rough = op("ADD", sand_roughness - .195, op("MULTIPLY", grain, .39))
        rough.node.use_clamp = True
        # Compress the linear RGB ramp around the typical casting colour.
        # Leave the pit geometry and roughness independent of colour contrast.
        if sand_contrast != 1 or sand_color is not None:
            center = (.141, .143, .142)
            stops = [(at, tuple(c + sand_contrast * (v - m)
                                for v, m, c in zip(rgb, center, sand_color or center)))
                     for at, rgb in stops]
        metal, distance = sand_metallic, (.007 if fine_grain else .006)
        if sand_response != "original":
            # Brighter conductor reflectance with less diffuse scattering.
            metal = .85
            stops = [(at, tuple(v * 2.15 for v in rgb)) for at, rgb in stops]
            rough = op("ADD", .30, op("MULTIPLY", grain, .32))
            if sand_response == "rubbed":
                # Smooth the peaks while retaining roughness in the pits.
                rough = op("SUBTRACT", .54, op("MULTIPLY", height, .38))
    elif finish == "oxide":
        # Fractured dark skin with ochre undercut edges and recessed oxide.
        mask = ramp(field, [(.415,(1,)*3), (.47,(0,)*3)])
        height = op("SUBTRACT", op("MULTIPLY", grain, .54), mask)
        stops = [(.32,(.065,.026,.013)), (.419,(.29,.114,.038)),
                 (.45,(.145,.068,.033)), (.47,(.045,.042,.043)),
                 (.53,(.128,.139,.149)), (.64,(.24,.25,.25))]
        rough = op("ADD", .45, op("MULTIPLY", mask, .41))
        metal = op("SUBTRACT", .58, op("MULTIPLY", mask, .54))
        distance = .005
    else:
        # Oil collects at contacts, leaving uneven islands of rubbed metal.
        field = op("MULTIPLY", field, open_face)
        film = ramp(field, [(.4,(1,)*3), (.535,(0,)*3)])
        stops = [(.22,(.012,.009,.007)), (.415,(.048,.038,.026)),
                 (.475,(.075,.083,.094)), (.56,(.19,.214,.232)), (.65,(.34,.35,.35))]
        links.new(film, bsdf.inputs["Coat Weight"])
        bsdf.inputs["Coat Roughness"].default_value = .21
        rough = op("SUBTRACT", .54, op("MULTIPLY", field, .43))
        metal, distance = .62, .0025
        height = op("ADD", islands, op("MULTIPLY", grain, .45))

    color = _multiply_ao(nodes, links, ramp(field, stops), open_face, .75)
    links.new(color, bsdf.inputs["Base Color"])
    links.new(rough, bsdf.inputs["Roughness"])
    if isinstance(metal, float):
        bsdf.inputs["Metallic"].default_value = metal
    else:
        links.new(metal, bsdf.inputs["Metallic"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = sand_bump if finish == "sand" else .45
    bump.inputs["Distance"].default_value = distance
    links.new(height, bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if finish != "sand" or sand_response in ("original", "matte"):
        _sky_metal(nodes, links, bsdf, .047)
    else:
        # Approximate a broad window in the sprite rig without an external HDRI.
        # Reflect the view about the perturbed surface so grain breaks up the light.
        geo = nodes.new("ShaderNodeNewGeometry")
        reflect = nodes.new("ShaderNodeVectorMath")
        reflect.operation = "REFLECT"
        links.new(geo.outputs["Incoming"], reflect.inputs[0])
        links.new(bump.outputs["Normal"], reflect.inputs[1])

        def window(direction, power):
            dot = nodes.new("ShaderNodeVectorMath")
            dot.operation = "DOT_PRODUCT"
            links.new(reflect.outputs[0], dot.inputs[0])
            # Blender Incoming points from the surface toward the camera.
            dot.inputs[1].default_value = tuple(-v for v in direction)
            return op("POWER", op("MAXIMUM", dot.outputs["Value"], 0), power)

        rubbed = sand_response == "rubbed"
        key = window((-.63, -.54, -.557), 20 if rubbed else 7)
        fill = window((.495, .715, .49), 12 if rubbed else 5)
        light = op("ADD", op("MULTIPLY", key, .24 if rubbed else .105),
                   op("MULTIPLY", fill, .15 if rubbed else .075))
        strength = op("MULTIPLY", open_face, op("ADD", .013, light))
        bsdf.inputs["Emission Color"].default_value = (.88, .94, 1, 1)
        links.new(strength, bsdf.inputs["Emission Strength"])
    return mat


def seam_layer(mat):
    """W2 contact mask over an existing stationary finish, after its base shading inputs."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    for group in list(n):
        if group.type == "GROUP":
            n, l = group.node_tree.nodes, group.node_tree.links
            break
    bs = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    def op(code, a, b):
        return _math(n, l, code, a, b)
    def noise(scale):
        tex = n.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 4
        l.new(_world_position(n), tex.inputs[0])
        return tex.outputs[0]
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.samples = 16
    ao.inputs["Distance"].default_value = .135
    recess = op("SUBTRACT", 1, ao.outputs["AO"])
    contact = op("ADD", op("MULTIPLY", recess, 1.55), op("MULTIPLY", noise(6), .49))
    field = op("ADD", contact, op("MULTIPLY", noise(65), .28))
    ramp = n.new("ShaderNodeMapRange")
    ramp.interpolation_type = "SMOOTHSTEP"
    l.new(field, ramp.inputs[0])
    ramp.inputs[1].default_value = .28
    ramp.inputs[2].default_value = .86
    strength = n.new("ShaderNodeValue")
    strength.outputs[0].default_value = 1.0
    strength.label = "Seam oxidation"
    mask = op("MULTIPLY", ramp.outputs[0], strength.outputs[0])
    color = bs.inputs["Base Color"]
    mix = n.new("ShaderNodeMixRGB")
    l.new(mask, mix.inputs[0])
    l.new(color.links[0].from_socket, mix.inputs[1])
    mix.inputs[2].default_value = (.094,.042,.021,1)
    l.new(mix.outputs[0], color)
    for name, code, amount in (("Metallic","SUBTRACT",.44), ("Roughness","ADD",.22)):
        socket = bs.inputs[name]
        base = socket.links[0].from_socket if socket.is_linked else socket.default_value
        l.new(op(code,base,op("MULTIPLY",mask,amount)),socket)
    return strength.outputs[0], ramp.inputs[1], ramp.inputs[2]


def ground_oxidation(mat, feet):
    """Apply Ground Oxidation to a fresh stationary shader with ground at world Z zero."""
    feet = tuple(feet)
    if not feet:
        raise ValueError("Ground Oxidation needs at least one ground contact")
    strength, low, high = seam_layer(mat)
    low.default_value, high.default_value = .09, .58
    tree = strength.id_data
    nodes, links = tree.nodes, tree.links
    pos = _world_position(nodes)
    def op(code, a, b):
        return _math(nodes, links, code, a, b)

    # Distance from the nearest foot limits the spread between anchors.
    nearest = 10
    for foot in feet:
        dist = nodes.new("ShaderNodeVectorMath")
        dist.operation = "DISTANCE"
        links.new(pos, dist.inputs[0])
        dist.inputs[1].default_value = foot.matrix_world.translation
        nearest = op("MINIMUM", nearest, dist.outputs["Value"])
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(pos, split.inputs[0])
    field = op("ADD", split.outputs["Z"], op("MULTIPLY", nearest, .48))
    for scale, amount in [(5, .62), (38, .24)]:
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 4
        links.new(pos, noise.inputs[0])
        field = op("ADD", field, op("MULTIPLY", op("SUBTRACT", noise.outputs["Fac"], .5), amount))
    fade = nodes.new("ShaderNodeMapRange")
    fade.interpolation_type = "SMOOTHSTEP"
    links.new(field, fade.inputs[0])
    fade.inputs[1].default_value = .34
    fade.inputs[2].default_value = .69
    fade.inputs[3].default_value = 1
    fade.inputs[4].default_value = 0
    links.new(fade.outputs[0], strength.links[0].to_socket)
    return mat


def honed_wire():
    """Feed deforming spring coordinates into S3 without changing the rigid shader."""
    mat = honed_steel()
    mat.name = "Honed spring wire"
    group = next(n for n in mat.node_tree.nodes if n.type == "GROUP")
    tree = group.node_tree
    tree.interface.new_socket(name="Wire rest", in_out="INPUT", socket_type="NodeSocketVector")
    inputs = next(n for n in tree.nodes if n.type == "GROUP_INPUT")
    coords = next(n for n in tree.nodes if n.type == "TEX_COORD")
    for wire in list(coords.outputs["Object"].links):
        tree.links.new(inputs.outputs["Wire rest"], wire.to_socket)
    attr = mat.node_tree.nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "wire_rest"
    mat.node_tree.links.new(attr.outputs["Vector"], group.inputs["Wire rest"])
    return mat
