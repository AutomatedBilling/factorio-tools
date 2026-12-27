local preview = {}
local studies = {{"mint","The Mint"},{"dial","The Dial"},{"bridge","The Drawbridge"}}

local mint = "spritemill-mint-working"
local function register_mint()
  local root = "__spritemill-preview__/graphics/entity/mint-working/"
  local function layer(active,shadow)
    return {
      filename=root .. (active and "working" or "idle") .. (shadow and "-shadow" or "") .. ".png",
      width=256, height=224, scale=0.5, shift=util.by_pixel(12,-13.25),
      draw_as_shadow=shadow, animation_speed=2/3, frame_count=active and 40 or 1,
      line_length=active and 8 or 1, repeat_count=active and 1 or 40
    }
  end
  local function frames(active)
    return {layers={layer(active,false),layer(active,true)}}
  end
  local machine=table.deepcopy(data.raw["assembling-machine"]["assembling-machine-1"])
  machine.name=mint
  machine.localised_name={"","The Mint (enchanting table preview)"}
  machine.icon=root .. "icon.png"
  machine.icon_size=64
  machine.minable={mining_time=0.15,results={}}
  machine.flags={"placeable-player","player-creation","not-rotatable","not-blueprintable"}
  machine.placeable_by={item=mint,count=1}
  machine.fast_replaceable_group,machine.next_upgrade=nil,nil
  machine.energy_source={type="void"}
  machine.crafting_speed=1
  machine.crafting_categories={mint}
  machine.fixed_recipe=mint
  machine.animation_random_start_frame=false
  machine.graphics_set={animation=frames(true),idle_animation=frames(false),always_draw_idle_animation=false}
  -- Preview clock only. No resources or progression changes.
  data:extend({
    {type="item",name=mint,icon=machine.icon,icon_size=64,hidden=true,place_result=mint,stack_size=1},
    {type="recipe-category",name=mint},
    {type="recipe",name=mint,icon=machine.icon,icon_size=64,hidden=true,enabled=true,
     categories={mint},energy_required=2,ingredients={},results={}},
    {type="simple-entity-with-owner", name=mint.."-idle",
     localised_name={"","The Mint (idle preview)"}, icon=machine.icon,icon_size=64,
     flags=machine.flags,minable=machine.minable,max_health=300,
     collision_box=machine.collision_box,selection_box=machine.selection_box,
     picture={layers={
       {filename=root.."idle.png",width=256,height=224,scale=0.5,shift=util.by_pixel(12,-13.25)},
       {filename=root.."idle-shadow.png",width=256,height=224,scale=0.5,shift=util.by_pixel(12,-13.25),draw_as_shadow=true}
     }}},
    machine
  })
end

function preview.register()
  register_mint()
  for _,study in ipairs(studies) do
    local name = "altar-" .. study[1]
    local sprite = require(name)
    data:extend{{
      type="simple-entity-with-owner", name="spritemill-" .. name,
      localised_name={"",study[2] .. " (clay preview)"},
      icon="__spritemill-preview__/graphics/icons/" .. name .. ".png", icon_size=64,
      flags={"placeable-player","player-creation","not-rotatable","not-blueprintable"},
      minable={mining_time=0.15,results={}}, max_health=300,
      collision_box={{-1.2,-1.2},{1.2,1.2}}, selection_box={{-1.5,-1.5},{1.5,1.5}},
      picture={layers={sprite.color,sprite.shadow}}
    }}
  end
end

function preview.place(surface,force,origin)
  local specs,row={},{}
  -- All three clay prototypes remain registered for older saves.
  local active = {"assembling-machine-1",mint.."-idle",mint}
  for i,name in ipairs(active) do
    local spec={name=name,force=force,position={math.floor(origin.x)+0.5+(i-2)*5,math.floor(origin.y)+4.5}}
    if not surface.can_place_entity(spec) then return end
    specs[#specs+1]=spec
  end
  for i,spec in ipairs(specs) do
    row[i]=surface.create_entity(spec)
    if not row[i] then
      for _,entity in ipairs(row) do entity.destroy() end
      return
    end
  end
  return row
end

function preview.commands()
  commands.add_command("spritemill-altar","Place Assembler 1 and the idle and working Mint.",function(event)
    if not event.player_index then return end
    local p=game.get_player(event.player_index)
    if not p then return end
    if p.surface.platform or (game.is_multiplayer() and not p.admin) then
      p.print("Use a ground surface in a local game or as an admin.")
      return
    end
    if preview.place(p.surface,p.force,p.position) then
      p.print("Left to right: Assembler 1, Mint idle, Mint working. Mine to remove.")
    else
      p.print("Leave an open 13x3 strip centered four tiles south of you and retry.")
    end
  end)
end

return preview
