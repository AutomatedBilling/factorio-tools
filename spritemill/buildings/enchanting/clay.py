"""Three stationary construction studies. Run in Blender from SpriteMill."""
import sys
from pathlib import Path
from math import cos, sin, pi, tau

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core import rig, ironwork as iw
from core.subjects import MINER
from doodads.plain_bellows import Bellows

OUT = Path(__file__).resolve().parents[2]/".preview"/"altar"


def block(p, size, bevel=.025):
    return iw.box("Block", p, size, clay, bevel)


def pin(p, r, length, axis=iw.FRONT):
    return iw.cylinder("Boss", p, r, length, clay, axis)


def link(a, b, w=.12):
    return iw.bar("Lever", a, b, w, w, clay)


def pipe(*points):
    for a, b in zip(points, points[1:]):
        iw.rod("Conduit", a, b, .072, clay)
        direction = (Vector(b)-Vector(a)).normalized()
        for p in (a,b):
            pin(p,.098,.09,direction)


def slab(x,y,z,w,d,h,c=.18):
    a,b=w/2,d/2
    pts=[(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
    return iw.extrude("Cut stone",(x,y,z),pts,h,clay,.035,axis=iw.UP)


def cut(obj, tool):
    mod=obj.modifiers.new("Recess","BOOLEAN")
    mod.operation="DIFFERENCE"
    mod.object=tool
    tool.hide_render=True
    tool.display_type="WIRE"


def seal(top,x,y,z,r,n,inner_star=.75):
    center=(x,y,z)
    for outer,inner in ((1,.91),(.27,.19)):
        cut(top,iw.ring("Channel",center,r*outer,r*inner,.15,clay,bevel=0))
    def star(scale):
        pts=[]
        for i in range(2*n):
            angle=pi/2+i*pi/n
            radius=r*scale*(.86 if i%2==0 else .49)
            pts.append((radius*cos(angle),radius*sin(angle)))
        return iw.extrude("Star",center,pts,.16,clay,0,axis=iw.UP)
    tool=star(1)
    cut(tool,star(inner_star))
    cut(top,tool)
    for i in range(n):
        a=pi/2+(i+.5)*tau/n
        tool=iw.extrude("Rune",(x+.715*r*cos(a),y+.715*r*sin(a),z),
            [(-.09,-.065),(0,0),(.09,-.065),(0,.12)],.13,clay,0,axis=iw.UP)
        tool.rotation_euler.z=a-pi/2
        cut(top,tool)
    bevel=top.modifiers.new("Cut lips","BEVEL")
    bevel.width=.009
    bevel.segments=2


def pump(x,y,z,angle,scale):
    b=Bellows("square",rubber=clay,casting=clay,pins=clay)
    b.root.location=(x,y,z)
    b.root.rotation_euler.z=angle
    b.root.scale=(scale,)*3
    b.pose(0)


def mint():
    slab(0,0,.09,2.76,2.74,.18)
    for s in (-1,1):
        slab(.83*s,-.35,.34,.67,1.86,.4,.12)
        slab(.83*s,-.36,.21,.8,1.98,.13,.13)
        block((s*.84,-1.3,.37),(.27,.12,.34))
        pin((s*.84,-1.38,.39),.075,.07)
    slab(0,-.37,.54,2.42,1.89,.12)
    top=slab(0,-.37,.76,2.54,2.02,.36,.31)
    seal(top,0,-.37,.94,.905,8)
    block((0,1,.5),(2.55,.7,.68))
    pump(-.23,1,1.19,0,.79)
    pin((.85,1.08,1.2),.365,.23)
    iw.ring("Crank rim",(.85,.945,1.2),.36,.28,.08,clay,iw.FRONT)
    pin((.85,.91,1.2),.115,.16)
    link((.43,1,1.19),(1.11,1,1.19),.105)
    for x in (1.02,1.2):
        block((x,.81,1.2),(.075,.12,.69))
    for z in (.88,1.52):
        block((1.11,.81,z),(.25,.12,.075))
    pin((1.11,.83,1.2),.077,.29)
    pipe((-1.02,1,1.19),(-1.21,1,1.19),(-1.21,1,.73))
    for s in (-1,1):
        pipe((-1.21,1,.73),(s*1.37,1,.73),(s*1.37,-.68,.73),(s*1.22,-.68,.73))
        block((s*1.09,-.84,.946),(.17,.28,.054))
        pin((s*1.09,-.84,.99),.052,.04,iw.UP)


def side_pump(s):
    x=s*1.065
    slab(x,0,.13,.81,2.72,.26,.1)
    block((x,.28,.41),(.62,1.4,.32))
    pump(x,.31,.9,-pi/2,.75)
    link((x,-.32,.9),(x,-.64,.9))
    pipe((x,1.06,.9),(x,1.29,.9),(x,1.29,.52))


def dial():
    x=.335
    side_pump(-1)
    for z,r,h in ((.11,1.12,.22),(.26,.97,.13),(.48,.88,.37),(.68,1.065,.13)):
        pin((x,0,z),r,h,iw.UP)
    top=iw.cylinder("Dial",(x,0,.92),1.045,.36,clay,sides=64,bevel=.04)
    seal(top,x,0,1.1,.91,6)
    iw.ring("Collector",(x,0,.49),1.005,.855,.137,clay)
    for i in range(8):
        a=tau*i/8
        p=(x+.96*cos(a),.96*sin(a),.48)
        clamp=block(p,(.19,.21,.38))
        clamp.rotation_euler.z=a
        pin((x+1.06*cos(a),1.06*sin(a),.48),.065,.06,(cos(a),sin(a),0))
    pipe((-1.065,1.29,.52),(.335,1.29,.52),(.335,.93,.52))
    pipe((-1.065,1.29,.52),(-.79,.56,.52),(-.49,.43,.52))
    block((-1.065,-.95,.42),(.55,.59,.42))
    pin((-1.065,-.94,.69),.29,.37,iw.RIGHT)
    for x in (-1.3,-.83):
        link((x,-1.14,.46),(x,-.65,.92))
        link((x,-.65,.92),(x,-.98,1.14))
        pin((x,-.65,.92),.1,.12,iw.RIGHT)
    pin((-1.065,-.65,.92),.073,.58,iw.RIGHT)
    pin((-1.065,-.98,1.14),.092,.59,iw.RIGHT)


def bridge():
    side_pump(1)
    slab(-.36,0,.12,2.1,2.75,.24)
    slab(-.36,0,.43,1.59,2.42,.46)
    top=slab(-.36,-.06,.81,1.65,2.66,.36,.32)
    seal(top,-.36,-.49,.99,.72,5)
    for sign in (-1,1):
        x=-.36+sign*.904
        iw.extrude("Buttress",(x,0,0),[(-1.24,.2),(1.24,.2),(1.24,1.46),
            (.77,1.46),(-.89,.91),(-1.24,.91)],.25,clay,.04,axis=iw.RIGHT).rotation_euler=(pi/2,0,pi/2)
        pipe((1.065,1.29,.52),(x,1.29,.52),(x,1.29,1.19),(x,1,1.19))
        pin((x,-1.24,.63),.115,.105)
        pipe((x,1,1.19),(x,1,1.57),(x,.75,1.57),(x,-.85,1.03),(x,-.85,.86))
        cut(top,iw.box("Trace",(-.36+sign*.31,.68,.99),(.065,.93,.14),clay,0))
    block((-.36,1.06,1.14),(1.7,.35,.37))
    pin((-.36,.87,1.15),.23,.1)
    pin((-.36,.8,1.15),.118,.06)
    block((1.065,-.95,.44),(.59,.54,.45))
    pin((1.065,-.95,.68),.29,.47,iw.RIGHT)
    for x in (.84,1.29):
        link((x,-.97,.56),(x,-.64,.9))
        link((x,-.64,.9),(x,-.88,1.56),.145)
        pin((x,-.64,.9),.12,.13,iw.RIGHT)
        if x > 1:
            link((1.39,-.88,1.56),(1.39,.72,1.34),.12)
            link((1.39,.72,1.34),(1.39,.94,.55))
    for y,z in ((-.64,.9),(-.88,1.56),(.72,1.34)):
        pin((1.065,y,z),.095,.65,iw.RIGHT)


def render(build):
    global clay
    rig.clear_scene()
    scene=bpy.context.scene
    rig.setup_render(scene,6)
    scene.eevee.taa_render_samples=12
    rig.setup_world(scene)
    rig.setup_sun(scene,MINER)
    rig.setup_camera(scene,6,elevation_deg=31 if build is dial else 50)
    ground=rig.setup_ground(MINER)
    clay=iw.Clay().iron
    build()
    ground.hide_render=True
    rig.render_pass(scene,OUT,build.__name__,False)
    for name in ("Fill","SideFill"):
        bpy.data.objects[name].data.energy=0
    scene.world.node_tree.nodes["Background"].inputs[1].default_value=.06
    ground.hide_render=False
    rig.render_pass(scene,OUT,build.__name__,False,shadow=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True,exist_ok=True)
    for study in ((mint,dial,bridge) if not (OUT/"dial-raw.png").exists() else (mint,bridge)):
        render(study)
