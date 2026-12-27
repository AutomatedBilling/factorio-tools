"""Blender Factorio rig. Run only inside Blender.

    blender.exe --background --python core/rig.py -- --out DIR
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.subjects import (AUGER_FRAMES, BUILDING_ELEVATION, CHEST, LEGACY_ELEVATION,
                           RENDER_PX_PER_TILE, SUBJECTS)

# 1 Blender unit = 1 Factorio tile.
CAMERA_DISTANCE = 6.0
# Elevation above ground, looking north. Older studies explicitly retain 31 degrees.

CRATE_W = 0.84
CRATE_D = 0.84


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for item in list(block):
            block.remove(item)


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def material(name, color, roughness=0.55, metallic=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_box(name, size, location, mat, bevel=0.012):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    obj.data.materials.append(mat)
    return obj


def add_rivet(name, location, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=location, segments=10, ring_count=6)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def build_crate():
    iron = material("Iron", (0.28, 0.29, 0.27), roughness=0.62, metallic=0.28)
    iron_dark = material("IronDark", (0.12, 0.125, 0.11), roughness=0.58, metallic=0.3)
    iron_edge = material("IronEdge", (0.40, 0.40, 0.36), roughness=0.45, metallic=0.35)
    copper = material("Copper", (0.72, 0.36, 0.14), roughness=0.38, metallic=0.55)
    lid_mat = material("Lid", (0.30, 0.30, 0.27), roughness=0.58, metallic=0.2)

    body_h = 0.57
    rim_h = 0.055
    lid_h = 0.07
    add_box("Body", (CRATE_W, CRATE_D, body_h), (0, 0, body_h / 2), iron, bevel=0.014)
    add_box(
        "Rim",
        (CRATE_W + 0.03, CRATE_D + 0.03, rim_h),
        (0, 0, body_h + rim_h / 2),
        iron_edge,
        bevel=0.008,
    )
    add_box(
        "Lid",
        (CRATE_W * 0.86, CRATE_D * 0.86, lid_h),
        (0, 0.01, body_h + rim_h + lid_h / 2 - 0.012),
        lid_mat,
        bevel=0.01,
    )
    add_box(
        "FrontPanel",
        (CRATE_W * 0.58, 0.018, body_h * 0.46),
        (0, -CRATE_D / 2 - 0.004, body_h * 0.40),
        iron_dark,
        bevel=0.003,
    )

    band_h = 0.048
    band_z = body_h * 0.55
    add_box("BandFront", (CRATE_W + 0.02, 0.028, band_h), (0, -CRATE_D / 2, band_z), copper, bevel=0.003)
    add_box("BandBack", (CRATE_W + 0.02, 0.028, band_h), (0, CRATE_D / 2, band_z), copper, bevel=0.003)
    add_box("BandLeft", (0.028, CRATE_D + 0.02, band_h), (-CRATE_W / 2, 0, band_z), copper, bevel=0.003)
    add_box("BandRight", (0.028, CRATE_D + 0.02, band_h), (CRATE_W / 2, 0, band_z), copper, bevel=0.003)

    strap_z = body_h + rim_h + lid_h - 0.01
    for i, x in enumerate((-0.20, 0.20)):
        add_box(
            f"LidStrap{i}",
            (0.055, CRATE_D * 0.90, 0.018),
            (x, 0.01, strap_z),
            copper,
            bevel=0.003,
        )

    add_box(
        "Latch",
        (0.11, 0.035, 0.09),
        (0, -CRATE_D / 2 - 0.012, body_h * 0.78),
        copper,
        bevel=0.005,
    )
    add_box(
        "Handle",
        (0.16, 0.04, 0.028),
        (0, -0.02, body_h + rim_h + lid_h + 0.01),
        iron_edge,
        bevel=0.004,
    )

    for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        add_box(
            f"Corner{sx}{sy}",
            (0.09, 0.09, body_h * 0.96),
            (sx * (CRATE_W / 2 - 0.01), sy * (CRATE_D / 2 - 0.01), body_h / 2),
            iron_dark,
            bevel=0.006,
        )
        add_rivet(
            f"Rivet{sx}{sy}",
            (sx * (CRATE_W / 2 - 0.01), sy * (CRATE_D / 2 - 0.01), body_h * 0.82),
            iron_edge,
        )


def setup_world(scene):
    world = bpy.data.worlds.new("FactorioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (1.0, 0.98, 0.94, 1.0)
    bg.inputs[1].default_value = 0.15


def setup_sun(scene, profile):
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy = 4.4
    # A wide sun angle paints a fuzzy penumbra. Stock shadows are a hard edge.
    data.angle = math.radians(0.4)
    sun = bpy.data.objects.new("Sun", data)
    scene.collection.objects.link(sun)
    # From the west, so the ground shadow falls straight right like the
    # stock chests. Height keeps the shadow about half a chest-width long.
    sun.location = profile.sun

    fill_data = bpy.data.lights.new("Fill", "SUN")
    fill_data.energy = profile.fill
    fill_data.angle = math.radians(24)
    fill = bpy.data.objects.new("Fill", fill_data)
    scene.collection.objects.link(fill)
    # From the south, so the player-facing front stays readable.
    fill.location = (0.4, -3.2, 2.4)

    side_data = bpy.data.lights.new("SideFill", "SUN")
    side_data.energy = 0.55
    side_data.angle = math.radians(28)
    side = bpy.data.objects.new("SideFill", side_data)
    scene.collection.objects.link(side)
    # From the east, so the right side is shaded without going black.
    side.location = (3.4, -0.4, 2.2)

    look_at(fill, (0.0, 0.0, 0.0))
    look_at(side, (0.0, 0.0, 0.0))
    look_at(sun, (0.0, 0.0, 0.0))
    return sun


def setup_camera(scene, frame_tiles, *, elevation_deg=BUILDING_ELEVATION):
    data = bpy.data.cameras.new("FactorioCam")
    data.type = "ORTHO"
    data.ortho_scale = frame_tiles
    data.clip_start = 0.1
    data.clip_end = 40.0
    cam = bpy.data.objects.new("FactorioCam", data)
    scene.collection.objects.link(cam)
    elev = math.radians(elevation_deg)
    cam.location = (
        0.0,
        -CAMERA_DISTANCE * math.cos(elev),
        CAMERA_DISTANCE * math.sin(elev),
    )
    look_at(cam, (0.0, 0.0, 0.0))
    scene.camera = cam
    return cam


def build_furnace():
    stone = material("FurnaceStone", (0.13, 0.12, 0.11), roughness=0.78, metallic=0.04)
    stone_dark = material("FurnaceStoneDark", (0.07, 0.065, 0.06), roughness=0.82, metallic=0.03)
    stone_edge = material("FurnaceStoneEdge", (0.16, 0.15, 0.14), roughness=0.7, metallic=0.05)
    roof = material("FurnaceRoof", (0.11, 0.105, 0.10), roughness=0.74, metallic=0.04)
    iron = material("FurnaceIron", (0.16, 0.15, 0.14), roughness=0.48, metallic=0.55)
    soot = material("FurnaceSoot", (0.03, 0.028, 0.026), roughness=0.9, metallic=0.02)
    glow = material(
        "FurnaceGlow",
        (0.42, 0.12, 0.03),
        roughness=0.45,
        metallic=0.0,
        emission=(1.0, 0.32, 0.05),
        emission_strength=1.6,
    )

    # Stay inside a 3x3 selection box, with a heavy stone mass and a back stack.
    base_w, base_d, base_h = 2.90, 2.90, 0.14
    body_w, body_d, body_h = 2.72, 2.72, 1.38
    cap_h = 0.10
    add_box("FurnaceBase", (base_w, base_d, base_h), (0, 0, base_h / 2), stone_dark, bevel=0.02)
    add_box(
        "FurnaceBody",
        (body_w, body_d, body_h),
        (0, 0, base_h + body_h / 2),
        stone,
        bevel=0.025,
    )
    add_box(
        "FurnaceCap",
        (body_w + 0.08, body_d + 0.08, cap_h),
        (0, 0, base_h + body_h + cap_h / 2),
        roof,
        bevel=0.016,
    )

    belt_z = base_h + body_h * 0.52
    add_box("BeltFront", (body_w + 0.04, 0.06, 0.08), (0, -body_d / 2, belt_z), stone_edge, bevel=0.008)
    add_box("BeltBack", (body_w + 0.04, 0.06, 0.08), (0, body_d / 2, belt_z), stone_edge, bevel=0.008)
    add_box("BeltLeft", (0.06, body_d + 0.04, 0.08), (-body_w / 2, 0, belt_z), stone_edge, bevel=0.008)
    add_box("BeltRight", (0.06, body_d + 0.04, 0.08), (body_w / 2, 0, belt_z), stone_edge, bevel=0.008)

    for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        add_box(
            f"FurnaceCorner{sx}{sy}",
            (0.22, 0.22, body_h * 0.98),
            (sx * (body_w / 2 - 0.04), sy * (body_d / 2 - 0.04), base_h + body_h / 2),
            stone_dark,
            bevel=0.012,
        )

    front_y = -body_d / 2
    window_z = base_h + body_h * 0.46
    add_box("WindowFrame", (0.52, 0.07, 0.46), (0, front_y - 0.02, window_z), iron, bevel=0.008)
    add_box("WindowRecess", (0.36, 0.05, 0.30), (0, front_y - 0.045, window_z), soot, bevel=0.004)
    add_box("WindowGlow", (0.26, 0.03, 0.20), (0, front_y - 0.06, window_z - 0.01), glow, bevel=0.002)

    stack_x, stack_y = 0.18, 0.62
    stack_base_z = base_h + body_h + cap_h
    add_box("StackLower", (0.58, 0.58, 0.34), (stack_x, stack_y, stack_base_z + 0.17), stone_dark, bevel=0.014)
    add_box("StackUpper", (0.44, 0.44, 0.58), (stack_x, stack_y, stack_base_z + 0.34 + 0.29), stone, bevel=0.012)
    add_box("StackCap", (0.54, 0.54, 0.10), (stack_x, stack_y, stack_base_z + 0.97), iron, bevel=0.008)
    add_box("StackMouth", (0.28, 0.28, 0.06), (stack_x, stack_y, stack_base_z + 1.02), soot, bevel=0.004)


def build_stone_furnace():
    """Early-game pile: uneven stones, a dark mouth, no finished metal."""
    dust = material("StoneDust", (0.32, 0.28, 0.22), roughness=0.9, metallic=0.0)
    block = material("StoneBlock", (0.24, 0.21, 0.17), roughness=0.86, metallic=0.0)
    dark = material("StoneDark", (0.13, 0.11, 0.09), roughness=0.9, metallic=0.0)
    warm = material("StoneWarm", (0.36, 0.28, 0.18), roughness=0.84, metallic=0.0)
    soot = material("StoneSoot", (0.06, 0.05, 0.04), roughness=0.95, metallic=0.0)
    glow = material(
        "StoneGlow",
        (0.45, 0.16, 0.04),
        roughness=0.4,
        metallic=0.0,
        emission=(1.0, 0.34, 0.05),
        emission_strength=1.4,
    )

    add_box("Plinth", (1.68, 1.58, 0.12), (0.0, 0.02, 0.06), dark, bevel=0.01)
    # Offset courses so the pile looks stacked, not milled.
    add_box("CourseLeft", (0.78, 1.42, 0.36), (-0.40, 0.02, 0.30), block, bevel=0.012)
    add_box("CourseRight", (0.74, 1.36, 0.40), (0.42, -0.02, 0.32), dust, bevel=0.012)
    add_box("CourseBack", (1.36, 0.46, 0.32), (0.02, 0.48, 0.28), warm, bevel=0.01)
    add_box("Upper", (1.12, 1.05, 0.34), (0.04, 0.08, 0.62), block, bevel=0.014)
    add_box("Crown", (0.78, 0.70, 0.22), (0.02, 0.12, 0.86), warm, bevel=0.01)
    add_box("Cap", (0.46, 0.40, 0.12), (-0.04, 0.18, 1.02), dark, bevel=0.008)
    add_box("LooseLeft", (0.28, 0.22, 0.12), (-0.72, -0.55, 0.16), warm, bevel=0.008)
    add_box("LooseRight", (0.24, 0.20, 0.10), (0.74, -0.48, 0.14), dust, bevel=0.008)

    front_y = -0.70
    add_box("MouthFrame", (0.46, 0.08, 0.28), (0.0, front_y, 0.30), dark, bevel=0.006)
    add_box("Mouth", (0.30, 0.05, 0.16), (0.0, front_y - 0.03, 0.29), soot, bevel=0.004)
    add_box("Fire", (0.20, 0.03, 0.10), (0.0, front_y - 0.05, 0.28), glow, bevel=0.002)


def setup_ground(profile):
    # The angled camera sees more ground than the ortho frame is wide.
    size = 10.0 if profile == CHEST else 48.0
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    ground = bpy.context.object
    ground.name = "ShadowCatcher"
    ground.is_shadow_catcher = True
    return ground


def setup_render(scene, frame_tiles):
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.film_transparent = True
    scene.render.resolution_x = frame_tiles * RENDER_PX_PER_TILE
    scene.render.resolution_y = frame_tiles * RENDER_PX_PER_TILE
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.05
    scene.eevee.taa_render_samples = 48
    scene.eevee.use_shadows = True


def render_to(scene, path):
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("wrote", path)


def render_pass(scene, out, stem, working, shadow=False):
    suffix = "-shadow-raw.png" if shadow else "-raw.png"
    if not working:
        render_to(scene, out / f"{stem}{suffix}")
        return
    from buildings.miners import auger

    for i in range(AUGER_FRAMES):
        auger.pose(i / AUGER_FRAMES, shadow)
        render_to(scene, out / f"{stem}-{i:03d}{suffix}")


def entity_builders():
    from buildings.miners import auger
    from vehicles.forest_crawler import crawlers
    from buildings.furnaces import furnaces
    from buildings.miners import miners
    from buildings.furnaces import steel

    builders = {
        "crate": build_crate,
        "furnace": build_furnace,
        "stone": build_stone_furnace,
        "auger-static": auger.build,
    }
    for group in (furnaces.BUILDERS, steel.BUILDERS, miners.BUILDERS, crawlers.BUILDERS):
        duplicates = builders.keys() & group.keys()
        if duplicates:
            raise ValueError(f"duplicate builders: {duplicates}")
        builders.update(group)
    mismatch = builders.keys() ^ SUBJECTS.keys()
    if mismatch:
        raise ValueError(f"builders and subjects.py disagree: {mismatch}")
    return builders


def main():
    from textures.materials import build_swatches

    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--subject", choices=(*SUBJECTS, "swatches", "auger-working"), default="crate")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    out = args.out
    working = args.subject == "auger-working"
    if args.subject == "swatches":
        stem, profile, frame_tiles = "material-swatches", CHEST, 10
        build = build_swatches
    else:
        key = "auger-static" if working else args.subject
        subject = SUBJECTS[key]
        stem, profile = subject.stem, subject.profile
        frame_tiles = profile.frame_tiles
        build = entity_builders()[key]
    out.mkdir(parents=True, exist_ok=True)

    clear_scene()
    scene = bpy.context.scene
    setup_render(scene, frame_tiles)
    setup_world(scene)
    setup_sun(scene, profile)
    elevation = LEGACY_ELEVATION if args.subject == "swatches" else subject.elevation_deg
    setup_camera(scene, frame_tiles, elevation_deg=elevation)
    ground = setup_ground(profile)
    if working:
        scene.eevee.taa_render_samples = 24
        build(working=True)
    else:
        build()

    ground.hide_render = True
    render_pass(scene, out, stem, working)
    if args.subject == "swatches":
        return

    # Keep the model visible during the ground pass.
    # The color silhouette is subtracted later. Turn the fills off so the
    # catcher shadow is dark, and leave the sun so lit ground stays white.
    for name in ("Fill", "SideFill", "FireLight"):
        light = bpy.data.objects.get(name)
        if light is not None:
            light.data.energy = 0.0
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.06
    ground.hide_render = False
    render_pass(scene, out, stem, working, shadow=True)


if __name__ == "__main__":
    main()
