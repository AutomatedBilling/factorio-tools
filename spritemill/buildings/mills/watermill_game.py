"""Blender 4.4 -b --factory-startup -P buildings/mills/watermill_game.py"""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import bpy
from core import rig, subjects
from buildings.mills import wood_mills as mill
from buildings.mills.mill_finishes import dress, PALETTES

for key in PALETTES:
    rig.clear_scene()
    scene = bpy.context.scene
    mill.clay = rig.material("Clay",(.46,)*3)
    mill.water("W1")
    dress(key, mill.box, mill.rod)
    for obj in list(scene.objects):
        obj.location.rotate(mill.turn)
        obj.rotation_euler.rotate(mill.turn)
    rig.setup_render(scene,6)
    rig.setup_world(scene)
    rig.setup_camera(scene,6, elevation_deg=rig.LEGACY_ELEVATION).location.z += 1.16
    scene.render.resolution_x = scene.render.resolution_y = 768
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value = .24
    lamps = []
    for pos, energy, size in [((-3,-4,6),475,3),((3,2,5),310,2.5)]:
        bpy.ops.object.light_add(type="AREA",location=pos)
        lamp = bpy.context.object
        lamp.data.energy, lamp.data.size = energy, size
        rig.look_at(lamp,(0,0,1))
        lamps.append(lamp)
    rig.render_to(scene,mill.OUT/(key+"-raw.png"))
    if key == "birch":
        for lamp in lamps:
            lamp.hide_render = True
        scene.render.engine = "BLENDER_EEVEE_NEXT"
        scene.view_settings.view_transform = "Standard"
        rig.setup_sun(scene,subjects.ELECTRIC)
        for name in ("Fill","SideFill"):
            bpy.data.objects[name].hide_render = True
        rig.setup_ground(rig.CHEST)
        rig.render_to(scene,mill.OUT/"ground.png")
