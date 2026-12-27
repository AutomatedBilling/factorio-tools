"""Reusable bare bellows. Blender -b --factory-startup -P doodads/plain_bellows.py"""
import sys
from math import cos, sin, radians, tau
from pathlib import Path

import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import rig
from core.subjects import MINER
from doodads import horizontal_bellows as hb, bellows_drives as hardware
from doodads.hinged_finishes import skin
from textures import materials
from doodads.bellows_surface import surface

KINDS = ("square", "round", "hinged")
PIVOT = Matrix.Translation((-.65, 0, -.315))


class Bellows:
    """Host owns root placement. All geometry and surface data are instance-local."""

    def __init__(self, kind, *, parent=None, rubber=None, boards=None, casting=None, pins=None):
        if kind not in KINDS:
            raise ValueError(kind)
        self.kind = kind
        self.root = bpy.data.objects.new("Bellows " + kind, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.root.parent = parent
        self.mover = bpy.data.objects.new("Moving end", None)
        bpy.context.scene.collection.objects.link(self.mover)
        self.mover.parent = self.root
        iron = casting or materials.moving_surface(materials.sand_cast_iron())
        steel = pins or materials.moving_surface(materials.bare_steel())
        self.outlet = (-1.04, 0, -.315) if kind == "hinged" else (-1, 0, 0)
        # Limit the original study helpers' construction context to this call.
        saved = [(m,k,getattr(m,k,None)) for m,k in
                 ((hb,"root"),(hb,"clay"),(hardware,"iron"),(hardware,"steel"))]
        try:
            hb.root, hb.clay = self.root, iron
            hardware.iron, hardware.steel = iron, steel
            if kind == "hinged":
                hb.hinged(0, plain=True)
                moving = hardware.hinge(radians(35))
                wood = boards or materials.moving_surface(materials.wood("wood-birch"))
            else:
                hb.linear(kind=="square",0,plain=True)
                moving = set()
            self.fold = hb.loft("Pressure folds", surface(kind,0,0), smooth=True)
        finally:
            for module, name, value in saved:
                setattr(module,name,value)
        for obj in self.root.children:
            if obj.type != "MESH" or obj == self.fold:
                continue
            name = obj.name.split(".")[0]
            if kind != "hinged" and obj.location.x > 0:
                moving.add(obj)
            if name == "Board":
                obj.data.materials[0] = wood
                if max(v.co.z for v in obj.data.vertices) > -.31:
                    local = PIVOT @ Matrix.Rotation(radians(-35),4,"Y")
                    obj.data.transform(local.inverted())
                    obj.matrix_basis = local
                    moving.add(obj)
            if name in ("Cross strap","Rivet"):
                moving.add(obj)
            if name in ("Rivet","Clamp bolt"):
                obj.data.materials[0] = steel
        for obj in moving:
            obj.parent = self.mover
        mesh = self.fold.data
        attr = mesh.attributes.new("fold_rest","FLOAT_VECTOR","POINT")
        for v in mesh.vertices:
            attr.data[v.index].vector = v.co
        mesh.materials[0] = rubber or skin("R3")
        self.compress(0)

    def compress(self, amount, pressure=0.0):
        """0 open, 1 compressed. Only hinged folds respond to pressure, which ranges from -1 inward to +1 outward."""
        if not 0 <= amount <= 1:
            raise ValueError(amount)
        if not -1 <= pressure <= 1:
            raise ValueError(pressure)
        rows = surface(self.kind, amount, pressure)
        if self.kind == "hinged":
            self.mover.matrix_basis = PIVOT @ Matrix.Rotation(radians(25*amount),4,"Y") @ PIVOT.inverted()
        else:
            self.mover.location.x = -.66*amount
        mesh = self.fold.data
        mesh.vertices.foreach_set("co",[c for row in rows for pt in row for c in pt])
        mesh.update()

    def pose(self, phase):
        angle = tau*(phase % 1)
        self.compress(.5-.5*cos(angle), sin(angle))


def render(kind, frames=40):
    rig.clear_scene()
    scene = bpy.context.scene
    rig.setup_render(scene,3)
    scene.eevee.taa_render_samples = 16
    rig.setup_world(scene)
    rig.setup_sun(scene,MINER)
    rig.setup_camera(scene,3, elevation_deg=rig.LEGACY_ELEVATION)
    part = Bellows(kind)
    part.root.rotation_euler.z = radians(14)
    folder = hb.OUT / "pressure" / kind
    folder.mkdir(parents=True,exist_ok=True)
    mesh = part.fold.data
    rest = [tuple(v.co) for v in mesh.vertices]
    for i in range(frames+1):
        part.pose(i/frames)
        if kind != "hinged":
            for vertex, (_, y, z) in zip(mesh.vertices, rest):
                assert (vertex.co.y, vertex.co.z) == (y, z), (kind, i, vertex.index)
        if i==frames:
            assert rest == [tuple(v.co) for v in mesh.vertices]
            assert rest == [tuple(a.vector) for a in mesh.attributes["fold_rest"].data]
            assert all(abs(v)<1e-5 for row in part.mover.matrix_basis-Matrix.Identity(4) for v in row)
        else:
            rig.render_to(scene,folder / f"{i:02d}.png")


if __name__=="__main__":
    for kind in KINDS:
        render(kind)
