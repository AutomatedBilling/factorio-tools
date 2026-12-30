"""Pack the bronze Helve miner south close-up into a shareable GIF."""
from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from buildings.miners.helve_animation import shadow
from core.paths import PREVIEW

OUT = PREVIEW / "bronze-helve-miner" / "closeup"
FRAMES = OUT / "south" / "motion"
SIZE = 2048
COUNT = 40
PAD = 48
BACKGROUND = "#46483d"


def union_box():
    boxes = []
    for i in range(COUNT):
        color = Image.open(FRAMES / f"frame-{i:02}.png").convert("RGBA")
        boxes.append(color.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox())
        shade = shadow(i, FRAMES, SIZE)
        boxes.append(shade.getchannel("A").getbbox())
    left = max(0, min(box[0] for box in boxes) - PAD)
    top = max(0, min(box[1] for box in boxes) - PAD)
    right = min(SIZE, max(box[2] for box in boxes) + PAD)
    bottom = min(SIZE, max(box[3] for box in boxes) + PAD)
    return left, top, right, bottom


def pack():
    crop = union_box()
    frames = []
    for i in range(COUNT):
        color = Image.open(FRAMES / f"frame-{i:02}.png").convert("RGBA")
        color.putalpha(color.getchannel("A").point(lambda a: a if a > 12 else 0))
        cast = shadow(i, FRAMES, SIZE)
        cast.putalpha(cast.getchannel("A").point(lambda a: round(a * .55)))
        canvas = Image.new("RGBA", (SIZE, SIZE), BACKGROUND)
        canvas.alpha_composite(cast)
        canvas.alpha_composite(color)
        frames.append(canvas.crop(crop).convert("RGB"))
    sample = Image.new("RGB", (frames[0].width, frames[0].height * 5))
    for j, i in enumerate((0, 10, 22, 28, 31)):
        sample.paste(frames[i], (0, j * frames[0].height))
    palette = sample.quantize(256, method=Image.Quantize.MAXCOVERAGE)
    views = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    gif = OUT / "bronze-helve-miner-closeup.gif"
    views[0].save(gif, save_all=True, append_images=views[1:], duration=50, loop=0, optimize=False)
    frames[0].save(OUT / "bronze-helve-miner-closeup.png")
    print("wrote", gif, frames[0].size, "crop", crop)


if __name__ == "__main__":
    pack()
