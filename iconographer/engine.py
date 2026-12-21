"""Supersampled icon renderer.

Draw in world space, project with the same isometric camera the base-game
item icons use, shade, then shrink to a plain 64x64 PNG. The game builds
the outline from the alpha. Do not bake one, and do not pack a mip strip.
"""

from __future__ import annotations

import math
import array
from pathlib import Path

from PIL import Image

SIZE = 64
ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT / "examples"
FACTORIO_ICONS = Path(
    r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data\base\graphics\icons"
)

LIGHT = (-0.42, -0.58, 0.70)  # upper left, after the camera yaw
VIEW = (0.48, 0.62, 0.62)


def normalize(v):
    length = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
    return (v[0] / length, v[1] / length, v[2] / length)


LIGHT = normalize(LIGHT)
VIEW = normalize(VIEW)
HALF = normalize((LIGHT[0] + VIEW[0], LIGHT[1] + VIEW[1], LIGHT[2] + VIEW[2]))


def mix(a, b, t):
    return (
        a[0] + (b[0] - a[0]) * t,
        a[1] + (b[1] - a[1]) * t,
        a[2] + (b[2] - a[2]) * t,
    )


def clamp01(value):
    return 0.0 if value < 0.0 else 1.0 if value > 1.0 else value


class Camera:
    def __init__(self, ox=32.0, oy=30.0, half_w=30.0, half_h=23.0, thickness=5.5, yaw=0.0, ss=5):
        self.ox = ox
        self.oy = oy
        self.half_w = half_w
        self.half_h = half_h
        self.thickness = thickness
        self.yaw = yaw
        self.ss = ss
        self.cos = math.cos(yaw)
        self.sin = math.sin(yaw)

    def yaw_vec(self, v):
        return (
            v[0] * self.cos - v[1] * self.sin,
            v[0] * self.sin + v[1] * self.cos,
            v[2],
        )

    def project(self, p):
        xr, yr, z = self.yaw_vec(p)
        sx = (self.ox + (xr - yr) * (self.half_w / 2.0)) * self.ss
        sy = (self.oy + (xr + yr) * (self.half_h / 2.0) - z * self.thickness) * self.ss
        depth = (xr + yr) + z * 0.55
        return sx, sy, depth


class Mesh:
    def __init__(self):
        self.tris = []

    def tri(self, a, b, c, na=None, nb=None, nc=None):
        ax, ay, az = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        bx, by, bz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        face = normalize((ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx))
        if na is None:
            na = nb = nc = face
        self.tris.append((a, b, c, na, nb, nc))

    def quad(self, a, b, c, d, na=None, nb=None, nc=None, nd=None):
        if na is None:
            self.tri(a, b, c)
            self.tri(a, c, d)
        else:
            self.tri(a, b, c, na, nb, nc)
            self.tri(a, c, d, na, nc, nd)

    def smooth(self, crease=0.45):
        """Blend normals across a vertex when the faces agree.

        One normal per face is what reads as cel shading. A curved surface
        passes crease so the light can roll across it. A brick edge does not,
        and the faces stay separate shades.
        """
        faces = []
        for a, b, c, *_rest in self.tris:
            ax, ay, az = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            bx, by, bz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            faces.append(normalize((ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)))
        buckets = {}
        indexed = []
        for index, (a, b, c, *_rest) in enumerate(self.tris):
            keys = []
            for point in (a, b, c):
                key = (round(point[0], 4), round(point[1], 4), round(point[2], 4))
                buckets.setdefault(key, []).append(index)
                keys.append(key)
            indexed.append(keys)
        blended = []
        for index, (a, b, c, *_rest) in enumerate(self.tris):
            face = faces[index]
            normals = []
            for key in indexed[index]:
                total = [0.0, 0.0, 0.0]
                for other in buckets[key]:
                    normal = faces[other]
                    agree = face[0] * normal[0] + face[1] * normal[1] + face[2] * normal[2]
                    if agree >= crease:
                        total[0] += normal[0]
                        total[1] += normal[1]
                        total[2] += normal[2]
                normals.append(normalize(tuple(total)))
            blended.append((a, b, c, normals[0], normals[1], normals[2]))
        self.tris = blended


def _hash3(ix, iy, iz):
    n = (ix * 374761393 + iy * 668265263 + iz * 1274126177) & 0xFFFFFFFF
    n ^= (n >> 13)
    n = (n * 1274126177) & 0xFFFFFFFF
    n ^= (n >> 16)
    return (n & 0xFFFFFF) / 16777215.0


