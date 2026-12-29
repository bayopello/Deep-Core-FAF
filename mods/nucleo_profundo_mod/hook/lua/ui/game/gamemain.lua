-- The Chthon's panel on every map, and Deep Core's interface when its map is played.
local NPCreateUI = CreateUI

function CreateUI(isReplay)
    NPCreateUI(isReplay)
    import('/mods/nucleo_profundo_mod/lua/ui/chthonpanel.lua').Create(controls.map)
    local escenario = SessionGetScenarioInfo() or {}
    if string.find(string.lower(escenario.map or ''), '/nucleo_profundo', 1, true) then
        import('/mods/nucleo_profundo_mod/lua/ui/nppanel.lua').Crea(controls.map)
    end
end
