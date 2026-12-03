-- One recipe category per productivity building. The buildings only run the
-- recipes this mod puts in these categories, so no other recipe picks up their
-- built-in productivity by accident.
data:extend({
  {type = "recipe-category", name = "sae-metallurgy"},
  {type = "recipe-category", name = "sae-electromagnetics"},
  {type = "recipe-category", name = "sae-cryogenics"},
  {type = "recipe-category", name = "sae-organic"},
  {type = "item-subgroup", name = "sae-agriculture", group = "production", order = "e-c-b"},
})
