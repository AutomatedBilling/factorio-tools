"""Blender adapter: one rigid parent per part; local geometry is built only once."""

from math import pi

import bpy
from mathutils import Matrix, Vector

from textures.materials import moving_surface
from . import Part, Rotation, Socket, Translation
from .springs import MountedSpring


def frame(socket: Socket) -> Matrix:
    """Shortest rotation from +Z; use +X as the hinge for an exact reversal."""
    axis = Vector(socket.axis).normalized()
    if axis == Vector((0, 0, -1)):
        align = Matrix.Rotation(pi, 4, "X")
    else:
        align = Vector((0, 0, 1)).rotation_difference(axis).to_matrix().to_4x4()
    return Matrix.Translation(socket.at) @ align @ Matrix.Rotation(socket.roll, 4, "Z")


class Mounted:
    def __init__(self, part: Part, palette, parent, surfaces):
        self.part = part
        self.root = bpy.data.objects.new(part.name, None)
        bpy.context.scene.collection.objects.link(self.root)
        self.root.parent = parent
        if part.build:
            # Existing ironwork builders emit several objects and may return None.
            scene = bpy.context.scene
            before = set(scene.objects)
            part.build(palette)
            for obj in set(scene.objects) - before:
                if obj.parent is None:
                    obj.parent = self.root
                # Bind face and bevel materials once, including on nested parts.
                # Object slots avoid changing a mesh shared with a static model.
                for slot in obj.material_slots:
                    original = slot.material
                    if original is None:
                        continue
                    if original not in surfaces:
                        surfaces[original] = moving_surface(original)
                    if surfaces[original] != original:
                        slot.link = "OBJECT"
                        slot.material = surfaces[original]

        self.children = {}
        self._bindings = []
        for joint in part.joints:
            child = Mounted(joint.child, palette, self.root, surfaces)
            self.children[joint.socket] = child
            base = frame(part.sockets[joint.socket]) @ Matrix.Rotation(joint.roll, 4, "Z")
            inverse = frame(joint.child.sockets[joint.via]).inverted()
            self._bindings.append((child, base, joint.motion, inverse))
        self.springs = [MountedSpring(self, spring, palette) for spring in part.springs]

    def seat(self, path):
        """Read current local transforms without waiting for Blender's world update."""
        transform = Matrix.Identity(4)
        part = self
        for name in path[:-1]:
            part = part.children[name]
            transform = transform @ part.root.matrix_basis
        return transform @ frame(part.part.sockets[path[-1]])

    def pose(self, phase: float):
        """Seek directly. Both motion and mounting roll act at the socket, not the origin."""
        for child, base, motion, inverse in self._bindings:
            transform = base
            if isinstance(motion, Rotation):
                transform = base @ Matrix.Rotation(motion.angle(phase), 4, "Z")
            elif isinstance(motion, Translation):
                transform = base @ Matrix.Translation((0, 0, motion.displacement(phase)))
            child.root.matrix_basis = transform @ inverse
            child.pose(phase)
        for spring in self.springs:
            spring.pose()


def mount(part: Part, palette, parent=None) -> Mounted:
    """Build a fresh instance at rest. Move its root to place the whole mechanism."""
    instance = Mounted(part, palette, parent, {})
    instance.pose(0)
    return instance
