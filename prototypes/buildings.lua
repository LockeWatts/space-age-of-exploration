-- The changes that make each Space Age building fit Space Exploration.
-- Anything not mentioned here is as Space Age made it.
local available = require("prototypes.space-age.available").groups

local assembler = data.raw["assembling-machine"]

-- Foundry: a better casting machine. It runs Space Exploration's casting
-- recipes plus the recipes this mod marks for it. Planets only, which is
-- Space Exploration's default for a crafting machine.
if available["foundry"] then
  assembler["foundry"].crafting_categories = {"casting", "sae-metallurgy"}
end

-- Electromagnetic plant: only the electronics chain (see data-updates.lua).
if available["electromagnetic-plant"] then
  assembler["electromagnetic-plant"].crafting_categories = {"sae-electromagnetics"}
end

-- Cryogenic plant: placeable in space and on planets, and it takes the
-- hypercooler's place. Space Exploration makes its own copy without
-- productivity for space, as it does for its fuel refinery.
if available["cryogenic-plant"] then
  local plant = assembler["cryogenic-plant"]
  local hypercooler = assembler["se-space-hypercooler"]
  plant.crafting_categories = {"sae-cryogenics"}
  plant.se_allow_in_space = true
  plant.collision_box = table.deepcopy(hypercooler.collision_box)
  -- A shared group lets the plant be built straight over a hypercooler.
  hypercooler.fast_replaceable_group = hypercooler.fast_replaceable_group or "se-space-hypercooler"
  plant.fast_replaceable_group = hypercooler.fast_replaceable_group
end

-- Biochamber: runs on electricity, because nutrients are not part of this mod.
if available["biochamber"] then
  local biochamber = assembler["biochamber"]
  biochamber.crafting_categories = {"sae-organic"}
  biochamber.energy_source =
  {
    type = "electric",
    usage_priority = "secondary-input",
    emissions_per_minute = {pollution = -1},
  }
end

-- Big mining drill: the area mining drill's upgrade. An upgrade has to match the
-- footprint, the fast-replace group and the pipe positions of what it replaces.
if available["big-mining-drill"] then
  local drill = data.raw["mining-drill"]["big-mining-drill"]
  local area_drill = data.raw["mining-drill"]["area-mining-drill"]
  drill.collision_box = table.deepcopy(area_drill.collision_box)
  drill.selection_box = table.deepcopy(area_drill.selection_box)
  drill.fast_replaceable_group = area_drill.fast_replaceable_group
  -- The same two as the area mining drill, which gets its second one late in
  -- Space Exploration's loading.
  drill.resource_categories = {"basic-solid", "hard-resource"}
  drill.input_fluid_box.pipe_connections = table.deepcopy(area_drill.input_fluid_box.pipe_connections)
  drill.module_slots = 5
  drill.energy_usage = "1000kW"
  area_drill.next_upgrade = "big-mining-drill"
end

-- Turbo belts: the express belts' upgrade, planets only.
if available["turbo-belts"] then
  data.raw["transport-belt"]["express-transport-belt"].next_upgrade = "turbo-transport-belt"
  data.raw["underground-belt"]["express-underground-belt"].next_upgrade = "turbo-underground-belt"
  data.raw["splitter"]["express-splitter"].next_upgrade = "turbo-splitter"
end

-- Fusion: Space Exploration's thermofluid is the coolant and its plasma stream
-- is the plasma. Plasma stream holds 10 J per degree and tops out at 100,000
-- degrees, so the reactor makes it at 10,000 degrees (doubled by each linked
-- neighbour, as in Space Age) and the generator multiplies what it gets by 250.
-- That is 50 MW from 2 plasma a second, the same as Space Age.
if available["fusion"] then
  local reactor = data.raw["fusion-reactor"]["fusion-reactor"]
  reactor.input_fluid_box.filter = "se-space-coolant-supercooled"
  reactor.output_fluid_box.filter = "se-plasma-stream"
  reactor.target_temperature = 10000

  local generator = data.raw["fusion-generator"]["fusion-generator"]
  generator.input_fluid_box.filter = "se-plasma-stream"
  generator.output_fluid_box.filter = "se-space-coolant-hot"
  generator.effectivity = 250
  -- Space Exploration's own plasma is 5,000 degrees, which must never run this.
  generator.minimum_input_temperature = 7500
end

-- Heating tower: Space Exploration caps every reactor at 100% efficiency unless
-- it carries this flag, which Space Exploration's own Space Age file also sets.
if available["heating-tower"] then
  data.raw["reactor"]["heating-tower"].se_max_effectivity = 2.5
end

-- Agricultural tower: no spores, which are a Space Age pollutant.
if available["agricultural-tower"] then
  local tower = data.raw["agricultural-tower"]["agricultural-tower"]
  tower.energy_source.emissions_per_minute = nil

  -- The tree it grows. Space Age's planted tree art is not in this mod, so the
  -- tree is one of the base game's, with Space Age's growth time and yield.
  local tree = table.deepcopy(data.raw["tree"]["tree-08"])
  tree.type = "plant"
  tree.name = "tree-plant"
  tree.localised_name = {"entity-name.tree-plant"}
  tree.order = "a[tree]-c[nauvis]-a[seedable]-a[tree-plant]"
  tree.flags = {"placeable-neutral", "placeable-off-grid", "breaths-air"}
  tree.collision_box = {{-0.8, -0.8}, {0.8, 0.8}}
  tree.selection_box = {{-1, -3}, {1, 0.8}}
  tree.growth_ticks = 10 * 60 * 60
  tree.minable =
  {
    mining_particle = "wooden-particle",
    mining_time = 0.5,
    results = {{type = "item", name = "wood", amount = 4}},
  }
  tree.agricultural_tower_tint =
  {
    primary = {r = 0.7, g = 1, b = 0.2, a = 1},
    secondary = {r = 0.561, g = 0.613, b = 0.308, a = 1},
  }
  -- The tiles it can be planted on are filled in by data-final-fixes.lua.
  tree.autoplace = {probability_expression = 0, tile_restriction = {}}
  tree.deconstruction_alternative = nil
  tree.factoriopedia_alternative = nil
  data:extend({tree})
end

-- Railgun turret: fires Space Exploration's railgun ammo. That ammo does 1,000
-- damage and is a magazine of 4, so the turret multiplies damage by 10 and uses
-- a whole item per shot. That gives Space Age's 10,000 damage and one ammo a shot.
if available["railgun-turret"] then
  local turret = data.raw["ammo-turret"]["railgun-turret"]
  turret.attack_parameters.damage_modifier = 10
  turret.attack_parameters.ammo_consumption_modifier = 4
end