def value_noise(x, y, z):
    """Smooth 0..1 noise. Grain and pits hang off this so a flat face is not one color."""
    x0 = math.floor(x)
    y0 = math.floor(y)
    z0 = math.floor(z)
    tx = x - x0
    ty = y - y0
    tz = z - z0
    sx = tx * tx * (3.0 - 2.0 * tx)
    sy = ty * ty * (3.0 - 2.0 * ty)
    sz = tz * tz * (3.0 - 2.0 * tz)

    def at(ix, iy, iz):
        return _hash3(ix, iy, iz)

    c00 = at(x0, y0, z0) * (1.0 - sx) + at(x0 + 1, y0, z0) * sx
    c10 = at(x0, y0 + 1, z0) * (1.0 - sx) + at(x0 + 1, y0 + 1, z0) * sx
    c01 = at(x0, y0, z0 + 1) * (1.0 - sx) + at(x0 + 1, y0, z0 + 1) * sx
    c11 = at(x0, y0 + 1, z0 + 1) * (1.0 - sx) + at(x0 + 1, y0 + 1, z0 + 1) * sx
    c0 = c00 * (1.0 - sy) + c10 * sy
    c1 = c01 * (1.0 - sy) + c11 * sy
    return c0 * (1.0 - sz) + c1 * sz


def grit_noise(x, y, z):
    """Distance to the nearest jittered cell point. Small means the middle of a grain."""
    x0 = math.floor(x)
    y0 = math.floor(y)
    z0 = math.floor(z)
    nearest = 2.0
    for ix in (x0 - 1, x0, x0 + 1):
        for iy in (y0 - 1, y0, y0 + 1):
            for iz in (z0 - 1, z0, z0 + 1):
                jx = ix + _hash3(ix, iy, iz)
                jy = iy + _hash3(iy, iz + 5, ix)
                jz = iz + _hash3(iz, ix + 3, iy)
                dx = x - jx
                dy = y - jy
                dz = z - jz
                dist = dx * dx + dy * dy + dz * dz
                if dist < nearest:
                    nearest = dist
    return math.sqrt(nearest)


