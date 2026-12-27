"""Exercise the installed preview in a disposable world and capture actual game frames."""
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json


import os
import shutil
import subprocess
from tempfile import TemporaryDirectory
from core.paths import MOD_ROOT, PREVIEW
from core.preview import GAME

TEST = """
local altar = require("altar-preview")
script.on_init(function()
  local s = game.surfaces[1]
  s.request_to_generate_chunks({64,0},1)
  s.force_generate_chunk_requests()
  s.always_day=true
  for _,e in pairs(s.find_entities_filtered{area={{52,-8},{76,8}}}) do e.destroy() end
  local tiles={}
  for x=52,76 do for y=-8,8 do
    tiles[#tiles+1]={name="grass-1",position={x,y}}
  end end
  s.set_tiles(tiles)
  local row=assert(altar.place(s,game.forces.player,{x=64,y=-4}))
  assert(#row==3 and not altar.place(s,game.forces.player,{x=64,y=-4}))
  for i,k in ipairs({"assembling-machine-1","spritemill-mint-working-idle","spritemill-mint-working"}) do
    assert(row[i].valid and row[i].name==k)
  end
  storage.mint_row=row
  log("altar placement passed")
end)
script.on_event(defines.events.on_tick,function(e)
  if e.tick==160 then
    assert(storage.mint_row[3].products_finished>0)
  end
  if e.tick==60 or e.tick==120 then
    for _,zoom in ipairs({1,2}) do
      game.take_screenshot{surface=game.surfaces[1],position={64.5,-0.2},resolution={544*zoom,192*zoom},
        zoom=zoom,path="altar-game-"..e.tick.."-"..zoom..".png",show_gui=false,anti_alias=true}
    end
  end
end)
"""
with TemporaryDirectory(prefix="altar-") as temp:
    root=Path(temp)
    mod=root/"mods"/"spritemill-preview"
    shutil.copytree(MOD_ROOT,mod,ignore=shutil.ignore_patterns(".git","*.zip"))
    with (mod/"control.lua").open("a",encoding="utf8") as f:
        f.write(TEST)
    mods=[dict(name=n,enabled=n in ("base",mod.name)) for n in
          ("base",mod.name,"quality","space-age","elevated-rails","recycler")]
    (mod.parent/"mod-list.json").write_text(json.dumps(dict(mods=mods)))
    config=root/"config.ini"
    config.write_text(f"[path]\nread-data={GAME.as_posix()}/data\nwrite-data={root.as_posix()}\n"
                      "[other]\ncheck-updates=false\n[graphics]\nfull-screen=false\n")
    save=str(root/"test.zip")
    for args in (["--map-gen-seed","123","--create",save],
                 ["--window-size","1024x768","--benchmark-graphics",save,
                  "--benchmark-ticks","180","--benchmark-runs","1"]):
        res=subprocess.run([str(GAME/"bin/x64/factorio.exe"),"--config",str(config),
                            "--mod-directory",str(mod.parent),"--disable-audio",*args],
                           env=dict(os.environ,SteamAppId="427520"),cwd=root,
                           capture_output=True,text=True,errors="replace",timeout=100)
        if res.returncode or ("--create" in args and "altar placement passed" not in res.stdout):
            raise SystemExit((res.stdout+res.stderr)[-1750:])
        print("Passed",args[0])
    for zoom in (1,2):
        for tick in (60,120):
            shutil.copy2(root/"script-output"/f"altar-game-{tick}-{zoom}.png",PREVIEW/"altar/mint-working")
