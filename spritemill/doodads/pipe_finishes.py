"""Run python -m doodads.pipe_finishes for a matched still comparison."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.paths import BLENDER, PREVIEW
from doodads.pipe_studies import studies
from doodads.pipes import FINISHES

NAMES = ("pipe-return", "pipe-wrap", "pipe-boiler", "pipe-elbows")
OUT = PREVIEW / "doodads" / "pipe-finishes"


def render_set(folder):
    from doodads.render import render
    for finish in FINISHES:
        parts = studies(finish)
        for name in NAMES:
            target = folder / finish / name
            target.mkdir(parents=True)
            render(parts[name], target, 1)


def sheet():
    from PIL import Image, ImageDraw, ImageFont

    names = ("Return loop", "Wraparound", "Boiler hatch", "Cast and swept elbows")
    page = Image.new("RGB", (1536, 1960), "#191d21")
    draw = ImageDraw.Draw(page)
    for col, key in enumerate(FINISHES):
        x = 264 + col*504
        title = key.replace("-", " ").title()
        draw.text((x, 42), title, "#f4f2ed", ImageFont.truetype("segoeuib.ttf", 30), anchor="mm")
        for row, name in enumerate(NAMES):
            y = 84 + row*468
            draw.rounded_rectangle((x-246, y, x+246, y+456), 10, "#393e42")
            draw.text((x, y+23), names[row], "#dbe0e3",
                      ImageFont.truetype("segoeui.ttf", 19), anchor="mm")
            with Image.open(OUT/key/f"{name}.png") as source:
                close = source.convert("RGBA")
            with Image.open(OUT/key/f"{name}-sprite.png") as source:
                sprite = source.convert("RGBA")
            normal = sprite.resize(tuple(round(v/2) for v in sprite.size), Image.Resampling.LANCZOS)
            normal.save(OUT/key/f"{name}-32.png")
            close.thumbnail((480, 288), Image.Resampling.LANCZOS)
            for im, cx, cy in ((close,x,y+182),(sprite,x-104,y+385),(normal,x+104,y+385)):
                page.paste(im, (cx-im.width//2,cy-im.height//2), im)
            draw.line((x-225,y+328,x+225,y+328), fill="#52585c")
            for dx, size in ((-104,64),(104,32)):
                draw.text((x+dx,y+440), f"{size} px/tile", "#bec8ce",
                          ImageFont.truetype("segoeui.ttf", 15), anchor="mm")
    page.save(OUT/"comparison.png")
    for row, name in enumerate(NAMES):
        strip = Image.new("RGB", (1536,552))
        strip.paste(page.crop((0,0,1536,84)))
        strip.paste(page.crop((0,84+row*468,1536,552+row*468)), (0,84))
        strip.save(OUT/f"{name}-comparison.png")


def main():
    from doodads.__main__ import acquire_blender_lock, release_blender_lock, finish
    with TemporaryDirectory() as temp:
        acquire_blender_lock()
        try:
            subprocess.run([str(BLENDER), "--background", "--factory-startup",
                            "--python-exit-code", "1", "--python", __file__, "--", temp],
                           check=True)
        finally:
            release_blender_lock()
        for key in FINISHES:
            for name in NAMES:
                finish(Path(temp)/key/name, 1, OUT/key, name)
    sheet()


if __name__ == "__main__":
    if "--background" in sys.argv:
        render_set(Path(sys.argv[-1]))
    else:
        main()
