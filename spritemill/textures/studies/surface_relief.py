"""Tileable normal overlays. Generate in Blender with no external image dependencies."""
import bpy
import numpy as np

from textures import materials as m
from textures.machined_steel import steel

EFFECTS = ("diamond-tread", "hammered-dimples", "corrosion-pitting")
REVISION = {
    "fine-tread": ("diamond-tread", .30, 1.0),
    "fine-dimples": ("hammered-dimples", .50, 1.25),
    "fine-pitting": ("corrosion-pitting", .50, 1.25),
    **{key: ("corrosion-pitting", .50, 1.25) for key in
       ("light-pitted-rust", "heavy-pitted-rust", "light-muted-rust", "heavy-muted-rust")},
}
RUST = {
    "light-pitted-rust": (.6, "orange"),
    "heavy-pitted-rust": (1.7, "orange"),
    "light-muted-rust": (.6, "umber"),
    "heavy-muted-rust": (1.7, "umber"),
}
PALETTES = {
    "orange": ((0., (.26,.089,.023)), (.40, (.147,.041,.011)), (1., (.022,.009,.005))),
    "umber": ((0., (.14,.116,.093)), (.20, (.114,.081,.057)),
              (.45, (.102,.049,.025)), (1., (.019,.014,.012))),
}
SIZE = 768
SPAN = 2.4  # tiles per repeat


def heightfield(effect, coverage=1.0):
    """Heights in tile units. Wrap stamps at the map boundary."""
    rng = np.random.default_rng(426)
    if effect == "diamond-tread":
        y, x = np.mgrid[:SIZE, :SIZE] * (12 / SIZE)
        sign = 1 - 2 * ((np.floor(x) + np.floor(y)) % 2)
        u, v = x % 1 - .5, (y % 1 - .5) * sign
        d = (np.abs(u + v) / .83)**1.5 + (np.abs(u - v) / (.225 * coverage))**1.5
        return .026 * np.maximum(0, 1 - d)**1.25

    h = np.zeros((SIZE, SIZE))

    def dent(cx, cy, radius, pit):
        r = radius * SIZE / SPAN
        window = np.arange(-int(1.5*r)-2, int(1.5*r)+3)
        y, x = np.meshgrid(window / r, window / r, indexing="ij")
        angle = rng.uniform(0, np.pi * 2)
        u = x*np.cos(angle) + y*np.sin(angle)
        v = (y*np.cos(angle) - x*np.sin(angle)) * rng.uniform(.82, 1.25)
        d = np.hypot(u, v)
        if pit:
            d += .10*np.sin(7*u+angle)*np.cos(6*v) + .055*np.sin(14*v+5*u)
            depth = np.clip((1-d)*2.8, 0, 1) * (1-.24*d)
            stamp = -radius*rng.uniform(.45,.9)*depth
        else:
            stamp = -radius*rng.uniform(.21,.40)*np.maximum(0, 1-d*d)**1.35
        indices = np.ix_((int(cy)+window) % SIZE, (int(cx)+window) % SIZE)
        h[indices] = np.minimum(h[indices], stamp)

    if effect == "hammered-dimples":
        for _ in range(round(280*coverage)):
            dent(*rng.uniform(0, SIZE, 2), rng.uniform(.056,.139), False)
    elif effect == "corrosion-pitting":
        for _ in range(round(46*coverage)):
            center = rng.uniform(0, SIZE, 2)
            for i in range(rng.integers(9, 27)):
                xy = center + rng.normal(0, SIZE*.043, 2)
                dent(*xy, rng.uniform(.028,.061) if i < 3 else rng.uniform(.008,.029), True)
    else:
        raise ValueError(effect)
    return h


def oxidation(h, spread):
    """Keep pits dark. Vary stain width around connected groups of pits."""
    depth = np.clip(-h / .021, 0, 1)
    freq = np.fft.fftfreq(SIZE)
    radius2 = freq[:,None]**2 + freq[None,:]**2
    def blur(field, sigma):
        kernel = np.exp(-2*np.pi**2 * sigma**2 * radius2)
        return np.fft.ifft2(np.fft.fft2(field)*kernel).real
    grain = np.random.default_rng(708).standard_normal(h.shape)
    breakup = np.clip(1 + 2.2*blur(grain, 3) + .12*grain, .35, 1.7)
    stain = blur(depth, 6*spread) + .65*blur(depth, 17*spread)
    return np.clip(.75*depth + stain*breakup*spread, 0, 1)


