-- Adds the Space Age prototypes that dev/extract_space_age.py wrote to
-- prototypes/space-age/. They are Wube's data with only the file paths changed.
local available = require("prototypes.space-age.available")

local imported = {}
for group, written in pairs(available.groups) do
  if written then
    local prototypes = require("prototypes.space-age." .. group)
    data:extend(prototypes)
    for _, prototype in pairs(prototypes) do
      table.insert(imported, prototype)
    end
  end
end

-- Every prototype that was added, for the files that tidy them up.
return imported
