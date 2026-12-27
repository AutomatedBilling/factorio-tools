"""Package the H1d Blender passes. Run after helve_mill.py -- work still."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import PREVIEW

from PIL import Image, ImageChops
import json
from core.sprites import resize_sprite
p=PREVIEW / 'one-tile'/'v2'
def load(name):
    return Image.open(p/(name+'.png')).convert('RGBA')
def scale(im,size):
    return resize_sprite(im, size)
def check(im):
    x,y,r,b=im.getbbox()
    assert x>0 and y>0 and r<im.width and b<im.height,(x,y,r,b)
# 256 pixels/tile. Local tile center (192,264), frame 384x384.
frames=[load(f'frame-{i:02}').crop((5,67,389,451)) for i in range(48)]
for f in frames:
    check(f)
idle=load('idle').crop((6,84,486,564))
check(idle)
idle.save(p/'still.png')
scale(idle,(96,96)).save(p/'idle-64.png')
sheet=Image.new('RGBA',(96*8,96*6))
for i,f in enumerate(frames):
    sheet.paste(scale(f,(96,96)),(i%8*96,i//8*96))
sheet.save(p/'working.png')
# Compare loop seam against adjacent steps, excluding transparent RGB.
def delta(a,b):
    diff=ImageChops.difference(a.convert('RGB'),b.convert('RGB')).convert('L')
    return sum(i*c for i,c in enumerate(diff.histogram()))
steps=[delta(frames[i-1],f) for i,f in enumerate(frames)]
print('seam / max / distinct',steps[0],max(steps),len(set(f.tobytes() for f in frames)))
shadow=load('shadow')
print('shadow bounds',shadow.getbbox())
# Shadow origin (256,459). Use the alpha from Cycles' shadow catcher.
alpha=shadow.getchannel('A').point(lambda a: max(0,min(135,(a-65)*2)))
shade=Image.new('RGBA',shadow.size,(8,6,5,0))
shade.putalpha(alpha)
shade=shade.crop((64,195,704,579))
scale(shade,(160,96)).save(p/'shadow-64.png')
def preview(f):
    bg=Image.new('RGBA',(560,384),'#60635A')
    bg.alpha_composite(shade)
    bg.alpha_composite(f)
    return bg.convert('RGB')
views=[preview(f) for f in frames]
palette=views[0].quantize(256)
def loop(images,name):
    gif=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
    gif[0].save(p/name,save_all=True,append_images=gif[1:],duration=50,loop=0,optimize=False)
    assert Image.open(p/name).n_frames==48
loop(views,'helve-mill.gif')
loop([scale(im,(140,96)) for im in views],'game-size.gif')
strip=Image.new('RGB',(4*280,192))
for i,n in enumerate((5,12,15,36)):
    strip.paste(scale(views[n],(280,192)),(280*i,0))
strip.save(p/'poses.png')
(p/'layout.json').write_text(json.dumps(dict(tile_pixels=64,scale=.5,
    working=dict(file='working.png',width=96,height=96,frame_count=48,line_length=8,
                 animation_speed=1/3,shift=[0,-.28125]),
    idle=dict(file='idle-64.png',width=96,height=96,shift=[0,-.28125]),
    shadow=dict(file='shadow-64.png',width=160,height=96,shift=[.5,-.28125],draw_as_shadow=True)),indent=2))
from zipfile import ZipFile,ZIP_DEFLATED
with ZipFile(p/'helve-sprites.zip','w',ZIP_DEFLATED) as archive:
    for file in ['idle-64.png','working.png','shadow-64.png','layout.json']:
        archive.write(p/file,file)

with ZipFile(p/'helve-sprites.zip') as archive:
    assert archive.testzip() is None
for file in ('shadow-64.png','idle-64.png','working.png'):
    im=Image.open(p/file)
    check(im)
    print(file,im.size,im.getbbox())

# Two synchronized detail crops for checking the wear streak and shaft index.
details=[]
for view in views:
    detail=Image.new('RGB',(588,288),'#232323')
    for x,rect in [(0,(157,63,253,159)),(300,(204,197,300,293))]:
        detail.paste(scale(view.crop(rect),(288,288)),(x,0))
    details.append(detail)
loop(details,'drive-detail.gif')
for name,rect in [('roll',(193,103,218,121)),('bolt',(227,248,241,264))]:
    changes=[delta(v.crop(rect),views[0].crop(rect)) for v in views[1:]]
    print(name,'peak mean pixel change',max(changes)/((rect[2]-rect[0])*(rect[3]-rect[1])))
    assert max(changes)>1500
