"""Local clay comparison. Keep the stock reference in ignored preview space."""
from PIL import Image, ImageDraw, ImageFont
from core.paths import PREVIEW, GAME
from core.sprites import resize_sprite, finish_color, shadow_to_black

out = PREVIEW/"altar"
sheet = Image.new("RGBA",(1136,720),"#292d30")
draw = ImageDraw.Draw(sheet)


def label(x,y,title,size,color="#efede3"):
    draw.text((x,y),title,font=ImageFont.truetype("segoeuib.ttf",size),fill=color,anchor="mm")


def place(im,x,y):
    sheet.alpha_composite(im,(x-im.width//2,y-im.height//2))


def stock():
    path = GAME/"data/base/graphics/entity/assembling-machine-1"
    ref = Image.new("RGBA",(320,320))
    for key,w,h,x,y in [("shadow",50,166,89,1),("base",198,184,0,8),("anim",140,158,0,-27)]:
        part = Image.open(path/f"assembling-machine-1-{key}.png").convert("RGBA")
        ref.alpha_composite(part.crop((0,0,w,h)),(160+x-w//2,160+y-h//2))
    return resize_sprite(ref,(160,160))


def study(key):
    raw = Image.open(out/f"{key}-raw.png").convert("RGBA")
    ground = Image.open(out/f"{key}-shadow-raw.png").convert("RGBA")
    assert raw.size == ground.size == (1536,1536)
    for px in (128,64):
        size=(6*px,)*2
        color=resize_sprite(raw,size)
        shadow=shadow_to_black(resize_sprite(ground,size),color)
        shadow.putalpha(shadow.getchannel("A").point(lambda a:a*.48))
        if px==64:
            color=finish_color(color)
        bounds=color.getchannel("A").point(lambda a:255 if a>64 else 0).getbbox()
        print(key,px,bounds)
        assert bounds[0]>0 and bounds[2]<size[0]
        if px==128:
            assert 111 < bounds[1] < bounds[3] < 531
        shadow.alpha_composite(color)
        if px==128:
            detail=shadow.crop((184,111,744,531))
            detail.save(out/f"{key}.png")
        else:
            small=resize_sprite(shadow,(192,192))
    return detail,small


label(568,531,"3 × 3     /     32 PIXELS PER TILE",18,"#dec190")
for i,(key,title) in enumerate([("mint","The mint"),("bridge","The drawbridge")]):
    x=284+568*i
    draw.rectangle((i*568+4,4,i*568+563,495),fill="#454b4e")
    label(x,43,"AC"[i]+"     "+title,28)
    detail,small=study(key)
    place(detail,x,274)
    place(small,568+i*240,620)
    label(568+i*240,693,"AC"[i],17)
place(stock(),328,613)
label(328,693,"Assembler 1",17)
sheet.convert("RGB").save(out/"comparison.png")
