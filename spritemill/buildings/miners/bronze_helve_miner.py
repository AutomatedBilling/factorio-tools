"""Bronze refinish of Helve miner V1. Leaves the iron builder and output unchanged.

blender.exe -b --factory-startup --python-exit-code 1 -P buildings/miners/bronze_helve_miner.py
blender.exe -b --factory-startup --python-exit-code 1 -P buildings/miners/bronze_helve_miner.py -- animate
blender.exe -b --factory-startup --python-exit-code 1 -P buildings/miners/bronze_helve_miner.py -- closeup
"""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from core import rig
from core.paths import PREVIEW
from core.subjects import CHEST
from buildings.miners import helve_miner as miner
from textures import materials as mat

OUT = PREVIEW / "bronze-helve-miner"
OUT.mkdir(parents=True, exist_ok=True)

FRESH_PARTS = {
    "Shaft", "Cam extension", "Clevis pin", "Axle", "Stud",
    "Cam track", "Follower roller", "Trip nose", "Washer",
    "Spring cup", "Raised lip",
    "Through bolt", "Pivot nut", "Key nut", "Retainer", "Bolt", "Rivet", "Crown pin",
}
PATINA_PARTS = {"Ground staple"}
PICK = "Forged pick"
SPRING = "Compression spring"
# Fresh and patina keep the first-still host scales. Weathered is 4x larger
# than that first still so the hammer pattern can read in game.
HOST_SCALE = 2.4
WEATHERED_SCALE = HOST_SCALE / 4
D_SKY = {"bronze-fresh": 0.06, "bronze-weathered": 0.022, "bronze-patina": 0.0}


def host_bronze(key, scale=HOST_SCALE):
    material = mat.bronze(key)
    for node in material.node_tree.nodes:
        if node.type == "MAPPING":
            current = node.inputs["Scale"].default_value
            node.inputs["Scale"].default_value = tuple(value * scale for value in current)
        if node.type == "BSDF_PRINCIPLED" and not node.inputs["Emission Strength"].is_linked:
            node.inputs["Emission Strength"].default_value = D_SKY[key]
    return material


def polished_bronze():
    """Smooth contact bronze with no hammer maps."""
    material = bpy.data.materials.new("Polished bronze")
    material.use_nodes = True
    shader = material.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (.78, .52, .24, 1)
    shader.inputs["Metallic"].default_value = .96
    shader.inputs["Roughness"].default_value = .13
    shader.inputs["Emission Strength"].default_value = .06
    shader.inputs["Emission Color"].default_value = (.82, .68, .42, 1)
    return material


def bronze_edge_wear(base):
    """Keep the V1 pick gradients, and polish the worn ends as fresh bronze."""
    metal = mat.polished_edge_wear(base, axis="Z", low=(-1.25, 7), high=(.87, 22))
    for node in metal.node_tree.nodes:
        if node.type != "BSDF_PRINCIPLED":
            continue
        if abs(node.inputs["Metallic"].default_value - .78) < .001 and abs(node.inputs["Roughness"].default_value - .36) < .001:
            node.inputs["Base Color"].default_value = (.86, .62, .30, 1)
            node.inputs["Metallic"].default_value = .96
            node.inputs["Roughness"].default_value = .12
            node.inputs["Emission Strength"].default_value = .06
            color = node.inputs["Emission Color"]
            if color.is_linked and color.links[0].from_node.type == "VALTORGB":
                ramp = color.links[0].from_node.color_ramp
                ramp.elements[0].color = (0.18, 0.10, 0.04, 1)
                ramp.elements[1].color = (0.92, 0.78, 0.48, 1)
    return metal


