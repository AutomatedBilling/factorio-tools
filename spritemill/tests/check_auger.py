"""Test the Auger through idle, working and blocked states in a disposable world."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import json
import shutil
import subprocess
from tempfile import TemporaryDirectory

from buildings.miners import auger_animation
import make
from check import check_bundle
from core.preview import GAME
from core.subjects import SUBJECTS


INIT = """
local preview = require("auger-preview")
script.on_init(function()
  local surface = game.surfaces[1]
  local force = game.forces.player
  local origin = {x = 0, y = -4}
  surface.request_to_generate_chunks({0, 0}, 1)
  surface.force_generate_chunk_requests()
  for _, entity in pairs(surface.find_entities_filtered{area = {{-5,-3},{5,3}}}) do
    entity.destroy()
  end
  for x = -4, 3 do
    for y = -2, 1 do
      surface.set_tiles({{name = "grass-1", position = {x,y}}})
      surface.create_entity{name = "iron-ore", amount = 500, position = {x+0.5,y+0.5}}
    end
  end
  assert(preview.place(surface, force, origin), "Could not place the two drills")
  local stock = surface.find_entity("burner-mining-drill", {-2,0})
  local auger = surface.find_entity("spritemill-auger-drill", {2,0})
  assert(auger.direction == defines.direction.south and auger.direction == stock.direction)
  assert(math.abs(auger.drop_position.x - stock.drop_position.x - 4) < 0.01)
  assert(auger.drop_position.y == stock.drop_position.y)
  assert(not preview.place(surface, force, origin), "Occupied sites must be refused")
  assert(stock.valid and auger.valid)
  storage.drills = {stock, auger}
  storage.receivers = {}
  for _, drill in ipairs(storage.drills) do
    local pos = drill.drop_position
    local chest = surface.create_entity{name = "wooden-chest", force = force,
      position = {math.floor(pos.x) + 0.5, math.floor(pos.y) + 0.5}}
    assert(chest)
    table.insert(storage.receivers, chest)
  end
  log("Spritemill Auger placement passed")
end)
script.on_nth_tick(60, function(event)
  for i, drill in ipairs(storage.drills) do
    local chest = storage.receivers[i]
    if event.tick == 60 then
      assert(drill.status == defines.entity_status.no_fuel, drill.name .. " not idle without coal")
      assert(drill.insert{name = "coal", count = 2} == 2)
    elseif event.tick == 180 then
      assert(drill.status == defines.entity_status.working, drill.name .. " not working")
    elseif event.tick == 600 then
      assert(chest.get_item_count("iron-ore") > 0, "Empty receiver " .. i)
      chest.clear_items_inside()
      chest.insert{name = "coal", count = 10000}
    elseif event.tick == 960 then
      assert(drill.status ~= defines.entity_status.working, drill.name .. " still working with blocked output")
    end
  end
  if event.tick == 960 then log("Spritemill Auger delivery passed") end
end)
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--installed", action="store_true", help="test a copy of the complete local preview mod")
    args = parser.parse_args()
    subject = SUBJECTS["auger-static"]
    check_bundle(make.OUTPUT, subject.stem, subject.profile)
    auger_animation.check(make.OUTPUT)
    exe = GAME / "bin" / "x64" / "factorio.exe"
    with TemporaryDirectory(prefix="spritemill-check-") as temp:
        root = Path(temp)
        mod = root / "mods" / "spritemill-preview"
        if args.installed:
            shutil.copytree(make.MOD_ROOT, mod)
        else:
            mod.mkdir(parents=True)
            info = dict(name=mod.name, title="Auger test", author="Spritemill",
                        version="0.0.1", factorio_version="2.1")
            (mod / "info.json").write_text(json.dumps(info), encoding="utf-8")
            make.install(make.OUTPUT, subject.stem, mod)
            (mod / "data.lua").write_text('require("auger-preview").register()\n', encoding="utf-8")
            (mod / "control.lua").write_text('require("auger-preview").commands()\n', encoding="utf-8")
        with (mod / "control.lua").open("a", encoding="utf-8") as control:
            control.write(INIT)
        mods = [{"name": name, "enabled": True} for name in ("base", "spritemill-preview")]
        (mod.parent / "mod-list.json").write_text(json.dumps({"mods": mods}), encoding="utf-8")
        config = root / "config.ini"
        config.write_text(f"[path]\nread-data={GAME.as_posix()}/data\nwrite-data={root.as_posix()}\n",
                          encoding="utf-8")
        save = str(root / "test.zip")
        for step, options in (
            ("placement", ["--map-gen-seed", "123", "--create", save]),
            ("delivery", ["--benchmark", save, "--benchmark-ticks", "970", "--benchmark-runs", "1"]),
        ):
            result = subprocess.run(
                [str(exe), "--config", str(config), "--mod-directory", str(mod.parent),
                 "--disable-audio", *options],
                cwd=root, capture_output=True, text=True, errors="replace", timeout=90,
            )
            if result.returncode or f"Spritemill Auger {step} passed" not in result.stdout:
                raise SystemExit(result.stdout + result.stderr)
            print(f"Factorio: {step} passed.")


if __name__ == "__main__":
    main()
