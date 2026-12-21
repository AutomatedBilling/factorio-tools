"""Render a Spritemill subject and write Factorio-ready PNGs.

    py -3 make.py
    py -3 make.py furnace
    py -3 make.py crate
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageFilter

from check import check_color, check_shadow

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"
PREVIEW = ROOT / ".preview"
BLENDER = Path(r"C:\Program Files\Blender Foundation\Blender 4.4\blender.exe")
RIG = ROOT / "rig.py"
MOD_ROOT = Path(r"C:\Users\eric1\dev\factorio\mods\spritemill-preview")
MOD_GRAPHICS = MOD_ROOT / "graphics" / "entity" / "iron-crate"
MOD_ICON = MOD_ROOT / "graphics" / "icons" / "iron-crate.png"
CHEST = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\wooden-chest\wooden-chest.png"
)
CHEST_SHADOW = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\wooden-chest\wooden-chest-shadow.png"
)
IRON_CHEST = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\iron-chest\iron-chest.png"
)
IRON_CHEST_SHADOW = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\iron-chest\iron-chest-shadow.png"
)
ELECTRIC_FURNACE = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\electric-furnace\electric-furnace.png"
)
ELECTRIC_FURNACE_SHADOW = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\electric-furnace\electric-furnace-shadow.png"
)

FINAL_PX_PER_TILE = 64
PAD = 4
# Iron and wooden chests both rest with their opaque bottoms 15.75 screen
# pixels below the entity position. Match that so the crate sits on the tile.
STOCK_BOTTOM = 15.75
# Electric furnace, the stock 3x3 machine, rests at 54.75.
FURNACE_BOTTOM = 54.75

SUBJECTS = {
    "crate": {
        "stem": "iron-crate",
        "bottom": STOCK_BOTTOM,
        "graphics": MOD_ROOT / "graphics" / "entity" / "iron-crate",
        "icon": MOD_ROOT / "graphics" / "icons" / "iron-crate.png",
        "lua": MOD_ROOT / "iron-crate.lua",
    },
    "furnace": {
        "stem": "dark-furnace",
        "bottom": FURNACE_BOTTOM,
        "graphics": MOD_ROOT / "graphics" / "entity" / "dark-furnace",
        "icon": MOD_ROOT / "graphics" / "icons" / "dark-furnace.png",
        "lua": MOD_ROOT / "dark-furnace.lua",
    },
}


def parse_subject():
    if len(sys.argv) > 1:
        subject = sys.argv[1]
    else:
        subject = "furnace"
    if subject not in SUBJECTS:
        raise SystemExit(f"unknown subject: {subject}")
    return subject


def run_blender(subject):
    if not BLENDER.exists():
        raise SystemExit(f"Blender not found: {BLENDER}")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(BLENDER),
        "--background",
        "--python",
        str(RIG),
        "--",
        "--out",
        str(OUTPUT),
        "--subject",
        subject,
    ]
    print(" ".join(cmd))
    subprocess.run(cmd, check=True)


def read_meta():
    meta = {}
    for line in (OUTPUT / "rig-meta.txt").read_text(encoding="utf-8").splitlines():
        key, value = line.split("=", 1)
        meta[key] = float(value)
    return meta


def stretch_and_scale(image: Image.Image, stretch: float, render_px: float) -> Image.Image:
    width, height = image.size
    stretched = image.resize(
        (width, max(1, round(height * stretch))),
        Image.Resampling.BICUBIC,
    )
    scale = FINAL_PX_PER_TILE / render_px
    new_size = (
        max(1, round(stretched.size[0] * scale)),
        max(1, round(stretched.size[1] * scale)),
    )
    return stretched.resize(new_size, Image.Resampling.LANCZOS)


def origin_pixel(image: Image.Image):
    # Camera looks at the tile center, so the origin is the canvas center
    # after stretch and scale.
    return image.size[0] / 2.0, image.size[1] / 2.0


def opaque_bbox(image: Image.Image, threshold=8):
    alpha = image.getchannel("A")
    mask = alpha.point(lambda a: 255 if a >= threshold else 0)
    return mask.getbbox()


def crop_with_pad(image: Image.Image, bbox, pad=PAD):
    left = max(0, bbox[0] - pad)
    top = max(0, bbox[1] - pad)
    right = min(image.size[0], bbox[2] + pad)
    bottom = min(image.size[1], bbox[3] + pad)
    return image.crop((left, top, right, bottom)), (left, top)


def weather(image: Image.Image) -> Image.Image:
    """Quiet grain and edge darkening so the metal is not a flat fill."""
    pixels = image.load()
    width, height = image.size
    out = image.copy()
    dest = out.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a < 8:
                continue
            n = ((x * 17 + y * 31) ^ (x * y * 13)) & 15
            grain = n - 7
            edge = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or ny < 0 or nx >= width or ny >= height or pixels[nx, ny][3] < 8:
                    edge = 8
                    break
            dest[x, y] = (
                max(0, min(255, r + grain - edge)),
                max(0, min(255, g + grain - edge)),
                max(0, min(255, b + grain - edge)),
                a,
            )
    return out


def punch_contrast(image: Image.Image) -> Image.Image:
    """Push lid/front separation the way Wube's contrast masks do."""
    pixels = image.load()
    width, height = image.size
    out = image.copy()
    dest = out.load()
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a < 8:
                continue
            # Darken already-dark pixels, lift already-light pixels.
            def curve(channel):
                value = channel / 255.0
                value = (value - 0.5) * 1.06 + 0.5
                return max(0, min(255, int(round(value * 255))))

            dest[x, y] = (curve(r), curve(g), curve(b), a)
    return out


