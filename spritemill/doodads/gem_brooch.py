"""Clay gem brooch with five seated sapphires.

blender.exe -b --factory-startup --python-exit-code 1 -P doodads/gem_brooch.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from textures import gems
from textures import texture_dictionary as td

OUT = ROOT / ".preview" / "gems"
SIDE_SEATS = (
    ("FrontLeft", -0.34, -0.22),
    ("FrontRight", 0.34, -0.22),
    ("BackLeft", -0.34, 0.22),
    ("BackRight", 0.34, 0.22),
)


def look_at(obj, target):
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def clay():
    mat = bpy.data.materials.new("BroochClay")
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.42, 0.42, 0.41, 1.0)
    shader.inputs["Roughness"].default_value = 0.55
    return mat


def apply(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def shade(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    obj.select_set(False)


def cut_seat(host, radius, depth, location):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=location)
    cutter = bpy.context.object
    boolean = host.modifiers.new("Seat", "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.object = cutter
    bpy.context.view_layer.objects.active = host
    host.select_set(True)
    bpy.ops.object.modifier_apply(modifier="Seat")
    bpy.data.objects.remove(cutter, do_unlink=True)
    host.select_set(False)


def make_bezel(name, radius, height, location, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=36, radius=radius, depth=height, location=location)
    bezel = bpy.context.object
    bezel.name = name
    cut_seat(bezel, radius * 0.72, height + 0.04, (location[0], location[1], location[2] + 0.01))
    td.add_bevel(bezel, 0.006, 2)
    shade(bezel)
    apply(bezel, mat)
    floor_z = location[2] - height * 0.5 + 0.008
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=radius * 0.70, depth=0.012, location=(location[0], location[1], floor_z)
    )
    seat = bpy.context.object
    seat.name = name + "Seat"
    shade(seat)
    apply(seat, mat)
    return bezel, seat, floor_z + 0.006


def build_brooch(mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.52, depth=0.07, location=(0.0, 0.0, 0.035))
    plaque = bpy.context.object
    plaque.name = "Plaque"
    plaque.scale = (1.0, 0.78, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    td.add_bevel(plaque, 0.012, 3)
    shade(plaque)
    apply(plaque, mat)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.50, minor_radius=0.028, major_segments=64, minor_segments=16,
        location=(0.0, 0.0, 0.062),
    )
    rim = bpy.context.object
    rim.name = "Rim"
    rim.scale = (1.0, 0.78, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    shade(rim)
    apply(rim, mat)

    parts = [plaque, rim]
    _, _, center_floor = make_bezel("CenterBezel", 0.20, 0.055, (0.0, 0.0, 0.078), mat)
    parts.extend([bpy.data.objects["CenterBezel"], bpy.data.objects["CenterBezelSeat"]])

    side_floors = {}
    for name, x, y in SIDE_SEATS:
        bezel, seat, floor = make_bezel(name + "Bezel", 0.092, 0.042, (x, y, 0.074), mat)
        parts.extend([bezel, seat])
        side_floors[name] = (x, y, floor)
    return parts, center_floor, side_floors


def seat_sapphires(center_floor, side_floors, mat):
    stones = []
    hero_r = 0.128
    hero = gems.round_brilliant(
        "CenterBrilliant",
        radius=hero_r,
        location=(0.0, 0.0, center_floor + hero_r * 0.82),
        rotation_z=math.radians(18),
    )
    stones.append(hero)

    x, y, floor = side_floors["FrontLeft"]
    small_r = 0.062
    stones.append(gems.round_brilliant(
        "FrontLeftBrilliant",
        radius=small_r,
        location=(x, y, floor + small_r * 0.82),
        rotation_z=math.radians(-22),
    ))

    x, y, floor = side_floors["FrontRight"]
    stones.append(gems.hex_crystal(
        "FrontRightCrystal",
        radius=0.048,
        height=0.22,
        location=(x, y, floor),
        rotation_z=math.radians(14),
    ))

    x, y, floor = side_floors["BackLeft"]
    stones.append(gems.emerald_cut(
        "BackLeftStep",
        length=0.108,
        width=0.074,
        location=(x, y, floor + 0.040),
        rotation_z=math.radians(18),
    ))

    x, y, floor = side_floors["BackRight"]
    stones.append(gems.rough_crystal(
        "BackRightRough",
        radius=0.056,
        location=(x, y, floor),
        rotation_z=math.radians(28),
    ))

    for stone in stones:
        apply(stone, mat)
    return stones


def setup_scene():
    scene = bpy.context.scene
    td.clear_scene()
    td.setup_render(scene, "CYCLES")
    scene.cycles.samples = 128
    scene.cycles.use_denoising = True
    scene.view_settings.exposure = 0.0
    td.setup_world(scene)
    td.setup_lights(scene)
    td.setup_ground()

    cam_data = bpy.data.cameras.new("BroochCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 1.85
    cam = bpy.data.objects.new("BroochCam", cam_data)
    scene.collection.objects.link(cam)
    elev = math.radians(50.0)
    dist = 4.6
    cam.location = (0.10, -dist * math.cos(elev), dist * math.sin(elev) + 0.06)
    look_at(cam, (0.0, 0.0, 0.08))
    scene.camera = cam
    return scene


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    scene = setup_scene()
    host = clay()
    _, center_floor, side_floors = build_brooch(host)
    seat_sapphires(center_floor, side_floors, gems.gem_material("gem-sapphire"))
    path = OUT / "brooch-sapphire.png"
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    print("wrote", path)
    blend = OUT / "sapphire-brooch.blend"
    hero = bpy.data.objects.get("CenterBrilliant")
    if hero is not None:
        bpy.ops.object.select_all(action="DESELECT")
        hero.select_set(True)
        bpy.context.view_layer.objects.active = hero
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.shading.type = "MATERIAL"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend))
    print("wrote", blend)


if __name__ == "__main__":
    main()
