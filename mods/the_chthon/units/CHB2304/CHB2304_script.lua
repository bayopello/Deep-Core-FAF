local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

-- What its leeches do when they get to a plane: Leech and Cling, in lua/arsenal.lua.
CHB2304 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = {
        Leeches = ClassWeapon(Chthon.Lob) {
            Throw = function(self, bone, target, at, exact)
                local unit = self.unit
                unit.Turn = math.mod(unit.Turn or 0, 6) + 1
                return Chthon.Lob.Throw(self, 'Muzzle' .. unit.Turn, target, at, exact)
            end,
        },
    },
}

TypeClass = CHB2304
