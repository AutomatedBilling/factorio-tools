"""W1 experimental material studies. Called by wood_mills.py -- finishes."""
from math import cos, sin, pi
import bpy
from textures import materials as lib
from core import rig

# Primary timber, paddle/deck timber, foundation timber.
PALETTES = {
    "birch": ("birch", "oak"),
    "oak": ("birch", "oak"),
}


def timber(key):
    mat = rig.material(key, (.3,)*3)
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    for channel, socket in [("diff","Base Color"), ("rough","Roughness"), ("nor_gl","Normal")]:
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = lib._load_map(f"wood-{key}_{channel}_1k.jpg", channel != "diff")
        value = node.outputs["Color"]
        if channel == "nor_gl":
            normal = tree.nodes.new("ShaderNodeNormalMap")
            tree.links.new(value, normal.inputs["Color"])
            value = normal.outputs["Normal"]
        tree.links.new(value, bsdf.inputs[socket])
    return lib.wood_contrast(mat, "wood-"+key)


def unwrap(obj, part, index, species):
    size = lib.wood_size("wood-"+species)
    mesh = obj.data
    uv = mesh.uv_layers.active or mesh.uv_layers.new()
    axis = max(range(3),key=lambda i: obj.dimensions[i])
    for face in mesh.polygons:
        across = sorted(range(3),key=lambda i: abs(face.normal[i]))
        if axis in across[:2]:
            across.remove(axis)
            across.insert(0,axis)
        for li in face.loop_indices:
            vi = mesh.loops[li].vertex_index
            pos = mesh.vertices[vi].co
            if part == "Hoop":
                # Base repeat counts before species scaling.
                section, corner = divmod(vi,4)
                if section == 0 and face.index >= 508:
                    section = 128
                u = section / 128 * (4 if len(mesh.vertices) == 512 and pos.y < 0 else 2)
                v = (0,.148,.27,.418)[corner]*.74
                if face.index%4 == 3 and corner == 0:
                    v = .54*.74
            else:
                u,v = (pos[i]*.74 for i in across[:2])
            uv.data[li].uv = (u/size+index*.143,v/size+index*.279)


def stone():
    mat = rig.material("Granite",(.29,.27,.24),.85)
    tree = mat.node_tree
    noise = tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 72
    ramp = tree.nodes.new("ShaderNodeValToRGB")
    for stop, at, rgb in zip(ramp.color_ramp.elements,(.29,.7),((.103,.093,.082),(.43,.415,.39))):
        stop.position, stop.color = at, (*rgb,1)
    tree.links.new(noise.outputs["Fac"],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],tree.nodes.get("Principled BSDF").inputs["Base Color"])
    return mat


def dress(key, box, rod):
    deck, base = PALETTES[key]
    wood = {k: timber(k) for k in dict.fromkeys((key,deck,base))}
    iron = lib.sand_cast_iron()
    granite = stone()
    for x in (-1.24,.27):
        box((x,-1.09,.363),(.249,.242,.147),"Shoe")
        for dx in (-.075,.075):
            rod((x+dx,-1.212,.36),(x+dx,-1.245,.36),.028,"Bolt")
    for x in (.41,1.24):
        box((x,-.12,1.2),(.2,.198,.109),"Shoe")
        box((x,-.12,.37),(.211,.204,.126),"Shoe")
        rod((x,-.22,1.2),(x,-.25,1.2),.033,"Bolt")
    for i in range(6):
        a = pi/6+i*pi/3
        x,z = -.48+.817*cos(a),1.417+.817*sin(a)
        rod((x,-.881,z),(x,-.914,z),.027,"Bolt")
    for i,obj in enumerate(list(bpy.context.scene.objects)):
        part = obj.name.split(".")[0]
        if part == "Stone":
            mat = granite
        elif part in {"Bearing","Cap","Pin","Bolt","Shoe","Hub flange","Rear hub",
                      "Hub","Spindle","Rear axle","Hub barrel","Rear bearing"}:
            mat = iron
        else:
            species = key
            if part in {"Deck","Paddle"}:
                species = deck
            if part in {"Sill","Tie","Hopper support"}:
                species = base
            unwrap(obj,part,i,species)
            mat = wood[species]
        obj.data.materials[0] = mat
