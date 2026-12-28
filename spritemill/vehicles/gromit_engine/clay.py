"""Run with Blender 4.4 -b --factory-startup -P vehicles/gromit_engine/clay.py."""
from pathlib import Path
import sys
from math import radians, sin, cos, tau

import bpy
from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core import rig
from core.ironwork import extrude, box, bar, cylinder, FRONT, RIGHT
from core.subjects import CRAWLER

rig.clear_scene()
scene = bpy.context.scene
rig.setup_render(scene, 7)
rig.setup_world(scene)
rig.setup_sun(scene, CRAWLER)
camera = rig.setup_camera(scene, 7, elevation_deg=rig.LEGACY_ELEVATION)
camera.location.z += 1.60
runoff = "--texture-v2" in sys.argv
textured = runoff or "--texture" in sys.argv
split = "--split" in sys.argv
braced = split or textured or "--v4" in sys.argv
roof_v3 = braced or "--v3" in sys.argv
revision = roof_v3 or "--v2" in sys.argv
closeup = "--roof" in sys.argv
intake = "--intake" in sys.argv
profile = "--side" in sys.argv
if profile:
    camera = rig.setup_camera(scene, 7.35, elevation_deg=7)
    camera.location.z += 1.62
clay = rig.material("Neutral clay", (.41,)*3, .78)
sides = (-1, 1)


def block(name, x, y, z, a, b, c, bevel=.015):
    box(name, (x, y, z), (a, b, c), clay, bevel)


def pin(x, y, z, r, length, name="Pin", sides=32):
    cylinder(name, (x, y, z), r, length, clay, FRONT, sides)


def original_wheels():
    for x in (-2, 2):
        pin(x, 0, .39, .085, 1.92, "Axle")
        for s in sides:
            for y, radius, width in ((.63,.418,.035),(.72,.39,.15),(.80,.31,.04),(.84,.14,.11)):
                pin(x, s*y, .39, radius, width, "Rail wheel", 64)
            for i in range(8):
                t = tau*i/8
                pin(x+.237*cos(t), s*.825, .39+.237*sin(t), .024, .025)
            block("Axle box", x, s*.91, .48, .31,.15,.39,.035)
            pin(x, s, .39,.107,.065,"Bearing cap",8)
            for i in range(3):
                block("Spring leaf", x, s*.91,.625+i*.046,.54+i*.17,.14,.042,.008)


def platform():
    for s in sides:
        block("Side channel",0,s*.883,.845,5.76,.13,.20)
        block("Lower flange",0,s*.89,.754,5.78,.17,.038)
        block("Flush edging",0,s*.958,.995,5.66,.084,.128)
        block("Headstock",s*2.91,0,.906,.16,2,.306,.025)
        if not split:
            block("Drawbar",s*3.05,0,.74,.48,.21,.18)
            block("Coupling head",s*3.29,0,.74,.17,.39,.254,.045)
        for x in (-2.69,-2.48,-1.5,-.75,0,.75,1.5,2.48,2.69):
            pin(x,s*.956,.85,.032,.028,"Frame bolt",6)
        for y in (-.83,-.57,.57,.83):
            cylinder("End bolt",(s*3,y,.9),.043,.04,clay,RIGHT,6)
    if revision:
        cross_deck()
    else:
        original_deck()
    for x in (-2,0,1.35,2):
        block("Crossmember",x,0,.852,.17,1.76,.16)


def original_deck():
    for i in range(8):
        y = (i-3.5)*.228
        spans = [(-2.83,-.62),(-.31,2.83)] if i == 3 else [(-2.83,2.83)]
        for a,b in spans:
            block("Deck plank",(a+b)/2,y,.996,b-a,.222,.126,.009)


def pump():
    for s in sides:
        y = s*.36
        block("Sill",0,y,1.106,1.41,.20,.094)
        for d in sides:
            x = 0+d*.55
            bar("A-frame leg",(x,y,1.14),(0,y,2.05),.113,.128,clay)
            block("Foot",x,y,1.18,.245,.17,.10)
            pin(x,y+s*.086,1.18,.035,.032,"Foot bolt",6)
        pin(0,y,2.05,.153,.18,"Pivot bearing")
        pin(0,s*.48,2.05,.084,.075,"Axle nut",6)
        x = 0+s*.555
        pin(x,0,2.16,.048,1.52,"Cross grip")
        for d in sides:
            pin(x,d*.56,2.16,.062,.37,"Handle")
            pin(x,d*.75,2.16,.074,.034,"Grip end")
    pin(0,0,2.05,.068,1,"Fulcrum")
    block("Walking beam",0,0,2.10,1.28,.16,.153,.024)
    bar("Pitman",(-.475,-.125,.78),(-.36,-.125,2.09),.075,.066,clay)
    pin(-.36,-.115,2.09,.086,.13,"Rod eye")
    pin(-.36,-.19,2.09,.043,.05,"Retainer",6)
    pin(-.475,0,.78,.065,.38,"Crank pin")


