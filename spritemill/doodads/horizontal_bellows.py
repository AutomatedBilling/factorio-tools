"""Blender still study. Run from SpriteMill with -b --factory-startup -P doodads/horizontal_bellows.py."""
import sys
from pathlib import Path
from math import cos, sin, pi, radians, sqrt
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import rig
from core.paths import PREVIEW
from core.subjects import MINER
from core.ironwork import Clay

OUT = PREVIEW / "doodads" / "horizontal-bellows"
X, Y = (0, pi/2, 0), (pi/2, 0, 0)


def finish(obj, name, bevel=0):
    obj.name = name
    obj.parent = root
    obj.data.materials.append(clay)
    if bevel:
        mod = obj.modifiers.new("Rolled edge", "BEVEL")
        mod.width, mod.segments = bevel, 3
        mod.harden_normals = True
        obj.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return obj


def block(name, pos, size, bevel=.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(obj, name, bevel)


def pin(name, pos, r, length, axis=X, sides=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r, depth=length,
                                       location=pos, rotation=axis)
    return finish(bpy.context.object, name, min(.007, length*.2))


def loft(name, rows, bevel=0, smooth=False, closed=False):
    n = len(rows[0])
    verts = [v for row in rows for v in row]
    faces = []
    for j in range(len(rows) if closed else len(rows)-1):
        a, b = j*n, (j+1)*n % len(verts)
        for i in range(n):
            k = (i+1) % n
            faces.append((a+i, a+k, b+k, b+i))
    if not closed:
        faces.extend([tuple(reversed(range(n))), tuple(range(len(verts)-n, len(verts)))])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    assert not mesh.validate()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if smooth:
        for f in list(mesh.polygons)[:-2]:
            f.use_smooth = True
    return finish(obj, name, bevel)


def outlet(x, z):
    # Revolve the entire cross section, including the bore and rolled lip.
    profile = [(0,.153),(-.055,.153),(-.055,.13),(-.158,.082),
               (-.30,.082),(-.30,.095),(-.335,.095),(-.335,.055),(0,.055)]
    loft("Outlet", [[(x+d,r*cos(i*pi/32),z+r*sin(i*pi/32))
                     for i in range(64)] for d,r in profile], .004, closed=True)


def linear(square, compression, *, plain=False):
    start, span = -.57, 1.32 - .66*compression
    end = start + span
    outlet(start-.095, 0)
    for y in (() if plain else (-.145,.145)):
        block("Slide rail", (.09,y,-.504), (1.60,.065,.055))
    for x in (start-.0475, end+.0475):
        if square:
            block("Square flange", (x,0,0), (.095,.88,.88), .023)
        else:
            pin("Circular flange", (x,0,0), .44,.095, sides=96)
        if not plain:
            block("Guide shoe", (x,0,-.441), (.146,.40,.071))
        side = 1 if x > 0 else -1
        for i in range(4 if square else 8):
            a = pi/4 + i*pi/(2 if square else 4)
            radius = .508 if square else .363
            pin("Clamp bolt", (x+side*.057,radius*cos(a),radius*sin(a)),.032,.023,X,6)
    if not plain:
        pin("Drive boss", (end+.122,0,0),.146,.058)
        pin("Push stud", (end+.194,0,0),.078,.108)
    if plain:
        return
    return loft("Four pleats", linear_rows(square, compression),.021 if square else .017)


def linear_rows(square, compression):
    start, span = -.57, 1.32 - .66*compression
    # Hold each inclined face at constant slant length over the stroke.
    rise = sqrt(.208**2 - (span/8)**2)
    assert .41-rise > .20
    rows = []
    for j in range(9):
        r = .41 if j%2 else .41-rise
        x = start + j*span/8
        if square:
            ring = [(x,u*r,v*r) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        else:
            ring = [(x,r*cos(i*pi/48),r*sin(i*pi/48)) for i in range(96)]
        rows.append(ring)
    return rows


def hinged(compression, *, plain=False, rows_only=False):
    x, z = -.65,-.315
    angle = radians(35-25*compression)
    # The plan outline rounds the wide end and narrows at the hinge.
    def outline(inset):
        return [(.065,-.121)] + [
            (1.18+(.436-inset)*cos(i*pi/32),(.436-inset)*sin(i*pi/32))
            for i in range(-18,19)] + [(.065,.121)]

    def point(d,y,h,a):
        return x+d*cos(a)-h*sin(a), y, z+d*sin(a)+h*cos(a)

    rows = []
    for i in range(49):
        t = i/48
        inset = .025 + (.091+.025*compression)*(1+cos(6*pi*t))/2
        rows.append([point(d,y,.022*(t-.5),angle*t) for d,y in outline(inset)])
    if rows_only:
        return rows
    outlet(x-.055,z)
    block("Throat", (x+.025,0,z), (.16,.315,.225),.027)
    if not plain:
        pin("Hinge barrel", (x,0,z),.087,.374,Y)
    if not plain:
        pin("Hinge pin", (x,0,z),.052,.414,Y)
    for a,sign in [(0,-1),(angle,1)]:
        heights = (-.092,-.008) if sign<0 else (.008,.092)
        loft("Board", [[point(d,y,h,a) for d,y in outline(0)] for h in heights],.014)
        if sign>0:
            for d,w in [(.41,.31),(1.17,.63)]:
                strap = block("Cross strap",point(d,0,.105,a),(.108,w,.029),.007)
                strap.rotation_euler.y = -a
                for y in (-w*.39,w*.39):
                    pin("Rivet",point(d,y,.125,a),.019,.013,(0,-a,0))
            if plain:
                continue
            pin("Drive pin",point(1.47,0,.131,a),.044,.215,Y)
            for y in (-.071,.071):
                ear = block("Drive lug",point(1.47,y,.127,a),(.119,.042,.088),.018)
                ear.rotation_euler.y = -a
    if plain:
        return
    return loft("Fan folds", rows, smooth=True)


def build(study, compression):
    global root, clay
    rig.clear_scene()
    scene = bpy.context.scene
    rig.setup_render(scene, 4)
    rig.setup_world(scene)
    rig.setup_sun(scene, MINER)
    rig.setup_camera(scene, 4, elevation_deg=rig.LEGACY_ELEVATION)
    scene.render.resolution_x = scene.render.resolution_y = 2048
    scene.eevee.taa_render_samples = 16
    clay = Clay().iron
    root = bpy.data.objects.new("Bellows", None)
    scene.collection.objects.link(root)
    root.rotation_euler.z = radians(14)
    if study == "hinged":
        hinged(compression)
    else:
        linear(study == "square", compression)
    return scene


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for study in ("square","round","hinged"):
        for t in (.25,.5,.75,0,1):
            scene = build(study,t)
            if t in (0,1):
                rig.render_to(scene,OUT / f"{study}-{t}.png")
