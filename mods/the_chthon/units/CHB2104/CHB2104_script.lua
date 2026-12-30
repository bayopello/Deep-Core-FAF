local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

CHB2104 = ClassUnit(Hive.Hungry(Hive.Grown(StructureUnit))) {
    Weapons = { Thorns = ClassWeapon(Chthon.Lob) {} },
}

TypeClass = CHB2104
