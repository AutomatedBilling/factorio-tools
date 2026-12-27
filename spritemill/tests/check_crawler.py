"""Run a disposable base-only Factorio scenario against both crawler stances."""

import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import json
import os
import shutil
import subprocess
from tempfile import TemporaryDirectory

from vehicles.forest_crawler.crawler_export import MOD, check
from core.paths import PREVIEW
from core.preview import GAME


SCENARIO = """
local function place(surface, pos, orientation)
  local crawler = assert(surface.create_entity{
    name="forest-crawler", position=pos, force="player", raise_built=true,
  })
  crawler.orientation = orientation
  assert(crawler.get_fuel_inventory().insert{name="wood", count=30} == 30)
  return crawler
end

script.on_init(function()
  local s = game.surfaces[1]
  s.request_to_generate_chunks({0,0}, 2)
  s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities_filtered{area={{-22,-15},{22,55}}}) do
    if e.valid and e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x=-22,22 do for y=-15,55 do
    tiles[#tiles+1] = {name="grass-1", position={x,y}}
  end end
  s.set_tiles(tiles)
  s.always_day = false
  s.freeze_daytime = true
  s.daytime = 0
  storage.crawler = place(s, {-12, 8}, 0.25)
  storage.row = {}
  for i=0,3 do
    local x = -9 + 6*i
    local demo = place(s, {x, 27}, 0.5)
    storage.row[i+1] = demo
  end
  storage.tree = assert(s.create_entity{name="tree-01", position={-6,8}})
  log("Crawler placement passed")
end)

script.on_event(defines.events.on_tick, function(e)
  local c = storage.crawler
  if e.tick == 1 then
    local driver = c.surface.create_entity{name="character", position={-12,9}, force="player"}
    c.set_driver(driver)
    assert(c.get_driver())
    c.autopilot_destination = {11,8}
    for i, demo in ipairs(storage.row) do
      local x = demo.position.x
      demo.set_driver(demo.surface.create_entity{name="character", position={x,26}, force="player"})
      demo.autopilot_destination = {x,31}
    end
  end
  if e.tick == 182 then
    for i, demo in ipairs(storage.row) do
      local pos = demo.position
      demo.autopilot_destination = {pos.x + (i-2)*4, pos.y + 10}
    end
  end
  if e.tick == 160 then c.surface.daytime = 0.5 end
  if e.tick == 100 or e.tick == 180 or e.tick == 232 then
    if SCREENSHOTS then
      local pos = storage.row[2].position
      game.take_screenshot{surface=c.surface, position={pos.x+3, pos.y-0.4}, resolution={1800,500},
        zoom=2, path="crawler-"..e.tick..".png", show_gui=false, anti_alias=true}
    end
  elseif e.tick == 240 then
    log("Crawler position: " .. serpent.line(c.position))
    assert(c.position.x > -9, "crawler failed to walk east")
    assert(not storage.tree.valid, "tree not harvested")
    assert(c.get_fuel_inventory().get_item_count("wood") > 30, "no harvested fuel")
    log("Crawler walk and harvest passed")
    if not SCREENSHOTS then script.finish_test(true) end
  end
end)
"""


def run(rotating, graphics):
    mode = "rotating" if rotating else "fixed"
    with TemporaryDirectory(prefix="crawler-test-") as tmp:
        root = Path(tmp)
        mod = root / "mods" / "forest-crawler"
        shutil.copytree(MOD, mod, ignore=shutil.ignore_patterns(".git", "*.zip"))
        if rotating:
            setting = mod / "settings.lua"
            setting.write_text(setting.read_text().replace("default_value = false", "default_value = true"))
        expected = "g.animation.direction_count" if rotating else "1"
        with (mod / "data.lua").open("a", encoding="utf-8") as f:
            f.write(f"""
local g = vehicle.graphics_set
assert(g.base_animation.direction_count == {expected})
assert(g.shadow_base_animation.direction_count == {expected})
assert(#vehicle.spider_engine.legs == 4 and #g.light_positions == 2)
for _, t in pairs(g.light_positions) do assert(#t == g.animation.direction_count) end
""")
        scenario = (mod.parent / "crawler-camera") if graphics else (mod / "scenarios" / "check")
        scenario.mkdir(parents=True)
        (scenario / "control.lua").write_text(
            f"local SCREENSHOTS = {str(graphics).lower()}\n" + SCENARIO, encoding="utf-8")
        mods = [{"name": name, "enabled": True} for name in ("base", mod.name)]
        if graphics:
            info = dict(name=scenario.name, title="Crawler camera", author="Spritemill",
                        version="0.0.1", factorio_version="2.1", dependencies=["forest-crawler"])
            (scenario / "info.json").write_text(json.dumps(info), encoding="utf-8")
            mods.append({"name": scenario.name, "enabled": True})
        mods.extend({"name": name, "enabled": False}
                    for name in ("quality", "space-age", "elevated-rails", "recycler"))
        (mod.parent / "mod-list.json").write_text(json.dumps({"mods": mods}), encoding="utf-8")
        config = root / "config.ini"
        config.write_text(f"[path]\nread-data={GAME.as_posix()}/data\nwrite-data={root.as_posix()}\n"
                          "[other]\ncheck-updates=false\n[graphics]\nfull-screen=false\n", encoding="utf-8")

        def launch(*options):
            env = os.environ.copy()
            if graphics and (GAME / "bin/x64/steam_api64.dll").is_file():
                env.setdefault("SteamAppId", "427520")
            result = subprocess.run(
                [str(GAME / "bin/x64/factorio.exe"), "--config", str(config),
                 "--mod-directory", str(mod.parent), "--disable-audio", *options],
                cwd=root, env=env, capture_output=True, text=True, errors="replace", timeout=100)
            if result.returncode:
                raise SystemExit(result.stdout + result.stderr)
            return result.stdout

        if graphics:
            save = str(root / "test.zip")
            launch("--map-gen-seed", "123", "--create", save)
            log = launch("--window-size", "1024x768", "--benchmark-graphics", save,
                         "--benchmark-ticks", "265", "--benchmark-runs", "1")
        else:
            log = launch("--test-scenario", "forest-crawler/check", "--test-ticks", "300")
        if "Crawler walk and harvest passed" not in log:
            raise SystemExit(log)
        if graphics:
            dest = PREVIEW / "crawler-game"
            dest.mkdir(parents=True, exist_ok=True)
            for tick in (100, 180, 232):
                capture = root / "script-output" / f"crawler-{tick}.png"
                if not capture.exists():
                    raise SystemExit(log + f"\nMissing {capture.name}")
                shutil.copy2(capture, dest / f"{mode}-{tick}.png")
        print(f"Factorio {mode}: placement, walking and harvesting passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--graphics", action="store_true")
    parser.add_argument("--directions", type=int, choices=(16, 64), default=64)
    args = parser.parse_args()
    check(MOD, args.directions)
    for rotate in (False, True):
        run(rotate, args.graphics)
