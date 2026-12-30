"""Render gems on the icosphere assembly and other finishes on B2."""
import csv
from time import perf_counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from textures import materials
from textures import gems
from textures.studies import gem_review
from textures.studies import surface_relief
from textures.studies import rebar
from textures.studies.reference_gearbox import render_sample, out
from textures.machined_steel import steel
from textures.weathered_steel import weathered
from textures.studies.flex_review import finish

def wear_nodes(radius):
    """Use the approved iron and polish with a Cycles edge mask fitted to B2."""
    metal = materials.polished_edge_wear()
    nodes, links = metal.node_tree.nodes, metal.node_tree.links
    surface = next(n for n in nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    blend = surface.inputs["Surface"].links[0].from_node
    bevel = nodes.new("ShaderNodeBevel")
    bevel.samples = 16
    bevel.inputs["Radius"].default_value = radius
    geometry = nodes.new("ShaderNodeNewGeometry")
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    links.new(bevel.outputs["Normal"], dot.inputs[0])
    links.new(geometry.outputs["Normal"], dot.inputs[1])
    return metal, blend, dot


def gearbox_wear():
    metal, blend, dot = wear_nodes(.066)
    nodes, links = metal.node_tree.nodes, metal.node_tree.links
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 24
    links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], noise.inputs["Vector"])
    def op(kind, a, b):
        return materials._math(nodes, links, kind, a, b)
    edge = op("MULTIPLY", op("SUBTRACT", 1, dot.outputs["Value"]), 26)
    breakup = op("MULTIPLY", op("SUBTRACT", noise.outputs["Fac"], .5), 5)
    strength = op("MAXIMUM", .08, op("ADD", 1, breakup))
    links.new(op("SUBTRACT", op("MULTIPLY", edge, strength), .12), blend.inputs[0])
    return metal


def broad_wear():
    """B2 study. Separate contact patches from the cast housing's edge wear."""
    import bpy
    groups = {
        "Hex head": 1, "Key nut": 1, "Toothed rim": 2,
        "Raised lip": 3, "Boss": 3, "Spoke": 3, "Axle": 3,
        "Seal": 4, "Bearing flange": 4, "Output": 4, "Key": 4, "Web": 4,
    }
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.pass_index = groups.get(obj.name.split(".")[0], 0)
    metal, blend, dot = wear_nodes(.17)
    nodes, links = metal.node_tree.nodes, metal.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord")
    index = nodes.new("ShaderNodeObjectInfo").outputs["Object Index"]

    def op(kind, a, b):
        return materials._math(nodes, links, kind, a, b)

    def patch(scale, strength):
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 4
        links.new(geometry.outputs["Position"], noise.inputs["Vector"])
        return op("MULTIPLY", op("SUBTRACT", noise.outputs["Fac"], .5), strength)

    geometry = nodes.new("ShaderNodeNewGeometry")
    mottling = op("ADD", patch(3.6, 6), patch(34, 2.6))
    roll = op("SUBTRACT", 1, dot.outputs["Value"])
    edge = op("MINIMUM", 1.6, op("MULTIPLY", roll, 24))
    local = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coords.outputs["Object"], local.inputs[0])
    head = op("MULTIPLY", op("SUBTRACT", local.outputs["Z"], .012), 65)
    length = nodes.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    links.new(coords.outputs["Object"], length.inputs[0])
    contact = op("MULTIPLY", op("SUBTRACT", length.outputs["Value"], .36), 14)
    masks = [
        op("ADD", edge, op("ADD", -.65, op("MULTIPLY", mottling, op("MINIMUM", 1, op("MULTIPLY", edge, 2))))),
        op("ADD", head, patch(13, 4)),
        op("ADD", contact, mottling),
        op("ADD", -.72, mottling),
        op("ADD", op("MULTIPLY", edge, .66), op("ADD", -.4, mottling)),
    ]
    mask = 0
    for group, value in enumerate(masks):
        selected = op("COMPARE", index, group)
        selected.node.inputs[2].default_value = .1
        mask = op("ADD", mask, op("MULTIPLY", selected, value))
    links.new(mask, blend.inputs[0])
    return metal


