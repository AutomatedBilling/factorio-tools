"""Shared by system Python and Blender. Keep this module dependency-free."""

from dataclasses import dataclass


BUILDING_ELEVATION = 50.0
LEGACY_ELEVATION = 31.0
RENDER_PX_PER_TILE = 256
FINAL_PX_PER_TILE = 64


@dataclass(frozen=True)
class Profile:
    reference: str
    frame_tiles: int  # Orthographic render canvas, not the collision footprint.
    bottom: float  # Last solid row below the entity origin, in screen pixels.
    sun: tuple[float, float, float]
    fill: float = 1.45


CHEST = Profile("chest", 3, 15.75, (-4.2, 0.15, 3.1), 1.05)
ELECTRIC = Profile("electric", 12, 43.0, (-2.3, 0.12, 4.6))
STONE = Profile("stone", 6, 27.0, (-3.2, 0.12, 3.6))
STEEL = Profile("steel", 8, 31.0, (-3.2, 0.12, 3.6))
# Stock south frame ends at +38.75; its broad feet thin out at +34.
# Only the folded discharge lip projects beyond the feet on the blockouts.
MINER = Profile("miner", 6, 36.0, (-2.04, 0.08, 3.6), 1.10)
CRAWLER = Profile("crawler", 6, 34.0, (-2.3, 0.08, 3.6), 1.35)

# Three shaft turns and two screw turns. Sample each wheel turn often
# enough that the 18 teeth don't appear to turn backwards.
AUGER_FRAMES = 120
AUGER_COLUMNS = 10
AUGER_FPS = 30


@dataclass(frozen=True)
class Subject:
    stem: str
    profile: Profile
    draft_only: bool = False
    elevation_deg: float = BUILDING_ELEVATION


# A review sheet is a selection, not a list of all renderable subjects.
STONE_ROW = ("kiln", "dome", "hearth")
STEEL_ROW = ("bands", "jacket", "pipes")
MINER_ROW = ("auger", "walking-beam", "bite-wheel")
CRAWLER_ROW = ("fiddler", "shore-crab", "hermit")
SUBJECTS = {
    "crate": Subject("iron-crate", CHEST, elevation_deg=LEGACY_ELEVATION),
    "furnace": Subject("dark-furnace", ELECTRIC, elevation_deg=LEGACY_ELEVATION),
    "stone": Subject("cobble-furnace", STONE, elevation_deg=LEGACY_ELEVATION),
    **{key: Subject(f"{key}-furnace", STONE, elevation_deg=LEGACY_ELEVATION) for key in (*STONE_ROW, "cairn", "arch")},
    **{key: Subject(f"{key}-furnace", STEEL, elevation_deg=LEGACY_ELEVATION) for key in (*STEEL_ROW, "ducts", "drum", "crown")},
    **{key: Subject(f"{key}-miner", MINER, draft_only=True, elevation_deg=LEGACY_ELEVATION) for key in MINER_ROW},
    **{key: Subject(f"{key}-crawler", CRAWLER, draft_only=True, elevation_deg=LEGACY_ELEVATION) for key in CRAWLER_ROW},
    "crawler-v2": Subject("forest-crawler-v2", CRAWLER, draft_only=True, elevation_deg=LEGACY_ELEVATION),
    "crawler-v3": Subject("forest-crawler-v3", CRAWLER, draft_only=True, elevation_deg=LEGACY_ELEVATION),
    "auger-static": Subject("auger-drill", MINER, elevation_deg=LEGACY_ELEVATION),
}

# Saved bundles with no builder in this checkout. Never imply they're reproducible.
SNAPSHOTS = ("band-furnace", "hoop-furnace", "shell-furnace")
