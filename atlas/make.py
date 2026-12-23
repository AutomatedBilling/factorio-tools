"""Build the Atlas vanilla catalog from a local Factorio dump.

Run from this folder:
    py -3 make.py
"""

from __future__ import annotations

import json
import shutil
import time
from collections import defaultdict
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
DUMP_DIR = ROOT / ".preview" / "factorio-dump" / "script-output"
ASSET_DIR = ROOT / "assets" / "vanilla"
DATA_DIR = ROOT / "data"
GAME_DATA = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Factorio\data")

ITEM_TYPES = (
    "item",
    "ammo",
    "armor",
    "gun",
    "capsule",
    "module",
    "rail-planner",
    "item-with-entity-data",
    "repair-tool",
    "blueprint",
    "blueprint-book",
    "copy-paste-tool",
    "deconstruction-item",
    "upgrade-item",
    "selection-tool",
    "spidertron-remote",
    "item-with-inventory",
    "item-with-label",
    "item-with-tags",
)

EQUIPMENT_TYPES = (
    "night-vision-equipment",
    "energy-shield-equipment",
    "battery-equipment",
    "solar-panel-equipment",
    "generator-equipment",
    "movement-bonus-equipment",
    "roboport-equipment",
    "belt-immunity-equipment",
    "active-defense-equipment",
)

SKIP_ENTITY_TYPES = {
    "character",
    "cliff",
    "optimized-decorative",
    "tree",
    "fish",
    "resource",
    "unit",
    "unit-spawner",
    "projectile",
    "particle",
    "smoke-with-trigger",
    "explosion",
    "corpse",
    "rail-remnants",
    "item-entity",
    "item-request-proxy",
    "entity-ghost",
    "tile-ghost",
    "deconstructible-tile-proxy",
    "rocket-silo-rocket",
    "rocket-silo-rocket-shadow",
    "spider-leg",
    "electric-energy-interface",
    "heat-interface",
    "linked-belt",
    "linked-container",
    "infinity-container",
    "infinity-pipe",
    "infinity-cargo-wagon",
    "proxy-container",
    "temporary-container",
    "simple-entity-with-force",
    "simple-entity-with-owner",
    "burner-generator",
}

GATES = [
    {
        "id": "crash",
        "name": "Crash landing",
        "summary": "Hand-mine the starting patch and pick up the first resources.",
        "trigger": "Start a new Nauvis game",
        "icon": "iron-ore",
    },
    {
        "id": "smelting",
        "name": "First smelting",
        "summary": "Craft the opening burner machines and turn ore into plates.",
        "trigger": "Craft furnaces, drills, and plates",
        "icon": "stone-furnace",
    },
    {
        "id": "steam-power",
        "name": "Steam power",
        "summary": "Craft 50 iron plates to unlock steam power and a boiler line.",
        "trigger": "Craft 50 iron plates",
        "icon": "steam-engine",
    },
    {
        "id": "electronics",
        "name": "Electronics",
        "summary": "Craft 10 copper plates to unlock circuits, poles, inserters, and the lab.",
        "trigger": "Craft 10 copper plates",
        "icon": "electronic-circuit",
    },
    {
        "id": "red-science",
        "name": "Automation science",
        "summary": "Craft a lab, make red science, and research the first automation techs.",
        "trigger": "Craft a lab, then automation science",
        "icon": "automation-science-pack",
    },
    {
        "id": "green-science",
        "name": "Logistic science",
        "summary": "Green science opens steel, faster logistics, and a larger factory.",
        "trigger": "Research logistic science pack",
        "icon": "logistic-science-pack",
    },
    {
        "id": "military",
        "name": "Military science",
        "summary": "Walls, turrets, and grey science for safer expansion.",
        "trigger": "Research military science pack",
        "icon": "military-science-pack",
    },
    {
        "id": "oil",
        "name": "Oil and chemical science",
        "summary": "Pump oil, refine it, and start plastic, sulfur, and blue science.",
        "trigger": "Research oil processing and chemical science",
        "icon": "chemical-science-pack",
    },
    {
        "id": "production",
        "name": "Production science",
        "summary": "Electric smelting, rails, modules, and purple science.",
        "trigger": "Research production science pack",
        "icon": "production-science-pack",
    },
    {
        "id": "utility",
        "name": "Utility science",
        "summary": "Processing units, robots, and yellow science.",
        "trigger": "Research utility science pack",
        "icon": "utility-science-pack",
    },
    {
        "id": "rocket",
        "name": "Rocket launch",
        "summary": "Build the silo, launch a satellite, and finish the base game.",
        "trigger": "Research rocket silo and launch a satellite",
        "icon": "rocket-silo",
    },
]

