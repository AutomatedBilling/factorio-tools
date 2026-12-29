"""Compare the iron Helve miner V1 still with the bronze refinish."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core.paths import PREVIEW
from core.sprites import resize_sprite

OUT = PREVIEW / "bronze-helve-miner"


def font(size, bold=False):
    return ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)


def crop_machine(image):
    rgba = image.convert("RGBA")
    box = rgba.getbbox()
    return rgba.crop(box) if box else rgba


def fit(image, size):
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    fitted = image.copy()
    fitted.thumbnail(size, Image.Resampling.LANCZOS)
    canvas.alpha_composite(fitted, ((size[0] - fitted.width) // 2, (size[1] - fitted.height) // 2))
    return canvas


def main():
    iron = crop_machine(Image.open(OUT / "iron-strike.png"))
    bronze = crop_machine(Image.open(OUT / "bronze-strike.png"))
    sheet = Image.new("RGB", (1320, 860), "#202329")
    draw = ImageDraw.Draw(sheet)
    title = font(22, bold=True)
    for i, (label, art) in enumerate((("Iron Helve miner V1", iron), ("Bronze Helve miner", bronze))):
        x = 40 + i * 640
        panel = Image.new("RGBA", (600, 520), "#2a3136")
        panel.alpha_composite(fit(art, (560, 480)), (20, 20))
        sheet.paste(panel.convert("RGB"), (x, 56))
        draw.text((x, 18), label, font=title, fill="#edbd77")
        small64 = resize_sprite(art, (max(1, art.width // 4), max(1, art.height // 4)))
        small32 = resize_sprite(art, (max(1, art.width // 8), max(1, art.height // 8)))
        sheet.paste(Image.new("RGB", (small64.width + 16, small64.height + 16), "#3a4248"), (x, 596))
        sheet.paste(small64.convert("RGB"), (x + 8, 604), small64)
        sheet.paste(Image.new("RGB", (small32.width + 16, small32.height + 16), "#3a4248"), (x + small64.width + 28, 596 + (small64.height - small32.height) // 2))
        sheet.paste(small32.convert("RGB"), (x + small64.width + 36, 604 + (small64.height - small32.height) // 2), small32)
    draw.text((40, 780), "BRONZE HELVE MINER    /    STILL 02", font=font(32, bold=True), fill="#edbd77")
    draw.text((40, 824), "Same V1 geometry, camera and lighting. Small views are quarter and eighth scale.", font=title, fill="#d7dde0")
    sheet.save(OUT / "compare.png")
    print("wrote", OUT / "compare.png")


if __name__ == "__main__":
    main()
