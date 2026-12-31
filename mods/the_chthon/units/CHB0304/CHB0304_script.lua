local Hive = import('/mods/the_chthon/lua/hive.lua')
local LandFactoryUnit = import('/lua/defaultunits.lua').LandFactoryUnit

CHB0304 = ClassUnit(Hive.Pit(LandFactoryUnit)) {
    Leap = 6.6,
}

TypeClass = CHB0304
