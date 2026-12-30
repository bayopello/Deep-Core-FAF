-- Eggs in a pit: lua/hive.lua turns them into what they carry.
local MobileUnit = import('/lua/defaultunits.lua').MobileUnit

CHQ0309 = ClassUnit(MobileUnit) {
    CreateWreckage = function(self) end,
}

TypeClass = CHQ0309
