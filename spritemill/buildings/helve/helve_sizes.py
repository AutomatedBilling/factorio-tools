"""Build the in-game size comparison directly from the V2 Blender passes."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import MOD_ROOT, PREVIEW, PREVIEW_MOD

from shutil import copy2
from core.sprites import resize_sprite
from PIL import Image
source=PREVIEW / 'one-tile'/'v2'
dest=MOD_ROOT/'graphics'/'entity'/'helve'
def frame(filename,crop):
    img=Image.open(source/filename).convert('RGBA').crop(crop)
    profile = "Helve idle" if filename == "idle.png" else "Helve motion"
    out=resize_sprite(img, (192,272), legacy=profile)
    x,y,r,b=out.getchannel('A').point(lambda v:255 if v>=128 else 0).getbbox()
    assert r-x<=128 and 230<=b<=235 and y>0,(x,y,r,b)
    return out
still=frame('idle.png',(6,84,486,564))
sheet=Image.new('RGBA',(1536,1632))
for i in range(48):
    im=frame(f'frame-{i:02}.png',(5,67,389,451))
    sheet.paste(im,(i%8*192,i//8*272))
# The external preview mod is outside this repository. Keep its adapter here.
mod=MOD_ROOT
if not (mod/'info.json').is_file():
    raise FileNotFoundError(f'Expected the installed preview mod at {mod}')
dest.mkdir(parents=True,exist_ok=True)
copy2(PREVIEW_MOD/'helve-preview.lua',mod/'helve-preview.lua')
copy2(source/'shadow-64.png',dest/'shadow-64.png')
still.save(dest/'idle-tall.png')
sheet.save(dest/'working-tall.png')
print('48 frames and idle checked',sheet.size)
