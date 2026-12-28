"""Bake the posed passenger in deck coordinates for the rigid body pass."""
from math import radians
import bpy
from mathutils import Matrix


def add_passenger(scene, root, ready=False):
    pose = "lookout" if ready else "nap"
    source = root / f"examples/doodads/railway-dogs/railway-{pose}-color.blend"
    with bpy.data.libraries.load(str(source)) as (src, dst):
        dst.objects = list(src.objects)
    group = bpy.data.collections.new("Passenger source")
    scene.collection.children.link(group)
    for obj in dst.objects:
        group.objects.link(obj)
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = []
    roots = {"01   On lookout" if ready else "01   Sleeping hound", "02   Track supplies"}
    for obj in group.objects:
        # Blender adds .001 to the second copy of the shared crate.
        name = obj.name.partition(".")[0]
        if name not in roots:
            continue
        roots.remove(name)
        for part in obj.children_recursive:
            if part.type in {"MESH", "CURVE"}:
                evaluated = part.evaluated_get(graph)
                mesh = bpy.data.meshes.new_from_object(evaluated)
                mesh.transform(evaluated.matrix_world)
                meshes.append(mesh)
    assert not roots, f"Missing pose components: {roots}"
    bpy.data.collections.remove(group)
    # Turn the whole pose so the crate sits beside the dog, clear of the pump.
    bounds = [(min(axis), max(axis)) for axis in zip(*(v.co[:] for m in meshes for v in m.vertices))]
    (x, X), (y, Y), (z, Z) = bounds
    scale = 0.5 * min(2.14 / (X-x), 1.86 / (Y-y))
    if ready:
        # Same Blender units as the approved half-size sleeping pose.
        scale = 1.07 / 4.958929
    print(pose, bounds, scale, flush=True)
    fit = (Matrix.Translation((-2.32, 0, 1.057))
           @ Matrix.Rotation(radians(-90 if ready else 70), 4, "Z") @ Matrix.Scale(scale, 4)
           @ Matrix.Translation((-(x+X)/2, -(y+Y)/2, -z)))
    parts = []
    for mesh in meshes:
        mesh.transform(fit)
        part = bpy.data.objects.new("Passenger", mesh)
        scene.collection.objects.link(part)
        parts.append(part)
    return parts
