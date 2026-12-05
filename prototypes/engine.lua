-- With the space travel feature switched on (see info.json), the game itself
-- needs a tile named "empty-space" and will not start without one. Space Age
-- normally supplies it. Nothing here uses the tile, so it is a hidden copy of
-- the out-of-map tile that is never generated on any surface.
if not data.raw.tile["empty-space"] then
  local tile = table.deepcopy(data.raw.tile["out-of-map"])
  tile.name = "empty-space"
  tile.localised_name = {"tile-name.out-of-map"}
  tile.autoplace = nil
  tile.hidden = true
  data:extend({tile})
end
