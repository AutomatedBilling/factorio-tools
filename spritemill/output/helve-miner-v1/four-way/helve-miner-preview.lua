local preview = {}
local stock, miner = "burner-mining-drill", "spritemill-helve-miner"

function preview.register()
  local drill = table.deepcopy(data.raw["mining-drill"][stock])
  drill.name = miner
  drill.localised_name = {"", "Helve miner V1 (working preview)"}
  drill.placeable_by = {item=stock, count=1}
  table.insert(drill.flags, "not-blueprintable")
  drill.use_mirroring = false
  drill.graphics_set_flipped = nil
  local root = "__spritemill-preview__/graphics/entity/helve-miner/"
  local still,working = {},{}
  for _,direction in ipairs({"north","east","south","west"}) do
    local forward = (direction == "north" and 5.75 or 10.75) / 32
    local path = root .. direction .. "/"
    local function layer(file,shadow,active)
      return {filename=path..file..".png",width=256,height=256,scale=0.5,
              shift={shadow and 0.875 or 0,forward},draw_as_shadow=shadow,
              frame_count=active and 40 or 1,line_length=active and 8 or 1,
              repeat_count=active and 1 or 40,animation_speed=1/3}
    end
    working[direction] = {layers={layer("working",false,true),layer("working-shadow",true,true)}}
    still[direction] = {layers={layer("idle",false,false),layer("shadow",true,false)}}
  end
  drill.graphics_set = {animation=working,idle_animation=still,
                        always_draw_idle_animation=false}
  drill.energy_source.smoke = nil
  drill.energy_source.light_flicker = nil
  data:extend({drill})
end

function preview.place(surface, force, origin)
  local x,y = math.floor(origin.x), math.floor(origin.y)+4
  local left = {name=stock,position={x-2,y},force=force,direction=defines.direction.south}
  local right = {name=miner,position={x+2,y},force=force,direction=defines.direction.south}
  if not surface.can_place_entity(left) or not surface.can_place_entity(right) then return false end
  local peer = surface.create_entity(left)
  if not peer then return false end
  local helve = surface.create_entity(right)
  if not helve then peer.destroy() return false end
  return true
end

function preview.commands()
  commands.add_command(miner,"Place the burner drill and working helve miner on ore.",function(event)
    if not event.player_index then return end
    local player = game.get_player(event.player_index)
    if preview.place(player.surface,player.force,player.position) then
      player.print("Burner drill left, Helve miner V1 right. Rotate with R. Add coal and keep the outputs clear.")
    else
      player.print("Leave a clear 6 by 2 patch of ore four tiles south of you.")
    end
  end)
end

return preview

