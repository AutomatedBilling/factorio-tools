"""Rigid pipe runs. Coordinates and centerline bend radii are in local tiles."""
from dataclasses import dataclass
from math import acos, cos, dist, hypot, isclose, isfinite, pi, sin, tan, tau

from . import Part, Socket, Vec3


def move(a, d, length):
    return tuple(x + length*y for x, y in zip(a, d))


def unit(v):
    return tuple(x/hypot(*v) for x in v)


def cross(a, b):
    x, y, z = a
    i, j, k = b
    return y*k-z*j, z*i-x*k, x*j-y*i


@dataclass(frozen=True)
class Piece:
    name: str
    path: tuple[Vec3, ...]
    radius: float
    sides: int = 32


@dataclass(frozen=True)
class PipeRun:
    part: Part
    segments: tuple[Piece, ...]
    fittings: tuple[Piece, ...]
    bounds: tuple[Vec3, Vec3]
    total_length: float

    @property
    def start_socket(self):
        return self.part.sockets["start"]

    @property
    def end_socket(self):
        return self.part.sockets["end"]


FINISHES = ("rain-streaked-steel", "metal-b2", "sand-cast-iron")
DEFAULT_FINISH = "rain-streaked-steel"


def _build(palette, pieces, finish):
    import bpy
    from core import ironwork as iw
    from textures import materials

    if isinstance(palette, iw.Clay):
        metal = palette.iron
    elif finish == "metal-b2":
        metal = materials.cast_iron(sand_contrast=.22, sand_response="soft")
    elif finish == "sand-cast-iron":
        metal = palette.sand_cast
    else:
        metal = materials.rain_streaked_steel()
        # A shared upright frame keeps runoff vertical on horizontal legs too.
        frame = bpy.data.objects.new("Pipe weathering frame", None)
        bpy.context.scene.collection.objects.link(frame)
        for group in metal.node_tree.nodes:
            if group.type == "GROUP":
                for node in group.node_tree.nodes:
                    if node.type == "TEX_COORD":
                        node.object = frame
    for piece in pieces:
        path, r, n = piece.path, piece.radius, piece.sides
        if len(path) == 2:
            a, b = path
            axis = unit(move(b, a, -1))
            bevel = 0 if piece.name.startswith("Pipe") else min(r*.08, dist(a,b)*.19)
            iw.cylinder(piece.name, move(a, axis, dist(a,b)/2), r, dist(a,b),
                        metal, axis, n, bevel)
            continue
        # The bend plane normal stays fixed along the circular arc.
        normal = unit(cross(move(path[1], path[0], -1), move(path[-1], path[0], -1)))
        verts, faces = [], []
        for i, p in enumerate(path):
            tangent = unit(move(path[min(i+1,len(path)-1)], path[max(i-1,0)], -1))
            radial = cross(normal, tangent)
            for j in range(n):
                t = tau*j/n
                verts.append(move(move(p, normal, r*cos(t)), radial, r*sin(t)))
                if i:
                    a, b = i*n+j, i*n+(j+1)%n
                    faces.append((a-n,b-n,b,a))
        faces.extend([tuple(range(n)), tuple(range(len(verts)-n,len(verts)))])
        body = iw.mesh(piece.name, verts, faces, metal, (0,0,0))
        for poly in body.data.polygons:
            poly.use_smooth = len(poly.vertices) == 4


