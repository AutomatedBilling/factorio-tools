"""Render the small clay paw in the same light as the handcar."""
from pathlib import Path
import sys
import bpy

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from core import rig
from core.subjects import CRAWLER

rig.clear_scene()
scene = bpy.context.scene
rig.setup_render(scene, 1)
rig.setup_world(scene)
rig.setup_sun(scene, CRAWLER)
rig.setup_camera(scene, .5, elevation_deg=45)
for obj in scene.objects:
    if obj.type == "LIGHT":
        obj.data.color = (1,1,1)
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (1,1,1,1)
source = root / "examples/doodads/railway-dogs/railway-lookout-color.blend"
with bpy.data.libraries.load(str(source)) as (_, dst):
    dst.materials = ["clay-ivory"]
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=.143)
ball = bpy.context.object
ball.scale = (1.02, .99, .96)
ball.data.materials.append(dst.materials[0])
bpy.ops.object.shade_smooth()
scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.render.resolution_x = scene.render.resolution_y = 32
scene.render.resolution_percentage = 100
scene.render.filepath = str(root.parents[1] / "mods/gromit-engine/graphics/handcar/paw.png")
bpy.ops.render.render(write_still=True)

