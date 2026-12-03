-- One technology per building, with the prerequisites, science packs and counts
-- from the design sheet.
local tech_util = require("prototypes.technology-util")
local available = tech_util.groups

local function unlock(recipe) return {type = "unlock-recipe", recipe = recipe} end

-- spec: name, icons (Space Age technology icons, first one found is used),
-- stand_in (item whose icon is used when none is found), prerequisites, packs,
-- count, effects.
local function technology(spec)
  local stand_in = data.raw["item"][spec.stand_in]
  local icon, icon_size = tech_util.icon(spec.icons, stand_in.icon, stand_in.icon_size or 64)
  data:extend({
  {
    type = "technology",
    name = spec.name,
    icon = icon,
    icon_size = icon_size,
    effects = spec.effects,
    prerequisites = spec.prerequisites,
    unit =
    {
      count = spec.count,
      time = 60,
      ingredients = tech_util.ingredients(spec.packs),
    },
  }})
end

if available["foundry"] then
  technology{
    name = "foundry", icons = {"foundry"}, stand_in = "foundry",
    prerequisites = {"se-pyroflux-smelting", "se-heavy-girder"},
    packs = {"material-1"}, count = 200,
    effects = {unlock("foundry")},
  }
end

if available["big-mining-drill"] and available["foundry"] then
  technology{
    name = "big-mining-drill", icons = {"big-mining-drill"}, stand_in = "big-mining-drill",
    prerequisites = {"area-mining-drill", "foundry"},
    packs = {"material-1"}, count = 200,
    effects = {unlock("big-mining-drill")},
  }
end

if available["turbo-belts"] and available["foundry"] then
  technology{
    name = "turbo-transport-belt", icons = {"turbo-transport-belt"}, stand_in = "turbo-transport-belt",
    -- The foundry is here because the belts can only be made in one.
    prerequisites = {"se-heavy-bearing", "logistics-3", "foundry"},
    packs = {"material-2"}, count = 200,
    effects = {unlock("turbo-transport-belt"), unlock("turbo-underground-belt"), unlock("turbo-splitter")},
  }
end

if available["electromagnetic-plant"] then
  technology{
    name = "electromagnetic-plant", icons = {"electromagnetic-plant"}, stand_in = "electromagnetic-plant",
    prerequisites = {"se-holmium-cable"},
    packs = {"energy-1"}, count = 200,
    effects = {unlock("electromagnetic-plant")},
  }
end

if available["tesla-turret"] then
  technology{
    name = "tesla-turret", icons = {"tesla-weapons"}, stand_in = "tesla-turret",
    prerequisites = {"se-tesla-gun", "se-holmium-solenoid"},
    packs = {"military", "energy-2"}, count = 500,
    effects = {unlock("tesla-turret")},
  }
end

if available["cryogenic-plant"] then
  technology{
    name = "cryogenic-plant", icons = {"cryogenic-plant"}, stand_in = "cryogenic-plant",
    prerequisites = {"se-aeroframe-bulkhead", "se-superconductive-cable"},
    packs = {"material-3", "energy-3", "astronomic-3"}, count = 500,
    effects = {unlock("cryogenic-plant"), unlock("sae-space-coolant-hot-ground")},
  }
end

if available["fusion"] and available["cryogenic-plant"] then
  technology{
    name = "fusion-reactor", icons = {"fusion-reactor"}, stand_in = "fusion-reactor",
    prerequisites = {"cryogenic-plant", "se-heavy-composite", "se-energy-science-pack-4"},
    packs = {"energy-4", "material-3", "astronomic-3"}, count = 1000,
    effects = {unlock("fusion-reactor"), unlock("fusion-generator"), unlock("fusion-power-cell")},
  }
end

if available["carbon-fiber"] then
  technology{
    name = "carbon-fiber", icons = {"carbon-fiber"}, stand_in = "carbon-fiber",
    prerequisites = {"se-vitalic-acid"},
    packs = {"biological-1"}, count = 100,
    effects = {unlock("carbon-fiber"), unlock("sae-carbon-fiber-cable")},
  }
