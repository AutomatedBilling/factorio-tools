"""Run with Blender -b --factory-startup -P textures/studies/flex_review.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from textures import texture_dictionary as td
from core.paths import DOCS

# Linear albedo, roughness, grain frequency, relief distance in tiles
RECIPES = {
    "L1": ((.081, .029, .012), .46, 68, .002),
    "L2": ((.062, .019, .008), .55, 29, .004),
    "L3": ((.074, .021, .009), .34, 16, .0018),
    "R1": ((.009, .010, .011), .54, 115, .0006),
    "R2": ((.013, .014, .015), .63, 62, .0024),
    "R3": ((.006, .007, .008), .385, 80, .00035),
}


def finish(key, *, revision=1):
    if revision != 1 and (key, revision) != ("L2", 2):
        raise ValueError((key, revision))
    strength = .5 if revision == 2 else 1.0
    rgb, rough, scale, depth = RECIPES[key]
    mat, nodes, links, shader = td.new_mat(f"{key}-v{revision}")
    coords = nodes.new("ShaderNodeTexCoord").outputs["Object"]

    def noise(freq, distortion=0):
        node = nodes.new("ShaderNodeTexNoise")
        node.inputs["Scale"].default_value = freq
        node.inputs["Detail"].default_value = 3
        node.inputs["Distortion"].default_value = distortion
        links.new(coords, node.inputs["Vector"])
        return node.outputs["Fac"]

    hide = key.startswith("L")
    cloud = noise(5 if hide else 12)
    variation = .52 if hide else .13
    color_noise = noise(5 / 1.8) if revision == 2 else cloud
    tint = td.color_ramp(nodes, links, color_noise, [
        (p, tuple(c * gain for c in rgb))
        for p, gain in ((.22, 1-variation), (.78, 1+variation))])
    links.new(tint.outputs[0], shader.inputs["Base Color"])
    spread = .10 if hide else .045
    gloss = td.color_ramp(nodes, links, cloud,
                          [(.25, (rough+spread,)*3), (.75, (rough-spread,)*3)])
    links.new(gloss.outputs[0], shader.inputs["Roughness"])
    grain = noise(scale, .32 if hide else 0)
    if hide:
        cells = nodes.new("ShaderNodeTexVoronoi")
        cells.feature = "DISTANCE_TO_EDGE"
        cells.inputs["Scale"].default_value = scale
        warp = nodes.new("ShaderNodeVectorMath")
        warp.operation = "SCALE"
        warp.inputs["Scale"].default_value = .48 / scale
        links.new(grain.node.outputs["Color"], warp.inputs[0])
        add = nodes.new("ShaderNodeVectorMath")
        links.new(coords, add.inputs[0])
        links.new(warp.outputs[0], add.inputs[1])
        links.new(add.outputs[0], cells.inputs["Vector"])
        ridge = td.color_ramp(nodes, links, cells.outputs[0],
                              [(0, (0,)*3), (.075, (.65,)*3), (.30, (1,)*3)])
        fine = td.bump_from(nodes, links, noise(125), .32 * strength, .0017, shader)
        relief = td.bump_from(nodes, links, ridge.outputs[0], .42 * strength, depth, shader)
        links.new(fine.outputs[0], relief.inputs["Normal"])
    else:
        if key == "R2":
            grain = td.color_ramp(nodes, links, grain,
                                  [(.34, (0,)*3), (.57, (1,)*3)]).outputs[0]
        td.bump_from(nodes, links, grain, .52, depth, shader)
    return mat


if __name__ == "__main__":
    out = DOCS / "studies" / "flex-v1"
    out.mkdir(parents=True, exist_ok=True)
    for key in RECIPES:
        td.render_hero_entry(out, key, lambda: finish(key), "BLENDER_EEVEE_NEXT")
