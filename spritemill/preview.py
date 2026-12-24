"""Local comparisons only. Never publish stock graphics as sprite output."""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from sprites import read_shifts, shadow_to_black
from subjects import CRAWLER_ROW, MINER_ROW, RENDER_PX_PER_TILE, STEEL_ROW, STONE_ROW, SUBJECTS

GAME = Path(os.getenv("FACTORIO_ROOT", r"C:\Program Files (x86)\Steam\steamapps\common\Factorio"))
ENTITIES = GAME / "data" / "base" / "graphics" / "entity"
BACKGROUND = (46, 52, 38, 255)

# Stock shifts in screen pixels (util.by_pixel), color followed by shadow.
REFERENCES = {
    "chest": (
        ("iron-chest", (-0.5, -0.5), (10.5, 6.0)),
        ("wooden-chest", (0.5, -2.0), (10.0, 6.5)),
    ),
    "electric": (("electric-furnace", (0.75, 5.75), (11.25, 7.75)),),
    "stone": (("stone-furnace", (-0.25, 6.0), (14.5, 13.0)),),
    "steel": (("steel-furnace", (-1.25, 2.0), (39.25, 11.25)),),
    "miner": (("burner-mining-drill", (0.5, -0.5), (11, 2.75)),),
}
SHEETS = {
    "sheet": ("furnace-attempts.png", STONE_ROW),
    "steel-sheet": ("steel-blockouts.png", STEEL_ROW),
    "miner-sheet": ("miner-blockouts.png", MINER_ROW),
    "crawler-sheet": ("crawler-blockouts.png", CRAWLER_ROW),
    "auger-sheet": ("auger-review.png", ("auger", "auger-static")),
}


def position(origin, shift, sprite):
    return tuple(round(o + 2 * d - n / 2) for o, d, n in zip(origin, shift, sprite.size))


def layer(folder, stem, shadow=False):
    suffix = "-shadow" if shadow else ""
    if stem == "burner-mining-drill":
        # Factorio 2.1: frame zero from the unmirrored south animation.
        # The shadow uses a different frame height, not the color grid.
        with Image.open(folder / f"{stem}-S{suffix}.png") as source:
            return source.crop((0, 0, 174, 137 if shadow else 174)).convert("RGBA")
    with Image.open(folder / f"{stem}{suffix}.png") as source:
        return source.convert("RGBA")


def paste_entity(canvas, origin, folder, stem, color_shift, shadow_shift):
    shadow = layer(folder, stem, shadow=True)
    # Apply opacity once. Pasting RGBA with itself as a mask squares the alpha.
    shade = Image.new("RGBA", shadow.size)
    shade.putalpha(shadow.getchannel("A").point(lambda a: round(a * 0.55)))
    canvas.alpha_composite(shade, position(origin, shadow_shift, shade))
    color = layer(folder, stem)
    canvas.alpha_composite(color, position(origin, color_shift, color))


def paste_subject(canvas, origin, folder, key):
    stem = SUBJECTS[key].stem
    shifts = read_shifts(folder / f"{stem}.lua")
    paste_entity(canvas, origin, folder, stem, *shifts)


def save_preview(canvas, path, zoom, labels=(), spacing=0):
    big = canvas.resize((canvas.width * zoom, canvas.height * zoom), Image.Resampling.NEAREST)
    if labels:
        draw = ImageDraw.Draw(big)
        font = ImageFont.load_default(size=32)
        for i, label in enumerate(labels):
            draw.text(((40 + i * spacing) * zoom, 24), label, fill=(236, 226, 196, 255), font=font)
    path.parent.mkdir(parents=True, exist_ok=True)
    big.save(path)
    print("preview", path)


def compare(key: str, folder: Path, preview: Path):
    reference = SUBJECTS[key].profile.reference
    if reference == "crawler":
        return crawler_detail(key, folder, preview)
    size, origin, spacing = {
        "chest": ((420, 160), (70, 90), 130),
        "electric": ((720, 320), (180, 175), 320),
        "stone": ((660, 300), (160, 150), 260),
        "steel": ((680, 300), (160, 160), 260),
        "miner": ((484, 216), (100, 110), 236),
    }[reference]
    canvas = Image.new("RGBA", size, BACKGROUND)
    paste_subject(canvas, origin, folder, key)
    for i, (stem, shift, shadow_shift) in enumerate(REFERENCES[reference], start=1):
        try:
            paste_entity(canvas, (origin[0] + i * spacing, origin[1]), ENTITIES / stem, stem, shift, shadow_shift)
        except FileNotFoundError as exc:
            print(f"Skipping comparison; missing {exc.filename}. Set FACTORIO_ROOT to the game folder.")
            return
    save_preview(canvas, preview / f"{key}-beside-{reference}.png", 3)


