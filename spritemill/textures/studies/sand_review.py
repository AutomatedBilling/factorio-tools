"""Refresh the stock test piece with blender -b --factory-startup -P textures/studies/sand_review.py."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core.paths import DOCS
from textures import materials
from textures import texture_dictionary as td

out = DOCS / "studies" / "sand-cast"
out.mkdir(exist_ok=True)
for key, contrast, fine in (("a0", 1, False), ("a1", .65, False),
                            ("a2", .35, False), ("a3", .35, True)):
    def build():
        return materials.cast_iron(sand_contrast=contrast, fine_grain=fine)
    td.render_hero_entry(out, key, build, "BLENDER_EEVEE_NEXT")
