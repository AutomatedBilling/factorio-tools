"""Compose the gem comparison sheet and sprite-size crops."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core.sprites import resize_sprite

OUT = ROOT / ".preview" / "gems"
ORTHO = 2.24
ROWS = [
    ("gem-emerald", "Emerald"),
    ("gem-ruby", "Ruby"),
    ("gem-sapphire", "Sapphire"),
    ("gem-citrine", "Citrine"),
    ("gem-topaz", "Topaz"),
    ("gem-amethyst", "Amethyst"),
]


def font(size, bold=False):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    return ImageFont.truetype(name, size)


def sprite_view(image, px_per_tile, ortho=ORTHO):
    width = round(ortho * px_per_tile)
    height = round(width * 560 / 840)
    return resize_sprite(image, (width, height))


def save_brooch_crops():
    path = OUT / "brooch-sapphire.png"
    if not path.exists():
        return
    img = Image.open(path)
    sprite_view(img, 64, ortho=1.85).save(OUT / "brooch-sapphire-64.png")
    sprite_view(img, 32, ortho=1.85).save(OUT / "brooch-sapphire-32.png")
    print("wrote", OUT / "brooch-sapphire-64.png")
    print("wrote", OUT / "brooch-sapphire-32.png")


def main():
    sheet = Image.new("RGB", (1320, 1288), "#202329")
    draw = ImageDraw.Draw(sheet)
    title = font(21, bold=True)
    for i, (key, name) in enumerate(ROWS):
        x, y = i % 3 * 440, i // 3 * 430
        img = Image.open(OUT / f"{key}.png")
        sheet.paste(resize_sprite(img, (432, 288)), (x + 4, y + 4))
        draw.text((x + 16, y + 300), f"{name}  ·  {key}", font=title, fill="#edbd77")
        small64 = sprite_view(img, 64)
        small32 = sprite_view(img, 32)
        sheet.paste(small64, (x + 16, y + 338))
        sheet.paste(small32, (x + 16 + small64.width + 16, y + 338 + (small64.height - small32.height) // 2))
        small64.save(OUT / f"{key}-64.png")
        small32.save(OUT / f"{key}-32.png")
    draw.text((36, 1188), "GEMS    /    01", font=font(42, bold=True), fill="#edbd77")
    draw.multiline_text(
        (36, 1240),
        "Sprite Mill    /    Opaque facet comparison\nSmall views show 64 and 32 pixels per tile, left to right.",
        font=title,
        fill="#d7dde0",
    )
    sheet.save(OUT / "gems.png")
    print("wrote", OUT / "gems.png")
    save_brooch_crops()


if __name__ == "__main__":
    main()
