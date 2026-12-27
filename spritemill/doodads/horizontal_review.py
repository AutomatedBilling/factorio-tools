"""Run from SpriteMill after the Blender study to pair poses at two scales."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core.sprites import resize_sprite, opaque_bbox, finish_color
from core.paths import PREVIEW

out = PREVIEW / "doodads" / "horizontal-bellows"
names = ("square","round","hinged")
titles = {}
scales = [(64,"sprite"),(256,"detail")]
oak = "--oak" in sys.argv
if oak or "--finishes" in sys.argv:
    out /= "finishes"
    names = ("L2","R1","R3")
    titles = {"L2":"Leather v2", "R1":"Matte", "R3":"Satin"}
    scales += [(32,"normal"),(512,"large")]
if oak:
    names = ("L2", "oak")
    titles = {"L2":"Birch", "oak":"Smoked oak"}
drives = "--drives" in sys.argv
if drives:
    out /= "drives"
    names = ("A","B","C")
    titles = {"A":"Crank", "B":"Cylinder", "C":"Rocker"}
    scales += [(512,"large")]
for scale, label in scales:
    w,h = int(scale*2.5),int(scale*1.75)
    if drives:
        w,h = int(scale*3.0),int(scale*2.875)
    left = 104 if scale <= 64 else (155 if oak else 132)
    sheet = Image.new("RGB",(left+2*w,46+len(names)*h),"#26292c")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",12 if scale==32 else 14 if scale==64 else 19)
    for j,title in enumerate(("Open","Compressed")):
        draw.text((left+w*(j+.5),24),title,"#f0ebe2",font,anchor="mm")
    for i,name in enumerate(names):
        y = 46+i*h
        if titles:
            draw.text((12,y+h/2+11),titles[name],"#e9e7df",font,anchor="lm")
        draw.text((12,y+h/2-(11 if titles else 0)),"L2 v2" if oak else name.title(),"#e6c598",font,anchor="lm")
        for j in (0,1):
            raw = Image.open(out/f"{name}-{j}.png").convert("RGBA")
            a,b,c,d = opaque_bbox(raw)
            assert min(a,b,2048-c,2048-d)>0
            img = resize_sprite(raw,(4*scale,4*scale))
            if scale<=64:
                img = finish_color(img)
            img = img.crop((2*scale-w//2,2*scale-h//2,2*scale+w//2,2*scale+h//2))
            a,b,c,d = opaque_bbox(img)
            assert min(a,b,w-c,h-d)>0,(name,a,b,c,d)
            img.save(out/f"{name}-{j}-{label}.png")
            x = left+j*w
            draw.rectangle((x+1,y+1,x+w-2,y+h-2),fill="#686b6c" if titles else "#41464a")
            sheet.paste(img,(x,y),img)
    prefix = "wood-" if oak else ""
    sheet.save(out/f"{prefix}{label}.png")
