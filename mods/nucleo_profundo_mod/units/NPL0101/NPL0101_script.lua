-- Excavator. The drill spins while it digs and, with the automatic tunnel on,
-- it goes on with the rock ahead (the map script takes care of that).
local ConstructionUnit = import("/lua/defaultunits.lua").ConstructionUnit

NPL0101 = ClassUnit(ConstructionUnit) {

    OnCreate = function(self)
        ConstructionUnit.OnCreate(self)
        self.Giro = CreateRotator(self, 'Drill', 'z', nil, 0, 400, 0)
        self.Trash:Add(self.Giro)
        self.TunelAuto = true
    end,

    OnStopBeingBuilt = function(self, builder, layer)
        ConstructionUnit.OnStopBeingBuilt(self, builder, layer)
        self:SetScriptBit('RULEUTC_SpecialToggle', true)
    end,

    OnScriptBitSet = function(self, bit)
        if bit == 7 then self.TunelAuto = true else ConstructionUnit.OnScriptBitSet(self, bit) end
    end,

    OnScriptBitClear = function(self, bit)
        if bit == 7 then self.TunelAuto = false else ConstructionUnit.OnScriptBitClear(self, bit) end
    end,

    OnStartReclaim = function(self, target)
        ConstructionUnit.OnStartReclaim(self, target)
        self.Giro:SetTargetSpeed(720)
    end,

    OnStopReclaim = function(self, target)
        ConstructionUnit.OnStopReclaim(self, target)
        if not self.Dead then self.Giro:SetTargetSpeed(0) end
    end,
}

TypeClass = NPL0101
