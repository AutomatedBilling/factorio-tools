"""Check saved bundles without Blender, a game install or a preview mod."""

from __future__ import annotations

import ast
from pathlib import Path

from PIL import Image

from buildings.miners import auger_animation
from core.sprites import LEGACY_PROJECTIONS, validate_resize, lua_text, opaque_bottom_screen, read_shifts
from core.subjects import SNAPSHOTS, STEEL, SUBJECTS


def load_rgba(path: Path, edge_threshold=0) -> Image.Image:
    with Image.open(path) as source:
        if source.format != "PNG" or source.mode != "RGBA":
            raise ValueError(f"{path.name}: expected RGBA PNG, got {source.mode} {source.format}")
        image = source.copy()
    alpha = image.getchannel("A")
    amin, amax = alpha.getextrema()
    if amin != 0:
        raise ValueError(f"{path.name}: background is not transparent")
    if amax < 200:
        raise ValueError(f"{path.name}: no solid pixels")
    left, top, right, bottom = alpha.point(lambda a: 255 if a > edge_threshold else 0).getbbox()
    if left == 0 or top == 0 or right == image.width or bottom == image.height:
        raise ValueError(f"{path.name}: outer edge is not transparent")
    return image


def check_color(path: Path):
    image = load_rgba(path)
    if min(image.size) < 16:
        raise ValueError(f"{path.name}: too small ({image.size})")
    return image


def check_shadow(path: Path):
    image = load_rgba(path, edge_threshold=8)
    colored = sum(1 for r, g, b, a in image.getdata() if a > 8 and max(r, g, b) > 12)
    if colored > 8:
        raise ValueError(f"{path.name}: shadow has {colored} non-black pixels")
    return image


def check_bundle(folder: Path, stem: str, profile):
    color = check_color(folder / f"{stem}.png")
    shadow = check_shadow(folder / f"{stem}-shadow.png")
    icon = check_color(folder / f"{stem}-icon.png")
    if icon.size != (64, 64):
        raise ValueError(f"{stem}: icon must be 64x64")
    path = folder / f"{stem}.lua"
    color_shift, shadow_shift = read_shifts(path)
    expected = lua_text(stem, color_shift, shadow_shift, color.size, shadow.size)
    if path.read_text(encoding="utf-8") != expected:
        raise ValueError(f"{path.name}: expected generated Lua matching the PNGs")
    bottom = opaque_bottom_screen(color, color_shift[1])
    if bottom != profile.bottom:
        raise ValueError(f"{stem}: bottom is {bottom}, expected {profile.bottom}")


def check_export_paths(root):
    """Catch direct Pillow resizes that skip the live frame check."""
    names = {"sprites.py", "make.py", "auger_animation.py", "helve_sizes.py", "watermill_review.py"}
    paths = {p for p in root.rglob("*.py")
             if not any(part.startswith(".") for part in p.relative_to(root).parts)
             and (p.name in names or p.name.endswith(("_export.py", "_install.py")))}
    for path in sorted(paths):
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        allowed = set()
        if path.name == "sprites.py":
            helper = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "resize_sprite")
            allowed.update(ast.walk(helper))
        for node in ast.walk(tree):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "resize" and node not in allowed):
                raise ValueError(f"{path.name}:{node.lineno}: use sprites.resize_sprite for aspect validation")


def main():
    check_export_paths(Path(__file__).resolve().parent)
    for name, (source, target) in LEGACY_PROJECTIONS.items():
        print(f"Legacy projection {name}: {validate_resize(source, target, legacy=name)}")

    folder = Path(__file__).resolve().parent / "output"
    saved = [subject for subject in SUBJECTS.values() if not subject.draft_only]
    for subject in saved:
        check_bundle(folder, subject.stem, subject.profile)
    for stem in SNAPSHOTS:
        check_bundle(folder, stem, STEEL)
    auger_animation.check(folder)
    print(f"Checked {len(saved)} saved subjects, {len(SNAPSHOTS)} snapshots and the working Auger cycle.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
