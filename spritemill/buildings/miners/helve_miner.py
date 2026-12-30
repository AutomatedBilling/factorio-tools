"""Use -- Q for four-way V1, -- Q check for clearances, -- V for the original south loop."""
import sys
from dataclasses import replace
from functools import partial
from math import radians, cos, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy
from mathutils import Matrix
from core import rig
from core.ironwork import Clay, bar, box, cylinder, extrude, mesh
from core.paths import PREVIEW
from core.subjects import CHEST
from doodads import helve as h
from doodads.gears import gear_pair
from doodads.mount import mount

OUT = PREVIEW / "helve-miner"
OUT.mkdir(exist_ok=True)
BASE = -1.52
SOURCE = h.STUDIES["helve-saddle"]
ANGLE = radians(-40)
PAIR = gear_pair(.84,.42,24,12,"coplanar",face_width=.16)
CX,_,CZ = SOURCE.sockets["drive"].at
PX,PZ = CX+1.26*cos(ANGLE), CZ+1.26*sin(ANGLE)


def cam_wheel(p):
    PAIR.joints[0].child.build(p)
    cylinder("Cam extension",(0,0,.185),.099,.42,p.iron)


def geared(model):
    # The library's left wheel turns once per cycle, in phase with the cam.
    sockets = dict(model.sockets)
    joints = list(model.joints)
    for name, joint, x, z in zip(("camgear","pinion"),PAIR.joints,(CX,PX),(CZ,PZ)):
        if name == "camgear":
            joint = replace(joint,child=replace(joint.child,build=cam_wheel))
        sockets[name] = h.Socket("shaft",(x,.865,z),h.F)
        joints.append(replace(joint,socket=name,roll=joint.roll+ANGLE))
    return replace(model,sockets=sockets,joints=tuple(joints))


def pick(p, style):
    # Cross sections along the forged spine: z, centre, half width and half depth.
    sections = [
        (-1.68, 1.92, .009, .009), (-1.28, 2.09, .058, .063),
        (-.79, 2.21, .098, .099), (-.38, 2.27, .138, .135),
        (0, 2.28, .19, .19), (.32, 2.23, .133, .16),
        (.59, 2.13, .105, .215), (.83, 1.99, .079, .31),
        (.94, 1.90, .012, .34)]
    verts, faces = [], []
    for z, x, w, d in sections:
        n = len(verts)
        verts.extend((x+a*w, b*d, z) for a,b in
                     [(-1,0),(-.6,-.84),(.32,-1),(1,0),(.32,1),(-.6,.84)])
        if n:
            for j in range(6):
                k = (j+1)%6
                faces.append((n+j-6,n+k-6,n+k,n+j))
    faces.extend([tuple(range(6)),tuple(range(n,n+6))])
    mesh("Forged pick", verts, faces, p.iron, (0,0,0), .009)
    box("Haft", (1.77,0,0), (.88,.36,.32), p.honed,.034)
    for x in (1.88,2.04):
        box("Binding",(x,0,0),(.123,.45,.41),p.black,.023)
    box("Socket",(2.276,0,0),(.45,.53,.52),p.iron,.075)
    cylinder("Washer",(2.28,-.275,0),.172,.056,p.wear,h.F)
    cylinder("Through bolt",(2.28,0,0),.116,.68,p.wear,h.F,6,.014)


def reinforced_pick(p,style):
    pick(p,style)
    # Riveted fishplates follow the two side faces. Leave both leather wraps clear.
    for side in (-1,1):
        for a,b,w in ((.30,.995,.086),(1.223,1.797,.123)):
            plate = [(a,-w*.55),(a+.07,-w),(b-.06,-w),(b,-w*.60),
                     (b,w*.60),(b-.06,w),(a+.07,w),(a,w*.55)]
            extrude("Fishplate",(0,side*.192,0),plate,.035,p.iron,.008)
            for x in (a+.095,b-.095):
                cylinder("Rivet",(x,side*.217,0),.042,.032,p.wear,h.F,12,.009)
    box("Spine cap",(1.551,0,.17),(.45,.21,.034),p.iron,.013)
    for x in (1.41,1.69):
        cylinder("Rivet",(x,0,.19),.042,.028,p.wear,sides=12)


