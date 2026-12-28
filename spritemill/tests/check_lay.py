"""Exercise the installed Lay path using a temporary map and a scripted driver."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from check_gromit import DEST, SOURCE, GAME

HOOK = """
remote.add_interface("lay-test",{
  wake=function(engine)
    set_mode(engine,"lay")
  end,
  drive=function(engine,turn)
    local player={position=engine.position,create_local_flying_text=function() end}
    local original=turn_delta
    turn_delta=function() return turn end
    try_lay(player,engine)
    turn_delta=original
    local state=storage.handcars[engine.unit_number]
    local f=state.flight
    return f and (game.tick-f.start) or -1, f and f.leg or -1
  end
})
"""
SCENARIO = """
script.on_init(function()
  local s=game.surfaces[1]
  s.request_to_generate_chunks({64,0},4)
  s.force_generate_chunk_requests()
  for _,e in pairs(s.find_entities_filtered{area={{35,-52},{130,55}}}) do
    if e.valid and e.type~="character" then e.destroy() end
  end
  local tiles={}
  for x=36,129 do for y=-52,54 do
    tiles[#tiles+1]={name=(x>=78 and x<82 and y>=-34 and y<=-26) and "water" or "grass-1",position={x,y}}
  end end
  s.set_tiles(tiles)
  s.always_day=true
  storage.trains={}
  for i,y in ipairs{-30,0,30,-46,46} do
    local function put(name,x)
      return assert(s.create_entity{name=name,position={x,y},direction=4,force="player"},name)
    end
    for x=43,67,2 do put("straight-rail",x) end
    local x0=i==4 and 65 or 60
    local engine=put("gromit-engine",x0)
    local w=put("cargo-wagon",x0-7)
    if i==5 then put("steel-chest",69) end
    assert(engine.train==w.train)
    engine.get_fuel_inventory().insert{name="coal",count=25}
    w.insert{name="rail",count=i==3 and 2 or 80}
    w.insert{name="landfill",count=100}
    engine.set_driver(s.create_entity{name="character",position={60,y+4},force="player"})
    remote.call("lay-test","wake",engine)
    storage.trains[i]=engine
  end
end)
script.on_event(defines.events.on_tick,function(e)
  local t=e.tick
  for i,engine in ipairs(storage.trains) do
    local train=engine.train
    train.speed=i==3 and .08 or .2
    local last=train.front_end.make_copy()
    while last.move_natural() do end
    local pt=last.location.position
    local before=train.get_item_count("rail")
    local turn=0
    if i==2 then
      if t<45 then turn=1 elseif t>=81 and t<145 then turn=-1 end
    end
    local age,leg=remote.call("lay-test","drive",engine,turn)
    local after=train.get_item_count("rail")
    if i==5 then assert(after==80,"built through obstacle") end
    if t>120 and (i==3 or i==5) then assert(age==-1,"stale flight") end
    if after<before then
      local endrail=train.front_end.make_copy()
      while endrail.move_natural() do end
      local r=endrail.rail
      log("BUILD "..table.concat({t,i,r.name,r.position.x,r.position.y,r.direction,after,train.get_item_count("landfill"),engine.position.x,engine.position.y,pt.x,pt.y,train.speed},",").." flight="..age.."/"..leg)
    end
    if i==1 and t>=32 and t<=51 then
      game.take_screenshot{surface=engine.surface,position={engine.position.x+3,engine.position.y},
        resolution={768,512},zoom=4,path="lay-"..t..".png",show_gui=false,anti_alias=true}
    end
  end
  if t==175 then log("Lay run passed") end
end)
"""

def run():
    dest=SOURCE/"lay"
    dest.mkdir(exist_ok=True)
    baseline="--baseline" in sys.argv
    ghost="--ghost" in sys.argv
    hook=HOOK
    scenario=SCENARIO
    if ghost:
        scenario=Path(__file__).with_name("ghost_scenario.lua").read_text()
        hook="""
remote.add_interface("ghost-test",{
  wake=function(engine) set_mode(engine,"ghost") end,
  drive=function(engine)
    try_ghost({position=engine.position,create_local_flying_text=function() end},engine)
  end
})
"""
    with TemporaryDirectory(prefix="lay-") as tmp:
        root=Path(tmp)
        mods=root/"mods"
        camera=mods/"lay-camera"
        camera.mkdir(parents=True)
        shutil.copytree(DEST.parents[1], mods/"gromit-engine",ignore=shutil.ignore_patterns(".git"))
        control=mods/"gromit-engine/control.lua"
        if baseline:
            shutil.copyfile(dest/"baseline.lua",control)
        with control.open("a") as stream:
            stream.write(hook)
        (camera/"control.lua").write_text(scenario)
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
        if ghost:
            print(*[line for line in result.stdout.splitlines() if "RESULT " in line or "REVIVE " in line],sep="\n")
            assert "Ghost run passed" in result.stdout,result.stdout[-1600:]
            for t in range(18,25):
                name=f"ghost-{t}.png"
                shutil.copyfile(root/"script-output"/name,dest/name)
            return
        assert "Lay run passed" in result.stdout,result.stdout[-1600:]
        rows=[line.split("BUILD ")[1] for line in result.stdout.splitlines() if "BUILD " in line]
        assert rows,result.stdout[-1000:]
        report="\n".join(rows)
        (dest/("before.txt" if baseline else "after.txt")).write_text(report)
        print(len(rows),"placements")
        if not baseline:
            for t in range(32,52):
                name=f"lay-{t}.png"
                shutil.copyfile(root/"script-output"/name,dest/name)
            for row in rows:
                age,leg=map(int,row.split(" flight=")[1].split("/"))
                assert leg>0 and (age==leg or age==0),row
            print(sum(r.split(" flight=")[1].startswith("0/") for r in rows),"cold starts")
            if (dest/"before.txt").exists():
                def builds(lines):
                    return [r.split(" flight=")[0] for r in lines]
                assert builds(rows)==builds((dest/"before.txt").read_text().splitlines())
                print("Baseline match")

if __name__=="__main__":
    run()
