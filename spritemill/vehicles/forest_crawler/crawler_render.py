"""Blender side of the walker exporter. Invoked by make.py, one scene at a time."""

import json
from math import cos, radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vehicles.forest_crawler import crawlers
from textures import materials
from core import rig
from core.ironwork import RIGHT, UP, band_mesh, bar, box, cylinder, mesh, rod
from core.subjects import CRAWLER

# Thin arms and lamp stalks leave gaps in the cast shadow. These balls sit on
# the joints and cast shadow only, so the approved cab stays unchanged.
SHADOW_BRIDGES = (
    ((-0.388, -0.39, 1.585), 0.12),
    ((0.388, -0.39, 1.585), 0.12),
    ((-0.50, -0.41, 1.95), 0.09),
    ((0.50, -0.41, 1.95), 0.09),
    ((-0.544, -0.43, 2.285), 0.24),
    ((0.544, -0.43, 2.285), 0.24),
    ((-0.62, -0.62, 2.32), 0.16),
    ((0.62, -0.62, 2.32), 0.16),
    ((-0.285, -0.50, 1.07), 0.12),
    ((0.285, -0.50, 1.07), 0.12),
    ((-0.285, -0.758, 0.99), 0.14),
    ((0.285, -0.758, 0.99), 0.14),
    ((-0.45, -1.14, 1.16), 0.14),
    ((0.46, -1.08, 0.915), 0.14),
    ((-0.61, -1.54, 0.88), 0.20),
    ((-0.61, -1.90, 0.66), 0.28),
    ((-0.61, -2.16, 0.50), 0.22),
    ((0.62, -1.88, 0.625), 0.30),
    ((-0.82, 0.34, 1.28), 0.12),
    ((0.82, 0.34, 1.28), 0.12),
)


def scene_for(tiles):
    rig.clear_scene()
    scene = bpy.context.scene
    rig.setup_render(scene, tiles)
    rig.setup_world(scene)
    rig.setup_sun(scene, CRAWLER)
    rig.setup_camera(scene, tiles, elevation_deg=rig.LEGACY_ELEVATION)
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
    elev = radians(rig.LEGACY_ELEVATION)
    for shadow in (False, True):
        if shadow:
            ground.hide_render = False
            for name in ("Fill", "SideFill"):
                scene.objects[name].data.energy = 0
            scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.06
            if part == "head":
                # The color pass leaves the slew turned. Build the casters in
                # the south-facing pose so they stay locked to the arms.
                root.rotation_euler.z = 0
                bpy.context.view_layer.update()
                shadow_bridges(root, palette)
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


def shadow_only(obj, root):
    obj.parent = root
    obj.matrix_parent_inverse = root.matrix_world.inverted()
    obj.visible_camera = False
    obj.visible_shadow = True
    return obj


def shadow_bridges(root, palette):
    for i, (at, radius) in enumerate(SHADOW_BRIDGES):
        shadow_only(crawlers.ball(f"Shadow bridge {i}", at, (radius,) * 3, palette.black), root)
    # Thin stalks and arms cast broken shadows. These hidden rods fill the
    # span between each joint so the ground shadow stays one piece.
    for side in (-1, 1):
        foot = Vector((side * 0.388, -0.39, 1.585))
        lamp = Vector((side * 0.544, -0.43, 2.285))
        aim = Vector((0.14 * side, -1.0, 0.08)).normalized()
        shadow_only(rod("Shadow stalk", foot, lamp + aim * 0.18, 0.20, palette.black), root)
        shoulder = Vector((side * 0.285, -0.758, 0.99))
        apron = Vector((side * 0.285, -0.50, 1.07))
        shadow_only(rod("Shadow apron", apron, shoulder, 0.15, palette.black), root)
    wrist = Vector((-0.61, -1.54, 0.88))
    claw = Vector((-0.61, -2.16, 0.50))
    spindle = Vector((0.62, -1.88, 0.625))
    for side, elbow, end in ((-1, Vector((-0.45, -1.14, 1.16)), claw),
                             (1, Vector((0.46, -1.08, 0.915)), spindle)):
        shoulder = Vector((side * 0.285, -0.758, 0.99))
        shadow_only(rod("Shadow upper arm", shoulder, elbow, 0.17, palette.black), root)
        shadow_only(rod("Shadow forearm", elbow, end, 0.20, palette.black), root)
    shadow_only(rod("Shadow claw", wrist, claw, 0.22, palette.black), root)


def paint_limb(obj, normal, ridge_mat, shade_mat):
    """A lit crest, a mid face, and a dark underside across the limb."""
    obj.data.materials.append(ridge_mat)
    obj.data.materials.append(shade_mat)
    for face in obj.data.polygons:
        face.use_smooth = True
        facing = face.normal.dot(normal)
        if facing < 0.02:
            face.material_index = 2
        elif facing > 0.62:
            face.material_index = 1


