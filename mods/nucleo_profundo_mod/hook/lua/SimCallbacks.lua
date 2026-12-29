-- Deep Core: votes and the random seed, from the interface to the map script.
Callbacks.NPDeepCore = function(data, units)
    local env = ScenarioInfo.Env
    if env and env.NPCallback and type(data) == 'table' then env.NPCallback(data) end
end

-- The abilities of the Chthon, from the panel (lua/ui/chthonpanel.lua).
Callbacks.ChthonAbility = function(data, units)
    if type(data) ~= 'table' then return end
    import('/mods/nucleo_profundo_mod/lua/chthon.lua').Command(SecureUnits(units), data)
end
