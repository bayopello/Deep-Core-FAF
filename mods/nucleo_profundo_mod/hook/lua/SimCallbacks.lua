-- Deep Core: votes and the random seed, from the interface to the map script.
Callbacks.NPDeepCore = function(data, units)
    local env = ScenarioInfo.Env
    if env and env.NPCallback and type(data) == 'table' then env.NPCallback(data) end
end
