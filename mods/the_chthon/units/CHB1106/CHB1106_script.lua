local Hive = import('/mods/the_chthon/lua/hive.lua')
local MassStorageUnit = import('/lua/defaultunits.lua').MassStorageUnit
local Store = Hive.Grown(MassStorageUnit)

-- It swells as it fills.
CHB1106 = ClassUnit(Store) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Store.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:ForkThread(Hive.Swell, 'MASS')
    end,
}

TypeClass = CHB1106