def anchored_sill(p, revised=False):
    """Clipped iron runner with two bent round bars driven over its ends."""
    from math import pi, tau
    if revised:
        for z in (-1.485,-1.275):
            h.octagon(p,"Front sill",(-.495,-.84,z),2.17,.31,.07,.068)
        box("Sill web",(-.495,-.84,-1.38),(2.04,.139,.15),p.black,.009)
        for x in (-1.435,-.73,-.245,.39):
            box("Sill stiffener",(x,-.84,-1.38),(.061,.294,.154),p.iron,.009)
        for x in (-1.435,.39):
            box("Strap seat",(x,-.84,-1.225),(.19,.26,.05),p.iron,.012)
    else:
        h.octagon(p,"Front sill",(-.495,-.84,-1.38),2.17,.31,.28,.08)
    for x in (-1.435,.39):
        path = [(-.22,BASE,0)]
        for i in range(25):
            a = pi*i/24
            path.append((-.22*cos(a),-1.335+.22*sin(a),a))
        path.append((.22,BASE,pi))
        vertices, faces = [], []
        for i,(y,z,a) in enumerate(path):
            for j in range(16):
                b = tau*j/16
                r = .054*sin(b)
                vertices.append((x+.054*cos(b),-.84+y-r*cos(a),z+r*sin(a)))
                if i:
                    u,v = 16*i+j,16*i+(j+1)%16
                    faces.append((u-16,v-16,v,u))
        mesh("Ground staple",vertices,faces,p.iron,(0,0,0))


def support(key,p,anchored=False,revised=False):
    m = p.iron
    x,_,z = SOURCE.sockets["drive"].at
    foot = SOURCE.sockets["base"].at[0]
    cylinder("Spring seat",(foot,0,-1.385),.42,.27,m,sides=32,bevel=.03)
    h.pedestal(p)
    h.octagon(p,"Bridge",(-.64,0,-1.43),1.42,1.57,.18)
    if key == "G":
        cylinder("Upper bearing",(x,.61,z),.204,.23,m,h.F)
        cylinder("Pinion journal",(PX,1.13,PZ),.15,.29,m,h.F)
        bar("Journal brace",(PX,1.17,PZ),(.15,1.17,PZ),.17,.19,m)
    else:
        cylinder("Upper bearing",(x,.69,z),.204,.39,m,h.F)
    if key == "A":
        for sign in (-1,1):
            y = sign*.83
            end = 1.25 if sign > 0 else .64
            bar("Runner",(-1.68,y,-1.38),(end,1.47*y,-1.38),.34,.28,m,.047)
            for u in (-1.48,end-.17):
                cylinder("Anchor",(u,y*(1+.47*(u+1.68)/(end+1.68)),-1.205),.092,.097,m,sides=6)
        extrude("Standard",(x,.72,0),[(-.29,-1.28),(.36,-1.28),
                (.14,.74),(.08,.94),(-.14,.94)],.28,m,.033)
        bar("Brace",(x,.74,.62),(-.46,.71,-1.27),.145,.19,m,.018)
    elif key in ("B","G"):
        apex = (-.86,1.16,1.83)
        for u in (-1.93,.83):
            h.octagon(p,"Shoe",(u,1.16,-1.39),.52,.64,.26)
            if revised:
                # Cut both posts square to the cap underside, leaving a clear gap.
                end = u + (apex[0]-u)*(1.23+1.29)/(apex[2]+1.29)
                extrude("Leg",(0,1.16,0),[(u-.114,-1.26),(u+.114,-1.26),
                        (end+.114,1.23),(end-.114,1.23)],.26,m,.014)
                for side in (-1,1):
                    extrude("Socket cheek",(0,1.16+side*.15,0),
                            [(end-.135,1.11),(end+.135,1.11),(end+.135,1.38),
                             (end-.135,1.38)],.044,m,.009)
                    cylinder("Rivet",(end,1.16+side*.174,1.18),.05,.026,m,h.F,12)
            else:
                bar("Leg",(u,1.16,-1.29),apex,.222,.26,m,.024)
            cylinder("Stud",(u,.95,-1.24),.077,.09,m,sides=6)
        bar("Sill",(-1.93,1.16,-1.35),(.83,1.16,-1.35),.26,.25,m)
        if revised:
            extrude("Crown",(0,1.16,0),[(-1.265,1.23),(-.37,1.23),
                    (-.37,1.405),(-.715,1.919),(-1,1.919),(-1.265,1.405)],.266,m,.015)
            cylinder("Crown pin",(-.86,1.16,1.605),.139,.31,m,h.F,32,.012)
            for y in (.987,1.333):
                h.bolt(p,-.86,y,1.605,.093)
        else:
            extrude("Crown",(0,1.16,0),[(-1.21,1.23),(-.4,1.23),
                    (-.72,1.94),(-1,1.94)],.32,m,.026)
            h.bolt(p,-.86,.985,1.65,.11)
        seat,depth = (1.14,.29) if key == "G" else (1.02,.4)
        cylinder("Bearing sleeve",(x,seat,z),.177,depth,m,h.F)
        bar("Diagonal stay",(-1.66,1.16,-.53),(-.26,.68,-1.27),.15,.16,m)
        if anchored:
            anchored_sill(p,revised)
        else:
            bar("Front sill",(-1.58,-.84,-1.38),(.59,-.84,-1.38),.31,.28,m,.035)
        bar("Cross sill",(-.26,-.9,-1.41),(-.26,1.08,-1.41),.25,.21,m)
    else:
        h.octagon(p,"Heel",(-.72,.48,-1.36),2.24,2.1,.32,.32)
        profile = [(-1.7,-1.27),(.28,-1.27),(.49,-.91),(.62,-.25),
                   (.59,.36),(.43,.77),(.11,1.07),(-.32,1.22),
                   (-1.12,1.16),(-1.41,.99),(-1.4,.73),(-.44,.66),
                   (-.14,.52),(.015,.24),(.012,-.26),(-.18,-.65),(-.54,-.84),(-1.7,-.94)]
        extrude("Arch",(0,.94,0),profile,.52,m,.055)
        for y in (.68,1.20):
            extrude("Flange",(0,y,0),profile,.088,m,.019)
        h.octagon(p,"Toe",(-.23,-.68,-1.38),1.3,.71,.28)


