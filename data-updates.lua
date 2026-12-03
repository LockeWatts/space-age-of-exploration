-- Puts Space Exploration's own recipes into the new buildings. A recipe keeps
-- every category it had, so it is still made wherever it was made before.
local available = require("prototypes.space-age.available").groups

local function add_category(recipe, category)
  -- A recipe with no categories listed is in "crafting".
  recipe.categories = recipe.categories or {"crafting"}
  for _, existing in pairs(recipe.categories) do
    if existing == category then return end
  end
  table.insert(recipe.categories, category)
end

local function has_category(recipe, category)
  for _, existing in pairs(recipe.categories or {"crafting"}) do
    if existing == category then return true end
  end
  return false
end

local function makes(recipe, item_names)
  for _, result in pairs(recipe.results or {}) do
    if item_names[result.name] then return true end
  end
  return false
end

-- Foundry: it already runs every "casting" recipe. Iridium ingots are smelted
-- in Space Exploration, not cast, so that one recipe is added by name.
if available["foundry"] and data.raw["recipe"]["se-iridium-ingot"] then
  add_category(data.raw["recipe"]["se-iridium-ingot"], "sae-metallurgy")
end

-- Electromagnetic plant: the electronics chain, and only the recipes where
-- Space Exploration already allows productivity modules.
if available["electromagnetic-plant"] then
  local electronics =
  {
    ["copper-cable"] = true, ["electronic-circuit"] = true, ["advanced-circuit"] = true,
    ["processing-unit"] = true, ["se-holmium-cable"] = true, ["se-holmium-solenoid"] = true,
  }
  for _, recipe in pairs(data.raw["recipe"]) do
    if recipe.allow_productivity and makes(recipe, electronics) then
      add_category(recipe, "sae-electromagnetics")
    end
  end
end

-- Cryogenic plant: everything Space Exploration's radiators and hypercoolers do.
if available["cryogenic-plant"] then
  for _, recipe in pairs(data.raw["recipe"]) do
    if has_category(recipe, "space-radiator") or has_category(recipe, "space-hypercooling") then
      add_category(recipe, "sae-cryogenics")
    end
  end
end

-- Biochamber: the two vitamelange recipes. Space Exploration's extract recipe
-- already keeps the returned spice and the seed extract out of productivity.
if available["biochamber"] then
  for _, name in pairs({"se-vitamelange-bloom", "se-vitamelange-extract"}) do
    if data.raw["recipe"][name] then
      add_category(data.raw["recipe"][name], "sae-organic")
    end
  end
end
