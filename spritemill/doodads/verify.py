"""Blender integration check, with no rendering, mod installation or asset writes."""

import sys
from math import cos, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doodads import Joint, Part, Socket, Spin
from doodads.examples import THROW, TRACK, yoke
from doodads.mount import frame, mount
from doodads.piston import COIL, ROD, piston
from core.ironwork import Iron
from core.rig import clear_scene


def near(actual, expected):
    if (actual - Vector(expected)).length > 1e-5:
        raise AssertionError(f"{actual} != {expected}")


def check_surfaces(host):
    """Compare mounted slots with the original materials retained on each mesh."""
    copies = {}
    for obj in host.root.children_recursive:
        for index, slot in enumerate(obj.material_slots):
            original = obj.data.materials[index]
            if original is None:
                continue
            local = slot.material
            marked = [n for n in original.node_tree.nodes if n.get("spritemill_surface")] if original.use_nodes else []
            if not marked:
                if local != original:
                    raise AssertionError(f"unexpected replacement: {original.name}")
                continue
            if local == original or copies.setdefault(original, local) != local:
                raise AssertionError(f"expected one isolated shader for {original.name}")
            nodes = local.node_tree.nodes
            if any(n.get("spritemill_surface") for n in nodes):
                raise AssertionError(f"world coordinates retained: {local.name}")
            for source, target in (("Position", "Object"), ("Normal", "Normal")):
                expected = sum(len(n.outputs[source].links) for n in marked)
                actual = sum(len(n.outputs[target].links) for n in nodes
                             if n.type == "TEX_COORD" and not n.object)
                if actual < expected:
                    raise AssertionError(f"missing {target} links: {local.name}")
    if not copies or len(set(copies.values())) != len(copies):
        raise AssertionError("expected distinct local copies for textured finishes")


def check_piston():
    machine = mount(piston(Spin(-1)), Iron())
    machine.root.location = (1, 2, 3)
    machine.root.rotation_euler = (0.71, -0.13, 1.1)
    plunger = machine.children["guide"]
    crank = machine.children["shaft"]
    rod = crank.children["throw"]
    eyes = sorted((obj for obj in rod.root.children if obj.name.startswith("Rod eye")),
                  key=lambda obj: obj.location.z)
    big_end, wrist = eyes
    coil, = machine.springs
    wire = coil.obj.data
    rest = wire.attributes["wire_rest"]
    nodes = wire.materials[0].node_tree.nodes
    if not any(n.type == "ATTRIBUTE" and n.attribute_name == rest.name and
               n.outputs["Vector"].is_linked for n in nodes):
        raise AssertionError("wire material lost its rest coordinates")
    reference = [tuple(item.vector) for item in rest.data]
    for i in [0, 16, 32, 5, *range(33)]:
        machine.pose(i / 32)
        bpy.context.view_layer.update()
        # Check the actual eyes against both pin axes, including the wrist
        # shared by two independent branches of the assembly tree.
        near(big_end.matrix_world.translation,
             crank.root.matrix_world @ Vector(crank.part.sockets["throw"].at))
        near(wrist.matrix_world.translation,
             plunger.root.matrix_world @ Vector(plunger.part.sockets["pin"].at))
        length = (wrist.matrix_world.translation - big_end.matrix_world.translation).length
        if abs(length - ROD) > 1e-5:
            raise AssertionError(f"connecting rod changed length at pose {i}")
        lower = plunger.root.matrix_world @ Vector(plunger.part.sockets["pan"].at)
        upper = machine.root.matrix_world @ Vector(machine.part.sockets["crown"].at)
        low = min(v.co.z for v in wire.vertices)
        high = max(v.co.z for v in wire.vertices)
        near(coil.obj.matrix_world @ Vector((0, 0, low)), lower)
        near(coil.obj.matrix_world @ Vector((0, 0, high)), upper)
        if not COIL.compressed <= high - low <= COIL.relaxed:
            raise AssertionError("coil overtravel")
    if reference != [tuple(item.vector) for item in rest.data]:
        raise AssertionError("wire texture drifted during deformation")
    print("Verified both crank-slider pins, rigid rod length, spring seats and stable wire coordinates.")


def verify():
    clear_scene()
    drive = Spin(-2, offset=0.125)
    base = Socket("base", (0.23, 0.5, -0.7), (1, -2, 3), roll=0.22)
    fixture = Part("Fixture", None, {"bed": base}, (
        Joint("bed", yoke(drive), "foot", roll=-0.48),
    ))
    palette = Iron()
    host = mount(fixture, palette)
    check_surfaces(host)
    host.root.location = (1, 2, 3)
    host.root.rotation_euler.z = 0.37
    machine = host.children["bed"]
    slider = machine.children["track"]
    pin = machine.children["axle"].children["throw"]
    # The parent empty also has the name "Roller"; Blender suffixes the object.
    roller, = [obj for obj in pin.root.children if obj.type == "MESH" and obj.data.name == "Roller"]
    # Jump backwards and across the seam as well as sampling a full cycle.
    for i in [41, 0, 64, 13, *range(65)]:
        phase = i / 64
        host.pose(phase)
        bpy.context.view_layer.update()
        expected = host.root.matrix_world @ frame(base) @ Matrix.Rotation(-0.48, 4, "Z")
        foot = machine.root.matrix_world @ frame(machine.part.sockets["foot"])
        for point in ((0, 0, 0), (1, 0, 0), (0, 0, 1)):
            near(foot @ Vector(point), expected @ Vector(point))

        angle = drive.angle(phase)
        local = machine.root.matrix_world.inverted()
        near(local @ slider.root.matrix_world.translation, (THROW * cos(angle), TRACK, 0))
        in_slot = slider.root.matrix_world.inverted() @ roller.matrix_world.translation
        near(in_slot, (0, 0, THROW * sin(angle)))
    print("Verified mesh-local finishes, static palette, rotated mount and full linkage cycle.")
    check_piston()


if __name__ == "__main__":
    verify()