def finish(unit):
    """Assign the approved geometry by function, keeping wear on the moving mesh."""
    from textures import materials as mat
    def joint(base, staple=False):
        strength, low, high = mat.seam_layer(base)
        strength.default_value = 1 if staple else .76
        low.default_value = .29 if staple else .42
        high.default_value = .46 if staple else .85
        if staple:
            # Bring the seam treatment down to the scale of the bent wire.
            nodes = next(n for n in base.node_tree.nodes if n.type == "GROUP").node_tree.nodes
            for node in nodes:
                if node.type == "TEX_NOISE" and node.inputs["Scale"].default_value == 6:
                    node.inputs["Scale"].default_value = 18
                if node.type == "MIX_RGB" and abs(node.inputs[2].default_value[0]-.094)<.0001:
                    node.inputs[2].default_value = (.165,.057,.019,1)
        return base

    frame = joint(mat.rain_streaked_steel())
    foot = joint(mat.sand_cast_iron())
    anchor = joint(mat.rain_streaked_steel(), staple=True)
    cast = mat.moving_surface(mat.sand_cast_iron())
    rail = mat.rain_streaked_steel()
    contact = mat.honed_steel()
    rubbed = mat.moving_surface(mat.cast_iron(sand_contrast=.22,sand_response="rubbed"))
    wire = mat.honed_wire()
    polish = mat.honed_steel()
    controls = next(n for n in polish.node_tree.nodes if n.type == "GROUP").inputs
    controls["Base Color"].default_value = (.47,.46,.43,1)
    controls["Roughness"].default_value = .32
    controls["Bump Strength"].default_value = .045
    controls["Tool Contrast"].default_value = .12
    for obj in unit.root.children_recursive:
        if obj.type != "MESH":
            continue
        name = obj.name.split(".")[0]
        metal = cast
        if name in {"Front sill","Cross sill","Sill","Leg","Diagonal stay","Journal brace"}:
            metal = frame
        elif name in {"Shoe","Bridge","Saddle foot","Spring seat","Crown","Cast rib",
                      "Bearing cheek","Bearing housing","Upper bearing","Pinion journal"}:
            metal = foot
        elif name in {"Socket cheek","Strap seat","Sill web"}:
            metal = foot
        elif name == "Ground staple":
            metal = anchor
        elif name in {"Helve","Haft","Socket","Binding","Socket strap","Trip finger"}:
            metal = rail
        elif name in {"Shaft","Cam extension","Clevis pin","Axle","Stud"}:
            metal = contact
        elif name in {"Cam track","Follower roller","Trip nose"}:
            metal = polish
        elif name == "Compression spring":
            metal = wire
        elif name in {"Through bolt","Pivot nut","Key nut","Retainer","Bolt","Rivet","Crown pin"}:
            metal = rubbed
        elif name == "Forged pick":
            metal = mat.polished_edge_wear(cast,axis="Z",low=(-1.25,7),high=(.87,22))
        for i,slot in enumerate(obj.material_slots):
            slot.link = "OBJECT"
            slot.material = rubbed if i and name == "Helve" else metal
        if name == "Toothed rim":
            # Six intervals per tooth: leave the root and flat tip as cast.
            obj.material_slots[1].material = polish
            for face in obj.data.polygons:
                if face.material_index and (face.index//4)%6 == 2:
                    face.material_index = 0
        if name in {"Front sill","Leg","Cast rib","Socket","Binding","Haft","Shoe","Sill","Crown"}:
            obj.data.materials.append(contact)
            for mod in obj.modifiers:
                if mod.type == "BEVEL":
                    mod.material = len(obj.material_slots)-1


def contrast_study(scene, unit):
    """Local lighting override. Keep the stock sun direction and pick polish."""
    from textures.studies.flex_review import finish as covering
    leather = covering("L2", revision=2)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = .048
    for obj in scene.objects:
        if obj.type == "LIGHT":
            obj.data.energy = {"Sun":6.6, "Fill":.43, "SideFill":.16}[obj.name.split(".")[0]]
    seen = set()
    for obj in unit.root.children_recursive:
        if obj.type != "MESH":
            continue
        if obj.name.split(".")[0] in {"Binding","Socket strap"}:
            for slot in obj.material_slots:
                slot.material = leather
        for slot in obj.material_slots:
            if not slot.material:
                continue
            tree = slot.material.node_tree
            for group in [tree]+[n.node_tree for n in tree.nodes if n.type == "GROUP"]:
                if group in seen:
                    continue
                seen.add(group)
                for node in group.nodes:
                    if node.type == "BSDF_PRINCIPLED":
                        # Reduce the constant sky reflection that fills even deep recesses.
                        sky = node.inputs["Emission Strength"]
                        if not sky.is_linked and abs(sky.default_value-.047)<.0001:
                            sky.default_value = .013


def construct(key,revised=False):
    if key in ("W","D"):
        key = "M"
    angle = {"R":-48,"M":-33}.get(key,-18)
    anchored = key == "M"
    if key in ("R","M"):
        key = "G"
    joint,drive = SOURCE.joints
    beam = replace(joint.child,build=partial(joint.child.build,tool=reinforced_pick if revised else pick))
    model = replace(SOURCE,build=partial(support,key,anchored=anchored,revised=revised),joints=(replace(joint,child=beam),drive))
    unit = mount(geared(model) if key == "G" else model,Clay())
    unit.root.matrix_basis = (Matrix.Translation((0,-.085,-BASE*.44)) @
                              Matrix.Rotation(radians(angle),4,'Z') @ Matrix.Scale(.44,4))
    return unit


def verify(unit):
    """Sweep the moving tool and beam against the structural castings."""
    from mathutils.bvhtree import BVHTree

    def tree(obj):
        return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices],
                                    [poly.vertices[:] for poly in obj.data.polygons])

    bpy.context.view_layer.update()
    fixed = {o.name: tree(o) for o in unit.root.children if o.type == 'MESH'}
    if "Socket cheek" in fixed:
        legs = [o for o in unit.root.children if o.name.split(".")[0]=="Leg"]
        assert len(legs)==2 and not fixed[legs[0].name].overlap(fixed[legs[1].name])
        def heights(obj):
            return [(obj.matrix_basis @ v.co).z for v in obj.data.vertices]
        cap = next(o for o in unit.root.children if o.name=="Crown")
        for leg in legs:
            assert abs(max(heights(leg))-min(heights(cap))) < 1e-5
    moving = [o for o in unit.children["pivot"].root.children if o.type == "MESH"]
    tip = next(o for o in moving if o.name == "Forged pick")
    for i in range(65):
        unit.pose(i/64)
        bpy.context.view_layer.update()
        if "pinion" in unit.children:
            wheels = [unit.children[k].root for k in ("camgear","pinion")]
            rims = [tree(next(o for o in w.children if o.name.startswith("Toothed rim"))) for w in wheels]
            assert not rims[0].overlap(rims[1]), i
            for rim in rims:
                for name, solid in fixed.items():
                    assert not rim.overlap(solid), (i,name)
                for obj in moving:
                    assert not rim.overlap(tree(obj)), (i,obj.name)
        low = min((tip.matrix_world @ v.co).z for v in tip.data.vertices)
        assert low >= -1e-5 and (i != 8 or abs(low) < 1e-5), low
        for obj in moving:
            shape = tree(obj)
            for name, solid in fixed.items():
                if obj.name == "Hinge boss" and name.startswith("Bearing housing"):
                    continue  # Mating end faces on the shared pivot.
                assert not shape.overlap(solid), (i, obj.name, name)