def bogies():
    for center in ((0,) if split else (-2, 2)):
        block("Bolster",center,0,.622,.35,1.93,.166,.024)
        cylinder("Center plate",(center,0,.723),.245,.104,clay)
        for d in sides:
            x = center+d*.449
            pin(x,0,.296,.066,1.94,"Axle")
            for s in sides:
                for y,r,w in ((.62,.321,.035),(.715,.296,.156),(.80,.242,.042),(.832,.133,.052)):
                    pin(x,s*y,.296,r,w,"Wheel",48)
                block("Journal box",x,s*.9,.345,.22,.149,.26,.032)
                pin(x,s*.985,.296,.097,.053,"Axle cap",12)
                pin(x,s*1.016,.296,.054,.03,"Retainer",6)
        for s in sides:
            block("Truck top rail",center,s*.89,.525,1.18,.108,.123,.026)
            block("Spring seat",center,s*.895,.218,.44,.112,.079)
            for d in sides:
                bar("Side frame",(center+d*.18,s*.895,.22),
                    (center+d*.53,s*.895,.413),.085,.094,clay)
                for i in range(5):
                    cylinder("Spring coil",(center+d*.093,s*.9,.275+i*.044),.079,.04,clay)


def cross_deck():
    for i in range(16):
        x = -2.83+(i+.5)*.25
        spans = [(-.916,-.231),(-.015,.916)] if i == 9 else [(-.916,.916)]
        for a,b in spans:
            block("Cross plank",x,(a+b)/2,.996,.242,b-a,.126,.01)


def roof_saddle(x, y, along_x):
    """A cast triangular rib and clamp on a foot tangent to the roof."""
    height = 2.925 - .21*y*y
    slope = -.42*y if along_x else 0
    axis = RIGHT if along_x else FRONT

    def casting(name, outline, depth):
        part = extrude(name, (x,y,height), outline, depth, clay, .004)
        if along_x:
            part.rotation_euler.z = radians(90)

    foot = [(-.144,-.012),(.144,-.012),(.144,.025),(-.144,.025)]
    casting("Saddle foot", [(u,h+slope*u) for u,h in foot], .102)
    casting("Triangular gusset", [(-.099,.022-slope*.099),(.099,.022+slope*.099),
                                   (.021,2.998-height),(-.021,2.998-height)], .066)
    cylinder("Pipe clamp", (x,y,3.012), .049,.095,clay,axis,32,.005)
    for sign in sides:
        u = sign*.117
        bx,by = (x,y+u) if along_x else (x+u,y)
        cylinder("Saddle anchor",(bx,by,height+slope*u+.032),.021,.023,clay,sides=6,bevel=.002)


def air_manifold():
    """Bolted air distributor with a removable inspection cover."""
    from doodads.pipes import pipe_run
    from core.ironwork import Clay

    palette = Clay()
    palette.iron = clay
    cx = 2.32
    for name, z, radius, h, bevel in (
        ("Mounting ring",2.919,.315,.062,.009),
        ("Air chest",3.012,.28,.166,.018),
        ("Cover flange",3.102,.345,.052,.008),
        ("Inspection lid",3.149,.228,.067,.028),
        ("Service plug",3.193,.064,.035,.004),
    ):
        cylinder(name,(cx,0,z),radius,h,clay,sides=6 if name=="Service plug" else 64,bevel=bevel)
    for i in range(12):
        a = tau*i/12
        x,y = cx+.286*cos(a),.286*sin(a)
        cylinder("Washer",(x,y,3.132),.042,.012,clay,bevel=.002)
        cylinder("Cover bolt",(x,y,3.154),.031,.036,clay,sides=6,bevel=.003)

    # Forward feed from the scoop, then branches to distinct roof penetrations.
    pipe_run("Feed",[(1.57,0,3.012),(2.06,0,3.012)],radius=.047,
             unions=[{"segment":0,"fraction":.68}]).part.build(palette)
    routes = [
        [(2.19,-.21),(2.19,-.51),(1.45,-.51)],
        [(2.39,-.24),(2.39,-.696)],
        [(2.56,-.09),(2.746,-.09),(2.746,-.465)],
        [(2.17,.20),(2.17,.474),(1.781,.474)],
        [(2.39,.24),(2.39,.612),(2.694,.612)],
    ]
    for i,route in enumerate(routes):
        x,y = route[-1]
        z = 2.925-.21*y*y
        cylinder("Roof boss",(x,y,z),.068,.042,clay,bevel=.004)
        points = [(u,v,3.012) for u,v in route]+[(x,y,z+.02)]
        pipe_run(f"Air branch {i}",points,radius=.026,bend_radius=.055,
                 end="flange").part.build(palette)
    if braced:
        roof_saddle(1.82,-.51,True)
        roof_saddle(2.39,-.478,False)
        roof_saddle(1.975,.474,True)


