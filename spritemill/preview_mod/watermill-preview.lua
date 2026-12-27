local preview = {}
local woods = {{"birch","Figured Birch"},{"oak","Smoked Oak"}}
local prefix = "spritemill-watermill-"

function preview.register()
  local root = "__spritemill-preview__/graphics/entity/watermill/"
  local function layer(file, shadow)
    return {filename=root..file..".png",width=384,height=512,scale=0.5,
            shift={0,-1.32},draw_as_shadow=shadow}
  end
  for _,wood in ipairs(woods) do
    data:extend{{
      type="simple-entity-with-owner", name=prefix..wood[1],
      localised_name={"","W1 water mill - "..wood[2]},
      icon=root..wood[1].."-icon.png",icon_size=64,
      flags={"placeable-player","player-creation"},
      max_health=250,minable={mining_time=0.2,results={}},
      collision_box={{-1.39,-1.39},{1.39,1.39}},
      selection_box={{-1.5,-1.5},{1.5,1.5}},
      picture={layers={layer(wood[1],false),layer("shadow",true)}}
    }}
  end
end

function preview.place(surface,force,origin)
  local specs, row = {}, {}
  for i,wood in ipairs(woods) do
    local pos = {math.floor(origin.x)+0.5+(i-1)*5-2, math.floor(origin.y)+4.5}
    specs[i] = {name=prefix..wood[1],position=pos,force=force}
    if not surface.can_place_entity(specs[i]) then return end
  end
  for i,spec in ipairs(specs) do
    row[i] = surface.create_entity(spec)
    if not row[i] then
      for _,placed in ipairs(row) do placed.destroy() end
      return
    end
  end
  return row
end

function preview.commands()
  commands.add_command("spritemill-watermill","Place two static W1 water mills south of you.",function(event)
    if not event.player_index then return end
    local p = game.get_player(event.player_index)
    if not p then return end
    if p.surface.platform or (game.is_multiplayer() and not p.admin) then
      p.print("Use a ground surface in a local test game or as an admin.")
    elseif preview.place(p.surface,p.force,p.position) then
      p.print("W1 from left: Figured Birch, Smoked Oak. Mine to remove.")
    else
      p.print("Leave a clear 8 x 3 area centered four tiles south of you.")
    end
  end)
end
return preview
