"""Render the gem comparison assembly.

blender.exe -b --factory-startup --python-exit-code 1 -P textures/studies/gem_review.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from textures import gems
from textures import texture_dictionary as td

OUT = ROOT / ".preview" / "gems"


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def enable_cycles_device(scene):
    scene.cycles.device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.refresh_devices()
        for device_type in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = device_type
            except TypeError:
                continue
            usable = [d for d in prefs.devices if d.type == device_type]
            if usable:
                for device in prefs.devices:
                    device.use = device.type in {device_type, "CPU"}
                scene.cycles.device = "GPU"
                print("cycles device", device_type)
                return
    except Exception as exc:
        print("cycles GPU unavailable", exc)
    print("cycles device CPU")


def setup_scene(ortho_scale=1.92, target=(0.0, 0.0, 0.16), elev_deg=50.0):
    scene = bpy.context.scene
    td.clear_scene()
    scene.render.engine = "CYCLES"
    scene.render.film_transparent = False
    scene.render.resolution_x = 840
    scene.render.resolution_y = 560
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.cycles.samples = 128
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.glossy_bounces = 4
    enable_cycles_device(scene)
    td.setup_world(scene)
    td.setup_lights(scene)

    cam_data = bpy.data.cameras.new("GemCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho_scale
    cam = bpy.data.objects.new("GemCam", cam_data)
    scene.collection.objects.link(cam)
    elev = math.radians(elev_deg)
    dist = 5.0
    cam.location = (0.08, -dist * math.cos(elev), dist * math.sin(elev) + 0.10)
    look_at(cam, target)
    scene.camera = cam

    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0.0, 0.0, 0.0))
    ground = bpy.context.object
    ground.name = "Ground"
    mat = bpy.data.materials.new("GemGround")
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.07, 0.072, 0.078, 1.0)
    shader.inputs["Roughness"].default_value = 0.42
    shader.inputs["Specular IOR Level"].default_value = 0.4
    ground.data.materials.append(mat)

    bpy.ops.mesh.primitive_plane_add(size=6.0, location=(0.0, 1.55, 1.4))
    backdrop = bpy.context.object
    backdrop.name = "Backdrop"
    backdrop.rotation_euler[0] = math.radians(90)
    back = bpy.data.materials.new("GemBackdrop")
    back.use_nodes = True
    back_shader = back.node_tree.nodes["Principled BSDF"]
    back_shader.inputs["Base Color"].default_value = (0.28, 0.31, 0.34, 1.0)
    back_shader.inputs["Roughness"].default_value = 0.85
    backdrop.data.materials.append(back)
    return scene


def build_assembly():
    hero = gems.round_brilliant(
        "HeroBrilliant", radius=0.30, location=(0.04, -0.02, 0.250), rotation_z=math.radians(18)
    )
    companion = gems.round_brilliant(
        "CompanionBrilliant", radius=0.17, location=(-0.42, -0.22, 0.143), rotation_z=math.radians(-24)
    )
    crystal = gems.hex_crystal(
        "HexCrystal", radius=0.13, height=0.50, location=(0.42, 0.18, 0.0), rotation_z=math.radians(12)
    )
    return [hero, companion, crystal]


def build_icosphere_assembly():
    """Large triangulated sphere, partly covered by the two side stones."""
    sphere = gems.icosphere(
        "FacetSphere", radius=0.48, subdivisions=3, location=(0.02, 0.08, 0.48), rotation_z=math.radians(18)
    )
    companion = gems.round_brilliant(
        "CompanionBrilliant", radius=0.17, location=(-0.27, -0.37, 0.143), rotation_z=math.radians(-24)
    )
    crystal = gems.hex_crystal(
        "HexCrystal", radius=0.13, height=0.50, location=(0.34, -0.42, 0.0), rotation_z=math.radians(12)
    )
    return [sphere, companion, crystal]


def render_one(key, builder, assembly="icosphere", *, output_dir=OUT):
    if assembly == "icosphere":
        scene = setup_scene(ortho_scale=2.24, target=(0.0, -0.06, 0.26), elev_deg=42.0)
        parts = build_icosphere_assembly()
        path = output_dir / f"{key}.png"
    else:
        scene = setup_scene()
        parts = build_assembly()
        path = output_dir / f"{key}-brilliant.png"
    mat = builder()
    for part in parts:
        gems.apply_mat(part, mat)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("wrote", path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    assembly = "icosphere"
    if args and args[0] in {"icosphere", "brilliant"}:
        assembly = args[0]
        args = args[1:]
    wanted = args
    jobs = [("gem-clay", gems.clay)]
    jobs.extend((key, lambda key=key: gems.gem_material(key)) for key in gems.GEMS)
    if wanted:
        jobs = [job for job in jobs if job[0] in wanted]
        missing = set(wanted) - {job[0] for job in jobs}
        if missing:
            raise SystemExit(f"unknown gem keys: {sorted(missing)}")
    for key, builder in jobs:
        render_one(key, builder, assembly=assembly)


if __name__ == "__main__":
    main()
