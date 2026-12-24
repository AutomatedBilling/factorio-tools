"""Render one Spritemill subject or assemble a comparison from saved sprites."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image

import auger_animation
import preview
from check import check_bundle
from sprites import build_bundle, downsample
from subjects import SUBJECTS

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
PREVIEW = ROOT / ".preview"
BLENDER = Path(os.getenv("BLENDER_EXE", shutil.which("blender") or
                         r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe"))
MOD_ROOT = Path(os.getenv("SPRITEMILL_MOD", ROOT.parent.parent / "mods" / "spritemill-preview"))


def run_blender(key: str, folder: Path):
    if not BLENDER.is_file():
        raise FileNotFoundError(f"Blender not found: {BLENDER}. Set BLENDER_EXE to the executable.")
    # Blender can otherwise report success after a Python exception. Never read
    # a previous render's raw PNGs, even when the process exits successfully.
    subprocess.run([
        str(BLENDER), "--background", "--factory-startup", "--python-exit-code", "1",
        "--python", str(ROOT / "rig.py"), "--", "--out", str(folder), "--subject", key,
    ], check=True)


def publish(folder: Path, stem: str, destination: Path, mod: Path | None):
    destination.mkdir(parents=True, exist_ok=True)
    for suffix in (".png", "-shadow.png", "-icon.png", ".lua"):
        name = stem + suffix
        shutil.copy2(folder / name, destination / name)
    print("bundle", destination / stem)
    if mod is not None:
        install(destination, stem, mod)


def install(folder: Path, stem: str, mod: Path):
    if not (mod / "info.json").is_file():
        print(f"Preview mod not found at {mod}; skipped copy.")
        return
    graphics = mod / "graphics" / "entity" / stem
    icons = mod / "graphics" / "icons"
    graphics.mkdir(parents=True, exist_ok=True)
    icons.mkdir(parents=True, exist_ok=True)
    for name in (f"{stem}.png", f"{stem}-shadow.png"):
        shutil.copy2(folder / name, graphics / name)
    shutil.copy2(folder / f"{stem}-icon.png", icons / f"{stem}.png")
    shutil.copy2(folder / f"{stem}.lua", mod / f"{stem}.lua")
    if stem == "auger-drill":
        moving = mod / "graphics" / "entity" / auger_animation.STEM
        moving.mkdir(parents=True, exist_ok=True)
        for name in auger_animation.FILES:
            target = mod if name.endswith(".lua") else moving
            shutil.copy2(folder / name, target / name)
        shutil.copy2(ROOT / "preview_mod" / "auger-preview.lua", mod / "auger-preview.lua")
    print("copied into", mod)


def finish_animation(folder: Path, draft: bool):
    destination = PREVIEW / "drafts" if draft else OUTPUT
    auger_animation.build(folder)
    auger_animation.preview(folder, destination if draft else PREVIEW)
    if not draft:
        idle = auger_animation.IDLE
        check_bundle(OUTPUT, idle.stem, idle.profile)
    destination.mkdir(parents=True, exist_ok=True)
    for name in auger_animation.FILES:
        shutil.copy2(folder / name, destination / name)
    if not draft:
        # Install both states together, without re-rendering the approved idle.
        install(OUTPUT, idle.stem, MOD_ROOT)


def make(key: str, draft: bool = False):
    if key == "crawler":
        from crawler_export import export
        return export(BLENDER, draft)
    keys = preview.SHEETS[key][1] if key in preview.SHEETS else (key,)
    if any(SUBJECTS[k].draft_only for k in keys if k in SUBJECTS):
        draft = True
    destination = PREVIEW / "drafts" if draft else OUTPUT
    comparisons = destination if draft else PREVIEW
    if key in preview.SHEETS:
        preview.sheet(key, destination, comparisons)
        return

    with TemporaryDirectory(prefix="spritemill-") as temp:
        folder = Path(temp)
        run_blender(key, folder)
        if key == "auger-working":
            finish_animation(folder, draft)
            return
        if key == "swatches":
            with Image.open(folder / "material-swatches-raw.png") as raw:
                swatches = downsample(raw.convert("RGBA"))
            preview.save_preview(swatches.crop(swatches.getbbox()), comparisons / "material-swatches.png", 1)
            return

        subject = SUBJECTS[key]
        build_bundle(folder, subject)
        check_bundle(folder, subject.stem, subject.profile)
        preview.compare(key, folder, comparisons)
        publish(folder, subject.stem, destination, None if draft else MOD_ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("subject", choices=(*SUBJECTS, "crawler", "auger-working", "swatches", *preview.SHEETS))
    parser.add_argument("--draft", action="store_true",
                        help="use .preview/drafts/ only; never update output/ or the preview mod")
    if len(sys.argv) == 1:
        parser.print_help()
        return
    args = parser.parse_args()
    make(args.subject, args.draft)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        raise SystemExit(str(exc)) from exc
