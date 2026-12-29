"""Pack the original V loop or the four Q facings with one origin per layer."""
import struct
from PIL import Image, ImageDraw
from core.paths import PREVIEW
from core.sprites import resize_sprite

OUT = PREVIEW/"helve-miner"
FACINGS = ("south","west","north","east")
COUNT, CELL, COLS = 40, 256, 8


def shadow(i,folder,size):
    # Blender writes NumPy v1 arrays of projected triangle coordinates.
    with (folder/f"ground-{i:02}.npy").open("rb") as stream:
        assert stream.read(8) == b"\x93NUMPY\x01\x00"
        header = stream.read(int.from_bytes(stream.read(2),"little"))
        assert b"'<i2'" in header and b"False" in header
        mask = Image.new("L",(size,size))
        draw = ImageDraw.Draw(mask)
        for triangle in struct.iter_unpack("<6h",stream.read()):
            draw.polygon(triangle,fill=255)
    shade = Image.new("RGBA",mask.size)
    shade.putalpha(mask)
    return shade


def box(i):
    x,y = i%COLS*CELL, i//COLS*CELL
    return x,y,x+CELL,y+CELL


def pack(out=OUT):
    raw_dir = out/"motion"
    side = 768 if out == OUT else 512
    for name in ("working","working-shadow"):
        sheet = Image.new("RGBA",(COLS*CELL,COUNT//COLS*CELL))
        for i in range(COUNT):
            if name == "working":
                raw = Image.open(raw_dir/f"frame-{i:02}.png").convert("RGBA")
                raw.putalpha(raw.getchannel("A").point(lambda a:a if a>12 else 0))
                x,y,r,b = raw.getchannel("A").getbbox()
                if side==768:
                    assert x>192 and r<576 and y>48 and b<576,(i,x,y,r,b)
            else:
                raw = shadow(i,raw_dir,side)
            assert raw.size == (side,side)
            sprite = resize_sprite(raw,(CELL,CELL))
            x,y,r,b = sprite.getchannel("A").getbbox()
            assert min(x,y,CELL-r,CELL-b)>0
            sheet.paste(sprite,box(i))
            if i==0:
                sprite.save(out/("idle.png" if name=="working" else "shadow.png"))
        sheet.save(out/f"{name}.png")


def directions():
    """Compare all orientations from the actual game atlases at identical scale."""
    sheets = {}
    for facing in FACINGS:
        folder = OUT/facing
        pack(folder)
        sheets[facing] = [Image.open(folder/f"{name}.png") for name in ("working","working-shadow")]
    frames = []
    for i in range(COUNT):
        canvas = Image.new("RGBA",(608,480),"#46483d")
        for j,(body,shadow_sheet) in enumerate(sheets.values()):
            x,y = (j%2)*304+90,(j//2)*240+148
            if FACINGS[j] == "north":
                y -= 10  # Five screen pixels at two atlas pixels per screen pixel.
            cast = shadow_sheet.crop(box(i))
            cast.putalpha(cast.getchannel("A").point(lambda a:round(a*.55)))
            canvas.alpha_composite(cast,(x-72,y-128))
            canvas.alpha_composite(body.crop(box(i)),(x-128,y-128))
        frames.append(canvas.convert("RGB"))
    sample = Image.new("RGB",(608,480*5))
    for j,i in enumerate((0,10,22,28,31)):
        sample.paste(frames[i],(0,j*480))
    palette = sample.quantize(256,method=Image.Quantize.MAXCOVERAGE)
    for scale,name in [(1,"four-way"),(.5,"four-way-1x")]:
        views = [resize_sprite(im,(int(608*scale),int(480*scale))).quantize(
            palette=palette,dither=Image.Dither.NONE) for im in frames]
        views[0].save(OUT/f"{name}.gif",save_all=True,append_images=views[1:],
                      duration=50,loop=0,optimize=False)
    frames[0].save(OUT/"four-way.png")


def review():
    color,shade = [Image.open(OUT/f"{name}.png") for name in ("working","working-shadow")]
    frames = []
    for i in range(COUNT):
        body,cast = color.crop(box(i)),shade.crop(box(i))
        assert not any(cast.getchannel(c).getbbox() for c in "RGB")
        cast.putalpha(cast.getchannel("A").point(lambda a:round(a*.55)))
        canvas = Image.new("RGBA",(248,184),"#46483d")
        canvas.alpha_composite(cast,(-14,-14))
        canvas.alpha_composite(body,(-70,-14))
        frames.append(canvas.convert("RGB"))
    sample = Image.new("RGB",(248,184*COUNT))
    for i,frame in enumerate(frames):
        sample.paste(frame,(0,i*184))
    palette = sample.quantize(256,method=Image.Quantize.MAXCOVERAGE)
    for stem,size in [("cycle",(496,368)),("game-size",(124,92))]:
        images = [resize_sprite(f,size).quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
        images[0].save(OUT/f"{stem}.gif",save_all=True,append_images=images[1:],loop=0,duration=50,optimize=False)
    sheet = Image.new("RGB",(248*4,184*2))
    for k,i in enumerate([0,14,28,30,31,32,34,39]):
        sheet.paste(frames[i],(248*(k%4),184*(k//4)))
    sheet.save(OUT/"motion-check.png")


if __name__ == "__main__":
    pack()
    review()
