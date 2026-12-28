"""Pack complete handcar bodies, with the passenger baked into each frame."""
import sys
from PIL import Image
from vehicles.gromit_engine.pack import SOURCE, DEST


def pack_bodies(trial=False):
    target = SOURCE / "trial/graphics/handcar" if trial else DEST
    target.mkdir(parents=True, exist_ok=True)
    for pose, folder in (("nap", "nap-cpu"), ("ready", "ready-body")):
        for page in range(1 if trial else 8):
            atlas = Image.new("RGBA", (480*4,576*8))
            for slot in range(32):
                index = slot*8 if trial else page*32 + slot
                path = SOURCE / folder / "split" / f"body-{index:03}.png"
                with Image.open(path) as frame:
                    assert frame.size == (480,576)
                    x,y,r,b = frame.getbbox()
                    assert min(x,y,480-r,576-b) >= 4, (pose,index,frame.getbbox())
                    atlas.paste(frame, (slot%4*480, slot//4*576))
            atlas.save(target / f"{pose}-{page+1}.png", compress_level=3)


if __name__ == "__main__":
    pack_bodies("--trial" in sys.argv)
