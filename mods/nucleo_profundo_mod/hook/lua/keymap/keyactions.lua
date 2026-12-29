-- The Chthon's abilities, to give them a key (F1). None has one from the start.
for k = 1, 4 do
    keyActions['chthon_ability_' .. k] = {
        action = "UI_Lua import('/mods/nucleo_profundo_mod/lua/ui/chthonpanel.lua').Key(" .. k .. ")",
        category = 'orders',
    }
    keyActions['chthon_auto_' .. k] = {
        action = "UI_Lua import('/mods/nucleo_profundo_mod/lua/ui/chthonpanel.lua').Key(" .. k .. ", true)",
        category = 'orders',
    }
end
