"""Compare the stationary stone finishes at detail and sprite scales."""
import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from core.sprites import resize_sprite

root = Path("textures")
with (root/"catalog.csv").open(encoding="utf-8-sig") as f:
    rows = [r for r in csv.DictReader(f) if r["family"] == "Stone"]
sheet = Image.new("RGB", (1320, 1194), "#202329")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("segoeuib.ttf", 21)
for i, row in enumerate(rows):
    x, y = i%3*440, i//3*398
    img = Image.open(root/"renders"/(row["id"]+".png"))
    sheet.paste(resize_sprite(img, (432, 288)), (x+4, y+4))
    draw.text((x+16,y+331), row["name"], font=font)
    for px, offset in [(64, 208), (32, 356)]:
        w = round(2.15*px)
        h = round(w*2/3)
        sheet.paste(resize_sprite(img, (w,h)), (x+offset, y+345-h//2))
draw.text((475,850), "STONE    /    01", font=ImageFont.truetype("segoeuib.ttf", 42), fill="#edbd77")
draw.multiline_text((478,930), "Sprite Mill    /    Standard test assembly\n\nSmall views show 64 and 32 pixels per tile, left to right.", font=font)
sheet.save(".preview/stone.png")