def working_cycle(scene,unit,direction=None,check_only=False,size=None,samples=None):
    """Start from the settled idle pose. One turn, two rebounds, no duplicate endpoint."""
    import numpy as np
    dest = OUT/direction/"motion" if direction else OUT/"motion"
    dest.mkdir(exist_ok=True,parents=True)
    scene.cycles.samples = samples if samples is not None else (6 if direction else 8)
    size = size if size is not None else (512 if direction else 768)
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.use_border = not direction
    scene.render.use_crop_to_border = False
    scene.render.border_min_x,scene.render.border_max_x = .25,.75
    scene.render.border_min_y,scene.render.border_max_y = .25,.9375
    # Project the evaluated geometry along the rig sun onto the ground plane.
    sx,sy,sz = CHEST.sun
    camera = scene.camera
    scale = size/camera.data.ortho_scale
    ground_y = cos(camera.rotation_euler.x)
    first = None
    for i in range(41):
        f = (i+12)%40
        phase = f/32 if f<12 else .375+.625*(f-12)/28
        unit.pose(phase)
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        triangles = []
        for obj in unit.root.children_recursive:
            if obj.type != "MESH":
                continue
            part = obj.evaluated_get(graph)
            data = part.data
            verts = np.empty(len(data.vertices)*3,dtype=np.float32)
            data.vertices.foreach_get("co",verts)
            matrix = np.array(part.matrix_world)
            v = verts.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3]
            projected = np.column_stack((size/2+scale*(v[:,0]-v[:,2]*sx/sz-.875),
                                          size/2-scale*ground_y*(v[:,1]-v[:,2]*sy/sz)))
            if direction:
                top = v[:,1]*ground_y + v[:,2]*sin(camera.rotation_euler.x)
                assert top.max()<1.95,(direction,obj.name,top.max())
            indices = np.empty(len(data.loop_triangles)*3,dtype=np.int32)
            data.loop_triangles.foreach_get("vertices",indices)
            triangles.append(projected[indices].reshape(-1,6))
            if obj.name=="Forged pick":
                print("TIP",i,phase,v[:,2].min(),flush=True)
        tris = np.concatenate(triangles)
        assert tris.min()>4 and tris.max()<size-4,(direction,i,tris.min(),tris.max())
        if i==0:
            first=tris.copy()
        if i==40:
            assert np.allclose(first,tris,atol=.001)
            print("Loop closed")
            break
        if check_only:
            continue
        np.save(dest/f"ground-{i:02}.npy",np.rint(tris).astype(np.int16))
        rig.render_to(scene,dest/f"frame-{i:02}.png")


