-- Runs after Space Exploration's own last stage, so its collision layers,
-- its late recipes and every other mod's recipes are in place.
local collision_mask_util = require("collision-mask-util")
local available = require("prototypes.space-age.available").groups

-- Agricultural tower: planets only, and its tree grows on natural ground.
if available["agricultural-tower"] then
  local space_layer = space_collision_layer or "space_tile"
  local tower = data.raw["agricultural-tower"]["agricultural-tower"]
  tower.collision_mask = tower.collision_mask or collision_mask_util.get_mask(tower)
  tower.collision_mask.layers[space_layer] = true

  local tiles = {}
  for name, tile in pairs(data.raw["tile"]) do
    local layers = tile.collision_mask and tile.collision_mask.layers or {}
    -- Ground that nobody laid down: no water, no space, no concrete or paths.
    if layers.ground_tile and not layers.water_tile and not layers[space_layer] and not layers.out_of_map
        and not tile.minable and not string.find(name, "concrete", 1, true) then
      table.insert(tiles, name)
    end
  end
  table.sort(tiles)
  data.raw["plant"]["tree-plant"].autoplace.tile_restriction = tiles
end

-- Upgrades: the game refuses to load an upgrade whose collision mask differs
-- from what it replaces. Space Exploration has rewritten the masks by now, so
-- each upgrade takes its mask from the entity it upgrades.
local upgrades =
{
  {"turbo-belts", "transport-belt", "express-transport-belt", "turbo-transport-belt"},
  {"turbo-belts", "underground-belt", "express-underground-belt", "turbo-underground-belt"},
  {"turbo-belts", "splitter", "express-splitter", "turbo-splitter"},
  {"big-mining-drill", "mining-drill", "area-mining-drill", "big-mining-drill"},
}
for _, upgrade in pairs(upgrades) do
  local group, kind, from, to = table.unpack(upgrade)
  if available[group] then
    data.raw[kind][to].collision_mask = table.deepcopy(data.raw[kind][from].collision_mask)
  end
end

-- Productivity researches: give every level its recipes.
local covered = require("prototypes.productivity-researches")
for research, rule in pairs(covered) do
  local recipes = {}
  for _, name in pairs(rule.recipes or {}) do
    if data.raw["recipe"][name] then recipes[name] = true end
  end
  if rule.makes then
    local wanted = {}
    for _, name in pairs(rule.makes) do wanted[name] = true end
    for name, recipe in pairs(data.raw["recipe"]) do
      if recipe.allow_productivity and not recipe.hidden then
        for _, result in pairs(recipe.results or {}) do
          if wanted[result.name] then recipes[name] = true end
        end
      end
    end
  end

  local names = {}
  for name in pairs(recipes) do table.insert(names, name) end
  table.sort(names)

  local level = 1
  while data.raw["technology"][research .. "-" .. level] do
    local technology = data.raw["technology"][research .. "-" .. level]
    technology.effects = {}
    for _, name in pairs(names) do
      table.insert(technology.effects, {type = "change-recipe-productivity", recipe = name, change = 0.1})
    end
    level = level + 1
  end
end
