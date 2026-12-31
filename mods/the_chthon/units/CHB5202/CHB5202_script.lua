local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local Hive = import('/mods/the_chthon/lua/hive.lua')
local StructureUnit = import('/lua/defaultunits.lua').StructureUnit
local Base = Hive.Grown(StructureUnit)

local REST = Data.Passive('chb5202', 'Rest')
local FLIERS = categories.AIR * categories.MOBILE - categories.UNTARGETABLE

-- What flies near it gets well: much faster, if it stops there.
CHB5202 = ClassUnit(Base) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:ForkThread(self.Nurse)
    end,

    Nurse = function(self)
        local beat = 0
        while not self.Dead do
            WaitSeconds(1)
            beat = beat + 1
            local p, some = self:GetPosition(), false
            for _, u in Chthon.Around(self.Army, FLIERS, p[1], p[3], REST.radius, 'Ally') do
                if not Chthon.Gone(u) and u:GetFractionComplete() == 1 and u:GetHealth() < u:GetMaxHealth() then
                    local still = not u:IsMoving()
                    u:AdjustHealth(self, math.min(REST.most, u:GetMaxHealth() * REST.share / 100 + 4) * (still and REST.still or 1))
                    if math.mod(beat, 2) == 0 then CreateEmitterAtEntity(u, self.Army, Chthon.FX .. 'mend_emit.bp'):ScaleEmitter(0.5) end
                    some = true
                end
            end
            if some and math.mod(beat, 4) == 0 then self:PlayUnitSound('Mend') end
        end
    end,
}

TypeClass = CHB5202
