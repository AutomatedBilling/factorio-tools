"""Build temporary W1 animation atlases and review them inside Factorio."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import PREVIEW

import shutil
from PIL import Image, ImageChops
from core.sprites import shadow_to_black, resize_sprite

OUT = PREVIEW / "wood-mills"/("quick" if "fast" in sys.argv else "motion-v2")
N=120
SIZE=(384,512)


def pack():
    for key in ("birch","oak","shadow"):
        atlas=Image.new("RGBA",(384*12,512*10))
        for i in range(N):
            def frame(kind):
                with Image.open(OUT/f"{kind}-{i:04}.png") as raw:
                    return resize_sprite(raw.convert("RGBA"), SIZE, legacy="W1 motion")
            image=shadow_to_black(frame("ground"),frame("birch")) if key=="shadow" else frame(key)
            x,y,r,b=image.getbbox()
            assert min(x,y,384-r,512-b)>0
            atlas.paste(image,(384*(i%12),512*(i//12)))
        atlas.save(OUT/f"{key}.png",compress_level=2)


def install_test(mod):
    for key in ("birch","oak","shadow"):
        shutil.copy2(OUT/f"{key}.png",mod/f"{key}.png")
    with (mod/"data.lua").open("a",encoding="utf8") as f:
        f.write("""
for _,wood in ipairs({"birch","oak"}) do
  local function layer(file,shadow)
    return {filename="__spritemill-preview__/"..file..".png", width=384,height=512,
      line_length=12,frame_count=120,animation_speed=1/3,scale=0.5,
      shift={0,-1.32},draw_as_shadow=shadow}
  end
  data:extend{{type="animation",name="w1-"..wood,layers={layer(wood,false),layer("shadow",true)}}}
end
""")

def scenario(test):
    return test.replace('  log("W1 placement passed")','''  for i,k in ipairs({"birch","oak"}) do
    local pos=row[i].position
    rendering.draw_animation{animation="w1-"..k,surface=s,target={pos.x,pos.y+6},render_layer="object"}
  end
  log("W1 placement passed")''').replace('e.tick==40','e.tick>=60 and e.tick<420 and e.tick%3==0').replace('65,-0.6','65,5.4').replace('"W1-game-"..zoom','"W1-"..zoom.."-"..e.tick')


def capture(root):
    for zoom in (1,2):
        frames=[]
        for i in range(N):
            img=Image.open(root/"script-output"/f"W1-{zoom}-{60+i*3}.png").convert("RGB")
            frames.append(img)
        # One palette fixes stationary terrain colors throughout the loop.
        palette=frames[0].quantize(256)
        frames=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
        frames[0].save(OUT/f"W1-{zoom}x.gif",save_all=True,append_images=frames[1:],
                       loop=0,duration=50,optimize=False)


if __name__=="__main__":
    pack()
