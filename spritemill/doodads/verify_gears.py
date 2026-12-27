"""Run with Blender --background --factory-startup -P doodads/verify_gears.py."""
import sys
from pathlib import Path
from itertools import combinations

import bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doodads.gears import STUDIES, gear_pair
from doodads.mount import mount
from core.ironwork import Clay
from core import rig


def check(name, part):
    rig.clear_scene()
    model = mount(part.joints[0].child if name.startswith("gear-corner") else part, Clay())
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    groups = [model, *model.children.values()]
    geometry = []
    for group in groups:
        shapes = []
        for obj in group.root.children:
            if obj.type == "MESH":
                data = obj.evaluated_get(graph).data
                shapes.append((obj.name, [obj.matrix_local @ v.co for v in data.vertices],
                               [tuple(f.vertices) for f in data.polygons]))
        geometry.append(shapes)
    for wheel in geometry[1:]:
        spokes = [label for label, _, _ in wheel if label.startswith("Spoke")]
        assert len(spokes) == 6, (name, spokes)
    hits = set()
    # Exercise the actual mounted drives at every exported pose plus
    # fine samples over one tooth pitch, including the closing pose.
    drive = model.part.joints[0].motion
    teeth = model.part.joints[0].child.build.args[1]
    count = 32*max(abs(j.motion.turns) for j in model.part.joints)
    phases = [i/count for i in range(count+1)]
    phases.extend(i/(48*teeth*drive.turns) for i in range(49))
    for phase in phases:
        model.pose(phase)
        trees = []
        for group, shapes in zip(groups, geometry):
            world = group.root.matrix_basis
            trees.append([(label, BVHTree.FromPolygons([world @ v for v in verts], faces))
                          for label, verts, faces in shapes])
        for left, right in combinations(trees, 2):
            for a, x in left:
                for b, y in right:
                    if x.overlap(y):
                        hits.add((a,b))
    print(name, hits)
    return hits


results = [check(name, part) for name, part in STUDIES.items()]
results.append(check("large", gear_pair(1.5, .6, 30, 12, "coplanar")))
assert not any(results)
