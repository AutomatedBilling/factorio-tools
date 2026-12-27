"""The Mint. Render a complete two-second cycle and matched ground passes."""
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from buildings.enchanting import clay as study, patina
from core import rig, ironwork as iw
from core.subjects import MINER
from doodads.plain_bellows import Bellows
from textures import materials as m

out = study.OUT / "mint-working"
out.mkdir(exist_ok=True, parents=True)
rig.clear_scene()
scene = bpy.context.scene
rig.setup_render(scene, 6)
scene.render.resolution_percentage = 50
scene.eevee.taa_render_samples = 12
rig.setup_world(scene)
rig.setup_sun(scene, MINER)
rig.setup_camera(scene, 6, elevation_deg=50)
ground = rig.setup_ground(MINER)
ground.hide_render = True

iron = m.moving_surface(m.sand_cast_iron())
steel = m.honed_steel()
rain = m.rain_streaked_steel()
rust = m.sand_cast_iron()
patina.weather(rust)
fasteners = m.sand_cast_iron()
patina.weather(fasteners, fasteners=True)
basalt = m.stone("stone-basalt")
stone = m.stone("stone-limestone", value=.49)
patina.weather(stone, slab=True)
study.clay = basalt
study.slab(0,0,.09,2.76,2.74,.18)
study.slab(0,-.37,.54,2.42,1.89,.12)
for s in (-1,1):
    study.slab(.83*s,-.35,.34,.67,1.86,.4,.12)
    study.slab(.83*s,-.36,.21,.8,1.98,.13,.13)
    iw.box("Shoe",(.84*s,-1.3,.37),(.27,.12,.34),fasteners,.024)
    iw.cylinder("Anchor",(.84*s,-1.38,.39),.074,.07,steel,iw.FRONT,6)
    iw.box("Rail",(.84*s,-.38,.59),(.91,1.78,.055),iron)
patina.manifold(steel,rust,iron)
study.clay = stone
top = study.slab(0,-.37,.76,2.54,2.02,.36,.31)
study.seal(top,0,-.37,.94,.905,8,inner_star=.68)

# Offset copies of the evaluated cutting solids form the recessed inlays.
inlays = [rig.material("Ember "+str(i),(.045,.043,.04),.59,.27,emission=(1,.122,.009))
          for i in range(4)]
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
for mod in top.modifiers:
    if mod.type != "BOOLEAN":
        continue
    tool = mod.object
    mesh = bpy.data.meshes.new_from_object(tool.evaluated_get(deps))
    obj = bpy.data.objects.new("Inlaid "+tool.name,mesh)
    scene.collection.objects.link(obj)
    obj.matrix_world = tool.matrix_world.copy()
    obj.location.z -= max(v.co.z for v in mesh.vertices)+(.044 if tool.name.startswith("Star") else .018)
    group = 1 if tool.name.startswith("Rune") else 2 if tool.name.startswith("Star") else (
        0 if tool.dimensions.x > 1 else 3)
    mesh.materials.clear()
    mesh.materials.append(inlays[group])

study.clay = rain
study.block((0,1,.49),(2.55,.7,.64))
study.pipe((-1.02,1,1.19),(-1.21,1,1.19),(-1.21,1,.73))
study.pipe((-1.37,1,.73),(1.37,1,.73))
for s in (-1,1):
    x = s*1.37
    study.pipe((x,1,.73),(x,-.68,.73),(s*1.22,-.68,.73))
    for y in (.21,-.45):
        iw.cylinder("Coupling",(x,y,.73),.113,.083,iron,iw.FRONT)
    for y in (-.93,.19):
        iw.box("Keeper",(s*1.075,y,.944),(.154,.303,.05),fasteners)
        for dy in (-.083,.083):
            iw.cylinder("Stud",(s*1.075,y+dy,.984),.044,.036,steel,iw.UP,6)
    iw.box("Wrap",(s*1.075,-1.255,.756),(.155,.065,.389),fasteners)
    iw.cylinder("Clamp bolt",(s*1.075,-1.302,.765),.05,.058,steel,iw.FRONT,6)

# Fixed bearing, drive shaft and two rails under the travelling end plate.
for y in (.76,1.24):
    iw.box("Slide",(-.11,y,.825),(1.16,.085,.04),steel)
