"""Run blender -b -t 6 --factory-startup -P textures/studies/cast_iron_review.py to refresh the review."""
import sys
from pathlib import Path
from math import radians
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core.paths import DOCS
from textures import materials
from core import rig
from textures import texture_dictionary as td
from doodads.geneva import station_table
from doodads.mount import mount
from core.ironwork import Iron
from core.subjects import MINER


def render(key):
    scene = bpy.context.scene
    rig.clear_scene()
    rig.setup_render(scene, 3)
    rig.setup_world(scene)
    rig.setup_sun(scene, MINER)
    rig.setup_camera(scene, 3, elevation_deg=rig.LEGACY_ELEVATION)
    scene.camera.data.ortho_scale = 2.25
    scene.render.resolution_x, scene.render.resolution_y = 864, 576
    scene.eevee.taa_render_samples = 16
    palette = Iron()
    if key != "original":
        palette.iron = materials.cast_iron(key)
    machine = mount(station_table(), palette)
    machine.root.rotation_euler.z = radians(14)
    machine.pose(0)
    rig.render_to(scene, out / f"{key}-drive.png")
    scene.render.resolution_x, scene.render.resolution_y = 144, 96
    rig.render_to(scene, out / f"{key}-sprite.png")
    builder = materials.hammered_iron if key == "original" else lambda: materials.cast_iron(key)
    td.render_hero_entry(out, key, builder, "BLENDER_EEVEE_NEXT")


out = DOCS / "studies" / "cast-iron"
out.mkdir(exist_ok=True)
for key in ("sand", "oxide", "oil", "original"):
    render(key)
