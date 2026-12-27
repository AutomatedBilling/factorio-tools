"""Pack the crawler's native spider-vehicle graphics, not a walk-cycle animation."""

import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageEnhance, ImageFilter, ImageOps

from buildings.miners.auger_animation import remove_specks, window
from check import load_rgba
from sprites import resize_sprite, downsample, finish_color, opaque_bbox, shadow_to_black


ROOT = Path(__file__).resolve().parent
MOD = ROOT.parent.parent / "mods" / "forest-crawler"
ART = Path("graphics/entity/forest-crawler")
LAYERS = ("head", "head-shadow", "base", "base-shadow")


def read(path):
    with Image.open(path) as image:
        return image.convert("RGBA")


def pack(frames, path, lift):
    """One bounding box per pass, relative to the elevated pivot or ground."""
    bounds, (x, y) = window(frames, 8)
    cols = {16: 4, 64: 8}[len(frames)]
    width, height = frames[0].crop(bounds).size
    atlas = Image.new("RGBA", (cols * width, cols * height))
    for i, frame in enumerate(frames):
        row, col = divmod(i, cols)
        atlas.paste(frame.crop(bounds), (col * width, row * height))
    atlas.save(path)
    # Factorio already lifts non-shadow sprites by vehicle.height.
    return f"{{width={width}, height={height}, shift=util.by_pixel({x:.3f}, {y + lift:.3f})}}"


def join_shadow(shadow, radius=3):
    """Close the narrow gaps where a tool shadow misses the arm that casts it."""
    alpha = shadow.getchannel("A")
    closed = alpha.filter(ImageFilter.MaxFilter(radius * 2 + 1)).filter(
        ImageFilter.MinFilter(radius * 2 + 1))
    joined = shadow.copy()
    joined.putalpha(closed)
    return drop_specks(bridge_shadow(joined))


def drop_specks(shadow, min_size=24):
    """Remove tiny detached shadow flecks that the caster pass leaves behind."""
    alpha = shadow.getchannel("A")
    pixels = alpha.load()
    width, height = alpha.size
    seen = [[False] * width for _ in range(height)]
    cleaned = shadow.copy()
    ink = cleaned.load()
    for y in range(height):
        for x in range(width):
            if pixels[x, y] < 20 or seen[y][x]:
                continue
            stack = [(x, y)]
            seen[y][x] = True
            island = []
            while stack:
                cx, cy = stack.pop()
                island.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < width and 0 <= ny < height and not seen[ny][nx] and pixels[nx, ny] >= 20:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            if len(island) < min_size:
                for px, py in island:
                    ink[px, py] = (0, 0, 0, 0)
    return cleaned


def bridge_shadow(shadow, max_gap=36, radius=5):
    """Join a detached shadow piece when only a short gap separates it."""
    alpha = shadow.getchannel("A")
    pixels = alpha.load()
    width, height = alpha.size
    seen = [[False] * width for _ in range(height)]
    islands = []
    for y in range(height):
        for x in range(width):
            if pixels[x, y] < 20 or seen[y][x]:
                continue
            stack = [(x, y)]
            seen[y][x] = True
            island = []
            while stack:
                cx, cy = stack.pop()
                island.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < width and 0 <= ny < height and not seen[ny][nx] and pixels[nx, ny] >= 20:
                        seen[ny][nx] = True
                        stack.append((nx, ny))
            islands.append(island)
    if len(islands) < 2:
        return shadow
    islands.sort(key=len, reverse=True)
    joined = shadow.copy()
    ink = joined.load()
    main = islands[0]
    for island in islands[1:]:
        best = None
        for x1, y1 in main:
            for x2, y2 in island:
                gap = (x1 - x2) ** 2 + (y1 - y2) ** 2
                if best is None or gap < best[0]:
                    best = (gap, x1, y1, x2, y2)
                    if gap <= 1:
                        break
            if best is not None and best[0] <= 1:
                break
        if best is None or best[0] > max_gap ** 2:
            continue
        _, x1, y1, x2, y2 = best
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for step in range(steps + 1):
            x = round(x1 + (x2 - x1) * step / steps)
            y = round(y1 + (y2 - y1) * step / steps)
            for oy in range(-radius, radius + 1):
                for ox in range(-radius, radius + 1):
                    if ox * ox + oy * oy > radius * radius:
                        continue
                    px, py = x + ox, y + oy
                    if 0 <= px < width and 0 <= py < height:
                        ink[px, py] = (0, 0, 0, 255)
        main.extend(island)
    return joined


