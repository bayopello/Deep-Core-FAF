local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit

-- One puffball after another. What their dust does: Puff and Choke, in lua/arsenal.lua.
CHB2204 = ClassUnit(Hive.Grown(StructureUnit)) {
    Weapons = {
        Puffs = ClassWeapon(Chthon.Lob) {
            Throw = function(self, bone, target, at, exact)
                local unit = self.unit
                unit.Turn = math.mod(unit.Turn or 0, 5) + 1
                local proj = Chthon.Lob.Throw(self, 'Muzzle' .. unit.Turn, target, at, exact)
                if proj and not proj:BeenDestroyed() then proj:Fuse(math.max(0.1, proj.NPTime)) end
                return proj
            end,
        },
    },
}

TypeClass = CHB2204
