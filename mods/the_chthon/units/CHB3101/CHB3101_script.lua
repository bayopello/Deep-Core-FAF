local Hive = import('/mods/the_chthon/lua/hive.lua')
local RadarUnit = import('/lua/defaultunits.lua').RadarUnit
local Ear = Hive.Grown(RadarUnit)

CHB3101 = ClassUnit(Ear) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Ear.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self.Turning = CreateRotator(self, 'Dish', 'y', nil, 0, 8, 14)
        self.Turning:SetTargetSpeed(14)
        self.Trash:Add(self.Turning)
    end,

    OnIntelEnabled = function(self, intel)
        Ear.OnIntelEnabled(self, intel)
        if self.Turning then self.Turning:SetTargetSpeed(14) end
    end,

    OnIntelDisabled = function(self, intel)
        Ear.OnIntelDisabled(self, intel)
        if self.Turning then self.Turning:SetTargetSpeed(0) end
    end,
}

TypeClass = CHB3101
