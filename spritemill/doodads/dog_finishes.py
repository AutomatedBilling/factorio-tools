"""Run in Blender after sleeping_dog.py and seated_dog.py. Preserve clay originals."""
import sys
from math import radians
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from textures import materials
from textures.studies.flex_review import finish


def palette():
    mats = {k: materials.BUILDERS[k]() for k in
            ('clay-ivory', 'clay-cocoa', 'wood-oak', 'wood-birch', 'sand-cast-iron')}
    mats['rubber-r3'] = finish('R3')
    white = bpy.data.materials.new('Glazed white eyes')
    white.use_nodes = True
    bs = white.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.97,.98,1,1)
    bs.inputs['Roughness'].default_value = .16
    bs.inputs['Coat Weight'].default_value = .32
    mats['white'] = white
    for key, mat in mats.items():
        if key.startswith('wood') or key == 'sand-cast-iron':
            mats[key] = materials.moving_surface(mat)
        mats[key].name = key
    return mats


def key_for(o):
    name = o.name.split('.')[0]
    if o.parent.name.startswith('02'):
        if name in ('Rail','Pin'):
            return 'sand-cast-iron'
        return 'wood-birch' if name == 'Sleeper' else 'wood-oak'
    if 'ear' in name.lower():
        return 'clay-cocoa'
    if name in ('Button nose','Pupil','Eyelash'):
        return 'rubber-r3'
    return 'white' if name == 'Eye' else 'clay-ivory'


def timber_frame(obj, index):
    # Use a distinct section of the map per board. Keep the shape in place.
    turn = Matrix.Rotation(radians(-90), 4, 'Y') if obj.name.startswith('Cleat') else Matrix.Identity(4)
    frame = turn @ Matrix.Translation((index*.073 % .4,index*.193 % .5,index*.151 % .6))
    obj.data.transform(frame.inverted())
    obj.matrix_basis = obj.matrix_basis @ frame


def study(folder, pose):
    path = ROOT / '.preview' / folder
    bpy.ops.wm.open_mainfile(filepath=str(path / f'railway-{pose}.blend'))
    s = bpy.context.scene
    mats = palette()
    for index, obj in enumerate(s.objects):
        if obj.type not in ('MESH','CURVE') or obj.name == 'Plinth':
            continue
        key = key_for(obj)
        if key.startswith('wood'):
            timber_frame(obj, index)
        print(obj.name, key)
        obj.data.materials.clear()
        obj.data.materials.append(mats[key])
    s.render.image_settings.color_mode = 'RGB'
    s.cycles.samples = 16
    s.render.filepath = str(path / f'{pose}-color.png')
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(path / f'railway-{pose}-color.blend'))
    bpy.ops.render.render(write_still=True)
    cam = s.camera
    target = Vector((0,-.24,1.95) if pose == 'lookout' else (-.44,0,.64))
    direction = Vector((-6,-8,10) if pose == 'lookout' else (0,-8,8))
    cam.location = target + direction
    cam.rotation_euler = (-direction).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = 5.25 if pose == 'lookout' else 6
    s.render.resolution_x,s.render.resolution_y = (336,352) if pose == 'lookout' else (384,288)
    s.render.filepath = str(path / 'small-color.png')
    bpy.ops.render.render(write_still=True)


study('sleeping-dog','nap')
study('seated-dog','lookout')
