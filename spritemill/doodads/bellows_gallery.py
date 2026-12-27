"""Package the three standalone examples after running plain_bellows.py."""
from PIL import Image, ImageDraw, ImageFont, ImageChops
from core.paths import PREVIEW, EXAMPLES
from core.sprites import downsample, finish_color, opaque_bbox, resize_sprite


source = PREVIEW / "doodads" / "horizontal-bellows" / "pressure"
out = EXAMPLES / "doodads"
kinds = ("square","round","hinged")
background = (84,88,90)


def read(kind, index, folder=source):
    with Image.open(folder/kind/f"{index:02d}.png") as raw:
        assert raw.mode == "RGBA" and raw.size == (768,768)
        a,b,c,d = opaque_bbox(raw)
        assert 96<a<c<672 and 184<b<d<584, (kind,index,a,b,c,d)
        return raw.crop((96,184,672,584))


def save_loop(frames, path):
    # Weight frequent tones in the dark folds over isolated specular pixels.
    w,h = frames[0].size
    strip = Image.new("RGB",(w, h*len(frames)))
    for i,frame in enumerate(frames):
        strip.paste(frame,(0,i*h))
    palette = strip.quantize(256, method=Image.Quantize.MEDIANCUT)
    indexed = [f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    indexed[0].save(path,save_all=True,append_images=indexed[1:],duration=50,
                    loop=0,optimize=False)


def check(path):
    with Image.open(path) as loop:
        assert loop.info["loop"] == 0
        duration = 0
        for i in range(loop.n_frames):
            loop.seek(i)
            duration += loop.info["duration"]
        assert duration == 2000 and loop.n_frames == 40


def gallery():
    out.mkdir(exist_ok=True, parents=True)
    overview = [Image.new("RGB",(1092,299),(30,34,37)) for _ in range(40)]
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",18)
    for column,kind in enumerate(kinds):
        name = "bellows-"+kind
        frames = []
        sheet = Image.new("RGBA",(144*8,100*5))
        for i,canvas in enumerate(overview):
            frame = read(kind,i)
            sprite = finish_color(downsample(frame), screen_grain=False)
            sheet.paste(sprite,((i%8)*144,(i//8)*100))
            solid = Image.new("RGB",frame.size,background)
            solid.paste(frame,mask=frame.getchannel("A"))
            frames.append(solid)
            x = column*364
            draw = ImageDraw.Draw(canvas)
            draw.text((x+182,21),kind.title(),font=font,anchor="mm",fill="#eee8dd")
            canvas.paste(resize_sprite(solid,(360,250)),(x+2,44))
        assert ImageChops.difference(frames[0],frames[20]).getbbox()
        sheet.save(out/f"{name}-sheet.png")
        save_loop(frames,out/f"{name}.gif")
        check(out/f"{name}.gif")
    save_loop(overview,out/"bellows.gif")
    check(out/"bellows.gif")


if __name__ == "__main__":
    gallery()
