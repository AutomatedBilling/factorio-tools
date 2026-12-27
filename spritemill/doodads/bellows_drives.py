"""Textured hinge review. Blender -b --factory-startup -P doodads/bellows_drives.py"""
import sys
from pathlib import Path
from math import sin, cos, radians, atan2, pi, dist, sqrt, hypot
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doodads import horizontal_bellows as hb
from doodads.hinged_finishes import prepare, skin
from core import rig

H = (-.65, -.315)
WHEEL = (.82, -.82)
FOOT = (1.02, -.87)
SHAFT = (1.36, .95)


def point(a, d, h):
    return H[0]+d*cos(a)-h*sin(a), H[1]+d*sin(a)+h*cos(a)


def eye(t):
    return point(radians(35-25*t), 1.45, .205)


# At the two dead centres the rod and crank are collinear.
hi, lo = [dist(WHEEL, eye(t)) for t in (0,1)]
throw, rod = (hi-lo)/2, (hi+lo)/2


def joint(p, q, r, length, side):
    dx, dz = q[0]-p[0], q[1]-p[1]
    d = hypot(dx,dz)
    u = (r*r+d*d-length*length)/(2*d)
    v = side*sqrt(max(0,r*r-u*u))
    result = p[0]+(dx*u-dz*v)/d, p[1]+(dz*u+dx*v)/d
    assert abs(dist(result,q)-length)<1e-7 and abs(dist(p,result)-r)<1e-7
    return result


def check():
    for i in range(101):
        q = eye(i/100)
        for side in (-1,1):
            joint(WHEEL,q,throw,rod,side)
        j = joint(SHAFT,q,.68,.63,-1)
        assert j[1] > q[1]+.36
        assert .97 < dist(FOOT,q) < 1.72


def metal(obj, mat=None):
    obj.data.materials[0] = iron if mat is None else mat
    return obj


def box(p,y,size,mat=None,angle=0):
    obj = hb.block("Bracket",(p[0],y,p[1]),size,min(.014,min(size)*.21))
    obj.rotation_euler.y = -angle
    return metal(obj,mat)


def axle(p,y,r,w,mat=None,n=48):
    return metal(hb.pin("Journal",(p[0],y,p[1]),r,w,hb.Y,n),mat)


def bar(p,q,y,h,w,mat=None):
    mid = ((p[0]+q[0])/2,(p[1]+q[1])/2)
    return box(mid,y,(dist(p,q),w,h),mat,atan2(q[1]-p[1],q[0]-p[0]))


def cap(p,y,r=.082):
    axle(p,y,r,.093)
    axle(p,y-.052,r*.72,.021,steel)
    axle(p,y-.075,r*.43,.03,steel,6)


def tube(p,q,y,r,mat=None):
    vec = Vector((q[0]-p[0],0,q[1]-p[1]))
    pos = Vector((p[0],y,p[1]))+vec*.5
    return metal(hb.pin("Ram",pos,r,vec.length,vec.to_track_quat('Z','Y').to_euler()),mat)


def hinge(a):
    # Fork cheeks stay with the lower board. The middle knuckle rotates with the leaf.
    for side in (-1,1):
        y = side*.193
        bar(H,point(0,.247,-.112),y,.098,.047)
        axle(H,y,.104,.052)
        box(point(0,.243,-.105),y,(.107,.05,.11))
        axle(point(0,.243,-.097),side*.226,.028,.027,steel,6)
    box(point(0,.24,-.122),0,(.15,.41,.06))
    knuckle = axle(H,0,.091,.33)
    axle(H,0,.047,.492,steel)
    axle(H,-.243,.068,.023,steel)
    axle(H,-.27,.039,.034,steel,6)
    before = set(hb.root.children)
    bar(point(a,.015,.065),point(a,.246,.116),0,.06,.187)
    box(point(a,.205,.117),0,(.161,.264,.051),angle=a)
    x,z = point(a,.215,.152)
    for y in (-.083,.083):
        metal(hb.pin("Leaf bolt",(x,y,z),
                     .024,.023,(0,-a,0),6),steel)
    return (set(hb.root.children) - before) | {knuckle}


