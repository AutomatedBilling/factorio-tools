"""Blender side of the walker exporter. Invoked by make.py, one scene at a time."""

import json
from math import cos, radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crawlers
import materials
import rig
from ironwork import RIGHT, UP, bar, box, cylinder, mesh, rod
from subjects import CRAWLER


def scene_for(tiles):
    rig.clear_scene()
    scene = bpy.context.scene
    rig.setup_render(scene, tiles)
    rig.setup_world(scene)
    rig.setup_sun(scene, CRAWLER)
    rig.setup_camera(scene, tiles)
    scene.eevee.taa_render_samples = 24
    return scene


def turntable(folder, count, part):
    scene = scene_for(CRAWLER.frame_tiles)
    ground = rig.setup_ground(CRAWLER)
    ground.hide_render = True
    root = bpy.data.objects.new("Slew axis", None)
    scene.collection.objects.link(root)
    palette = crawlers.Palette()
    if part == "head":
        crawlers.upper_body(palette)
        # Close the gap behind the apron exposed by the north-facing renders.
        cylinder("Rear firebox", (0, 0.10, 1.065), 0.51, 0.44, palette.gunmetal, edge=palette.iron)
        box("Fuel door", (0, 0.58, 1.08), (0.59, 0.12, 0.32), palette.copper, 0.028, palette.iron)
        for z in (1.01, 1.10, 1.19):
            box("Draft slot", (0, 0.64, z), (0.43, 0.035, 0.047), palette.black, 0.007)
    else:
        crawlers.chassis(palette, ring_only=True)

    # The procedural grain belongs to the plate, not the stationary studio.
    local = {}
    for obj in scene.objects:
        if obj.type != "MESH" or obj == ground:
            continue
        obj.parent = root
        for slot in obj.material_slots:
            mat = slot.material
            if mat not in local:
                local[mat] = materials.moving_surface(mat)
            slot.material = local[mat]
    lenses = sorted((o for o in root.children if o.name.startswith("Headlamp lens")),
                    key=lambda o: o.location.x)
    positions = [[] for _ in lenses]
    elev = radians(rig.CAMERA_ELEVATION_DEG)
    for shadow in (False, True):
        if shadow:
            ground.hide_render = False
            for name in ("Fill", "SideFill"):
                scene.objects[name].data.energy = 0
            scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.06
        for i in range(count):
            # Builders face south. Factorio starts at north and advances clockwise.
            root.rotation_euler.z = tau * (0.5 - i / count)
            suffix = "-shadow" if shadow else ""
            rig.render_to(scene, folder / f"{part}-{i:02d}{suffix}.png")
            if not shadow:
                for track, lens in zip(positions, lenses):
                    x, y, z = lens.matrix_world.translation
                    track.append([32 * x, -32 * (sin(elev) * y + cos(elev) * (z - crawlers.HIP_HEIGHT))])

    if part == "head":
        offset = crawlers.HIP_OFFSET * 32
        meta = dict(lamps=positions, lift=32 * cos(elev) * crawlers.HIP_HEIGHT,
                    hip=[offset, offset * sin(elev)])
        (folder / "anchors.json").write_text(json.dumps(meta), encoding="utf-8")


def legs(folder):
    """Two vertical, 1-tile strips with a separate knee, aligned to camera up."""
    scene = scene_for(4)
    p = crawlers.Palette()
    elev = radians(rig.CAMERA_ELEVATION_DEG)
    up = Vector((0, sin(elev), cos(elev)))
    normal = Vector((0, -cos(elev), sin(elev)))
    for x, r in ((-1, 0.12), (0, 0.093)):
        center = RIGHT * x
        rod("Sleeve", center + up * 0.5, center - up * (0.5 if x else 0.14), r, p.satin)
        for t in (0.395, -0.395) if x else (0.399,):
            cylinder("Cuff", center + up * t, r + 0.021, 0.087, p.iron, up, edge=p.wear)
    # The last 3/8 tile stays rigid while Factorio varies the length of the shaft.
    n = 12
    vertices = [RIGHT * (0.109 * cos(i * tau / n)) + normal * (0.109 * sin(i * tau / n))
                - up * 0.125 for i in range(n)]
    faces = [tuple(range(n))] + [(i, (i + 1) % n, n) for i in range(n)]
    mesh("Spike", vertices + [-up * 0.50], faces, p.satin, (0, 0, 0))
    crawlers.bearing(p, RIGHT, 0.164, normal)
    cylinder("Copper knee", RIGHT + normal * 0.19, 0.092, 0.052, p.copper, normal)
    rig.render_to(scene, folder / "legs.png")


def supporting_art(folder):
    scene = scene_for(6)
    crawlers.combined_crawler(faceted=True)
    rig.render_to(scene, folder / "hero.png")
    # Fold the wreck to ground level and scatter the broken attachments.
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        for vertex in obj.data.vertices:
            point = obj.matrix_world @ vertex.co
            point.z *= 0.27
            vertex.co = obj.matrix_world.inverted() @ point
        if obj.name.startswith(("Headlamp", "Reflector", "Lamp", "Stem collar")):
            side = 1 if obj.location.x > 0 else -1
            obj.location += Vector((side * 0.83, 0.57, -0.48))
            if obj.name.startswith("Headlamp lens"):
                obj.data.materials[0] = materials.soot()
        elif obj.location.y < -1.44:
            obj.location += Vector((0.38, -0.09, -0.11))
    for i in range(9):
        t = tau * i / 9
        start = Vector((1.1 * cos(t), 1.3 * sin(t), 0.04))
        bar("Scrap", start, start + Vector((0.25, 0.17 * sin(3 * t), 0.06)),
            0.12, 0.075, materials.forge_scale())
    rig.render_to(scene, folder / "wreck.png")


if __name__ == "__main__":
    path, directions = sys.argv[sys.argv.index("--") + 1:]
    out = Path(path).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for layer in ("head", "base"):
        turntable(out, int(directions), layer)
    legs(out)
    supporting_art(out)
