"""Preview a mechanism without writing to output/ or installing a mod."""

import argparse
import os
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

from core.paths import BLENDER, PREVIEW
from .examples import EXAMPLES

LOCK = PREVIEW / "blender.lock"


def _pid_running(pid):
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes
        handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
        if handle:
            ctypes.windll.kernel32.CloseHandle(handle)
            return True
        return False
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def acquire_blender_lock():
    """Keep one Blender job on this machine, including across doodad agents."""
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    while True:
        try:
            fd = os.open(str(LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                pid = int(LOCK.read_text(encoding="utf-8").strip() or "0")
            except (OSError, ValueError):
                pid = 0
            if pid and not _pid_running(pid):
                try:
                    LOCK.unlink()
                except OSError:
                    pass
                continue
            time.sleep(2)
            continue
        try:
            os.write(fd, f"{os.getpid()}\n".encode())
        finally:
            os.close(fd)
        return


def release_blender_lock():
    try:
        if LOCK.is_file() and LOCK.read_text(encoding="utf-8").strip() == str(os.getpid()):
            LOCK.unlink()
    except OSError:
        pass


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


def finish_long_loop(folder, count, destination, name):
    """Bound memory for large reductions by loading one RGBA pose at a time."""
    from PIL import Image
    from core.sprites import downsample, finish_color, opaque_bbox

    paths = [folder / f"{i}.png" for i in range(count)]
    boxes = []
    for path in paths:
        with Image.open(path) as frame:
            boxes.append(opaque_bbox(frame, 8))
    left, top, right, bottom = zip(*boxes)
    bounds = min(left)-24, min(top)-24, max(right)+24, max(bottom)+24
    if min(bounds[:2]) < 0 or bounds[2] > frame.width or bounds[3] > frame.height:
        raise ValueError("animation clipped by the render canvas")
    destination.mkdir(parents=True, exist_ok=True)
    with Image.open(paths[0]) as frame:
        still = frame.convert("RGBA").crop(bounds)
    still.save(destination / f"{name}.png")
    finish_color(downsample(still)).save(destination / f"{name}-sprite.png")

    def composite(path):
        with Image.open(path) as frame:
            crop = frame.convert("RGBA").crop(bounds)
        canvas = Image.new("RGB", crop.size, (92, 87, 74))
        canvas.paste(crop, mask=crop.getchannel("A"))
        return canvas

    # Sample evenly across the cycle, retaining full-resolution tooth highlights.
    sample = Image.new("RGB", (still.width, still.height*8))
    for i in range(8):
        sample.paste(composite(paths[i*count//8]), (0, i*still.height))
    palette = sample.quantize(256, method=Image.Quantize.MAXCOVERAGE)
    poses = (composite(path).quantize(palette=palette, dither=Image.Dither.NONE)
             for path in paths)
    target = destination / f"{name}.gif"
    next(poses).save(target, save_all=True, append_images=poses,
                     duration=50, loop=0, optimize=False)
    print("preview", target)


def finish(folder, count, destination, name):
    from PIL import Image
    from buildings.miners.auger_animation import window
    from core.sprites import downsample, finish_color

    if count >= 256:
        return finish_long_loop(folder, count, destination, name)

    images = []
    for i in range(count):
        with Image.open(folder / f"{i}.png") as image:
            images.append(image.convert("RGBA"))
    bounds, _ = window(images, 8, pad=24)
    # Keep the crop divisible by four for exact 256 -> 64 px/tile previews.
    left, top, right, bottom = bounds
    bounds = left, top, right + (left-right) % 4, bottom + (top-bottom) % 4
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
    parser.add_argument("--clay", action="store_true", help="render an untextured gray review model")
    args = parser.parse_args()
    if args.list:
        print(*EXAMPLES, sep="\n")
        return
    if not args.name:
        parser.error("choose a mechanism or use --list")

    if not BLENDER.is_file():
        parser.error(f"Blender not found: {BLENDER}. Set BLENDER_EXE to the executable.")
    count = preview_frames(EXAMPLES[args.name], args.animate)
    acquire_blender_lock()
    try:
        with TemporaryDirectory(prefix="spritemill-doodad-") as temp:
            command = [
                str(BLENDER), "--background", "--factory-startup", "--python-exit-code", "1",
                "--python", str(Path(__file__).with_name("render.py")), "--",
                args.name, temp, str(count),
            ]
            if args.clay:
                command.append("--clay")
            subprocess.run(command, check=True)
            finish(Path(temp), count, PREVIEW / "doodads", args.name)
    finally:
        release_blender_lock()


if __name__ == "__main__":
    main()
