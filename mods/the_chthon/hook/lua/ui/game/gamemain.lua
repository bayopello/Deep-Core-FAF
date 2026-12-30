-- The panel of the Chthon: what each creature does, and its abilities.
local ChthonCreateUI = CreateUI

function CreateUI(isReplay)
    ChthonCreateUI(isReplay)
    import('/mods/the_chthon/lua/ui/chthonpanel.lua').Create(controls.map)
end