builders = {
    **{key: lambda key=key: gems.gem_material(key) for key in gems.GEMS},
    **materials.BUILDERS,
    "polished-edge-wear": broad_wear,

    "leather-l1": lambda: finish("L1"),
    "leather-l2": lambda: finish("L2", revision=2),
    "leather-l3": lambda: finish("L3"),
    "rubber-r1": lambda: finish("R1"),
    "rubber-r2": lambda: finish("R2"),
    "rubber-r3": lambda: finish("R3"),
    "sand-a1": lambda: materials.cast_iron(sand_contrast=.65),
    "sand-a2": lambda: materials.cast_iron(sand_contrast=.35),
    "sand-a3": lambda: materials.cast_iron(sand_contrast=.35, fine_grain=True),
    "metal-b1": lambda: materials.cast_iron(sand_contrast=.22, sand_response="matte"),
    "metal-b2": lambda: materials.cast_iron(sand_contrast=.22, sand_response="soft"),
    "metal-b3": lambda: materials.cast_iron(sand_contrast=.22, sand_response="rubbed"),
    "cast-sand": lambda: materials.cast_iron("sand"),
    "cast-oxide": lambda: materials.cast_iron("oxide"),
    "cast-oil": lambda: materials.cast_iron("oil"),
    "ground-steel": lambda: steel("s1"),
    "ground-oxidation": lambda: materials.ground_oxidation(steel("s1"), rebar.test_box_feet()),
    "turned-steel": lambda: steel("s2"),
    "mill-scale": lambda: weathered("w1"),
    "seam-oxidation": lambda: weathered("w2"),

}


def wire_sample():
    # The stationary mesh is its own undeformed rest pose.
    import bpy
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            rest = obj.data.attributes.new("wire_rest", "FLOAT_VECTOR", "POINT")
            for vertex in obj.data.vertices:
                rest.data[vertex.index].vector = vertex.co
    return materials.honed_wire()


builders["honed-wire"] = wire_sample
for effect in ("fine-tread", "fine-dimples", "heavy-muted-rust"):
    builders[effect] = lambda key=effect: surface_relief.sample(key)
builders["rusted-rebar"] = rebar.rusted_rebar
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
review = "--review" in args
keys = [arg for arg in args if arg != "--review"]
if review and (not 1 <= len(keys) <= 4 or len(set(keys)) != len(keys) or "--approved" in keys):
    raise SystemExit("Review one to four distinct finish IDs")
if review:
    for study in ("staked-steel", "staked-oxidized", "staked-spread"):
        builders[study] = builders["ground-steel"]
    builders["rebar-hooks"] = lambda: rebar.rusted_rebar(curved=True)
    for effect in (*surface_relief.EFFECTS, *surface_relief.REVISION):
        builders[effect] = lambda key=effect: surface_relief.sample(key)
    builders.update({"wear-v1": gearbox_wear, "wear-v2": broad_wear})
    builders["rain-local-v1"] = lambda: weathered("w3", world_runoff=False)
if keys == ["--approved"]:
    with (HERE / "catalog.csv").open(encoding="utf-8-sig", newline="") as f:
        keys = [row["id"] for row in csv.DictReader(f) if row["status"] == "Approved"]
elif not keys:
    keys = list(builders)
if set(keys) - builders.keys():
    raise SystemExit(f"Missing builders: {set(keys) - builders.keys()}")
for key in keys:
    if key in gems.GEMS and not review:
        gem_review.render_one(key, builders[key], output_dir=HERE / "renders")
        continue
    folder = out if review else HERE / "renders"
    assembly = gem_review.build_icosphere_assembly if key in gems.GEMS else None
    if key == "rebar-hooks":
        assembly = rebar.hooks
    started = perf_counter()
    stake_feet = None
    if key.startswith("staked-"):
        from functools import partial
        stake_feet = partial(rebar.stake_feet, oxidized=key != "staked-steel",
                             spread=key == "staked-spread")
    render_sample(key, folder / f"{key}.png", builders[key], catalog=not review,
                  assembly=assembly, stake_feet=stake_feet)
    print(f"Sample {key}: {perf_counter() - started:.2f}s", flush=True)
