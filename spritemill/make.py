"""Render a Spritemill subject and write Factorio-ready PNGs.

    py -3 make.py
    py -3 make.py furnace
    py -3 make.py stone
    py -3 make.py crate
    py -3 make.py kiln
    py -3 make.py sheet
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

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
STONE_FURNACE = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\stone-furnace\stone-furnace.png"
)
STONE_FURNACE_SHADOW = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\stone-furnace\stone-furnace-shadow.png"
)
STEEL_FURNACE = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\steel-furnace\steel-furnace.png"
)
STEEL_FURNACE_SHADOW = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\entity\steel-furnace\steel-furnace-shadow.png"
)

FINAL_PX_PER_TILE = 64
PAD = 4
# Iron and wooden chests both rest with their opaque bottoms 15.75 screen
# pixels below the entity position. Match that so the crate sits on the tile.
STOCK_BOTTOM = 15.75
# The electric furnace's solid body ends near 43 screen pixels below center.
# That is the walk line: collision stops the character there. The extra pixels
# below that on the stock sprite are a thin lip, not a floor you can stand on.
FURNACE_BOTTOM = 43.0
# Stock stone furnace stays wide until about 27 screen pixels below center.
# Below that the official sprite is a thinning lip, not a floor.
STONE_BOTTOM = 27.0
# Stock steel furnace stays wide until about 31 screen pixels below center.
# The pixels below that are a thinning lip.
STEEL_BOTTOM = 31.0

ATTEMPTS = ("kiln", "dome", "hearth")
STEEL_BLOCKOUTS = ("bands", "jacket", "pipes")


def stone_subject(stem, bottom=STONE_BOTTOM):
    return {
        "stem": stem,
        "bottom": bottom,
        "graphics": MOD_ROOT / "graphics" / "entity" / stem,
        "icon": MOD_ROOT / "graphics" / "icons" / f"{stem}.png",
        "lua": MOD_ROOT / f"{stem}.lua",
    }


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
    "stone": stone_subject("cobble-furnace"),
    "kiln": stone_subject("kiln-furnace"),
    "dome": stone_subject("dome-furnace"),
    "cairn": stone_subject("cairn-furnace"),
    "arch": stone_subject("arch-furnace"),
    "hearth": stone_subject("hearth-furnace"),
    "ducts": stone_subject("ducts-furnace", STEEL_BOTTOM),
    "drum": stone_subject("drum-furnace", STEEL_BOTTOM),
    "crown": stone_subject("crown-furnace", STEEL_BOTTOM),
    "bands": stone_subject("bands-furnace", STEEL_BOTTOM),
    "jacket": stone_subject("jacket-furnace", STEEL_BOTTOM),
    "pipes": stone_subject("pipes-furnace", STEEL_BOTTOM),
    "swatches": {
        "stem": "material-swatches",
        "bottom": STEEL_BOTTOM,
        "graphics": MOD_ROOT / "graphics" / "entity" / "material-swatches",
        "icon": MOD_ROOT / "graphics" / "icons" / "material-swatches.png",
        "lua": MOD_ROOT / "material-swatches.lua",
    },
    "steel-sheet": {
        "stem": "steel-blockouts",
        "bottom": STEEL_BOTTOM,
        "graphics": MOD_ROOT / "graphics" / "entity" / "steel-blockouts",
        "icon": MOD_ROOT / "graphics" / "icons" / "steel-blockouts.png",
        "lua": MOD_ROOT / "steel-blockouts.lua",
    },
    "sheet": {
        "stem": "furnace-attempts",
        "bottom": STONE_BOTTOM,
        "graphics": MOD_ROOT / "graphics" / "entity" / "furnace-attempts",
        "icon": MOD_ROOT / "graphics" / "icons" / "furnace-attempts.png",
        "lua": MOD_ROOT / "furnace-attempts.lua",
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
            # Stock shadows are nearly opaque, with only a one-pixel rim.
            luma = (r + g + b) / 3.0
            darkness = ground - luma
            if darkness < 14:
                continue
            core = ground * 0.18
            if darkness >= core:
                strength = 255
            else:
                strength = int(darkness / core * 255)
            if strength < 16:
                continue
            dest[x, y] = (0, 0, 0, strength)
    return out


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
    elif subject == "stone" or subject in ATTEMPTS or subject in STEEL_BLOCKOUTS:
        canvas = Image.new("RGBA", (640, 300), (46, 52, 38, 255))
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
    elif subject == "stone" or subject in ATTEMPTS:
        paste_entity(canvas, color, shadow, (160, 140), color_shift, shadow_shift)
        if STONE_FURNACE.exists():
            stock = Image.open(STONE_FURNACE).convert("RGBA")
            stock_shadow = (
                Image.open(STONE_FURNACE_SHADOW).convert("RGBA")
                if STONE_FURNACE_SHADOW.exists()
                else None
            )
            paste_entity(canvas, stock, stock_shadow, (420, 140), (-0.25, 6.0), (14.5, 13.0))
        preview_name = f"{subject}-beside-stone.png"
    elif subject in STEEL_BLOCKOUTS:
        paste_entity(canvas, color, shadow, (160, 160), color_shift, shadow_shift)
        if STEEL_FURNACE.exists():
            stock = Image.open(STEEL_FURNACE).convert("RGBA")
            stock_shadow = (
                Image.open(STEEL_FURNACE_SHADOW).convert("RGBA")
                if STEEL_FURNACE_SHADOW.exists()
                else None
            )
            paste_entity(canvas, stock, stock_shadow, (420, 160), (-1.25, 2.0), (39.25, 11.25))
        preview_name = f"{subject}-beside-steel.png"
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


def read_shifts(stem):
    text = (OUTPUT / f"{stem}.lua").read_text(encoding="utf-8")
    found = re.findall(r"util\.by_pixel\(([-\d.]+),\s*([-\d.]+)\)", text)
    if len(found) < 2:
        raise SystemExit(f"{stem}.lua is missing sprite shifts")
    color = (float(found[0][0]), float(found[0][1]))
    shadow = (float(found[1][0]), float(found[1][1]))
    return color, shadow


def composite_sheet():
    """One strip: stock stone furnace, then the five attempts, left to right."""
    from PIL import ImageDraw, ImageFont

    PREVIEW.mkdir(parents=True, exist_ok=True)
    labels = ["Stock"] + [subject.capitalize() for subject in ATTEMPTS]
    slots = [("stock", STONE_FURNACE, STONE_FURNACE_SHADOW, (-0.25, 6.0), (14.5, 13.0))]
    for subject in ATTEMPTS:
        stem = SUBJECTS[subject]["stem"]
        color_shift, shadow_shift = read_shifts(stem)
        slots.append(
            (
                subject,
                OUTPUT / f"{stem}.png",
                OUTPUT / f"{stem}-shadow.png",
                color_shift,
                shadow_shift,
            )
        )

    canvas = Image.new("RGBA", (120 + len(slots) * 260, 360), (46, 52, 38, 255))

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
        sx = origin[0] + int(round(shift[0] * 2)) - sprite.size[0] // 2
        sy = origin[1] + int(round(shift[1] * 2)) - sprite.size[1] // 2
        if shadow_sprite is not None:
            paste_shadow(dst, shadow_sprite, origin, shadow_shift_xy)
        dst.alpha_composite(sprite, (sx, sy))

    for index, (label, color_path, shadow_path, color_shift, shadow_shift) in enumerate(slots):
        if not Path(color_path).exists():
            raise SystemExit(f"missing {color_path}")
        color = Image.open(color_path).convert("RGBA")
        shadow = Image.open(shadow_path).convert("RGBA") if Path(shadow_path).exists() else None
        paste_entity(canvas, color, shadow, (140 + index * 260, 170), color_shift, shadow_shift)

    big = canvas.resize((canvas.size[0] * 2, canvas.size[1] * 2), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(big)
    try:
        font = ImageFont.load_default(size=32)
    except TypeError:
        font = ImageFont.load_default()
    for index, label in enumerate(labels):
        draw.text((80 + index * 520, 24), label, fill=(236, 226, 196, 255), font=font)
    path = PREVIEW / "furnace-attempts.png"
    big.save(path)
    print("preview", path)


def composite_steel_sheet():
    """Stock steel furnace, then the three blockouts."""
    from PIL import ImageDraw, ImageFont

    PREVIEW.mkdir(parents=True, exist_ok=True)
    labels = ["Stock", "Bands", "Jacket", "Pipes"]
    slots = [("stock", STEEL_FURNACE, STEEL_FURNACE_SHADOW, (-1.25, 2.0), (39.25, 11.25))]
    for subject in STEEL_BLOCKOUTS:
        stem = SUBJECTS[subject]["stem"]
        color_shift, shadow_shift = read_shifts(stem)
        slots.append(
            (
                subject,
                OUTPUT / f"{stem}.png",
                OUTPUT / f"{stem}-shadow.png",
                color_shift,
                shadow_shift,
            )
        )

    canvas = Image.new("RGBA", (120 + len(slots) * 280, 380), (46, 52, 38, 255))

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
        sx = origin[0] + int(round(shift[0] * 2)) - sprite.size[0] // 2
        sy = origin[1] + int(round(shift[1] * 2)) - sprite.size[1] // 2
        if shadow_sprite is not None:
            paste_shadow(dst, shadow_sprite, origin, shadow_shift_xy)
        dst.alpha_composite(sprite, (sx, sy))

    for index, (label, color_path, shadow_path, color_shift, shadow_shift) in enumerate(slots):
        if not Path(color_path).exists():
            raise SystemExit(f"missing {color_path}")
        color = Image.open(color_path).convert("RGBA")
        shadow = Image.open(shadow_path).convert("RGBA") if Path(shadow_path).exists() else None
        paste_entity(canvas, color, shadow, (150 + index * 280, 190), color_shift, shadow_shift)

    big = canvas.resize((canvas.size[0] * 2, canvas.size[1] * 2), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(big)
    try:
        font = ImageFont.load_default(size=32)
    except TypeError:
        font = ImageFont.load_default()
    for index, label in enumerate(labels):
        draw.text((80 + index * 560, 24), label, fill=(236, 226, 196, 255), font=font)
    path = PREVIEW / "steel-blockouts.png"
    big.save(path)
    print("preview", path)


def render_swatches():
    run_blender("swatches")
    raw = Image.open(OUTPUT / "material-swatches-raw.png").convert("RGBA")
    scale = FINAL_PX_PER_TILE / 256.0
    sheet = raw.resize(
        (max(1, round(raw.size[0] * scale)), max(1, round(raw.size[1] * scale))),
        Image.Resampling.LANCZOS,
    )
    PREVIEW.mkdir(parents=True, exist_ok=True)
    path = PREVIEW / "material-swatches.png"
    sheet.save(path)
    print("preview", path)
    print("order fired-brick, rough-stone, bare-steel, steel-plate, pipe-metal, rust, soot")


def main():
    subject = parse_subject()
    if subject == "sheet":
        composite_sheet()
        return
    if subject == "steel-sheet":
        composite_steel_sheet()
        return
    if subject == "swatches":
        render_swatches()
        return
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
