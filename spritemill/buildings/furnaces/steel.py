"""Steel-furnace blockouts from briefs/buildings/steel-furnace.md.

Original silhouettes: ducts, drum, and crown. Drum studies: bands, jacket, and pipes.
Brick is the hot mass. Steel is the frame, the ducts, and the stack.
"""

from __future__ import annotations

import bpy

from buildings.furnaces.furnaces import add_cut_stone, add_cylinder, add_torus, flat_material, stone_material
from textures.materials import bare_steel, fired_brick, pipe_metal, rust, soot as soot_material, steel_plate


BRICK = (0.48, 0.25, 0.16)
BRICK_DARK = (0.30, 0.15, 0.10)
STEEL = (0.50, 0.51, 0.48)
STEEL_DARK = (0.24, 0.25, 0.24)


def steel_material(name, color, roughness=0.36):
    mat = flat_material(name, color, roughness=roughness)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Metallic"].default_value = 0.78
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.55
    return mat


def palette(prefix):
    brick = stone_material(f"{prefix}Brick", BRICK, seed=3)
    brick_dark = stone_material(f"{prefix}BrickDark", BRICK_DARK, seed=8)
    steel = steel_material(f"{prefix}Steel", STEEL)
    steel_dark = steel_material(f"{prefix}SteelDark", STEEL_DARK, roughness=0.44)
    soot = flat_material(f"{prefix}Soot", (0.035, 0.03, 0.028), roughness=0.95)
    glow = flat_material(
        f"{prefix}Glow",
        (0.55, 0.16, 0.04),
        roughness=0.4,
        emission=(1.0, 0.34, 0.05),
        emission_strength=2.4,
    )
    return brick, brick_dark, steel, steel_dark, soot, glow


