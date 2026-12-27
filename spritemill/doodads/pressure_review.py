"""Run python -m doodads.pressure_review after plain and pressure renders."""
from PIL import Image, ImageDraw, ImageFont
from doodads.bellows_gallery import read, save_loop, check, source, kinds
from core.sprites import opaque_bbox, downsample, finish_color, resize_sprite

out = source.parent/"pressure"
font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",18)
bg = (84,88,90)


def sample(kind,i):
    with Image.open(out/kind/f"{i:02d}.png") as img:
        assert img.mode=="RGBA"
        a,b,c,d = opaque_bbox(img)
        assert 96<a<c<672 and 184<b<d<584
        return img.crop((96,184,672,584))


def export():
    combined = [Image.new("RGB",(1092,299),(30,34,37)) for _ in range(40)]
    small = [Image.new("RGB",(432,100),bg) for _ in range(40)]
    for col,kind in enumerate(kinds):
        frames = []
        poses = Image.new("RGB",(1164,908))
        for i,canvas in enumerate(combined):
            base,trial = read(kind,i,source.parent/"plain"),sample(kind,i)
            assert opaque_bbox(base)[0]==opaque_bbox(trial)[0]
            view = Image.new("RGB",(1164,454),(30,34,37))
            draw = ImageDraw.Draw(view)
            for j,(frame,title) in enumerate(((base,"Original"),(trial,"Approved pressure motion"))):
                x = 6+j*580
                draw.text((x+288,23),title,font=font,anchor="mm",fill="#eee8dd")
                draw.rectangle((x,48,x+575,447),fill=bg)
                view.paste(frame,(x,48),frame)
            frames.append(view)
            if i in (10,30):
                y = 0 if i==10 else 454
                poses.paste(view,(0,y))
                title = "Closing / outward" if i==10 else "Opening / inward"
                ImageDraw.Draw(poses).text((582,y+23),title,font=font,anchor="mm",fill="#f1c184")
            tile = finish_color(downsample(trial), screen_grain=False)
            small[i].paste(tile,(144*col,0),tile)
            ImageDraw.Draw(canvas).text((182+364*col,21),kind.title(),font=font,anchor="mm",fill="#eee8dd")
            canvas.paste(resize_sprite(view.crop((586,48,1162,448)),(360,250)),(2+364*col,44))
        poses.save(out/kind/"midstroke.png")
        save_loop(frames,out/kind/"comparison.gif")
        check(out/kind/"comparison.gif")
    for name,seq in (("all",combined),("game-size",small)):
        save_loop(seq,out/f"{name}.gif")
        check(out/f"{name}.gif")


if __name__=="__main__":
    export()
