"""Blender entry point for isolated color passes. Invoked by python -m doodads."""

import sys
from math import radians
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import rig
from doodads.examples import EXAMPLES
from doodads.mount import mount
from core.ironwork import Clay, Iron
from core.subjects import MINER


def render(part, folder, frames, clay=False):
    rig.clear_scene()
    scene = bpy.context.scene
    # A fully extended ram can leave the four-tile still frame. Preserve pixels per tile.
    tiles = 6 if part.name == 'Slider crank' and frames > 1 else 4
    if part is EXAMPLES.get('helve-saddle') and frames > 1:
        tiles = 5  # Allow for the overhead cam's full sweep.
    if part is EXAMPLES.get("gear-flat-ten") or part is EXAMPLES.get("gear-corner-ten"):
        tiles = 7
    rig.setup_render(scene, tiles)
    scene.eevee.taa_render_samples = 16
    rig.setup_world(scene)
    rig.setup_sun(scene, MINER)
    rig.setup_camera(scene, tiles, elevation_deg=rig.LEGACY_ELEVATION)
    machine = mount(part, Clay() if clay else Iron())
    machine.root.rotation_euler.z = radians(14)
    for i in range(frames):
        machine.pose(i / frames)
        rig.render_to(scene, folder / f"{i}.png")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    clay = "--clay" in args
    name, destination, count = [arg for arg in args if arg != "--clay"]
    render(EXAMPLES[name], Path(destination), int(count), clay=clay)
