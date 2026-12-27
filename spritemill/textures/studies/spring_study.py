"""Render seam oxidation trials. blender -b --factory-startup -P textures/studies/spring_study.py"""
import sys
from pathlib import Path
from math import radians

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core.paths import DOCS
from core import rig
from doodads.piston import piston
from doodads.mount import mount
from core.ironwork import Iron
from core.subjects import MINER


def review():
    out = DOCS / "studies" / "spring-oxidation"
    out.mkdir(exist_ok=True)
    rig.clear_scene()
    s = bpy.context.scene
    rig.setup_render(s,4)
    rig.setup_world(s)
    rig.setup_sun(s, MINER)
    rig.setup_camera(s,4, elevation_deg=rig.LEGACY_ELEVATION)
    s.eevee.taa_render_samples = 24
    palette = Iron()
    machine = mount(piston(), palette)
    machine.root.rotation_euler.z = radians(14)
    machine.pose(.28)
    _, _, knobs = palette.seam_finishes
    for key, amount, low, high in (("clean",0,.28,.86), ("light",.55,.28,.86),
                                   ("medium",1,.28,.86), ("heavy",1,.16,.67)):
        for strength, start, stop in knobs:
            strength.default_value = amount
            start.default_value = low
            stop.default_value = high
        for size,suffix in ((960,""),(256,"-hd")):
            s.render.resolution_x = s.render.resolution_y = size
            rig.render_to(s,out/(key+suffix+".png"))


if __name__ == "__main__":
    review()
