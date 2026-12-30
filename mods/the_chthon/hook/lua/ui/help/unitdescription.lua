
-- What the improvements of the queen do (lua/chdata.lua), where the game looks for it.
for id, list in import('/mods/the_chthon/lua/chdata.lua').Upgrades do
    for name, u in list do
        Description[id .. '-' .. string.lower(name)] = u.text
    end
end
