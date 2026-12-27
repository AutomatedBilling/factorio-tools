"""Blender 4.4: blender -b --factory-startup -P buildings/mills/wood_mills.py"""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import PREVIEW

from math import pi, sin, cos

import bpy
from mathutils import Vector as V

from core import rig

OUT = PREVIEW / "wood-mills"
OUT.mkdir(parents=True, exist_ok=True)


def box(p, size, name="Timber", bevel=.014):
    obj = rig.add_box(name, size, (0,0,0), clay, bevel)
    obj.location = p
    return obj


def span(a, b, w, d=None, name="Brace", round_bar=False):
    a, b = V(a), V(b)
    v = b-a
    if round_bar:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=w, depth=v.length, location=(a+b)/2)
        obj = bpy.context.object
        obj.data.materials.append(clay)
        obj.name = name
        m = obj.modifiers.new("Edge", "BEVEL")
        m.width, m.segments = min(.012, w*.14), 2
    else:
        obj = box((a+b)/2, (w, d or w, v.length), name, min(.012, w*.14))
    obj.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
    return obj


def rod(a, b, r, name="Pin"):
    return span(a, b, r, name=name, round_bar=True)


def pin(x, y, z, r=.034):
    rod((x,y,z), (x,y-.05,z), r)


def wheel(x, y, z, r, paddle=False):
    def point(t, radius, dy=0):
        return (x+radius*cos(t), y+dy, z+radius*sin(t))
    for offset in ([-.26,.26] if paddle else [0]):
        for i in range(16):
            a = i*pi/8
            span(point(a,r,offset),point(a+pi/8,r,offset),r*.12,
                 .115 if paddle else .105,"Rim")
            if i%2 == 0:
                span(point(a,0,offset),point(a,r,offset),r*.087,.086,"Spoke")
                pin(*point(a,r,offset-.05),r*.032)
        rod(point(0,0,offset-.102),point(0,0,offset+.102),r*.21,"Hub")
    if paddle:
        for i in range(12):
            a = i*pi/6
            span(point(a,r*.89),point(a,r*1.18),.058,.655,"Paddle")
    rod((x,y-.43 if paddle else y-.15,z),(x,y+(.65 if paddle else .32),z),r*.115,"Axle")


def bed():
    for side in (-1,1):
        x = side*1.18
        box((x,0,.105),(.26,2.84,.21),"Sill")
        for y in (-1.13,.99):
            box((x,y,.53),(.19,.19,.87),"Post")
            span((x,y,.26),(x,y*.5,.88),.115)
        box((x,0,.95),(.21,2.65,.16),"Runner")
        for i in range(3):
            box((x,-.49,.29+i*.205),(.09,1.36,.2),"Bin side")
    for y in (-.84,1.01):
        box((0,y,.19),(2.68,.18,.16))
    for i in range(3):
        box((0,-1.245,.285+i*.2),(2.44,.085,.195),"Bin wall")
    box((0,-1.25,.855),(2.65,.15,.11),"Bin lip")
    for x in (-1.13,1.13):
        box((x,-1.305,.525),(.115,.055,.64),"Strap")
        for z in (.29,.73):
            pin(x,-1.33,z)


def gate(x, y, width, bottom, top):
    for sign in (-1,1):
        u = x+sign*width
        box((u,y,(bottom+top)/2),(.145,.18,top-bottom),"Guide")
        box((u,y,bottom+.085),(.225,.26,.17),"Shoe")
        span((u,y,top-.37),(u-sign*.31,y,top),.084)
        box((u-sign*.105,y,top-.52),(.074,.105,.78),"Sash")
        pin(u,y-.087,top-.14)
    box((x,y,top),(2*width+.37,.24,.15),"Header")
    box((x,y,top-.31),(width*2-.08,.145,.104),"Sash rail")
    box((x,y,(top-.31+bottom)/2),(.036,.155,top-.31-bottom),"Blade",.003)
    for i in range(10):
        box((x,y-.081,bottom+.39+.06*i),(.038,.034,.034),"Tooth",.001).rotation_euler.x=.78


