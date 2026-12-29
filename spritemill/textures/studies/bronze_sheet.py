"""Compose the bronze comparison sheet and sprite-size crops."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core.sprites import resize_sprite

OUT = ROOT / ".preview" / "bronze"
ORTHO = 2.15
ROWS = [
    ("bronze-fresh", "Fresh Bronze  ·  approved"),
    ("bronze-weathered", "Weathered Bronze V2"),
    ("bronze-patina", "Patinated Bronze V2"),
]


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    return ImageFont.truetype(name, size)


def sprite_view(image, px_per_tile):
    width = round(ORTHO * px_per_tile)
    height = round(width * 560 / 840)
    return resize_sprite(image, (width, height))


def main():
    sheet = Image.new("RGB", (1320, 620), "#202329")
    draw = ImageDraw.Draw(sheet)
    title = font(21, bold=True)
    for i, (key, name) in enumerate(ROWS):
        x, y = i * 440, 0
        img = Image.open(OUT / f"{key}.png")
        sheet.paste(resize_sprite(img, (432, 288)), (x + 4, y + 4))
        draw.text((x + 16, y + 300), f"{name}  ·  {key}", font=title, fill="#edbd77")
        small64 = sprite_view(img, 64)
        small32 = sprite_view(img, 32)
        sheet.paste(small64, (x + 16, y + 338))
        sheet.paste(small32, (x + 16 + small64.width + 16, y + 338 + (small64.height - small32.height) // 2))
        small64.save(OUT / f"{key}-64.png")
        small32.save(OUT / f"{key}-32.png")
    draw.text((36, 470), "BRONZE    /    02", font=font(42, bold=True), fill="#edbd77")
    draw.multiline_text(
        (36, 528),
        "Sprite Mill    /    Standard test assembly\nSmall views show 64 and 32 pixels per tile, left to right.",
        font=title,
        fill="#d7dde0",
    )
    sheet.save(OUT / "bronze.png")
    print("wrote", OUT / "bronze.png")


if __name__ == "__main__":
    main()
