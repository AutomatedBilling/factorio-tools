"""Blender clay studies, in tiles. Run from SpriteMill with blender -b -P."""
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core import rig
from core.paths import PREVIEW
from core.subjects import MINER
from core.ironwork import box, cylinder, rod, ring, extrude, FRONT, UP

out = PREVIEW / "reference-gearbox"
out.mkdir(parents=True, exist_ok=True)



def bolt(x, y, z, axis=UP, r=.06):
    cylinder("Hex head", (x,y,z), r, .052, clay, axis, 6, .005)


def recessed_spur():
    from types import SimpleNamespace
    from doodads.gears import wheel

    parts = list(bpy.context.scene.objects)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=.48, depth=.6,
                                       location=(0,.15,1.13))
    cutter = bpy.context.object
    for obj in parts:
        if obj.name in {"Cover", "Flange", "Plate case"}:
            cut = obj.modifiers.new("Inspection pocket", "BOOLEAN")
            cut.operation = "DIFFERENCE"
            cut.object = cutter
            obj.modifiers.move(len(obj.modifiers)-1, 0)
    cutter.hide_render = True
    cutter.hide_set(True)
    wheel(.393, 16, 0, .132, .34, SimpleNamespace(sand_cast=clay, honed=clay))
    for obj in bpy.context.scene.objects:
        if obj not in parts and obj != cutter:
            obj.location.y += .15
            obj.location.z += 1.055


def gearbox(cast, geared=False, *, foot_bolts=True):
    box("Sump", (0,.15,.17), (1.5,1.31,.21), clay, .055)
    for s in (-1,1):
        for y in (-.33,.63):
            x = s*.72
            box("Foot", (x,y,.077), (.46,.43,.154), clay, .045)
            if foot_bolts:
                bolt(s*.85,y,.175)
            if not cast:
                extrude("Web", (s*.71,y,.145), [(-s*.04,0),(s*.185,0),(-s*.04,.4)], .085, clay)
    if cast:
        body = extrude("Casting", (0,.15,0), [(-.78,.14),(.78,.14),(.66,1.1),(-.66,1.1)], 1.26, clay,.17)
        body.modifiers[0].segments = 8
        box("Lid seat",(0,.15,1.015),(1.24,1.12,.09),clay,.04)
        from math import cos, sin, pi
        outline = [(sx*.48+.24*cos(a),sy*.41+.24*sin(a))
                   for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                   for a in [(i+j/8)*pi/2 for j in range(9)]]
        lid = extrude("Domed cover",(0,.15,1.145),outline,.16,clay,.075,axis=UP)
        lid.modifiers[0].segments = 6
    else:
        extrude("Plate case",(0,.15,0),[(-.72,.18),(.72,.18),(.72,.85),(.51,1.1),(-.51,1.1),(-.72,.85)],1.24,clay,.025)
        box("Flange",(0,.15,1.068),(1.32,1.32,.065),clay)
        box("Cover",(0,.15,1.16),(1.42,1.38,.1),clay,.018)
    for s in (-1,1):
        for y in (-.33,.63) if cast else (-.39,.15,.69):
            bolt(s*(.495 if cast else .557),y,1.245 if cast else 1.232)
        x = s*.28
        if cast:
            rod("Loop leg",(x,.6,1.2),(x,.6,1.39),.038,clay)
        elif not geared:
            box("Strap leg",(x,.6,1.29),(.065,.12,.2),clay)
        for h in (-1,1):
            bolt(s*.245,-.586,.545+h*.245,FRONT,.044)
    if cast:
        rod("Lift",( -.315,.6,1.39),(.315,.6,1.39),.038,clay)
    elif not geared:
        box("Strap",(0,.6,1.41),(.625,.12,.065),clay,.018)
    cylinder("Bearing flange",(0,-.48,.545),.415,.17,clay,FRONT,48,.025)
    ring("Seal",(0,-.625,.545),.285,.19,.14,clay,FRONT,.014)
    cylinder("Output",(0,-.77,.545),.175,.44,clay,FRONT,48,.016)
    box("Key",(0,-.855,.72),(.077,.21,.052),clay,.006)
    if geared:
        from mathutils import Matrix
        from math import pi
        recessed_spur()
        bpy.context.view_layer.update()
        rotation = Matrix.Rotation(pi/4, 4, 'Z')
        for obj in bpy.context.scene.objects:
            if obj.type == "MESH" and not obj.is_shadow_catcher:
                obj.matrix_world = rotation @ obj.matrix_world


def crate():
    box("Panel",(0,0,.69),(1.58,1.35,.97),clay,.025)
    for s in (-1,1):
        box("Skid",(s*.59,0,.1),(.28,1.62,.2),clay,.035)
        box("Rim",(0,0,.705+s*.46),(1.75,1.5,.135),clay,.018)
        for t in (-1,1):
            x,y = s*.747,t*.62
            box("Corner",(x,y,.7),(.205,.222,.86),clay)
            box("Cap",(x,y,1.215),(.29,.31,.136),clay,.022)
            bolt(x,y,1.303)
        box("Socket",(s*.32,-.72,.79),(.16,.145,.235),clay,.022)
        rod("Return",(s*.32,-.76,.79),(s*.32,-.896,.79),.04,clay)
    rod("Grip",(-.36,-.89,.79),(.36,-.89,.79),.041,clay)


bronzes = {"bronze-fresh": 2.4, "bronze-weathered": .6, "bronze-patina": 3.2}


def render_sample(key, path, builder=None, *, catalog=False, assembly=None, stake_feet=None):
    global clay
    rig.clear_scene()
    clay = rig.material("Porcelain grey", (.36,)*3, .72)
    scene = bpy.context.scene
    rig.setup_world(scene)
    rig.setup_sun(scene,MINER)
    rig.setup_camera(scene,4)
    rig.setup_render(scene,4)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x = scene.render.resolution_y = 640
    rig.setup_ground(MINER)
    if assembly:
        for part in assembly():
            part.data.materials.append(clay)
    elif key == "c":
        crate()
    else:
        gearbox(key == "a", builder is not None or key == "d" or key in bronzes,
                foot_bolts=stake_feet is None)
    finish = None
    if key in bronzes:
        from buildings.miners.bronze_helve_miner import host_bronze
        finish = host_bronze(key, scale=bronzes[key])
    elif builder is not None:
        finish = builder()
    if finish is not None:
        clay.user_remap(finish)
        if not assembly:
            for obj in scene.objects:
                if obj.type != "MESH" or obj.hide_render or obj.is_shadow_catcher:
                    continue
                if not obj.material_slots or any(slot.material != finish for slot in obj.material_slots):
                    raise ValueError(f"{key}: incomplete Test Box coverage on {obj.name}")
    if stake_feet:
        stake_feet()
    if catalog:
        scene.camera.data.ortho_scale = 5.1
        scene.camera.data.shift_y = .075
        scene.render.resolution_x = 840
        scene.render.resolution_y = 560
    rig.render_to(scene, path)


if __name__ == "__main__":
    keys = bronzes if "--bronze" in sys.argv else ("d" if "--revision" in sys.argv else "abc")
    for key in keys:
        render_sample(key, out / (key+".png"))

