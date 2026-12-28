"""Blender 4.4 background build for the Grommet Engine clay review."""
from pathlib import Path
from math import radians
import bpy as b
from mathutils import Vector, Matrix

out = Path(__file__).resolve().parents[1] / '.preview' / 'sleeping-dog'
out.mkdir(parents=True, exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
clay = b.data.materials.new("Porcelain study")
clay.diffuse_color = (.53,.53,.53,1)
clay.roughness = .68


def group(name, origin):
    obj = b.data.objects.new(name, None)
    s.collection.objects.link(obj)
    obj.location = origin
    b.context.view_layer.update()
    return obj


def finish(obj, name):
    obj.name = name
    obj.data.materials.append(clay)
    obj.parent = root
    obj.matrix_parent_inverse = root.matrix_world.inverted()
    return obj


def egg(name, pos, size, angle=0, tilt=0):
    b.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, location=pos)
    obj = b.context.object
    obj.rotation_euler = (radians(tilt),0,radians(angle))
    for v in obj.data.vertices:
        v.co = Vector(a*c for a,c in zip(v.co,size))
    b.ops.object.shade_smooth()
    return finish(obj,name)


def sweep(name, points):
    curve = b.data.curves.new(name,'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = 1
    curve.bevel_resolution = 6
    curve.use_fill_caps = True
    line = curve.splines.new('BEZIER')
    line.bezier_points.add(len(points)-1)
    line.radius_interpolation = 'BSPLINE'
    for p,(x,y,z,r) in zip(line.bezier_points,points):
        p.co = x,y,z
        p.radius = r
        p.handle_left_type = p.handle_right_type = 'AUTO'
    obj = b.data.objects.new(name,curve)
    s.collection.objects.link(obj)
    return finish(obj,name)


def fuse(name, parts):
    b.ops.object.select_all(action='DESELECT')
    for obj in parts:
        obj.select_set(True)
    a = parts[0]
    b.context.view_layer.objects.active = a
    b.ops.object.join()
    a.name = name
    a.data.remesh_voxel_size = .023
    b.ops.object.voxel_remesh()
    mod = a.modifiers.new('Palm smoothing','SMOOTH')
    mod.iterations = 26
    mod.factor = .88
    b.ops.object.modifier_apply(modifier=mod.name)
    b.ops.object.shade_smooth()
    return a


root = group('01   Sleeping hound',(0,0,0))
body = fuse('Shoulder and curled back',[
    egg('Chest',(-.94,.32,.73),(.81,.81,.78)),
    egg('Ribs',(-.36,.72,.75),(1.04,.69,.74),15),
    egg('Spine',(.54,.61,.74),(1.04,.84,.76),-12),
    egg('Rump',(1.22,.32,.7),(.79,.9,.72),-25)])
egg('Folded thigh',(.99,-.35,.57),(.86,.94,.6),-35)
egg('Hock',(.56,-.88,.26),(.78,.34,.28),-13)
for i in range(3):
    egg('Hind toes',(.08,-.68-.142*i,.19),(.26,.11,.14),-5)
sweep('Curled tail',[(1.61,.35,.55,.13),(1.91,-.25,.34,.18),
    (1.77,-.91,.22,.22),(1.18,-1.4,.21,.205),(.41,-1.59,.17,.16),
    (-.04,-1.54,.19,.1),(-.15,-1.5,.22,.012)])
for i in range(2):
    x,y = -1.39+.52*i,-1.25+.28*i
    paw = [egg('Foreleg',(x,y+.49,.23),(.236,.74,.234),21),
           egg('Paw',(x+.25,y-.14,.206),(.315,.39,.21),29)]
    for j in range(3):
        paw.append(egg('Toe',(x+.22+.155*j,y-.42+.079*j,.149),(.125,.192,.15),28))
    fuse('Soft paw',paw)

# Face points diagonally across the paws.
rot = Matrix.Rotation(radians(33),3,'Z')
def face(x,y,z):
    return Vector((-1.12,-.56,0))+rot@Vector((x,y,z))


fuse('Brow and long muzzle',[
    egg('Skull',face(0,0,.946),(.635,.624,.715),33),
    egg('Muzzle',face(0,-.564,.739),(.494,.682,.428),33,9),
    *[egg('Brow',face(i*.159,-.396,1.434),(.218,.24,.17),33) for i in (-1,1)]])
egg('Button nose',face(0,-1.216,.76),(.25,.215,.227),33)
for i in (-1,1):
    egg('Sleeping lid',face(i*.177,-.548,1.25),(.181,.128,.18),33)
    sweep('Eyelash',[(*face(i*(.18+.148*t),-.675+.054*t*t,1.227+.055*t*t),
                       .024*(1-.72*t*t)) for t in (-1,-.5,0,.5,1)])
    egg('Floppy ear',face(i*.638,-.114 if i < 0 else .155,.91),(.193,.32,.615),33+i*16,18 if i < 0 else -29)
    egg('Ear fold',face(i*.507,-.025 if i < 0 else .115,1.331),(.16,.217,.154),33)
# Squash the clay at the floor and against the side boards.
b.context.view_layer.update()
for obj in root.children:
    if obj.type == 'MESH':
        m = obj.matrix_world
        inv = m.inverted()
        for v in obj.data.vertices:
            p = m@v.co
            p.z = max(0,p.z)
            if obj.name.startswith('Floppy') and p.x < -1.56:
                p.y = min(-.55,p.y)
            if p.y > -.445:
                p.x = max(-1.65,p.x)
            v.co = inv@p

root = group('02   Track supplies',(-2.25,.57,0))


def timber(name,pos,dims,bevel=.018,angle=0):
    b.ops.mesh.primitive_cube_add(size=1,location=pos)
    o = b.context.object
    o.dimensions = dims
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler.z = radians(angle)
    mod = o.modifiers.new('Soft arrises','BEVEL')
    mod.width = bevel
    mod.segments = 3
    mod.harden_normals = True
    o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return finish(o,name)


timber('Floor',(-2.25,.57,.06),(1.18,2.02,.12))
for i in (-1,1):
    for j in range(4):
        z = .15+.3*j
        timber('Side',(-2.25+i*.55,.57,z),(.1,1.84,.29))
        timber('End',(-2.25,.57+i*.97,z),(1.2,.1,.29))
    for k in (-1,1):
        x = -2.25+i*.465
        timber('Cleat',(x,.57+k*1.065,.6),(.154,.092,1.2))
        for z in (.15,.45,.75,1.05):
            egg('Pin',(x,.57+k*1.112,z),(.035,.015,.035))
# One sleeper course supports the rails halfway up the open crate.
for i in range(4):
    timber('Sleeper',(-2.25+(i-1.5)*.245,.57,.255),(.23,1.77,.27))
for i in range(3):
    x = -2.56+i*.31
    a = [4,1,-4][i]
    y = [.57,.5,.62][i]
    for z,w,h in [(.4185,.227,.057),(.52,.068,.16),(.638,.14,.09)]:
        timber('Rail',(x,y,z),(w,1.66,h),.012,a)

root = group('Studio',(0,0,0))
timber('Plinth',(0,0,-.062),(100,100,.12))
s.world = b.data.worlds.new('Softbox')
s.world.color = (.38,)*3
for loc,power,size in [((-4,-4,7),655,5),((3,4,6),535,4)]:
    b.ops.object.light_add(type='AREA',location=loc)
    lamp = b.context.object
    lamp.data.energy = power
    lamp.data.size = size
    lamp.rotation_euler = (-Vector(loc)).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add()
cam = s.camera = b.context.object
cam.data.type = 'ORTHO'
s.render.engine = 'CYCLES'
s.cycles.samples = 9
s.cycles.use_denoising = True
s.render.resolution_percentage = 100
s.render.image_settings.color_mode = 'BW'
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'
s.render.threads_mode = 'FIXED'
s.render.threads = 8
b.context.preferences.filepaths.save_version = 0


def render(name, direction, width, height, scale):
    target = Vector((-.44,0,.64))
    cam.location = target+Vector(direction)
    cam.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = scale
    s.render.resolution_x,s.render.resolution_y = width,height
    s.render.filepath = str(out/(name+'.png'))
    if name == 'nap':
        b.ops.wm.save_as_mainfile(filepath=str(out/'railway-nap.blend'))
    b.ops.render.render(write_still=True)


render('nap',(2,-10,6),1080,792,6.1)
render('contact',(-1,-2,12),640,480,6.1)
render('small',(0,-8,8),384,288,6)