GATE_ORDER = {gate["id"]: index for index, gate in enumerate(GATES)}

TRIGGER_GATES = {
    "steam-power": "steam-power",
    "electronics": "electronics",
    "automation-science-pack": "red-science",
    "oil-processing": "oil",
    "uranium-mining": "oil",
    "rocket-silo": "rocket",
    "space-science-pack": "rocket",
}

NO_RECIPE_TECH = {
    "uranium-ore": "uranium-mining",
    "space-science-pack": "space-science-pack",
    "artillery-targeting-remote": "artillery",
    "spidertron-remote": "spidertron",
    "discharge-defense-remote": "discharge-defense-equipment",
    "depleted-uranium-fuel-cell": "nuclear-fuel-reprocessing",
}

SCIENCE_GATES = (
    ("space-science-pack", "rocket"),
    ("utility-science-pack", "utility"),
    ("production-science-pack", "production"),
    ("chemical-science-pack", "oil"),
    ("military-science-pack", "military"),
    ("logistic-science-pack", "green-science"),
    ("automation-science-pack", "red-science"),
)

STARTING_CRASH = {
    "iron-ore",
    "copper-ore",
    "coal",
    "stone",
    "wood",
    "raw-fish",
    "water",
}


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def locale_name(tables: dict, kind: str, name: str) -> str:
    table = tables.get(kind) or {}
    names = table.get("names") or {}
    return names.get(name) or name.replace("-", " ")


def resolve_game_path(path: str) -> Path | None:
    if not path:
        return None
    if path.startswith("__base__/"):
        return GAME_DATA / "base" / path[len("__base__/") :]
    if path.startswith("__core__/"):
        return GAME_DATA / "core" / path[len("__core__/") :]
    return None


def crop_icon(image: Image.Image, icon_size: int | None) -> Image.Image:
    image = image.convert("RGBA")
    size = icon_size or image.height
    if image.width > image.height:
        size = min(size, image.height)
        return image.crop((0, 0, size, size))
    if image.width != size or image.height != size:
        return image.crop((0, 0, min(size, image.width), min(size, image.height)))
    return image


def apply_tint(image: Image.Image, tint: dict | None) -> Image.Image:
    if not tint:
        return image
    image = image.convert("RGBA")
    r = int(255 * float(tint.get("r", 1)))
    g = int(255 * float(tint.get("g", 1)))
    b = int(255 * float(tint.get("b", 1)))
    a = float(tint.get("a", 1))
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            pr, pg, pb, pa = pixels[x, y]
            pixels[x, y] = (
                pr * r // 255,
                pg * g // 255,
                pb * b // 255,
                int(pa * a),
            )
    return image


def render_icon(proto: dict, fallback_size: int = 64) -> Image.Image | None:
    layers = proto.get("icons")
    if proto.get("icon"):
        path = resolve_game_path(proto["icon"])
        if not path or not path.exists():
            return None
        return crop_icon(Image.open(path), proto.get("icon_size") or fallback_size)
    if not layers:
        return None
    canvas = None
    for layer in layers:
        path = resolve_game_path(layer.get("icon"))
        if not path or not path.exists():
            continue
        piece = crop_icon(Image.open(path), layer.get("icon_size") or proto.get("icon_size") or fallback_size)
        piece = apply_tint(piece, layer.get("tint"))
        if canvas is None:
            canvas = Image.new("RGBA", piece.size, (0, 0, 0, 0))
        if piece.size != canvas.size:
            piece = piece.resize(canvas.size, Image.Resampling.NEAREST)
        canvas.alpha_composite(piece)
    return canvas


def save_icon(image: Image.Image, dest: Path) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    image.save(dest)
    return {
        "src": dest.relative_to(ROOT).as_posix(),
        "width": image.width,
        "height": image.height,
    }


def is_shadow(sprite: dict) -> bool:
    if sprite.get("draw_as_shadow"):
        return True
    filename = str(sprite.get("filename") or "")
    name = Path(filename).name
    return "shadow" in name or "reflection" in name


def collect_sprites(node, found: list[dict]) -> None:
    if isinstance(node, dict):
        filename = node.get("filename")
        if isinstance(filename, str) and filename.endswith(".png"):
            found.append(node)
        for value in node.values():
            collect_sprites(value, found)
    elif isinstance(node, list):
        for value in node:
            collect_sprites(value, found)


