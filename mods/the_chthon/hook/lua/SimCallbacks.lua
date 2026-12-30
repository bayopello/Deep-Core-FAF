-- The abilities of the Chthon, from the panel (lua/ui/chthonpanel.lua).
Callbacks.ChthonAbility = function(data, units)
    if type(data) ~= 'table' then return end
    import('/mods/the_chthon/lua/chthon.lua').Command(SecureUnits(units), data)
end
