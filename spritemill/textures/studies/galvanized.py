"""Procedural zinc coating studies. Spatial frequencies are per tile."""
from textures import materials as m


# crystal frequency, contrast, roughness, metallic, sky
STUDIES = {
    "shiny-galvanized": (36, .085, .285, .79, .21),
    "spangled-galvanized": (16, .74, .43, .72, .095),
    "mottled-galvanized": (26, .16, .37, .73, .11),
}


def zinc(key):
    scale, contrast, rough, metallic, sky = STUDIES[key]
    mat, nodes, links, bs = m._nodes(key)
    pos = nodes.new("ShaderNodeTexCoord").outputs["Object"]
    link = links.new

    def op(code, a, b):
        return m._math(nodes, links, code, a, b)

    def noise(size):
        tex = nodes.new("ShaderNodeTexNoise")
        link(pos, tex.inputs["Vector"])
        tex.inputs["Scale"].default_value = size
        tex.inputs["Detail"].default_value = 4
        return tex

    def mix(factor, lo, hi):
        node = nodes.new("ShaderNodeMixRGB")
        link(factor, node.inputs[0])
        for i, color in enumerate((lo, hi), 1):
            if isinstance(color, tuple):
                node.inputs[i].default_value = (*color, 1)
            else:
                link(color, node.inputs[i])
        return node.outputs[0]

    # Slightly irregular boundaries, with finer flecks inside each grain.
    warp = noise(scale * 1.3)
    distorted = nodes.new("ShaderNodeVectorMath")
    distorted.operation = "MULTIPLY_ADD"
    link(warp.outputs["Color"], distorted.inputs[0])
    distorted.inputs[1].default_value = (.92 / scale,) * 3
    link(pos, distorted.inputs[2])
    crystals = nodes.new("ShaderNodeTexVoronoi")
    crystals.label = "Zinc spangle"
    crystals.inputs["Scale"].default_value = scale
    link(distorted.outputs[0], crystals.inputs["Vector"])
    channels = nodes.new("ShaderNodeSeparateXYZ")
    link(crystals.outputs["Color"], channels.inputs[0])
    grain = op("SUBTRACT", channels.outputs["X"], .5)
    fine = noise(115).outputs["Fac"]
    tone = op("ADD", .5, op("MULTIPLY", grain, contrast))
    tone = op("ADD", tone, op("MULTIPLY", op("SUBTRACT", warp.outputs["Fac"], .5), .5 * contrast))
    color = mix(tone, (.10,.135,.17), (.47,.51,.55))
    sheen = op("SUBTRACT", rough, op("MULTIPLY", grain, .22 * contrast))
    if key == "mottled-galvanized":
        # Mixed bright and dull zinc, with ragged boundaries and intact shiny areas.
        field = op("ADD", noise(4.6).outputs["Fac"], op("MULTIPLY", fine, .29))
        dull = nodes.new("ShaderNodeMapRange")
        dull.interpolation_type = "SMOOTHSTEP"
        link(field, dull.inputs[0])
        dull.inputs[1].default_value = .62
        dull.inputs[2].default_value = .71
        coat = dull.outputs[0]
        gray = mix(fine, (.058,.069,.084), (.148,.161,.178))
        color = mix(coat, color, gray)
        sheen = op("ADD", sheen, op("MULTIPLY", coat, .29))
        link(op("SUBTRACT", metallic, op("MULTIPLY", coat, .31)), bs.inputs["Metallic"])
    else:
        bs.inputs["Metallic"].default_value = metallic
    ao = nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = .125
    link(m._multiply_ao(nodes, links, color, ao.outputs["AO"], .65), bs.inputs["Base Color"])
    link(sheen, bs.inputs["Roughness"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .16
    bump.inputs["Distance"].default_value = .004
    if key == "shiny-galvanized":
        # Low, rolling zinc ripples break up broad specular highlights.
        bump.inputs["Strength"].default_value = .42
        bump.inputs["Distance"].default_value = .026
        link(op("ADD", noise(6).outputs["Fac"], op("MULTIPLY", fine, .035)), bump.inputs["Height"])
    else:
        link(fine, bump.inputs["Height"])
    link(bump.outputs[0], bs.inputs["Normal"])
    m._sky_metal(nodes, links, bs, sky)
    return mat
