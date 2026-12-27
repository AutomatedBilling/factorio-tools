"""Blender -b -P buildings/studies/one_tile.py -- A B C. Grayscale review only."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import PREVIEW

from math import pi, sin, cos, atan2
from dataclasses import replace
import bpy
from mathutils import Matrix, Vector
from core import rig
from core.subjects import CHEST
from core.ironwork import Clay, box, cylinder, ring, rod
from doodads.mount import mount
from doodads.gears import gear_pair
from doodads.slider_crank import slider_crank

X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
T=Matrix.Translation
R=lambda a,k: Matrix.Rotation(a,4,k)
out=PREVIEW / 'one-tile'
out.mkdir(parents=True,exist_ok=True)

def block(p,d,b=.012):
    return box('Casting',p,d,m,b)

def disc(p,r,h,axis=Z,n=48):
    return cylinder('Turned',p,r,h,m,axis,n,min(.006,h*.18,r*.14))

def nut(p,r=.022,axis=Z):
    disc(p,r*1.28,.009,axis)
    disc(Vector(p)+Vector(axis)*.013,r,.023,axis,6)

def drive(at,r,rot):
    # Host bearing blocks replace the workshop trestle.
    pair=replace(gear_pair(r,r,16,16,'coplanar',face_width=.38*r),build=None)
    gears=mount(pair,palette)
    gears.root.matrix_basis=T(at)@rot
    gears.pose(.07)

def foot(w,d):
    block((0,0,.036),(w,d,.072),.025)
    block((0,0,.088),(w-.066,d-.068,.046))
    for s in (-1,1):
        for t in (-1,1):
            nut((s*(w/2-.06),t*(d/2-.061),.111))

def horizontal(low):
    foot(.91,.84)
    r=.128 if low else .157
    y=.119 if low else .028
    z=.267 if low else .309
    dy=.052 if low else 0
    dz=(r*r-dy*dy)**.5
    x=.04 if low else -.032
    half=.198 if low else .247
    for s in (-1,1):
        a=x+s*(half+.046)
        h=z+2*dz+.133
        block((a,y+dy,(h+.11)/2),(.09,.329,h-.11),.029)
        block((a,y,.15),(.126,.435,.088))
        for t in (-1,1):
            block((a,y+dy+t*.151,h/2+.065),(.103,.041,h-.15))
            nut((a,y+dy+t*.107,h))
        if not low:
            block((a,y,.735),(.128,.386,.066))
            disc((a,y,.806),.061,.095)
            nut((a,y,.857),.033)
    for i in (0,1):
        b=y+2*i*dy
        c=z+2*i*dz
        disc((x,b,c),r-.014,half*2-.012,X,80)
        trim=.125 if low and i==0 else 0
        disc((x+trim/2,b,c),.037,2*half+.36-trim,X)
        for s in (-1,1):
            disc((x+s*(half-.021),b,c),r-.009,.026,X)
            disc((x+s*(half+.092),b,c),.093,.036,X)
            ring('Journal',(x+s*(half+.111),b,c),.072,.04,.018,m,X)
            if trim and s<0:
                continue
            nut((x+s*(half+.18),b,c),.027,(s,0,0))
    drive((x+half+.145,y+dy,z+dz),r,R(pi/2-atan2(dy,dz),'X')@R(pi/2,'Z'))
    # Tray and braces
    lip=z+dz-.021
    end=y-(.084 if low else .131)
    block((x,(end-.411)/2,lip-.018),(half*1.91,end+.411,.036))
    for s in (-1,1):
        a=x+s*(half-.022)
        block((a,(end-.411)/2,lip+.012),(.038,end+.411,.043))
        rod('Stay',(a,-.318,lip-.034),(a,-.091,.133),.024,m)
    if low:
        feeder(x-half-.217,y,z,x,lip)
    else:
        block((x,y,.787),(.652,.15,.078),.025)
        disc((x,y,.839),.105,.057)
        disc((x,y,.9),.04,.113)
        ring('Adjustment rim',(x,y,.966),.23,.194,.042,m)
        for i in range(5):
            a=i*2*pi/5
            rod('Spoke',(x,y,.963),(x+.207*cos(a),y+.207*sin(a),.963),.014,m)
        disc((x,y,.966),.061,.061)
        nut((x,y,.998),.032)
        disc((x+.211,y,1.02),.023,.1)

def feeder(a,y,z,x,lip):
    unit=mount(slider_crank(.35,1.06,phase=0),palette)
    # Locate from crank axis instead of the fixture origin.
    local=unit.children['mount'].root.matrix_basis.copy()
    scale=.155
    unit.root.matrix_basis=T((a,y,z))@R(-pi/2,'Z')@Matrix.Scale(scale,4)@local.inverted()
    block((a+.044,-.065,.136),(.135,.515,.054))
    for phase in (0,.5,.25):
        unit.pose(phase)
        tip=(unit.root.matrix_basis@unit.seat(('mount','track','output'))).translation
        print('SHOE',phase,tuple(tip))
        assert -.411 < tip.y-.024 and tip.y+.024 < y-.128
    top=lip+.085
    block((a,tip.y,(top+z)/2),(.036,.035,top-z+.025))
    block(((a+x)/2,tip.y,top),(x-a+.035,.039,.032))
    block((x,tip.y,lip+.047),(.25,.047,.082))
    for s in (-1,1):
        nut((x+s*.085,tip.y,lip+.09),.014)

def upright():
    foot(.94,.78)
    y=.056
    r=.202
    block((0,y,.161),(.836,.497,.099),.034)
    for s in (-1,1):
        a=s*r
        disc((a,y,.234),.197,.056)
        disc((a,y,.398),.18,.267,Z,80)
        for h in (.281,.514):
            disc((a,y,h),.19,.027)
        disc((a,y,.55),.151,.041)
        disc((a,y,.617),.052,.188)
        nut((a,y,.714),.039)
        for t in (-1,1):
            xx=a+t*.117
            block((xx,.291,.373),(.069,.091,.352))
            nut((xx,.291,.563))
        block((a,.229,.544),(.313,.234,.047))
    drive((0,y,.628),r,R(-pi/2,'X'))
    block((0,-.274,.245),(.479,.279,.071))
    for s in (-1,1):
        rod('Guide',(s*.205,-.389,.298),(s*.061,-.139,.298),.029,m)
        block((s*.149,-.267,.162),(.06,.15,.125))

for key in sys.argv[sys.argv.index('--')+1:]:
    rig.clear_scene()
    scene=bpy.context.scene
    rig.setup_render(scene,2)
    rig.setup_world(scene)
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    rig.setup_sun(scene,CHEST)
    rig.setup_camera(scene,2, elevation_deg=rig.LEGACY_ELEVATION)
    scene.camera.location.z+=.435
    scene.camera.data.ortho_scale=1.52
    scene.render.engine='CYCLES'
    scene.cycles.samples=24
    scene.cycles.use_denoising=True
    palette=Clay()
    m=palette.iron
    if key=='C':
        upright()
    else:
        horizontal(key=='B')
    for obj in scene.objects:
        if obj.type in ('MESH','EMPTY') and not obj.parent:
            obj.matrix_basis=R({'A':-.29,'B':.42,'C':-.15}[key],'Z')@obj.matrix_basis
    rig.render_to(scene,out/(key+'.png'))
