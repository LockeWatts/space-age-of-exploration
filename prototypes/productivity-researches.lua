-- Which recipes each productivity research covers. Used by data-final-fixes.lua.
--   makes    every recipe that makes one of these and that Space Exploration
--            lets productivity modules into. That rule keeps out recipes that
--            only hand an item back, such as unpacking and recycling.
--   recipes  recipes named outright.
return
{
  -- Smelting and Space Exploration's steel ingot casting, but not turning the
  -- ingot into plates, so a plate is never boosted twice.
  ["steel-plate-productivity"] = {recipes = {"steel-plate", "se-steel-ingot"}},
  ["low-density-structure-productivity"] = {makes = {"low-density-structure"}},
  ["processing-unit-productivity"] = {makes = {"processing-unit"}},
  ["plastic-bar-productivity"] = {makes = {"plastic-bar"}},
  ["rocket-fuel-productivity"] = {makes = {"rocket-fuel"}, recipes = {"se-liquid-rocket-fuel"}},
  ["sae-cargo-rocket-section-productivity"] = {makes = {"se-cargo-rocket-section"}},
}
