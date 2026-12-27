"""Pack Mint passes for the preview mod and produce local review media."""
from shutil import copyfile
from doodads.bellows_gallery import save_loop
from PIL import Image
from core.paths import MOD_ROOT, PREVIEW, PREVIEW_MOD
from core.sprites import resize_sprite, shadow_to_black, opaque_bbox, finish_color, make_icon

folder = PREVIEW/"altar/mint-working"
target = MOD_ROOT/"graphics/entity/mint-working"


def pack():
    target.mkdir(exist_ok=True)
    frames = []
    atlases = [Image.new("RGBA",(256*8,224*5)) for _ in range(2)]
    for i in range(40):
        color, ground = [Image.open(folder/f"{key}-{i:02}.png").convert("RGBA")
                         for key in ("color","shadow")]
        assert color.size == ground.size == (768,768)
        raw = resize_sprite(color,(384,384))
        shade = shadow_to_black(resize_sprite(ground,raw.size),raw)
        for j, layer in enumerate((finish_color(raw, screen_grain=False),shade)):
            x,y,r,b = opaque_bbox(layer,16)
            assert 88<x<r<344 and 48<y<b<272, (i,j,x,y,r,b)
            tile = layer.crop((88,48,344,272))
            atlases[j].paste(tile, (256*(i%8),224*(i//8)))
            if i==0:
                tile.save(target/("idle-shadow.png" if j else "idle.png"))
                if not j:
                    make_icon(layer).save(target/"icon.png")
        bg = Image.new("RGBA",color.size,"#52595a")
        shade = shadow_to_black(ground,color)
        shade.putalpha(shade.getchannel("A").point(lambda a:a*.5))
        bg.alpha_composite(shade)
        bg.alpha_composite(color)
        frames.append(bg.crop((152,94,682,550)).convert("RGB"))
    for atlas,key in zip(atlases,("working","working-shadow")):
        atlas.save(target/f"{key}.png")
    for i,key in ((0,"idle"),(20,"lit")):
        frames[i].save(folder/f"{key}.png")
    save_loop(frames, folder/"mint.gif")
    with Image.open(folder/"mint.gif") as gif:
        assert gif.n_frames==40
    copyfile(PREVIEW_MOD/"altar-preview.lua",MOD_ROOT/"altar-preview.lua")


if __name__=="__main__":
    pack()
