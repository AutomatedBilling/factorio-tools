"""Reusable mechanical parts. Descriptions and motion need no Blender runtime."""

from __future__ import annotations

from dataclasses import dataclass
from math import cos, hypot, isfinite, tau
from types import MappingProxyType
from typing import Callable, Mapping, Protocol, runtime_checkable

from .springs import Spring

Vec3 = tuple[float, float, float]


@dataclass(frozen=True)
class Socket:
    """A local frame in tiles. Matching sockets point along the same positive axis."""

    kind: str
    at: Vec3 = (0, 0, 0)
    axis: Vec3 = (0, 0, 1)
    roll: float = 0.0  # radians around axis

    def __post_init__(self):
        if not self.kind or len(self.at) != 3 or len(self.axis) != 3 or not hypot(*self.axis):
            raise ValueError("a socket needs a kind, a 3D position and a nonzero 3D axis")
        if not all(map(isfinite, (*self.at, *self.axis, self.roll))):
            raise ValueError("socket coordinates and roll must be finite")


@runtime_checkable
class Rotation(Protocol):
    def angle(self, phase: float) -> float: ...


@runtime_checkable
class Translation(Protocol):
    def displacement(self, phase: float) -> float: ...


@dataclass(frozen=True)
class Spin:
    """Signed revolutions per loop. Offset is measured in turns."""

    turns: int = 1
    offset: float = 0

    def __post_init__(self):
        if not isinstance(self.turns, int) or not self.turns or not isfinite(self.offset):
            raise ValueError("use nonzero whole turns and a finite offset for a closed loop")

    def angle(self, phase: float) -> float:
        return tau * ((phase * self.turns + self.offset) % 1)


@dataclass(frozen=True)
class Stroke:
    """Centered, peak-to-peak travel in tiles, synchronized to a rotary drive."""

    travel: float
    drive: Spin = Spin()

    def __post_init__(self):
        if not isfinite(self.travel) or self.travel <= 0:
            raise ValueError("stroke travel must be positive and finite")
        if not isinstance(self.drive, Spin):
            raise ValueError("stroke drive must be a Spin")

    def displacement(self, phase: float) -> float:
        return 0.5 * self.travel * cos(self.drive.angle(phase))


@dataclass(frozen=True)
class Joint:
    """Align the child's `via` frame to the named parent socket, then move there."""

    socket: str
    child: Part
    via: str
    motion: Rotation | Translation | None = None
    roll: float = 0.0

    def __post_init__(self):
        if not isfinite(self.roll) or not isinstance(self.motion, (Rotation, Translation, type(None))):
            raise ValueError("invalid joint roll or motion")


@dataclass(frozen=True)
class Part:
    """A rigid local builder plus optional subassemblies. Reuse the same definition."""

    name: str
    build: Callable | None
    sockets: Mapping[str, Socket]
    joints: tuple[Joint, ...] = ()
    springs: tuple[Spring, ...] = ()

    def __post_init__(self):
        # Snapshot the caller's containers so a later edit cannot rewire every instance.
        object.__setattr__(self, "sockets", MappingProxyType(dict(self.sockets)))
        object.__setattr__(self, "joints", tuple(self.joints))
        object.__setattr__(self, "springs", tuple(self.springs))
        used = set()
        for joint in self.joints:
            if joint.socket not in self.sockets or joint.via not in joint.child.sockets:
                raise ValueError(f"unknown socket: {self.name}.{joint.socket} "
                                 f"-> {joint.child.name}.{joint.via}")
            if joint.socket in used:
                raise ValueError(f"{self.name}.{joint.socket} already occupied")
            if any(j.socket == joint.via for j in joint.child.joints):
                raise ValueError(f"{joint.child.name}.{joint.via} already occupied")
            used.add(joint.socket)
            if self.sockets[joint.socket].kind != joint.child.sockets[joint.via].kind:
                raise ValueError(f"incompatible sockets: {self.name}.{joint.socket} "
                                 f"-> {joint.child.name}.{joint.via}")
        for spring in self.springs:
            for path in (spring.lower, spring.upper):
                part = self
                for name in path[:-1]:
                    part = next((j.child for j in part.joints if j.socket == name), None)
                    if part is None:
                        raise ValueError(f"unknown spring attachment: {path}")
                seat = part.sockets.get(path[-1])
                if not seat or seat.kind != "spring":
                    raise ValueError(f"expected a spring seat: {path}")