def saw(kind):
    bed()
    if kind == "C":
        gate(0,.05,1.16,1.025,2.36)
        for s in (-1,1):
            span((s*1.16,.82,1),(s*1.16,.08,1.79),.115)
            span((s*.16,.08,1.14),(s*.68,-.84,1.01),.36,.09,"Chute")
            span((s*.34,.08,1.21),(s*.86,-.84,1.08),.061,.14,"Fence")
            span((s*.144,.04,1.312),(s*.55,-.75,1.21),.26,.236,"Split timber")
        for y in (.36,.79,1.21):
            rod((-1.16,y,1.09),(1.16,y,1.09),.105,"Roller")
        rod((0,.06,1.46),(0,1.42,1.46),.27,"Stock")
        box((0,-.7,.965),(2.42,.127,.102),"Chute support")
        box((-.94,-.265,1.245),(.15,.15,.53),"Bearing post")
        wheel(-.94,-.49,1.5,.425)
        span((-1.17,-.58,1.68),(-.77,-.018,2.04),.066,.072,"Pitman")
        pin(-1.17,-.555,1.68,.06)
        return

    rod((-1.22,-.57,.932),(1.22,-.57,.932),.066,"Cradle hinge")
    box((0,1.26,.49),(2.39,.155,.14),"Rack tie")
    for x in (-.82,.82):
        span((x,-.23,1.04),(x,1.33,1.59),.136,.145,"Feed rack")
        box((x,1.26,.99),(.135,.15,1.26))
        box((x,-.31,.91),(.16,.87,.19),"Cradle")
        rod((x,-.34,.94),(x,-.34,1.18),.074,"Stop")
    for y in (.5,.99):
        rod((-1.09,y,1.327+.35*y),(1.09,y,1.327+.35*y),.222,"Stock")
    rod((-1.09,-.19,1.29),(1.09,-.19,1.29),.243,"Working log")
    if kind == "A":
        gate(0,-.18,1.18,1.02,2.49)
        for x in (-1.18,1.18):
            span((x,-1,1),(x,-.18,1.95),.112)
        box((-.89,-.74,1.21),(.145,.145,.55),"Bearing post")
        span((-1.18,-.74,1.02),(-.89,-.74,1.35),.115)
        wheel(-.89,-.94,1.47,.51)
        span((-1.14,-1.04,1.73),(-.85,-.26,2.18),.082,.075,"Pitman")
        pin(-1.14,-1.01,1.73,.065)
    else:
        for y in (-.65,.195):
            box((0,y,1.068),(2.74,.13,.125),"Track")
            for x in (-1.29,1.29):
                box((x,y,1.195),(.104,.18,.186),"Buffer")
        for x in (-1,1):
            box((x,-.19,1.37),(.108,.74,.106),"Clamp")
            box((x,-.58,1.24),(.1,.107,.32))
        # Crosswise portal rides both longitudinal tracks.
        start = set(bpy.context.scene.objects)
        gate(0,0,.425,1.23,2.55)
        for obj in set(bpy.context.scene.objects)-start:
            obj.location = (.28-obj.location.y,-.225+obj.location.x,obj.location.z)
            obj.rotation_euler.rotate_axis("Z",pi/2)
        for y in (-.65,.2):
            box((.28,y,1.203),(.73,.2,.108),"Truck")
            for x in (.04,.52):
                rod((x,y-.134,1.203),(x,y+.13,1.203),.081,"Roller")
                span((x,y,1.25),(.28,y,1.71),.076)
        wheel(.28,-.94,1.84,.374)
        span((.56,-1.04,1.8),(.28,-.32,2.24),.071,.082,"Pitman")
        pin(.56,-1.01,1.8,.066)


def paddle_wheel(style):
    """Keep all three rotors inside the original trestles."""
    x, y, z = -.48, -.565, 1.417

    def point(a, r, offset):
        return (x+r*cos(a), y+offset, z+r*sin(a))

    def hoop(offset, inner, outer, depth, sector=None):
        # Shared vertices close the hoop. Separate sectors end on radial planes.
        n = 128 if sector is None else 1
        verts, faces = [], []
        for i in range(128 if sector is None else 2):
            a = i*2*pi/n if sector is None else (sector+i)*pi/4
            for r, d in ((inner,-1),(outer,-1),(outer,1),(inner,1)):
                verts.append(point(a,r,offset+d*depth/2))
        for i in range(n):
            j = (4*i+4) % len(verts)
            for k in range(4):
                h = (k+1)%4
                faces.append((4*i+k, j+k, j+h, 4*i+h))
        if sector is not None:
            faces.extend([(0,1,2,3),(7,6,5,4)])
        mesh = bpy.data.meshes.new("Rim")
        mesh.from_pydata(verts,[],[face[::-1] for face in faces])
        mesh.update()
        ob = bpy.data.objects.new("Hoop" if sector is None else "Miter",mesh)
        bpy.context.collection.objects.link(ob)
        mesh.materials.append(clay)
        bevel = ob.modifiers.new("Eased edge","BEVEL")
        bevel.width = .013 if sector is None else .005
        bevel.segments = 3

    # The smaller wheel behind the rotor shares the same continuous rim.
    rear = .62-y
    hoop(rear,.429,.488,.105)
    for i in range(8):
        a = i*pi/4
        spoke = box(point(a,.251,rear),(.383,.078,.048),"Drive spoke",.006)
        spoke.rotation_euler.y = -a
    rod(point(0,0,rear-.102),point(0,0,rear+.102),.097,"Rear hub")
    rod(point(0,0,rear-.15),point(0,0,rear+1.06),.053,"Rear axle")

    for side in (-1,1):
        dy = side*.26
        if style == "W3":
            plate = rod(point(0,0,dy-.046),point(0,0,dy+.046),.875,"Cheek")
            plate.modifiers.clear()
            for i in range(6):
                a = (i+.5)*pi/3
                tool = rod(point(a,.526,dy-.14),point(a,.526,dy+.14),.197)
                cut = plate.modifiers.new("Lightening hole","BOOLEAN")
                cut.operation = "DIFFERENCE"
                cut.object = tool
                bpy.context.view_layer.objects.active = plate
                bpy.ops.object.modifier_apply(modifier=cut.name)
                bpy.data.objects.remove(tool,do_unlink=True)
            edge = plate.modifiers.new("Soft edges","BEVEL")
            edge.width, edge.segments = .009, 2
            hoop(dy,.793,.895,.128)
        else:
            count = 6 if style == "W1" else 8
            if style == "W1":
                hoop(dy,.746,.894,.122)
            for i in range(count):
                a = i*2*pi/count + (pi/6 if count == 6 else 0)
                if count == 8:
                    hoop(dy,.741,.915,.123,i)
                    rod(point(a,.819,dy+side*.05),point(a,.819,dy+side*.083),.033)
                beam = box(point(a,.455,dy),(.667,.092,.106 if count==6 else .084),"Spoke")
                beam.rotation_euler.y = -a
        rod(point(0,0,dy-.082),point(0,0,dy+.082),.211,"Hub flange")
    rod(point(0,0,-.35),point(0,0,.35),.146,"Hub barrel")
    count = 8 if style == "W2" else 12
    for i in range(count):
        a = (i+.5)*2*pi/count
        board = box(point(a,.889,0),(.226,.523,.055),"Paddle",.008)
        board.rotation_euler.y = -a



