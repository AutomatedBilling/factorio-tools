"""Install the stills rendered by watermill_game.py in Spritemill Preview."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import MOD_ROOT, PREVIEW, PREVIEW_MOD

from PIL import Image
from core.sprites import shadow_to_black, resize_sprite

raw = PREVIEW / "wood-mills"
out = MOD_ROOT / "graphics/entity/watermill"
out.mkdir(parents=True,exist_ok=True)
for name in ("birch","oak","shadow"):
    if name == "shadow":
        image = shadow_to_black(Image.open(raw/"ground.png"),Image.open(raw/"birch-raw.png"))
    else:
        image = Image.open(raw/(name+"-raw.png"))
        icon = image.crop(image.getbbox())
        icon.thumbnail((64,64),Image.Resampling.LANCZOS)
        tile = Image.new("RGBA",(64,64))
        tile.paste(icon,((64-icon.width)//2,(64-icon.height)//2))
        tile.save(out/(name+"-icon.png"))
    x,y,r,b = image.getbbox()
    print(name,x,y,r,b)
    assert min(x,y,image.width-r,image.height-b)>0
    resize_sprite(image, (384,512), legacy="W1 still").save(out/(name+".png"))
lua = "watermill-preview.lua"
(MOD_ROOT/lua).write_bytes((PREVIEW_MOD/lua).read_bytes())
for file,hook in (("data.lua","register"),("control.lua","commands")):
    p = MOD_ROOT/file
    call = f'require("watermill-preview").{hook}()'
    if call not in p.read_text(encoding="utf8"):
        with p.open("a",encoding="utf8") as f:
            f.write("\n"+call+"\n")