def lit_ground_luma(shadow: Image.Image) -> float:
    pixels = shadow.load()
    width, height = shadow.size
    samples = []
    for x, y in (
        (2, 2),
        (width - 3, 2),
        (2, height - 3),
        (width - 3, height - 3),
        (width // 2, 2),
        (width // 2, height - 3),
    ):
        r, g, b, a = pixels[x, y]
        samples.append((r + g + b) / 3.0)
    samples.sort()
    return samples[len(samples) // 2]


def shadow_to_black(shadow: Image.Image, color: Image.Image) -> Image.Image:
    shadow_px = shadow.load()
    color_px = color.load()
    width, height = shadow.size
    ground = lit_ground_luma(shadow)
    out = Image.new("RGBA", shadow.size, (0, 0, 0, 0))
    dest = out.load()
    for y in range(height):
        for x in range(width):
            if color_px[x, y][3] > 24:
                continue
            r, g, b, a = shadow_px[x, y]
            if a < 6:
                continue
            # Compare against lit catcher ground, which is not always white.
            # Stock chest shadows sit near alpha 230, so lift the gray hard.
            luma = (r + g + b) / 3.0
            darkness = ground - luma
            if darkness < 8:
                continue
            # Push the body of the shadow toward stock opacity, and keep a
            # short fade at the rim so it does not look like a hard stamp.
            t = min(1.0, darkness / max(ground * 0.42, 1.0))
            strength = int(max(0, min(255, 36 + t * 194)))
            if strength < 10:
                continue
            dest[x, y] = (0, 0, 0, strength)
    return out.filter(ImageFilter.GaussianBlur(radius=0.55))


def shift_from_origin(crop_origin, origin, size):
    # PNG pixels from image center to the tile origin. Factorio Y grows down.
    cx, cy = origin
    left, top = crop_origin
    ox = cx - left
    oy = cy - top
    width, height = size
    png_dx = width / 2.0 - ox
    png_dy = height / 2.0 - oy
    # scale 0.5: one screen pixel is two PNG pixels. by_pixel uses screen pixels.
    return png_dx / 2.0, png_dy / 2.0


def opaque_bottom_screen(image: Image.Image, shift_y, scale=0.5, threshold=16):
    bbox = opaque_bbox(image, threshold=threshold)
    if bbox is None:
        raise SystemExit("cannot align an empty sprite")
    last_row = bbox[3] - 1
    height = image.size[1]
    return shift_y + (last_row + 0.5 - height / 2.0) * scale


def align_to_stock_bottom(color: Image.Image, color_shift, shadow_shift, target_bottom):
    bottom = opaque_bottom_screen(color, color_shift[1])
    delta = target_bottom - bottom
    return (color_shift[0], color_shift[1] + delta), (shadow_shift[0], shadow_shift[1] + delta)


def write_lua(stem, color_shift, shadow_shift, color_size, shadow_size):
    text = f"""-- Generated by spritemill/make.py. Do not hand-edit.
return {{
  color = {{
    filename = "__spritemill-preview__/graphics/entity/{stem}/{stem}.png",
    width = {color_size[0]},
    height = {color_size[1]},
    shift = util.by_pixel({color_shift[0]:.2f}, {color_shift[1]:.2f}),
    scale = 0.5,
  }},
  shadow = {{
    filename = "__spritemill-preview__/graphics/entity/{stem}/{stem}-shadow.png",
    width = {shadow_size[0]},
    height = {shadow_size[1]},
    shift = util.by_pixel({shadow_shift[0]:.2f}, {shadow_shift[1]:.2f}),
    scale = 0.5,
    draw_as_shadow = true,
  }},
}}
"""
    path = OUTPUT / f"{stem}.lua"
    path.write_text(text, encoding="utf-8")
    return path


def composite_preview(subject, color: Image.Image, shadow: Image.Image, color_shift, shadow_shift):
    PREVIEW.mkdir(parents=True, exist_ok=True)
    if subject == "furnace":
        canvas = Image.new("RGBA", (720, 280), (46, 52, 38, 255))
    else:
        canvas = Image.new("RGBA", (400, 160), (46, 52, 38, 255))

    def paste_shadow(dst, shadow_sprite, origin, shadow_shift_xy):
        hx = origin[0] + int(round(shadow_shift_xy[0] * 2)) - shadow_sprite.size[0] // 2
        hy = origin[1] + int(round(shadow_shift_xy[1] * 2)) - shadow_sprite.size[1] // 2
        overlay = Image.new("RGBA", dst.size, (0, 0, 0, 0))
        overlay.paste(shadow_sprite, (hx, hy), shadow_sprite)
        base = dst.load()
        shade = overlay.load()
        width, height = dst.size
        for y in range(height):
            for x in range(width):
                alpha = shade[x, y][3]
                if alpha < 4:
                    continue
                r, g, b, a = base[x, y]
                factor = 1.0 - (alpha / 255.0) * 0.55
                base[x, y] = (int(r * factor), int(g * factor), int(b * factor), a)

    def paste_entity(dst, sprite, shadow_sprite, origin, shift, shadow_shift_xy):
        # Draw at 2x nearest so the review image is readable, then the game
        # itself is the real test. Here we just place the HD pixels.
        sx = origin[0] + int(round(shift[0] * 2)) - sprite.size[0] // 2
        sy = origin[1] + int(round(shift[1] * 2)) - sprite.size[1] // 2
        if shadow_sprite is not None:
            paste_shadow(dst, shadow_sprite, origin, shadow_shift_xy)
        dst.alpha_composite(sprite, (sx, sy))

    if subject == "furnace":
        paste_entity(canvas, color, shadow, (180, 170), color_shift, shadow_shift)
        if ELECTRIC_FURNACE.exists():
            stock = Image.open(ELECTRIC_FURNACE).convert("RGBA")
            stock_shadow = (
                Image.open(ELECTRIC_FURNACE_SHADOW).convert("RGBA")
                if ELECTRIC_FURNACE_SHADOW.exists()
                else None
            )
            paste_entity(canvas, stock, stock_shadow, (500, 170), (0.75, 5.75), (11.25, 7.75))
        preview_name = "furnace-beside-electric.png"
    else:
        paste_entity(canvas, color, shadow, (70, 90), color_shift, shadow_shift)
        if IRON_CHEST.exists():
            iron = Image.open(IRON_CHEST).convert("RGBA")
            iron_shadow = Image.open(IRON_CHEST_SHADOW).convert("RGBA") if IRON_CHEST_SHADOW.exists() else None
            paste_entity(canvas, iron, iron_shadow, (200, 90), (-0.5, -0.5), (10.5, 6.0))
        if CHEST.exists():
            chest = Image.open(CHEST).convert("RGBA")
            chest_shadow = Image.open(CHEST_SHADOW).convert("RGBA") if CHEST_SHADOW.exists() else None
            # Stock shifts from entities.lua, in screen pixels via util.by_pixel.
            paste_entity(canvas, chest, chest_shadow, (330, 90), (0.5, -2.0), (10.0, 6.5))
        preview_name = "crate-beside-chest.png"

    preview = canvas.resize((canvas.size[0] * 3, canvas.size[1] * 3), Image.Resampling.NEAREST)
    path = PREVIEW / preview_name
    preview.save(path)
    print("preview", path)


def write_icon(stem, color: Image.Image):
    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    fitted = color.copy()
    fitted.thumbnail((56, 56), Image.Resampling.LANCZOS)
    x = (64 - fitted.size[0]) // 2
    y = (64 - fitted.size[1]) // 2
    canvas.alpha_composite(fitted, (x, y))
    path = OUTPUT / f"{stem}-icon.png"
    canvas.save(path)
    return path


def copy_into_mod(subject):
    info = SUBJECTS[subject]
    stem = info["stem"]
    info["graphics"].mkdir(parents=True, exist_ok=True)
    info["icon"].parent.mkdir(parents=True, exist_ok=True)
    for name in (f"{stem}.png", f"{stem}-shadow.png"):
        shutil.copy2(OUTPUT / name, info["graphics"] / name)
    shutil.copy2(OUTPUT / f"{stem}-icon.png", info["icon"])
    shutil.copy2(OUTPUT / f"{stem}.lua", info["lua"])
    print("copied into", MOD_ROOT)


def main():
    subject = parse_subject()
    info = SUBJECTS[subject]
    stem = info["stem"]
    run_blender(subject)
    meta = read_meta()
    stretch = meta["vertical_stretch"]
    render_px = meta["px_per_tile"]

    color = Image.open(OUTPUT / f"{stem}-raw.png").convert("RGBA")
    shadow_raw = Image.open(OUTPUT / f"{stem}-shadow-raw.png").convert("RGBA")
    color = weather(punch_contrast(stretch_and_scale(color, stretch, render_px)))
    shadow = shadow_to_black(
        stretch_and_scale(shadow_raw, stretch, render_px),
        color,
    )

    origin = origin_pixel(color)
    color_bbox = opaque_bbox(color)
    shadow_bbox = opaque_bbox(shadow, threshold=12)
    if color_bbox is None or shadow_bbox is None:
        raise SystemExit("color or shadow is empty")
    color_crop, color_origin = crop_with_pad(color, color_bbox)
    shadow_crop, shadow_origin = crop_with_pad(shadow, shadow_bbox)
    color_shift = shift_from_origin(color_origin, origin, color_crop.size)
    shadow_shift = shift_from_origin(shadow_origin, origin, shadow_crop.size)
    color_shift, shadow_shift = align_to_stock_bottom(
        color_crop, color_shift, shadow_shift, info["bottom"]
    )

    color_path = OUTPUT / f"{stem}.png"
    shadow_path = OUTPUT / f"{stem}-shadow.png"
    color_crop.save(color_path)
    shadow_crop.save(shadow_path)
    check_color(color_path)
    check_shadow(shadow_path)
    write_icon(stem, color_crop)
    write_lua(stem, color_shift, shadow_shift, color_crop.size, shadow_crop.size)
    composite_preview(subject, color_crop, shadow_crop, color_shift, shadow_shift)
    if MOD_ROOT.exists():
        copy_into_mod(subject)

    print("color", color_crop.size, "shift", tuple(round(v, 2) for v in color_shift))
    print("shadow", shadow_crop.size, "shift", tuple(round(v, 2) for v in shadow_shift))


if __name__ == "__main__":
    main()
