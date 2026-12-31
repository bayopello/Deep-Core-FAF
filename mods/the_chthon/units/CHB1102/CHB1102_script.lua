local Hive = import('/mods/the_chthon/lua/hive.lua')
local EnergyCreationUnit = import('/lua/defaultunits.lua').EnergyCreationUnit

CHB1102 = ClassUnit(Hive.Grown(EnergyCreationUnit)) {}

TypeClass = CHB1102
