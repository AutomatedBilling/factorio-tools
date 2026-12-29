"""Convert generated bronze PNG maps to the library JPEG convention."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / "maps"
KEYS = ("bronze-fresh", "bronze-weathered", "bronze-patina")
CHANNELS = ("diff", "rough", "metal", "nor_gl")


def main():
    for key in KEYS:
        for channel in CHANNELS:
            src = MAPS / f"{key}_{channel}_1k.png"
            dst = MAPS / f"{key}_{channel}_1k.jpg"
            if not src.is_file():
                print("kept", dst.name)
                continue
            Image.open(src).convert("RGB").save(dst, quality=95, subsampling=0)
            src.unlink()
            print("wrote", dst.name)


if __name__ == "__main__":
    main()
