"""Render reusable finishes on the dictionary's comparison assembly."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from textures import materials
from textures import texture_dictionary as td
from textures.machined_steel import steel
from textures.weathered_steel import weathered
from textures.studies.flex_review import finish

builders = {
    **materials.BUILDERS,
    "leather-l1": lambda: finish("L1"),
    "leather-l2": lambda: finish("L2", revision=2),
    "leather-l3": lambda: finish("L3"),
    "rubber-r1": lambda: finish("R1"),
    "rubber-r2": lambda: finish("R2"),
    "rubber-r3": lambda: finish("R3"),
    "sand-a1": lambda: materials.cast_iron(sand_contrast=.65),
    "sand-a2": lambda: materials.cast_iron(sand_contrast=.35),
    "sand-a3": lambda: materials.cast_iron(sand_contrast=.35, fine_grain=True),
    "metal-b1": lambda: materials.cast_iron(sand_contrast=.22, sand_response="matte"),
    "metal-b2": lambda: materials.cast_iron(sand_contrast=.22, sand_response="soft"),
    "metal-b3": lambda: materials.cast_iron(sand_contrast=.22, sand_response="rubbed"),
    "cast-sand": lambda: materials.cast_iron("sand"),
    "cast-oxide": lambda: materials.cast_iron("oxide"),
    "cast-oil": lambda: materials.cast_iron("oil"),
    "ground-steel": lambda: steel("s1"),
    "turned-steel": lambda: steel("s2"),
    "mill-scale": lambda: weathered("w1"),
    "seam-oxidation": lambda: weathered("w2"),

}


def wire_sample():
    # The stationary mesh is its own undeformed rest pose.
    import bpy
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            rest = obj.data.attributes.new("wire_rest", "FLOAT_VECTOR", "POINT")
            for vertex in obj.data.vertices:
                rest.data[vertex.index].vector = vertex.co
    return materials.honed_wire()


builders["honed-wire"] = wire_sample
keys = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else builders
for key in keys:
    td.render_hero_entry(HERE / "renders", key, builders[key], "BLENDER_EEVEE_NEXT")
