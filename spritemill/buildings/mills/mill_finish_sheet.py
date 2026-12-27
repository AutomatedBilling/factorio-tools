"""Create the W1 finish review with Pillow on Windows."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import PREVIEW

from PIL import Image, ImageDraw, ImageFont

out = PREVIEW / "wood-mills"
sheet = Image.new("RGB",(772,451),"#1b1e21")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("segoeuib.ttf",21)
small = ImageFont.truetype("segoeui.ttf",15)
for i,(key,title) in enumerate([("birch","Figured Birch"),("oak","Smoked Oak")]):
    x,y = 7+380*(i%3),8+445*(i//3)
    img = Image.open(out/("W1"+"-"+key+".png")).convert("RGB")
    sheet.paste(img.resize((374,374),Image.Resampling.LANCZOS),(x,y))
    draw.text((x+6,y+381),title,font=font,fill="#ffdfad")
    draw.text((x+6,y+410),"W1   /   Experimental",font=small,fill="#b9c4c8")
sheet.save(out/"finishes.png")
