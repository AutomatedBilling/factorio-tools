"""Blender -b --factory-startup -P doodads/hinged_finishes.py"""
import sys
from pathlib import Path
from math import radians
from mathutils import Matrix
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doodads.horizontal_bellows import OUT, build
from textures import materials
from textures.studies.flex_review import finish
from core import rig


def skin(key):
    mat = finish(key, revision=2 if key == "L2" else 1)
    tree = mat.node_tree
    rest = tree.nodes.new("ShaderNodeAttribute")
    rest.attribute_name = "fold_rest"
    for link in list(tree.links):
        if link.from_node.type == "TEX_COORD":
            tree.links.new(rest.outputs["Vector"], link.to_socket)
    return mat


def prepare(pose, oak=False, rest=None):
    scene = build("hinged", pose)
    scene.eevee.taa_render_samples = 32
    chamber = bpy.data.objects["Fan folds"]
    if rest is None:
        rest = [v.co.copy() for v in chamber.data.vertices]
    attr = chamber.data.attributes.new("fold_rest", "FLOAT_VECTOR", "POINT")
    assert len(attr.data) == len(rest)
    for i, point in enumerate(rest):
        attr.data[i].vector = point
    wood = materials.wood("wood-oak" if oak else "wood-birch")
    iron = materials.sand_cast_iron()
    steel = materials.bare_steel()
    for obj in scene.objects:
        if obj.type != "MESH" or obj == chamber:
            continue
        name = obj.name.split(".")[0]
        if name == "Board":
            # Undo the baked board pose locally to keep the wood grain rigid.
            if max(v.co.z for v in obj.data.vertices) > -.31:
                rotation = Matrix.Rotation(radians(-35+25*pose), 4, "Y")
                transform = Matrix.Translation((-.65,0,-.315)) @ rotation
                obj.data.transform(transform.inverted())
                obj.matrix_basis = transform
            mat = wood
        elif name in ("Drive pin", "Hinge pin", "Rivet"):
            mat = steel
        else:
            mat = iron
        obj.data.materials[0] = mat
    return scene, chamber, rest


def render(oak=False):
    folder = OUT / "finishes"
    folder.mkdir(exist_ok=True, parents=True)
    rest = None
    for pose in (0, 1):
        scene, chamber, rest = prepare(pose, oak, rest)
        for key in (("L2",) if oak else ("L2","R1","R3")):
            chamber.data.materials[0] = skin(key)
            stem = "oak" if oak else key
            rig.render_to(scene, folder / f"{stem}-{pose}.png")


if __name__ == "__main__":
    render(oak="--oak" in sys.argv)