def base(k):
    box((.20,-.47),0,(1.58,.32,.113))
    for x in (-.43,.73):
        box((x,-.534),0,(.19,.71,.068))
    if k=="C":
        box((.99,-.47),0,(.87,.31,.112))
        box((1.36,.225),.212,(.154,.16,1.45))
        box((1.36,-.49),.19,(.31,.61,.11))
        bar((.99,-.45),(1.36,.04),.21,.093,.112)
        axle(SHAFT,.212,.144,.246)
        axle(SHAFT,.132,.069,.67,steel)
        axle(SHAFT,.391,.109,.11)
        return
    box((.06,-.49),0,(.156,.663,.093))
    p = WHEEL if k=="A" else FOOT
    for y in (-.256,.256):
        box((.32,-1.313),y,(1.82,.134,.104))
        for x in (-.43,.73):
            box((x,-.922),y,(.113,.113,.703))
            box((x,-1.236),y,(.21,.16,.079))
        bar((-.42,-1.21),(.06,-.49),y,.074,.085)
    box((p[0],p[1]),0,(.167,.70,.157))
    if k=="A":
        axle(p,0,.12,.79)
        axle(p,-.032,.068,1.03,steel)
        axle(p,.435,.108,.097)
    else:
        bar((.73,-1.26),p,-.25,.103,.107)
        axle(p,-.423,.063,.43,steel)


def drive(k,t):
    a = radians(35-25*t)
    q = eye(t)
    hinge(a)
    base(k)
    # Heel saddle transfers the link load across the width of the board.
    box(point(a,1.43,.115),0,(.176,.49,.046),angle=a)
    for y in (-.185,.185) if k!="C" else (-.098,.098):
        box(point(a,1.45,.167),y,(.109,.063,.129),angle=a)
        axle(q,y,.061,.063)
    if k=="C":
        axle(q,0,.034,.30,steel)
        j = joint(SHAFT,q,.68,.63,-1)
        bar(SHAFT,j,-.101,.122,.076)
        cap(SHAFT,-.101,.124)
        axle(j,-.054,.041,.236,steel)
        cap(j,-.101)
        bar(j,q,0,.074,.064,steel)
        axle(j,0,.063,.075)
        axle(q,0,.063,.075)
        axle(q,-.15,.044,.028,steel,6)
        return
    y = -.625 if k=="A" else -.594
    axle(q,-.214,.043,.91,steel)
    axle(q,-.357,.062,.26)
    cap(q,y)
    if k=="A":
        j = joint(WHEEL,q,throw,rod,1)
        phase = atan2(j[1]-WHEEL[1],j[0]-WHEEL[0])
        axle(WHEEL,-.452,.385,.090)
        axle(WHEEL,-.503,.324,.026,steel)
        axle(WHEEL,-.521,.306,.018)
        axle(WHEEL,-.531,.112,.041)
        axle(WHEEL,-.559,.056,.029,steel,6)
        for i in range(1,6):
            angle = phase+i*pi/3
            axle((WHEEL[0]+.255*cos(angle),WHEEL[1]+.255*sin(angle)),-.538,.026,.027,steel,6)
        axle(j,-.565,.044,.175,steel)
        bar(j,q,y,.086,.065,steel)
        cap(j,y)
    else:
        def along(s):
            return tuple(u+(v-u)*s/dist(FOOT,q) for u,v in zip(FOOT,q))
        tube(along(.076),along(.873),y,.105)
        tube(along(.87),along(.88),y,.097,steel)
        tube(along(.878),q,y,.048,steel)
        for d in (.125,.781,.842):
            tube(along(d-.022),along(d+.022),y,.118,steel if d==.781 else iron)
        cap(FOOT,y,.099)


def render():
    global iron, steel
    check()
    folder = hb.OUT / "drives"
    folder.mkdir(parents=True,exist_ok=True)
    rest = None
    for t in (0,1):
        scene, chamber, rest = prepare(t, rest=rest)
        chamber.data.materials[0] = skin("R3")
        iron = bpy.data.objects["Throat"].data.materials[0]
        steel = bpy.data.objects["Hinge pin"].data.materials[0]
        for obj in list(scene.objects):
            if obj.name.split(".")[0] in ("Drive pin","Drive lug","Hinge pin","Hinge barrel"):
                bpy.data.objects.remove(obj,do_unlink=True)
        fixed = set(scene.objects)
        for k in "ABC":
            drive(k,t)
            hb.root.location = (-.19,0,-.35 if k=="C" else .33)
            rig.render_to(scene,folder/f"{k}-{t}.png")
            for obj in set(scene.objects)-fixed:
                bpy.data.objects.remove(obj,do_unlink=True)


if __name__=="__main__":
    render()