def details(x, glazing):
    from core.ironwork import rod
    block("Cab bed",2,0,.996,1.66,1.86,.126)
    block("Flared footing",2,0,1.097,1.67,1.94,.095)
    block("Cab plinth",x,0,1.153,1.544,1.725,.118)
    for s in sides:
        for dx in (-.69,.05,.69):
            block("Footing lug",x+dx,s*.895,1.12,.108,.164,.14)
            pin(x+dx,s*.985,1.12,.032,.027,"Foot bolt",6)
        door = x-.337
        block("Door leaf",door,s*.814,1.507,.663,.073,.695)
        block("Door panel",door,s*.855,1.483,.523,.026,.463)
        for d in sides:
            block("Door stile",door+d*.302,s*.819,2.188,.063,.084,.732)
            block("Door rail",door,s*.82,2.2+d*.337,.664,.086,.064)
            block("Hinge",door-.298,s*.864,1.51+d*.216,.069,.058,.122)
            pin(door+.19,s*.898,1.60+d*.102,.032,.097,"Handle mount")
        rod("Grab handle",(door+.19,s*.946,1.498),(door+.19,s*.946,1.702),.025,clay)
        block("Door step",door,s*1.013,.994,.637,.157,.055)
        # Sheet hood opens toward the clear end of the car.
        extrude("Intake cheek",(0,s*.279,0),[(1.31,2.89),(1.84,2.89),(1.31,3.14)],.049,clay)
    box("Vent mouth",(1.422 if roof_v3 else 1.335,0,3.007),(.037,.517,.208),glazing,.008)
    for z in (2.968,3.041):
        block("Louver",1.371 if roof_v3 else 1.30,0,z,.047,.53,.021,.005)
    bar("Scoop hood",(1.26,0,3.166),(1.87,0,2.908),.657,.054,clay)
    if roof_v3:
        air_manifold()
        return
    cx = 2.343
    cylinder("Dome flange",(cx,0,2.94),.339,.082,clay,sides=48)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=(cx,0,2.976))
    dome = bpy.context.object
    dome.name = "Vent dome"
    dome.scale = (.252,.252,.158)
    dome.data.materials.append(clay)
    for i in range(8):
        a = tau*(i+.5)/8
        cylinder("Flange bolt",(cx+.292*cos(a),.292*sin(a),2.994),.023,.039,clay,sides=6)
    for s in sides:
        for dx in (-.163,0,.163):
            start = (cx+dx,s*.225,2.951)
            bend = (cx+dx*1.62,s*.518,2.925)
            end = (cx+dx*1.62,s*.698,2.853)
            rod("Roof pipe",start,bend,.024,clay)
            rod("Return",bend,end,.024,clay)
            cylinder("Pipe socket",(end[0],end[1],2.833),.045,.077,clay)


def cab():
    x = 2.02
    glazing = rig.material("Smoked glass study", (.069,)*3, .18, .24)
    if revision:
        details(x, glazing)
    else:
        block("Cab skirt",x,0,1.13,1.56,1.66,.14,.025)
    block("Cab body",x,0,1.52,1.46,1.56,.68,.028)
    block("Window sill",x,0,1.84,1.52,1.62,.07)
    block("Header",x,0,2.61,1.48,1.58,.14)
    for s in sides:
        block("Side mullion",x,s*.73,2.20,.095,.10,.72)
        block("End mullion",x+s*.68,0,2.20,.10,.10,.72)
        for d in sides:
            box("Side pane", (x+d*.319,s*.714,2.2075), (.55,.036,.67), glazing, .006)
            box("End pane", (x+s*.664,d*.345,2.2075), (.036,.60,.67), glazing, .006)
            block("Corner post",x+s*.66,d*.71,2.20,.14,.14,.72)
            if not revision or s == 1:
                block("Raised panel",x+s*.339,d*.78,1.50,.585,.046,.49,.022)
            block("End panel",x+s*.73,d*.36,1.50,.046,.62,.49,.022)
    # Rotate a transverse arch about Z to run the ridge along the rails.
    curve = [(i/20,2.83-.21*(i/20)**2) for i in range(-18,19)]
    for name,outline,length in (
        ("Arched ceiling",[(-.78,2.63),(.78,2.63)]+curve[33:2:-1],1.46),
        ("Roof",curve+[(y,z+.095) for y,z in reversed(curve)],1.78)):
        roof = extrude(name,(x,0,0),outline,length,clay,.012)
        roof.rotation_euler.z = radians(90)


