"""Blender -b -P buildings/studies/low_feed.py -- B1 B2 B3. Grayscale review only."""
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

from doodads.helve import STUDIES
from doodads.piston import piston
from doodads.examples import yoke

def install(part,at,scale,phase,rotation=None):
    unit=mount(part,palette)
    unit.root.matrix_basis=T(at)@(rotation or Matrix.Identity(4))@Matrix.Scale(scale,4)
    for t in (0,.125,.25,.5,.75,phase):
        unit.pose(t)
    return unit

def mill():
    x,y,z=-.077,.176,.267
    half=.166
    r,dy=.126,.039
    dz=(r*r-dy*dy)**.5
    for s in (-1,1):
        a=x+s*(half+.046)
        h=z+2*dz+.133
        block((a,y+dy,(h+.11)/2),(.09,.329,h-.11),.029)
        block((a,y,.15),(.126,.435,.088))
        for t in (-1,1):
            block((a,y+dy+t*.151,h/2+.065),(.103,.041,h-.15))
            nut((a,y+dy+t*.107,h))
    for i in (0,1):
        b=y+2*i*dy
        c=z+2*i*dz
        disc((x,b,c),r-.014,half*2-.012,X,80)
        trim=.056
        disc((x+trim/2,b,c),.037,2*half+.36-trim,X)
        for s in (-1,1):
            disc((x+s*(half-.021),b,c),r-.009,.026,X)
            disc((x+s*(half+.092),b,c),.093,.036,X)
            ring('Journal',(x+s*(half+.111),b,c),.072,.04,.018,m,X)
            if s<0 or i==0:
                continue
            nut((x+s*(half+.18),b,c),.027,(s,0,0))
    drive((x+half+.145,y+dy,z+dz),r,R(pi/2-atan2(dy,dz),'X')@R(pi/2,'Z'))

    # A right angle takeoff on the lower roll, facing the viewer.
    a=.386
    pair=replace(gear_pair(.09,.09,14,14,'bevel',face_width=.037),build=None)
    install(pair,(a,y,z),1,.07,R(pi,'Z')@R(-pi/2,'Y'))
    disc((.277,y,z),.028,.082,X)
    disc((a,-.024,z),.024,.236,Y)
    block((a,-.063,.18),(.084,.062,.146))
    disc((a,-.057,z),.049,.068,Y)
    ring('Collar',(a,-.089,z),.042,.025,.012,m,Y)
    nut((a,-.143,z),.024,(0,-1,0))
    for sign in (-1,1):
        nut((a+sign*.033,-.064,.242),.011)
    # Short infeed between the tool and the rolls
    block((x,.003,.349),(.304,.193,.036))
    for sign in (-1,1):
        u=x+sign*.139
        block((u,.003,.377),(.029,.19,.033))
        rod('Brace',(u,-.061,.338),(u,.059,.151),.021,m)

def hammer():
    install(STUDIES['helve-saddle'],(-.091,-.237,.111+1.52*.165),.165,.88)

def transmission(a,height):
    # Equal pulleys on the takeoff and flywheel shafts
    disc((a,-.162,height),.014,.128,Y)
    belt_y=-.116
    v=Vector((a-.386,0,height-.267))
    normal=Vector((v.z,0,-v.x)).normalized()
    for x,z in ((a,height),(.386,.267)):
        disc((x,belt_y,z),.046,.032,Y)
        for d in (-1,1):
            disc((x,belt_y+d*.015,z),.052,.006,Y)
    for side in (-1,1):
        start=Vector((.386,belt_y,.267))+side*.047*normal
        from core.ironwork import bar
        bar('Drive belt',start,start+v,.012,.021,m,.003)


def spring_press():
    a,b=-.048,-.229
    scale=.169
    assert .111+scale*(1.855+1.5115+.245) < .722
    transmission(a,.111+scale*.655)
    install(piston(),(a,b,.111+1.855*scale),scale,.79)
    for sign in (-1,1):
        u=a+sign*.201
        block((u,b+.027,.446),(.048,.088,.662))
        block((u,b+.027,.151),(.082,.134,.079))
        nut((u,b+.027,.818),.024)
    block((a,b+.027,.783),(.47,.141,.069),.019)
    disc((a,b,.74),.074,.036)
    disc((a,b,.844),.064,.064)
    nut((a,b,.881),.031)

def slot_press():
    a,b=.016,-.232
    scale=.211
    unit=install(yoke(),(a,b,.553),scale,.0625,R(pi/2,'Y'))
    # Back of the rotated fixture is now a vertical spine.
    block((a-.154,b,.247),(.054,.176,.275))
    block((a-.154,b,.151),(.105,.222,.079))
    block((a,b-.04,.146),(.224,.195,.07))
    disc((a,b-.059,.183),.089,.019)
    tip=(unit.root.matrix_basis@unit.seat(('track','output'))).translation
    disc(tip,.056,.037)
    assert .553-scale*1.615-.0185 >= .1925
    transmission(a,.553)
    ring('Flywheel rim',(a,b,.553),.148,.126,.023,m,Y)
    for j in range(6):
        t=2*pi*(j/6+.1875)
        rod('Rim link',(a+.109*cos(t),b,.553+.109*sin(t)),
            (a+.133*cos(t),b,.553+.133*sin(t)),.009,m)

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
    foot(.976,.976)
    fixed=set(scene.objects)
    mill()
    {'B1':hammer,'B2':spring_press,'B3':slot_press}[key]()
    for obj in set(scene.objects)-fixed:
        if obj.type in ('MESH','EMPTY') and not obj.parent:
            obj.matrix_basis=R(-pi/4,'Z')@obj.matrix_basis
    rig.render_to(scene,out/(key+'.png'))
