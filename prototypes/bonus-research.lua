-- Space Age's bonus researches, laid out the way Space Exploration lays out its
-- own endless researches (mining productivity, for example):
--   level 1        production science
--   levels 2 to 5  tiers 1 to 4 of one of Space Exploration's science lines
--   levels 6 to 9  deep space science 1 to 4
--   level 10 on    deep space science 4, repeating
-- Space Exploration scales the cost of each step down as the packs get dearer,
-- and the same multipliers are used here.
local tech_util = require("prototypes.technology-util")

local multipliers = {1, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15, 0.12, 0.1}
local repeating_level = 10

-- spec:
--   name            technology name without its level
--   line            "material", "energy", "biological" or "astronomic"
--   first_count     cost of level 1 before any multiplier
--   growth          cost multiplier per level
--   last_level      a number, or "infinite"
--   military        true when every level also takes military science
--   prerequisites   for level 1, besides production science
--   icons           tech_util.icon arguments: names, stand-in, stand-in size
--   symbol          corner symbol for the icon
--   effects         the effects of every level. The productivity researches have
--                   none here: data-final-fixes.lua adds them, once every mod's
--                   recipes exist.
local function ladder(spec)
  -- Space Exploration rebuilds every other mod's levelled research unless the
  -- name is on this list.
  table.insert(se_procedural_tech_exclusions, spec.name)

  local icon, icon_size = tech_util.icon(table.unpack(spec.icons))
  for level = 1, repeating_level do
    local packs = {"production"}
    if spec.military then table.insert(packs, 1, "military") end
    local prerequisites
    if level == 1 then
      prerequisites = {tech_util.pack.production}
      for _, name in pairs(spec.prerequisites) do table.insert(prerequisites, name) end
    else
      prerequisites = {spec.name .. "-" .. (level - 1)}
      local line_tier = math.min(level - 1, 4)
      table.insert(packs, spec.line .. "-" .. line_tier)
      local new_pack = spec.line .. "-" .. line_tier
      if level >= 6 then
        local deep_tier = math.min(level - 5, 4)
        table.insert(packs, "deep-" .. deep_tier)
        new_pack = "deep-" .. deep_tier
      end
      if level < repeating_level then
        -- The technology that unlocks the pack this level adds.
        table.insert(prerequisites, tech_util.pack[new_pack])
      end
    end

    local unit = {time = 60, ingredients = tech_util.ingredients(packs)}
    local max_level
    if level < repeating_level then
      unit.count = math.floor(spec.first_count * spec.growth ^ (level - 1) * multipliers[level] + 0.5)
    else
      unit.count_formula = (spec.first_count * multipliers[#multipliers]) .. "*" .. spec.growth .. "^(L-1)"
      max_level = spec.last_level
    end

    data:extend({
    {
      type = "technology",
      name = spec.name .. "-" .. level,
      icons = tech_util.icon_with_symbol(spec.symbol, icon, icon_size),
      effects = table.deepcopy(spec.effects or {}),
      prerequisites = prerequisites,
      unit = unit,
      max_level = max_level,
      upgrade = true,
    }})
  end
end

local function base_icon(name) return "__base__/graphics/technology/" .. name .. ".png" end

ladder{
  name = "steel-plate-productivity", line = "material",
  first_count = 1500, growth = 1.5, last_level = 30,
  prerequisites = {"steel-processing"},
  icons = {{"steel-plate-productivity"}, base_icon("steel-processing"), 256}, symbol = "recipe_productivity",
}
ladder{
  name = "low-density-structure-productivity", line = "material",
  first_count = 1500, growth = 1.5, last_level = 30,
  prerequisites = {"low-density-structure"},
  icons = {{"low-density-structure-productivity"}, base_icon("low-density-structure"), 256}, symbol = "recipe_productivity",
}
ladder{
  name = "processing-unit-productivity", line = "energy",
  first_count = 1500, growth = 1.5, last_level = 30,
  prerequisites = {"processing-unit"},
  icons = {{"processing-unit-productivity"}, base_icon("processing-unit"), 256}, symbol = "recipe_productivity",
}
ladder{
  name = "plastic-bar-productivity", line = "biological",
  first_count = 1500, growth = 1.5, last_level = 30,
  prerequisites = {"plastics"},
  icons = {{"plastics-productivity"}, base_icon("plastics"), 256}, symbol = "recipe_productivity",
}
ladder{
  name = "rocket-fuel-productivity", line = "biological",
  first_count = 1500, growth = 1.5, last_level = 30,
  prerequisites = {"rocket-fuel"},
  icons = {{"rocket-fuel-productivity"}, base_icon("rocket-fuel"), 256}, symbol = "recipe_productivity",
}

-- Space Exploration's stand-in for Space Age's rocket part productivity.
local section = data.raw["item"]["se-cargo-rocket-section"]
ladder{
  name = "sae-cargo-rocket-section-productivity", line = "astronomic",
  first_count = 3000, growth = 1.5, last_level = 30,
  prerequisites = {"se-rocket-launch-pad"},
  icons = {{}, section.icon, section.icon_size or 64}, symbol = "recipe_productivity",
}

-- Artillery shell damage, exactly as in Space Age: 10% a level and no last level.
ladder{
  name = "artillery-shell-damage", line = "material", military = true,
  first_count = 1000, growth = 2, last_level = "infinite",
  prerequisites = {"artillery"},
  icons = {{"artillery-damage"}, base_icon("artillery"), 256}, symbol = "damage",
  effects = {{type = "ammo-damage", ammo_category = "artillery-shell", modifier = 0.1}},
}
