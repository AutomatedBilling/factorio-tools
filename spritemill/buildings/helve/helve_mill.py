"""Blender -b -P buildings/helve/helve_mill.py -- H1 H2 H3. Use -- still or -- work for the approved H1d."""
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
    drives.append((gears,.07,1))

from doodads.helve import STUDIES
from doodads.piston import piston
from doodads.examples import yoke

def install(part,at,scale,phase,rotation=None):
    unit=mount(part,palette)
    unit.root.matrix_basis=T(at)@(rotation or Matrix.Identity(4))@Matrix.Scale(scale,4)
    for t in (0,.125,.25,.5,.75,phase):
        unit.pose(t)
    drives.append((unit,phase,1 if part.name.startswith('Helve') else -1))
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
        for height in (.242,.403,.565):
            nut((a,.041,height),.019,(0,-1,0))
        for t in (-1,1):
            block((a,y+dy+t*.151,h/2+.065),(.103,.041,h-.15))
            nut((a,y+dy+t*.107,h))
    for i in (0,1):
        b=y+2*i*dy
        c=z+2*i*dz
        roller=disc((x,b,c),r-.014,half*2-.012,X,80)
        roller.name='Feed roll'
        rollers.append((roller,1-2*i))
        trim=.056
        disc((x+trim/2,b,c),.037,2*half+.36-trim,X)
        for s in (-1,1):
            rim=disc((x+s*(half-.021),b,c),r-.009,.026,X)
            rollers.append((rim,1-2*i))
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
    shaft=disc((a,-.024,z),.024,.236,Y)
    shaft.name='Output shaft'
    rollers.append((shaft,-1))
    block((a,-.063,.18),(.084,.062,.146))
    disc((a,-.057,z),.049,.068,Y).name='Bearing housing'
    ring('Collar',(a,-.089,z),.042,.025,.012,m,Y)
    disc((a,-.143,z),.031,.009,Y).name='Washer'
    bolt=disc((a,-.156,z),.024,.023,(0,-1,0),6)
    bolt.name='Shaft bolt'
    rollers.append((bolt,1))
    if textured:
        mark=box('Witness',(0,.009,.0115),(.027,.007,.002),palette.black,.0006)
        mark.parent=bolt
    for sign in (-1,1):
        nut((a+sign*.033,-.064,.242),.011)
    from core.ironwork import mesh,bar
    # Folded tapered chute from the roll gap to the back edge of the die.
    sections=[(-.069,.109,.377,.119),(-.035,.009,.358,.092),(.103,-.137,.286,.052)]
    verts=[]
    for u,v,w,r in sections:
        verts.extend([(u-r,v,w-.018),(u+r,v,w-.018),(u+r,v,w),(u-r,v,w)])
    faces=[(0,1,2,3),(11,10,9,8)]
    for j in (0,4):
        for k in range(4):
            a=j+k
            b=j+(k+1)%4
            faces.append((a,a+4,b+4,b))
    mesh('Chute',verts,faces,m,(0,0,0),.004)
    for sign in (-1,1):
        points=[(u+sign*(r-.007),v,w+.009) for u,v,w,r in sections]
        for a,b in zip(points,points[1:]):
            bar('Return',a,b,.018,.028,m,.004)
    rod('Stay',(-.035,.009,.343),(-.092,.055,.111),.017,m)

def hammer():
    install(STUDIES['helve-saddle'],(-.057,-.219,.111+1.52*.165),.165,.88)

from core.ironwork import extrude
def deck(r,c,z,h):
    a=r-c
    return extrude('Deck',(0,0,z),[(-a,-r),(a,-r),(r,-a),(r,a),(a,r),(-a,r),(-r,a),(-r,-a)],h,m,.009,axis=Z)

