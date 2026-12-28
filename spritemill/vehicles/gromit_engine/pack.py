"""Pack Blender --sheet outputs and install the playtest sheets."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from core.sprites import resize_sprite

SOURCE = ROOT / ".preview/gromit-engine"
DEST = ROOT.parents[1] / "mods/gromit-engine/graphics/handcar"


def shadow(path):
    mask = Image.new("L", (1152, 960))
    draw = ImageDraw.Draw(mask)
    for polygon in json.loads(path.read_text()):
        if len(polygon) >= 3:
            draw.polygon([(448 + x*128, 480 + y*128) for x,y in polygon], fill=255)
    result = Image.new("RGBA", mask.size)
    result.putalpha(mask)
    return resize_sprite(result, (576,480))


def pack():
    DEST.mkdir(parents=True, exist_ok=True)
    review = Image.new("RGBA", (4*320, 2*304), "#858585")
    for page in range(8):
        body = Image.new("RGBA", (480*4,576*8))
        shade = Image.new("RGBA", (576*4,480*8))
        for slot in range(32):
            index = page*32+slot
            path = SOURCE / f"aligned-{index:03}.png"
            frame = Image.open(path)
            cast = shadow(path.with_suffix(".json"))
            assert frame.mode == "RGBA" and frame.size == (480,576)
            for sheet, image in ((body,frame),(shade,cast)):
                w,h = image.size
                l,t,r,b = image.getbbox()
                assert min(l,t,w-r,h-b) >= 4, (index,image.getbbox())
                sheet.paste(image, (slot%4*w, slot//4*h))
            if slot == 0:
                tile = Image.new("RGBA",(640,608))
                cast.putalpha(cast.getchannel("A").point(lambda a:a*.5))
                tile.alpha_composite(cast,(96,112))
                tile.alpha_composite(frame,(80,0))
                review.alpha_composite(resize_sprite(tile,(320,304)),(page%4*320,page//4*304))
        for name,sheet in (("body",body),("shadow",shade)):
            sheet.save(DEST / f"{name}-{page+1}.png", compress_level=3)
    review.save(SOURCE / "directions.png")


if __name__ == "__main__":
    pack()
