-- The stomachs of the hive: they turn energy into mass like any fabricator, and dissolve the
-- wrecks around them. How much and how far is in lua/chdata.lua (Digest).

local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Data = import('/mods/the_chthon/lua/chdata.lua')
local MassFabricationUnit = import('/lua/defaultunits.lua').MassFabricationUnit
local Base = import('/mods/the_chthon/lua/hive.lua').Grown(MassFabricationUnit)

Stomach = ClassUnit(Base) {
    OnStopBeingBuilt = function(self, builder, layer)
        if Base.OnStopBeingBuilt(self, builder, layer) == false then return false end
        self:ForkThread(self.Digest)
    end,

    Digest = function(self)
        local d, beat = Data.Passive(self.UnitId, 'Digest'), 0
        while not self.Dead do
            WaitSeconds(1)
            local p = self:GetPosition()
            local meal = Chthon.Wreck(p[1], p[3], d.radius)
            if meal then
                local bite = math.min(d.bite, meal.MaxMassReclaim * meal.ReclaimLeft)
                meal:OnDamage(self, meal:GetMaxHealth() * bite / meal.MaxMassReclaim + 0.1, nil, 'Normal')
                self.Brain:GiveResource('MASS', bite)
                if math.mod(beat, 3) == 0 and not meal:BeenDestroyed() then
                    Chthon.Burst(self.Army, meal:GetPosition(), { 'acid_splash', 'acid_drops' }, 0.8)
                    self:PlayUnitSound('Devour')
                end
                beat = beat + 1
            end
        end
    end,

    OnProductionPaused = function(self)
        Base.OnProductionPaused(self)
        if self.Living then self.Living:SetRate(0.2) end
    end,

    OnProductionUnpaused = function(self)
        Base.OnProductionUnpaused(self)
        if self.Living then self.Living:SetRate(1) end
    end,
}
