"""Check the exported body across all headings, including relative translations."""
from itertools import product
import json
import sys
from math import cos, sin, sqrt, tau
from pathlib import Path

FRAMES = Path(__file__).resolve().parents[1] / ".preview/gromit-engine"
FRAMES = (FRAMES / "ready-body" if "--ready" in sys.argv else
          FRAMES / "nap-cpu" if "--nap" in sys.argv else FRAMES) / "split"


def spans(index):
    # Shadow projection offsets X with height, leaving Y unaltered except
    # for the orthographic camera. Recover plan bounds along that axis.
    polygons = json.loads((FRAMES / f"body-{index:03}.json").read_text())
    for polygon in polygons:
        ys = [y * sqrt(2) for x,y in polygon]
        yield min(ys), max(ys)


def check():
    x_bounds = list(spans(0))
    y_bounds = list(spans(64))
    parts = {}
    counts = {5.76:2, .242:17, 1.41:2, 1.66:1}
    for i,(lo,hi) in enumerate(x_bounds):
        size = round(hi-lo,3)
        if size in counts:
            counts[size] -= 1
            parts[i] = list(product((lo,hi),y_bounds[i]))
    assert not any(counts.values()), counts
    # The pump ends at 0.705, the deck under the cab begins at 1.17.
    assert any(abs(hi-.705)<1e-5 for lo,hi in x_bounds)
    assert any(abs(lo-1.17)<1e-5 for lo,hi in x_bounds)
    worst = 0
    for index in range(256):
        a = tau*index/256
        actual = list(spans(index))
        for i,corners in parts.items():
            ys = [x*cos(a)+y*sin(a) for x,y in corners]
            err = max(abs(expected-found) for expected,found in
                      zip((min(ys),max(ys)),actual[i]))
            assert err < .00001, (index,i,err)
            worst = max(worst,err)
    print(f"{len(parts)} rigid components checked over 256 directions. Max error {worst:.8f} tiles.")


if __name__ == "__main__":
    check()
