"""Material library for Spritemill. Imported by rig.py inside Blender.

Each surface is its own shader. A new tint of the old noise is not a new material.
Add a material here before a building needs it, then render `py -3 make.py swatches`.
"""

from __future__ import annotations

import bpy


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


def triplanar_brick(
    nodes,
    links,
    scale,
    color1,
    color2,
    mortar,
    mortar_size,
    brick_width,
    row_height,
    offset=0.5,
):
    """Brick pattern on every face. A top-only projection streaks down the sides."""
    geometry = _surface_geometry(nodes)
    position = nodes.new("ShaderNodeSeparateXYZ")
    normal = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geometry.outputs["Position"], position.inputs["Vector"])
    links.new(geometry.outputs["Normal"], normal.inputs["Vector"])

    def brick_on(vector):
        brick = nodes.new("ShaderNodeTexBrick")
        brick.inputs["Color1"].default_value = (*color1, 1.0)
        brick.inputs["Color2"].default_value = (*color2, 1.0)
        brick.inputs["Mortar"].default_value = (*mortar, 1.0)
        brick.inputs["Scale"].default_value = scale
        brick.inputs["Mortar Size"].default_value = mortar_size
        brick.inputs["Brick Width"].default_value = brick_width
        brick.inputs["Row Height"].default_value = row_height
        brick.offset = offset
        links.new(vector, brick.inputs["Vector"])
        return brick

    sample_xy = brick_on(_plane_vector(nodes, links, position, "X", "Y"))
    sample_xz = brick_on(_plane_vector(nodes, links, position, "X", "Z"))
    sample_yz = brick_on(_plane_vector(nodes, links, position, "Y", "Z"))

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

    def blend(output_name):
        def scaled(sample, weight):
            node = nodes.new("ShaderNodeMix")
            node.data_type = "RGBA"
            node.blend_type = "MULTIPLY"
            node.inputs["Factor"].default_value = 1.0
            links.new(sample.outputs[output_name], node.inputs["A"])
            # Mix RGBA multiply needs a color. Drive the second color from the weight.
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
        links.new(scaled(sample_yz, weight_yz), added.inputs["A"])
        links.new(scaled(sample_xz, weight_xz), added.inputs["B"])
        total = nodes.new("ShaderNodeMix")
        total.data_type = "RGBA"
        total.blend_type = "ADD"
        total.inputs["Factor"].default_value = 1.0
        links.new(added.outputs["Result"], total.inputs["A"])
        links.new(scaled(sample_xy, weight_xy), total.inputs["B"])
        divided = nodes.new("ShaderNodeMix")
        divided.data_type = "RGBA"
        divided.blend_type = "DIVIDE"
        divided.inputs["Factor"].default_value = 1.0
        links.new(total.outputs["Result"], divided.inputs["A"])
        sum_color = nodes.new("ShaderNodeCombineXYZ")
        links.new(weight_sum, sum_color.inputs["X"])
        links.new(weight_sum, sum_color.inputs["Y"])
        links.new(weight_sum, sum_color.inputs["Z"])
        links.new(sum_color.outputs["Vector"], divided.inputs["B"])
        return divided.outputs["Result"]

    return blend("Color"), blend("Fac")


def fired_brick(name="FiredBrick"):
    mat, nodes, links, bsdf = _nodes(name)
    color, mortar_fac = triplanar_brick(
        nodes,
        links,
        scale=3.4,
        color1=(0.52, 0.24, 0.14),
        color2=(0.38, 0.16, 0.10),
        mortar=(0.18, 0.14, 0.11),
        mortar_size=0.06,
        brick_width=0.5,
        row_height=0.25,
    )
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    bump.inputs["Distance"].default_value = 0.015
    links.new(color, bsdf.inputs["Base Color"])
    links.new(mortar_fac, bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.82
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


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
    mat, nodes, links, bsdf = _nodes(name)
    color, seam = triplanar_brick(
        nodes,
        links,
        scale=1.35,
        color1=(0.50, 0.51, 0.49),
        color2=(0.43, 0.44, 0.42),
        mortar=(0.18, 0.18, 0.17),
        mortar_size=0.018,
        brick_width=1.0,
        row_height=0.72,
        offset=0.0,
    )
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    links.new(color, bsdf.inputs["Base Color"])
    links.new(seam, bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.82
    bsdf.inputs["Roughness"].default_value = 0.38
    return mat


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


BUILDERS = {
    "fired-brick": fired_brick,
    "rough-stone": rough_stone,
    "bare-steel": bare_steel,
    "steel-plate": steel_plate,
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