def oval_shaft(name, center, up, normal, start, end, radius, mat, flatten=0.72, end_radius=None,
               ridge=0.0, ridge_mat=None, shade_mat=None):
    """A compressed crab segment with a raised crest facing the camera."""
    end_radius = radius if end_radius is None else end_radius
    sections = []
    steps = 14
    for i in range(steps + 1):
        t = i / steps
        along = start + (end - start) * t
        thick = radius + (end_radius - radius) * t
        ring = []
        for j in range(20):
            a = tau * j / 20
            crest = max(0.0, sin(a))
            ring.append(
                center + up * along
                + RIGHT * (thick * cos(a))
                + normal * (thick * flatten * sin(a) + ridge * crest * crest)
            )
        sections.append(ring)
    shaft = mesh(name, *band_mesh(sections, closed=False), mat, (0, 0, 0))
    if ridge_mat and shade_mat:
        paint_limb(shaft, normal, ridge_mat, shade_mat)
    else:
        for face in shaft.data.polygons:
            face.use_smooth = True
    return shaft


def dactyl(center, up, normal, mat, tip_mat, shade_mat):
    """Rigid crab foot: broad at the ankle, then a hooked dactyl."""
    sections = []
    steps = 20
    for i in range(steps + 1):
        t = i / steps
        # Stay inside the shin crop: the hook bends early, then the tip points.
        hook = 0.06 * t + 0.38 * t * t
        drop = 0.58 * t
        radius = 0.016 + 0.118 * (1 - t) ** 0.72
        flatten = 0.42 + 0.22 * t
        origin = center - up * (0.06 + drop) + RIGHT * hook
        sections.append([
            origin + RIGHT * (radius * cos(a))
            + normal * (radius * flatten * sin(a) + 0.018 * max(0.0, sin(a)))
            for a in (tau * j / 16 for j in range(16))
        ])
    foot = mesh("Dactyl", *band_mesh(sections, closed=False), mat, (0, 0, 0))
    foot.data.materials.append(tip_mat)
    foot.data.materials.append(shade_mat)
    for face in foot.data.polygons:
        face.use_smooth = True
        if face.center.dot(-up) > 0.34 or face.center.dot(RIGHT) > 0.28:
            face.material_index = 1
        elif face.normal.dot(normal) < 0.0:
            face.material_index = 2
    return foot


def legs(folder):
    """Two vertical strips and a knee, aligned to camera up."""
    scene = scene_for(4)
    # A hard key and a weak fill leave a lit ridge, a mid face and a dark underside.
    scene.objects["Fill"].data.energy = 0.28
    scene.objects["SideFill"].data.energy = 0.16
    p = crawlers.Palette()
    elev = radians(rig.LEGACY_ELEVATION)
    up = Vector((0, sin(elev), cos(elev)))
    normal = Vector((0, -cos(elev), sin(elev)))
    thigh = RIGHT * -1
    oval_shaft("Thigh", thigh, up, normal, -0.44, 0.44, 0.150, p.satin, flatten=0.58,
               end_radius=0.122, ridge=0.028, ridge_mat=p.wear, shade_mat=p.gunmetal)
    for t, radius in ((0.38, 0.164), (-0.38, 0.146)):
        cylinder("Thigh cuff", thigh + up * t, radius, 0.058, p.iron, up, edge=p.wear)
    hip = crawlers.ball("Thigh hip", thigh + up * 0.50, (0.158, 0.150, 0.142), p.satin)
    paint_limb(hip, normal, p.wear, p.gunmetal)
    cylinder("Thigh socket", thigh - up * 0.48, 0.112, 0.07, p.gunmetal, up, edge=p.iron)

    shin = Vector((0, 0, 0))
    oval_shaft("Shin", shin, up, normal, -0.04, 0.46, 0.118, p.satin, flatten=0.54,
               end_radius=0.082, ridge=0.024, ridge_mat=p.wear, shade_mat=p.gunmetal)
    cylinder("Shin cuff", shin + up * 0.38, 0.132, 0.056, p.iron, up, edge=p.wear)
    cylinder("Shin socket", shin + up * 0.48, 0.104, 0.066, p.gunmetal, up, edge=p.iron)
    ankle = crawlers.ball("Ankle", shin - up * 0.05, (0.096, 0.078, 0.080), p.iron)
    paint_limb(ankle, normal, p.wear, p.gunmetal)
    dactyl(shin, up, normal, p.satin, p.wear, p.gunmetal)

    knee = RIGHT
    shell = bpy.data.materials.new("Knee shell")
    shell.use_nodes = True
    shader = shell.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (0.28, 0.29, 0.30, 1)
    shader.inputs["Metallic"].default_value = 0.82
    shader.inputs["Roughness"].default_value = 0.30
    sphere = crawlers.ball("Knee sphere", knee, (0.188,) * 3, shell)
    paint_limb(sphere, normal, p.wear, p.gunmetal)
    # Sockets wrap the ball. A flat rim would turn the joint back into a disc.
    cylinder("Knee socket", knee + up * 0.150, 0.100, 0.046, p.gunmetal, up, edge=p.iron)
    cylinder("Knee socket", knee - up * 0.150, 0.100, 0.046, p.gunmetal, up, edge=p.iron)
    cylinder("Knee cap", knee + normal * 0.168, 0.062, 0.040, p.copper, normal, edge=p.iron)
    crawlers.ball("Knee pin", knee + normal * 0.196, (0.024,) * 3, p.wear)
    crawlers.ball("Knee glint", knee + normal * 0.09 - RIGHT * 0.07 + up * 0.07, (0.030,) * 3, p.wear)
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
