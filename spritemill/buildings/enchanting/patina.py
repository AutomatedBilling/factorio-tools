"""Local weathering for the Mint's fixed stone and fasteners."""
from core import ironwork as iw
from textures import materials as m


def weather(mat, slab=False, fasteners=False):
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    pos = m._world_position(nodes)
    split = nodes.new("ShaderNodeSeparateXYZ")
    links.new(pos, split.inputs[0])
    x, y, z = split.outputs

    def op(code, a, b=None):
        return m._math(nodes, links, code, a, b)

    def noise(sx, sy, sz):
        scale = nodes.new("ShaderNodeVectorMath")
        scale.operation = "MULTIPLY"
        links.new(pos, scale.inputs[0])
        scale.inputs[1].default_value = (sx, sy, sz)
        tex = nodes.new("ShaderNodeTexNoise")
        links.new(scale.outputs[0], tex.inputs[0])
        tex.inputs["Scale"].default_value = 1
        tex.inputs["Detail"].default_value = 4
        return tex.outputs[0]

    def tint(mask, color):
        socket = bsdf.inputs["Base Color"]
        mix = nodes.new("ShaderNodeMixRGB")
        links.new(mask, mix.inputs[0])
        links.new(socket.links[0].from_socket, mix.inputs[1])
        mix.inputs[2].default_value = (*color, 1)
        links.new(mix.outputs[0], socket)

    grit = noise(46, 46, 46)
    if fasteners:
        # Stain the substrate directly. Mirror only the bolt centers, leaving
        # the noise in world space so each stain breaks up differently.
        ax = op("ABSOLUTE", x)
        def fade(cx, cy, cz, radius):
            d = nodes.new("ShaderNodeVectorMath")
            d.operation = "DISTANCE"
            point = nodes.new("ShaderNodeCombineXYZ")
            for i, coord in enumerate((ax, y, z)):
                links.new(coord, point.inputs[i])
            links.new(point.outputs[0], d.inputs[0])
            d.inputs[1].default_value = (cx, cy, cz)
            ramp = nodes.new("ShaderNodeMapRange")
            ramp.interpolation_type = "SMOOTHERSTEP"
            links.new(d.outputs["Value"], ramp.inputs[0])
            ramp.inputs[1].default_value = .025
            ramp.inputs[2].default_value = radius
            ramp.inputs[3].default_value = 1
            ramp.inputs[4].default_value = 0
            return ramp.outputs[0]

        mask = fade(.84,-1.36,.39,.19)
        mask = op("MAXIMUM", mask, fade(1.075,-1.2875,.765,.144))
        for row in (-.93,.19):
            for offset in (-.083,.083):
                mask = op("MAXIMUM", mask, fade(1.075,row+offset,.969,.125))
        mottling = op("MAXIMUM", 0, op("SUBTRACT",
            op("ADD", noise(15,15,15), grit), .45))
        tint(op("MULTIPLY", mask, mottling), (.172,.071,.026))
        return
    if not slab:
        tint(op("MULTIPLY", grit, .79), (.168,.071,.028))
        bsdf.inputs["Metallic"].default_value = .42
        return

    # Chebyshev distance to the rectangular rim. Darken the chamfers too.
    ax = op("ABSOLUTE", x)
    ay = op("ABSOLUTE", op("ADD", y, .37))
    rim = op("MAXIMUM", op("SUBTRACT", ax, 1.09), op("SUBTRACT", ay, .83))
    rim = op("MAXIMUM", rim, op("SUBTRACT", op("ADD", ax, ay), 1.79))
    edge = op("MAXIMUM", 0, op("ADD", op("MULTIPLY", rim, 4.4),
                              op("SUBTRACT", grit, .42)))
    tint(op("MULTIPLY", edge, noise(9,9,14)), (.052,.038,.024))

    # Long narrow trails below the lip, with heavier oxide below each keeper.
    wet = op("MAXIMUM", 0, op("SUBTRACT", noise(39,39,2.6), .43))
    fall = op("MINIMUM", 1, op("MAXIMUM", 0, op("MULTIPLY", op("SUBTRACT", .945, z), 20)))
    tint(op("MULTIPLY", op("MULTIPLY", wet, fall), 3.4), (.082,.049,.024))
    distance = op("ABSOLUTE", op("SUBTRACT", ax, 1.075))
    band = op("MAXIMUM", 0, op("SUBTRACT", 1, op("MULTIPLY", distance, 4.7)))
    contact = op("MINIMUM", op("ABSOLUTE", op("ADD", y, .93)),
                 op("ABSOLUTE", op("SUBTRACT", y, .19)))
    stain = op("MAXIMUM", 0, op("SUBTRACT", 1.55, op("MULTIPLY", contact, 5)))
    tint(op("MULTIPLY", band, op("MULTIPLY", op("ADD", stain, fall), op("MULTIPLY", grit, .64))),
         (.143,.084,.045))


def manifold(steel, rust, iron):
    # Return loop runs forward from two ports beneath the slab.
    for s in (-1,1):
        x = .325*s
        iw.rod("Return leg",(x,-.85,.322),(x,-1.382,.322),.067,steel)
        iw.cylinder("Elbow",(x,-1.38,.322),.091,.157,iron,iw.FRONT,8)
        iw.cylinder("Inspection plug",(x,-1.463,.322),.06,.036,steel,iw.FRONT,6)
        iw.cylinder("Oxide collar",(x,-1.273,.322),.087,.046,rust,iw.FRONT)
        iw.cylinder("Union",(.178*s,-1.38,.322),.089,.064,steel,iw.RIGHT,8)
        iw.rod("Riser",(x,-.86,.322),(x,-.86,.53),.067,iron)
    iw.rod("Crossover",(-.325,-1.38,.322),(.325,-1.38,.322),.062,steel)
    iw.cylinder("Center coupling",(0,-1.38,.322),.085,.157,rust,iw.RIGHT,10)
