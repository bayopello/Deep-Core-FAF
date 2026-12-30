local Hive = import('/mods/the_chthon/lua/hive.lua')
local WallStructureUnit = import('/lua/defaultunits.lua').WallStructureUnit

CHB5101 = ClassUnit(Hive.Grown(WallStructureUnit)) {}

TypeClass = CHB5101
