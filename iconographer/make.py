"""Render every study icon and print how close it sits to the base game.

    py -3 make.py
"""

from engine import render_mesh, save_icon, score
from originals import (
    GLASS,
    GLASS_CAMERA,
    glass_mesh,
    render_bind,
    render_sand,
    render_ward,
)
from saw_blade import render as render_saw
from studies import (
    BRICK,
    BRICK_CAMERA,
    PLASTIC,
    PLASTIC_CAMERA,
    STONE,
    STONE_CAMERA,
    SULFUR,
    SULFUR_CAMERA,
    brick_mesh,
    plastic_mesh,
    stone_mesh,
    sulfur_mesh,
)
from runes import jobs as rune_jobs
from variants import jobs as variant_jobs
from subjects import (
    CABLE_CAMERA,
    CABLE,
    COPPER,
    COPPER_PLATE_CAMERA,
    GEAR,
    GEAR_CAMERA,
    IRON,
    PLATE_CAMERA,
    cable_mesh,
    gear_mesh,
    plate_mesh,
)


def main():
    jobs = [
        ("saw-blade.png", render_saw(), None),
        ("iron-plate.png", render_mesh(plate_mesh(), PLATE_CAMERA, IRON), "iron-plate.png"),
        ("copper-plate.png", render_mesh(plate_mesh(), COPPER_PLATE_CAMERA, COPPER), "copper-plate.png"),
        ("copper-cable.png", render_mesh(cable_mesh(), CABLE_CAMERA, CABLE), "copper-cable.png"),
        ("iron-gear-wheel.png", render_mesh(gear_mesh(), GEAR_CAMERA, GEAR), "iron-gear-wheel.png"),
        ("stone-brick.png", render_mesh(brick_mesh(), BRICK_CAMERA, BRICK), "stone-brick.png"),
        ("plastic-bar.png", render_mesh(plastic_mesh(), PLASTIC_CAMERA, PLASTIC), "plastic-bar.png"),
        ("stone.png", render_mesh(stone_mesh(), STONE_CAMERA, STONE), "stone.png"),
        ("sulfur.png", render_mesh(sulfur_mesh(), SULFUR_CAMERA, SULFUR), "sulfur.png"),
        ("sand.png", render_sand(), None),
        ("glass.png", render_mesh(glass_mesh(), GLASS_CAMERA, GLASS), None),
        ("rune-ward.png", render_ward(), None),
        ("rune-bind.png", render_bind(), None),
    ]
    jobs.extend(variant_jobs())
    jobs.extend(rune_jobs())
    for filename, icon, reference_name in jobs:
        try:
            path = save_icon(icon, filename)
        except SystemExit as rejected:
            print(f"{filename}: rejected ({rejected})")
            continue
        if reference_name is None:
            print(f"{path.name}: original, no base-game counterpart")
        else:
            print(f"{path.name}: {score(icon, reference_name)}")


if __name__ == "__main__":
    main()