def normal_map(effect, coverage, spread):
    h = heightfield(effect, coverage)
    rgba = np.ones((SIZE, SIZE, 4), dtype=np.float32)
    for channel, axis in enumerate((1, 0)):
        rgba[...,channel] = (np.roll(h,1,axis)-np.roll(h,-1,axis)) * SIZE/(2*SPAN)
    rgb = rgba[...,:3]
    rgb /= np.linalg.norm(rgb, axis=2, keepdims=True)
    rgb *= .5
    rgb += .5
    image = bpy.data.images.new(effect, SIZE, SIZE, float_buffer=True)
    if spread:
        image.alpha_mode = "CHANNEL_PACKED"
        rgba[...,3] = oxidation(h, spread)
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(rgba.ravel())
    image.update()
    return image


def apply_relief(tree, effect, *, scale=1., strength=1., coverage=1., spread=0., palette="orange"):
    """Layer projected slopes over an existing Principled normal in object space."""
    if min(scale, coverage) <= 0 or strength < 0:
        raise ValueError("Expected positive scale and coverage and nonnegative strength")
    n, links = tree.nodes, tree.links
    link = links.new
    shader = next(node for node in n if node.type == "BSDF_PRINCIPLED")
    socket = shader.inputs["Normal"]
    image = normal_map(effect, coverage, spread)
    coords = n.new("ShaderNodeTexCoord")
    def vector(op, a, b=None):
        node = n.new("ShaderNodeVectorMath")
        node.operation = op
        link(a, node.inputs[0])
        if b is not None:
            if isinstance(b, float):
                node.inputs["Scale"].default_value = b
            else:
                link(b, node.inputs[1])
        return node.outputs[0]
    xyz = n.new("ShaderNodeSeparateXYZ")
    link(vector("SCALE", coords.outputs["Object"], 1/(SPAN*scale)), xyz.inputs[0])
    normal = n.new("ShaderNodeSeparateXYZ")
    link(coords.outputs["Normal"], normal.inputs[0])
    slopes = None
    stain = 0
    for a,b,c in ("XYZ", "XZY", "YZX"):
        uv = m._plane_vector(n, links, xyz, a, b)
        sample = m._image_on(n, links, image, uv)
        decoded = n.new("ShaderNodeSeparateXYZ")
        link(m._decode_normal(n, links, sample.outputs["Color"]), decoded.inputs[0])
        delta = n.new("ShaderNodeCombineXYZ")
        for i, axis in enumerate((a,b)):
            link(m._math(n,links,"DIVIDE",decoded.outputs[i],decoded.outputs["Z"]),delta.inputs[axis])
        weight = m._math(n, links, "MULTIPLY", normal.outputs[c], normal.outputs[c])
        if spread:
            layer = m._math(n, links, "MULTIPLY", sample.outputs["Alpha"], weight)
            stain = m._math(n, links, "ADD", stain, layer)
        part = m._scale_vector(n, links, delta.outputs[0], weight)
        slopes = part if slopes is None else vector("ADD", slopes, part)
    world = n.new("ShaderNodeVectorTransform")
    world.vector_type = "VECTOR"
    world.convert_from, world.convert_to = "OBJECT", "WORLD"
    link(slopes, world.inputs[0])
    base = socket.links[0].from_socket if socket.is_linked else n.new("ShaderNodeNewGeometry").outputs["Normal"]
    combined = vector("ADD", base, vector("SCALE", world.outputs[0], float(strength)))
    link(vector("NORMALIZE", combined), socket)
    if spread:
        oxide = n.new("ShaderNodeValToRGB")
        ramp = oxide.color_ramp
        stops = PALETTES[palette]
        ramp.elements[0].color = (*stops[0][1], 1)
        ramp.elements[1].color = (*stops[-1][1], 1)
        for position, rgb in stops[1:-1]:
            ramp.elements.new(position).color = (*rgb, 1)
        link(stain, oxide.inputs[0])
        amount = m._math(n,links,"MULTIPLY",stain,3.8)
        amount.node.use_clamp = True
        for name, target in (("Base Color",oxide.outputs[0]),("Metallic",.05),("Roughness",.87)):
            socket = shader.inputs[name]
            mix = n.new("ShaderNodeMix")
            mix.data_type = "RGBA" if name == "Base Color" else "FLOAT"
            link(amount,mix.inputs["Factor"])
            link(socket.links[0].from_socket,mix.inputs["A"])
            if isinstance(target,float):
                mix.inputs["B"].default_value = target
            else:
                link(target,mix.inputs["B"])
            link(mix.outputs["Result"], socket)


def sample(effect):
    """Return one treated finish for the whole Material Test Box."""
    textured = steel("s1")
    group = next(node for node in textured.node_tree.nodes if node.type == "GROUP")
    pattern, scale, strength = REVISION.get(effect, (effect, 1., 1.))
    spread, palette = RUST.get(effect, (0., "orange"))
    apply_relief(group.node_tree, pattern, scale=scale, strength=strength, spread=spread, palette=palette)
    return textured