def main():
    for key in (sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "ABC"):
        rig.clear_scene()
        scene = bpy.context.scene
        rig.setup_render(scene,4)
        rig.setup_world(scene)
        rig.setup_sun(scene,CHEST)
        rig.setup_camera(scene,4)
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 8
        scene.cycles.use_denoising = True
        scene.render.use_persistent_data = True
        unit = construct("D" if key in ("V","Q") else key,revised=key=="Q")
        verify(unit)
        if key=="Q":
            finish(unit)
            contrast_study(scene,unit)
            basis = unit.root.matrix_basis.copy()
            for direction,angle in (("south",0),("east",90),("north",180),("west",-90)):
                if "only" in sys.argv and direction not in sys.argv:
                    continue
                unit.root.matrix_basis = Matrix.Rotation(radians(angle),4,'Z') @ basis
                working_cycle(scene,unit,direction,"check" in sys.argv)
            continue
        if key == "V":
            finish(unit)
            contrast_study(scene,unit)
            working_cycle(scene,unit)
            continue
        if key in ("W","D"):
            finish(unit)
            if key == "D":
                contrast_study(scene,unit)
            unit.pose(.125)
            scene.cycles.samples = 24
            rig.render_to(scene,OUT/f"{key}-strike.png")
            continue
        if "check" in sys.argv:
            print("Sweep passed",key)
            continue
        floor = rig.setup_ground(CHEST)
        for phase,name in [(0,"lift"),(.125,"strike")]:
            unit.pose(phase)
            floor.hide_render = True
            scene.cycles.samples = 8
            scene.camera.location.x = 0
            if "shadows" not in sys.argv:
                rig.render_to(scene,OUT/f"{key}-{name}.png")
            scene.camera.location.x = .875
            floor.hide_render = False
            shapes = [o for o in scene.objects if o.type == "MESH" and o != floor]
            for o in shapes:
                o.visible_camera = False
            scene.cycles.samples = 2
            rig.render_to(scene,OUT/f"{key}-{name}-shadow.png")
            for o in shapes:
                o.visible_camera = True


if __name__ == "__main__":
    main()


