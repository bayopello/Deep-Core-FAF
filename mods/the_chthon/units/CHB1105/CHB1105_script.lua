local Hive = import('/mods/the_chthon/lua/hive.lua')
local EnergyStorageUnit = import('/lua/defaultunits.lua').EnergyStorageUnit
local Store = Hive.Grown(EnergyStorageUnit)

-- It swells as it fills.
CHB1105 = ClassUnit(Store) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Store.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:ForkThread(Hive.Swell, 'ENERGY')
    end,
}

TypeClass = CHB1105
