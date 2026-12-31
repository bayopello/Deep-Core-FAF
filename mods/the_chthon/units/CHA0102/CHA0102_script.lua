local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Flyer = import('/mods/the_chthon/lua/sky.lua').Flyer

-- It makes no turns: it stays behind its prey and spits.
CHA0102 = ClassUnit(Flyer) {
    Weapons = { Spit = ClassWeapon(Chthon.Lob) {} },
}

TypeClass = CHA0102
