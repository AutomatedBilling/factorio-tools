"""Run after textures/studies/reference_gearbox.py. Isolated base-game comparison."""
import json
import os
import re
from pathlib import Path
import subprocess
from time import perf_counter
import sys
from tempfile import TemporaryDirectory

from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.paths import GAME, PREVIEW

out = PREVIEW / "reference-gearbox"
revision = "--revision" in sys.argv
keys = "bd" if revision else "abc"
prefix = "revision" if revision else "row"
if "--review" in sys.argv:
    keys = sys.argv[sys.argv.index("--review")+1:]
    if not 1 <= len(keys) <= 4 or len(set(keys)) != len(keys) or not all(
            re.fullmatch(r"[a-z0-9][a-z0-9-]*", k) for k in keys):
        raise SystemExit("Review one to four distinct finish IDs")
    prefix = "review-" + "-".join(keys)
if "--bronze" in sys.argv:
    keys = ["bronze-fresh", "bronze-weathered", "bronze-patina"]
    prefix = "bronze"
data = """
for _,key in ipairs(KEYS) do
  data:extend{{type="simple-entity",name="study-"..key,icon="__base__/graphics/icons/iron-plate.png",
    icon_size=64,collision_box={{-.95,-.95},{.95,.95}},selection_box={{-1,-1},{1,1}},
    picture={filename="__clay-row__/"..key..".png",size=256,scale=.5,shift={0,.34375}}}}
end
"""
control = """
script.on_init(function()
  local s=game.surfaces[1]
  s.request_to_generate_chunks({64,0},1)
  s.force_generate_chunk_requests()
  s.always_day=true
  local area={{52,-8},{76,8}}
  for _,e in pairs(s.find_entities_filtered{area=area}) do e.destroy() end
  s.destroy_decoratives{area=area}
  local tiles={}
  for x=52,76 do for y=-8,8 do
    tiles[#tiles+1]={name="grass-1",position={x,y}}
  end end
  s.set_tiles(tiles)
  for x=59,60 do for y=-1,0 do
    assert(s.create_entity{name="iron-ore",amount=500,position={x+.5,y+.5}})
  end end
  for i,name in ipairs(ENTITIES) do
    local e=assert(s.create_entity{name=name,position={57+i*3,0},force="player",direction=defines.direction.south})
    assert(e.position.x==57+i*3 and e.position.y==0)

  end
  log("clay row ready")
end)
script.on_event(defines.events.on_tick,function(e)
  if e.tick==12 then
    for _,z in ipairs{1,3} do
      game.take_screenshot{surface=game.surfaces[1],position={CENTER,-.25},resolution={WIDTH*z,128*z},
        zoom=z,path="row-"..z..".png",show_gui=false,show_entity_info=false,anti_alias=true}
    end
  end
end)
"""
def lua_list(items):
    return "{" + ",".join(map(json.dumps, items)) + "}"


data = data.replace("KEYS", lua_list(keys))
control = (control.replace("ENTITIES", lua_list(["burner-mining-drill"] + ["study-"+k for k in keys]))
           .replace("CENTER", str(60+1.5*len(keys))).replace("WIDTH", str(128+96*len(keys))))
with TemporaryDirectory(dir=out) as temp:
    started = perf_counter()
    root=Path(temp)
    mod=root/"mods"/"clay-row"
    mod.mkdir(parents=True)
    sheet=Image.new("RGBA",(500*len(keys),460),"#35393e")
    for i,key in enumerate(keys):
        im=Image.open(out/(key+".png")).convert("RGBA")
        sheet.alpha_composite(im.crop((95,30,595,490)),(500*i,0))
        im.resize((256,256),Image.Resampling.LANCZOS).save(mod/(key+".png"))
    sheet_name = {"row": "clay.png", "revision": "revision-clay.png"}.get(prefix, prefix+".png")
    sheet.convert("RGB").save(out/sheet_name)
    (mod/"info.json").write_text(json.dumps(dict(name=mod.name,title="Clay row",version="0.1.0",
        author="SpriteMill",factorio_version="2.1",dependencies=["base"])))
    (mod/"data.lua").write_text(data)
    (mod/"control.lua").write_text(control)
    mods=[dict(name=n,enabled=n in ("base",mod.name)) for n in
          ("base",mod.name,"quality","space-age","elevated-rails","recycler")]
    (mod.parent/"mod-list.json").write_text(json.dumps(dict(mods=mods)))
    config=root/"config.ini"
    config.write_text(f"[path]\nread-data={GAME.as_posix()}/data\nwrite-data={root.as_posix()}\n"
                      "[other]\ncheck-updates=false\n[graphics]\nfull-screen=false\n")
    save=str(root/"test.zip")
    print(f"Sheet and mod preparation: {perf_counter() - started:.2f}s")
    for args in (["--map-gen-seed","123","--create",save],
                 ["--window-size","1024x768","--benchmark-graphics",save,
                  "--benchmark-ticks","90","--benchmark-runs","1"]):
        started = perf_counter()
        res=subprocess.run([str(GAME/"bin/x64/factorio.exe"),"--config",str(config),
                            "--mod-directory",str(mod.parent),"--disable-audio",*args],
                           env=dict(os.environ,SteamAppId="427520"),cwd=root,
                           capture_output=True,text=True,errors="replace",timeout=100)
        stage = "Create save" if "--create" in args else "Graphics and capture"
        print(f"{stage}: {perf_counter() - started:.2f}s")
        if res.returncode or ("--create" in args and "clay row ready" not in res.stdout):
            raise SystemExit((res.stdout+res.stderr)[-1750:])
    for zoom in (1,3):
        name=f"row-{zoom}.png"
        (root/"script-output"/name).replace(out/f"{prefix}-{zoom}.png")

