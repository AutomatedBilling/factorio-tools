"""Dark oxide with raised deformations. Distances are in tiles."""
from math import cos, sin, tau
import bpy
from mathutils import Vector
from doodads.pipes import pipe_run


def rusted_rebar(*, curved=False):
    mat = bpy.data.materials.new("Heavily Rusted Rebar")
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")

    def node(kind, *args):
        n = tree.nodes.new("ShaderNode" + kind)
        for socket, value in zip(n.inputs, args):
            if isinstance(value, bpy.types.NodeSocket):
                tree.links.new(value, socket)
            else:
                socket.default_value = value
        return n

    def math(op, a, b=0):
        n = node("Math", a, b)
        n.operation = op
        return n.outputs[0]

    def noise(scale):
        n = node("TexNoise", xyz)
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = 4
        n.inputs["Roughness"].default_value = .69
        return n.outputs[0]

    xyz = node("TexCoord").outputs["Object"]
    if curved:
        attr = node("Attribute")
        attr.attribute_name = "rib_phase"
        phase = attr.outputs["Fac"]
    else:
        dot = node("VectorMath", xyz, (6, -5, 11))
        dot.operation = "DOT_PRODUCT"
        phase = dot.outputs["Value"]
    crust, grit = noise(8), noise(72)
    phase = math("ADD", phase, math("MULTIPLY", grit, .15))
    wave = math("COSINE", math("MULTIPLY", phase, tau))
    # Rounded slopes across the entire pitch keep the normals readable under dirt.
    ribs = math("POWER", math("ADD", .5, math("MULTIPLY", wave, .5)), 2)
    tone = math("ADD", math("MULTIPLY", crust, .68), math("MULTIPLY", grit, .32))
    # Abraded crests and packed dirt along the trailing flank.
    tone = math("ADD", tone, math("MULTIPLY", ribs, .045))
    flank = math("SINE", math("MULTIPLY", phase, tau))
    tone = math("SUBTRACT", tone, math("MULTIPLY", math("MAXIMUM", flank, 0), .065))
    if curved:
        z = node("SeparateXYZ", xyz).outputs["Z"]
        dirt = math("MAXIMUM", math("SUBTRACT", .16, math("MULTIPLY", z, .6)), 0)
        tone = math("SUBTRACT", tone, dirt)
    palette = node("ValToRGB", tone)
    ramp = palette.color_ramp
    ramp.elements.remove(ramp.elements[1])
    for i, (v, rgb) in enumerate([
            (.29, (.013,.010,.008)), (.42, (.037,.026,.018)),
            (.51, (.075,.048,.031)), (.58, (.118,.068,.040)),
            (.64, (.146,.064,.029)), (.76, (.163,.092,.049))]):
        e = ramp.elements.new(v) if i else ramp.elements[0]
        e.position, e.color = v, (*rgb, 1)
    tree.links.new(palette.outputs[0], shader.inputs["Base Color"])
    shader.inputs["Roughness"].default_value = .94
    shader.inputs["Metallic"].default_value = .035
    shader.inputs["Specular IOR Level"].default_value = .16
    normal = None
    for height, strength, distance in [(ribs,1,.036), (crust,.65,.018), (grit,.48,.009)]:
        bump = node("Bump")
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = distance
        tree.links.new(height, bump.inputs["Height"])
        if normal:
            tree.links.new(normal, bump.inputs["Normal"])
        normal = bump.outputs[0]
    tree.links.new(normal, shader.inputs["Normal"])
    return mat


def hooks():
    """Two swept J runs with continuous rib phase along their centerlines."""
    for offset, radius in [(-.53,.055), (.43,.089)]:
        obj = bent_bar(radius, .49, 1.16, .74, .215)
        obj.location.x = offset-.24
        obj.rotation_euler.z = -.38
        yield obj


def bent_bar(radius, width, height, end, bend):
    run = pipe_run("Anchor", [(0,0,0),(0,0,height),(width,0,height),(width,0,end)],
                   radius=radius, bend_radius=bend, elbow="swept")
    path = [run.segments[0].path[0]]
    for arc in run.fittings:
        path.extend(arc.path)
    path.append(run.segments[-1].path[-1])
    path = list(map(Vector, path))
    verts, faces, phases = [], [], []
    length = 0
    n = 32
    for i, p in enumerate(path):
        if i:
            length += (p-path[i-1]).length
        tangent = (path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        radial = Vector((tangent.z,0,-tangent.x))
        for j in range(n):
            t = tau*j/n
            verts.append(p + radius*(cos(t)*radial + Vector((0,sin(t),0))))
            phases.append(length/(1.35*radius) + .42*cos(t))
            if i:
                a, b = i*n+j, i*n+(j+1)%n
                faces.append((a-n,b-n,b,a))
    faces.extend([tuple(reversed(range(n))), tuple(range(len(verts)-n,len(verts)))])
    data = bpy.data.meshes.new("Swept rebar")
    data.from_pydata(verts, [], faces)
    for f in data.polygons:
        f.use_smooth = len(f.vertices)==4
    data.attributes.new("rib_phase", "FLOAT", "POINT").data.foreach_set("value", phases)
    obj = bpy.data.objects.new("J anchor", data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def test_box_feet():
    feet = [obj for obj in bpy.context.scene.objects if obj.name.split('.')[0] == 'Foot']
    if len(feet) != 4:
        raise ValueError("Expected four Test Box feet")
    return feet


def stake_feet(*, oxidized, spread=False):
    """Seat a U stake across each foot in its own rotated local frame."""
    from mathutils import Matrix
    from textures import materials
    from textures.machined_steel import steel

    bar = rusted_rebar(curved=True)
    feet = test_box_feet()
    if spread:
        contact = materials.ground_oxidation(steel("s1"), feet)
        for obj in bpy.context.scene.objects:
            if obj.name.split('.')[0] in ("Web", "Sump", "Plate case"):
                obj.data.materials[0] = contact
    elif oxidized:
        contact = steel("s1")
        strength, low, high = materials.seam_layer(contact)
        low.default_value, high.default_value = .18, .66
        # Fade W2 toward the sump. Both feet mirror about local X.
        tree = strength.id_data
        nodes, links = tree.nodes, tree.links
        split = nodes.new("ShaderNodeSeparateXYZ")
        links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], split.inputs[0])
        fade = nodes.new("ShaderNodeMapRange")
        fade.interpolation_type = "SMOOTHSTEP"
        fade.inputs[1].default_value = .005
        fade.inputs[2].default_value = .125
        links.new(materials._abs(nodes, links, split.outputs["X"]), fade.inputs[0])
        links.new(fade.outputs[0], strength.links[0].to_socket)
    for foot in feet:
        # The outside strip clears the web. Both legs meet the soil.
        side = 1 if (foot.matrix_world.inverted() @ Vector((0,0,0))).x < 0 else -1
        stake = bent_bar(.061, .56, .214, 0, .10)
        stake.name = "Rebar staple"
        stake.data.materials.append(bar)
        stake.matrix_world = (foot.matrix_world @ Matrix.Translation((side*.18,-.28,-.077))
                              @ Matrix.Rotation(tau/4, 4, 'Z'))
        if oxidized:
            foot.data.materials[0] = contact