def shade(wx, wy, wz, normal, material, cam):
    # Bump is a lighting change, so it has to happen before the light is applied.
    # A color grain on top of a flat light still looks like a sticker.
    world_n = normal
    bump = material.get("bump", 0.0)
    if bump:
        scale = material.get("bump_scale", 3.2)
        seed = material.get("seed", 0.0)
        eps = 0.12
        base = value_noise(wx * scale + seed, wy * scale, wz * scale)
        dx = value_noise((wx + eps) * scale + seed, wy * scale, wz * scale) - base
        dy = value_noise(wx * scale + seed, (wy + eps) * scale, wz * scale) - base
        dz = value_noise(wx * scale + seed, wy * scale, (wz + eps) * scale) - base
        world_n = normalize((
            normal[0] + dx * bump,
            normal[1] + dy * bump,
            normal[2] + dz * bump,
        ))
    n = cam.yaw_vec(world_n)
    ndotl = clamp01(n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2])
    ndoth = clamp01(n[0] * HALF[0] + n[1] * HALF[1] + n[2] * HALF[2])
    lit = 0.18 + 0.82 * ndotl
    color = mix(material["shadow"], material["mid"], clamp01(lit / 0.55))
    color = mix(color, material["lit"], clamp01((lit - 0.45) / 0.55))
    if normal[2] > 0.72 and material.get("brushed"):
        radius = math.hypot(wx, wy)
        angle = math.atan2(wy, wx)
        falloff = math.exp(-(radius * radius) / 0.5)
        # The four-arm shimmer from the first plates.
        cross = abs(math.cos(angle * 2.0)) ** 6
        color = mix(color, material["spec"], falloff * (0.15 + 0.5 * cross) * 0.55)
        # Thin rings, like ripples. A spiral, and a half-on half-off wave, both read as thick bands.
        phase = (radius * 9.0) % 1.0
        nearest = min(phase, 1.0 - phase)
        ring = math.exp(-(nearest * nearest) / 0.004)
        color = mix(color, material["spec"], ring * (0.25 + 0.55 * falloff))
    well = material.get("well", 0.0)
    if well:
        flat = math.hypot(wx, wy)
        if flat < well and wz < material.get("well_top", 0.95):
            cavity = (1.0 - flat / well) * (1.0 - wz / material.get("well_top", 0.95))
            color = mix(color, material["shadow"], cavity * material.get("well_dark", 0.7))
    grain = material.get("grain", 0.0)
    if grain:
        scale = material.get("grain_scale", 5.0)
        seed = material.get("seed", 0.0) + 11.0
        spot = value_noise(wx * scale + seed, wy * scale + 2.0, wz * scale)
        # Push toward the lit color or the shadow so the specks survive the shrink.
        target = material["lit"] if spot >= 0.5 else material["shadow"]
        color = mix(color, target, grain * abs(spot - 0.5) * 2.0)
    pits = material.get("pits", 0.0)
    if pits:
        scale = material.get("pit_scale", 3.4)
        seed = material.get("seed", 0.0) + 29.0
        spot = value_noise(wx * scale + seed, wy * scale, wz * scale + 4.0)
        if spot < pits:
            depth = (pits - spot) / pits
            color = mix(color, material.get("pit", material["shadow"]), depth * material.get("pit_gain", 0.75))
    # Soft noise shrinks into a tint. A hard fleck stays a speck at 64px,
    # which is the difference between a brick and a smooth ingot.
    # Round grains. Value noise on a mound came out as stripes, which read as a cracker.
    grit = material.get("grit", 0.0)
    if grit:
        scale = material.get("grit_scale", 9.0)
        seed = material.get("seed", 0.0) + 17.0
        dist = grit_noise(wx * scale + seed, wy * scale, wz * scale)
        radius = material.get("grit_radius", 0.28)
        if dist < radius:
            cell = _hash3(math.floor(wx * scale + seed), math.floor(wy * scale), 7)
            target = material.get("fleck_lit", material["lit"]) if cell > 0.5 else material.get("fleck_dark", material["shadow"])
            color = mix(color, target, (1.0 - dist / radius) * grit)
    fleck = material.get("fleck", 0.0)
    if fleck:
        scale = material.get("fleck_scale", 8.0)
        seed = material.get("seed", 0.0) + 41.0
        spot = value_noise(wx * scale + seed, wy * scale + 1.7, wz * scale + 2.2)
        if spot > 0.64:
            color = mix(color, material.get("fleck_lit", material["lit"]), fleck)
        elif spot < 0.36:
            color = mix(color, material.get("fleck_dark", material["shadow"]), fleck)
    spec = ndoth ** material.get("shine", 28)
    color = mix(color, material["spec"], spec * material.get("spec_gain", 0.55))
    streak = material.get("streak", 0.0)
    if streak and normal[2] > 0.55:
        band = wx * material.get("streak_x", 0.85) + wy * material.get("streak_y", 0.45)
        band += material.get("streak_at", 0.05)
        slash = math.exp(-(band * band) / material.get("streak_width", 0.012))
        color = mix(color, material["spec"], slash * streak)
    fresnel = material.get("fresnel", 0.0)
    if fresnel:
        ndotv = clamp01(n[0] * VIEW[0] + n[1] * VIEW[1] + n[2] * VIEW[2])
        edge = (1.0 - ndotv) ** material.get("fresnel_power", 2.4)
        color = mix(color, material["spec"], edge * fresnel)
    return tuple(int(min(255, max(0, channel))) for channel in color)


