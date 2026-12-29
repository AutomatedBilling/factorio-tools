"""Bake original hammered bronze PBR sets.

Run with Blender 4.4 Python, which provides NumPy:
blender.exe -b --factory-startup --python-exit-code 1 -P textures/generate_bronze.py
"""
from __future__ import annotations

import struct
import zlib
from pathlib import Path

import numpy as np

SIZE = 1024
MAPS = Path(__file__).resolve().parent / "maps"
PREVIEW = Path(__file__).resolve().parents[1] / ".preview" / "bronze"
rng = np.random.default_rng(214)


def write_png(path, rgb):
    rgb = np.asarray(rgb, dtype=np.uint8)
    if rgb.ndim == 2:
        rgb = np.repeat(rgb[..., None], 3, axis=2)
    height, width = rgb.shape[:2]
    raw = b"".join(b"\x00" + rgb[row].tobytes() for row in range(height))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def noise(width, height=None):
    height = height or width
    grid = rng.standard_normal((height, width)).astype(np.float32)
    y, x = np.indices((SIZE, SIZE), dtype=np.float32) / SIZE
    u, v = x * width, y * height
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    s, t = u - i, v - j
    s, t = s * s * (3 - 2 * s), t * t * (3 - 2 * t)
    padded = np.pad(grid, ((0, 1), (0, 1)), mode="wrap")
    i, j = i % width, j % height
    return (
        (1 - t) * ((1 - s) * padded[j, i] + s * padded[j, i + 1])
        + t * ((1 - s) * padded[j + 1, i] + s * padded[j + 1, i + 1])
    ).astype(np.float32)


def fbm(octaves):
    total = np.zeros((SIZE, SIZE), np.float32)
    amp = 1.0
    weight = 0.0
    for width in octaves:
        total += amp * noise(width)
        weight += amp
        amp *= 0.52
    return total / weight


def stamp_blow(height, cx, cy, rx, ry, angle, depth):
    radius = int(max(rx, ry) + 3)
    ys = np.arange(-radius, radius + 1)
    xs = np.arange(-radius, radius + 1)
    yy, xx = np.meshgrid(ys, xs, indexing="ij")
    cosine, sine = np.cos(angle), np.sin(angle)
    u = (xx * cosine + yy * sine) / rx
    v = (-xx * sine + yy * cosine) / ry
    r2 = u * u + v * v
    bowl = np.zeros_like(r2, dtype=np.float32)
    inside = r2 < 1
    bowl[inside] = depth * (1.0 - r2[inside]) ** 1.45
    iy = (int(round(cy)) + ys) % SIZE
    ix = (int(round(cx)) + xs) % SIZE
    grid_y, grid_x = np.meshgrid(iy, ix, indexing="ij")
    current = height[grid_y, grid_x]
    height[grid_y, grid_x] = np.minimum(current, -bowl)


def hammer_height(*, refined=False):
    height = np.zeros((SIZE, SIZE), np.float32)
    # Broad planishing blows first, then smaller dressing marks.
    blows = (
        ((360, (52, 86), (0.40, 0.70)), (620, (30, 52), (0.20, 0.46)), (480, (16, 28), (0.08, 0.24)))
        if refined
        else ((420, (46, 78), (0.55, 1.0)), (780, (26, 48), (0.28, 0.72)), (640, (14, 26), (0.12, 0.38)))
    )
    for count, rx_range, depth_range in blows:
        for _ in range(count):
            stamp_blow(
                height,
                rng.uniform(0, SIZE),
                rng.uniform(0, SIZE),
                rng.uniform(*rx_range),
                rng.uniform(*rx_range) * rng.uniform(0.74, 1.16),
                rng.uniform(0, np.pi),
                rng.uniform(*depth_range),
            )
    grain = (0.018 if refined else 0.032) * fbm((220, 440))
    pits = np.clip(fbm((48, 110)) - 0.48, 0, 1)
    height = height + grain - (0.04 if refined else 0.10) * pits
    height -= height.max()
    return height, pits


