"""Run after wood_mills.py with Pillow on Windows."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import PREVIEW

from PIL import Image, ImageDraw, ImageFont

out = PREVIEW / "wood-mills"
sheet = Image.new("RGB",(1020,1150),"#191c20")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("segoeuib.ttf",22)
labels = [("A","A    Gravity-fed crosscut"),("C","C    Split lumber chute"),
                                ("D","D    Moving carriage"),("water","W    Water mill")]
wheels = "wheels" in sys.argv
if wheels:
    labels = [("water","W0    Original"),("W1","W1    Continuous hoops"),
              ("W2","W2    Mitered timbers"),("W3","W3    Pierced sides")]
for i, (key,title) in enumerate(labels):
    x,y = 10+505*(i%2),10+570*(i//2)
    img = Image.open(out/(key+".png")).convert("RGB")
    sheet.paste(img.resize((495,495),Image.Resampling.LANCZOS),(x,y))
    sheet.paste(img.resize((128,128),Image.Resampling.LANCZOS),(x+367,y+425))
    draw.text((x+10,y+515),title,font=font,fill="#f8e5bd")
sheet.save(out/("wheels.png" if wheels else "review.png"))
