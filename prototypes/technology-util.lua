-- Shared helpers for the two technology files.
local core_util = require("util")
local available = require("prototypes.space-age.available")

local util_local = {}

util_local.groups = available.groups

-- Science pack names by the short names the technology tables use.
util_local.pack =
{
  automation = "automation-science-pack",
  logistic = "logistic-science-pack",
  chemical = "chemical-science-pack",
  military = "military-science-pack",
  production = "production-science-pack",
}
for _, line in pairs({"astronomic", "biological", "energy", "material"}) do
  for tier = 1, 4 do
    util_local.pack[line .. "-" .. tier] = "se-" .. line .. "-science-pack-" .. tier
  end
end
for tier = 1, 4 do
  util_local.pack["deep-" .. tier] = "se-deep-space-science-pack-" .. tier
end

-- Every technology starts from the three basic packs, as Space Exploration's
-- own unlocks do. Space Exploration then adds rocket, space and utility or
-- production science to anything that uses its science packs.
function util_local.ingredients(packs)
  local ingredients =
  {
    {util_local.pack.automation, 1},
    {util_local.pack.logistic, 1},
    {util_local.pack.chemical, 1},
  }
  for _, short_name in pairs(packs) do
    table.insert(ingredients, {util_local.pack[short_name], 1})
  end
  return ingredients
end

-- The first of the named Space Age technology icons that this mod has, and
-- otherwise the stand-in. Returns the file and its size.
function util_local.icon(space_age_names, stand_in, stand_in_size)
  for _, name in pairs(space_age_names) do
    if available.technology_icons[name] then
      return "__space-age-of-exploration__/space-age/graphics/technology/" .. name .. ".png", 256
    end
  end
  return stand_in, stand_in_size
end

-- An icon with one of the game's corner symbols on it: "capacity", "damage" or
-- "recipe_productivity".
function util_local.icon_with_symbol(symbol, icon, icon_size)
  local icons = core_util["technology_icon_constant_" .. symbol](icon)
  icons[1].icon_size = icon_size
  return icons
end

return util_local
