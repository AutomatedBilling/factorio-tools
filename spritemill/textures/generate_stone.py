"""Bake original periodic stone PBR sets with NumPy and Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image

SIZE = 1024
y, x = np.indices((SIZE, SIZE), dtype=np.float32) / SIZE
rng = np.random.default_rng(417)


def noise(width, height=None):
    """Smooth periodic value noise."""
    height = height or width
    a = rng.standard_normal((height, width), dtype=np.float32)
    u, v = x * width, y * height
    i, j = u.astype(int), v.astype(int)
    s, t = u-i, v-j
    s, t = s*s*(3-2*s), t*t*(3-2*t)
    b = np.pad(a, ((0, 1), (0, 1)), mode="wrap")
    return ((1-t)*((1-s)*b[j,i]+s*b[j,i+1]) +
            t*((1-s)*b[j+1,i]+s*b[j+1,i+1])).astype(np.float32)


def bake(key, base, tone, height, rough):
    # Height in texels. Image rows run opposite to tangent Y.
    dx = (np.roll(height, 1, 1)-np.roll(height, -1, 1))/2
    dy = (np.roll(height, -1, 0)-np.roll(height, 1, 0))/2
    normal = np.stack((dx, dy, np.ones_like(dx)), -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    maps = dict(diff=np.asarray(base)*tone[..., None],
                rough=255*(rough+.035*grain), nor_gl=127.5*(1+normal))
    for channel, data in maps.items():
        path = Path(__file__).parent/"maps"/f"stone-{key}_{channel}_1k.jpg"
        Image.fromarray(data.clip(0, 255).astype("uint8")).save(path, quality=95, subsampling=0)


grain = noise(724)
grit = noise(242)
rock = noise(12)+.6*noise(30)+.35*noise(85)
pits = np.maximum(0, grit+.35*grain-1.25)

# Hand-set courses with alternating offsets and chipped arrises.
u = (x*SIZE+noise(16)*2+grit+grain*.5)
v = (y*SIZE+39+noise(18)*2+grit+grain*.5) % SIZE
rows = np.array([0, 124, 235, 380, 512, 632, 774, 890, 1024])
row = np.searchsorted(rows, v, side="right")-1
dy = np.minimum(v-rows[row], rows[row+1]-v)
dx = np.zeros_like(x)
block = np.zeros_like(x)
for i, count in enumerate([4, 5, 4, 4, 5, 4, 4, 5]):
    cuts = np.linspace(0, SIZE, count+1)
    cuts[1:-1] += rng.uniform(-44, 44, count-1)
    pos = (u[row == i]+(i%2)*117+36) % SIZE
    k = np.searchsorted(cuts, pos, side="right")-1
    dx[row == i] = np.minimum(pos-cuts[k], cuts[k+1]-pos)
    block[row == i] = rng.uniform(-1, 1, count)[k]
edge = np.minimum(dx, dy)-np.maximum(0, 20-abs(dx-dy))**2/80
face = ((edge-3+noise(82)*1.8)/10).clip(0, 1)
bake("ashlar", (204, 161, 94), .43+.57*face+.12*block*face+.062*rock+.04*grain,
     9*face+1.6*rock+.56*grit+.23*grain, .86-.14*face)
beds = np.sin(2*np.pi*(y*31+.38*noise(4, 9)+.09*rock))
bake("sandstone", (186, 125, 83), 1+.08*beds+.08*rock+.06*grain-.24*pits,
     .85*beds+2*rock+.65*grit+.4*grain-2*pits, .85)
shell = np.maximum(0, noise(102)+.26*grit-1.06)
bake("limestone", (214, 205, 177), 1+.044*rock-.26*shell-.18*pits,
     .7*rock-2*shell-pits+.16*grain, .69)
cleft = noise(7, 32)+.3*noise(17, 74)+.12*rock
steps = np.floor(cleft*1.7)
bake("slate", (75, 91, 106), 1+.11*steps+.07*rock,
     1.4*steps+.45*grit+.17*grain, .56+.055*steps)
crystal = noise(162)+.48*grit+.25*grain
bake("granite", (153, 138, 133), 1+.07*rock+.32*np.tanh(3*crystal)-.35*(crystal < -.88),
     .38*crystal+.14*grain, .46+.16*np.sign(crystal))
fault = noise(4)+.35*noise(9)+.14*rock+.02*grit
vein = np.exp(-9*abs(fault))
bake("marble", (210, 217, 220), 1-.44*vein+.055*rock,
     .17*rock-.32*vein, .26+.1*vein)
holes = ((noise(70)+.3*grit-.96)*2).clip(0, 1)
bake("basalt", (65, 61, 59), 1+.115*rock-.46*holes-.32*pits,
     1.3*rock-4*holes-2*pits+.33*grain, .74+.16*holes)
