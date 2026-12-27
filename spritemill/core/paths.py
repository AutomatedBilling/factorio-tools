"""Shared paths for system Python and Blender. No rendering dependencies."""
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output"
PREVIEW = ROOT / ".preview"
DOCS = ROOT / "docs"
BRIEFS = ROOT / "briefs"
EXAMPLES = ROOT / "examples"
TEXTURES = ROOT / "textures"
PREVIEW_MOD = ROOT / "preview_mod"
MODS = ROOT.parents[1] / "mods"
MOD_ROOT = Path(os.getenv("SPRITEMILL_MOD", MODS / "spritemill-preview"))
GAME = Path(os.getenv("FACTORIO_ROOT", r"C:\Program Files (x86)\Steam\steamapps\common\Factorio"))
BLENDER = Path(os.getenv("BLENDER_EXE", shutil.which("blender") or
                         r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe"))
