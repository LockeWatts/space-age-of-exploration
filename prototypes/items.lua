-- Where each item sits in the crafting menu. Space Age's own subgroups do not
-- exist here, so every item goes next to its Space Exploration relatives.
local places =
{
  ["foundry"] = {"smelting-machine", "d-b[foundry]"},
  ["electromagnetic-plant"] = {"assembling", "d[electromagnetic-plant]"},
  ["cryogenic-plant"] = {"cooling", "z-b-cryogenic-plant"},
  ["biochamber"] = {"sae-agriculture", "b[biochamber]"},
  ["agricultural-tower"] = {"sae-agriculture", "a[agricultural-tower]"},
  ["tree-seed"] = {"sae-agriculture", "c[tree-seed]"},
  ["big-mining-drill"] = {"extraction-machine", "a[items]-b[electric-mining-drill]-c"},
  ["turbo-transport-belt"] = {"transport-belt", "a[transport-belt]-d[turbo-transport-belt]"},
  ["turbo-underground-belt"] = {"underground-belt", "b[underground-belt]-d[turbo-underground-belt]"},
  ["turbo-splitter"] = {"splitter", "c[splitter]-d[turbo-splitter]"},
  ["fusion-power-cell"] = {"energy", "g[fusion-energy]-c[power-cell]"},
  ["heating-tower"] = {"energy", "f[nuclear-energy]-0[heating-tower]"},
  ["carbon-fiber"] = {"vitamelange", "a[vitamelange]-h[vita-product]-b[carbon-fiber]"},
}

for name, place in pairs(places) do
  local item = data.raw["item"][name]
  if item then
    item.subgroup = place[1]
    item.order = place[2]
  end
end

-- Remnants and explosions carry Space Age subgroups too. They only sort the
-- editor's lists, so a missing one is simply dropped.
for _, prototype in pairs(require("prototypes.import")) do
  if prototype.subgroup and not data.raw["item-subgroup"][prototype.subgroup] then
    prototype.subgroup = nil
  end
end