end

if available["railgun-turret"] and available["cryogenic-plant"] and available["carbon-fiber"] then
  technology{
    name = "railgun-turret", icons = {"railgun"}, stand_in = "railgun-turret",
    prerequisites = {"se-railgun", "cryogenic-plant", "se-quantum-processor", "se-heavy-composite", "carbon-fiber"},
    packs = {"military", "material-3", "energy-3", "astronomic-3", "biological-1"}, count = 1000,
    effects = {unlock("railgun-turret")},
  }
end

if available["rocket-turret"] and available["carbon-fiber"] then
  technology{
    name = "rocket-turret", icons = {"rocket-turret"}, stand_in = "rocket-turret",
    prerequisites = {"carbon-fiber", "rocketry", "stronger-explosives-2"},
    packs = {"military", "biological-1"}, count = 500,
    effects = {unlock("rocket-turret")},
  }
end

if available["agricultural-tower"] then
  technology{
    -- Space Age's tree seeding icon is not in this mod yet; its agriculture icon is.
    name = "tree-seeding", icons = {"tree-seeding", "agriculture"}, stand_in = "agricultural-tower",
    prerequisites = {"se-biological-science-pack-1"},
    packs = {"biological-1"}, count = 50,
    effects = {unlock("agricultural-tower"), unlock("tree-seed")},
  }
end

if available["heating-tower"] then
  technology{
    name = "heating-tower", icons = {"heating-tower"}, stand_in = "heating-tower",
    prerequisites = {"se-biological-science-pack-1", "nuclear-power"},
    packs = {"biological-1"}, count = 50,
    effects = {unlock("heating-tower")},
  }
end

if available["biochamber"] then
  technology{
    name = "biochamber", icons = {"biochamber"}, stand_in = "biochamber",
    prerequisites = {"se-vitalic-reagent"},
    packs = {"biological-2"}, count = 200,
    effects = {unlock("biochamber")},
  }
end

if available["stack-inserter"] and available["carbon-fiber"] then
  technology{
    name = "stack-inserter", icons = {"stack-inserter"}, stand_in = "stack-inserter",
    prerequisites = {"carbon-fiber", "se-vitalic-epoxy", "bulk-inserter"},
    packs = {"biological-3"}, count = 400,
    effects = {unlock("stack-inserter"), {type = "belt-stack-size-bonus", modifier = 1}},
  }

  -- Transport belt capacity. The names end in a number, which Space Exploration
  -- would take as a levelled research to rebuild, so they are on its skip list.
  table.insert(se_procedural_tech_exclusions, "transport-belt-capacity")
  local stand_in = data.raw["item"]["stack-inserter"]
  local icon, icon_size = tech_util.icon({"transport-belt-capacity"}, stand_in.icon, stand_in.icon_size or 64)
  local capacity =
  {
    {
      prerequisites = {"stack-inserter"},
      packs = {"biological-3"}, count = 800,
      effects = {{type = "belt-stack-size-bonus", modifier = 1}},
    },
    {
      prerequisites = {"transport-belt-capacity-1", "se-biological-science-pack-4"},
      packs = {"biological-4"}, count = 1200,
      effects =
      {
        {type = "belt-stack-size-bonus", modifier = 1},
        {type = "inserter-stack-size-bonus", modifier = 1},
      },
    },
  }
  for level, spec in pairs(capacity) do
    data:extend({
    {
      type = "technology",
      name = "transport-belt-capacity-" .. level,
      icons = tech_util.icon_with_symbol("capacity", icon, icon_size),
      effects = spec.effects,
      prerequisites = spec.prerequisites,
      unit = {count = spec.count, time = 60, ingredients = tech_util.ingredients(spec.packs)},
      upgrade = true,
    }})
  end
end