iw.box("Bearing pedestal",(.85,1.303,.994),(.33,.16,.488),rain)
iw.cylinder("Axle",(.85,1.22,1.19),.1,.32,steel,iw.FRONT)
pump = Bellows("square",casting=iron,pins=steel)
pump.root.location = (-.23,1,1.19)
pump.root.scale = (.79,)*3
center = Vector((.85,1.122,1.19))
radius = .79*.66/2
rotor = bpy.data.objects.new("Crank",None)
scene.collection.objects.link(rotor)
rotor.location = center


def spin(obj):
    obj.parent = rotor
    return obj


spin(iw.ring("Rim",(0,0,0),.342,.265,.141,iron,iw.FRONT))
spin(iw.ring("Worn land",(0,-.074,0),.333,.311,.012,steel,iw.FRONT))
spin(iw.cylinder("Hub",(0,0,0),.113,.19,iron,iw.FRONT))
spin(iw.cylinder("End nut",(0,-.106,0),.074,.041,steel,iw.FRONT,6))
for i in range(5):
    a = tau*i/5
    spin(iw.bar("Spoke",(0,0,0),(.3*cos(a),0,.3*sin(a)),.081,.09,iron))
spin(iw.cylinder("Crank pin",(radius,-.196,0),.05,.392,steel,iw.FRONT))
# Captive flange overlaps both slot cheeks, with a visible step to the cap nut.
spin(iw.cylinder("Retaining flange",(radius,-.389,0),.108,.034,iron,iw.FRONT,32))
spin(iw.cylinder("Knob",(radius,-.431,0),.089,.062,steel,iw.FRONT,12,.017))
spin(iw.cylinder("Lock screw",(radius,-.467,0),.042,.021,iron,iw.FRONT,6))

# The pin slides vertically in the yoke. The push rod clears the front of the hub.
yoke = bpy.data.objects.new("Crosshead",None)
scene.collection.objects.link(yoke)
def slide(obj):
    obj.parent = yoke


for s in (-1,1):
    # Replace the inner edge with a honed wear strip. Preserve the .117 slot
    # and keep the front face behind the pin flange throughout the stroke.
    slide(iw.box("Slot guide",(s*.106,0,0),(.043,.133,.666),iron,.006))
    slide(iw.box("Honed runner",(s*.0715,0,0),(.026,.137,.622),steel,.003))
    slide(iw.box("Slot end",(0,0,s*.337),(.25,.133,.052),iron))
slide(iw.cylinder("Push rod",(-.353,0,0),.049,.526,steel,iw.RIGHT))
slide(iw.box("End shoe",(-.62665,.085,0),(.093,.276,.181),iron))
slide(iw.cylinder("Wrist pin",(-.62665,-.065,0),.057,.066,steel,iw.FRONT,6))

lights = []
for x,y in ((0,-.37),(-.69,-.37),(.69,-.37),(0,.32),(0,-1.06)):
    data = bpy.data.lights.new("Seal spill","POINT")
    data.color = (1,.27,.024)
    data.shadow_soft_size = .17
    data.use_shadow = False
    light = bpy.data.objects.new(data.name,data)
    scene.collection.objects.link(light)
    light.location = (x,y,1.075)
    lights.append(data)


def pose(frame,shadow):
    phase = frame/40
    pump.pose(phase)
    rotor.rotation_euler.y = -tau*phase
    yoke.location = (.85+radius*cos(tau*phase),.82,1.19)
    assert abs(yoke.location.x-.67315 - (-.23+.79*.845+pump.mover.location.x*.79)) < .001
    pulses = []
    for i,mat in enumerate(inlays):
        start = 9+2*i
        t = max(0,min(1,(frame-start)/(20-start),(34-frame)/14))
        pulse = t*t*(3-2*t)
        pulses.append(pulse)
        shader = mat.node_tree.nodes["Principled BSDF"]
        shader.inputs["Emission Strength"].default_value = pulse*(3.4+i*1.1)
    for j,light in enumerate(lights):
        light.energy = 0 if shadow else (5.8*pulses[3] if j==0 else 2.6*pulses[0])


for shadow in (False,True):
    if shadow:
        ground.hide_render = False
        for name in ("Fill","SideFill"):
            bpy.data.objects[name].data.energy = 0
        scene.world.node_tree.nodes["Background"].inputs[1].default_value = .06
        scene.eevee.taa_render_samples = 4
    for frame in [0,20]+[i for i in range(40) if i not in (0,20)]:
        pose(frame,shadow)
        rig.render_to(scene,out/f"{'shadow' if shadow else 'color'}-{frame:02}.png")
