"""Pressure study, Blender -b --factory-startup -P doodads/pressure_study.py."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from doodads.plain_bellows import KINDS, render

if __name__ == "__main__":
    for kind in KINDS:
        render(kind)
