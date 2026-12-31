local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Cloudy = import('/mods/the_chthon/lua/cloud.lua').Cloudy
local Swimmer = import('/mods/the_chthon/lua/sea.lua').Swimmer

-- A ring of reef with a wood of mushrooms: the fleet lives under it.
CHS0303 = ClassUnit(Cloudy(Swimmer)) {
    GoreScale = 3,
    Weapons = { Leeches = ClassWeapon(Chthon.Lob) {} },
}

TypeClass = CHS0303
