local Hive = import('/mods/the_chthon/lua/hive.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

CHB2205 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = { Roe = ClassWeapon(Sea.Roes) {} },
}

TypeClass = CHB2205
