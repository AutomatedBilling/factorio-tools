-- Local POC: preserve the real drill's footprint and output vector. Only the
-- south view has art, so this is a command-only prototype, not a new recipe.
local preview = {}
local stock_name = "burner-mining-drill"
local auger_name = "spritemill-auger-drill"

function preview.register()
  local sprite = require("auger-drill")
  local working = require("auger-drill-working")
  local drill = table.deepcopy(data.raw["mining-drill"][stock_name])
  drill.name = auger_name
  drill.localised_name = {"", "Auger (working preview)"}
  drill.icon = "__spritemill-preview__/graphics/icons/auger-drill.png"
  drill.icon_size = 64
  drill.placeable_by = {item = stock_name, count = 1}
  table.insert(drill.flags, "not-rotatable")
  table.insert(drill.flags, "not-blueprintable")
  drill.use_mirroring = false
  drill.graphics_set_flipped = nil
  -- Factorio requires matching sequence lengths. Repeat the single approved
  -- idle frame in metadata, not in the sprite atlas.
  for _, layer in ipairs({sprite.color, sprite.shadow}) do
    layer.repeat_count = working.color.frame_count
    layer.animation_speed = working.color.animation_speed
  end
  drill.graphics_set = {
    animation = {layers = {working.color, working.shadow}},
    idle_animation = {layers = {sprite.color, sprite.shadow}},
    always_draw_idle_animation = false,
  }
  drill.energy_source.smoke = nil
  drill.energy_source.light_flicker = nil
  data:extend({drill})
end

function preview.place(surface, force, origin)
  local x, y = math.floor(origin.x), math.floor(origin.y) + 4
  local pair = {
    {name = stock_name, position = {x - 2, y}, direction = defines.direction.south, force = force},
    {name = auger_name, position = {x + 2, y}, direction = defines.direction.south, force = force},
  }
  -- Check both locations before changing the map. Never clear player entities.
  for _, spec in ipairs(pair) do
    if not surface.can_place_entity(spec) then
      return false
    end
  end
  local stock = surface.create_entity(pair[1])
  if not stock then return false end
  local auger = surface.create_entity(pair[2])
  if not auger then
    stock.destroy()
    return false
  end
  return true
end

function preview.commands()
  commands.add_command("spritemill-auger", "Compare the stock burner drill with the working Auger.", function(event)
    if not event.player_index then return end
    local player = game.get_player(event.player_index)
    if not player then return end
    if preview.place(player.surface, player.force, player.position) then
      player.print("Stock drill on the left, Auger on the right. Add coal and leave both outputs clear.")
    else
      player.print("Try an open patch of ore with space for both drills four tiles south of you.")
    end
  end)
end

return preview
