"""Transparent passenger frames, projected like the native rolling stock."""
import sys
from math import tau
from pathlib import Path
import bpy
from mathutils import Matrix
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core import rig
from core.subjects import CRAWLER
from vehicles.gromit_engine.passenger import add_passenger

for pose in ("nap", "ready"):
    if '--ready-only' in sys.argv and pose != 'ready':
        continue
    rig.clear_scene()
    scene = bpy.context.scene
    rig.setup_render(scene, 2)
    rig.setup_world(scene)
    rig.setup_sun(scene, CRAWLER)
    camera = rig.setup_camera(scene, 2, elevation_deg=45)
    camera.location.z += .25 * 2**.5
    for obj in scene.objects:
        if obj.type == "LIGHT":
            obj.data.color = (1,1,1)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (1,1,1,1)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    scene.render.resolution_x = scene.render.resolution_y = 128
    scene.render.resolution_percentage = 100
    parts = add_passenger(scene, ROOT, pose == "ready")
    folder = ROOT / ".preview/gromit-engine/passengers" / pose
    folder.mkdir(parents=True, exist_ok=True)
    for i in range(256):
        mat = Matrix.Rotation(-tau*(.25+i/256),4,"Z") @ Matrix.Translation((2.32,0,-1.057))
        for part in parts:
            part.matrix_world = mat
        scene.render.filepath = str(folder / f"{i:03}.png")
        bpy.ops.render.render(write_still=True)