def foundation(key):
    start=set(bpy.context.scene.objects)
    if key in ('H1','H1b','H1c','H1d'):
        deck(.494,.094,.024,.048)
        deck(.461,.078,.058,.023)
        deck(.477,.105,.089,.044)
        for x in (.025,.086,.147,.208):
            block((x,-.402,.12),(.031,.102,.023),.006).name='Skid bar'
    elif key=='H2':
        for x in (-.403,0,.403):
            block((x,0,.034),(.149,.989,.068))
        block((-.17,-.376,.034),(.27,.139,.066))
        for y in (-.356,.356):
            block((0,y,.039),(.988,.123,.063))
        deck(.466,.036,.088,.046)
        for x in (-.407,.407):
            block((x,-.421,.086),(.151,.133,.078))
        for x in (.005,.092,.179,.266):
            block((x,-.401,.118),(.078,.127,.022),.004)
            nut((x,-.436,.13),.011)
    else:
        deck(.478,.274,.0555,.111)
        block((-.157,-.368,.052),(.329,.15,.103),.014)
        for x in (-.38,.38):
            for y in (-.38,.38):
                disc((x,y,.054),.105,.108,Z,12)
                block((x*.84,y*.84,.061),(.185,.18,.116),.026)
        for i in range(4):
            t=.01+.18*i
            nut((.442*sin(t),-.442*cos(t),.111),.017)
    # Recess a separate toothed wheel in a clearance pocket.
    solids=set(bpy.context.scene.objects)-start
    x,y=-.168,-.38
    pocket_start=set(bpy.context.scene.objects)
    deep=key in ('H1c','H1d')
    radius,axle,extra=(.097,.036,.016) if deep else (.082,.084,0)
    if key=='H1d':
        extra=(.280-.185)/2
        axle=.111-.60*radius
        # Outermost rail corner must clear the deck bevel.
        assert (.014+.418+.060+.1085+extra)/2**.5 < .477-.009
    cutter=block((x,y,.119),(.185+2*extra,.084,.234),0)
    for obj in solids:
        mod=obj.modifiers.new('Gear pocket','BOOLEAN')
        mod.operation='DIFFERENCE'
        mod.solver='EXACT'
        mod.object=cutter
    cutter.hide_render=True
    cutter.hide_set(True)
    wheel=ring('Recessed spur',(x,y,axle),radius,.034,.054,m,Y,.002,teeth=20 if deep else 16)
    rollers.append((wheel,1))
    if deep:
        # Hide the underground portion at the fixed foundation plane.
        ground=block((x,y,-.099),(.26,.14,.2),0)
        ground.hide_render=True
        ground.hide_set(True)
        cut=wheel.modifiers.new('Below grade','BOOLEAN')
        cut.operation='DIFFERENCE'
        cut.object=ground
    disc((x,y,axle),.037,.057,Y)
    disc((x,y,axle),.012,.12,Y)
    for s in (-1,1):
        block((x,y+s*.051,.116),(.217+2*extra,.017,.014),.004)
        nut((x+s*(.119+extra),y,.111),.016)
    if key in ('H1b','H1c','H1d'):
        # Center between bed and front-left stud, parallel to the helve.
        xf=R(-pi/4,'Z')@T((.014,-.418,0))@T((-x,-y,0))
        for piece in set(bpy.context.scene.objects)-pocket_start:
            piece.matrix_basis=xf@piece.matrix_basis
    for s in (-1,1):
        for t in (-1,1):
            nut((s*.38,t*.38,.125 if key=='H2' and t<0 else .119 if key=='H3' else .11),.027)

from core.ironwork import Iron
from math import tau

from textures import materials
def independent_nodes(mat):
    tree=mat.node_tree
    for group in tree.nodes:
        if group.type=='GROUP':
            group.node_tree=group.node_tree.copy()
            tree=group.node_tree
            break
    return tree.nodes,tree.links

def roll_surface():
    # Honed steel with elongated contact marks in the cylinder's local frame.
    mat=materials.moving_surface(materials.honed_steel()).copy()
    n,l=independent_nodes(mat)
    bs=next(v for v in n if v.type=='BSDF_PRINCIPLED')
    vec=n.new('ShaderNodeVectorMath')
    vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(15,15,3.8)
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'],vec.inputs[0])
    tex=n.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=1.3
    tex.inputs['Detail'].default_value=4
    l.new(vec.outputs[0],tex.inputs[0])
    mask=n.new('ShaderNodeMapRange')
    mask.inputs[1].default_value=.36
    mask.inputs[2].default_value=.64
    l.new(tex.outputs[0],mask.inputs[0])
    bs.inputs['Metallic'].default_value=.48
    for link in list(bs.inputs['Metallic'].links):
        l.remove(link)
    for slot,dark,light in [('Base Color',(.042,.033,.028,1),(.53,.48,.404,1)),
                            ('Roughness',(.68,)*4,(.42,)*4)]:
        mix=n.new('ShaderNodeMixRGB')
        l.new(mask.outputs[0],mix.inputs[0])
        mix.inputs[1].default_value=dark
        mix.inputs[2].default_value=light
        l.new(mix.outputs[0],bs.inputs[slot])
    # Uneven longitudinal wear tracks provide a readable rotation cue.
    sep=n.new('ShaderNodeSeparateXYZ')
    l.new(vec.outputs[0],sep.inputs[0])
    band=n.new('ShaderNodeMath')
    band.operation='ABSOLUTE'
    l.new(sep.outputs[0],band.inputs[0])
    stripe=n.new('ShaderNodeMapRange')
    stripe.inputs[1].default_value=.035
    stripe.inputs[2].default_value=.26
    l.new(band.outputs[0],stripe.inputs[0])
    for slot,dull in [('Base Color',(.047,.037,.028,1)),('Roughness',(.8,)*4)]:
        mix=n.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value=dull
        l.new(stripe.outputs[0],mix.inputs[0])
        l.new(bs.inputs[slot].links[0].from_socket,mix.inputs[2])
        l.new(mix.outputs[0],bs.inputs[slot])
    return mat