def leg_sprites(raw, art):
    # Blender's four-tile calibration plate places the three axes at x=-1,0,1.
    # Keep 128 px/tile for the leg parts so the middle can stretch cleanly.
    plate = resize_sprite(read(raw / "legs.png"), (512, 512))
    for part, x, half in (("thigh", 128, 36), ("shin", 256, 64), ("knee", 384, 40)):
        if part == "knee":
            cuts = [("knee", 224, 288)]
        elif part == "thigh":
            cuts = [("thigh-top", 168, 214), ("thigh-middle", 214, 300),
                    ("thigh-tip", 300, 328)]
        else:
            cuts = [("shin-top", 186, 216), ("shin-middle", 216, 258),
                    ("shin-tip", 258, 350)]
        for name, y0, y1 in cuts:
            piece = plate.crop((x - half, y0, x + half, y1))
            # Keep the shaft full-bleed along its length; the end caps overlap it.
            if part != "knee" and not name.endswith("-middle"):
                piece = ImageOps.expand(piece, (0, 2, 0, 2))
            shadow = Image.new("RGBA", piece.size)
            shadow.putalpha(piece.getchannel("A"))
            pair = Image.new("RGBA", (piece.width, piece.height * 2))
            pair.paste(piece, (0, 0))
            pair.paste(shadow, (0, piece.height))
            pair.save(art / f"{name}.png")
            yield f'  ["{name}"] = {{width={piece.width}, height={piece.height}}},'
            # Left legs need the mirrored limb so the hook and the lit ridge stay on the outside.
            if part in ("shin", "thigh"):
                ImageOps.mirror(pair).save(art / f"{name}-left.png")
                yield f'  ["{name}-left"] = {{width={piece.width}, height={piece.height}}},'


