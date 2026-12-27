"""Package the six clay previews after running python -m doodads NAME --clay."""
from PIL import Image, ImageDraw, ImageFont

from core.paths import PREVIEW
from .pipe_studies import STUDIES


def sheet():
    folder = PREVIEW / "doodads"
    titles = ["Return loop", "Cast and swept", "Diagonal offset",
              "Supported riser", "Wraparound", "Boiler hatch"]
    page = Image.new("RGB", (1200, 1710), "#16191d")
    draw = ImageDraw.Draw(page)
    def label(x, y, text, size, color="#eff0ee"):
        draw.text((x,y), text, font=ImageFont.truetype("segoeui.ttf",size), fill=color)
    label(32, 16, "Pipework    /    Grayscale studies", 32)
    label(904, 29, "SPRITEMILL    •    01", 18, "#b6c4ce")
    for i, (name,title) in enumerate(zip(STUDIES,titles)):
        x, y = 24+580*(i%2), 86+538*(i//2)
        draw.rounded_rectangle((x,y,x+570,y+526),10,fill="#292e34")
        label(x+20,y+12,f"{i+1:02}",22,"#a2b8c6")
        label(x+68,y+12,title,22)
        with Image.open(folder/f"{name}.png") as source:
            clay = source.convert("RGBA")
        with Image.open(folder/f"{name}-sprite.png") as source:
            sprite = source.convert("RGBA")
        normal = sprite.resize(tuple(round(n/2) for n in sprite.size),Image.Resampling.LANCZOS)
        normal.save(folder/f"{name}-32.png")
        clay.thumbnail((552,334), Image.Resampling.LANCZOS)
        for im,cx,cy in [(clay,285,215),(sprite,150,440),(normal,425,440)]:
            page.paste(im,(x+cx-im.width//2,y+cy-im.height//2),im)
        draw.line((x+18,y+382,x+552,y+382),fill="#43494e")
        for dx,res in [(109,64),(384,32)]:
            label(x+dx,y+496,f"{res} px/tile",15,"#b6c4ce")
    page.save(folder/"pipe-review.png")


if __name__ == "__main__":
    sheet()