def finish_bronze(unit):
    weathered = mat.moving_surface(host_bronze("bronze-weathered", scale=WEATHERED_SCALE))
    fresh = mat.moving_surface(host_bronze("bronze-fresh"))
    polished = polished_bronze()
    # Staples sample a small object-space window. A tighter patina scale lets
    # the thin wire cross enough of the map for a green island to land.
    patina = mat.moving_surface(host_bronze("bronze-patina", scale=3.2))
    spring = mat.moving_surface(host_bronze("bronze-fresh"), rest_attribute="wire_rest")
    pick = bronze_edge_wear(weathered)
    assigned = []
    for obj in unit.root.children_recursive:
        if obj.type != "MESH":
            continue
        name = obj.name.split(".")[0]
        if name == PICK:
            metal = pick
        elif name == SPRING:
            metal = spring
        elif name == "Cam track":
            metal = polished
        elif name in PATINA_PARTS:
            metal = patina
        elif name in FRESH_PARTS:
            metal = fresh
        else:
            metal = weathered
        assigned.append(name)
        for slot in obj.material_slots:
            slot.link = "OBJECT"
            slot.material = fresh if slot != obj.material_slots[0] and name == "Helve" else metal
        if name in {"Front sill", "Leg", "Cast rib", "Socket", "Binding", "Haft", "Shoe", "Sill", "Crown"}:
            obj.data.materials.append(fresh)
            for mod in obj.modifiers:
                if mod.type == "BEVEL":
                    mod.material = len(obj.material_slots) - 1
        if name == "Toothed rim" and len(obj.material_slots) > 1:
            obj.material_slots[1].material = fresh
    print("bronze parts", ", ".join(sorted(set(assigned))))


def render_still(label, finish):
    rig.clear_scene()
    scene = bpy.context.scene
    rig.setup_render(scene, 4)
    rig.setup_world(scene)
    rig.setup_sun(scene, CHEST)
    rig.setup_camera(scene, 4)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    unit = miner.construct("D", revised=True)
    miner.verify(unit)
    finish(unit)
    miner.contrast_study(scene, unit)
    for phase, pose in ((.125, "strike"), (0, "lift")):
        unit.pose(phase)
        bpy.context.view_layer.update()
        rig.render_to(scene, OUT / f"{label}-{pose}.png")


def animate_bronze():
    """Render the approved V1 four-way cycle with the still-02 bronze finishes."""
    miner.OUT = OUT
    rig.clear_scene()
    scene = bpy.context.scene
    rig.setup_render(scene, 4)
    rig.setup_world(scene)
    rig.setup_sun(scene, CHEST)
    rig.setup_camera(scene, 4)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    unit = miner.construct("D", revised=True)
    miner.verify(unit)
    finish_bronze(unit)
    miner.contrast_study(scene, unit)
    basis = unit.root.matrix_basis.copy()
    for direction, angle in (("south", 0), ("east", 90), ("north", 180), ("west", -90)):
        if "only" in sys.argv and direction not in sys.argv:
            continue
        unit.root.matrix_basis = Matrix.Rotation(radians(angle), 4, "Z") @ basis
        miner.working_cycle(scene, unit, direction, "check" in sys.argv)


def render_closeup():
    """South close-up at 4x the four-way raw size. Leaves accepted drafts intact."""
    closeup = OUT / "closeup"
    miner.OUT = closeup
    closeup.mkdir(parents=True, exist_ok=True)
    rig.clear_scene()
    scene = bpy.context.scene
    rig.setup_render(scene, 4)
    rig.setup_world(scene)
    rig.setup_sun(scene, CHEST)
    rig.setup_camera(scene, 4)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    unit = miner.construct("D", revised=True)
    miner.verify(unit)
    finish_bronze(unit)
    miner.contrast_study(scene, unit)
    miner.working_cycle(scene, unit, "south", size=2048, samples=12)


def main():
    if "closeup" in sys.argv:
        render_closeup()
        return
    if "animate" in sys.argv:
        animate_bronze()
        return
    if "bronze" not in sys.argv:
        render_still("iron", miner.finish)
    render_still("bronze", finish_bronze)


if __name__ == "__main__":
    main()