def icons(raw, dest):
    hero = read(raw / "hero.png")
    hero = hero.crop(opaque_bbox(hero))
    for kind, size in (("icons", 64), ("technology", 256), ("map", 128)):
        folder = dest / "graphics" / kind if kind != "map" else dest / ART
        folder.mkdir(parents=True, exist_ok=True)
        sprite = Image.new("RGBA", (size, size))
        fit = ImageOps.contain(hero, (size * 7 // 8,) * 2, Image.Resampling.LANCZOS)
        sprite.alpha_composite(fit, ((size - fit.width) // 2, (size - fit.height) // 2))
        if kind != "map":
            sprite.save(folder / "forest-crawler.png")
            continue
        for name, color in (("map", "#24201c"), ("map-selected", "#ffdb60")):
            outline = Image.new("RGBA", sprite.size, color)
            outline.putalpha(sprite.getchannel("A").filter(ImageFilter.MaxFilter(11)))
            outline.alpha_composite(sprite)
            outline.save(folder / f"{name}.png")
    wreck = downsample(read(raw / "wreck.png"))
    wreck = ImageEnhance.Color(wreck).enhance(0.55)
    ImageEnhance.Brightness(wreck).enhance(0.67).save(dest / ART / "wreck.png")


def build(raw, dest, count):
    art = dest / ART
    art.mkdir(parents=True, exist_ok=True)
    anchors = json.loads((raw / "anchors.json").read_text(encoding="utf-8"))
    hx, hy = anchors["hip"]
    lines = ["-- Generated by Spritemill. Regenerate with make.py crawler.",
             "local util = require('util')", "return {", f"  directions = {count},",
             f"  hip = {{x={hx:.3f}, y={hy:.3f}}},"]
    frames = {}
    for part in ("head", "base"):
        colors, shadows = [], []
        for i in range(count):
            color = downsample(read(raw / f"{part}-{i:02d}.png"))
            shade = shadow_to_black(downsample(read(raw / f"{part}-{i:02d}-shadow.png")), color)
            shade = join_shadow(shade)
            remove_specks(shade)
            colors.append(finish_color(color))
            shadows.append(shade)
        frames[part], frames[part + "-shadow"] = colors, shadows
    for key in LAYERS:
        lift = 0 if key.endswith("-shadow") else anchors["lift"]
        spec = pack(frames[key], art / f"{key}.png", lift)
        lines.append(f'  ["{key}"] = {spec},')
    lines.extend(leg_sprites(raw, art))
    lines.append("  lamps = {")
    if len(anchors["lamps"]) != 2:
        raise ValueError("Expected the two headlamp lenses")
    for track in anchors["lamps"]:
        if len(track) != count:
            raise ValueError("Missing lamp coordinates")
        lines.append("    {")
        lines.extend(f"      util.by_pixel({x:.3f}, {y:.3f})," for x, y in track)
        lines.append("    },")
    lines.extend(["  },", "}", ""])
    (dest / "crawler-sprites.lua").write_text("\n".join(lines), encoding="utf-8")
    icons(raw, dest)
    check(dest, count)
    return frames


def check(dest, count):
    text = (dest / "crawler-sprites.lua").read_text(encoding="utf-8")
    if f"directions = {count}," not in text or text.count("util.by_pixel(") != 2 * count + 4:
        raise ValueError("Directional metadata mismatch")
    for key in LAYERS:
        atlas = load_rgba(dest / ART / f"{key}.png")
        cols = {16: 4, 64: 8}[count]
        w, h = atlas.width // cols, atlas.height // cols
        if (w * cols, h * cols) != atlas.size or f'["{key}"] = {{width={w}, height={h},' not in text:
            raise ValueError(f"Wrong grid for {key}")
        if key.endswith("-shadow") and atlas.convert("RGB").getbbox():
            raise ValueError(f"Non-black shadow: {key}")
        for i in range(count):
            x, y = (i % cols) * w, (i // cols) * h
            left, top, right, bottom = opaque_bbox(atlas.crop((x, y, x + w, y + h)))
            if min(left, top, w - right, h - bottom) < 1:
                raise ValueError(f"Clipped {key} direction {i}")
    for path, size in ((Path("graphics/icons/forest-crawler.png"), 64),
                       (Path("graphics/technology/forest-crawler.png"), 256),
                       (ART / "map.png", 128), (ART / "map-selected.png", 128),
                       (ART / "wreck.png", 384)):
        if load_rgba(dest / path).size != (size, size):
            raise ValueError(f"Unexpected dimensions for {path}")
    for key in ("knee", "thigh-top", "thigh-middle", "thigh-tip",
                "shin-top", "shin-middle", "shin-tip",
                "thigh-top-left", "thigh-middle-left", "thigh-tip-left",
                "shin-top-left", "shin-middle-left", "shin-tip-left"):
        pair = read(dest / ART / f"{key}.png")
        w, h = pair.width, pair.height // 2
        top = pair.crop((0, 0, w, h))
        shade = pair.crop((0, h, w, h * 2))
        if (not top.getbbox() or shade.convert("RGB").getbbox()
                or ImageChops.difference(top, shade).getchannel("A").getbbox()
                or f'["{key}"] = {{width={w}, height={h}}}' not in text):
            raise ValueError(f"Invalid leg sprite: {key}")


def review(frames, path):
    """16 samples in clockwise order, with a fixed ring and no baked legs."""
    sheet = Image.new("RGBA", (4 * 352, 4 * 304), (87, 83, 66))
    for j in range(16):
        i = j * len(frames["head"]) // 16
        tile = Image.new("RGBA", (352, 304), (87, 83, 66))
        for key in ("base-shadow", "head-shadow", "base", "head"):
            layer = frames[key][0 if key.startswith("base") else i]
            if key.endswith("-shadow"):
                layer = layer.copy()
                layer.putalpha(layer.getchannel("A").point(lambda a: round(a * 0.55)))
            tile.alpha_composite(layer, (-24, -6))
        sheet.paste(tile, ((j % 4) * 352, (j // 4) * 304))
    sheet.save(path)


def export(blender, draft):
    count = 16 if draft else 64
    preview = ROOT / ".preview" / f"crawler-{count}"
    preview.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="crawler-render-") as tmp:
        raw = Path(tmp)
        subprocess.run([str(blender), "--background", "--factory-startup", "--python-exit-code", "1",
                        "--python", str(ROOT / "crawler_render.py"), "--", str(raw), str(count)], check=True)
        bundle = raw / "bundle"
        frames = build(raw, bundle, count)
        review(frames, preview / "headings.png")
        target = preview if draft else MOD
        if not draft and not (MOD / "info.json").is_file():
            raise FileNotFoundError(f"Missing Forest Crawler checkout: {MOD}")
        shutil.copytree(bundle, target, dirs_exist_ok=True)
        print(f"Checked {count} directions and exported to {target}")
