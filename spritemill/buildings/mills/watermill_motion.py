"""W1 motion study. Blender 4.4 -b --factory-startup -P buildings/mills/watermill_motion.py"""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from math import tau
import bpy
from mathutils import Matrix, Vector
from core import rig, subjects
from buildings.mills import wood_mills as mill
from buildings.mills.mill_finishes import dress, PALETTES

N = 120
fast = "fast" in sys.argv
OUT = mill.OUT / ("quick" if fast else "motion-v2")
OUT.mkdir(exist_ok=True)
turn = mill.turn.to_matrix().to_4x4()
center = Vector((-.48,-.565,1.417))


def build(key):
    rig.clear_scene()
    scene = bpy.context.scene
    mill.clay = rig.material("Clay",(.46,)*3)
    mill.water("W1")
    dress("birch" if key=="ground" else key, mill.box, mill.rod)
    # Offset the back bearing clear of the rear spokes. Carry the hopper
    # from the deck, clear of the rotating upper stone.
    for ob in list(scene.objects):
        name = ob.name.split(".")[0]
        if name == "Rear bearing":
            ob.location.y = .805
        if name == "Hopper support":
            sign = 1 if ob.location.x > .855 else -1
            ob.location.x = .855 + sign*.566
            ob.location.z = 1.781
            ob.scale.z = 1.46
            arm = mill.box((.855+sign*.415,.46,2.016),(.336,.073,.078),"Hopper arm")
            arm.data.materials[0] = ob.data.materials[0]
    # Both iron lugs seat on the runner, outside the hopper throat.
    iron = next(o.data.materials[0] for o in scene.objects if o.name=="Bearing")
    for side in (-1,1):
        y = .46 + side*.434
        lug = mill.box((.855,y,1.803),(.146,.158,.074),"Drive lug",.013)
        head = mill.rod((.855,y,1.837),(.855,y,1.868),.041,"Lug stud")
        for part in (lug,head):
            part.data.materials[0] = iron
    bpy.context.view_layer.update()
    rotor, runner = [], []
    for obj in list(scene.objects):
        part = obj.name.split(".")[0]
        if part in {"Hoop","Paddle","Spoke","Drive spoke","Hub flange","Hub barrel",
                    "Rear hub","Rear axle","Hub"} or (part=="Bolt" and obj.location.z>.5 and obj.location.y<-.8) or (part=="Pin" and obj.dimensions.length>1):
            rotor.append((obj,obj.matrix_world.copy()))
        elif part in {"Spindle","Drive lug","Lug stud"} or (part=="Stone" and obj.location.z>1.6):
            runner.append((obj,obj.matrix_world.copy()))
        else:
            obj.matrix_world = turn @ obj.matrix_world
    assert sum(o.name.startswith("Bolt") for o,_ in rotor)==6
    assert sum(o.name.startswith("Paddle") for o,_ in rotor)==12
    assert len(runner)==6

    def pose(frame):
        angle = tau*frame/N
        spin = turn @ Matrix.Translation(center) @ Matrix.Rotation(angle,4,'Y') @ Matrix.Translation(-center)
        for obj,rest in rotor:
            obj.matrix_world = spin @ rest
        pivot = Vector((.855,.46,1.68))
        grind = turn @ Matrix.Translation(pivot) @ Matrix.Rotation(-angle,4,'Z') @ Matrix.Translation(-pivot)
        for obj,rest in runner:
            obj.matrix_world = grind @ rest
    pose(N)
    for obj,rest in rotor+runner:
        assert max(abs(a-b) for r,s in zip(obj.matrix_world,turn@rest) for a,b in zip(r,s))<.00001
    pose(0)
    rig.setup_render(scene,6)
    rig.setup_world(scene)
    rig.setup_camera(scene,6, elevation_deg=rig.LEGACY_ELEVATION).location.z += 1.16
    scene.render.resolution_x = scene.render.resolution_y = 576
    scene.frame_start, scene.frame_end = 0,N-1
    scene.render.fps = 20
    scene.render.use_persistent_data = True
    def handler(scene,*_):
        pose(scene.frame_current)
    bpy.app.handlers.frame_change_pre.append(handler)
    return scene,handler


def sequence(key):
    scene,handler = build(key)
    if key=="ground":
        scene.eevee.taa_render_samples = 8
        rig.setup_sun(scene,subjects.ELECTRIC)
        for name in ("Fill","SideFill"):
            bpy.data.objects[name].hide_render = True
        rig.setup_ground(rig.CHEST)
    else:
        scene.render.engine="CYCLES"
        prefs=bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type="OPTIX"
        prefs.refresh_devices()
        for d in prefs.devices:
            d.use=d.type=="OPTIX"
        if any(d.use for d in prefs.devices):
            scene.cycles.device="GPU"
            scene.cycles.denoiser="OPTIX"
        scene.cycles.samples=12
        scene.cycles.max_bounces=3
        scene.cycles.use_denoising=True
        scene.view_settings.view_transform="AgX"
        scene.world.node_tree.nodes.get("Background").inputs[1].default_value=.24
        for pos, energy, size in [((-3,-4,6),475,3),((3,2,5),310,2.5)]:
            bpy.ops.object.light_add(type="AREA",location=pos)
            lamp=bpy.context.object
            lamp.data.energy,lamp.data.size=energy,size
            rig.look_at(lamp,(0,0,1))
    if fast:
        scene.render.engine="BLENDER_EEVEE_NEXT"
        scene.eevee.taa_render_samples=12
    scene.render.filepath=str(OUT/(key+"-"))
    bpy.ops.render.render(animation=True)
    bpy.app.handlers.frame_change_pre.remove(handler)


for key in (*PALETTES,"ground"):
    sequence(key)
