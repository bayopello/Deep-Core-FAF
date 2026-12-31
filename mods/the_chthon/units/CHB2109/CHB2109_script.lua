local Hive = import('/mods/the_chthon/lua/hive.lua')
local Sea = import('/mods/the_chthon/lua/sea.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

-- One mouth, and more of them as it eats: Hungry, in lua/hive.lua.
CHB2109 = ClassUnit(Hive.Hungry(Hive.Grown(StructureUnit))) {
    Weapons = {
        Eels = ClassWeapon(Sea.Eels) {
            OnFire = function(self)
                local n = self.unit.Stage or 1
                self.Mouths = n
                Sea.Eels.OnFire(self)
            end,
        },
    },
}

TypeClass = CHB2109
