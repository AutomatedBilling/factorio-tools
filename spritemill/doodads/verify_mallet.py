"""Run with Blender from the Sprite Mill directory."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bpy
from mathutils.bvhtree import BVHTree
from core import rig
from doodads.helve import STUDIES
from doodads.mount import mount
from core.ironwork import Clay

rig.clear_scene()
machine = mount(STUDIES["helve-saddle"], Clay())
graph = bpy.context.evaluated_depsgraph_get()
objects = [o for o in bpy.context.scene.objects if o.type == 'MESH']
def tree(o):
    mesh = o.evaluated_get(graph).data
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in mesh.vertices],
                               [tuple(f.vertices) for f in mesh.polygons])
static = {o:tree(o) for o in objects if o.parent==machine.root and o!=machine.springs[0].obj}
hits = {}
for i in range(129):
    machine.pose(i/128)
    bpy.context.view_layer.update()
    if not i:
        start = [o.matrix_world.copy() for o in objects]
    trees = dict(static)
    for o in objects:
        if o in static:
            continue
        t = tree(o)
        for other,b in trees.items():
            if o.parent!=other.parent and b.overlap(t):
                hits.setdefault((o.name,other.name),[]).append(i)
        trees[o] = t
for pair, poses in hits.items():
    print(pair, min(poses),max(poses),len(poses))
error = max(abs(a-b) for o,m in zip(objects,start) for row,s in zip(o.matrix_world,m) for a,b in zip(row,s))
print("Loop error", error)
assert error < .00001
