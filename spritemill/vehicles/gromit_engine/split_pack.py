"""Pack separate body and native wheel layers, including their own cast shadows."""
import json
from PIL import Image, ImageDraw
from core.sprites import resize_sprite
from .pack import SOURCE, DEST
import sys


def pack_couplers(target, count):
    # Composite the shadow into the conditional overlay so both vanish together.
    for page in range(4):
        atlas = Image.new("RGBA",(2048,2048))
        for slot in range(64):
            i = (page*64+slot) // (256//count) * (256//count)
            path = SOURCE/"split"/f"coupler-{i:03}.png"
            mask = Image.new("L",(512,512))
            draw = ImageDraw.Draw(mask)
            for poly in json.loads(path.with_suffix(".json").read_text()):
                if len(poly)>=3:
                    draw.polygon([(256+x*128,288+y*128) for x,y in poly],fill=100)
            frame = Image.new("RGBA",mask.size)
            frame.putalpha(mask)
            frame = resize_sprite(frame,(256,256))
            frame.alpha_composite(Image.open(path))
            l,t,r,b = frame.getbbox()
            assert min(l,t,256-r,256-b)>=1,(i,frame.getbbox())
            atlas.paste(frame,(slot%8*256,slot//8*256))
        atlas.save(target/f"coupler-{page+1}.png",compress_level=3)


def pack(target, count=256, wheels_only=False, nap=False):
    target.mkdir(exist_ok=True,parents=True)
    if not nap or count < 256:
        pack_couplers(target,count)
    for part, name, w,h,sw,sh,sx in (
            ("body","body",480,576,576,480,224),
            ("wheel","bogie",256,256,320,256,144)):
        if wheels_only and part=="body":
            continue
        if nap and count == 256 and part == "wheel":
            continue
        source = SOURCE / "nap-cpu" if nap and part == "body" else SOURCE
        for page in range(count//32):
            color = Image.new("RGBA",(w*4,h*8))
            shadow = Image.new("RGBA",(sw*4,sh*8))
            for slot in range(32):
                i = (page*32+slot)*(256//count)
                path = source/"split"/f"{part}-{i:03}.png"
                image = Image.open(path)
                assert image.size == (w,h)
                mask = Image.new("L",(2*sw,2*sh))
                draw = ImageDraw.Draw(mask)
                for poly in json.loads(path.with_suffix(".json").read_text()):
                    if len(poly)>=3:
                        draw.polygon([(2*sx+x*128,sh+y*128) for x,y in poly],fill=255)
                cast = Image.new("RGBA",mask.size)
                cast.putalpha(mask)
                cast = resize_sprite(cast,(sw,sh))
                for frame,sheet in ((image,color),(cast,shadow)):
                    a,b = frame.size
                    l,t,r,d = frame.getbbox()
                    assert min(l,t,a-r,b-d)>=4,(part,i,frame.getbbox())
                    sheet.paste(frame,(slot%4*a,slot//4*b))
            color.save(target/f"{name}-{page+1}.png",compress_level=3)
            key = "shadow" if part=="body" else "bogie-shadow"
            shadow.save(target/f"{key}-{page+1}.png",compress_level=3)


if __name__=="__main__":
    trial = "--trial" in sys.argv
    pack(SOURCE/"trial/graphics/handcar" if trial else DEST,32 if trial else 256,
         "--wheels-only" in sys.argv, nap="--nap" in sys.argv)
