"""Render bronze finishes on the standard comparison assembly.

blender.exe -b --factory-startup --python-exit-code 1 -P textures/studies/bronze_review.py
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from textures import materials
from textures import texture_dictionary as td

OUT = ROOT / ".preview" / "bronze"
KEYS = ("bronze-fresh", "bronze-weathered", "bronze-patina")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else KEYS
    for key in wanted:
        td.render_hero_entry(OUT, key, lambda key=key: materials.bronze(key), "BLENDER_EEVEE_NEXT")
        print("wrote", OUT / f"{key}.png")


if __name__ == "__main__":
    main()
