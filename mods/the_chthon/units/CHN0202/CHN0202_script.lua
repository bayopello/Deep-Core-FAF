-- Eggs in a pit: lua/hive.lua turns them into what they carry.
local MobileUnit = import('/lua/defaultunits.lua').MobileUnit

CHN0202 = ClassUnit(MobileUnit) {
    CreateWreckage = function(self) end,
}

TypeClass = CHN0202
