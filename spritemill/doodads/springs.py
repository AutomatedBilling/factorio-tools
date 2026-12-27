"""Compression springs. Dimensions are in tiles; diameter is measured at the wire center."""

from dataclasses import dataclass
from math import cos, dist, hypot, isfinite, pi, sin, tau


@dataclass(frozen=True)
class Spring:
    lower: tuple[str, ...]  # child socket path ending at a spring seat
    upper: tuple[str, ...]
    diameter: float
    wire: float
    turns: int
    relaxed: float
    compressed: float
    finish: str = "iron"

    def __post_init__(self):
        if not self.lower or not self.upper or self.lower == self.upper:
            raise ValueError("a spring needs two distinct seat paths")
        if not isinstance(self.turns, int) or self.turns < 2:
            raise ValueError("use at least two complete turns")
        if not all(isfinite(n) for n in (self.diameter, self.wire, self.relaxed, self.compressed)):
            raise ValueError("spring dimensions must be finite")
        if not 0 < self.wire < self.diameter or self.compressed >= self.relaxed:
            raise ValueError("invalid wire diameter or spring length range")
        # Reserve clearance for the shallower pitch where each end meets its seat.
        if self.compressed < (self.turns + 1) * self.wire * 1.08:
            raise ValueError("coils would bind at minimum length")

    def sections(self, length, steps=64, sides=16):
        """Sweep a circular section normal to the helix, easing flat at both seats."""
        if not self.compressed - 1e-5 <= length <= self.relaxed + 1e-5:
            raise ValueError(f"spring length {length:.5f} outside {self.compressed}..{self.relaxed}")
        radius, wire = self.diameter / 2, self.wire / 2
        ease = 0.25  # turns over which pitch rises linearly from zero
        pitch = (length - self.wire) / (self.turns - ease)
        circle = [(wire * cos(tau * i / sides), wire * sin(tau * i / sides))
                  for i in range(sides)]
        for i in range(steps * self.turns + 1):
            t = i / steps
            end = min(t, self.turns - t)
            rise = end**2 / (2 * ease) if end < ease else end - ease / 2
            z = wire + pitch * rise
            if t > self.turns / 2:
                z = length - z
            angle = tau * t + pi / 2  # cut ends at the back
            c, s = cos(angle), sin(angle)
            slope = pitch * min(1, end / ease) / (tau * radius)
            norm = hypot(1, slope)
            # Radial and binormal unit vectors span the wire's cross-section.
            yield [((radius + u) * c + v * s * slope / norm,
                    (radius + u) * s - v * c * slope / norm,
                    z + v / norm) for u, v in circle]


class MountedSpring:
    """One persistent mesh spanning two sockets in the owning part's coordinates."""

    def __init__(self, owner, spring, palette):
        import bpy
        from core.ironwork import band_mesh
        from textures.materials import moving_surface

        self.spring = spring
        self.owner = owner
        sections = list(spring.sections(spring.relaxed))
        vertices, faces = band_mesh(sections, closed=False)
        mesh = bpy.data.meshes.new("Spring wire")
        # The sweep runs around the wire before advancing along the helix.
        mesh.from_pydata(vertices, [], [tuple(reversed(face)) for face in faces])
        mesh.update()
        for face in mesh.polygons:
            face.use_smooth = len(face.vertices) == 4
        # Store coordinates on the straight wire before winding. Local Z runs
        # along its relaxed centerline so the polish follows every turn.
        coordinates = []
        previous, length = None, 0.0
        for section in sections:
            center = tuple(sum(axis) / len(section) for axis in zip(*section))
            if previous is not None:
                length += dist(previous, center)
            previous = center
            for i in range(len(section)):
                a = tau * i / len(section)
                coordinates.extend((spring.wire / 2 * cos(a), spring.wire / 2 * sin(a), length))
        rest = mesh.attributes.new("wire_rest", "FLOAT_VECTOR", "POINT")
        rest.data.foreach_set("vector", coordinates)
        mesh.materials.append(moving_surface(getattr(palette, spring.finish), rest.name))
        self.obj = bpy.data.objects.new("Compression spring", mesh)
        bpy.context.scene.collection.objects.link(self.obj)
        self.obj.parent = owner.root

    def pose(self):
        from mathutils import Matrix, Vector

        lower = self.owner.seat(self.spring.lower)
        upper = self.owner.seat(self.spring.upper)
        span = upper.translation - lower.translation
        length = span.length
        # Preserve the lower mount's roll, including when the assembly is tilted.
        local = lower.to_3x3().transposed() @ span
        rotation = Vector((0, 0, 1)).rotation_difference(local)
        self.obj.matrix_basis = lower @ rotation.to_matrix().to_4x4()
        wire = self.obj.data
        points = [x for section in self.spring.sections(length) for point in section for x in point]
        wire.vertices.foreach_set("co", points)
        wire.update()
