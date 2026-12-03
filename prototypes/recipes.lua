-- Recipes, with the amounts from the design sheet. Every one starts locked and
-- is unlocked by a technology in technologies.lua.
local available = require("prototypes.space-age.available").groups

local function item(name, amount) return {type = "item", name = name, amount = amount} end
local function fluid(name, amount) return {type = "fluid", name = name, amount = amount} end

-- name, seconds, categories, ingredients, results (default: one of the item
-- with the recipe's name), and any other recipe fields in `more`.
local function recipe(name, seconds, categories, ingredients, results, more)
  local prototype =
  {
    type = "recipe",
    name = name,
    enabled = false,
    energy_required = seconds,
    categories = categories,
    ingredients = ingredients,
    results = results or {item(name, 1)},
  }
  for key, value in pairs(more or {}) do prototype[key] = value end
  data:extend({prototype})
end

local assembler = {"crafting"}
local assembler_with_fluid = {"crafting-with-fluid"}
local foundry = {"sae-metallurgy"}
local cryogenic_plant = {"sae-cryogenics"}

if available["foundry"] then
  recipe("foundry", 10, assembler_with_fluid,
  {
    item("se-heavy-girder", 20), item("steel-plate", 40), item("electronic-circuit", 25),
    item("refined-concrete", 20), fluid("lubricant", 20), item("se-casting-machine", 1),
  })
end

if available["big-mining-drill"] then
  recipe("big-mining-drill", 30, foundry,
  {
    item("area-mining-drill", 1), fluid("se-molten-iron", 200), item("se-heavy-girder", 10),
    item("electric-engine-unit", 10), item("advanced-circuit", 10),
  })
end

if available["turbo-belts"] then
  recipe("turbo-transport-belt", 0.5, foundry,
    {item("se-heavy-bearing", 1), item("express-transport-belt", 1), fluid("lubricant", 20)})
  recipe("turbo-underground-belt", 2, foundry,
    {item("se-heavy-bearing", 8), item("express-underground-belt", 2), fluid("lubricant", 40)},
    {item("turbo-underground-belt", 2)})
  recipe("turbo-splitter", 2, foundry,
  {
    item("se-heavy-bearing", 3), item("express-splitter", 1), item("processing-unit", 2),
    fluid("lubricant", 80),
  })
end

if available["electromagnetic-plant"] then
  recipe("electromagnetic-plant", 10, assembler,
  {
    item("se-holmium-plate", 100), item("se-holmium-cable", 50), item("steel-plate", 50),
    item("processing-unit", 50), item("refined-concrete", 50),
  })
end

if available["tesla-turret"] then
  -- Made where Space Exploration makes its tesla gun.
  recipe("tesla-turret", 30, table.deepcopy(data.raw["recipe"]["se-tesla-gun"].categories),
  {
    item("se-tesla-gun", 1), item("se-holmium-solenoid", 10), item("processing-unit", 10),
    item("se-holmium-cable", 50), fluid("se-ion-stream", 500),
  })
end

if available["cryogenic-plant"] then
  -- Made where Space Exploration makes its hypercooler.
  recipe("cryogenic-plant", 10, table.deepcopy(data.raw["recipe"]["se-space-hypercooler"].categories),
  {
    item("refined-concrete", 40), item("se-superconductive-cable", 20), item("processing-unit", 20),
    item("se-aeroframe-bulkhead", 10), item("se-space-hypercooler", 1),
  })

  -- Thermofluid without chemical gel, which can only be made in space.
  recipe("sae-space-coolant-hot-ground", 5, cryogenic_plant,
  {
    fluid("heavy-oil", 20), fluid("se-cryonite-slush", 4), item("copper-plate", 2),
    item("iron-plate", 1), item("sulfur", 1),
  },
  {fluid("se-space-coolant-hot", 10)},
  {
    main_product = "se-space-coolant-hot",
    localised_name = {"recipe-name.sae-space-coolant-hot-ground"},
    subgroup = "thermofluid",
    order = "a[thermofluid]-a[hot]-c[hot]",
    always_show_made_in = true,
  })
end

if available["fusion"] and available["cryogenic-plant"] then
  recipe("fusion-reactor", 60, cryogenic_plant,
    {item("se-heavy-composite", 50), item("se-superconductive-cable", 200), item("processing-unit", 250)})
  recipe("fusion-generator", 30, cryogenic_plant,
    {item("se-heavy-composite", 25), item("se-superconductive-cable", 100), item("processing-unit", 50)})
  recipe("fusion-power-cell", 10, cryogenic_plant,
    {item("se-beryllium-plate", 5), item("se-holmium-plate", 1), fluid("se-methane-gas", 100)},
    nil, {allow_productivity = true})
end

if available["carbon-fiber"] then
  recipe("carbon-fiber", 5, {"chemistry"}, {fluid("se-vitalic-acid", 5), item("coal", 2)},
    nil, {allow_productivity = true})

  -- A middle tier between Space Exploration's two space elevator cable recipes.
  local cable_recipe = data.raw["recipe"]["se-space-elevator-cable"]
  local cable = data.raw["item"]["se-space-elevator-cable"]
  local fiber = data.raw["item"]["carbon-fiber"]
  recipe("sae-carbon-fiber-cable", 10, table.deepcopy(cable_recipe.categories),
  {
    item("carbon-fiber", 2), item("se-holmium-cable", 1), item("se-heavy-girder", 1),
    item("se-aeroframe-pole", 3),
  },
  {item("se-space-elevator-cable", 4)},
  {
    allow_productivity = cable_recipe.allow_productivity,
    icons =
    {
      {icon = cable.icon, icon_size = cable.icon_size or 64, shift = {2, 0}},
      {icon = fiber.icon, icon_size = fiber.icon_size or 64, scale = 0.25, shift = {-7, -7}, draw_background = true},
    },
    subgroup = cable.subgroup,
    order = (cable.order or "t") .. "-b[carbon-fiber]",
  })
end

if available["railgun-turret"] and available["cryogenic-plant"] and available["carbon-fiber"] then
  recipe("railgun-turret", 10, cryogenic_plant,
  {
    item("se-quantum-processor", 4), item("se-heavy-composite", 10), item("se-superconductive-cable", 50),
    item("carbon-fiber", 20), fluid("se-space-coolant-supercooled", 500),
  })
end

if available["rocket-turret"] and available["carbon-fiber"] then
  recipe("rocket-turret", 10, assembler,
  {
    item("rocket-launcher", 4), item("processing-unit", 4), item("carbon-fiber", 20),
    item("steel-plate", 20), item("iron-gear-wheel", 20),
  })
end

if available["agricultural-tower"] then
  recipe("agricultural-tower", 10, assembler,
    {item("steel-plate", 10), item("electronic-circuit", 3), item("wood", 20), item("landfill", 1)})
  recipe("tree-seed", 2, assembler, {item("wood", 2)})
end

if available["heating-tower"] then
  recipe("heating-tower", 10, assembler, {item("boiler", 2), item("heat-pipe", 5), item("concrete", 20)})
end

if available["biochamber"] then
  recipe("biochamber", 20, assembler,
  {
    item("se-vitalic-reagent", 5), item("se-experimental-specimen", 1), item("iron-plate", 20),
    item("electronic-circuit", 5), item("landfill", 1),
  })
end

if available["stack-inserter"] and available["carbon-fiber"] then
  recipe("stack-inserter", 0.5, assembler,
  {
    item("bulk-inserter", 1), item("processing-unit", 1), item("carbon-fiber", 2),
    item("se-vitalic-epoxy", 1),
  })
end