def _contact(color, depth, n, strength):
    """Darken pixels that have something closer sitting toward the light.

    Light is upper left, which is -x and -y in screen space. A rock in front
    of another rock leaves a shadow on the one behind. Flat faces do not
    ask for this; pass ao on the material.
    """
    if strength <= 0.0:
        return
    step = max(1, n // 70)
    reach = 7
    for y in range(n):
        for x in range(n):
            index = y * n + x
            if color[index * 4 + 3] == 0:
                continue
            here = depth[index]
            blocked = 0
            for k in range(1, reach + 1):
                sx = x - k * step
                sy = y - k * step
                if sx < 0 or sy < 0 or sx >= n or sy >= n:
                    continue
                if depth[sy * n + sx] > here + 0.05:
                    blocked += 1
            if blocked:
                scale = 1.0 - strength * blocked / reach
                offset = index * 4
                color[offset] = int(color[offset] * scale)
                color[offset + 1] = int(color[offset + 1] * scale)
                color[offset + 2] = int(color[offset + 2] * scale)


def render_mesh(mesh, cam, material) -> Image.Image:
    n = SIZE * cam.ss
    color = bytearray(n * n * 4)
    depth = array.array("f", [-1.0e9]) * (n * n)
    for a, b, c, na, nb, nc in mesh.tris:
        p0, p1, p2 = cam.project(a), cam.project(b), cam.project(c)
        area = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        # Screen Y points down, so a front face often arrives clockwise.
        if area < 0.0:
            p1, p2 = p2, p1
            b, c = c, b
            nb, nc = nc, nb
            area = -area
        if area <= 4.0:
            continue
        min_x = max(0, int(min(p0[0], p1[0], p2[0])))
        max_x = min(n - 1, int(max(p0[0], p1[0], p2[0])) + 1)
        min_y = max(0, int(min(p0[1], p1[1], p2[1])))
        max_y = min(n - 1, int(max(p0[1], p1[1], p2[1])) + 1)
        inv = 1.0 / area
        for y in range(min_y, max_y + 1):
            py = y + 0.5
            row = y * n
            for x in range(min_x, max_x + 1):
                px = x + 0.5
                w1 = ((px - p0[0]) * (p2[1] - p0[1]) - (py - p0[1]) * (p2[0] - p0[0])) * inv
                w2 = ((p1[0] - p0[0]) * (py - p0[1]) - (p1[1] - p0[1]) * (px - p0[0])) * inv
                w0 = 1.0 - w1 - w2
                if w0 < 0.0 or w1 < 0.0 or w2 < 0.0:
                    continue
                z = p0[2] * w0 + p1[2] * w1 + p2[2] * w2
                index = row + x
                if z <= depth[index]:
                    continue
                depth[index] = z
                wx = a[0] * w0 + b[0] * w1 + c[0] * w2
                wy = a[1] * w0 + b[1] * w1 + c[1] * w2
                wz = a[2] * w0 + b[2] * w1 + c[2] * w2
                normal = normalize((
                    na[0] * w0 + nb[0] * w1 + nc[0] * w2,
                    na[1] * w0 + nb[1] * w1 + nc[1] * w2,
                    na[2] * w0 + nb[2] * w1 + nc[2] * w2,
                ))
                red, green, blue = shade(wx, wy, wz, normal, material, cam)
                offset = index * 4
                color[offset] = red
                color[offset + 1] = green
                color[offset + 2] = blue
                color[offset + 3] = 255
    _contact(color, depth, n, material.get("ao", 0.0))
    big = Image.frombytes("RGBA", (n, n), bytes(color))
    icon = big.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    pixels = icon.load()
    for y in range(SIZE):
        for x in range(SIZE):
            if x < 1 or y < 1 or x >= SIZE - 1 or y >= SIZE - 1:
                red, green, blue, _alpha = pixels[x, y]
                pixels[x, y] = (red, green, blue, 0)
    return icon


def check(icon: Image.Image) -> None:
    if icon.size != (SIZE, SIZE) or icon.mode != "RGBA":
        raise SystemExit(f"bad icon {icon.size} {icon.mode}")
    pixels = icon.load()
    opaque = transparent = 0
    for y in range(SIZE):
        for x in range(SIZE):
            alpha = pixels[x, y][3]
            if (x < 1 or y < 1 or x >= SIZE - 1 or y >= SIZE - 1) and alpha != 0:
                raise SystemExit(f"edge pixel {(x, y)} alpha {alpha}")
            if alpha == 0:
                transparent += 1
            elif alpha >= 250:
                opaque += 1
    if transparent < 80 or opaque < 200:
        raise SystemExit(f"alpha looks empty: opaque={opaque} transparent={transparent}")


def save_icon(icon: Image.Image, name: str) -> Path:
    check(icon)
    EXAMPLES.mkdir(parents=True, exist_ok=True)
    path = EXAMPLES / name
    icon.save(path, "PNG")
    return path


def reference(name: str):
    path = FACTORIO_ICONS / name
    if not path.exists():
        return None
    return Image.open(path).convert("RGBA").crop((0, 0, SIZE, SIZE))


def score(icon: Image.Image, name: str) -> str:
    ref = reference(name)
    if ref is None:
        return "no local Factorio install to compare"
    a = icon.load()
    b = ref.load()
    inter = union = 0
    color_sum = 0.0
    color_n = 0
    for y in range(SIZE):
        for x in range(SIZE):
            ia = a[x, y][3] > 128
            ib = b[x, y][3] > 128
            if ia or ib:
                union += 1
            if ia and ib:
                inter += 1
                dr = a[x, y][0] - b[x, y][0]
                dg = a[x, y][1] - b[x, y][1]
                db = a[x, y][2] - b[x, y][2]
                color_sum += math.sqrt(dr * dr + dg * dg + db * db)
                color_n += 1
    iou = inter / union if union else 0.0
    mean = color_sum / color_n if color_n else 0.0
    return f"silhouette overlap {iou:.0%}, color distance {mean:.0f} (0 is the same pixel)"
