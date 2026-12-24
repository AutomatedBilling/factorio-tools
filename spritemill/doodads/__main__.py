"""Preview a mechanism without writing to output/ or installing a mod."""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from .examples import EXAMPLES


def save_loop(images, path):
    from PIL import Image

    # Keep one palette for the whole loop, including the small polished edges.
    width, height = images[0].size
    sample = Image.new("RGB", (width, height * len(images)))
    for i, image in enumerate(images):
        sample.paste(image, (0, i * height))
    palette = sample.quantize(256, method=Image.Quantize.MAXCOVERAGE)
    frames = [image.quantize(palette=palette, dither=Image.Dither.NONE) for image in images]
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=50,
                   loop=0, optimize=False)
    print("preview", path)


def finish(folder, count, destination, name):
    from PIL import Image
    from auger_animation import window
    from sprites import downsample, finish_color

    images = []
    for i in range(count):
        with Image.open(folder / f"{i}.png") as image:
            images.append(image.convert("RGBA"))
    bounds, _ = window(images, 8, pad=24)
    destination.mkdir(parents=True, exist_ok=True)
    still = images[0].crop(bounds)
    still.save(destination / f"{name}.png")
    finish_color(downsample(still)).save(destination / f"{name}-sprite.png")
    print("preview", destination / f"{name}.png")
    if count > 1:
        loop = []
        for image in images:
            crop = image.crop(bounds)
            canvas = Image.new("RGB", crop.size, (92, 87, 74))
            canvas.paste(crop, mask=crop.getchannel("A"))
            loop.append(canvas)
        save_loop(loop, destination / f"{name}.gif")


def preview_frames(part, animate, step=32):
    """Keep 32 poses per driver turn so a multi-turn loop stays readable."""
    if not animate:
        return 1
    turns = 1
    pending = [part]
    while pending:
        current = pending.pop()
        for joint in current.joints:
            motion = joint.motion
            drive = motion if hasattr(motion, "turns") else getattr(motion, "drive", None)
            if drive is not None:
                turns = max(turns, abs(drive.turns))
            pending.append(joint.child)
    return step * turns


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", choices=EXAMPLES, nargs="?")
    parser.add_argument("--list", action="store_true", help="list preview names without Blender")
    parser.add_argument("--animate", action="store_true", help="also render a looping animation")
    args = parser.parse_args()
    if args.list:
        print(*EXAMPLES, sep="\n")
        return
    if not args.name:
        parser.error("choose a mechanism or use --list")

    from make import BLENDER, PREVIEW

    if not BLENDER.is_file():
        parser.error(f"Blender not found: {BLENDER}. Set BLENDER_EXE to the executable.")
    count = preview_frames(EXAMPLES[args.name], args.animate)
    with TemporaryDirectory(prefix="spritemill-doodad-") as temp:
        subprocess.run([
            str(BLENDER), "--background", "--factory-startup", "--python-exit-code", "1",
            "--python", str(Path(__file__).with_name("render.py")), "--", args.name, temp, str(count),
        ], check=True)
        finish(Path(temp), count, PREVIEW / "doodads", args.name)


if __name__ == "__main__":
    main()
