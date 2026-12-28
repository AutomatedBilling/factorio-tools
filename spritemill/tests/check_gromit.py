"""Check the installed handcar in an isolated temporary Factorio graphics benchmark."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.paths import GAME
from vehicles.gromit_engine.pack import DEST, SOURCE

CAMERA = """
local reverse_bend = CHECK_BEND
script.on_init(function()
  local s = game.surfaces[1]
  s.request_to_generate_chunks({64,0},3)
  s.force_generate_chunk_requests()
  local tiles = {}
  for x=39,119 do for y=-25,25 do tiles[#tiles+1]={name="grass-1",position={x,y}} end end
  s.set_tiles(tiles)
  for _,e in pairs(s.find_entities_filtered{area={{40,-24},{118,24}}}) do
    if e.valid and e.type~="character" then e.destroy() end
  end
  s.always_day=true
  local function put(name,x,y,dir)
    return assert(s.create_entity{name=name,position={x+64,y},direction=dir,force="player"},name)
  end
  for i=-9,9,2 do
    put("straight-rail",-7,i,0)
    put("straight-rail",-3,i,0)
    put("straight-rail",i+10,-3,4)
    put("straight-rail",i+10,3,4)
  end
  put("locomotive",-7,0,0)
  storage.probe=put("gromit-engine",-3,0,0)
  put("locomotive",8,-3,4)
  local c=put("gromit-engine",8,3,4)
  c.get_fuel_inventory().insert{name="coal",count=25}
  storage.car=c
  for x=7,29,2 do put("straight-rail",x,-17,4) end
  local lead=put("gromit-engine",24,-17,4)
  local wagon=put("cargo-wagon",17,-17,4)
  assert(lead.train==wagon.train,"not coupled")
  storage.lead,storage.wagon=lead,wagon
  remote.call("pose-test","cycle",lead)
  remote.call("pose-test","legacy",lead)
  lead.get_fuel_inventory().insert{name="coal",count=25}
  for i=1,10 do
    local last=lead.train.get_rail_end(defines.rail_direction.front)
    while last.move_natural() do end
    local turn = i<=4 and 1 or 0
    if reverse_bend and (i==1 or i==4) then turn=-1 end
    local want=(last.location.direction+turn)%16
    local placed
    for _,ext in pairs(last.get_rail_extensions("rail")) do
      if ext.goal.direction==want then
        placed=s.create_entity{name=ext.name,position=ext.position,direction=ext.direction,
                               force="player",snap_to_grid=false}
        break
      end
    end
    assert(placed,"curve extension "..i)
  end
end)
script.on_event(defines.events.on_tick,function(e)
  local car=storage.probe
  local function pose(engine, expected)
    local n=0
    for _,o in pairs(rendering.get_all_objects("gromit-engine")) do
      if o.target.entity==engine and o.render_layer=="higher-object-under" then
        assert(o.sprite:find("gromit-"..expected.."-",1,true),o.sprite)
        n=n+1
      end
    end
    assert(n==1,"train body count "..n)
  end
  local function cycle(engine)
    remote.call("pose-test","cycle",engine)
  end
  if e.tick==4 then
    pose(car,"nap")
    cycle(storage.car)
    pose(storage.lead,"ready")
  elseif e.tick==7 then
    pose(storage.car,"ready")
    cycle(storage.car)
  elseif e.tick==10 then
    pose(storage.car,"ready")
    pose(car,"nap")
    assert(not storage.car.get_driver())
    game.take_screenshot{surface=car.surface,position={car.position.x,car.position.y-.5},
      resolution={640,896},zoom=4,path="sleeping.png",show_gui=false,anti_alias=true}
  elseif e.tick==47 then
    cycle(storage.car)
  elseif e.tick==50 then
    pose(storage.car,"nap")
    pose(storage.lead,"ready")
    log("Passenger cycle passed")
  end
  local f,b=defines.rail_direction.front,defines.rail_direction.back
  local function check(front,rear)
    local count=0
    local overlays = rendering.get_all_objects("gromit-engine")
    local expected=2+2*((front and 1 or 0)+(rear and 1 or 0))+(e.tick==39 and 4 or 3)
    assert(#overlays==expected,"unexpected overlay count "..#overlays.." at "..e.tick)
    for _,o in pairs(overlays) do
      if o.target.entity==car and o.render_layer=="object-under" then
        count=count+1
        local dy=o.target.offset.y or o.target.offset[2]
        assert((dy<0 and front) or (dy>0 and rear),"coupler on empty end")
      end
    end
    assert(count==(front and 1 or 0)+(rear and 1 or 0),"coupler count "..count.." at "..e.tick)
  end
  local function wagon(y)
    return assert(car.surface.create_entity{name="cargo-wagon",position={61,y},force="player",direction=0})
  end
  if e.tick==12 then check(false,false) storage.a=wagon(-7)
  elseif e.tick==16 then check(true,false) storage.b=wagon(7)
  elseif e.tick==20 then
    check(true,true)
    game.take_screenshot{surface=car.surface,position={61,0},resolution={440,1200},
      zoom=2,path="both.png",show_gui=false,anti_alias=true}
  elseif e.tick==23 then assert(car.disconnect_rolling_stock(f))
  elseif e.tick==26 then check(false,true) assert(car.connect_rolling_stock(f))
  elseif e.tick==29 then check(true,true) storage.b.destroy()
  elseif e.tick==32 then check(true,false) storage.a.destroy()
  elseif e.tick==35 then
    check(false,false)
    storage.other=assert(car.surface.create_entity{name="gromit-engine",position={61,-7},force="player",direction=8})
  elseif e.tick==39 then
    assert(car.get_connected_rolling_stock(f)==storage.other)
    check(true,false)
    storage.other.destroy()
  elseif e.tick==42 then check(false,false) log("Conditional couplers passed") end
  local c=storage.car
  local lead=storage.lead
  pose(lead,"ready")
  if e.tick==52 then
    lead.set_driver(lead.surface.create_entity{name="character",position={86,-14},force="player"})
    assert(remote.call("pose-test","paw",lead))
    storage.trips=0
  elseif e.tick==84 then
    cycle(lead)
    assert(remote.call("pose-test","paw",lead))
  elseif e.tick==119 then
    assert(not remote.call("pose-test","paw",lead))
    assert(remote.call("pose-test","paw",lead))
  elseif e.tick==154 then
    lead.set_driver(nil)
  end
  if e.tick>=53 and e.tick<=156 then
    local ball
    for _,o in pairs(rendering.get_all_objects("gromit-engine")) do
      if o.sprite=="gromit-paw" then
        assert(not ball,"duplicate paw")
        ball=o
      end
    end
    if ball and not storage.flying then storage.trips=storage.trips+1 end
    storage.flying=ball~=nil
    if e.tick==156 then
      assert(not ball and storage.trips>=5,"practice flight or exit failed")
      log("Paw flights passed "..storage.trips)
    end
    if e.tick>=53 and e.tick<=65 then
      game.take_screenshot{surface=lead.surface,position={lead.position.x+3,lead.position.y},
        resolution={768,512},zoom=4,path="paw-"..e.tick..".png",show_gui=false,anti_alias=true}
    end
  end
  if e.tick==10 or e.tick==65 or e.tick==95 or e.tick==97 or e.tick==130 or e.tick==165 then
    game.take_screenshot{surface=lead.surface,position={lead.position.x,lead.position.y-.5},
      resolution={896,896},zoom=4,path="ready-"..e.tick..".png",show_gui=false,anti_alias=true}
  end
  assert(lead.train==storage.wagon.train)
  local closeup = reverse_bend and e.tick>=42 and e.tick<=170
  if closeup or (not reverse_bend and (e.tick==10 or e.tick==65 or e.tick==95 or e.tick==130 or e.tick==165)) then
    local pos=lead.position
    local back=storage.wagon.position
    if not reverse_bend then log("Coupled "..e.tick.." "..lead.orientation.." "..storage.wagon.orientation) end
    game.take_screenshot{surface=c.surface,position={(pos.x+back.x)/2,(pos.y+back.y)/2-.5},
      resolution=closeup and {384,384} or {1152,1152},zoom=closeup and 4 or 2,path="curve-"..e.tick..".png",show_gui=false,anti_alias=true}
  end
  if e.tick>=15 and e.tick<172 then lead.train.speed=.16 end
  if e.tick==170 then
    if reverse_bend then
      assert(lead.position.x>100,"S-bend motion failed")
    else
      assert(lead.position.y>-6 and lead.orientation>.44,"curve motion failed")
    end
    log("Coupled curve passed")
  end
  if e.tick==10 then
    game.take_screenshot{surface=c.surface,position={66,0},resolution={1440,768},
      zoom=1.8,path="compare.png",show_gui=false,anti_alias=true}
  elseif e.tick==15 then
    c.set_driver(c.surface.create_entity{name="character",position={72,5},force="player"})
    assert(c.get_driver())
    c.train.speed=.12
  elseif e.tick==45 then
    log("Handcar at "..serpent.line(c.position))
    assert(c.position.x>73)
    log("Handcar motion passed")
  end
end)
"""


def run():
    with TemporaryDirectory(prefix="handcar-") as tmp:
        root = Path(tmp)
        mods = root / "mods"
        camera = mods / "handcar-camera"
        camera.mkdir(parents=True)
        trial = "--trial" in sys.argv
        shutil.copytree(DEST.parents[1], mods / "gromit-engine", ignore=shutil.ignore_patterns(".git"))
        # Exercise the real input handler with a test seat in the disposable mod only.
        with (mods / "gromit-engine/control.lua").open("a") as control:
            control.write("""
remote.add_interface("pose-test",{
  paw=function(engine) return paw.toggle(storage.handcars[engine.unit_number]) end,
  cycle=function(engine)
    cycle_mode{vehicle=engine,position=engine.position,create_local_flying_text=function() end}
  end,
  legacy=function(engine)
    couplers.rescan()
    storage.handcars[engine.unit_number].passenger=rendering.draw_sprite{
      sprite="gromit-ready-64",target=engine,surface=engine.surface,render_layer="higher-object-above"}
  end
})
""")
        if trial:
            shutil.copytree(SOURCE/"trial/graphics/handcar", mods/"gromit-engine/graphics/handcar",dirs_exist_ok=True)
            lua = mods / "gromit-engine/data.lua"
            lua.write_text(lua.read_text().replace("1, 8 do","1, 1 do").replace("body_directions = 256","body_directions = 32").replace("direction_count = 256","direction_count = 32"))
        bend = "--bend" in sys.argv
        (camera / "control.lua").write_text(CAMERA.replace("CHECK_BEND",str(bend).lower()))
        (camera / "info.json").write_text(json.dumps(dict(name=camera.name, title="Camera",
            author="SpriteMill", version="0.0.1", factorio_version="2.1", dependencies=["gromit-engine"])))
        names = ["base","gromit-engine",camera.name,"quality","space-age","elevated-rails","recycler"]
        (mods / "mod-list.json").write_text(json.dumps({"mods":[dict(name=n,enabled=i<3)
                                                                for i,n in enumerate(names)]}))
        config = root / "config.ini"
        config.write_text(f"[path]\nread-data={GAME.as_posix()}/data\nwrite-data={root.as_posix()}\n"
                          "[other]\ncheck-updates=false\n[graphics]\nfull-screen=false\n")
        env = os.environ.copy()
        env.setdefault("SteamAppId","427520")
        save = str(root / "test.zip")
        for args in (["--create",save],["--window-size","1024x768","--benchmark-graphics",save,
                                        "--benchmark-ticks","180","--benchmark-runs","1"]):
            result = subprocess.run([str(GAME / "bin/x64/factorio.exe"),"--config",str(config),
                                     "--mod-directory",str(mods),"--disable-audio",*args],
                                    cwd=root,env=env,capture_output=True,text=True,errors="replace",timeout=100)
            if result.returncode:
                raise SystemExit(result.stdout[-2000:]+result.stderr[-500:])
        assert "Coupled curve passed" in result.stdout and "Handcar motion passed" in result.stdout, result.stdout[-1400:]
        assert "Conditional couplers passed" in result.stdout, result.stdout[-1400:]
        print("Conditional couplers passed")
        assert "Passenger cycle passed" in result.stdout
        print("Passenger cycle passed")
        assert "Paw flights passed" in result.stdout
        print([line for line in result.stdout.splitlines() if "Paw flights passed" in line])
        dest = SOURCE / "conditional-bend" if bend else SOURCE
        dest.mkdir(exist_ok=True)
        for tick in range(53,66):
            shot = f"paw-{tick}.png"
            shutil.copyfile(root / "script-output"/shot, dest/shot)
        shutil.copyfile(root / "script-output/compare.png", dest / "compare.png")
        shutil.copyfile(root / "script-output/both.png", dest / "both.png")
        shutil.copyfile(root / "script-output/sleeping.png", dest / "sleeping.png")
        for tick in (10,65,95,97,130,165):
            shot = f"ready-{tick}.png"
            shutil.copyfile(root / "script-output"/shot, dest/shot)
        for tick in (range(42,171) if bend else (10,65,95,130,165)):
            shot = f"curve-{tick}.png"
            shutil.copyfile(root / "script-output"/shot, dest/shot)
        print(*[line for line in result.stdout.splitlines() if "Coupled " in line],sep="\n")
        print("Handcar placement, driver, motion and screenshot passed")


if __name__ == "__main__":
    run()
