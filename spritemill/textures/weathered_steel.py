"""Weathering trials on the approved honed steel. Run with Blender -b -P textures/weathered_steel.py."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.paths import DOCS
from textures import materials as m


def weathered(kind):
    mat = m.honed_steel()
    mat.name = {"w1":"Mill scale", "w2":"Seam oxidation", "w3":"Rain streaks"}[kind]
    group = next(x for x in mat.node_tree.nodes if x.type == "GROUP")
    tree = group.node_tree
    n, l = tree.nodes, tree.links
    link = l.new
    bs = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    pos = next(x for x in n if x.type == "TEX_COORD").outputs["Object"]
    def op(code, a, b):
        return m._math(n,l,code,a,b)
    def noise(scale, stretch=None):
        vec = pos
        if stretch:
            node = n.new("ShaderNodeVectorMath")
            node.operation = "MULTIPLY"
            link(pos,node.inputs[0])
            node.inputs[1].default_value = stretch
            vec = node.outputs[0]
        tex = n.new("ShaderNodeTexNoise")
        link(vec,tex.inputs["Vector"])
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 4
        return tex.outputs["Fac"]
    def remap(x, low, high):
        r = n.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        link(x,r.inputs[0])
        r.inputs[1].default_value = low
        r.inputs[2].default_value = high
        return r.outputs[0]
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.samples = 12
    ao.inputs["Distance"].default_value = .135
    recess = op("SUBTRACT",1,ao.outputs["AO"])
    fine = noise(65)
    bloom = noise(6)
    if kind == "w1":
        # Thin, cool oxide broken by rolling and abrasion.
        rolled = noise(1,(6,34,30))
        mask = remap(op("ADD",op("MULTIPLY",bloom,.58),op("MULTIPLY",rolled,.42)),.34,.60)
        target, loss, drag = (.052,.061,.072,1), .16,.13
    elif kind == "w2":
        # Moisture retained near joints, with a faint brown surface patina.
        contact = op("ADD",op("MULTIPLY",recess,1.55),op("MULTIPLY",bloom,.49))
        mask = remap(op("ADD",contact,op("MULTIPLY",fine,.28)),.28,.86)
        target, loss, drag = (.076,.044,.029,1), .44,.22
    else:
        # Gravity streaks on walls, interrupted tarnish on upper surfaces.
        normal = n.new("ShaderNodeNewGeometry").outputs["Normal"]
        split = n.new("ShaderNodeSeparateXYZ")
        link(normal,split.inputs[0])
        wall = op("SUBTRACT",1,m._abs(n,l,split.outputs["Z"]))
        streak = noise(1,(42,42,3))
        flow = op("MULTIPLY",wall,op("SUBTRACT",streak,.5))
        mask = remap(op("ADD",op("ADD",bloom,flow),op("MULTIPLY",recess,.5)),.30,.78)
        target, loss, drag = (.083,.072,.056,1), .33,.19
    mix = n.new("ShaderNodeMixRGB")
    link(mask,mix.inputs[0])
    link(bs.inputs["Base Color"].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value = target
    link(m._multiply_ao(n,l,mix.outputs[0],ao.outputs["AO"],.65),bs.inputs["Base Color"])
    for name,code,factor in (("Metallic","SUBTRACT",loss),("Roughness","ADD",drag)):
        socket = bs.inputs[name]
        link(op(code,socket.links[0].from_socket,op("MULTIPLY",mask,factor)),socket)
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .21
    bump.inputs["Distance"].default_value = .008
    link(bs.inputs["Normal"].links[0].from_socket,bump.inputs["Normal"])
    link(op("MULTIPLY",fine,mask),bump.inputs["Height"])
    link(bump.outputs[0],bs.inputs["Normal"])
    return mat


if __name__ == "__main__":
    from textures import texture_dictionary as td
    import bpy
    from core import ironwork
    out = DOCS / "studies" / "weathered-steel"
    out.mkdir(exist_ok=True)
    s = bpy.context.scene
    td.clear_scene()
    td.setup_render(s,"BLENDER_EEVEE_NEXT")
    td.setup_world(s)
    td.setup_lights(s)
    td.setup_camera(s)
    td.setup_ground()
    parts = td.build_hero()
    steel = ironwork.Iron().honed
    assert ironwork.Clay().honed.name.startswith("Clay")
    for part in parts:
        td.apply_mat(part,steel)
    td.render_to(s,out/"ref.png")
    td.render_to(s,DOCS/"texture-dictionary/renders/library-honed-steel.png")
    for key in ("w1","w2","w3"):
        mat = weathered(key)
        for part in parts:
            td.apply_mat(part,mat)
        td.render_to(s,out/(key+".png"))
        for part in parts[1:]:
            td.apply_mat(part,steel)
        td.render_to(s,out/(key+"-mixed.png"))
