"""Generate seamless original wood maps with Python, NumPy and Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image

# sRGB, ring count, figure, pore strength, roughness
WOODS = {
    "maple": ((227, 193, 145), 39, .22, .35, .46),
    "birch": ((219, 175, 113), 21, .95, .52, .53),
    "pine": ((212, 150, 78), 14, .50, .86, .68),
    "walnut": ((114, 75, 51), 29, .34, .62, .44),
    "burl": ((125, 80, 48), 17, 1.45, .68, .50),
    "oak": ((94, 67, 47), 19, .28, 1.25, .72),
    "cherry": ((179, 87, 57), 32, .24, .43, .39),
    "mahogany": ((151, 62, 39), 14, .72, .72, .46),
    "padauk": ((186, 65, 31), 23, .38, 1.12, .64),
}


def generate(name, seed):
    rgb, count, figure, pores, roughness = WOODS[name]
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[:1024, :1024] / 1024

    def noise(width, height, v=y):
        grid = rng.standard_normal((height, width))

        def axis(t, size):
            i = np.floor(t * size).astype(int)
            f = t * size - i
            return i % size, (i + 1) % size, f*f*(3-2*f)

        a, b, u = axis(x, width)
        c, d, w = axis(v, height)
        return ((1-u)*grid[c, a] + u*grid[c, b])*(1-w) + ((1-u)*grid[d, a] + u*grid[d, b])*w

    # Periodic grain coordinates carry both growth rings and longitudinal fibres.
    v = y + figure*(.061*noise(3, 4) + .009*noise(7, 9)) + .002*noise(10, 18)
    phase = count*v + .31*noise(2, count, v) + .06*noise(12, 42, v)
    ring = (.5 + .5*np.cos(2*np.pi*phase))**5
    band = noise(3, count, v)
    fibre = noise(12, 245, v) + .52*noise(40, 570, v)
    pits = np.maximum(noise(58, 485, v)-.84, 0)*pores
    tone = .085*band + .049*fibre - (.14+.16*pores)*(ring-.25) - .23*pits
    tone += .04*noise(5, 9) + .019*noise(900, 900)
    height = .08*fibre - .42*pits - .21*pores*ring
    dx, dy = [(np.roll(height, -1, i)-np.roll(height, 1, i))*.5 for i in (1, 0)]
    normal = np.dstack((-dx, dy, np.ones_like(x)))  # OpenGL Y points up
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)

    def save(channel, data):
        path = Path(__file__).parent / "maps" / f"wood-{name}_{channel}_1k.jpg"
        Image.fromarray(np.clip(data, 0, 255).astype("uint8")).save(path, quality=94, subsampling=0)

    save("diff", (1+tone[..., None])*rgb)
    save("rough", 255*(roughness + .12*pits + .065*ring - .032*fibre))
    save("nor_gl", 127.5*(normal+1))


if __name__ == "__main__":
    for seed, name in enumerate(WOODS, 321):
        generate(name, seed)
