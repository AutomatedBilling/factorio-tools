"""Convert a matched pair of Blender passes to a single-frame Factorio bundle."""

from __future__ import annotations

import re
import warnings
from pathlib import Path

from PIL import Image

from core.subjects import FINAL_PX_PER_TILE, RENDER_PX_PER_TILE, Subject


# Only the exact historic transformations are reproducible exceptions.
LEGACY_PROJECTIONS = {
    "W1 still": ((768, 768), (384, 512)),
    "W1 motion": ((576, 576), (384, 512)),
    "Helve idle": ((480, 480), (192, 272)),
    "Helve motion": ((384, 384), (192, 272)),
}


def validate_resize(source, target, *, legacy=None):
    """Check the sampled rectangle before padding, cropping or atlas packing."""
    if any(type(n) is not int or n <= 0 for n in (*source, *target)):
        raise ValueError(f"Invalid sprite dimensions: {source} -> {target}")
    sx, sy = (out / raw for raw, out in zip(source, target))
    deviation = abs(sy / sx - 1)
    report = (f"{source} -> {target}: X {sx:.3%}, Y {sy:.3%}, "
              f"aspect deviation {deviation:.3%}")
    if legacy is not None:
        if LEGACY_PROJECTIONS.get(legacy) != (source, target):
            raise ValueError(f"Unexpected projection for {legacy}: {report}")
    elif deviation > .01 + 1e-12:
        raise ValueError(f"Nonuniform sprite resize: {report}. Scale uniformly and pad the canvas.")
    return report


def resize_sprite(image, size, *, legacy=None, resample=Image.Resampling.LANCZOS):
    report = validate_resize(image.size, size, legacy=legacy)
    if legacy is not None:
        warnings.warn(f"Legacy projection {legacy}: {report}", stacklevel=2)
    return image.resize(size, resample)


def downsample(image: Image.Image) -> Image.Image:
    scale = FINAL_PX_PER_TILE / RENDER_PX_PER_TILE
    size = tuple(max(1, round(n * scale)) for n in image.size)
    return resize_sprite(image, size)


def opaque_bbox(image, threshold=8):
    mask = image.getchannel("A").point(lambda a: 255 if a >= threshold else 0)
    bbox = mask.getbbox()
    if bbox is None:
        raise ValueError("empty sprite or shadow")
    return bbox


def crop_and_shift(image, threshold, pad=4):
    """Keep the tile center fixed when cropping the two passes independently."""
    x0, y0, x1, y1 = opaque_bbox(image, threshold)
    left, top = max(0, x0 - pad), max(0, y0 - pad)
    right, bottom = min(image.width, x1 + pad), min(image.height, y1 + pad)
    # Camera origin is the canvas center. util.by_pixel uses screen pixels
    # (two PNG pixels per screen pixel at scale 0.5), Y positive down.
    dx = (left + right - image.width) / 4
    dy = (top + bottom - image.height) / 4
    return image.crop((left, top, right, bottom)), (dx, dy)


def opaque_bottom_screen(image, shift_y):
    last_row = opaque_bbox(image, threshold=16)[3] - 1
    return shift_y + (last_row + 0.5 - image.height / 2) * 0.5


def finish_color(image, *, screen_grain=False):
    """Keep contrast and edge shading. Opt into screen grain only to reproduce legacy art."""
    curve = [max(0, min(255, round(((v / 255 - 0.5) * 1.06 + 0.5) * 255))) for v in range(256)]
    pixels = image.load()
    out = image.copy()
    dest = out.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = pixels[x, y]
            if a < 8:
                continue
            offset = ((((x * 17 + y * 31) ^ (x * y * 13)) & 15) - 7) if screen_grain else 0
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < image.width and 0 <= ny < image.height) or pixels[nx, ny][3] < 8:
                    offset -= 8
                    break
            rgb = tuple(max(0, min(255, curve[v] + offset)) for v in (r, g, b))
            dest[x, y] = (*rgb, a)
    return out


def shadow_to_black(shadow, color):
    """Subtract the model and measure darkness relative to the lit catcher."""
    if shadow.size != color.size:
        raise ValueError("color and shadow passes have different sizes")
    shadow_px, color_px = shadow.load(), color.load()
    width, height = shadow.size
    samples = sorted(
        sum(shadow_px[x, y][:3]) / 3
        for x in (2, width - 3, width // 2)
        for y in (2, height - 3)
    )
    ground = samples[len(samples) // 2]
    core = ground * 0.18
    out = Image.new("RGBA", shadow.size)
    dest = out.load()
    for y in range(height):
        for x in range(width):
            if color_px[x, y][3] > 24:
                continue
            r, g, b, a = shadow_px[x, y]
            darkness = ground - (r + g + b) / 3
            if a < 6 or darkness < 14:
                continue
            strength = 255 if darkness >= core else int(darkness / core * 255)
            if strength >= 16:
                dest[x, y] = (0, 0, 0, strength)
    return out


def lua_text(stem, color_shift, shadow_shift, color_size, shadow_size, *, animation=None):
    timing = ""
    if animation:
        count, columns, fps = animation
        timing = (f"\n    frame_count = {count},\n    line_length = {columns},"
                  f"\n    animation_speed = {fps / 60:g},")
    return f"""-- Generated by spritemill/make.py. Do not hand-edit.
return {{
  color = {{
    filename = "__spritemill-preview__/graphics/entity/{stem}/{stem}.png",
    width = {color_size[0]},
    height = {color_size[1]},
    shift = util.by_pixel({color_shift[0]:.2f}, {color_shift[1]:.2f}),
    scale = 0.5,{timing}
  }},
  shadow = {{
    filename = "__spritemill-preview__/graphics/entity/{stem}/{stem}-shadow.png",
    width = {shadow_size[0]},
    height = {shadow_size[1]},
    shift = util.by_pixel({shadow_shift[0]:.2f}, {shadow_shift[1]:.2f}),
    scale = 0.5,{timing}
    draw_as_shadow = true,
  }},
}}
"""


def read_shifts(path: Path):
    text = path.read_text(encoding="utf-8")
    found = re.findall(r"util\.by_pixel\((-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)\)", text)
    if len(found) != 2:
        raise ValueError(f"{path.name}: expected color and shadow shifts")
    return tuple((float(x), float(y)) for x, y in found)


def make_icon(color):
    canvas = Image.new("RGBA", (64, 64))
    fitted = color.copy()
    fitted.thumbnail((56, 56), Image.Resampling.LANCZOS)
    canvas.alpha_composite(fitted, ((64 - fitted.width) // 2, (64 - fitted.height) // 2))
    return canvas


def build_bundle(folder: Path, subject: Subject):
    stem = subject.stem
    with Image.open(folder / f"{stem}-raw.png") as raw:
        color = finish_color(downsample(raw.convert("RGBA")))
    with Image.open(folder / f"{stem}-shadow-raw.png") as raw:
        shadow = shadow_to_black(downsample(raw.convert("RGBA")), color)

    color, (cx, cy) = crop_and_shift(color, threshold=8)
    shadow, (sx, sy) = crop_and_shift(shadow, threshold=12)
    # Translate both layers by the same amount to preserve their registration.
    delta = subject.profile.bottom - opaque_bottom_screen(color, cy)
    lua = lua_text(stem, (cx, cy + delta), (sx, sy + delta), color.size, shadow.size)
    color.save(folder / f"{stem}.png")
    shadow.save(folder / f"{stem}-shadow.png")
    make_icon(color).save(folder / f"{stem}-icon.png")
    (folder / f"{stem}.lua").write_text(lua, encoding="utf-8")
