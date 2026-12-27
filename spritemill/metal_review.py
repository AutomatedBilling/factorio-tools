"""Render with blender -b --factory-startup -P metal_review.py."""
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
import materials
import texture_dictionary as td

out = root / "docs" / "studies" / "cast-metal"
out.mkdir(exist_ok=True)
for key, response in (("a2", "original"), ("b1", "matte"), ("b2", "soft"), ("b3", "rubbed")):
    def build():
        return materials.cast_iron(sand_contrast=.35 if key == "a2" else .22,
                                   sand_response=response, grain_scale=86)
    td.render_hero_entry(out, key, build, "BLENDER_EEVEE_NEXT")

