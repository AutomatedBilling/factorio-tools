"""Machined steel studies. Run blender -b --factory-startup -P textures/machined_steel.py."""
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.paths import DOCS
from textures import materials as m



def steel(kind, axis="Z"):
    """Build a material for a part with applied scale and a local spindle axis."""
    title, color, metallic, rough, strength = {
        "s1": ("Ground", (.205,.211,.213), .69, .555, .21),
        "s2": ("Turned", (.226,.215,.195), .72, .535, .16),
        "s3": ("Honed", (.182,.199,.212), .73, .515, .19),
    }[kind]
    mat, outer, links, old = m._nodes(kind.upper() + " - " + title + " " + axis)
    outer.remove(old)
    g = bpy.data.node_groups.new(mat.name, "ShaderNodeTree")
    for name, value in (("Base Color", (*color,1)), ("Metallic", metallic),
                        ("Roughness", rough), ("Bump Strength", strength),
                        ("Tool Contrast", .09 if kind == "s2" else .36), ("Tool Scale", 1.0)):
        sock = g.interface.new_socket(name=name, in_out="INPUT",
            socket_type="NodeSocketColor" if name == "Base Color" else "NodeSocketFloat")
        if name != "Base Color":
            sock.min_value, sock.max_value = (.1, 3) if name == "Tool Scale" else (0, 1)
        sock.default_value = value
    g.interface.new_socket(name="Surface", in_out="OUTPUT", socket_type="NodeSocketShader")
    n, l = g.nodes, g.links
    new, link = n.new, l.new
    p = new("NodeGroupInput").outputs
    bs = new("ShaderNodeBsdfPrincipled")
    end = new("NodeGroupOutput")
    link(bs.outputs[0], end.inputs[0])
    tex = new("ShaderNodeTexCoord")

    def math(op, a, b):
        return m._math(n, l, op, a, b)

    def vec(op, a, b):
        node = new("ShaderNodeVectorMath")
        node.operation = op
        link(a, node.inputs[0])
        target = node.inputs["Scale"] if op == "SCALE" else node.inputs[1]
        if isinstance(b, tuple):
            target.default_value = b
        else:
            link(b, target)
        return node.outputs["Value" if op in ("DOT_PRODUCT","LENGTH") else "Vector"]

    def noise(v, scale):
        nd = new("ShaderNodeTexNoise")
        nd.inputs["Scale"].default_value = scale
        nd.inputs["Detail"].default_value = 2
        link(v, nd.inputs[0])
        return nd.outputs[0]

    pos = vec("SCALE", tex.outputs["Object"], p["Tool Scale"])
    fine = noise(pos, 105)
    if kind == "s1":
        # Straight grinding passes along the length of the plate.
        marks = noise(vec("MULTIPLY", pos, (7, 94, 87)), 1)
    elif kind == "s2":
        # Face grooves depend on radius, barrel grooves on axial distance.
        spindle = (1,0,0) if axis == "X" else (0,0,1)
        radius = vec("LENGTH", vec("MULTIPLY", pos, tuple(1-i for i in spindle)), (0,0,0))
        axial = vec("DOT_PRODUCT", pos, spindle)
        face = m._abs(n, l, vec("DOT_PRODUCT", tex.outputs["Normal"], spindle))
        def cut(x):
            phase = math("ADD", math("MULTIPLY", x, 730), math("MULTIPLY", fine, .9))
            return math("ADD", .5, math("MULTIPLY", .21, m._math(n,l,"SINE",phase)))
        marks = math("ADD", math("MULTIPLY", face, cut(radius)),
                     math("MULTIPLY", math("SUBTRACT", 1, face), cut(axial)))
    else:
        # Two intersecting abrasive passes, softened by fine lapping.
        def diagonal(sign):
            v = vec("DOT_PRODUCT", pos, (.42*sign,.88,.62))
            xyz = new("ShaderNodeCombineXYZ")
            link(math("MULTIPLY", v, 88), xyz.inputs[0])
            link(math("MULTIPLY", fine, .65), xyz.inputs[1])
            return noise(xyz.outputs[0], 1)
        marks = math("MULTIPLY", .5, math("ADD", diagonal(1), diagonal(-1)))

    relief = math("ADD", math("MULTIPLY", marks, .8), math("MULTIPLY", fine, .2))
    variation = math("SUBTRACT", relief, .5)
    tint = math("ADD", 1, math("MULTIPLY", variation, p["Tool Contrast"]))
    ao = new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = .105
    ao.samples = 8
    col = m._multiply_ao(n,l,vec("SCALE",p["Base Color"],tint),ao.outputs["AO"],.75)
    link(col, bs.inputs["Base Color"])
    link(p["Metallic"], bs.inputs["Metallic"])
    link(math("SUBTRACT", p["Roughness"], math("MULTIPLY", variation,.17 if kind == "s2" else .37)), bs.inputs["Roughness"])
    bump = new("ShaderNodeBump")
    bump.inputs["Distance"].default_value = .002 if kind == "s2" else .006
    link(p["Bump Strength"], bump.inputs["Strength"])
    link(relief, bump.inputs["Height"])
    link(bump.outputs[0], bs.inputs["Normal"])
    m._sky_metal(n,l,bs,.047)
    group = outer.new("ShaderNodeGroup")
    group.node_tree = g
    group.width = 275
    group.location = (-60,260)
    links.new(group.outputs[0], outer.get("Material Output").inputs["Surface"])
    outer.active = group
    return mat


def review():
    from textures import texture_dictionary as td
    out = DOCS / "studies" / "machined-steel"
    out.mkdir(exist_ok=True)
    scene = bpy.context.scene
    td.clear_scene()
    td.setup_render(scene, "BLENDER_EEVEE_NEXT")
    td.setup_world(scene)
    td.setup_lights(scene)
    td.setup_camera(scene)
    td.setup_ground()
    parts = td.build_hero()
    iron = m.sand_cast_iron()
    for key in ("ref","s1","s2","s3"):
        main = iron if key == "ref" else steel(key)
        pipe = steel(key,"X") if key == "s2" else main
        for part in parts:
            td.apply_mat(part, pipe if part.name == "Pipe" else main)
        td.render_to(scene, out / (key + ".png"))
        if key != "ref":
            td.apply_mat(parts[0], iron)
            td.render_to(scene, out / (key + "-mixed.png"))


if __name__ == "__main__":
    review()
