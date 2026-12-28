"""Blender 4.4 background build for the Grommet Engine clay review."""
from pathlib import Path
from math import radians
import bpy as b
from mathutils import Vector, Matrix

out = Path(__file__).resolve().parents[1] / '.preview' / 'seated-dog'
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


root = group('01   On lookout',(0,0,0))
torso = fuse('Seated torso',[
    egg('Haunch',(0,.46,.72),(.83,.86,.74)),
    egg('Chest',(0,.06,1.54),(.72,.72,1.03),0,26),
    egg('Neck',(0,-.26,2.29),(.48,.51,.78),0,26)])
for i in (-1,1):
    egg('Knee',(.63*i,-.015,.564),(.46,.77,.56),i*12,12)
    foot = [egg('Foot',(.73*i,-.82,.23),(.343,.77,.234),i*8)]
    for k in (-1,0,1):
        foot.append(egg('Toe',(.812*i+.191*k,-1.411,.192),(.141,.253,.19),i*8))
    fuse('Hind paw',foot)
sweep('Tail',[(0,.9,.49,.16),(-.47,1.44,.31,.19),
    (-1.16,1.39,.18,.174),(-1.54,1.04,.149,.129),(-1.65,.7,.23,.012)])

sweep('Left arm',[(.48,-.15,1.93,.258),(.95,-.17,1.54,.222),
    (1.21,-.46,1.145,.197),(1.19,-1.12,.995,.19),(1.08,-1.64,1.025,.183)])
fuse('Holding paw',[egg('Palm',(1.06,-1.663,1.09),(.32,.25,.21)),
    *[egg('Digit',(1.05+.177*k,-1.803,1.25+.028*k),(.11,.122,.235),0,-8)
      for k in (-1,0,1)]])
sweep('Right arm',[(-.48,-.17,1.966,.26),(-1.013,-.465,2.015,.22),
    (-1.09,-.957,2.225,.193),(-.77,-1.128,2.368,.18),
    (-.356,-1.13,2.287,.167),(-.234,-1.128,1.945,.158),
    (-.172,-1.128,1.335,.147)])

before_head = set(root.children)
fuse('Head and muzzle',[
    egg('Skull',(0,-.625,2.994),(.635,.624,.715)),
    egg('Muzzle',(0,-1.209,2.866),(.494,.682,.428),0,-6),
    *[egg('Brow',(i*.165,-1.093,3.52),(.231,.277,.142),i*13,-5)
      for i in (-1,1)]])
egg('Button nose',(0,-1.866,2.995),(.25,.215,.227))
for i in (-1,1):
    egg('Eye',(i*.173,-1.222,3.327),(.175,.168,.203))
    egg('Pupil',(i*.16,-1.382,3.334),(.068,.041,.084))
    egg('Ear root',(i*.526,-.369,3.284),(.167,.228,.166))
    egg('Swept ear',(i*.704,.118,3.282),(.268,.708,.111),-i*17,8)

for part in set(root.children) - before_head:
    part.location.z += .225
b.context.view_layer.update()
# Compress the chest against the back plank.
m = torso.matrix_world
inv = m.inverted()
for v in torso.data.vertices:
    p = m@v.co
    p.y = max(p.y,-.52)
    v.co = inv@p
for o in root.children:
    if o.type == 'MESH':
        for v in o.data.vertices:
            v.co.z = max(v.co.z,-o.location.z)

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
        # Leave room between the two outer rails for the buried wrist.
        cut = .54 if i == 1 else 0
        timber('Rail',(x,y-cut/2,z),(w,1.66-cut,h),.012,a)

root.location = (.47,-1.12,1.07)
root.rotation_euler.x = radians(-9)
root.rotation_euler.z = radians(90)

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
    target = Vector((0,-.24,1.95))
    cam.location = target+Vector(direction)
    cam.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = scale
    s.render.resolution_x,s.render.resolution_y = width,height
    s.render.filepath = str(out/(name+'.png'))
    if name == 'lookout':
        b.ops.wm.save_as_mainfile(filepath=str(out/'railway-lookout.blend'))
    b.ops.render.render(write_still=True)


render('lookout',(-7,-10,4),840,900,5.2)
render('grip',(5,-9,9),720,760,5.1)
render('small',(-6,-8,10),336,352,5.25)
