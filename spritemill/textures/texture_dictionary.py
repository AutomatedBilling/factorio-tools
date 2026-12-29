"""Render Spritemill texture-dictionary examples inside Blender.

    blender.exe --background --factory-startup --python textures/texture_dictionary.py -- --out DIR
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.paths import DOCS
MAPS = DOCS / "texture-dictionary" / "maps"


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def new_mat(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    output = tree.nodes.new("ShaderNodeOutputMaterial")
    output.location = (420, 0)
    bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (80, 0)
    tree.links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat, tree.nodes, tree.links, bsdf


def object_coords(nodes, links, target):
    coords = nodes.new("ShaderNodeTexCoord")
    links.new(coords.outputs["Object"], target)
    return coords


def color_ramp(nodes, links, fac, stops):
    ramp = nodes.new("ShaderNodeValToRGB")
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


def bump_from(nodes, links, height, strength, distance, bsdf):
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    links.new(height, bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return bump


def add_bevel(obj, width=0.018, segments=3):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"


def shade_smooth(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    obj.select_set(False)


def unwrap(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)


def apply_mat(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def cut_pocket(plate):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-0.22, 0.02, 0.24))
    cutter = bpy.context.object
    cutter.name = "PocketCutter"
    cutter.scale = (0.40, 0.26, 0.12)
    bpy.ops.object.transform_apply(scale=True)
    boolean = plate.modifiers.new("Pocket", "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.object = cutter
    bpy.context.view_layer.objects.active = plate
    plate.select_set(True)
    bpy.ops.object.modifier_apply(modifier="Pocket")
    bpy.data.objects.remove(cutter, do_unlink=True)
    plate.select_set(False)


def maybe_subdivide(parts, enabled):
    if not enabled:
        return
    for obj in parts:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.subdivide(number_cuts=2)
        bpy.ops.object.mode_set(mode="OBJECT")
        shade_smooth(obj)
        obj.select_set(False)


def build_hero():
    """Industrial test piece: plate, recess, boss, pipe. Edges, cavities, curves."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.11))
    plate = bpy.context.object
    plate.name = "Plate"
    plate.scale = (1.15, 0.78, 0.22)
    bpy.ops.object.transform_apply(scale=True)
    cut_pocket(plate)
    add_bevel(plate, 0.016, 3)
    shade_smooth(plate)
    unwrap(plate)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.16, depth=0.34, location=(0.34, -0.08, 0.28))
    boss = bpy.context.object
    boss.name = "Boss"
    add_bevel(boss, 0.012, 3)
    shade_smooth(boss)
    unwrap(boss)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=48, radius=0.055, depth=0.72, location=(0.02, 0.28, 0.30)
    )
    pipe = bpy.context.object
    pipe.name = "Pipe"
    pipe.rotation_euler[1] = math.radians(90)
    bpy.ops.object.transform_apply(rotation=True)
    add_bevel(pipe, 0.008, 2)
    shade_smooth(pipe)
    unwrap(pipe)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(-0.42, -0.24, 0.28), segments=48, ring_count=24)
    knob = bpy.context.object
    knob.name = "Knob"
    shade_smooth(knob)
    unwrap(knob)

    return [plate, boss, pipe, knob]


def setup_world(scene):
    world = bpy.data.worlds.new("DictWorld")
    scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    sky = nodes.new("ShaderNodeTexSky")
    sky.sky_type = "HOSEK_WILKIE"
    sky.sun_elevation = math.radians(38)
    sky.sun_rotation = math.radians(140)
    bg.inputs["Strength"].default_value = 0.85
    links.new(sky.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], output.inputs["Surface"])


def setup_lights(scene):
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 3.4
    sun.angle = math.radians(0.6)
    sun_obj = bpy.data.objects.new("Sun", sun)
    scene.collection.objects.link(sun_obj)
    sun_obj.location = (-3.2, -1.4, 3.4)
    look_at(sun_obj, (0.0, 0.0, 0.2))

    fill = bpy.data.lights.new("Fill", "SUN")
    fill.energy = 1.1
    fill.angle = math.radians(18)
    fill_obj = bpy.data.objects.new("Fill", fill)
    scene.collection.objects.link(fill_obj)
    fill_obj.location = (0.4, -3.0, 2.2)
    look_at(fill_obj, (0.0, 0.0, 0.2))

    rim = bpy.data.lights.new("Rim", "SUN")
    rim.energy = 0.7
    rim.angle = math.radians(12)
    rim_obj = bpy.data.objects.new("Rim", rim)
    scene.collection.objects.link(rim_obj)
    rim_obj.location = (2.8, 1.2, 1.8)
    look_at(rim_obj, (0.0, 0.0, 0.2))


def setup_camera(scene):
    data = bpy.data.cameras.new("DictCam")
    data.type = "ORTHO"
    data.ortho_scale = 2.15
    cam = bpy.data.objects.new("DictCam", data)
    scene.collection.objects.link(cam)
    elev = math.radians(31.0)
    dist = 5.2
    cam.location = (0.15, -dist * math.cos(elev), dist * math.sin(elev) + 0.12)
    look_at(cam, (0.0, 0.0, 0.18))
    scene.camera = cam
    return cam


