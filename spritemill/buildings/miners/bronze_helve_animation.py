"""Pack the bronze Helve miner four-way drafts. Leaves iron V1 output unchanged."""
from core.paths import PREVIEW
from buildings.miners import helve_animation as anim

anim.OUT = PREVIEW / "bronze-helve-miner"


if __name__ == "__main__":
    anim.directions()
