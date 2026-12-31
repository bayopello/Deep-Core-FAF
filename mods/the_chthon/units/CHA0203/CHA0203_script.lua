local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Flyer = import('/mods/the_chthon/lua/sky.lua').Flyer

CHA0203 = ClassUnit(Flyer) {
    Weapons = { Pour = ClassWeapon(Chthon.Lob) {} },
}

TypeClass = CHA0203
