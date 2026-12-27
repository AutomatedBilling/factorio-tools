"""Check distinct rigid groups, including evaluated bevels, for intersecting faces.

Run blender -b --factory-startup --python-exit-code 1 -P doodads/verify_slider_crank.py.
A sampled triangle test supplements the linkage and bore checks in test_slider_crank.
"""
import sys
from pathlib import Path
from math import tau
from collections import defaultdict
import bpy
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from doodads.slider_crank import STUDIES, DESIGNS
from doodads.mount import mount
from core.ironwork import Clay
from core import rig


class Shell:
    def __init__(self, root, deps):
        self.root=root
        self.points=[]
        self.polys=[]
        self.owners=[]
        inv=root.matrix_world.inverted()
        for obj in root.children:
            if obj.type!='MESH':continue
            evaluated=obj.evaluated_get(deps)
            mesh=evaluated.to_mesh()
            transform=inv@obj.matrix_world
            base=len(self.points)
            self.points.extend(transform@v.co for v in mesh.vertices)
            mesh.calc_loop_triangles()
            for t in mesh.loop_triangles:
                self.polys.append(tuple(base+k for k in t.vertices))
                self.owners.append(obj.name)
            evaluated.to_mesh_clear()
        assert self.points, root.name
        self.index=None

    def build(self):
        mx=self.root.matrix_world
        self.index=BVHTree.FromPolygons([mx@x for x in self.points],self.polys,all_triangles=True)


def verify(key):
    rig.clear_scene()
    design=DESIGNS[key]
    fixture=mount(STUDIES[key],Clay())
    machine=fixture.children['mount']
    crank=machine.children['axle']
    ram=machine.children['track']
    rod=crank.children['throw']
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    groups=[Shell(p.root,deps) for p in (machine, crank, rod, ram)]
    groups[0].build()
    start=[g.root.matrix_world.copy() for g in groups]
    issues=defaultdict(list)
    angles=[('pose',0)]+[(str(i),i/360-design.phase) for i in range(360)]
    angles.extend(('dead'+str(j),a/tau-design.phase) for j,a in enumerate(design.dead_centers))
    for label,phase in angles:
        fixture.pose(phase%1)
        bpy.context.view_layer.update()
        for g in groups[1:]:g.build()
        for i,a in enumerate(groups):
            for b in groups[i+1:]:
                hits=a.index.overlap(b.index)
                if hits:
                    for pair in {(a.owners[u],b.owners[v]) for u,v in hits}:
                        issues[pair].append(label)
    fixture.pose(1)
    bpy.context.view_layer.update()
    error=max(abs(u-v) for g,mat in zip(groups,start) for a,b in zip(g.root.matrix_world,mat) for u,v in zip(a,b))
    print('MESH',key,len(angles),'poses',sum(len(g.polys) for g in groups),'triangles',len(issues),'colliding pairs','wrap',error,flush=True)
    for pair,labels in sorted(issues.items()):
        print('HIT',pair,len(labels),'at',labels[:6],labels[-3:],flush=True)
    return not issues and error<1e-5


if __name__=='__main__':
    results=[verify(key) for key in STUDIES]
    assert all(results), 'Inspect cross-link interference'
