-- Eggs in a pit: lua/hive.lua turns them into what they carry.
local MobileUnit = import('/lua/defaultunits.lua').MobileUnit

CHR0306 = ClassUnit(MobileUnit) {
    CreateWreckage = function(self) end,
}

TypeClass = CHR0306
