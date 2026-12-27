"""Pack the south-facing working cycle; never modify the accepted idle sprite."""

from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

from core.sprites import (
    downsample, finish_color, lua_text, opaque_bbox, opaque_bottom_screen,
    read_shifts, resize_sprite, shadow_to_black,
)
from core.subjects import AUGER_COLUMNS, AUGER_FPS, AUGER_FRAMES, SUBJECTS


IDLE = SUBJECTS["auger-static"]
STEM = IDLE.stem + "-working"
FILES = (f"{STEM}.png", f"{STEM}-shadow.png", f"{STEM}.lua")
TIMING = (AUGER_FRAMES, AUGER_COLUMNS, AUGER_FPS)


def window(frames, threshold, pad=4):
    """One crop and one origin for the whole sequence, including the wrap."""
    boxes = [opaque_bbox(frame, threshold) for frame in frames]
    left, top, right, bottom = zip(*boxes)
    bounds = min(left) - pad, min(top) - pad, max(right) + pad, max(bottom) + pad
    w, h = frames[0].size
    x0, y0, x1, y1 = bounds
    if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
        raise ValueError("animation clipped by the render canvas")
    return bounds, ((x0 + x1 - w) / 4, (y0 + y1 - h) / 4)


def cell(index, width, height):
    row, col = divmod(index, AUGER_COLUMNS)
    return (col * width, row * height, (col + 1) * width, (row + 1) * height)


def remove_specks(shadow):
    """Discard single catcher pixels from subpixel edges of the spinning crank."""
    alpha = shadow.getchannel("A")
    neighbors = alpha.filter(ImageFilter.Kernel((3, 3), (1, 1, 1, 1, 0, 1, 1, 1, 1), scale=1))
    shadow.putalpha(ImageChops.multiply(alpha, neighbors.point(lambda v: 255 if v else 0)))


def pack(frames, path, threshold):
    bounds, shift = window(frames, threshold)
    width, height = bounds[2] - bounds[0], bounds[3] - bounds[1]
    atlas = Image.new("RGBA", (width * AUGER_COLUMNS, height * (AUGER_FRAMES // AUGER_COLUMNS)))
    for i, frame in enumerate(frames):
        atlas.paste(frame.crop(bounds), cell(i, width, height))
    atlas.save(path)
    return (width, height), shift


def build(folder: Path):
    colors, shadows = [], []
    for i in range(AUGER_FRAMES):
        prefix = f"{IDLE.stem}-{i:03d}"
        with Image.open(folder / f"{prefix}-raw.png") as raw:
            color = finish_color(downsample(raw.convert("RGBA")))
        with Image.open(folder / f"{prefix}-shadow-raw.png") as raw:
            shadow = shadow_to_black(downsample(raw.convert("RGBA")), color)
        remove_specks(shadow)
        colors.append(color)
        shadows.append(shadow)
    # The feet and chute are fixed. Derive a single vertical adjustment in
    # the uncropped camera frame, then apply it to both independent crops.
    delta = IDLE.profile.bottom - opaque_bottom_screen(colors[0], 0)
    cs, (cx, cy) = pack(colors, folder / FILES[0], 8)
    ss, (sx, sy) = pack(shadows, folder / FILES[1], 12)
    lua = lua_text(STEM, (cx, cy + delta), (sx, sy + delta), cs, ss, animation=TIMING)
    (folder / FILES[2]).write_text(lua, encoding="utf-8")


def unpack(path):
    with Image.open(path) as atlas:
        rows = AUGER_FRAMES // AUGER_COLUMNS
        if atlas.mode != "RGBA" or atlas.format != "PNG" or max(atlas.size) > 2048:
            raise ValueError(f"{path.name}: invalid atlas format or size {atlas.size}")
        if AUGER_FRAMES % AUGER_COLUMNS or atlas.width % AUGER_COLUMNS or atlas.height % rows:
            raise ValueError(f"{path.name}: frame grid does not divide the atlas")
        w, h = atlas.width // AUGER_COLUMNS, atlas.height // rows
        return [atlas.crop(cell(i, w, h)) for i in range(AUGER_FRAMES)]


def check(folder: Path):
    colors, shadows = [unpack(folder / name) for name in FILES[:2]]
    path = folder / FILES[2]
    cs, ss = read_shifts(path)
    expected = lua_text(STEM, cs, ss, colors[0].size, shadows[0].size, animation=TIMING)
    if path.read_text(encoding="utf-8") != expected:
        raise ValueError("Auger animation metadata does not match its sheets")
    for i, (color, shadow) in enumerate(zip(colors, shadows)):
        for layer in (color, shadow):
            l, t, r, b = opaque_bbox(layer, 8)
            if min(l, t, layer.width - r, layer.height - b) < 1:
                raise ValueError(f"frame {i}: clipped layer")
        if opaque_bottom_screen(color, cs[1]) != IDLE.profile.bottom:
            raise ValueError(f"frame {i}: moving ground line")
        if shadow.convert("RGB").getbbox() or shadow.getchannel("A").getextrema()[1] < 200:
            raise ValueError(f"frame {i}: invalid shadow")
        if not ImageChops.difference(colors[i - 1], color).convert("RGB").getbbox():
            raise ValueError(f"frame {i}: duplicate pose")
    return colors, shadows, cs, ss


def preview(folder: Path, destination: Path):
    """Play the exported sheets at game speed with a single palette to avoid shimmer."""
    from core.preview import position

    colors, shadows, cs, ss = check(folder)
    frames = []
    for color, shadow in zip(colors, shadows):
        canvas = Image.new("RGBA", (224, 200), (91, 85, 67, 255))
        shadow.putalpha(shadow.getchannel("A").point(lambda a: round(a * 0.55)))
        canvas.alpha_composite(shadow, position((96, 106), ss, shadow))
        canvas.alpha_composite(color, position((96, 106), cs, color))
        frames.append(canvas.convert("RGB"))
    sample = Image.new("RGB", (224, 200 * 12))
    for i in range(12):
        sample.paste(frames[i * AUGER_FRAMES // 12], (0, 200 * i))
    # Coverage rather than frequency keeps the tiny saturated coal grate
    # distinct from the much larger areas of muted iron and ground.
    palette = sample.quantize(256, method=Image.Quantize.MAXCOVERAGE)
    # GIF holds are integer centiseconds; round timestamps, not each delay.
    times = [round(i * 100 / AUGER_FPS) for i in range(AUGER_FRAMES + 1)]
    delays = [10 * (b - a) for a, b in zip(times, times[1:])]
    destination.mkdir(parents=True, exist_ok=True)
    for suffix, size, filt in (("", (448, 400), Image.Resampling.NEAREST),
                               ("-game-size", (112, 100), Image.Resampling.LANCZOS)):
        images = [resize_sprite(f, size, resample=filt).quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
        path = destination / f"auger-working{suffix}.gif"
        images[0].save(path, save_all=True, append_images=images[1:], duration=delays, loop=0, optimize=False)
        print("preview", path)
