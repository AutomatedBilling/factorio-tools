local preview = {}
local name = "spritemill-helve"
local recipe = name .. "-gears"

local large = name .. "-2x2"
function preview.register()
  local size = 1
  local root = "__spritemill-preview__/graphics/entity/helve/"
  local function layer(file, shadow, working)
    return {
      filename = root .. file .. ".png",
      -- Both variants share a 128 px/tile atlas. Anchor the front at +28 px/tile.
      width = shadow and 160 or 192, height = shadow and 96 or 272,
      scale = (shadow and 0.5 or 0.25) * size,
      shift = shadow and {0.5*size,-0.10*size} or {0,-0.3125*size},
      draw_as_shadow = shadow, animation_speed = 1/3,
      frame_count = working and 48 or 1, line_length = working and 8 or 1,
      repeat_count = working and 1 or 48,
    }
  end
  local function graphics(active)
    return {layers = {
      layer(active and "working-tall" or "idle-tall", false, active),
      layer("shadow-64", true, false),
    }}
  end
  local machine = table.deepcopy(data.raw["assembling-machine"]["assembling-machine-1"])
  machine.name = name
  machine.localised_name = {"", "Helve assembler 1x1 (preview)"}
  machine.collision_box = {{-0.35,-0.35},{0.35,0.35}}
  machine.selection_box = {{-0.5,-0.5},{0.5,0.5}}
  machine.fast_replaceable_group, machine.next_upgrade = nil, nil
  machine.corpse, machine.dying_explosion = nil, nil
  machine.minable = {mining_time=0.15, results={}}
  machine.placeable_by = {item=name, count=1}
  machine.flags = {"placeable-player","player-creation","not-rotatable","not-blueprintable"}
  machine.energy_source = {type="void"}
  machine.crafting_categories = {name}
  machine.fixed_recipe = recipe
  machine.crafting_speed = 1
  machine.animation_random_start_frame = false
  machine.graphics_set = {animation=graphics(true), idle_animation=graphics(false),
                          always_draw_idle_animation=false}
  size = 2
  local big = table.deepcopy(machine)
  big.name = large
  big.localised_name = {"", "Helve assembler 2x2 (preview)"}
  big.placeable_by = {item=large,count=1}
  big.collision_box = {{-0.85,-0.85},{0.85,0.85}}
  big.selection_box = {{-1,-1},{1,1}}
  big.graphics_set = {animation=graphics(true),idle_animation=graphics(false),
                      always_draw_idle_animation=false}
  data:extend({
    {type="item",name=large,icon=big.icon,stack_size=50,place_result=large,
     localised_name=big.localised_name,hidden=true},
    big,
    {type="recipe-category",name=name},
    {type="recipe",name=recipe,categories={name},enabled=true,hidden=true,
     energy_required=2.4,ingredients={{type="item",name="iron-plate",amount=2}},
     results={{type="item",name="iron-gear-wheel",amount=1}}},
    {type="item",name=name,icon=machine.icon,stack_size=50,place_result=name,
     localised_name=machine.localised_name,hidden=true},
    machine,
  })
end

function preview.place(surface,force,origin)
  local x,y = math.floor(origin.x)+0.5, math.floor(origin.y)+3.5
  -- Same southern tile edge for the reference and both footprints.
  local specs = {
    {name="iron-chest", force=force, position={x-2,y}},
    {name=name, force=force, position={x,y}},
    {name=large, force=force, position={x+2.5,y-0.5}},
  }
  for _,spec in ipairs(specs) do
    if not surface.can_place_entity(spec) then return end
  end
  local row={}
  for i,spec in ipairs(specs) do
    local entity=surface.create_entity(spec)
    if not entity then
      for _,placed in ipairs(row) do placed.destroy() end
      return
    end
    row[i]=entity
    if i>1 then entity.insert{name="iron-plate",count=100} end
  end
  return row[2],row[3]
end

function preview.place_large(surface,force,origin)
  local spec={name=large,force=force,position={math.floor(origin.x)+1,math.floor(origin.y)+3}}
  if not surface.can_place_entity(spec) then return end
  local mill=surface.create_entity(spec)
  if mill then
    mill.insert{name="iron-plate",count=100}
    return mill
  end
end

function preview.commands()
  commands.add_command("spritemill-helve","Place a running 2x2 Helve. Add compare for the size comparison row.",function(event)
    if not event.player_index then return end
    local p=game.get_player(event.player_index)
    if not p then return end
    if p.surface.platform or (game.is_multiplayer() and not p.admin) then
      p.print("Use a ground surface in a local test game or as an admin.")
      return
    end
    if event.parameter ~= "compare" then
      if preview.place_large(p.surface,p.force,p.position) then
        p.print("2x2 Helve running with 100 iron plates. Mine to remove.")
      else
        p.print("Leave a clear 2x2 patch three tiles south of you and retry.")
      end
      return
    end
    local _,right=preview.place(p.surface,p.force,p.position)
    if not right then
      p.print("Leave a clear 6x2 patch two to three tiles south of you, then retry.")
      return
    end
    p.print("From left: iron chest, 1x1 Helve, 2x2 Helve. Both have 100 plates. Mine to remove.")
  end)
end
return preview
