"""V4 material study. Keep weathering in the coordinate frame of the train."""
import bpy
from math import radians
from textures import materials
from textures.machined_steel import steel
from textures.studies.flex_review import finish


def soils(mat, frame, depth, paint=False, stains=()):
    """Break up clean albedo with grime accumulating in sheltered areas."""
    tree = mat.node_tree
    for node in tree.nodes:
        if node.type == "GROUP" and any(n.type == "BSDF_PRINCIPLED" for n in node.node_tree.nodes):
            tree = node.node_tree
            break
    nodes, link = tree.nodes, tree.links.new
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    if paint:
        shader.inputs["Coat Weight"].default_value = .21
        shader.inputs["Coat Roughness"].default_value = .48
        shader.inputs["Roughness"].default_value = .57
    coords = nodes.new("ShaderNodeTexCoord")
    coords.object = frame
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.8
    noise.inputs["Detail"].default_value = 7
    noise.inputs["Roughness"].default_value = .72
    link(coords.outputs["Object"],noise.inputs["Vector"])
    ramp = nodes.new("ShaderNodeValToRGB")
    dark, light = ramp.color_ramp.elements
    dark.position, light.position = .33,.58
    dark.color = (.19,.14,.105,1)
    light.color = (1,1,1,1)
    link(noise.outputs["Fac"],ramp.inputs[0])
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = .21
    ao.samples = 5
    base = shader.inputs["Base Color"]
    for x,y,z,radius in stains:
        dist = nodes.new("ShaderNodeVectorMath")
        dist.operation = "DISTANCE"
        link(coords.outputs["Object"],dist.inputs[0])
        dist.inputs[1].default_value = (x,y,z)
        mask = nodes.new("ShaderNodeMapRange")
        link(dist.outputs["Value"],mask.inputs[0])
        mask.inputs[2].default_value = radius
        mask.inputs[3].default_value = .12
        mask.inputs[4].default_value = 1
        stain = nodes.new("ShaderNodeMixRGB")
        stain.blend_type = "MULTIPLY"
        stain.inputs[0].default_value = 1
        link(base.links[0].from_socket,stain.inputs[1])
        link(mask.outputs[0],stain.inputs[2])
        link(stain.outputs[0],base)
    for mask, amount in ((ramp.outputs[0],depth),(ao.outputs["AO"],.74)):
        mix = nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = amount
        if base.is_linked:
            link(base.links[0].from_socket,mix.inputs[1])
        else:
            mix.inputs[1].default_value = base.default_value
        link(mask,mix.inputs[2])
        link(mix.outputs[0],base)
    return mat


def roof_deposits(scene, rubber, frame):
    """Map rusty water and a thin mineral tide line from each actual pipe socket."""
    import numpy as np

    size = 1024
    rng = np.random.default_rng(127)
    y,x = np.mgrid[:size,:size] * (2/size)
    x += 1.02
    y -= 1

    def field(nx,ny):
        a = rng.standard_normal((ny+1,nx+1))
        u,v = np.mgrid[:size,:size] * (1/size)
        i,j = (u*ny).astype(int),(v*nx).astype(int)
        s,t = u*ny-i,v*nx-j
        return ((1-s)*((1-t)*a[i,j]+t*a[i,j+1]) +
                s*((1-t)*a[i+1,j]+t*a[i+1,j+1]))

    grit = field(320,320)*.45 + field(90,90)*.55 + field(34,34)*.38
    channels = field(220,15)
    rust = np.zeros_like(x)
    lime = np.zeros_like(x)
    for obj in scene.objects:
        if obj.name.partition(".")[0] != "Roof boss":
            continue
        bx,by,_ = obj.location
        down = (y-by)*np.sign(by)
        lateral = x-bx
        r = np.hypot(lateral,down) + .011*grit
        halo = np.exp(-((r-.076)/.042)**2)
        lime += np.exp(-((r-.087)/.009)**2)*np.clip(.47+grit,0,1)
        flow = np.zeros_like(x)
        for dx in (-.045,.006,.044):
            bend = rng.uniform(-.095,.095)*down + .005*channels
            width = rng.uniform(.012,.027)
            flow += np.exp(-((lateral-dx-bend)/width)**2)
        decay = rng.uniform(.08,.24)
        flow *= np.clip(down/.055,0,1)*np.exp(-np.maximum(down,0)/decay)
        rust += rng.uniform(.42,.87)*(.74*halo + flow)*np.clip(.78+.31*grit+.36*channels,0,1.25)
    rust = np.clip(rust,0,.87)
    lime = np.clip(lime*.36,0,.58)
    pixels = np.zeros((size,size,4),dtype=np.float32)
    pixels[:,:,:3] = (rust[:,:,None]*(.165,.057,.016) +
                      lime[:,:,None]*(.32,.24,.15))
    pixels[:,:,3] = np.clip(rust+lime,0,1)
    image = bpy.data.images.new("Roof runoff",size,size,alpha=True,float_buffer=True)
    image.colorspace_settings.name = "Non-Color"
    image.alpha_mode = "CHANNEL_PACKED"
    image.pixels.foreach_set(pixels.ravel())
    image.update()
    mat = rubber.copy()
    tree = mat.node_tree
    nodes, link = tree.nodes,tree.links.new
    coord = nodes.new("ShaderNodeTexCoord")
    coord.object = frame
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (.5,.5,1)
    mapping.inputs["Location"].default_value = (-.51,.5,0)
    link(coord.outputs["Object"],mapping.inputs["Vector"])
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = image
    link(mapping.outputs[0],tex.inputs[0])
    base = next(n for n in nodes if n.type=="BSDF_PRINCIPLED").inputs["Base Color"]
    add = nodes.new("ShaderNodeMixRGB")
    add.blend_type = "ADD"
    add.inputs[0].default_value = 1
    link(base.links[0].from_socket,add.inputs[1])
    link(tex.outputs[0],add.inputs[2])
    link(add.outputs[0],base)
    return mat