if split:
    bogies()
    trucks = set(scene.objects)
    # Keep the draw gear low and dark where adjacent train sprites overlap.
    iron = rig.material("Oiled coupler", (.041,.039,.035), .68, .24)
    box("Draft housing", (.54,0,.435), (.93,.39,.30), iron, .042)
    box("Draft collar", (.965,0,.435), (.10,.445,.347), iron, .019)
    box("Drawbar", (.82,0,.435), (1.39,.205,.164), iron, .021)
    box("Coupling head", (1.437,0,.445), (.206,.263,.182), iron, .038)
    box("Knuckle", (1.531,0,.421), (.110,.179,.133), iron, .031)
    links = set(scene.objects) - trucks
elif revision:
    bogies()
else:
    original_wheels()
platform()
pump()

cab()

if textured:
    from vehicles.gromit_engine.finishes import dress
    dress(scene, runoff, split)
bpy.context.view_layer.update()
for obj in scene.objects:
    if obj.type in {"MESH","EMPTY"}:
        if "--sheet" not in sys.argv:
            obj.matrix_world = Matrix.Rotation(radians(0 if profile else 70 if intake else 34),4,"Z") @ obj.matrix_world
    elif obj.type == "LIGHT":
        obj.data.color = (1,1,1)
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (1,1,1,1)
scene.render.engine = "CYCLES"
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.resolution_x = 1260
scene.render.resolution_y = 962
scene.render.resolution_percentage = 100
folder = ROOT / ".preview" / "gromit-engine"
folder.mkdir(parents=True, exist_ok=True)


def render_sheet():
    import json
    from mathutils import Vector
    from mathutils.geometry import convex_hull_2d

    # Factorio projects world headings into a 45 degree orthographic view.
    cam = rig.setup_camera(scene, 9, elevation_deg=45)
    cam.location.z += 2**.5
    scene.render.resolution_x = 480
    scene.render.resolution_y = 576
    scene.render.use_persistent_data = True
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    root = bpy.data.objects.new("Rail center", None)
    scene.collection.objects.link(root)
    shapes = []
    for obj in scene.objects:
        if obj.type == "MESH":
            shapes.append([obj.matrix_world @ v.co for v in obj.data.vertices])
            obj.parent = root
        elif obj.type == "EMPTY" and obj != root:
            obj.parent = root
    for i in range(256):
        angle = -tau*(.25+i/256)
        # Keep the longitudinal rail contact distance constant in map space.
        length = (cos(angle)**2 + .5*sin(angle)**2)**-.5
        root.scale.x = length
        root.rotation_euler.z = angle
        path = folder / f"aligned-{i:03}.png"
        # Project the individual convex parts onto the track plane, light from left.
        rotation = Matrix.Rotation(angle, 3, "Z") @ Matrix.Diagonal((length,1,1))
        polygons = []
        for shape in shapes:
            points = [Vector((x+z*.68, -y/2**.5)) for x,y,z in
                      (rotation @ v for v in shape)]
            polygons.append([list(points[j]) for j in convex_hull_2d(points)])
        path.with_suffix(".json").write_text(json.dumps(polygons))
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)


if split:
    from vehicles.gromit_engine.split_render import render
    if '--nap' in sys.argv or '--ready' in sys.argv:
        from vehicles.gromit_engine.passenger import add_passenger
        ready = '--ready' in sys.argv
        add_passenger(scene, ROOT, ready)
        folder = folder / ('ready-body' if ready else 'nap-cpu')
        folder.mkdir(exist_ok=True)
    render(scene, folder, trucks, links)
elif "--sheet" in sys.argv:
    render_sheet()
else:
    name = "playtest-v2" if revision else "clay-v3"
    if roof_v3:
        name = "playtest-v4" if braced else "playtest-v3"
    if textured:
        name = "texture-02" if runoff else "texture-01"
        scene.cycles.samples = 24
    if closeup:
        camera = rig.setup_camera(scene, 2.96, elevation_deg=49)
        camera.location.x += 1.66
        camera.location.y += 1.12
        camera.location.z += 2.89
        name += "-roof"
    if intake:
        camera = rig.setup_camera(scene, 2.65, elevation_deg=15)
        camera.location.x += .684
        camera.location.y += 1.88
        camera.location.z += 2.91
        scene.render.resolution_y = 650
        name += "-intake"
    scene.render.filepath = str(folder / (name + ("-side" if profile else "") + ".png"))
    bpy.ops.render.render(write_still=True)