def add_pipe(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    curve.resolution_u = 8
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for index, point in enumerate(points):
        spline.points[index].co = (point[0], point[1], point[2], 1.0)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def add_mouth(prefix, y, z, soot, glow, steel, width=0.42):
    add_cut_stone(f"{prefix}Throat", (width, 0.16, 0.28), (0.0, y + 0.08, z), 0.0, soot, bevel=0.01)
    add_cut_stone(f"{prefix}Fire", (width * 0.62, 0.05, 0.14), (0.0, y - 0.02, z - 0.03), 0.0, glow, bevel=0.006)
    add_cut_stone(f"{prefix}JambL", (0.08, 0.1, 0.4), (-width * 0.62, y - 0.02, z), 0.0, steel, bevel=0.01)
    add_cut_stone(f"{prefix}JambR", (0.08, 0.1, 0.4), (width * 0.62, y - 0.02, z), 0.0, steel, bevel=0.01)
    add_cut_stone(f"{prefix}Lintel", (width * 1.45, 0.1, 0.08), (0.0, y - 0.02, z + 0.2), 0.0, steel, bevel=0.01)
    add_cut_stone(f"{prefix}Sill", (width * 1.45, 0.12, 0.07), (0.0, y - 0.03, z - 0.18), 0.0, steel, bevel=0.01)
    data = bpy.data.lights.new("FireLight", "POINT")
    data.energy = 32.0
    data.color = (1.0, 0.42, 0.12)
    data.shadow_soft_size = 0.08
    lamp = bpy.data.objects.new("FireLight", data)
    lamp.location = (0.0, y, z)
    bpy.context.scene.collection.objects.link(lamp)


def add_stack(prefix, location, steel, soot, height=0.72, radius=0.15):
    x, y, z = location
    add_cylinder(f"{prefix}Stack", radius, height, (x, y, z + height / 2.0), (0.0, 0.0, 0.0), steel, vertices=16)
    add_cylinder(f"{prefix}Lip", radius + 0.03, 0.05, (x, y, z + height), (0.0, 0.0, 0.0), steel, vertices=16)
    add_cylinder(f"{prefix}Hole", radius * 0.55, 0.06, (x, y, z + height + 0.03), (0.0, 0.0, 0.0), soot, vertices=12)


def build_ducts():
    """Brick mass, ducts climbing one side, stack standing off center."""
    brick, brick_dark, steel, steel_dark, soot, glow = palette("Ducts")
    add_cut_stone("DuctsBase", (1.7, 1.55, 0.2), (0.0, 0.02, 0.1), 0.0, brick_dark, bevel=0.02)
    add_cut_stone("DuctsBody", (1.28, 1.22, 1.05), (-0.12, 0.04, 0.7), 0.0, brick, bevel=0.03)
    add_cut_stone("DuctsShoulder", (1.05, 1.0, 0.28), (-0.12, 0.06, 1.32), 0.0, brick_dark, bevel=0.024)
    add_cut_stone("DuctsBand", (1.36, 1.28, 0.08), (-0.12, 0.04, 0.95), 0.0, steel, bevel=0.01)
    add_mouth("Ducts", y=-0.62, z=0.4, soot=soot, glow=glow, steel=steel)
    add_pipe(
        "DuctsRise",
        [(-0.62, 0.15, 0.7), (-0.72, 0.15, 1.15), (-0.55, 0.22, 1.45), (-0.1, 0.28, 1.55)],
        0.07,
        steel,
    )
    add_pipe(
        "DuctsCross",
        [(-0.1, 0.28, 1.55), (0.22, 0.3, 1.62), (0.42, 0.26, 1.48)],
        0.065,
        steel_dark,
    )
    add_cut_stone("DuctsBracket", (0.08, 0.08, 0.16), (-0.7, 0.15, 0.95), 0.0, steel_dark, bevel=0.008)
    add_stack("Ducts", (0.42, 0.26, 1.15), steel, soot, height=0.7)


def build_drum():
    """Round brick drum held by steel bands, ducts leaving to a side stack."""
    brick, brick_dark, steel, steel_dark, soot, glow = palette("Drum")
    add_cylinder("DrumBase", 0.82, 0.18, (0.0, 0.04, 0.09), (0.0, 0.0, 0.0), brick_dark, vertices=24)
    add_cylinder("DrumBody", 0.68, 1.15, (0.0, 0.04, 0.74), (0.0, 0.0, 0.0), brick, vertices=28)
    add_torus("DrumBandLow", 0.7, 0.045, (0.0, 0.04, 0.42), (0.0, 0.0, 0.0), steel, major_segments=28, minor_segments=8)
    add_torus("DrumBandHigh", 0.7, 0.045, (0.0, 0.04, 1.05), (0.0, 0.0, 0.0), steel_dark, major_segments=28, minor_segments=8)
    add_cylinder("DrumCap", 0.5, 0.12, (0.0, 0.04, 1.36), (0.0, 0.0, 0.0), brick_dark, vertices=20)
    add_mouth("Drum", y=-0.66, z=0.42, soot=soot, glow=glow, steel=steel, width=0.36)
    add_pipe(
        "DrumDuct",
        [(0.55, 0.1, 1.05), (0.78, 0.16, 1.2), (0.72, 0.28, 1.48), (0.48, 0.32, 1.55)],
        0.065,
        steel,
    )
    add_stack("Drum", (0.48, 0.32, 1.2), steel, soot, height=0.62, radius=0.14)


def build_crown():
    """Low brick body. The stack and the crossing ducts make the top."""
    brick, brick_dark, steel, steel_dark, soot, glow = palette("Crown")
    add_cut_stone("CrownBase", (1.68, 1.52, 0.18), (0.0, 0.02, 0.09), 0.0, brick_dark, bevel=0.02)
    add_cut_stone("CrownBody", (1.4, 1.28, 0.85), (0.0, 0.04, 0.58), 0.0, brick, bevel=0.028)
    add_cut_stone("CrownBand", (1.48, 1.34, 0.08), (0.0, 0.04, 0.78), 0.0, steel, bevel=0.01)
    add_mouth("Crown", y=-0.64, z=0.36, soot=soot, glow=glow, steel=steel)
    add_cylinder("CrownNeck", 0.22, 0.2, (0.0, 0.1, 1.1), (0.0, 0.0, 0.0), steel_dark, vertices=14)
    add_pipe(
        "CrownLeft",
        [(-0.55, 0.05, 0.95), (-0.62, 0.12, 1.35), (-0.28, 0.18, 1.55), (0.05, 0.16, 1.48)],
        0.06,
        steel,
    )
    add_pipe(
        "CrownRight",
        [(0.55, 0.02, 0.95), (0.64, 0.1, 1.32), (0.32, 0.18, 1.58), (0.05, 0.16, 1.48)],
        0.06,
        steel_dark,
    )
    add_pipe(
        "CrownDrop",
        [(0.05, 0.16, 1.48), (0.28, 0.28, 1.42), (0.4, 0.3, 1.28)],
        0.055,
        steel,
    )
    add_stack("Crown", (0.4, 0.3, 1.05), steel, soot, height=0.78, radius=0.16)


def library_glow(prefix):
    return flat_material(
        f"{prefix}Glow",
        (0.55, 0.16, 0.04),
        roughness=0.4,
        emission=(1.0, 0.34, 0.05),
        emission_strength=2.4,
    )


def build_bands():
    """The drum they kept: fired brick, steel bands, one duct, a side stack."""
    brick = fired_brick("BandsBrick")
    plate = steel_plate("BandsPlate")
    pipe = pipe_metal("BandsPipe")
    rusted = rust("BandsRust")
    soot = soot_material("BandsSoot")
    glow = library_glow("Bands")
    add_cylinder("BandsBase", 0.84, 0.16, (0.0, 0.04, 0.08), (0.0, 0.0, 0.0), brick, vertices=28)
    add_cylinder("BandsBody", 0.66, 1.2, (0.0, 0.04, 0.74), (0.0, 0.0, 0.0), brick, vertices=32)
    add_torus("BandsLow", 0.68, 0.04, (0.0, 0.04, 0.4), (0.0, 0.0, 0.0), plate, major_segments=32, minor_segments=8)
    add_torus("BandsHigh", 0.68, 0.04, (0.0, 0.04, 1.08), (0.0, 0.0, 0.0), plate, major_segments=32, minor_segments=8)
    add_cylinder("BandsCap", 0.48, 0.1, (0.0, 0.04, 1.38), (0.0, 0.0, 0.0), rusted, vertices=20)
    add_mouth("Bands", y=-0.64, z=0.4, soot=soot, glow=glow, steel=bare_steel("BandsFrame"), width=0.34)
    add_pipe(
        "BandsDuct",
        [(0.52, 0.08, 1.1), (0.76, 0.14, 1.28), (0.68, 0.28, 1.52), (0.46, 0.32, 1.58)],
        0.06,
        pipe,
    )
    add_stack("Bands", (0.46, 0.32, 1.22), pipe, soot, height=0.64, radius=0.13)


def build_jacket():
    """Brick drum below, steel plate jacket above, rust at the joint."""
    brick = fired_brick("JacketBrick")
    plate = steel_plate("JacketPlate")
    pipe = pipe_metal("JacketPipe")
    rusted = rust("JacketRust")
    soot = soot_material("JacketSoot")
    glow = library_glow("Jacket")
    add_cylinder("JacketBase", 0.86, 0.16, (0.0, 0.04, 0.08), (0.0, 0.0, 0.0), brick, vertices=28)
    add_cylinder("JacketLower", 0.7, 0.7, (0.0, 0.04, 0.5), (0.0, 0.0, 0.0), brick, vertices=32)
    add_cylinder("JacketUpper", 0.66, 0.62, (0.0, 0.04, 1.12), (0.0, 0.0, 0.0), plate, vertices=32)
    add_torus("JacketRing", 0.7, 0.05, (0.0, 0.04, 0.84), (0.0, 0.0, 0.0), rusted, major_segments=32, minor_segments=8)
    add_mouth("Jacket", y=-0.68, z=0.4, soot=soot, glow=glow, steel=bare_steel("JacketFrame"), width=0.34)
    add_pipe(
        "JacketDuct",
        [(0.4, 0.2, 1.35), (0.55, 0.28, 1.5), (0.42, 0.34, 1.62)],
        0.055,
        pipe,
    )
    add_stack("Jacket", (0.28, 0.3, 1.4), pipe, soot, height=0.55, radius=0.13)


def build_pipes():
    """Squat drum with two pipes rising from the mouth sides into the stack."""
    brick = fired_brick("PipesBrick")
    plate = steel_plate("PipesPlate")
    pipe = pipe_metal("PipesPipe")
    rusted = rust("PipesRust")
    soot = soot_material("PipesSoot")
    glow = library_glow("Pipes")
    add_cylinder("PipesBase", 0.9, 0.18, (0.0, 0.02, 0.09), (0.0, 0.0, 0.0), brick, vertices=28)
    add_cylinder("PipesBody", 0.74, 0.85, (0.0, 0.02, 0.58), (0.0, 0.0, 0.0), brick, vertices=32)
    add_torus("PipesBand", 0.76, 0.045, (0.0, 0.02, 0.7), (0.0, 0.0, 0.0), plate, major_segments=32, minor_segments=8)
    add_cylinder("PipesCap", 0.56, 0.1, (0.0, 0.02, 1.04), (0.0, 0.0, 0.0), rusted, vertices=20)
    add_mouth("Pipes", y=-0.72, z=0.38, soot=soot, glow=glow, steel=bare_steel("PipesFrame"), width=0.36)
    add_pipe(
        "PipesLeft",
        [(-0.42, -0.35, 0.55), (-0.7, -0.1, 0.85), (-0.55, 0.2, 1.15), (-0.2, 0.28, 1.28)],
        0.055,
        pipe,
    )
    add_pipe(
        "PipesRight",
        [(0.42, -0.35, 0.55), (0.7, -0.05, 0.9), (0.5, 0.22, 1.18), (0.22, 0.28, 1.28)],
        0.055,
        pipe,
    )
    add_stack("Pipes", (0.0, 0.28, 1.08), pipe, soot, height=0.7, radius=0.14)


BUILDERS = {
    "ducts": build_ducts,
    "drum": build_drum,
    "crown": build_crown,
    "bands": build_bands,
    "jacket": build_jacket,
    "pipes": build_pipes,
}