def dress(scene, runoff=False, split=False):
    frame = bpy.data.objects.new("Weathering reference",None)
    scene.collection.objects.link(frame)
    red = soils(materials.locomotive_enamel(),frame,.86,True)
    yellow = soils(materials.locomotive_enamel(yellow=True),frame,.75,True)
    rubber = soils(finish("R1"),frame,.54)
    cast = soils(materials.sand_cast_iron(),frame,.83,stains=[
        (x,y,.34,.245) for x in ((-.449,.449) if split else (-2.449,-1.551,1.551,2.449)) for y in (-.93,.93)])
    rain = materials.rain_streaked_steel()
    for group in rain.node_tree.nodes:
        if group.type == "GROUP":
            for node in group.node_tree.nodes:
                if node.type == "TEX_COORD":
                    node.object = frame
    soils(rain,frame,.55)
    turned = soils(steel("s2"),frame,.37)
    wood = materials.moving_surface(materials.wood("wood-birch"))
    # Birch map grain runs along U. Sample consecutive cuts across the deck.
    grain = bpy.data.objects.new("Birch cross grain",None)
    grain.rotation_euler.z = radians(90)
    scene.collection.objects.link(grain)
    for node in wood.node_tree.nodes:
        if node.type == "TEX_COORD":
            node.object = grain
    soils(wood,frame,.98,stains=[(-.46,-.16,1.05,.51),(.53,.36,1.05,.42),
                                 (.55,-.37,1.05,.36),(-.56,.38,1.05,.34)])
    tree = wood.node_tree
    mapping = next(n for n in tree.nodes if n.type == "MAPPING")
    offset = tree.nodes.new("ShaderNodeVectorMath")
    offset.operation = "SCALE"
    offset.inputs[0].default_value = (1.1,2.6,0)
    tree.links.new(tree.nodes.new("ShaderNodeObjectInfo").outputs["Random"],offset.inputs["Scale"])
    tree.links.new(offset.outputs[0],mapping.inputs["Location"])
    groups = {
        red: "Cab body|Cab plinth|Header|Side mullion|End mullion|Corner post|Door leaf|Door panel|Door rail|Door stile|Raised panel|End panel|Arched ceiling",
        yellow: "Window sill|Grab handle|Handle mount|Door step",
        wood: "Cross plank",
        rubber: "Roof|Handle",
        rain: "Side channel|Lower flange|Flush edging|Headstock|Crossmember|Cab bed|Flared footing|Footing lug|Walking beam|Sill|A-frame leg|Intake cheek|Scoop hood|Air chest|Cover flange|Mounting ring|Roof boss|Pipe clamp|Saddle foot|Triangular gusset|Union neck|Collar|Lip|Hub|Flange",
        turned: "Inspection lid|Cover bolt|Retainer|Axle nut|Pivot bearing|Cross grip|Grip end|Frame bolt|End bolt|Saddle anchor|Pitman|Louver",
    }
    lookup = {part:mat for mat,names in groups.items() for part in names.split("|")}
    if runoff:
        lookup["Roof"] = roof_deposits(scene,rubber,frame)
        lookup["Walking beam"] = soils(steel("s1"),frame,.44)
    for obj in scene.objects:
        if obj.type != "MESH":
            continue
        name = obj.name.partition(".")[0]
        if name in ("Side pane","End pane","Vent mouth","Drawbar","Draft housing","Draft collar","Coupling head","Knuckle"):
            continue
        obj.data.materials[0] = rain if name.startswith(("Pipe ","Elbow ")) else lookup.get(name,cast)