def water(style):
    for x in (-1.26,.31,1.2):
        box((x,0,.1),(.19,2.65,.2),"Sill")
    for y in (-1.14,.04,1.08):
        box((0,y,.234),(2.82,.18,.16),"Tie")
    for y in (-1.09,.04):
        for x in (-1.24,.27):
            span((x,y,.29),(-.48,y,1.395),.139)
        box((-.48,y,1.36),(.57,.18,.16),"Bearing")
        box((-.48,y,1.5),(.33,.2,.139),"Cap")
        for x in (-.67,-.29):
            pin(x,y-.09,1.37)
    if style == "water":
        wheel(-.48,-.565,1.417,.851,True)
    else:
        paddle_wheel(style)
    rod((-.48,-1.26,1.417),(-.48,.68,1.417),.117)
    for x in (.41,1.24):
        for y in (-.12,1.04):
            box((x,y,.77),(.146,.14,1.1))
        span((x,1.04,.36),(x,-.12,1.22),.105)
    for i in range(6):
        box((.855,-.18+.234*i,1.32),(1.17,.23,.134),"Deck")
    rod((.855,.46,.47),(.855,.46,1.6),.093,"Spindle")
    for z in (1.48,1.68):
        rod((.855,.46,z-.095),(.855,.46,z+.095),.528,"Stone")
    for i in range(4):
        a = i*pi/2
        for j in range(3):
            r = .175+.085*j
            obj = box((.855+r*cos(a),.46+r*sin(a),1.85+.142*j),
                      (.063,r*2+.05,.174),"Hopper")
            obj.rotation_euler = (0,.54,a)
    for x in (.51,1.19):
        box((x,.46,1.995),(.074,.076,.55),"Hopper support")
    if style == "water":
        wheel(-.48,.62,1.417,.46)
    box((-.48,.72,1.07),(.16,.18,.78),"Rear bearing")
    span((-.48,1.08,.25),(-.48,.72,.92),.137)
    rod((-.48,.62,1.417),(-.48,.84,1.417),.102,"Hub")


def render(key):
    global clay
    rig.clear_scene()
    scene = bpy.context.scene
    clay = rig.material("Clay",(.46,)*3,.78)
    if key.startswith("W1-"):
        from buildings.mills.mill_finishes import dress
        water("W1")
        dress(key[3:], box, rod)
    elif key in ("water","W1","W2","W3"):
        water(key)
    else:
        saw(key)
    for ob in list(scene.objects):
        ob.location.rotate(turn)
        ob.rotation_euler.rotate(turn)
    rig.setup_world(scene)
    scene.world.node_tree.nodes.get("Background").inputs[1].default_value = .24
    cam = rig.setup_camera(scene,4, elevation_deg=rig.LEGACY_ELEVATION)
    cam.location.z += 1.16
    for pos, energy, size in [((-3,-4,6),475,3),((3,2,5),310,2.5)]:
        bpy.ops.object.light_add(type="AREA",location=pos)
        lamp = bpy.context.object
        lamp.data.energy, lamp.data.size = energy, size
        rig.look_at(lamp,(0,0,1))
    bpy.ops.mesh.primitive_plane_add(size=40)
    bpy.context.object.data.materials.append(rig.material("Floor",(.103,)*3))
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    rig.render_to(scene,OUT/(key+".png"))


from mathutils import Euler
turn = Euler((0,0,-.34))
if __name__ == "__main__":
    keys = ("water","W1","W2","W3") if "wheels" in sys.argv else ("A","C","D","water")
    if "finishes" in sys.argv:
        from buildings.mills.mill_finishes import PALETTES
        keys = ["W1-"+name for name in PALETTES]
    for key in keys:
        render(key)
