"""Native rolling-stock proof. All body meshes share a rigid transform."""
import json
from math import cos, sin, tau
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import convex_hull_2d

from core import rig


def render(scene, folder, trucks, links):
    folder = folder / "split"
    folder.mkdir(exist_ok=True)
    scene.render.use_persistent_data = True
    scene.cycles.samples = 5
    # Rotate reference objects with the active layer so wood grain and runoff stay attached.
    references = [(o, o.matrix_world.copy()) for o in scene.objects if o.type == "EMPTY"]
    parts = []
    for o in scene.objects:
        if o.type != "MESH":
            continue
        name = o.name.partition(".")[0]
        if o in trucks:
            group = "bogie"
        elif o in links:
            group = "bar" if name == "Drawbar" else "head" if name in ("Knuckle","Coupling head") else "socket"
        else:
            group = "body"
        parts.append((o,group,o.matrix_world.copy()))
    # First do a complete low-direction trial for testing the wheel convention.
    for stride in (8,1):
        for label in ("wheel", "coupler", "body"):
            if label == "coupler" and "--reuse-couplers" in sys.argv:
                continue
            if ('--nap' in sys.argv or '--ready' in sys.argv) and label != 'body':
                continue
            wheel = label != "body"
            if not wheel and "--wheels-only" in sys.argv:
                continue
            layer = {"wheel": ("bogie",), "coupler": ("bar","head","socket"), "body": ("body",)}[label]
            w,h = (256,256) if wheel else (480,576)
            cam = rig.setup_camera(scene,h/64,elevation_deg=45)
            cam.location.z += (.25 if wheel else 1)*2**.5
            scene.render.resolution_x,scene.render.resolution_y = w,h
            active = []
            for obj,g,m in parts:
                obj.hide_render = g not in layer
                if not obj.hide_render:
                    active.append((obj,g,m))
            for i in range(0,256,stride):
                path = folder / f"{label}-{i:03}.png"
                if stride==1 and i%8==0:
                    continue
                a = -tau*(.25+i/256)
                rot = Matrix.Rotation(a,4,"Z")
                length = (cos(a)**2 + .5*sin(a)**2)**-.5
                for ref, base in references:
                    ref.matrix_world = rot @ base
                polygons = []
                for obj,g,m in active:
                    # The joint-to-joint gap is in map units. Only the sliding
                    # shank extends. The knuckle and head translate as one unit.
                    mat = rot @ m
                    if g == "bar":
                        mat = rot @ Matrix.Diagonal((length,1,1,1)) @ m
                    elif g == "head":
                        mat = rot @ Matrix.Translation((1.437*(length-1),0,0)) @ m
                    obj.matrix_world = mat
                    if g != "bar":
                        basis = mat.to_3x3()
                        error = basis.transposed() @ basis - Matrix.Identity(3)
                        assert max(abs(v) for row in error for v in row) < .0001, obj.name
                    points = [Vector((x+z*.68,-y/2**.5)) for x,y,z in
                              (mat @ v.co for v in obj.data.vertices)]
                    polygons.append([list(points[j]) for j in convex_hull_2d(points)])
                path.with_suffix(".json").write_text(json.dumps(polygons))
                scene.render.filepath = str(path)
                bpy.ops.render.render(write_still=True)
        if "--trial" in sys.argv:
            break