def pipe_run(name, points=None, *, origin=None, steps=None, radius=.065, bend_radius=.14,
             elbow="cast", start="plain", end="plain", unions=(), finish=DEFAULT_FINISH):
    """Waypoints are sharp intersections. Unions index trimmed spans from zero."""
    r, R = radius, bend_radius
    if finish not in FINISHES:
        raise ValueError(f"{name}: choose a pipe finish from {FINISHES}")
    cast = elbow == "cast"
    if (elbow not in ("cast", "swept") or not all(map(isfinite, (r,R)))
            or r <= 0 or R <= r*(1.15 if cast else 1)):
        raise ValueError(f"{name}: invalid elbow or radii")
    if points is None and steps is not None and origin is not None:
        points = [origin]
        for i, step in enumerate(steps):
            d, length = step["direction"], step["length"]
            if isinstance(d, str) and d in ("+X","-X","+Y","-Y","+Z","-Z"):
                d = tuple((1 if d[0]=="+" else -1) if c==d[1] else 0 for c in "XYZ")
            if (isinstance(d,str) or len(d)!=3 or not all(map(isfinite, (*d,length)))
                    or not hypot(*d) or length <= 0):
                raise ValueError(f"{name}: invalid step {i}")
            points.append(move(points[-1], unit(d), length))
    elif points is None or steps is not None or origin is not None:
        raise ValueError(f"{name}: specify points or origin and steps")
    pts, axes = [], []
    for i, p in enumerate(points):
        if len(p)!=3 or not all(map(isfinite,p)) or (pts and dist(p,pts[-1]) < 1e-9):
            raise ValueError(f"{name}: invalid point {i}")
        if pts:
            d = unit(move(p,pts[-1],-1))
            if axes and dist(d,axes[-1]) < 1e-8:
                pts.pop()
                axes.pop()
            axes.append(d)
        pts.append(tuple(p))
    if not axes:
        raise ValueError(f"{name}: need two endpoints")
    tubes, fittings = [], []
    lo, hi = [0.]*len(axes), [0.]*len(axes)

    def sleeve(label, p, d, a, b, scale, sides=32):
        fittings.append(Piece(label,(move(p,d,a*r),move(p,d,b*r)),scale*r,sides))

    length = sum(map(dist,pts,pts[1:]))
    for i, (a,b) in enumerate(zip(axes,axes[1:])):
        angle = acos(max(-1,min(1,sum(x*y for x,y in zip(a,b)))))
        if not any(isclose(angle,t,abs_tol=1e-7) for t in (pi/4,pi/2)):
            raise ValueError(f"{name}: unsupported turn at corner {i+1}")
        trim = R*tan(angle/2)
        length += R*angle - 2*trim
        hi[i] = lo[i+1] = trim + (.64*r if cast else 0)
        p = move(pts[i+1],a,-trim)
        inward = unit(cross(cross(a,b),a))
        arc = tuple(move(move(p,a,R*sin(t)),inward,R*(1-cos(t)))
                    for t in (angle*k/32 for k in range(33)))
        fittings.append(Piece(f"Elbow {i+1}",arc,r*(1.15 if cast else 1)))
        if cast:
            for q,d in ((p,tuple(-x for x in a)),(arc[-1],b)):
                sleeve("Collar",q,d,-.04,.65,1.39)
                sleeve("Lip",q,d,.55,.71,1.19)

    for i,p,d,style in [(0,pts[0],axes[0],start),(-1,pts[-1],tuple(-x for x in axes[-1]),end)]:
        if style == "plain":
            continue
        if style != "flange":
            raise ValueError(f"{name}: unknown port {style}")
        (lo if i==0 else hi)[i] = 1.02*r
        sleeve("Flange",p,d,0,.48,2.05)
        sleeve("Hub",p,d,.44,1.04,1.28)
        u = unit(cross(d,(0,0,1) if abs(d[2])<.9 else (1,0,0)))
        for j in range(6):
            t = tau*j/6
            q = move(move(p,u,1.66*r*cos(t)),cross(d,u),1.66*r*sin(t))
            sleeve("Bolt",q,d,.47,.74,.235,6)

    locations = [[] for _ in axes]
    for union in unions:
        i,f = union["segment"],union["fraction"]
        if not 0 <= i < len(axes) or not 0 < f < 1:
            raise ValueError(f"{name}: invalid union on span {i}")
        locations[i].append(f)
    for i,d in enumerate(axes):
        span = dist(pts[i],pts[i+1])
        free = span-lo[i]-hi[i]
        if free <= 1e-9:
            raise ValueError(f"{name} span {i}: {span:g} available, need more than {lo[i]+hi[i]:g}")
        first = move(pts[i],d,lo[i])
        cursor = 0
        for f in sorted(locations[i])+[None]:
            stop = free if f is None else free*f-r
            if stop <= cursor:
                raise ValueError(f"{name} span {i}: union overlaps adjacent fitting")
            tubes.append(Piece(f"Pipe {len(tubes)+1}",(move(first,d,cursor),move(first,d,stop)),r))
            if f is not None:
                q = move(first,d,free*f)
                sleeve("Union neck",q,d,-1.01,1.01,1.17)
                sleeve("Union nut",q,d,-.54,.54,1.64,6)
                cursor = free*f+r
    sockets = {"start":Socket("pipe",pts[0],tuple(-x for x in axes[0])),
               "end":Socket("pipe",pts[-1],axes[-1])}
    pieces = tuple(tubes+fittings)
    # Conservative bounds for clearance tests.
    bounds = tuple(tuple(op(p[j]+sign*s.radius for s in pieces for p in s.path)
                         for j in range(3)) for op,sign in ((min,-1),(max,1)))
    return PipeRun(Part(name,lambda palette:_build(palette,pieces,finish),sockets),
                   tuple(tubes),tuple(fittings),bounds,length)