def sprite_size(sprite: dict) -> tuple[int, int]:
    if "width" in sprite and "height" in sprite:
        return int(sprite["width"]), int(sprite["height"])
    size = sprite.get("size")
    if isinstance(size, int):
        return size, size
    if isinstance(size, dict):
        return int(size.get("x") or size.get("width") or 0), int(size.get("y") or size.get("height") or 0)
    if isinstance(size, (list, tuple)) and len(size) >= 2:
        return int(size[0]), int(size[1])
    return 0, 0


def extract_sprite(proto: dict) -> Image.Image | None:
    sprites: list[dict] = []
    collect_sprites(proto, sprites)
    candidates = []
    for sprite in sprites:
        if is_shadow(sprite):
            continue
        flags = sprite.get("flags") or []
        if "mask" in flags:
            continue
        path = resolve_game_path(sprite.get("filename", ""))
        if not path or not path.exists():
            continue
        width, height = sprite_size(sprite)
        image = Image.open(path).convert("RGBA")
        if width <= 0 or height <= 0:
            if image.width > 256 or image.height > 256:
                continue
            width, height = image.size
        x = int(sprite.get("x") or 0)
        y = int(sprite.get("y") or 0)
        if x + width > image.width or y + height > image.height:
            width = min(width, image.width)
            height = min(height, image.height)
            x = 0
            y = 0
        frame = image.crop((x, y, x + width, y + height))
        scale = float(sprite.get("scale") or 1)
        display_w = max(1, int(round(frame.width * scale)))
        display_h = max(1, int(round(frame.height * scale)))
        filename = Path(sprite.get("filename", "")).name
        preferred = 1 if proto.get("name", "").replace("_", "-") in filename.replace("_", "-") else 0
        if "circuit-connector" in str(sprite.get("filename") or ""):
            preferred = -1
        candidates.append((preferred, display_w * display_h, frame, display_w, display_h))
    if not candidates:
        return None
    _, _, frame, display_w, display_h = max(candidates, key=lambda item: (item[0], item[1]))
    if (display_w, display_h) != frame.size:
        frame = frame.resize((display_w, display_h), Image.Resampling.NEAREST)
    return frame


def ingredient_names(unit: dict | None) -> list[str]:
    names = []
    for ingredient in (unit or {}).get("ingredients") or []:
        if isinstance(ingredient, str):
            names.append(ingredient)
        elif isinstance(ingredient, (list, tuple)):
            names.append(ingredient[0])
        elif isinstance(ingredient, dict):
            names.append(ingredient.get("name"))
    return [name for name in names if name]


def tech_gate(tech: dict) -> str:
    name = tech["name"]
    if name in TRIGGER_GATES:
        return TRIGGER_GATES[name]
    trigger = tech.get("research_trigger") or {}
    if trigger:
        if trigger.get("type") == "craft-item":
            item = trigger.get("item")
            if item == "iron-plate":
                return "steam-power"
            if item == "copper-plate":
                return "electronics"
            if item == "lab":
                return "red-science"
        if trigger.get("type") == "mine-entity":
            return "oil"
        if trigger.get("type") == "send-item-to-orbit":
            return "rocket"
    packs = set(ingredient_names(tech.get("unit")))
    for pack, gate in SCIENCE_GATES:
        if pack in packs:
            return gate
    return "red-science"


def earlier_gate(a: str, b: str) -> str:
    return a if GATE_ORDER[a] <= GATE_ORDER[b] else b


def recipe_results(recipe: dict) -> list[str]:
    names = []
    if recipe.get("result"):
        names.append(recipe["result"])
    for result in recipe.get("results") or []:
        if isinstance(result, str):
            names.append(result)
        elif isinstance(result, (list, tuple)):
            names.append(result[0])
        elif isinstance(result, dict) and result.get("name"):
            names.append(result["name"])
    main = recipe.get("main_product")
    if main and main not in names:
        names.append(main)
    return names


def visible_item(proto: dict) -> bool:
    if proto.get("hidden") or proto.get("parameter"):
        return False
    if proto.get("name", "").endswith("-unknown"):
        return False
    if proto.get("subgroup") == "parameters":
        return False
    return True


NON_ENTITY_TYPES = {
    "recipe",
    "technology",
    "fluid",
    "resource",
    "item-group",
    "item-subgroup",
    "equipment-grid",
    "equipment-category",
    "fuel-category",
    "recipe-category",
    "ammo-category",
    "module-category",
    "shortcut",
    "custom-input",
    "font",
    "noise-expression",
    "autoplace-control",
    "tile",
    "optimized-particle",
    "trivial-smoke",
    "smoke",
    "explosion",
    "corpse",
    "rail-remnants",
}


