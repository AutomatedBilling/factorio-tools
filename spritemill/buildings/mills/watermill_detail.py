"""Create a full-resolution side-by-side view of the rendered W1 cycle."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from buildings.mills.watermill_review import OUT, N
from PIL import Image, ImageDraw, ImageFont

frames=[]
font=ImageFont.truetype("segoeuib.ttf",17)
for i in range(N):
    canvas=Image.new("RGB",(768,374),"#343738")
    for x,key,label in [(0,"birch","Figured Birch"),(384,"oak","Smoked Oak")]:
        im=Image.open(OUT/f"{key}-{i:04}.png").convert("RGBA").crop((96,132,480,478))
        canvas.paste(im,(x,0),im)
        ImageDraw.Draw(canvas).text((x+192,349),label,font=font,fill="#f6e4c5",anchor="mm")
    frames.append(canvas)
palette=frames[0].quantize(256)
frames=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
frames[0].save(OUT/"W1-detail.gif",save_all=True,append_images=frames[1:],loop=0,duration=50,optimize=False)

# Magnified review of the moving runner beneath the fixed feed hopper.
stones = [im.crop((201,12,369,192)).resize((336,360),Image.Resampling.LANCZOS)
          for im in [frame.convert("RGB") for frame in frames]]
stones[0].save(OUT/"W1-runner.gif",save_all=True,append_images=stones[1:],
               loop=0,duration=50,optimize=False)