def normals(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 0.5 * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 0.5 * strength
    normal = np.dstack((-dx, dy, np.ones_like(height)))
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    return 127.5 * (normal + 1.0)


def mix(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t


def save_set(key, diff, rough, metal, nor):
    MAPS.mkdir(exist_ok=True)
    write_png(MAPS / f"{key}_diff_1k.png", np.clip(diff, 0, 255))
    write_png(MAPS / f"{key}_rough_1k.png", np.clip(rough, 0, 255))
    write_png(MAPS / f"{key}_metal_1k.png", np.clip(metal, 0, 255))
    write_png(MAPS / f"{key}_nor_gl_1k.png", np.clip(nor, 0, 255))


def main():
    fresh_height, fresh_pits = hammer_height(refined=True)
    height, pits = hammer_height()
    fresh_relief = (fresh_height - fresh_height.min()) / (fresh_height.max() - fresh_height.min() + 1e-6)
    relief = (height - height.min()) / (height.max() - height.min() + 1e-6)
    bowls = 1.0 - relief
    warp = fbm((4, 9, 18))
    blotch = fbm((5, 11, 21))
    crust = fbm((7, 15, 31))
    fleck = fbm((14, 29, 57))
    bloom = fbm((9, 20, 38))

    # Fresh: warmer brown-gold metal, darker bowls, brighter planished rims.
    fresh = mix(
        np.array([86, 54, 26], np.float32),
        np.array([176, 124, 62], np.float32),
        0.18 + 0.82 * fresh_relief,
    )
    fresh = mix(fresh, np.array([214, 168, 92], np.float32), 0.28 * np.clip(fresh_relief - 0.55, 0, 1) / 0.45)
    fresh *= 0.96 + 0.05 * fbm((160, 320))[..., None]
    # Fresh bronze is approved. Keep the existing maps unless they are missing.
    if not (MAPS / "bronze-fresh_diff_1k.jpg").is_file():
        save_set(
            "bronze-fresh",
            fresh,
            255 * (0.11 + 0.16 * (1.0 - fresh_relief) + 0.03 * fresh_pits),
            255 * (0.96 - 0.04 * (1.0 - fresh_relief)),
            normals(fresh_height, 28.0),
        )

    # Weathered V2: keep the brown body, lift the dirt, and let lighter bronze show through.
    oxide = mix(
        np.array([72, 48, 28], np.float32),
        np.array([128, 86, 46], np.float32),
        0.28 + 0.52 * relief + 0.14 * blotch,
    )
    wear = np.clip((relief - 0.42) * 1.8 + 0.16 * fleck, 0, 1)
    oxide = mix(oxide, np.array([176, 124, 68], np.float32), 0.62 * wear)
    green = np.clip((fleck - 0.74) * 3.4, 0, 1) * np.clip(0.20 + 0.80 * bowls, 0, 1)
    oxide = mix(oxide, np.array([68, 108, 78], np.float32), 0.28 * green)
    save_set(
        "bronze-weathered",
        oxide,
        255 * (0.46 + 0.14 * bowls + 0.06 * (1 - wear) + 0.04 * green),
        255 * (0.70 * wear + 0.34 * (1 - green) + 0.12),
        normals(height, 16.0),
    )

    # Patina V2: aged bronze body with small green islands covering about a tenth of the surface.
    burial = 0.72 * height + 0.28 * (height.min() + (height.max() - height.min()) * (0.30 + 0.70 * crust))
    burial_relief = (burial - burial.min()) / (burial.max() - burial.min() + 1e-6)
    oxide_field = 0.72 * fbm((14, 29, 57)) + 0.28 * fbm((31, 63))
    thresh = float(np.quantile(oxide_field, 0.855))
    green_mask = np.clip((oxide_field - thresh) / 0.20, 0, 1)
    green_mask = green_mask * green_mask * (3.0 - 2.0 * green_mask)
    edge = np.clip(0.55 + 0.70 * fbm((34, 68)), 0, 1)
    green_mask *= edge
    copper_mask = np.clip((blotch - 0.04) * 1.35, 0, 1) * (1 - 0.45 * green_mask)
    pale = np.clip((fbm((20, 41)) - 0.58) * 2.8, 0, 1) * (0.25 + 0.75 * np.maximum(green_mask, copper_mask * 0.35))
    pits_large = np.clip(fbm((16, 34, 70)) - 0.42, 0, 1)
    body = mix(
        np.array([70, 44, 24], np.float32),
        np.array([138, 84, 40], np.float32),
        0.22 + 0.78 * burial_relief,
    )
    body = mix(body, np.array([172, 90, 38], np.float32), 0.62 * copper_mask)
    crust_green = mix(
        np.array([58, 96, 78], np.float32),
        np.array([92, 136, 112], np.float32),
        0.30 + 0.70 * burial_relief,
    )
    crust_green = mix(crust_green, np.array([54, 108, 118], np.float32), 0.38 * np.clip(crust, 0, 1))
    crust_green = mix(crust_green, body, 0.22)
    body = mix(body, crust_green, 0.90 * green_mask)
    body = mix(body, np.array([198, 190, 164], np.float32), 0.46 * pale)
    body = mix(body, np.array([40, 30, 20], np.float32), 0.50 * pits_large)
    print("patina green coverage", float((green_mask > 0.35).mean()), "mean", float(green_mask.mean()))
    save_set(
        "bronze-patina",
        body,
        255 * (0.60 + 0.20 * green_mask + 0.08 * pits_large - 0.10 * copper_mask),
        255 * (0.40 * (1.0 - green_mask) + 0.16 * copper_mask + 0.04),
        normals(burial - 0.22 * pits_large, 16.0),
    )

    PREVIEW.mkdir(parents=True, exist_ok=True)
    write_png(PREVIEW / "height.png", 255 * relief)
    write_png(PREVIEW / "height-fresh.png", 255 * fresh_relief)
    print("wrote bronze maps", MAPS)


if __name__ == "__main__":
    main()