def find_entity(data: dict, name: str) -> tuple[str, dict] | tuple[None, None]:
    for type_name, group in data.items():
        if type_name in ITEM_TYPES or type_name in EQUIPMENT_TYPES or type_name in NON_ENTITY_TYPES:
            continue
        if type_name in SKIP_ENTITY_TYPES or not isinstance(group, dict):
            continue
        proto = group.get(name)
        if not isinstance(proto, dict) or proto.get("name") != name:
            continue
        if proto.get("collision_box") is not None or proto.get("selection_box") is not None or proto.get("minable"):
            return type_name, proto
    return None, None


def main() -> None:
    raw = load_json(DUMP_DIR / "data-raw-dump.json")
    locales = {
        "item": load_json(DUMP_DIR / "item-locale.json"),
        "fluid": load_json(DUMP_DIR / "fluid-locale.json"),
        "entity": load_json(DUMP_DIR / "entity-locale.json"),
        "equipment": load_json(DUMP_DIR / "equipment-locale.json"),
        "technology": load_json(DUMP_DIR / "technology-locale.json"),
    }

    if ASSET_DIR.exists():
        shutil.rmtree(ASSET_DIR)
    (ASSET_DIR / "icons").mkdir(parents=True)
    (ASSET_DIR / "technology").mkdir(parents=True)
    (ASSET_DIR / "entities").mkdir(parents=True)
    (ASSET_DIR / "equipment").mkdir(parents=True)

    items = {}
    for type_name in ITEM_TYPES:
        for name, proto in (raw.get(type_name) or {}).items():
            items[name] = proto

    recipes = raw.get("recipe") or {}
    technologies = raw.get("technology") or {}
    fluids = raw.get("fluid") or {}

    tech_gates = {name: tech_gate(proto) for name, proto in technologies.items()}

    unlock_gate: dict[str, str] = {}
    start_items = set(STARTING_CRASH)
    for recipe in recipes.values():
        results = recipe_results(recipe)
        if recipe.get("enabled") is False:
            continue
        for result in results:
            start_items.add(result)

    for tech_name, tech in technologies.items():
        gate = tech_gates[tech_name]
        for effect in tech.get("effects") or []:
            if effect.get("type") != "unlock-recipe":
                continue
            recipe = recipes.get(effect.get("recipe"))
            if not recipe:
                continue
            for result in recipe_results(recipe):
                unlock_gate[result] = earlier_gate(unlock_gate[result], gate) if result in unlock_gate else gate

    def item_gate(name: str) -> str:
        if name in STARTING_CRASH:
            return "crash"
        related = NO_RECIPE_TECH.get(name)
        if related:
            return tech_gates.get(related, "smelting")
        if name in unlock_gate:
            return unlock_gate[name]
        if name in start_items:
            return "smelting" if name not in STARTING_CRASH else "crash"
        return "smelting"

    catalog = {
        "game": "Factorio 2.1.28 base",
        "scope": "Nauvis, crash to rocket launch, no Space Age",
        "built": str(int(time.time())),
        "gates": [],
        "items": [],
        "fluids": [],
        "buildings": [],
        "equipment": [],
        "technologies": [],
    }

    item_records = {}
    for name, proto in sorted(items.items()):
        if not visible_item(proto) and name != "rocket-part":
            continue
        image = render_icon(proto, 64)
        if image is None:
            continue
        icon = save_icon(image, ASSET_DIR / "icons" / f"{name}.png")
        record = {
            "id": name,
            "kind": "item",
            "name": locale_name(locales, "item", name),
            "gate": item_gate(name),
            "icon": icon,
            "placeResult": proto.get("place_result"),
        }
        item_records[name] = record
        if not proto.get("place_result"):
            catalog["items"].append(record)

    for name, proto in sorted(fluids.items()):
        if proto.get("hidden") or proto.get("parameter") or name.endswith("-unknown") or proto.get("subgroup") == "parameters":
            continue
        image = render_icon(proto, 64)
        if image is None:
            continue
        icon = save_icon(image, ASSET_DIR / "icons" / f"fluid-{name}.png")
        gate = "steam-power" if name in {"water", "steam"} else unlock_gate.get(name, "oil")
        catalog["fluids"].append(
            {
                "id": name,
                "kind": "fluid",
                "name": locale_name(locales, "fluid", name),
                "gate": gate,
                "icon": icon,
            }
        )

    placed = {}
    for item_name, proto in items.items():
        place = proto.get("place_result")
        if not place:
            continue
        if not visible_item(proto) and item_name != "rocket-part":
            continue
        type_name, entity = find_entity(raw, place)
        if not entity:
            continue
        placed[place] = (item_name, proto, type_name, entity)

    for entity_name, (item_name, item_proto, type_name, entity) in sorted(placed.items()):
        icon_record = item_records.get(item_name)
        if not icon_record:
            image = render_icon(item_proto, 64) or render_icon(entity, 64)
            if image is None:
                continue
            icon_record = {
                "icon": save_icon(image, ASSET_DIR / "icons" / f"{item_name}.png")
            }
        sprite = extract_sprite(entity)
        sprite_info = None
        if sprite is not None:
            sprite_info = save_icon(sprite, ASSET_DIR / "entities" / f"{entity_name}.png")
        catalog["buildings"].append(
            {
                "id": entity_name,
                "kind": "building",
                "name": locale_name(locales, "entity", entity_name) or locale_name(locales, "item", item_name),
                "gate": item_gate(item_name),
                "icon": icon_record["icon"],
                "sprite": sprite_info,
                "entityType": type_name,
                "item": item_name,
            }
        )

    for type_name in EQUIPMENT_TYPES:
        for name, proto in sorted((raw.get(type_name) or {}).items()):
            if proto.get("hidden") or name.endswith("-unknown") or name == "equipment-ghost":
                continue
            item_proto = items.get(name, proto)
            image = render_icon(item_proto, 64)
            if image is None and proto.get("sprite"):
                sprite = proto["sprite"]
                path = resolve_game_path(sprite.get("filename", ""))
                if path and path.exists():
                    image = crop_icon(Image.open(path), sprite.get("width") or 64)
            if image is None:
                continue
            icon = save_icon(image, ASSET_DIR / "equipment" / f"{name}.png")
            catalog["equipment"].append(
                {
                    "id": name,
                    "kind": "equipment",
                    "name": locale_name(locales, "equipment", name),
                    "gate": item_gate(name) if name in item_records or name in unlock_gate or name in start_items else "utility",
                    "icon": icon,
                }
            )

    for name, proto in sorted(technologies.items()):
        if proto.get("hidden"):
            continue
        image = render_icon(proto, 256)
        if image is None:
            continue
        icon = save_icon(image, ASSET_DIR / "technology" / f"{name}.png")
        catalog["technologies"].append(
            {
                "id": name,
                "kind": "technology",
                "name": locale_name(locales, "technology", name),
                "gate": tech_gates[name],
                "icon": icon,
                "prerequisites": proto.get("prerequisites") or [],
            }
        )

    by_gate = {gate["id"]: {**gate, "items": [], "fluids": [], "buildings": [], "equipment": [], "technologies": []} for gate in GATES}
    for kind in ("items", "fluids", "buildings", "equipment", "technologies"):
        for record in catalog[kind]:
            by_gate[record["gate"]][kind].append(record["id"])

    for index, gate in enumerate(GATES, start=1):
        entry = by_gate[gate["id"]]
        icon_name = gate["icon"]
        icon_src = f"assets/vanilla/icons/{icon_name}.png"
        if not (ROOT / icon_src).exists():
            icon_src = f"assets/vanilla/technology/{icon_name}.png"
        catalog["gates"].append(
            {
                "step": index,
                "id": gate["id"],
                "name": gate["name"],
                "summary": gate["summary"],
                "trigger": gate["trigger"],
                "icon": icon_src,
                "items": entry["items"],
                "fluids": entry["fluids"],
                "buildings": entry["buildings"],
                "equipment": entry["equipment"],
                "technologies": entry["technologies"],
            }
        )

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "catalog.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")

    print("items", len(catalog["items"]))
    print("fluids", len(catalog["fluids"]))
    print("buildings", len(catalog["buildings"]))
    print("equipment", len(catalog["equipment"]))
    print("technologies", len(catalog["technologies"]))
    missing_sprites = [b["id"] for b in catalog["buildings"] if not b.get("sprite")]
    print("buildings missing sprites", len(missing_sprites))
    if missing_sprites:
        print(" ", ", ".join(missing_sprites[:20]))
    for gate in catalog["gates"]:
        total = sum(len(gate[kind]) for kind in ("items", "fluids", "buildings", "equipment", "technologies"))
        print(f"{gate['step']:02d} {gate['id']}: {total}")


if __name__ == "__main__":
    main()