def finish():
    ox=materials.sand_cast_iron()
    nodes,_=independent_nodes(ox)
    strength,lo,hi=materials.seam_layer(ox)
    for n in nodes:
        if n.type=='AMBIENT_OCCLUSION':
            n.inputs['Distance'].default_value=.047
        if n.type=='TEX_NOISE' and n.inputs['Scale'].default_value==6:
            n.inputs['Scale'].default_value=13
    lo.default_value=.38
    hi.default_value=.69
    for node in nodes:
        if node.type=='MIX_RGB' and abs(node.inputs[2].default_value[0]-.094)<.0001:
            node.inputs[2].default_value=(.253,.068,.018,1)
    body=roll_surface()
    axle=materials.moving_surface(palette.honed)

    for obj in scene.objects:
        if obj.type!='MESH' or not obj.data.materials or obj.data.materials[0]!=m:
            continue
        name=obj.name.split('.')[0]
        mat={'Feed roll':body,'Casting':ox,'Bearing housing':ox,'Collar':palette.black,
             'Output shaft':axle,'Washer':palette.black,'Shaft bolt':materials.moving_surface(palette.wear),'Deck':palette.rain_streaked,'Skid bar':palette.burnished,
             'Recessed spur':palette.honed,'Chute':palette.honed,
             'Turned':palette.wear,'Journal':palette.black,
             'Return':palette.wear}.get(name,palette.sand_cast)
        if name=='Deck' and obj.location.z<.08:
            mat=palette.black
        obj.data.materials[0]=mat
    for obj,_ in rollers[:]:
        if obj.name.startswith('Turned'):
            obj.data.materials[0]=axle

for mode in sys.argv[sys.argv.index('--')+1:]:
    textured=mode in ('still','work','test')
    key='H1d' if textured else mode
    drives,rollers=[],[]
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
    palette=Iron() if textured else Clay()
    m=Clay().iron if textured else palette.iron
    foundation(key)
    fixed=set(scene.objects)
    mill()
    hammer()
    for obj in set(scene.objects)-fixed:
        if obj.type in ('MESH','EMPTY') and not obj.parent:
            obj.matrix_basis=R(-pi/4,'Z')@obj.matrix_basis
    if not textured:
        rig.render_to(scene,out/(key+'.png'))
        continue
    finish()
    bases=[(obj,obj.matrix_basis.copy(),sign) for obj,sign in rollers]
    def pose(t):
        for unit,offset,rate in drives:
            unit.pose((offset+rate*t)%1)
        for obj,base,sign in bases:
            obj.matrix_basis=base@R(tau*t*sign,'Z')
    folder=out/'v2'
    folder.mkdir(exist_ok=True)
    scene.render.use_persistent_data=True
    scene.render.resolution_x=scene.render.resolution_y=640
    scene.camera.data.ortho_scale=2.0
    scene.camera.location.x=.23
    scene.camera.location.z-=.095
    scene.cycles.samples=12
    if mode=='still':
        pose(0)
        floor=rig.setup_ground(CHEST)
        floor.is_shadow_catcher=True
        scene.camera.location.x=.5
        scene.camera.data.ortho_scale=3
        scene.render.resolution_x=scene.render.resolution_y=768
        for obj in scene.objects:
            if obj.type=='MESH' and obj!=floor:
                obj.visible_camera=False
        rig.render_to(scene,folder/'shadow.png')
        floor.hide_render=True
        for obj in scene.objects:
            if obj.type=='MESH':
                obj.visible_camera=True
        scene.camera.location.x=.23
        scene.camera.data.ortho_scale=2
        scene.render.resolution_x=scene.render.resolution_y=640
        pose(0)
        rig.render_to(scene,folder/'idle.png')
    else:
        scene.cycles.samples=5
        scene.render.resolution_x=scene.render.resolution_y=512
        for i in (range(48) if mode=='work' else (0,12)):
            pose(i/48)
            rig.render_to(scene,folder/f'frame-{i:02}.png')
