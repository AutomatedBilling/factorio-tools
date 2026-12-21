"""Refuse a sprite that Factorio cannot use."""

from __future__ import annotations

from pathlib import Path

from PIL import Image


def load_rgba(path: Path) -> Image.Image:
    image = Image.open(path)
    if image.mode != "RGBA":
        image = image.convert("RGBA")
    return image


def alpha_stats(image: Image.Image):
    extrema = image.getextrema()
    alpha = extrema[3]
    return alpha


def check_color(path: Path):
    image = load_rgba(path)
    width, height = image.size
    if width < 16 or height < 16:
        raise SystemExit(f"{path.name}: too small ({width}x{height})")
    amin, amax = alpha_stats(image)
    if amin != 0:
        raise SystemExit(f"{path.name}: background is not transparent")
    if amax < 200:
        raise SystemExit(f"{path.name}: no solid body")
    pixels = image.load()
    edge = []
    for x in range(width):
        edge.append(pixels[x, 0][3])
        edge.append(pixels[x, height - 1][3])
    for y in range(height):
        edge.append(pixels[0, y][3])
        edge.append(pixels[width - 1, y][3])
    if max(edge) != 0:
        raise SystemExit(f"{path.name}: outer edge is not fully transparent")
    return image


def check_shadow(path: Path):
    image = load_rgba(path)
    amin, amax = alpha_stats(image)
    if amin != 0:
        raise SystemExit(f"{path.name}: shadow background is not transparent")
    if amax < 20:
        raise SystemExit(f"{path.name}: shadow is empty")
    pixels = image.load()
    width, height = image.size
    colored = 0
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a > 8 and (r > 12 or g > 12 or b > 12):
                colored += 1
    if colored > 8:
        raise SystemExit(f"{path.name}: shadow has {colored} non-black pixels")
    pixels = image.load()
    width, height = image.size
    edge = []
    for x in range(width):
        edge.append(pixels[x, 0][3])
        edge.append(pixels[x, height - 1][3])
    for y in range(height):
        edge.append(pixels[0, y][3])
        edge.append(pixels[width - 1, y][3])
    if max(edge) > 8:
        raise SystemExit(f"{path.name}: shadow outer edge is not transparent")
    return image
