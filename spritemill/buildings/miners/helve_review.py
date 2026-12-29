"""Local review only. Run python -m buildings.miners.helve_review after Blender."""
from PIL import Image, ImageDraw, ImageFont
from core.paths import PREVIEW
from core.preview import paste_entity, ENTITIES, REFERENCES
from core.sprites import resize_sprite

out = PREVIEW / "helve-miner"
names = ["A   /   Trip hammer", "B   /   Mine headframe", "C   /   Forge press"]
ink = "#ece7d9"
gold = "#e9b666"


def label(canvas, xy, text, size, fill=ink):
    font = ImageFont.truetype("segoeuib.ttf", size)
    ImageDraw.Draw(canvas).text(xy, text, font=font, fill=fill, anchor="mm")


def place(canvas, center, stem, ppt):
    for suffix in ("-shadow", ""):
        im = Image.open(out / (stem + suffix + ".png")).convert("RGBA")
        if suffix:
            im.putalpha(im.getchannel("A").point(lambda a: 133 if a > 110 else 0))
        im = resize_sprite(im,(4*ppt,4*ppt))
        dx = round(.875*ppt) if suffix else 0
        canvas.alpha_composite(im, (center[0]+dx-2*ppt,center[1]-2*ppt))


sheet = Image.new("RGBA",(1700,910),"#191e22")
small = Image.new("RGBA",(496,264),"#21282d")
for i,name in enumerate(names):
    label(sheet,(288+512*i,39),name,24)
    label(small,(80+i*112,19),name[0],14,gold)
label(small,(416,19),"Burner drill",13)
for j,pose in enumerate(("lift","strike")):
    y = 331+419*j
    ImageDraw.Draw(sheet).rectangle((0,y-259,1699,y+138),fill=("#30393f","#2b3339")[j])
    label(sheet,(56,y-48),pose.upper(),16,gold)
    for i,key in enumerate("ABC"):
        stem = key+"-"+pose
        place(sheet,(258+i*512,y),stem,152)
        place(small,(80+i*112,88+j*110),stem,32)
    stock = Image.new("RGBA",(256,224))
    ref,cs,ss = REFERENCES["miner"][0]
    paste_entity(stock,(128,112),ENTITIES/ref,ref,cs,ss)
    small.alpha_composite(resize_sprite(stock,(128,112)),(352,32+j*110))
sheet.save(out/"studies.png")
small.save(out/"scale.png")

if (out/"G-strike-shadow.png").exists():
    pair = Image.new("RGBA",(1060,606),"#292f34")
    scale = Image.new("RGBA",(336,125),"#292f34")
    for i,pose in enumerate(("lift","strike")):
        x = 265+530*i
        label(pair,(x,33),("FULL LIFT","GROUND CONTACT")[i],18,gold)
        raw = Image.open(out/f"G-{pose}.png").convert("RGBA")
        pair.alpha_composite(raw.crop((247,110,777,650)),(x-265,60))
        place(scale,(40+112*i,71),"G-"+pose,32)
    scale.alpha_composite(resize_sprite(stock,(128,112)),(209,15))
    pair.save(out/"geared.png")
    scale.save(out/"geared-scale.png")



if (out/"R-strike-shadow.png").exists():
    comparison = Image.new("RGBA",(1320,480),"#292f34")
    for x,name in [(170,"Previous"),(594,"Burner drill"),(1018,"30° clockwise")]:
        label(comparison,(x,34),name,22)
    for x,key,offset in [(170,"G",0),(1018,"R",86)]:
        place(comparison,(x,255+offset),key+"-strike",128)
    comparison.alpha_composite(resize_sprite(stock,(512,448)),(338,31))
    ImageDraw.Draw(comparison).line((24,397,1296,397),fill=gold,width=1)
    comparison.save(out/"angle.png")

if (out/"M-strike-shadow.png").exists():
    # Same visual origin for both poses. Yellow guide is the nominal 2x2 footprint.
    review = Image.new("RGBA",(1220,660),"#262b30")
    for i,pose in enumerate(("strike","lift")):
        x,y = 310+i*600,356
        label(review,(x,37),("GROUND CONTACT","FULL LIFT")[i],19)
        art = Image.open(out/f"M-{pose}.png").convert("RGBA")
        review.alpha_composite(art.crop((224,96,800,720)),(x-288,y+86-416))
        draw = ImageDraw.Draw(review)
        draw.rectangle((x-256,y-256,x+256,y+256),outline="#b69a4c",width=1)
        for sx in (-1,1):
            for sy in (-1,1):
                u,v = x+sx*256,y+sy*256
                draw.line([(u-sx*32,v),(u,v),(u,v-sy*32)],fill="#ffda58",width=4)
    review.save(out/"anchored.png")

for key,stem in [("W","rain-steel"),("D","dark-bands")]:
    if not (out/f"{key}-strike.png").exists():
        continue
    raw = Image.open(out/f"{key}-strike.png").convert("RGBA")
    detail = Image.new("RGBA",(500,560),"#282b2d")
    detail.alpha_composite(raw,(-262,-96))
    detail.save(out/f"{stem}.png")
    sizes = Image.new("RGBA",(466,286),"#404336")
    for ppt,x,y in [(64,100,96),(32,100,232)]:
        # Ground-contact geometry and its shadow are identical to the approved clay.
        shadow = Image.open(out/"M-strike-shadow.png").convert("RGBA")
        shadow.putalpha(shadow.getchannel("A").point(lambda a: 133 if a>110 else 0))
        for layer,dx in [(shadow,.875),(raw,0)]:
            sizes.alpha_composite(resize_sprite(layer,(4*ppt,4*ppt)),
                (x+round((dx-2)*ppt),y+round((10.75/32-2)*ppt)))
        sizes.alpha_composite(resize_sprite(stock,(4*ppt,round(3.5*ppt))),(350-2*ppt,y-round(1.75*ppt)))
    sizes.save(out/f"{stem}-scale.png")

if (out/"dark-bands.png").exists():
    pair = Image.new("RGBA",(1000,600),"#282b2d")
    for i,(stem,title) in enumerate([("rain-steel","PREVIOUS"),("dark-bands","DARK BANDS  /  DEEPER SHADOWS")]):
        pair.alpha_composite(Image.open(out/f"{stem}.png"),(500*i,40))
        label(pair,(250+500*i,32),title,17)
    pair.save(out/"lighting.png")
