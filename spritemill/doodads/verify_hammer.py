"""Report mesh contacts between distinct rigid parts in the raised and strike poses."""
import sys
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doodads.hammer import STUDIES
from doodads.mount import mount
from core.ironwork import Clay
from core import rig

from math import pi
from doodads.hammer import STROKE


def check(name, part, strike):
    rig.clear_scene()
    machine = mount(part, Clay())
    machine.pose(0)
    if strike:
        body = machine.children.get("bed", machine)
        if "drive" in body.children:
            body.children["drive"].root.rotation_euler.y = pi
        if "guide" in body.children:
            body.children["guide"].root.location.z = -STROKE
        else:
            arm = body.children["pivot"]
            from mathutils import Matrix
            arm.root.matrix_basis = Matrix.Translation((-.55, 0, 0))
            arm.children["seat"].root.matrix_basis = Matrix.Translation((-.68, 0, -.16))
        for spring in body.springs:
            spring.pose()
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = []
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH':
            continue
        mesh = obj.evaluated_get(graph).data
        tree = BVHTree.FromPolygons([obj.matrix_world @ v.co for v in mesh.vertices],
                                   [tuple(f.vertices) for f in mesh.polygons])
        for other, previous in meshes:
            if obj.parent != other.parent and tree.overlap(previous):
                print(name, obj.name, other.name)
        meshes.append((obj, tree))
    print(name, len(meshes), "meshes checked")


for name, part in STUDIES.items():
    check(name + " raised", part, False)
    check(name + " strike", part, True)