def setup_ground():
    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0.0, 0.0, 0.0))
    ground = bpy.context.object
    ground.name = "Ground"
    mat, nodes, links, bsdf = new_mat("Ground")
    bsdf.inputs["Base Color"].default_value = (0.09, 0.09, 0.095, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    apply_mat(ground, mat)
    return ground


def setup_render(scene, engine="CYCLES"):
    scene.render.engine = engine
    scene.render.film_transparent = False
    scene.render.resolution_x = 840
    scene.render.resolution_y = 560
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.05
    if engine == "CYCLES":
        scene.cycles.samples = 48
        scene.cycles.use_denoising = True
        scene.cycles.device = "CPU"
    else:
        scene.eevee.taa_render_samples = 32
        scene.eevee.use_shadows = True


def render_to(scene, path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("wrote", path)


def clay():
    mat, nodes, links, bsdf = new_mat("Clay")
    bsdf.inputs["Base Color"].default_value = (0.42, 0.42, 0.41, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def metal(name, color, roughness, metallic=1.0):
    mat, nodes, links, bsdf = new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return mat, nodes, links, bsdf


def image_node(nodes, path, non_color=False):
    image = bpy.data.images.load(str(path))
    node = nodes.new("ShaderNodeTexImage")
    node.image = image
    if non_color:
        node.image.colorspace_settings.name = "Non-Color"
    return node


# --- materials for dictionary entries -------------------------------------------------


def mat_base_color():
    mat, nodes, links, bsdf = new_mat("BaseColor")
    bsdf.inputs["Base Color"].default_value = (0.46, 0.22, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    return mat


def mat_metallic_value(value):
    mat, nodes, links, bsdf = metal(f"Metallic{value}", (0.55, 0.56, 0.54), 0.28, metallic=value)
    return mat


def mat_roughness_value(value):
    mat, nodes, links, bsdf = metal(f"Rough{value}", (0.52, 0.53, 0.51), value, metallic=1.0)
    return mat


def mat_specular():
    mat, nodes, links, bsdf = new_mat("Specular")
    bsdf.inputs["Base Color"].default_value = (0.18, 0.19, 0.20, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Specular IOR Level"].default_value = 0.85
    return mat


def mat_coat():
    mat, nodes, links, bsdf = metal("Coat", (0.12, 0.18, 0.28), 0.42, metallic=0.15)
    bsdf.inputs["Coat Weight"].default_value = 1.0
    bsdf.inputs["Coat Roughness"].default_value = 0.06
    return mat


def mat_sheen():
    mat, nodes, links, bsdf = new_mat("Sheen")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.17, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.62
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Sheen Weight"].default_value = 1.0
    bsdf.inputs["Sheen Roughness"].default_value = 0.28
    bsdf.inputs["Sheen Tint"].default_value = (0.86, 0.80, 0.64, 1.0)
    return mat


def mat_emission():
    mat, nodes, links, bsdf = new_mat("Emission")
    bsdf.inputs["Base Color"].default_value = (0.08, 0.04, 0.02, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.4
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.38, 0.08, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 1.15
    return mat


def mat_anisotropy():
    mat, nodes, links, bsdf = metal("Aniso", (0.62, 0.63, 0.61), 0.22, metallic=1.0)
    bsdf.inputs["Anisotropic"].default_value = 0.85
    tangent = nodes.new("ShaderNodeTangent")
    tangent.direction_type = "RADIAL"
    tangent.axis = "Z"
    links.new(tangent.outputs["Tangent"], bsdf.inputs["Tangent"])
    return mat


def mat_thin_film():
    # Blender 4.4 Thin Film is aimed at dielectrics. Metal thin film arrived later.
    mat, nodes, links, bsdf = new_mat("OilFilm")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.045, 0.05, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.08
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Thin Film Thickness"].default_value = 380.0
    bsdf.inputs["Thin Film IOR"].default_value = 1.35
    return mat


def mat_fresnel():
    mat, nodes, links, bsdf = new_mat("Fresnel")
    layer = nodes.new("ShaderNodeLayerWeight")
    layer.inputs["Blend"].default_value = 0.35
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.05, 0.055, 0.06, 1.0)
    mix.inputs["B"].default_value = (0.82, 0.84, 0.78, 1.0)
    links.new(layer.outputs["Facing"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.25
    return mat


NOISE_SCALES = (4.0, 8.0, 16.0, 32.0, 64.0)
DEFAULT_NOISE_SCALE = 16.0


def pattern_material(kind, scale=None):
    mat, nodes, links, bsdf = new_mat(kind)
    coords = nodes.new("ShaderNodeTexCoord")
    tex = None
    fac = None
    color = None
    if kind == "noise":
        tex = nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = DEFAULT_NOISE_SCALE if scale is None else scale
        tex.inputs["Detail"].default_value = 8.0
        tex.inputs["Roughness"].default_value = 0.55
        fac = tex.outputs["Fac"]
    elif kind == "ridged":
        tex = nodes.new("ShaderNodeTexNoise")
        tex.noise_type = "RIDGED_MULTIFRACTAL"
        tex.inputs["Scale"].default_value = 5.0
        tex.inputs["Detail"].default_value = 8.0
        fac = tex.outputs["Fac"]
    elif kind == "voronoi":
        tex = nodes.new("ShaderNodeTexVoronoi")
        tex.inputs["Scale"].default_value = 7.0
        color = tex.outputs["Color"]
        fac = tex.outputs["Distance"]
    elif kind == "voronoi-edge":
        tex = nodes.new("ShaderNodeTexVoronoi")
        tex.feature = "DISTANCE_TO_EDGE"
        tex.inputs["Scale"].default_value = 8.0
        fac = tex.outputs["Distance"]
    elif kind == "wave":
        tex = nodes.new("ShaderNodeTexWave")
        tex.inputs["Scale"].default_value = 4.5
        tex.inputs["Distortion"].default_value = 3.5
        tex.inputs["Detail"].default_value = 2.0
        fac = tex.outputs["Fac"]
    elif kind == "brick":
        tex = nodes.new("ShaderNodeTexBrick")
        tex.inputs["Scale"].default_value = 4.0
        tex.inputs["Mortar Size"].default_value = 0.04
        color = tex.outputs["Color"]
        fac = tex.outputs["Fac"]
    elif kind == "checker":
        tex = nodes.new("ShaderNodeTexChecker")
        tex.inputs["Scale"].default_value = 8.0
        color = tex.outputs["Color"]
        fac = tex.outputs["Fac"]
    elif kind == "gradient":
        tex = nodes.new("ShaderNodeTexGradient")
        tex.gradient_type = "LINEAR"
        fac = tex.outputs["Fac"]
    elif kind == "magic":
        tex = nodes.new("ShaderNodeTexMagic")
        tex.inputs["Scale"].default_value = 4.0
        tex.turbulence_depth = 3
        color = tex.outputs["Color"]
        fac = tex.outputs["Fac"]
    elif kind == "white-noise":
        tex = nodes.new("ShaderNodeTexWhiteNoise")
        fac = tex.outputs["Value"]
        color = tex.outputs["Color"]
    elif kind == "gabor":
        tex = nodes.new("ShaderNodeTexGabor")
        tex.inputs["Scale"].default_value = 8.0
        tex.inputs["Frequency"].default_value = 3.0
        tex.inputs["Anisotropy"].default_value = 1.0
        fac = tex.outputs["Value"]
    else:
        raise ValueError(kind)
    links.new(coords.outputs["Object"], tex.inputs["Vector"])
    if color is not None and kind in {"voronoi", "brick", "checker", "magic", "white-noise"}:
        links.new(color, bsdf.inputs["Base Color"])
    else:
        ramp = color_ramp(
            nodes,
            links,
            fac,
            [(0.25, (0.08, 0.08, 0.09)), (0.75, (0.72, 0.70, 0.64))],
        )
        links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.7
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


def mat_color_ramp():
    mat, nodes, links, bsdf = new_mat("ColorRamp")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.5
    noise.inputs["Detail"].default_value = 6.0
    object_coords(nodes, links, noise.inputs["Vector"])
    ramp = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [
            (0.38, (0.10, 0.11, 0.12)),
            (0.46, (0.42, 0.18, 0.08)),
            (0.58, (0.55, 0.32, 0.12)),
            (0.70, (0.28, 0.29, 0.28)),
        ],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.62
    bsdf.inputs["Metallic"].default_value = 0.35
    return mat


def mat_ao_dirt():
    mat, nodes, links, bsdf = new_mat("AODirt")
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.28
    ao.samples = 16
    ramp = color_ramp(
        nodes,
        links,
        ao.outputs["AO"],
        [(0.35, (0.025, 0.022, 0.02)), (0.78, (0.46, 0.47, 0.44))],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    metal_map = nodes.new("ShaderNodeMapRange")
    metal_map.inputs["From Min"].default_value = 0.35
    metal_map.inputs["From Max"].default_value = 0.82
    metal_map.inputs["To Min"].default_value = 0.05
    metal_map.inputs["To Max"].default_value = 0.85
    links.new(ao.outputs["AO"], metal_map.inputs["Value"])
    links.new(metal_map.outputs["Result"], bsdf.inputs["Metallic"])
    bsdf.inputs["Roughness"].default_value = 0.5
    return mat


def mat_pointiness():
    mat, nodes, links, bsdf = metal("Pointiness", (0.18, 0.19, 0.18), 0.55, metallic=0.75)
    geo = nodes.new("ShaderNodeNewGeometry")
    ramp = color_ramp(
        nodes,
        links,
        geo.outputs["Pointiness"],
        [(0.48, (0.07, 0.055, 0.045)), (0.56, (0.78, 0.79, 0.74))],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    invert = nodes.new("ShaderNodeMath")
    invert.operation = "SUBTRACT"
    invert.inputs[0].default_value = 1.0
    links.new(geo.outputs["Pointiness"], invert.inputs[1])
    links.new(invert.outputs[0], bsdf.inputs["Roughness"])
    return mat


def mat_bevel_shader():
    mat, nodes, links, bsdf = metal("BevelShader", (0.48, 0.49, 0.47), 0.18, metallic=1.0)
    bevel = nodes.new("ShaderNodeBevel")
    bevel.inputs["Radius"].default_value = 0.03
    bevel.samples = 4
    links.new(bevel.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def mat_random_island():
    mat, nodes, links, bsdf = new_mat("RandomIsland")
    geo = nodes.new("ShaderNodeNewGeometry")
    ramp = color_ramp(
        nodes,
        links,
        geo.outputs["Random Per Island"],
        [(0.0, (0.18, 0.20, 0.22)), (1.0, (0.62, 0.48, 0.28))],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Metallic"].default_value = 0.7
    return mat


def mat_coords(space):
    mat, nodes, links, bsdf = new_mat(f"Coords{space}")
    coords = nodes.new("ShaderNodeTexCoord")
    checker = nodes.new("ShaderNodeTexChecker")
    checker.inputs["Scale"].default_value = 6.0 if space != "Generated" else 4.0
    links.new(coords.outputs[space], checker.inputs["Vector"])
    links.new(checker.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    return mat


def mat_stretched():
    mat, nodes, links, bsdf = metal("Stretched", (0.45, 0.46, 0.44), 0.32, metallic=1.0)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.0, 28.0, 1.0)
    coords = nodes.new("ShaderNodeTexCoord")
    links.new(coords.outputs["Object"], mapping.inputs["Vector"])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 4.0
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    bump_from(nodes, links, noise.outputs["Fac"], 0.18, 0.01, bsdf)
    links.new(noise.outputs["Fac"], bsdf.inputs["Roughness"])
    return mat


def mat_bump():
    mat, nodes, links, bsdf = metal("Bump", (0.40, 0.41, 0.39), 0.4, metallic=0.9)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    object_coords(nodes, links, noise.inputs["Vector"])
    bump_from(nodes, links, noise.outputs["Fac"], 0.55, 0.03, bsdf)
    return mat


def mat_normal_map():
    mat, nodes, links, bsdf = metal("NormalMap", (0.42, 0.40, 0.34), 0.45, metallic=0.85)
    image = image_node(nodes, MAPS / "metal_plate_nor_gl_1k.jpg", non_color=True)
    nmap = nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 1.0
    links.new(image.outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    diff = image_node(nodes, MAPS / "metal_plate_diff_1k.jpg")
    links.new(diff.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def mat_image_pbr():
    mat, nodes, links, bsdf = new_mat("ImagePBR")
    diff = image_node(nodes, MAPS / "rusty_metal_sheet_diff_1k.jpg")
    rough = image_node(nodes, MAPS / "rusty_metal_sheet_rough_1k.jpg", non_color=True)
    nor = image_node(nodes, MAPS / "rusty_metal_sheet_nor_gl_1k.jpg", non_color=True)
    nmap = nodes.new("ShaderNodeNormalMap")
    links.new(diff.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    links.new(nor.outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.55
    return mat


def mat_mill_scale():
    mat, nodes, links, bsdf = new_mat("MillScale")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 10.0
    object_coords(nodes, links, noise.inputs["Vector"])
    ramp = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [(0.28, (0.03, 0.035, 0.04)), (0.55, (0.09, 0.10, 0.11)), (0.78, (0.22, 0.23, 0.24))],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.55
    bsdf.inputs["Roughness"].default_value = 0.58
    bump_from(nodes, links, noise.outputs["Fac"], 0.28, 0.012, bsdf)
    return mat


def mat_rust_bloom():
    mat, nodes, links, bsdf = new_mat("RustBloom")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 12.0
    noise.inputs["Roughness"].default_value = 0.58
    noise.inputs["Distortion"].default_value = 1.4
    blotch = nodes.new("ShaderNodeTexNoise")
    blotch.inputs["Scale"].default_value = 2.4
    blotch.inputs["Detail"].default_value = 6.0
    blotch.inputs["Distortion"].default_value = 0.8
    object_coords(nodes, links, noise.inputs["Vector"])
    object_coords(nodes, links, blotch.inputs["Vector"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "FLOAT"
    mix.inputs["Factor"].default_value = 0.55
    links.new(noise.outputs["Fac"], mix.inputs["A"])
    links.new(blotch.outputs["Fac"], mix.inputs["B"])
    mask = color_ramp(
        nodes,
        links,
        mix.outputs["Result"],
        [(0.52, (0.0, 0.0, 0.0)), (0.64, (1.0, 1.0, 1.0))],
    )
    rust = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [(0.25, (0.18, 0.07, 0.03)), (0.55, (0.48, 0.20, 0.07)), (0.82, (0.58, 0.32, 0.12))],
    )
    mix_col = nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = (0.30, 0.31, 0.29, 1.0)
    links.new(rust.outputs["Color"], mix_col.inputs["B"])
    links.new(mask.outputs["Color"], mix_col.inputs["Factor"])
    links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
    metal_map = nodes.new("ShaderNodeMapRange")
    metal_map.inputs["To Min"].default_value = 0.88
    metal_map.inputs["To Max"].default_value = 0.04
    links.new(mask.outputs["Color"], metal_map.inputs["Value"])
    links.new(metal_map.outputs["Result"], bsdf.inputs["Metallic"])
    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.34
    rough.inputs["To Max"].default_value = 0.9
    links.new(mask.outputs["Color"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    bump_from(nodes, links, mask.outputs["Color"], 0.28, 0.012, bsdf)
    return mat


def mat_pitting():
    mat, nodes, links, bsdf = metal("Pitting", (0.34, 0.35, 0.33), 0.5, metallic=0.85)
    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.feature = "F1"
    voronoi.inputs["Scale"].default_value = 42.0
    object_coords(nodes, links, voronoi.inputs["Vector"])
    ramp = color_ramp(
        nodes,
        links,
        voronoi.outputs["Distance"],
        [(0.0, (0.07, 0.07, 0.065)), (0.10, (0.34, 0.35, 0.33))],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump_from(nodes, links, voronoi.outputs["Distance"], 0.28, 0.01, bsdf)
    return mat


def mat_edge_wear():
    mat, nodes, links, bsdf = new_mat("EdgeWear")
    geo = nodes.new("ShaderNodeNewGeometry")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    object_coords(nodes, links, noise.inputs["Vector"])
    wear = color_ramp(
        nodes,
        links,
        geo.outputs["Pointiness"],
        [(0.50, (0.0, 0.0, 0.0)), (0.58, (1.0, 1.0, 1.0))],
    )
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.10, 0.16, 0.22, 1.0)
    mix.inputs["B"].default_value = (0.70, 0.71, 0.66, 1.0)
    links.new(wear.outputs["Color"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    metal_mix = nodes.new("ShaderNodeMapRange")
    metal_mix.inputs["To Min"].default_value = 0.05
    metal_mix.inputs["To Max"].default_value = 0.95
    links.new(wear.outputs["Color"], metal_mix.inputs["Value"])
    links.new(metal_mix.outputs["Result"], bsdf.inputs["Metallic"])
    bsdf.inputs["Roughness"].default_value = 0.38
    bump_from(nodes, links, noise.outputs["Fac"], 0.12, 0.008, bsdf)
    return mat


def mat_cavity_grime():
    mat, nodes, links, bsdf = new_mat("Cavity")
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.30
    ao.samples = 16
    dirt = color_ramp(
        nodes,
        links,
        ao.outputs["AO"],
        [(0.32, (0.035, 0.028, 0.02)), (0.80, (0.38, 0.39, 0.36))],
    )
    links.new(dirt.outputs["Color"], bsdf.inputs["Base Color"])
    metal_map = nodes.new("ShaderNodeMapRange")
    metal_map.inputs["From Min"].default_value = 0.32
    metal_map.inputs["From Max"].default_value = 0.84
    metal_map.inputs["To Min"].default_value = 0.04
    metal_map.inputs["To Max"].default_value = 0.82
    links.new(ao.outputs["AO"], metal_map.inputs["Value"])
    links.new(metal_map.outputs["Result"], bsdf.inputs["Metallic"])
    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["From Min"].default_value = 0.32
    rough.inputs["From Max"].default_value = 0.84
    rough.inputs["To Min"].default_value = 0.88
    rough.inputs["To Max"].default_value = 0.40
    links.new(ao.outputs["AO"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def mat_oil():
    mat, nodes, links, bsdf = metal("Oil", (0.20, 0.21, 0.20), 0.28, metallic=0.9)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.4
    noise.inputs["Detail"].default_value = 4.0
    object_coords(nodes, links, noise.inputs["Vector"])
    ramp = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [(0.35, (0.08, 0.07, 0.05)), (0.7, (0.28, 0.26, 0.20))],
    )
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.55
    mix.inputs["A"].default_value = (0.22, 0.23, 0.22, 1.0)
    links.new(ramp.outputs["Color"], mix.inputs["B"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Coat Weight"].default_value = 0.65
    bsdf.inputs["Coat Roughness"].default_value = 0.08
    bsdf.inputs["Thin Film Thickness"].default_value = 280.0
    return mat


def mat_soot():
    mat, nodes, links, bsdf = new_mat("Soot")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.0
    noise.inputs["Detail"].default_value = 8.0
    object_coords(nodes, links, noise.inputs["Vector"])
    ramp = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [(0.2, (0.015, 0.014, 0.013)), (0.8, (0.07, 0.065, 0.06))],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94
    bsdf.inputs["Metallic"].default_value = 0.05
    return mat


def mat_heat_tint():
    mat, nodes, links, bsdf = metal("HeatTint", (0.45, 0.46, 0.48), 0.22, metallic=1.0)
    coords = nodes.new("ShaderNodeTexCoord")
    separate = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords.outputs["Object"], separate.inputs["Vector"])
    mapped = nodes.new("ShaderNodeMapRange")
    mapped.inputs["From Min"].default_value = -0.55
    mapped.inputs["From Max"].default_value = 0.55
    links.new(separate.outputs["X"], mapped.inputs["Value"])
    ramp = color_ramp(
        nodes,
        links,
        mapped.outputs["Result"],
        [
            (0.15, (0.55, 0.56, 0.58)),
            (0.38, (0.72, 0.62, 0.28)),
            (0.55, (0.42, 0.18, 0.28)),
            (0.72, (0.18, 0.22, 0.48)),
            (0.90, (0.22, 0.23, 0.24)),
        ],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def mat_hammered():
    mat, nodes, links, bsdf = metal("Hammered", (0.40, 0.34, 0.28), 0.38, metallic=0.9)
    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.feature = "SMOOTH_F1"
    voronoi.inputs["Scale"].default_value = 11.0
    voronoi.inputs["Smoothness"].default_value = 0.35
    object_coords(nodes, links, voronoi.inputs["Vector"])
    bump_from(nodes, links, voronoi.outputs["Distance"], 0.85, 0.035, bsdf)
    bsdf.inputs["Roughness"].default_value = 0.48
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.0
    object_coords(nodes, links, noise.inputs["Vector"])
    ramp = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [(0.3, (0.22, 0.18, 0.14)), (0.75, (0.48, 0.42, 0.34))],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def mat_brushed():
    mat, nodes, links, bsdf = metal("Brushed", (0.58, 0.59, 0.57), 0.28, metallic=1.0)
    gabor = nodes.new("ShaderNodeTexGabor")
    gabor.inputs["Scale"].default_value = 14.0
    gabor.inputs["Frequency"].default_value = 4.0
    gabor.inputs["Anisotropy"].default_value = 1.0
    object_coords(nodes, links, gabor.inputs["Vector"])
    bump_from(nodes, links, gabor.outputs["Value"], 0.12, 0.006, bsdf)
    mapr = nodes.new("ShaderNodeMapRange")
    mapr.inputs["From Min"].default_value = -1.0
    mapr.inputs["From Max"].default_value = 1.0
    mapr.inputs["To Min"].default_value = 0.18
    mapr.inputs["To Max"].default_value = 0.40
    links.new(gabor.outputs["Value"], mapr.inputs["Value"])
    links.new(mapr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Anisotropic"].default_value = 0.7
    return mat


def mat_burnished():
    mat, nodes, links, bsdf = metal("Burnished", (0.50, 0.51, 0.50), 0.16, metallic=1.0)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (40.0, 40.0, 4.0)
    coords = nodes.new("ShaderNodeTexCoord")
    links.new(coords.outputs["Object"], mapping.inputs["Vector"])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.0
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    mapr = nodes.new("ShaderNodeMapRange")
    mapr.inputs["To Min"].default_value = 0.10
    mapr.inputs["To Max"].default_value = 0.28
    links.new(noise.outputs["Fac"], mapr.inputs["Value"])
    links.new(mapr.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def mat_chipped_paint():
    mat, nodes, links, bsdf = new_mat("ChippedPaint")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 10.0
    object_coords(nodes, links, noise.inputs["Vector"])
    geo = nodes.new("ShaderNodeNewGeometry")
    add = nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    links.new(noise.outputs["Fac"], add.inputs[0])
    links.new(geo.outputs["Pointiness"], add.inputs[1])
    mask = color_ramp(
        nodes,
        links,
        add.outputs[0],
        [(0.92, (0.0, 0.0, 0.0)), (1.05, (1.0, 1.0, 1.0))],
    )
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.12, 0.28, 0.18, 1.0)
    mix.inputs["B"].default_value = (0.42, 0.43, 0.40, 1.0)
    links.new(mask.outputs["Color"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    links.new(mask.outputs["Color"], bsdf.inputs["Metallic"])
    bsdf.inputs["Roughness"].default_value = 0.4
    bump_from(nodes, links, mask.outputs["Color"], 0.25, 0.01, bsdf)
    return mat


def mat_galvanized():
    mat, nodes, links, bsdf = metal("Galvanized", (0.62, 0.64, 0.63), 0.42, metallic=0.85)
    voronoi = nodes.new("ShaderNodeTexVoronoi")
    voronoi.inputs["Scale"].default_value = 18.0
    object_coords(nodes, links, voronoi.inputs["Vector"])
    hsv = nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = 0.18
    hsv.inputs["Value"].default_value = 1.05
    links.new(voronoi.outputs["Color"], hsv.inputs["Color"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.62
    mix.inputs["B"].default_value = (0.58, 0.61, 0.60, 1.0)
    links.new(hsv.outputs["Color"], mix.inputs["A"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bump_from(nodes, links, voronoi.outputs["Distance"], 0.18, 0.008, bsdf)
    return mat


def mat_cast_iron():
    mat, nodes, links, bsdf = metal("CastIron", (0.16, 0.16, 0.155), 0.72, metallic=0.55)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28.0
    noise.inputs["Detail"].default_value = 12.0
    noise.inputs["Roughness"].default_value = 0.7
    object_coords(nodes, links, noise.inputs["Vector"])
    bump_from(nodes, links, noise.outputs["Fac"], 0.45, 0.02, bsdf)
    ramp = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [(0.3, (0.08, 0.08, 0.078)), (0.75, (0.20, 0.20, 0.19))],
    )
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def mat_scratches():
    mat, nodes, links, bsdf = metal("Scratches", (0.40, 0.41, 0.39), 0.34, metallic=0.95)
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (2.0, 48.0, 2.0)
    mapping.inputs["Rotation"].default_value[2] = 0.4
    coords = nodes.new("ShaderNodeTexCoord")
    links.new(coords.outputs["Object"], mapping.inputs["Vector"])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 2.0
    links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    ramp = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [(0.62, (0.0, 0.0, 0.0)), (0.70, (1.0, 1.0, 1.0))],
    )
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.38, 0.39, 0.37, 1.0)
    mix.inputs["B"].default_value = (0.70, 0.71, 0.68, 1.0)
    links.new(ramp.outputs["Color"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bump_from(nodes, links, ramp.outputs["Color"], 0.22, 0.006, bsdf)
    return mat


def mat_dust():
    mat, nodes, links, bsdf = metal("Dust", (0.30, 0.31, 0.29), 0.5, metallic=0.7)
    geo = nodes.new("ShaderNodeNewGeometry")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(geo.outputs["Normal"], sep.inputs["Vector"])
    up = nodes.new("ShaderNodeMapRange")
    up.inputs["From Min"].default_value = 0.2
    up.inputs["From Max"].default_value = 0.9
    links.new(sep.outputs["Z"], up.inputs["Value"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.28, 0.29, 0.27, 1.0)
    mix.inputs["B"].default_value = (0.46, 0.40, 0.30, 1.0)
    links.new(up.outputs["Result"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return mat


def mat_lived_in():
    """Layered industrial finish: mill scale, cavity dirt, edge wear, roughness variation."""
    mat, nodes, links, bsdf = new_mat("LivedIn")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 10.0
    object_coords(nodes, links, noise.inputs["Vector"])
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.2
    ao.samples = 8
    geo = nodes.new("ShaderNodeNewGeometry")
    base = color_ramp(
        nodes,
        links,
        noise.outputs["Fac"],
        [(0.25, (0.10, 0.11, 0.11)), (0.7, (0.28, 0.29, 0.27))],
    )
    dirt_mask = color_ramp(
        nodes,
        links,
        ao.outputs["AO"],
        [(0.34, (0.12, 0.10, 0.08)), (0.82, (1.0, 1.0, 1.0))],
    )
    dirt = nodes.new("ShaderNodeMix")
    dirt.data_type = "RGBA"
    dirt.blend_type = "MULTIPLY"
    dirt.inputs["Factor"].default_value = 1.0
    links.new(base.outputs["Color"], dirt.inputs["A"])
    links.new(dirt_mask.outputs["Color"], dirt.inputs["B"])
    wear = color_ramp(
        nodes,
        links,
        geo.outputs["Pointiness"],
        [(0.50, (0.0, 0.0, 0.0)), (0.58, (1.0, 1.0, 1.0))],
    )
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    links.new(dirt.outputs["Result"], mix.inputs["A"])
    mix.inputs["B"].default_value = (0.58, 0.56, 0.48, 1.0)
    links.new(wear.outputs["Color"], mix.inputs["Factor"])
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.78
    rough = nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.28
    rough.inputs["To Max"].default_value = 0.72
    links.new(noise.outputs["Fac"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
    bump_from(nodes, links, noise.outputs["Fac"], 0.22, 0.012, bsdf)
    return mat


def mat_panel_seams():
    mat, nodes, links, bsdf = metal("Panels", (0.40, 0.41, 0.39), 0.4, metallic=0.85)
    brick = nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 2.4
    brick.inputs["Mortar Size"].default_value = 0.025
    brick.inputs["Brick Width"].default_value = 0.9
    brick.inputs["Row Height"].default_value = 0.55
    brick.inputs["Color1"].default_value = (0.42, 0.43, 0.41, 1.0)
    brick.inputs["Color2"].default_value = (0.36, 0.37, 0.35, 1.0)
    brick.inputs["Mortar"].default_value = (0.12, 0.12, 0.12, 1.0)
    object_coords(nodes, links, brick.inputs["Vector"])
    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bump_from(nodes, links, brick.outputs["Fac"], 0.35, 0.012, bsdf)
    return mat


ENTRIES = [
    ("clay", clay, "CYCLES"),
    ("base-color", mat_base_color, "CYCLES"),
    ("metallic-0", lambda: mat_metallic_value(0.0), "CYCLES"),
    ("metallic-1", lambda: mat_metallic_value(1.0), "CYCLES"),
    ("roughness-low", lambda: mat_roughness_value(0.08), "CYCLES"),
    ("roughness-mid", lambda: mat_roughness_value(0.38), "CYCLES"),
    ("roughness-high", lambda: mat_roughness_value(0.88), "CYCLES"),
    ("specular", mat_specular, "CYCLES"),
    ("coat", mat_coat, "CYCLES"),
    ("sheen", mat_sheen, "CYCLES"),
    ("emission", mat_emission, "CYCLES"),
    ("anisotropy", mat_anisotropy, "CYCLES"),
    ("thin-film", mat_thin_film, "CYCLES"),
    ("fresnel", mat_fresnel, "CYCLES"),
    ("noise", lambda: pattern_material("noise"), "CYCLES"),
    ("noise-4", lambda: pattern_material("noise", 4.0), "CYCLES"),
    ("noise-8", lambda: pattern_material("noise", 8.0), "CYCLES"),
    ("noise-16", lambda: pattern_material("noise", 16.0), "CYCLES"),
    ("noise-32", lambda: pattern_material("noise", 32.0), "CYCLES"),
    ("noise-64", lambda: pattern_material("noise", 64.0), "CYCLES"),
    ("ridged", lambda: pattern_material("ridged"), "CYCLES"),
    ("voronoi", lambda: pattern_material("voronoi"), "CYCLES"),
    ("voronoi-edge", lambda: pattern_material("voronoi-edge"), "CYCLES"),
    ("wave", lambda: pattern_material("wave"), "CYCLES"),
    ("brick", lambda: pattern_material("brick"), "CYCLES"),
    ("checker", lambda: pattern_material("checker"), "CYCLES"),
    ("gradient", lambda: pattern_material("gradient"), "CYCLES"),
    ("magic", lambda: pattern_material("magic"), "CYCLES"),
    ("white-noise", lambda: pattern_material("white-noise"), "CYCLES"),
    ("gabor", lambda: pattern_material("gabor"), "CYCLES"),
    ("color-ramp", mat_color_ramp, "CYCLES"),
    ("ao-dirt", mat_ao_dirt, "CYCLES"),
    ("pointiness", mat_pointiness, "CYCLES"),
    ("bevel-shader", mat_bevel_shader, "CYCLES"),
    ("random-island", mat_random_island, "CYCLES"),
    ("coords-generated", lambda: mat_coords("Generated"), "CYCLES"),
    ("coords-object", lambda: mat_coords("Object"), "CYCLES"),
    ("coords-uv", lambda: mat_coords("UV"), "CYCLES"),
    ("stretched", mat_stretched, "CYCLES"),
    ("bump", mat_bump, "CYCLES"),
    ("normal-map", mat_normal_map, "CYCLES"),
    ("image-pbr", mat_image_pbr, "CYCLES"),
    ("mill-scale", mat_mill_scale, "CYCLES"),
    ("rust-bloom", mat_rust_bloom, "CYCLES"),
    ("pitting", mat_pitting, "CYCLES"),
    ("edge-wear", mat_edge_wear, "CYCLES"),
    ("cavity-grime", mat_cavity_grime, "CYCLES"),
    ("oil", mat_oil, "CYCLES"),
    ("soot", mat_soot, "CYCLES"),
    ("heat-tint", mat_heat_tint, "CYCLES"),
    ("hammered", mat_hammered, "CYCLES"),
    ("brushed", mat_brushed, "CYCLES"),
    ("burnished", mat_burnished, "CYCLES"),
    ("chipped-paint", mat_chipped_paint, "CYCLES"),
    ("galvanized", mat_galvanized, "CYCLES"),
    ("cast-iron", mat_cast_iron, "CYCLES"),
    ("scratches", mat_scratches, "CYCLES"),
    ("dust", mat_dust, "CYCLES"),
    ("lived-in", mat_lived_in, "CYCLES"),
    ("panel-seams", mat_panel_seams, "CYCLES"),
    ("eevee-pointiness", mat_pointiness, "BLENDER_EEVEE_NEXT"),
    ("eevee-lived-in", mat_lived_in, "BLENDER_EEVEE_NEXT"),
]


def current_library_entries():
    from textures import materials

    entries = []
    for key, builder in materials.BUILDERS.items():
        entries.append((f"library-{key}", builder, "BLENDER_EEVEE_NEXT"))
    return entries


def render_pattern_cards(out):
    """Flat emission cards of each texture node, like a manual swatch."""
    scene = bpy.context.scene
    clear_scene()
    setup_render(scene, "CYCLES")
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.cycles.samples = 16
    world = bpy.data.worlds.new("Black")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.0

    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, 0))
    plane = bpy.context.object
    cam_data = bpy.data.cameras.new("CardCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.0
    cam = bpy.data.objects.new("CardCam", cam_data)
    scene.collection.objects.link(cam)
    cam.location = (0, 0, 2)
    cam.rotation_euler = (0, 0, 0)
    scene.camera = cam

    kinds = [
        "noise",
        "ridged",
        "voronoi",
        "voronoi-edge",
        "wave",
        "brick",
        "checker",
        "gradient",
        "magic",
        "white-noise",
        "gabor",
    ]
    for kind in kinds:
        mat = bpy.data.materials.new(f"card-{kind}")
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        emission = nodes.new("ShaderNodeEmission")
        links.new(emission.outputs["Emission"], output.inputs["Surface"])
        # Reuse pattern color by building a principled mat then stealing Base Color is messy.
        # Build the texture directly.
        coords = nodes.new("ShaderNodeTexCoord")
        if kind == "noise":
            tex = nodes.new("ShaderNodeTexNoise")
            tex.inputs["Scale"].default_value = DEFAULT_NOISE_SCALE
            tex.inputs["Detail"].default_value = 8.0
            fac = tex.outputs["Fac"]
        elif kind == "ridged":
            tex = nodes.new("ShaderNodeTexNoise")
            tex.noise_type = "RIDGED_MULTIFRACTAL"
            tex.inputs["Scale"].default_value = 5.0
            fac = tex.outputs["Fac"]
        elif kind == "voronoi":
            tex = nodes.new("ShaderNodeTexVoronoi")
            tex.inputs["Scale"].default_value = 7.0
            links.new(coords.outputs["UV"], tex.inputs["Vector"])
            links.new(tex.outputs["Color"], emission.inputs["Color"])
            apply_mat(plane, mat)
            render_to(scene, out / f"card-{kind}.png")
            continue
        elif kind == "voronoi-edge":
            tex = nodes.new("ShaderNodeTexVoronoi")
            tex.feature = "DISTANCE_TO_EDGE"
            tex.inputs["Scale"].default_value = 8.0
            fac = tex.outputs["Distance"]
        elif kind == "wave":
            tex = nodes.new("ShaderNodeTexWave")
            tex.inputs["Scale"].default_value = 4.5
            tex.inputs["Distortion"].default_value = 3.5
            fac = tex.outputs["Fac"]
        elif kind == "brick":
            tex = nodes.new("ShaderNodeTexBrick")
            tex.inputs["Scale"].default_value = 4.0
            links.new(coords.outputs["UV"], tex.inputs["Vector"])
            links.new(tex.outputs["Color"], emission.inputs["Color"])
            apply_mat(plane, mat)
            render_to(scene, out / f"card-{kind}.png")
            continue
        elif kind == "checker":
            tex = nodes.new("ShaderNodeTexChecker")
            tex.inputs["Scale"].default_value = 8.0
            links.new(coords.outputs["UV"], tex.inputs["Vector"])
            links.new(tex.outputs["Color"], emission.inputs["Color"])
            apply_mat(plane, mat)
            render_to(scene, out / f"card-{kind}.png")
            continue
        elif kind == "gradient":
            tex = nodes.new("ShaderNodeTexGradient")
            fac = tex.outputs["Fac"]
        elif kind == "magic":
            tex = nodes.new("ShaderNodeTexMagic")
            tex.inputs["Scale"].default_value = 4.0
            links.new(coords.outputs["UV"], tex.inputs["Vector"])
            links.new(tex.outputs["Color"], emission.inputs["Color"])
            apply_mat(plane, mat)
            render_to(scene, out / f"card-{kind}.png")
            continue
        elif kind == "white-noise":
            tex = nodes.new("ShaderNodeTexWhiteNoise")
            links.new(coords.outputs["UV"], tex.inputs["Vector"])
            links.new(tex.outputs["Color"], emission.inputs["Color"])
            apply_mat(plane, mat)
            render_to(scene, out / f"card-{kind}.png")
            continue
        else:
            tex = nodes.new("ShaderNodeTexGabor")
            tex.inputs["Scale"].default_value = 8.0
            tex.inputs["Frequency"].default_value = 3.0
            tex.inputs["Anisotropy"].default_value = 1.0
            fac = tex.outputs["Value"]
        links.new(coords.outputs["UV"], tex.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        links.new(fac, ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], emission.inputs["Color"])
        apply_mat(plane, mat)
        render_to(scene, out / f"card-{kind}.png")


def render_noise_scale_cards(out):
    """Raw Noise cards at several Scales. Higher Scale shrinks the blotches."""
    scene = bpy.context.scene
    clear_scene()
    setup_render(scene, "CYCLES")
    scene.render.resolution_x = 512
    scene.render.resolution_y = 512
    scene.cycles.samples = 16
    world = bpy.data.worlds.new("Black")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.0

    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, 0))
    plane = bpy.context.object
    cam_data = bpy.data.cameras.new("CardCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.0
    cam = bpy.data.objects.new("CardCam", cam_data)
    scene.collection.objects.link(cam)
    cam.location = (0, 0, 2)
    cam.rotation_euler = (0, 0, 0)
    scene.camera = cam

    for scale in NOISE_SCALES:
        mat = bpy.data.materials.new(f"card-noise-{scale:g}")
        mat.use_nodes = True
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        emission = nodes.new("ShaderNodeEmission")
        links.new(emission.outputs["Emission"], output.inputs["Surface"])
        coords = nodes.new("ShaderNodeTexCoord")
        tex = nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 8.0
        links.new(coords.outputs["UV"], tex.inputs["Vector"])
        ramp = nodes.new("ShaderNodeValToRGB")
        links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], emission.inputs["Color"])
        apply_mat(plane, mat)
        render_to(scene, out / f"card-noise-{scale:g}.png")


def render_hero_entry(out, key, builder, engine):
    scene = bpy.context.scene
    clear_scene()
    setup_render(scene, engine)
    setup_world(scene)
    setup_lights(scene)
    setup_camera(scene)
    setup_ground()
    parts = build_hero()
    maybe_subdivide(parts, key in {
        "pointiness",
        "edge-wear",
        "lived-in",
        "chipped-paint",
        "eevee-pointiness",
        "eevee-lived-in",
        "random-island",
    })
    mat = builder()
    for part in parts:
        apply_mat(part, mat)
    if key == "polished-edge-wear":
        from textures.materials import moving_surface, polished_edge_wear, sand_cast_iron
        bare = moving_surface(sand_cast_iron())
        for part in parts:
            if part.name == "Boss":
                apply_mat(part, polished_edge_wear(bare, axis="Z", low=None, high=(.125,48)))
            elif part.name != "Plate":
                apply_mat(part, bare)
    render_to(scene, out / f"{key}.png")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", default="")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    wanted = {item.strip() for item in args.only.split(",") if item.strip()}
    if not wanted:
        render_pattern_cards(out)
        render_noise_scale_cards(out)
    elif any(key.startswith("card-noise") for key in wanted):
        render_noise_scale_cards(out)

    entries = ENTRIES + current_library_entries()
    for key, builder, engine in entries:
        if wanted and key not in wanted:
            continue
        render_hero_entry(out, key, builder, engine)


if __name__ == "__main__":
    main()
