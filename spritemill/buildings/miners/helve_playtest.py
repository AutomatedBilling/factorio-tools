"""Run python -m buildings.miners.helve_playtest to install and create a fresh review save."""
from pathlib import Path
import json
import shutil
import subprocess
from tempfile import mkdtemp
from core.paths import GAME, MOD_ROOT, PREVIEW, PREVIEW_MOD
from buildings.miners import helve_animation


def install():
    source = PREVIEW/"helve-miner"
    dst = MOD_ROOT/"graphics/entity/helve-miner"
    dst.mkdir(exist_ok=True,parents=True)
    helve_animation.directions()
    for facing in helve_animation.FACINGS:
        (dst/facing).mkdir(exist_ok=True)
        for name in ("idle","shadow","working","working-shadow"):
            shutil.copy2(source/facing/f"{name}.png",dst/facing)
    shutil.copy2(PREVIEW_MOD/"helve-miner-preview.lua",MOD_ROOT)


# Only the disposable copy gets this setup script.
SETUP = """
local review = require("helve-miner-preview")
script.on_init(function()
  if remote.interfaces.freeplay then
    remote.call("freeplay","set_skip_intro",true)
    remote.call("freeplay","set_disable_crashsite",true)
  end
  local s = game.surfaces[1]
  s.request_to_generate_chunks({0,0},1)
  s.force_generate_chunk_requests()
  s.daytime = 0
  s.freeze_daytime = true
  for _,e in pairs(s.find_entities_filtered{area={{-10,-9},{10,9}}}) do e.destroy() end
  local tiles={}
  for x=-10,9 do for y=-9,8 do
    tiles[#tiles+1]={name="grass-1",position={x,y}}
  end end
  s.set_tiles(tiles)
  for x=-8,7 do for y=-6,1 do
    s.create_entity{name="iron-ore",amount=1000,position={x+.5,y+.5}}
  end end
  local f = game.forces.player
  f.set_spawn_position({0,3},s)
  assert(review.place(s,f,{x=0,y=-4}))
  local a=s.find_entity("burner-mining-drill",{-2,0})
  local b=s.find_entity("spritemill-helve-miner",{2,0})
  assert(a and b and a.direction==b.direction and b.direction==defines.direction.south)
  assert(math.abs(a.bounding_box.right_bottom.y-b.bounding_box.right_bottom.y)<0.001)
  local drills = {a,b}
  local seen = {}
  for i=1,4 do
    assert(b.rotate(), "Cannot rotate helve miner")
    assert(not seen[b.direction])
    seen[b.direction] = true
  end
  assert(b.direction == defines.direction.south)
  for _,spec in ipairs({{"west",-6,0},{"north",0,-4},{"east",6,0}}) do
    local dir = defines.direction[spec[1]]
    local d = s.create_entity{name=b.name,position={spec[2],spec[3]},force=f,direction=dir}
    assert(d and d.direction==dir)
    table.insert(drills,d)
  end
  storage.pairs = {}
  for _,drill in ipairs(drills) do
    local pos=drill.drop_position
    local chest=s.create_entity{name="wooden-chest",force=f,
      position={math.floor(pos.x)+.5,math.floor(pos.y)+.5}}
    assert(chest and drill.insert{name="coal",count=50}==50)
    table.insert(storage.pairs,{drill,chest})
  end
  log("Helve pair passed")
end)
script.on_nth_tick(60,function(event)
  if #game.players>0 or event.tick>720 then return end
  for _,pair in ipairs(storage.pairs) do
    local drill,chest=pair[1],pair[2]
    if event.tick==180 then assert(drill.status==defines.entity_status.working) end
    if event.tick==480 then
      assert(chest.get_item_count("iron-ore")>0)
      chest.clear_items_inside()
      chest.insert{name="coal",count=10000}
    elseif event.tick==720 then
      assert(drill.status~=defines.entity_status.working)
    end
  end
  if event.tick==720 then log("Helve mining and blocked output passed") end
end)
script.on_event(defines.events.on_player_created,function(event)
  local player=game.get_player(event.player_index)
  player.teleport({0,3})
  player.zoom=1.45
  player.print("All four Helve miner views are fueled. Hover and press R to rotate. Outputs face the chests.")
  log("Helve review player ready")
end)
"""


if __name__ == "__main__":
    install()
    root = Path(mkdtemp(dir=PREVIEW/"helve-miner",prefix="play-"))
    mods = root/"mods"
    mod = mods/MOD_ROOT.name
    shutil.copytree(MOD_ROOT,mod)
    with (mod/"control.lua").open("a",encoding="utf8") as stream:
        stream.write(SETUP)
    (mods/"mod-list.json").write_text(json.dumps({"mods":[{"name":n,"enabled":True}
        for n in ("base",mod.name)]}))
    config = root/"config.ini"
    config.write_text(f"[path]\nread-data={GAME.as_posix()}/data\nwrite-data={root.as_posix()}\n")
    save = root/"helve.zip"
    args = [GAME/"bin/x64/factorio.exe","--config",config,"--mod-directory",mods]
    run = subprocess.run([*args,"--disable-audio","--map-gen-seed","123","--create",save],
                         cwd=root,capture_output=True,text=True,errors="replace",timeout=90)
    if run.returncode or "Helve pair passed" not in run.stdout:
        raise SystemExit(run.stdout[-1800:]+run.stderr)
    run = subprocess.run([*args,"--disable-audio","--benchmark",save,"--benchmark-ticks","730",
                          "--benchmark-runs","1"],cwd=root,capture_output=True,text=True,
                         errors="replace",timeout=90)
    if run.returncode or "Helve mining and blocked output passed" not in run.stdout:
        raise SystemExit(run.stdout[-1800:]+run.stderr)
    print("Helve four-way rotation, mining and blocked output passed",root)