def miner_review(folder, preview, filename, keys):
    """One composition, reviewed at gameplay scale and four times that scale."""
    spacing = 224
    canvas = Image.new("RGBA", (spacing * (len(keys) + 1), 208), (91, 85, 67, 255))
    stem, shift, shadow_shift = REFERENCES["miner"][0]
    paste_entity(canvas, (100, 110), ENTITIES / stem, stem, shift, shadow_shift)
    for i, key in enumerate(keys, start=1):
        paste_subject(canvas, (100 + i * spacing, 110), folder, key)
    titles = {"auger": "Blockout", "auger-static": "Static Auger"} if "auger-static" in keys else {}
    labels = ["Stock", *(titles.get(key, key.replace("-", " ").title()) for key in keys)]
    preview.mkdir(parents=True, exist_ok=True)
    small = f"{filename.split('-')[0]}-game-size.png"
    for factor, size, name in ((0.5, 13, small), (2, 30, filename)):
        filt = Image.Resampling.LANCZOS if factor < 1 else Image.Resampling.NEAREST
        row = canvas.resize(tuple(round(n * factor) for n in canvas.size), filt)
        board = Image.new("RGB", (row.width, row.height + size * 2), (38, 36, 32))
        board.paste(row)
        draw = ImageDraw.Draw(board)
        font = ImageFont.load_default(size=size)
        for i, label in enumerate(labels):
            draw.text(((i + 0.5) * spacing * factor, row.height + size), label,
                      font=font, fill=(238, 229, 206), anchor="mm")
        board.save(preview / name)
        print("preview", preview / name)


def crawler_detail(key, folder, preview):
    """Keep a close-up from the same passes before the sprite loses fine detail."""
    stem = SUBJECTS[key].stem

    def plate(suffix):
        with Image.open(folder / f"{stem}{suffix}-raw.png") as source:
            # Four times game scale, with the same ground origin in every study.
            side = source.width * 128 // RENDER_PX_PER_TILE
            return source.convert("RGBA").resize((side, side), Image.Resampling.LANCZOS)

    color = plate("")
    shade = shadow_to_black(plate("-shadow"), color)
    shade.putalpha(shade.getchannel("A").point(lambda a: round(a * 0.55)))
    shade.alpha_composite(color)
    save_preview(shade, preview / f"{stem}-detail.png", 1)
    if key not in CRAWLER_ROW:
        # Show the revision on its own, without replacing the original study row.
        crawler_review(folder, preview, f"{stem}-review.png", (key,))


def crawler_review(folder, preview, filename, keys):
    # The high knees and raised claw cast shadows past the right and lower toes.
    # Offset the common pivot slightly left so neither shadow hits the next walker.
    origin = (74, 84)
    ground = (87, 83, 66)
    single = len(keys) == 1
    prefix = SUBJECTS[keys[0]].stem if single else "crawler"
    for detail, name in ((False, f"{prefix}-game-size.png"), (True, filename)):
        scale = 4 if detail else 1
        width, height = 156 * scale, 140 * scale
        caption = 0 if single else (60 if detail else 24)
        board = Image.new("RGB", (width * len(keys), height + caption), (36, 35, 32))
        draw = ImageDraw.Draw(board)
        font = ImageFont.load_default(size=25 if detail else 13)
        for i, key in enumerate(keys):
            if detail:
                tile = Image.new("RGBA", (width, height), ground)
                with Image.open(preview / f"{SUBJECTS[key].stem}-detail.png") as image:
                    tile.alpha_composite(image, position(tuple(n * scale for n in origin), (0, 0), image))
            else:
                sprite = Image.new("RGBA", (2 * width, 2 * height), ground)
                paste_subject(sprite, tuple(n * 2 for n in origin), folder, key)
                tile = sprite.resize((width, height), Image.Resampling.LANCZOS)
            board.paste(tile, (i * width, 0))
            if caption:
                draw.text(((i + 0.5) * width, height + caption / 2), key.replace("-", " ").title(),
                          font=font, anchor="mm", fill=(238, 229, 206))
        board.save(preview / name)
        print("preview", preview / name)


def sheet(command: str, folder: Path, preview: Path):
    filename, keys = SHEETS[command]
    if command == "crawler-sheet":
        return crawler_review(folder, preview, filename, keys)
    if SUBJECTS[keys[0]].profile.reference == "miner":
        return miner_review(folder, preview, filename, keys)
    reference = SUBJECTS[keys[0]].profile.reference
    (stock,) = REFERENCES[reference]
    stem, shift, shadow_shift = stock
    spacing = 280 if reference == "steel" else 260
    canvas = Image.new("RGBA", (120 + (len(keys) + 1) * spacing, 380), BACKGROUND)
    paste_entity(canvas, (150, 190), ENTITIES / stem, stem, shift, shadow_shift)
    for i, key in enumerate(keys, start=1):
        paste_subject(canvas, (150 + i * spacing, 190), folder, key)
    labels = ["Stock", *(key.capitalize() for key in keys)]
    save_preview(canvas, preview / filename, 2, labels, spacing)
